"""Post-hoc evaluation of a fusion checkpoint (CRCDNet or DualEncoderUNet).

    python -I -u fusion/eval_fusion.py --ckpt fusion/weights/exp/e01_crcdnet_v2.pt --name e01

What it measures (all on hidden pixels of synthetic clouds over cloud-free scenes):
1. Headline: the exact protocol of train_fusion.evaluate (25% hidden, seed 1234+i), so numbers match training logs.
2. Strata: cloud cover low/medium/high (10/30/60% hidden), DW land-cover class of the hidden pixel, and AOI.
3. Paired bootstrap of the model-minus-Gaussian-fill gain: scene-level and AOI-cluster-level, 95% CI.
4. Downstream: the trained land-cover classifier run on the gap-filled optical, mIoU vs Dynamic World on
   the hidden pixels, for model fill vs Gaussian fill vs mean fill vs true optical (upper bound) vs the
   classifier's own cloud handling (optical marked missing, SAR fallback).

Loads "val" and the P2 "select" slice. "test" is Phase 5 only: it needs --phase5-confirmed (after the user's sign-off,
with the commands fixed in docs/final_protocol.md) and writes to results/ instead of logs/.
Per-scene records are saved so any two checkpoints can be compared with a paired test later (same masks).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import Dict, List

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion import metrics as M  # noqa: E402
from fusion import train_fusion as TF  # noqa: E402
from utils.atomic_io import replace_with_retry  # noqa: E402

CLASS_NAMES = ["Forest", "Agriculture", "Urban", "Bare Land", "Water"]
LEVELS = {"headline_25": None, "low_10": 0.10, "medium_30": 0.30, "high_60": 0.60}
FILLS = ["model", "gaussian_fill", "mean_fill"]
DOWNSTREAM = ["true_optical", "model", "gaussian_fill", "mean_fill", "cloud_masked_sar_fallback"]


# ---------------------------------------------------------------- loading
def load_fusion_model(path: str, device: str = "cpu"):
    import torch

    ck = torch.load(path, map_location=device)
    cfg = ck["config"]
    if cfg.get("arch") == "dual_unet":
        from fusion.train_unet import load_checkpoint

        model, _ = load_checkpoint(path, device)
    elif cfg.get("arch") == "flex":
        from fusion.train_flex import load_checkpoint as load_flex

        model, _ = load_flex(path, device)
    else:
        if cfg.get("opt_in_ch", 9) != TF.OPT_IN_CH:
            raise ValueError(f"{path}: opt_in_ch={cfg.get('opt_in_ch')} is an old input layout; not supported")
        model = TF.build_model(cfg["feature_dim"]).to(device)
        model.load_state_dict(ck["state_dict"])
        model.eval()
    return model, ck


def check_split(split: str, phase5_confirmed: bool = False) -> None:
    """Refuse the test split unless Phase 5 is confirmed; refuse unknown splits. Loads nothing."""
    if split == "test":
        if not phase5_confirmed:
            raise SystemExit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
    elif split not in ("val", "select"):
        raise ValueError(f"split must be 'val', 'select' or 'test' (Phase 5), got {split!r}")


def load_eval_store(split: str, data_dir: str, phase5_confirmed: bool = False):
    check_split(split, phase5_confirmed)
    splits = TF.load_splits()
    if split == "val":
        aois = splits["val"]
    elif split == "select":
        from fusion.protocol import load_selection

        aois = load_selection()
    else:
        aois = splits["test"]
    return TF.load_store(data_dir, aois)


def level_mask(shape, i, level):
    if LEVELS[level] is None:  # identical to train_fusion.evaluate
        return TF.random_hide_mask(*shape, np.random.default_rng(1234 + i), 0.25, 0.25)
    f = LEVELS[level]
    k = list(LEVELS).index(level)
    return TF.random_hide_mask(*shape, np.random.default_rng(50_000 + 1000 * k + i), f, f)


# ---------------------------------------------------------------- metrics helpers
def ssim_map(pred, tgt):
    from skimage.metrics import structural_similarity

    _, smap = structural_similarity(tgt.astype(np.float64), pred.astype(np.float64), data_range=TF.S2_SCALE,
                                    channel_axis=-1, full=True)
    return smap.mean(-1)


def ssim_composite(pred, tgt, hm, smap_fn=None):
    """Review finding 1: hidden-pixel SSIM with the visible region set to the truth, so the 7x7 windows at the cloud
    edge judge only the hidden prediction (the plain 'ssim' key also scores what a method outputs on visible pixels,
    which favours methods that copy them). This is what a user sees after compositing the fill into the scene."""
    smap_fn = smap_fn or ssim_map
    return float(smap_fn(np.where(hm[..., None], pred, tgt), tgt)[hm].mean())


def psnr_from_mse(mse):
    return float(10 * np.log10(TF.S2_SCALE**2 / mse)) if mse > 0 else float("inf")


def miou(cm):
    tp = np.diag(cm).astype(float)
    union = cm.sum(0) + cm.sum(1) - tp
    present = cm.sum(1) > 0
    iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
    return float(np.nanmean(iou[present])) if present.any() else float("nan"), iou


def confusion(pred, lab, mask):
    m = mask & (lab != 255)
    return np.bincount(lab[m].astype(np.int64) * 5 + pred[m].astype(np.int64), minlength=25).reshape(5, 5)


def bootstrap_gain(diffs: np.ndarray, groups: List[str], n: int = 10_000, seed: int = 0) -> Dict[str, float]:
    """Paired bootstrap of the mean per-scene difference. Scene-level and AOI-cluster-level 95% percentile CIs."""
    rng = np.random.default_rng(seed)
    diffs = np.asarray(diffs, float)
    idx = rng.integers(0, len(diffs), (n, len(diffs)))
    scene = diffs[idx].mean(1)
    ug = sorted(set(groups))
    by = {g: diffs[[k for k, gg in enumerate(groups) if gg == g]] for g in ug}
    clus = np.empty(n)
    for b in range(n):
        pick = rng.integers(0, len(ug), len(ug))
        clus[b] = np.concatenate([by[ug[p]] for p in pick]).mean()
    return {
        "mean_gain": float(diffs.mean()), "n_scenes": int(len(diffs)), "n_aois": len(ug),
        "scene_ci95": [float(np.percentile(scene, 2.5)), float(np.percentile(scene, 97.5))],
        "scene_p_gain_le_0": float((scene <= 0).mean()),
        "aoi_ci95": [float(np.percentile(clus, 2.5)), float(np.percentile(clus, 97.5))],
        "aoi_p_gain_le_0": float((clus <= 0).mean()),
        "scenes_with_gain": int((diffs > 0).sum()),
    }


# ---------------------------------------------------------------- main loop
def evaluate_checkpoint(ckpt, split="val", data_dir=None, downstream=True, device="cpu", levels=None, clf_path=None,
                        phase5_confirmed=False):
    check_split(split, phase5_confirmed)  # before the model is loaded
    data_dir = data_dir or os.path.join(PROJECT_ROOT, "data")
    model, ck = load_fusion_model(ckpt, device)
    norm = ck["norm"]
    store = load_eval_store(split, data_dir, phase5_confirmed)
    levels = levels or list(LEVELS)
    from semantics.dw_labels import load_dw_labels

    clf = None
    if downstream:
        from semantics.train_classifier import predict_probs
        from semantics.trained_classifier import TrainedLandCoverClassifier

        # review finding 2: pass a P2 classifier (clf_path); the default shipped P1 model was selected on val
        clf = TrainedLandCoverClassifier(clf_path, device=device) if clf_path else TrainedLandCoverClassifier(device=device)

    scenes, cms = [], {lv: {m: np.zeros((5, 5), np.int64) for m in DOWNSTREAM} for lv in levels}
    cls_acc = {lv: {m: {"sse": np.zeros(5), "n": np.zeros(5), "ssim": np.zeros(5)} for m in FILLS} for lv in levels}
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        lab = load_dw_labels(key[0], key[1], data_dir, valid=valid)
        lab = lab[0] if lab is not None else np.full(valid.shape, 255, np.uint8)
        tgt = np.clip(s2, 0, TF.S2_SCALE)
        for lv in levels:
            hide = level_mask(valid.shape, i, lv)
            hm = hide & valid
            if hm.sum() < 100:
                continue
            vis = ~hide & valid
            preds = {
                "model": TF._predict_scene(model, norm, s1, s2, valid, hide, device),
                "gaussian_fill": TF._gaussian_fill(s2, vis),
                "mean_fill": np.broadcast_to(s2[vis].mean(0), s2.shape),
            }
            rec = {"aoi": key[0], "date": key[1], "level": lv, "hidden_frac": float(hm.mean()),
                   "class_frac_hidden": [float(((lab == c) & hm).sum() / hm.sum()) for c in range(5)]}
            for name, p in preds.items():
                p = np.clip(p, 0, TF.S2_SCALE)
                err2 = ((p - tgt) ** 2).mean(-1)
                sm = ssim_map(p, tgt)
                rec[name] = {"psnr": psnr_from_mse(err2[hm].mean()), "ssim": float(sm[hm].mean()),
                             "rmse": float(np.sqrt(err2[hm].mean())), "sam_deg": M.sam(p, tgt, hm),
                             "ssim_composite": ssim_composite(p, tgt, hm)}
                acc = cls_acc[lv][name]
                for c in range(5):
                    mc = hm & (lab == c)
                    acc["sse"][c] += err2[mc].sum()
                    acc["n"][c] += mc.sum()
                    acc["ssim"][c] += sm[mc].sum()
                preds[name] = p
            if clf is not None:
                rec["downstream_cm"] = {}
                for m in DOWNSTREAM:
                    if m == "true_optical":
                        probs = predict_probs(clf.model, clf.norm, s1, s2, valid, device=device)
                    elif m == "cloud_masked_sar_fallback":
                        probs = predict_probs(clf.model, clf.norm, s1, s2, valid, vis_opt=~hide, device=device)
                    else:
                        filled = np.where(hm[..., None], preds[m], s2).astype(np.float32)
                        probs = predict_probs(clf.model, clf.norm, s1, filled, valid, device=device)
                    cm = confusion(probs.argmax(-1), lab, hm)
                    cms[lv][m] += cm
                    rec["downstream_cm"][m] = cm.tolist()
            scenes.append(rec)

    clf_used = None if clf is None else (os.path.relpath(clf_path, PROJECT_ROOT).replace(os.sep, "/") if clf_path
                                          else "semantics/weights/classifier_dw.pt (shipped P1, val-selected)")
    out = {"ckpt": os.path.relpath(ckpt, PROJECT_ROOT), "config": ck["config"], "split": split, "downstream_clf": clf_used,
           "n_scenes": len({(r["aoi"], r["date"]) for r in scenes}), "levels": {}, "scenes": scenes}
    for lv in levels:
        rs = [r for r in scenes if r["level"] == lv]
        L = {"overall": {m: {k: float(np.mean([r[m][k] for r in rs])) for k in rs[0][m]} for m in FILLS}}
        L["by_class"] = {m: {CLASS_NAMES[c]: {
            "psnr": psnr_from_mse(cls_acc[lv][m]["sse"][c] / cls_acc[lv][m]["n"][c]) if cls_acc[lv][m]["n"][c] else None,
            "ssim": float(cls_acc[lv][m]["ssim"][c] / cls_acc[lv][m]["n"][c]) if cls_acc[lv][m]["n"][c] else None,
            "n_px": int(cls_acc[lv][m]["n"][c])} for c in range(5)} for m in FILLS}
        L["by_aoi"] = {a: {m: {k: float(np.mean([r[m][k] for r in rs if r["aoi"] == a])) for k in ("psnr", "ssim", "ssim_composite")}
                           for m in FILLS} for a in sorted({r["aoi"] for r in rs})}
        groups = [r["aoi"] for r in rs]
        L["bootstrap_model_vs_gaussian"] = {
            k: bootstrap_gain(np.array([r["model"][k] - r["gaussian_fill"][k] for r in rs]), groups)
            for k in ("psnr", "ssim", "ssim_composite")}
        if clf is not None:
            L["downstream"] = {m: {"mIoU": miou(cms[lv][m])[0], "iou": [None if np.isnan(x) else float(x) for x in miou(cms[lv][m])[1]]}
                               for m in DOWNSTREAM}
            L["downstream_bootstrap_model_vs_gaussian"] = bootstrap_miou(rs, "model", "gaussian_fill")
        out["levels"][lv] = L
    return out


def bootstrap_miou(rs, a, b, n=5000, seed=0):
    """Paired bootstrap over scenes of mIoU(a) - mIoU(b), recomputing mIoU from resampled confusion matrices."""
    rng = np.random.default_rng(seed)
    A = np.array([r["downstream_cm"][a] for r in rs])
    B = np.array([r["downstream_cm"][b] for r in rs])
    full = miou(A.sum(0))[0] - miou(B.sum(0))[0]
    d = np.empty(n)
    for k in range(n):
        idx = rng.integers(0, len(rs), len(rs))
        d[k] = miou(A[idx].sum(0))[0] - miou(B[idx].sum(0))[0]
    return {"gain": float(full), "scene_ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
            "p_gain_le_0": float((d <= 0).mean())}


def summarize(res) -> str:
    lines = [f"## {res['ckpt']} on {res['split']} ({res['n_scenes']} scenes)"]
    for lv, L in res["levels"].items():
        lines.append(f"\n### {lv}")
        lines.append("| method | PSNR | SSIM | RMSE | SAM |\n|---|---|---|---|---|")
        for m, r in L["overall"].items():
            lines.append(f"| {m} | {r['psnr']:.2f} | {r['ssim']:.3f} | {r['rmse']:.4f} | {r['sam_deg']:.2f} |")
        for k, bs in L["bootstrap_model_vs_gaussian"].items():
            lines.append(f"- {k} gain vs Gaussian: {bs['mean_gain']:+.3f}; scene 95% CI [{bs['scene_ci95'][0]:+.3f}, "
                         f"{bs['scene_ci95'][1]:+.3f}]; AOI-cluster 95% CI [{bs['aoi_ci95'][0]:+.3f}, {bs['aoi_ci95'][1]:+.3f}]; "
                         f"{bs['scenes_with_gain']}/{bs['n_scenes']} scenes improve")
        lines.append("\n| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |\n|---|---|---|---|---|---|")
        for c in CLASS_NAMES:
            m, g = L["by_class"]["model"][c], L["by_class"]["gaussian_fill"][c]
            if m["n_px"]:
                lines.append(f"| {c} | {m['psnr']:.2f} | {g['psnr']:.2f} | {m['ssim']:.3f} | {g['ssim']:.3f} | {m['n_px']} |")
        lines.append("\n| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |\n|---|---|---|---|---|")
        for a, r in L["by_aoi"].items():
            lines.append(f"| {a} | {r['model']['psnr']:.2f} | {r['gaussian_fill']['psnr']:.2f} | {r['model']['ssim']:.3f} | {r['gaussian_fill']['ssim']:.3f} |")
        if "downstream" in L:
            lines.append("\n| downstream (hidden px, vs DW) | mIoU | " + " | ".join(CLASS_NAMES) + " |\n|---|---|" + "---|" * 5)
            for m, r in L["downstream"].items():
                lines.append(f"| {m} | {r['mIoU']:.3f} | " + " | ".join("-" if x is None else f"{x:.2f}" for x in r["iou"]) + " |")
            b = L["downstream_bootstrap_model_vs_gaussian"]
            lines.append(f"- mIoU gain model vs Gaussian fill: {b['gain']:+.4f}, scene 95% CI [{b['scene_ci95'][0]:+.4f}, {b['scene_ci95'][1]:+.4f}]")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--split", default="val", choices=["val", "select", "test"])
    ap.add_argument("--phase5-confirmed", action="store_true", help="allow --split test (Phase 5 only, after sign-off)")
    ap.add_argument("--no-downstream", action="store_true")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--out-dir", default="", help="post hoc: write here instead of logs/ (val / select only)")
    ap.add_argument("--clf", default="", help="downstream classifier checkpoint (default: the shipped P1 model, which "
                                               "was selected on val; pass a P2 one, e.g. c01_p2_saropt_s0.pt)")
    a = ap.parse_args(argv)
    check_split(a.split, a.phase5_confirmed)  # refuses the test split before anything is loaded
    if a.out_dir and a.split == "test":
        raise SystemExit("--out-dir is for post-hoc val / select runs; test results only go to results/")
    if a.threads:
        import torch

        torch.set_num_threads(a.threads)
    t0 = time.time()
    res = evaluate_checkpoint(a.ckpt, a.split, downstream=not a.no_downstream, clf_path=a.clf or None,
                              phase5_confirmed=a.phase5_confirmed)
    out_dir = a.out_dir or os.path.join(PROJECT_ROOT, "results" if a.split == "test" else "logs")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"eval_{a.name}_{a.split}.json")
    with open(out + ".tmp", "w") as f:  # review finding 5: the done file appears complete or not at all
        json.dump(res, f)
    replace_with_retry(out + ".tmp", out)
    print(summarize(res))
    print(f"\nsaved {out} ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
