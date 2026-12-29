"""Back end of the dashboard's method comparison (no Streamlit here, so it is unit-testable).

Three ways to get a land-cover map for a scene whose optical image is partly hidden by (synthetic) cloud:

    baseline      Gaussian fill of the hidden optical from the visible optical (no SAR),
                  ``fusion.train_fusion._gaussian_fill``, then the trained classifier on the filled image.
    fusion        A trained SAR-optical fusion checkpoint fills the hidden optical
                  (``fusion.eval_fusion.load_fusion_model`` + ``fusion.train_fusion._predict_scene``),
                  then the same classifier on the filled image.
    cloud_aware   No fill. The trained classifier gets the cloudy optical + SAR + the cloud mask
                  (``semantics.train_classifier.predict_probs(..., vis_opt=~cloud)``), exactly as the
                  "nofill" row of ``evaluation/landcover_benchmark.py``.

Fills are pasted into the hidden pixels only (``where(hidden, fill, s2)``), as in the benchmark.

Checkpoints are configurable (function arguments, or env vars CRCD_FUSION_CKPT / CRCD_CLASSIFIER_CKPT) and
discovered by glob in preference order; a missing or unusable file never raises: that method is reported as
"unavailable" with the reason, and the filled methods fall back to the rule-based classifier if the trained
one is missing (labelled as such).

Honest framing: clouds here are synthetic rectangles on cloud-free scenes, and "agreement" is with Dynamic
World weak labels, not ground truth. Test-split AOIs are refused (the split is frozen until sign-off).
"""
from __future__ import annotations

import glob
import json
import os
import re
import time
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence

import numpy as np

DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(DASHBOARD_DIR)
SPLITS_PATH = os.path.join(PROJECT_ROOT, "evaluation", "splits.json")
S2_SCALE = 0.5  # = fusion.train_fusion.S2_SCALE (reflectance clip for fills)
NODATA = -9999.0

METHOD_LABELS = {
    "baseline": "Baseline: Gaussian fill",
    "fusion": "Trained SAR-optical fusion fill",
    "cloud_aware": "Cloud-aware classifier (no fill)",
}
METHODS = tuple(METHOD_LABELS)

# Preference order: the first existing match is the default. The Stage A winner (the model Stages C-F and Phase 5
# used) comes first; any other Stage A final (r2_*, the search runs) only when the winner is absent. Before this
# line existed the natural sort made a search run (r2_d3_w48_...) the default.
FUSION_PATTERNS = [
    "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s*.pt",
    "fusion/weights/stageA/r2_*.pt",
    # program M's post-hoc v2 candidate (chosen on val 2026-12-21; never scored on test): offered, never the default
    # while a Stage A final exists (docs/experiments.md section M)
    "fusion/weights/postP5/m3_long3k_sardrop_s*.pt",
    "fusion/weights/exp/p2_crcdnet_s*.pt",
    "fusion/weights/exp/p2_*.pt",
    "fusion/weights/exp/e01_crcdnet_v2.pt",  # same recipe as p2_crcdnet, val-selected (P1)
    "fusion/weights/exp/e0*.pt",
    "fusion/weights/crcdnet_maskrec.pt",
]
CLASSIFIER_PATTERNS = [
    "semantics/weights/exp/c01_p2_saropt_s*.pt",
    "semantics/weights/exp/c0*_p2_*.pt",
    "semantics/weights/classifier_dw.pt",
]
# Weights that a training still running rewrites at every improvement: offered only once the run wrote its completion
# marker (fusion/train_flex.py writes <json-dir>/<name>.done at the end), so a half-trained file is never listed.
FINISHED_MARKERS = {"fusion/weights/postP5/": "logs/postP5/train"}
ENV_FUSION = "CRCD_FUSION_CKPT"
ENV_CLASSIFIER = "CRCD_CLASSIFIER_CKPT"


# ================================================================ checkpoints
def _natural_key(p: str):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", os.path.basename(p))]


def discover(patterns: Sequence[str], root: str = PROJECT_ROOT) -> List[str]:
    """All files matching the patterns, in pattern order (natural sort within a pattern), deduplicated.
    Paths are returned relative to `root` with forward slashes."""
    out, seen = [], set()
    for pat in patterns:
        for p in sorted(glob.glob(os.path.join(root, pat)), key=_natural_key):
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            marker = next((d for pre, d in FINISHED_MARKERS.items() if rel.startswith(pre)), None)
            if marker and not os.path.isfile(os.path.join(root, marker, os.path.splitext(os.path.basename(rel))[0] + ".done")):
                continue  # still training (or stopped before the end)
            if rel not in seen:
                seen.add(rel)
                out.append(rel)
    return out


