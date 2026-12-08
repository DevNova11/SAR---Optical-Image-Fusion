"""Shared helpers for the Stage D (robustness) evaluators: evaluation/loro.py, stress_test.py, uncertainty.py.

Kept free of model training and of the evaluation package __init__ (which pulls in the whole provenance stack,
~8 s): the Stage D scripts load this file by path with `sibling()`.

Split guard: only "val" and the P2 "select" slice load by default. "test" raises SystemExit unless
`phase5_confirmed=True` (the --phase5-confirmed flag, Phase 5 only, after the user's sign-off).
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import sys
from typing import Dict, Iterable, List, Optional

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

OUT_DIR = os.path.join(PROJECT_ROOT, "logs", "stageD")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
CLASS_NAMES = ["Forest", "Agriculture", "Urban", "Bare Land", "Water"]
NUM_CLASSES = 5
IGNORE = 255


def sibling(name: str):
    """Import evaluation/<name>.py by path (skips evaluation/__init__). Cached in sys.modules."""
    full = f"_crcd_eval_{name}"
    if full in sys.modules:
        return sys.modules[full]
    spec = importlib.util.spec_from_file_location(full, os.path.join(HERE, f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[full] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- split guards
def frozen_test_aois() -> List[str]:
    from fusion.train_fusion import load_splits

    return list(load_splits()["test"])


def assert_no_test(aois: Iterable[str], where: str = "") -> None:
    bad = sorted(set(aois) & set(frozen_test_aois()))
    if bad:
        raise ValueError(f"{where or 'Stage D'}: refusing to load frozen test AOIs {bad}")


def split_aois(split: str, phase5_confirmed: bool = False) -> List[str]:
    """AOI list for 'val' / 'select' (P2 slice) / 'test' (Phase 5 only). Never touches data/."""
    from fusion import train_fusion as TF

    if split == "test":
        if not phase5_confirmed:
            raise SystemExit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
        return list(TF.load_splits()["test"])
    if split == "val":
        return list(TF.load_splits()["val"])
    if split == "select":
        from fusion.protocol import load_selection

        return load_selection()
    raise SystemExit(f"unknown split {split!r}: use val, select (or test with --phase5-confirmed)")


def load_split_store(split: str, data_dir: Optional[str] = None, phase5_confirmed: bool = False):
    """(aoi, date) -> (s1, s2, valid) for one split, through the validated loader."""
    from fusion import train_fusion as TF

    aois = split_aois(split, phase5_confirmed)  # raises for test before any file is opened
    if split != "test":
        assert_no_test(aois, f"split {split}")
    return TF.load_store(data_dir or DATA_DIR, aois)


def labels_for(store, data_dir: Optional[str] = None, min_prob: float = 0.5) -> Dict:
    """(aoi, date) -> DW labels (H, W) uint8 with 255 = ignore; all-ignore if the scene has no DW export."""
    from semantics.dw_labels import load_dw_labels

    out = {}
    for key, (s1, s2, valid) in store.items():
        lab = load_dw_labels(key[0], key[1], data_dir or DATA_DIR, valid=valid, min_prob=min_prob)
        out[key] = lab[0] if lab is not None else np.full(valid.shape, IGNORE, np.uint8)
    return out


# ---------------------------------------------------------------- models
def load_classifier(path: str, device: str = "cpu"):
    """Any semantics/train_classifier.py checkpoint (single-date, temporal or stacked-date). -> (model, norm, cfg)."""
    import torch

    from semantics.train_classifier import IN_CH, build_model

    if not os.path.exists(path):
        raise SystemExit(f"classifier checkpoint not found: {path}")
    ck = torch.load(path, map_location=device)
    cfg = dict(ck["config"])
    model = build_model(cfg.get("base", 24), cfg.get("in_ch", IN_CH)).to(device)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, ck["norm"], cfg


def load_fusion(path: str, device: str = "cpu"):
    """-> (model, norm, config) for CRCDNet / DualEncoderUNet / FlexFusionNet checkpoints."""
    from fusion.eval_fusion import load_fusion_model

    if not os.path.exists(path):
        raise SystemExit(f"fusion checkpoint not found: {path}")
    model, ck = load_fusion_model(path, device)
    return model, ck["norm"], ck["config"]


def fusion_predict(model, norm, s1, s2, valid, hide, zero_sar=False, device="cpu"):
    from fusion import train_fusion as TF

    p = TF._predict_scene(model, norm, s1, s2, valid, hide, device, zero_sar=zero_sar)
    return np.clip(p, 0, TF.S2_SCALE).astype(np.float32)


def gaussian_fill(s2, vis):
    from fusion import train_fusion as TF

    return np.clip(TF._gaussian_fill(s2, vis), 0, TF.S2_SCALE).astype(np.float32)


def clf_probs(model, norm, cfg, s1, s2, valid, vis_opt=None, zero_sar=False, extra=None, device="cpu"):
    from semantics.train_classifier import predict_probs

    return predict_probs(model, norm, s1, s2, valid, vis_opt=vis_opt, zero_sar=zero_sar or not cfg.get("use_sar", True),
                         device=device, extra=extra)


# ---------------------------------------------------------------- metrics
def fusion_metrics(pred, tgt, hm) -> Dict[str, float]:
    """PSNR/SSIM/RMSE/SAM on the hidden pixels, exactly as fusion/eval_fusion.evaluate_checkpoint computes them."""
    from fusion import metrics as M
    from fusion.eval_fusion import psnr_from_mse, ssim_composite, ssim_map

    err2 = ((pred - tgt) ** 2).mean(-1)
    mse = float(err2[hm].mean())
    return {"psnr": psnr_from_mse(mse), "ssim": float(ssim_map(pred, tgt)[hm].mean()), "rmse": float(np.sqrt(mse)),
            "sam_deg": M.sam(pred, tgt, hm), "ssim_composite": ssim_composite(pred, tgt, hm)}


def confusion(pred, lab, mask) -> np.ndarray:
    """5x5 confusion on mask & labelled pixels; rows = DW label, cols = prediction (fusion.eval_fusion convention)."""
    m = mask & (lab != IGNORE)
    return np.bincount(lab[m].astype(np.int64) * NUM_CLASSES + pred[m].astype(np.int64),
                       minlength=NUM_CLASSES**2).reshape(NUM_CLASSES, NUM_CLASSES)


def miou(cm):
    """(mIoU over classes present in the labels, per-class IoU list with None where undefined)."""
    cm = np.asarray(cm, float)
    tp = np.diag(cm)
    union = cm.sum(0) + cm.sum(1) - tp
    present = cm.sum(1) > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
    m = float(np.nanmean(iou[present])) if present.any() else float("nan")
    return m, [None if not np.isfinite(x) else float(x) for x in iou]


def cm_summary(cm) -> Dict:
    m, iou = miou(cm)
    cm = np.asarray(cm)
    return {"mIoU": m, "iou": dict(zip(CLASS_NAMES, iou)), "acc": float(np.trace(cm) / max(cm.sum(), 1)),
            "n_px": int(cm.sum())}


def mean_std(values) -> Dict[str, Optional[float]]:
    v = np.array([x for x in values if x is not None and np.isfinite(x)], float)
    if v.size == 0:
        return {"mean": None, "std": None, "n": 0}
    return {"mean": float(v.mean()), "std": float(v.std(ddof=1)) if v.size > 1 else 0.0, "n": int(v.size)}


# ---------------------------------------------------------------- io
def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def write_json(path: str, obj) -> str:
    """Atomic write (tmp + replace), NaN/inf -> null, numpy -> python."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(jsonable(obj), f)
    os.replace(tmp, path)
    return path


def write_text(path: str, text: str) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")
    return path


def rel(p: str) -> str:
    try:
        return os.path.relpath(p, PROJECT_ROOT).replace("\\", "/")
    except ValueError:
        return p


def set_threads(n: int) -> None:
    if n:
        import torch

        torch.set_num_threads(n)


def fmt(x, nd=3, signed=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "-"
    return f"{x:+.{nd}f}" if signed else f"{x:.{nd}f}"