def default_checkpoint(kind: str, root: str = PROJECT_ROOT, env: Optional[Dict[str, str]] = None) -> Optional[str]:
    """kind 'fusion' or 'classifier'. Env var override first (used even if the file is missing, so the UI can say
    so), then the first discovered file, else None."""
    env = os.environ if env is None else env
    var, pats = (ENV_FUSION, FUSION_PATTERNS) if kind == "fusion" else (ENV_CLASSIFIER, CLASSIFIER_PATTERNS)
    if env.get(var):
        return env[var]
    found = discover(pats, root)
    return found[0] if found else None


def resolve(path: Optional[str], root: str = PROJECT_ROOT) -> Optional[str]:
    if not path:
        return None
    return path if os.path.isabs(path) else os.path.join(root, path)


def checkpoint_status(path: Optional[str], root: str = PROJECT_ROOT) -> str:
    if not path:
        return "not set"
    return "found" if os.path.isfile(resolve(path, root)) else "missing"


# ================================================================ split guard
def test_aois(path: str = SPLITS_PATH) -> set:
    try:
        with open(path) as f:
            return set(json.load(f).get("test", []))
    except (OSError, ValueError):
        return set()


def assert_not_test(aoi: str, path: str = SPLITS_PATH) -> None:
    if aoi in test_aois(path):
        raise PermissionError(f"{aoi} is a test-split AOI; the test split is frozen until the user signs off")


def split_of(aoi: str, path: str = SPLITS_PATH) -> str:
    try:
        with open(path) as f:
            s = json.load(f)
    except (OSError, ValueError):
        return "unknown"
    for k in ("train", "val", "test"):
        if aoi in s.get(k, []):
            return k
    return "not in split"


def list_scenes(data_dir: str, splits_path: str = SPLITS_PATH) -> Dict[str, List[str]]:
    """aoi -> dates with both S1 and S2 GeoTIFFs, by filename only (nothing is read). Test AOIs are dropped."""
    banned = test_aois(splits_path)
    out: Dict[str, List[str]] = {}
    for p in glob.glob(os.path.join(data_dir, "*_S1.tif")):
        m = re.match(r"(.+)_(\d{4}-\d{2}-\d{2})_S1\.tif$", os.path.basename(p))
        if m and m.group(1) not in banned and os.path.exists(p[: -len("_S1.tif")] + "_S2.tif"):
            out.setdefault(m.group(1), []).append(m.group(2))
    return {k: sorted(v) for k, v in sorted(out.items())}


# ================================================================ scenes
@dataclass
class Scene:
    aoi: str
    date: str
    s1: np.ndarray  # (H, W, 2) dB
    s2: np.ndarray  # (H, W, 4) reflectance
    valid: np.ndarray  # (H, W) bool
    labels: Optional[np.ndarray] = None  # (H, W) uint8 0..4, 255 = ignore (Dynamic World, weak labels)
    bounds_wgs84: Optional[tuple] = None  # (south, west, north, east)


def valid_mask(s1: np.ndarray, s2: np.ndarray) -> np.ndarray:
    """The pixels both sensors saw. The empty frame around an export (exact zeros, ``utils/frame.py``) is not ground, so
    the apps leave it out, unlike the study's scoring, which keeps it: seen as ground it bleeds black into a filled gap
    (validation, 25% cloud: about 0.3 dB for the model and for the Gaussian fill, docs/experiments.md section N)."""
    from utils.frame import empty_frame

    ok = (s1 != NODATA).all(-1) & (s2 != NODATA).all(-1) & np.isfinite(s1).all(-1) & np.isfinite(s2).all(-1)
    return ok & ~empty_frame(s1, s2, ok)


def load_scene(aoi: str, date: str, data_dir: str, splits_path: str = SPLITS_PATH) -> Scene:
    """Validated S1/S2 pair + Dynamic World labels + WGS84 bounds. Refuses test-split AOIs."""
    assert_not_test(aoi, splits_path)
    from local_preprocessing import build_date_stack
    from semantics.dw_labels import load_dw_labels

    s1_p = os.path.join(data_dir, f"{aoi}_{date}_S1.tif")
    s2_p = os.path.join(data_dir, f"{aoi}_{date}_S2.tif")
    s1, s2 = build_date_stack(s1_p, s2_p)
    valid = valid_mask(s1, s2)
    lab = load_dw_labels(aoi, date, data_dir, valid=valid)
    try:
        from dashboard.leaflet_map import bounds_from_geotiff
    except ImportError:  # run from inside dashboard/ (Streamlit puts that folder first on sys.path)
        from leaflet_map import bounds_from_geotiff
    try:
        bounds = bounds_from_geotiff(s2_p)
    except Exception:  # a map is optional; never fail the comparison over it
        bounds = None
    return Scene(aoi, date, s1, s2, valid, None if lab is None else lab[0], bounds)


def make_cloud_mask(shape, fraction: float = 0.25, seed: int = 0) -> np.ndarray:
    """Synthetic cloud mask (True = hidden): the same union-of-rectangles generator the evaluation uses."""
    from fusion.train_fusion import random_hide_mask

    return random_hide_mask(shape[0], shape[1], np.random.default_rng(seed), fraction, fraction)


# ================================================================ model access (injectable for tests)
@dataclass
class Backends:
    """Everything that touches project models. Tests replace these with fakes on synthetic arrays."""
    gaussian_fill: Callable = None  # (s2, vis) -> (H, W, 4)
    load_fusion: Callable = None  # path -> handle
    fusion_fill: Callable = None  # (handle, s1, s2, valid, hide) -> (H, W, 4) reflectance
    load_classifier: Callable = None  # path -> handle
    classify: Callable = None  # (handle, s1, s2, valid, vis_opt or None) -> (H, W, 5) probs
    rule_classify: Callable = None  # (s1, s2, valid) -> (H, W) class map
    cache: Dict = field(default_factory=dict)


def _real_gaussian_fill(s2, vis):
    from fusion.train_fusion import _gaussian_fill

    return _gaussian_fill(s2, vis)


def _real_load_fusion(path):
    from fusion.eval_fusion import load_fusion_model

    return load_fusion_model(path, "cpu")


def _real_fusion_fill(handle, s1, s2, valid, hide):
    from fusion.train_fusion import _predict_scene

    model, ck = handle
    return _predict_scene(model, ck["norm"], s1, s2, valid, hide, "cpu")


def _real_load_classifier(path):
    from semantics.trained_classifier import TrainedLandCoverClassifier

    return TrainedLandCoverClassifier(path, "cpu")


def _real_classify(clf, s1, s2, valid, vis_opt=None):
    from semantics.train_classifier import predict_probs

    return predict_probs(clf.model, clf.norm, s1, s2, valid, vis_opt=vis_opt, zero_sar=not clf.use_sar, device="cpu")


def _real_rule_classify(s1, s2, valid):
    import warnings

    from semantics.land_cover_classifier import LandCoverClassifier

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return LandCoverClassifier().predict(np.where(valid[..., None], s1, -20.0),
                                             np.where(valid[..., None], s2, 0.0)).class_map


def real_backends() -> Backends:
    return Backends(_real_gaussian_fill, _real_load_fusion, _real_fusion_fill, _real_load_classifier, _real_classify,
                    _real_rule_classify)


def _cached_load(be: Backends, kind: str, loader: Callable, path: Optional[str], root: str):
    """-> (handle or None, message). Never raises."""
    if not path:
        return None, f"no {kind} checkpoint configured"
    full = resolve(path, root)
    if not os.path.isfile(full):
        return None, f"{kind} checkpoint not found: {path}"
    key = (kind, full, os.path.getmtime(full))
    if key in be.cache:
        return be.cache[key], ""
    try:
        h = loader(full)
    except ImportError as exc:
        return None, f"{kind} checkpoint needs a missing package ({exc}); install torch to use it"
    except Exception as exc:  # wrong layout, multi-date model, corrupt file, ...
        return None, f"{kind} checkpoint could not be used ({type(exc).__name__}: {exc})"
    be.cache[key] = h
    return h, ""


# ================================================================ running the comparison
def _empty(method: str, status: str, msg: str, ckpt=None) -> Dict:
    return {"method": method, "label": METHOD_LABELS[method], "status": status, "message": msg, "ckpt": ckpt,
            "filled": None, "probs": None, "class_map": None, "classifier": None, "seconds": 0.0}


def run_methods(s1: np.ndarray, s2: np.ndarray, valid: np.ndarray, hide: np.ndarray,
                methods: Sequence[str] = METHODS, fusion_ckpt: Optional[str] = None,
                classifier_ckpt: Optional[str] = None, backends: Optional[Backends] = None,
                root: str = PROJECT_ROOT) -> Dict[str, Dict]:
    """Run the selected methods on one scene. -> {method: result dict}. Never raises for a missing checkpoint.

    result: status 'ok' | 'unavailable' | 'error', message, filled (H,W,4) or None (cloud_aware), probs (H,W,5) or
    None (rule fallback), class_map (H,W) int, classifier ('trained' | 'rule'), ckpt, seconds.
    """
    be = backends or real_backends()
    unknown = [m for m in methods if m not in METHOD_LABELS]
    if unknown:
        raise ValueError(f"unknown methods {unknown}; choose from {list(METHODS)}")
    hide = np.asarray(hide, bool)
    hm = hide & valid
    vis = ~hide & valid
    clf, clf_msg = _cached_load(be, "classifier", be.load_classifier, classifier_ckpt, root)
    out: Dict[str, Dict] = {}
    for m in methods:
        t0 = time.time()
        ck = fusion_ckpt if m == "fusion" else classifier_ckpt if m == "cloud_aware" else None
        try:
            if m == "cloud_aware":
                if clf is None:
                    out[m] = _empty(m, "unavailable", f"needs the trained classifier: {clf_msg}", classifier_ckpt)
                    continue
                probs = be.classify(clf, s1, s2, valid, ~hide)
                r = _empty(m, "ok", "", classifier_ckpt)
                r.update(probs=probs, class_map=probs.argmax(-1).astype(np.int32), classifier="trained")
            else:
                if m == "baseline":
                    fill = be.gaussian_fill(s2, vis)
                else:
                    fus, fus_msg = _cached_load(be, "fusion", be.load_fusion, fusion_ckpt, root)
                    if fus is None:
                        out[m] = _empty(m, "unavailable", fus_msg, fusion_ckpt)
                        continue
                    fill = be.fusion_fill(fus, s1, s2, valid, hide)
                fill = np.clip(np.asarray(fill, np.float32), 0, S2_SCALE)
                filled = np.where(hm[..., None], fill, s2).astype(np.float32)
                r = _empty(m, "ok", "", ck)
                r["filled"] = filled
                if clf is not None:
                    probs = be.classify(clf, s1, filled, valid, None)
                    r.update(probs=probs, class_map=probs.argmax(-1).astype(np.int32), classifier="trained")
                else:
                    r.update(class_map=np.asarray(be.rule_classify(s1, filled, valid), np.int32), classifier="rule",
                             message=f"trained classifier unavailable ({clf_msg}); rule-based classifier used")
        except Exception as exc:  # a method failing must not take the others down
            r = _empty(m, "error", f"{type(exc).__name__}: {exc}", ck)
        r["seconds"] = round(time.time() - t0, 3)
        out[m] = r
    return out


# ================================================================ scoring
def _psnr(mse: float) -> float:
    return float(10 * np.log10(S2_SCALE ** 2 / mse)) if mse > 0 else float("inf")


def score(results: Dict[str, Dict], s2_true: np.ndarray, valid: np.ndarray, hide: np.ndarray,
          labels: Optional[np.ndarray] = None) -> List[Dict]:
    """Table rows per method on the hidden pixels: reconstruction PSNR / RMSE (fills only, vs the real cloud-free
    optical, which exists because the clouds are synthetic) and mIoU / agreement vs Dynamic World labels."""
    from utils.visualization import class_fractions

    hm = np.asarray(hide, bool) & valid
    tgt = np.clip(s2_true, 0, S2_SCALE)
    rows = []
    for m, r in results.items():
        row = {"method": m, "label": r["label"], "status": r["status"], "classifier": r.get("classifier"),
               "psnr_hidden": None, "rmse_hidden": None, "miou_hidden": None, "agree_hidden": None,
               "miou_whole": None, "iou_hidden": None, "seconds": r.get("seconds")}
        if r["status"] == "ok":
            if r["filled"] is not None and hm.any():
                err2 = ((r["filled"] - tgt) ** 2).mean(-1)[hm]
                row["psnr_hidden"] = _psnr(float(err2.mean()))
                row["rmse_hidden"] = float(np.sqrt(err2.mean()))
            if labels is not None and r["class_map"] is not None:
                row.update(_label_scores(r["class_map"], labels, hm, valid))
            row["fractions_hidden"] = class_fractions(r["class_map"], hm) if hm.any() else None
        rows.append(row)
    return rows


def confusion(pred: np.ndarray, lab: np.ndarray, mask: np.ndarray, k: int = 5) -> np.ndarray:
    m = mask & (lab != 255)
    return np.bincount(lab[m].astype(np.int64) * k + pred[m].astype(np.int64), minlength=k * k).reshape(k, k)


def _miou(cm):
    tp = np.diag(cm).astype(float)
    union = cm.sum(0) + cm.sum(1) - tp
    present = cm.sum(1) > 0
    iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
    return (float(np.nanmean(iou[present])) if present.any() else None), [None if np.isnan(x) else float(x) for x in iou]


def _label_scores(class_map, labels, hm, valid):
    cm_h = confusion(class_map, labels, hm)
    cm_w = confusion(class_map, labels, valid)
    mh, iou = _miou(cm_h)
    mw, _ = _miou(cm_w)
    n = cm_h.sum()
    return {"miou_hidden": mh, "iou_hidden": iou, "miou_whole": mw,
            "agree_hidden": float(np.trace(cm_h) / n) if n else None, "cm_hidden": cm_h.tolist()}
