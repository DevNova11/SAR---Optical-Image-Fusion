"""Evaluate CRCD-Net fusion fills and land-cover pipelines under REAL clouds and shadows.

    python -I -u evaluation/real_cloud_eval.py --mode both --name rc1 \
        --fusion fusion/weights/exp/p2_crcdnet_s0.pt fusion/weights/exp/p2_crcdnet_s1.pt \
        --clf semantics/weights/exp/c01_p2_saropt_s0.pt --threads 4

Reads what data_tools/real_cloud_export.py wrote under data/real_clouds/ (train/val AOIs only). Two modes:

pairs       Real cloudy scenes. Input = the cloudy S2 acquisition at t (pairs/{aoi}_{t}_S2.tif, NOT cloud-masked)
            with its real cloud+shadow mask (masks/{aoi}_{t}_CLOUD.tif, band `hide`) and S1 near t. Target = the
            nearest clear S2 within +/-15 days (pairs/{aoi}_{t}_S2REF.tif, date t_ref); labels = Dynamic World at
            t_ref. Scored on the hidden (masked) pixels. Level name: "real".
            CAVEAT, reported in every output: the target is a DIFFERENT acquisition. Real change, phenology,
            illumination and haze between t and t_ref count as error for every method, so absolute numbers are
            lower than with synthetic masks; compare methods with each other. Each row records gap_days, and
            `visible_floor` (the cloudy scene's own visible pixels vs the reference) shows that floor. Undetected
            thin cloud or haze stays "visible" and contaminates the fills: that is part of the realism.
transplant  Real mask geometry on the existing clear scenes. Each clear scene of the split (data/) gets a real
            `hide` mask, from the same AOI when one exists, else from any train/val AOI (cropped/mirrored to fit).
            Target = the true clear optical (no time gap), exactly like fusion/eval_fusion.py but with real cloud
            and shadow shapes instead of rectangles. Level names: "transplant" (+ "transplant_d1"... with --draws).

Pipelines (both modes), mirroring evaluation/landcover_benchmark.py:
    gaussian | rule / trained:<clf>       Gaussian fill of the hidden pixels, then classify
    fusion:<ckpt> | rule / trained:<clf>  trained fusion fill, then classify
    nofill | trained:<clf>                no fill: the cloud-aware classifier gets optical marked missing + SAR
    true | rule / trained:<clf>           the clear optical (t_ref in pairs mode): upper bound, not a pipeline

Outputs (default logs/real_clouds/; results/real_clouds/ for test), readable by evaluation/stats.py:
    realcloud_eval_<mode>_<name>_<fusion>_<split>.json/.md   fusion/eval_fusion.py format, one per fusion checkpoint:
        per-scene rows {aoi, date, level, model/gaussian_fill/mean_fill: {psnr, ssim, rmse, sam_deg},
        downstream_cm} + real-cloud extras (gap_days, t_ref, cloud/shadow share of the hidden pixels, mask source,
        visible_floor)          -> python -I evaluation/stats.py <file> --level real
    realcloud_benchmark_<mode>_<name>_<split>.json/.md       landcover_benchmark format ({"raw", "aggregate"}):
        per-scene {aoi, date, level, hidden: {pipeline: 5x5 cm}, whole: {...}}
                                -> python -I evaluation/stats.py <file> --level transplant

Split guard: val (default) and the P2 "select" slice. --split test refuses without --phase5-confirmed, before
any file is opened. The export never writes test AOIs, so in practice test only works in transplant mode with
train/val masks, and only in Phase 5. Masks are only ever read from train/val AOIs.
CPU: one scene is a few seconds per checkpoint; use --threads, --aois and --max-scenes for small runs.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import re
import sys
import time
import warnings
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from data_tools import real_cloud_export as RCE  # noqa: E402  (naming/band constants only; no ee import)
from fusion import eval_fusion as EF  # noqa: E402
from fusion import metrics as M  # noqa: E402
from fusion import train_fusion as TF  # noqa: E402

CLASS_NAMES = EF.CLASS_NAMES
FILLS = ["model", "gaussian_fill", "mean_fill"]
DOWNSTREAM = ["true_optical", "model", "gaussian_fill", "mean_fill", "cloud_masked_sar_fallback"]
DEFAULT_CLF = os.path.join(PROJECT_ROOT, "semantics", "weights", "classifier_dw.pt")
REAL_DIR = RCE.OUT_DIR
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
MIN_HIDDEN_PX = 100
COVER_BINS = [("cover_lt35", 0.0, 0.35), ("cover_35_60", 0.35, 0.60), ("cover_ge60", 0.60, 1.01)]
GAP_BINS = [("gap_le5d", 0, 6), ("gap_6_10d", 6, 11), ("gap_gt10d", 11, 10**6)]  # |days|, [lo, hi)
TIME_GAP_CAVEAT = ("pairs mode: the target is the nearest clear acquisition (t_ref), not the hidden pixels of date t. "
                   "Real change, phenology, illumination and haze between t and t_ref count as error for every method; "
                   "compare methods, not absolute numbers. visible_floor = the cloudy scene's visible pixels vs the "
                   "reference. S2 is one acquisition and S1 a 1-3 scene median, unlike the +/-45-day training composites.")
TRANSPLANT_CAVEAT = ("transplant mode: real cloud+shadow mask SHAPES on clear scenes; the hidden pixels are clean "
                     "(no haze, no real shadow darkening, no mask errors in the visible part).")


def _sibling(name: str):
    """Import evaluation/<name>.py by path (skips evaluation/__init__, which loads the provenance stack)."""
    full = f"_crcd_eval_{name}"
    if full not in sys.modules:
        spec = importlib.util.spec_from_file_location(full, os.path.join(HERE, f"{name}.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[full] = mod
        spec.loader.exec_module(mod)
    return sys.modules[full]


# ================================================================ split guard
def split_aois(split: str, phase5_confirmed: bool = False) -> List[str]:
    """AOIs to evaluate. Raises SystemExit for test without --phase5-confirmed BEFORE any data file is touched."""
    splits = TF.load_splits()
    if split == "test":
        if not phase5_confirmed:
            raise SystemExit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
        return list(splits["test"])
    if split == "val":
        aois = list(splits["val"])
    elif split == "select":
        from fusion.protocol import load_selection

        aois = load_selection()
    else:
        raise SystemExit(f"unknown split {split!r}: use val, select (or test with --phase5-confirmed)")
    leak = sorted(set(aois) & set(splits["test"]))
    if leak:
        raise ValueError(f"split {split} overlaps the frozen test AOIs {leak}")
    return aois


def mask_pool_aois() -> List[str]:
    """AOIs whose real masks may be transplanted: train + val. Never test (they are never exported anyway)."""
    s = TF.load_splits()
    test = set(s["test"])
    return [a for a in s["train"] + s["val"] if a not in test]


def restrict(aois: Sequence[str], only: Optional[Sequence[str]]) -> List[str]:
    if not only:
        return list(aois)
    bad = sorted(set(only) - set(aois))
    if bad:
        raise SystemExit(f"--aois not in the selected split: {bad}")
    return [a for a in aois if a in set(only)]


# ================================================================ reading the exports
def read_mask(path: str) -> Dict:
    """masks/{aoi}_{t}_CLOUD.tif -> {'hide', 'cloud', 'shadow', 'valid'} (H, W) bool + 'tags', 'transform', 'crs'."""
    import rasterio

    with rasterio.open(path) as src:
        arr = src.read()
        names = list(src.descriptions or ())
        tags, transform, crs = src.tags(), src.transform, src.crs
    if not names or any(n is None for n in names):
        names = list(RCE.MASK_BANDS)
    idx = {n: i for i, n in enumerate(names)}
    band = lambda n: arr[idx[n]]  # noqa: E731
    return {"hide": band("hide") == 1, "cloud": band("cloud") == 1, "shadow": band("shadow") == 1,
            "valid": band("hide") != RCE.MASK_NODATA, "tags": tags, "transform": transform, "crs": crs}


def list_masks(masks_dir: str, aois: Sequence[str]) -> Dict[str, List[Tuple[str, str]]]:
    """aoi -> [(date, path)] sorted by date, for the given AOIs only."""
    keep, out = set(aois), {}
    if not os.path.isdir(masks_dir):
        return out
    for fn in sorted(os.listdir(masks_dir)):
        m = re.fullmatch(r"(.+)_(\d{4}-\d{2}-\d{2})" + re.escape(RCE.SUFFIX["mask"]), fn)
        if m and m.group(1) in keep:
            out.setdefault(m.group(1), []).append((m.group(2), os.path.join(masks_dir, fn)))
    return out


def fit_mask(mask: np.ndarray, shape: Tuple[int, int], rng: Optional[np.random.Generator] = None) -> np.ndarray:
    """A mask of another grid fitted to `shape`: mirrored to cover it, then a random crop. Same shape: unchanged."""
    h, w = shape
    if mask.shape == (h, w):
        return mask.copy()
    big = np.pad(mask, ((0, max(0, h - mask.shape[0])), (0, max(0, w - mask.shape[1]))), mode="symmetric")
    rng = rng or np.random.default_rng(0)
    y = int(rng.integers(0, big.shape[0] - h + 1))
    x = int(rng.integers(0, big.shape[1] - w + 1))
    return big[y:y + h, x:x + w].copy()


def _tag(tags: Dict, key: str, cast=str, default=None):
    v = tags.get(key)
    if v is None:
        return default
    try:
        return cast(v)
    except (TypeError, ValueError):
        return default


def load_pair_items(real_dir: str, aois: Sequence[str], max_scenes: Optional[int] = None, log: Callable = print) -> List[Dict]:
    """Real cloudy/clear pairs as evaluation items. Cloudy S1+S2 go through the existing validated loader."""
    import rasterio

    from local_preprocessing import load_geotiff
    from validate_export import DataValidationError, validate_geotiff_pair

    pairs_dir, masks_dir = os.path.join(real_dir, "pairs"), os.path.join(real_dir, "masks")
    store = TF.load_store(pairs_dir, list(aois)) if os.path.isdir(pairs_dir) else {}
    items = []
    for aoi, t in sorted(store):
        if max_scenes and len(items) >= max_scenes:
            break
        s1, s2c, valid_c = store[(aoi, t)]
        ref_p, s2_p = RCE.pair_path(real_dir, aoi, t, "ref"), RCE.pair_path(real_dir, aoi, t, "s2")
        m_p = RCE.mask_path(real_dir, aoi, t)
        if not (os.path.exists(ref_p) and os.path.exists(m_p)):
            log(f"SKIP {aoi} {t}: missing {'reference' if not os.path.exists(ref_p) else 'mask'}")
            continue
        try:
            validate_geotiff_pair(s2_p, ref_p)  # same CRS / transform / shape, sane nodata
        except DataValidationError as exc:
            log(f"SKIP {aoi} {t}: reference {str(exc)[:100]}")
            continue
        ref = load_geotiff(ref_p)
        with rasterio.open(ref_p) as src:
            tags = src.tags()
        mk = read_mask(m_p)
        if mk["hide"].shape != valid_c.shape:
            log(f"SKIP {aoi} {t}: mask grid {mk['hide'].shape} != scene {valid_c.shape}")
            continue
        ref_valid = (ref != RCE.NODATA).all(-1) & np.isfinite(ref).all(-1)
        valid_in = valid_c & mk["valid"]
        valid = valid_in & ref_valid
        meta = {"t_ref": _tag(tags, "t_ref"), "gap_days": _tag(tags, "gap_days", int),
                "s2_index": _tag(tags, "s2_index"), "ref_index": _tag(tags, "ref_index"),
                "mask_source": f"{aoi}:{t}", "mask_same_aoi": True,
                "scene_hide_frac": _tag(mk["tags"], "hide_frac", float)}
        items.append({"aoi": aoi, "date": t, "level": "real", "s1": s1, "s2_in": s2c, "target": ref, "valid": valid,
                      "valid_in": valid_in, "hide": mk["hide"], "cloud": mk["cloud"], "shadow": mk["shadow"], "label_dir": pairs_dir,
                      "meta": meta, "visible_floor": True})
    return items


def load_transplant_items(data_dir: str, real_dir: str, aois: Sequence[str], pool_aois: Sequence[str],
                          draws: int = 1, seed: int = 0, pool: str = "same_then_any",
                          max_scenes: Optional[int] = None, log: Callable = print) -> List[Dict]:
    """Clear scenes of `aois` (from data/) with real masks transplanted from `pool_aois` (train+val only)."""
    test = set(TF.load_splits()["test"])
    if set(pool_aois) & test:
        raise ValueError(f"mask pool contains frozen test AOIs {sorted(set(pool_aois) & test)}")
    masks = list_masks(os.path.join(real_dir, "masks"), pool_aois)
    if not masks:
        return []
    store = TF.load_store(data_dir, list(aois))
    keys = sorted(store)[:max_scenes] if max_scenes else sorted(store)
    everything = [(a, d, p) for a in sorted(masks) for d, p in masks[a]]
    cache: Dict[str, Dict] = {}
    items = []
    for k in range(draws):
        level = "transplant" if k == 0 else f"transplant_d{k}"
        for i, (aoi, date) in enumerate(keys):
            s1, s2, valid = store[(aoi, date)]
            rng = np.random.default_rng(seed + 1000 * k + i)
            same = [(aoi, d, p) for d, p in masks.get(aoi, [])]
            cands = same if (same and pool != "any") else (everything if pool != "same" else [])
            if not cands:
                log(f"SKIP {aoi} {date}: no real mask for this AOI (pool={pool})")
                continue
            m_aoi, m_date, m_path = cands[int(rng.integers(len(cands)))]
            if m_path not in cache:
                cache[m_path] = read_mask(m_path)
            mk = cache[m_path]
            code = (mk["hide"] & mk["valid"]).astype(np.uint8) | (mk["cloud"].astype(np.uint8) << 1) | (mk["shadow"].astype(np.uint8) << 2)
            code = fit_mask(code, valid.shape, rng)
            items.append({"aoi": aoi, "date": date, "level": level, "s1": s1, "s2_in": s2, "target": s2,
                          "valid": valid, "hide": (code & 1).astype(bool), "cloud": (code & 2).astype(bool),
                          "shadow": (code & 4).astype(bool), "label_dir": data_dir,
                          "meta": {"mask_source": f"{m_aoi}:{m_date}", "mask_same_aoi": m_aoi == aoi,
                                   "gap_days": 0, "t_ref": date}, "visible_floor": False})
    return items


def item_labels(item: Dict) -> np.ndarray:
    from semantics.dw_labels import load_dw_labels

    lab = load_dw_labels(item["aoi"], item["date"], item["label_dir"], valid=item["valid"])
    return lab[0] if lab is not None else np.full(item["valid"].shape, 255, np.uint8)


# ================================================================ the evaluation loop (models injected as callables)
def fill_metrics(pred: np.ndarray, tgt: np.ndarray, m: np.ndarray, smap: Optional[np.ndarray] = None) -> Dict[str, float]:
    """PSNR/SSIM/RMSE/SAM on mask `m`, computed exactly as fusion/eval_fusion.evaluate_checkpoint does."""
    err2 = ((pred - tgt) ** 2).mean(-1)
    smap = EF.ssim_map(pred, tgt) if smap is None else smap
    return {"psnr": EF.psnr_from_mse(float(err2[m].mean())), "ssim": float(smap[m].mean()),
            "rmse": float(np.sqrt(err2[m].mean())), "sam_deg": M.sam(pred, tgt, m)}


def evaluate_items(items: Sequence[Dict], fusions: Dict[str, Callable], clfs: Dict[str, Callable],
                   rule: Optional[Callable] = None, primary_clf: Optional[str] = None,
                   labels_fn: Callable[[Dict], np.ndarray] = item_labels, log: Callable = print):
    """
    fusions: {stem: fn(s1, s2_in, valid, hide) -> (H, W, 4) reflectance}
    clfs:    {stem: fn(s1, s2x, valid, vis_opt=None) -> (H, W) class map}; primary_clf feeds the eval-format rows
    rule:    fn(s1, s2x, valid) -> class map (the rule-based classifier), or None to leave out the rule rows
    -> ({stem: [eval-format rows]}, [benchmark-format scenes])
    """
    primary = primary_clf or (next(iter(clfs)) if clfs else None)
    eval_rows: Dict[str, List[Dict]] = {s: [] for s in fusions}
    bench: List[Dict] = []
    for n, it in enumerate(items):
        # valid_in: where the INPUT (S1 + optical at t + mask) exists -> what models may see.
        # valid:    valid_in and the target exists -> what is scored. Identical in transplant mode.
        s1, s2_in, valid, hide = it["s1"], it["s2_in"], it["valid"], it["hide"]
        valid_in = it.get("valid_in", valid)
        hm = hide & valid
        if hm.sum() < MIN_HIDDEN_PX:
            log(f"  skip {it['aoi']} {it['date']} {it['level']}: {int(hm.sum())} hidden px")
            continue
        vis = ~hide & valid_in
        fill_m = hide & valid_in  # every masked input pixel is replaced, scored or not (no cloud values leak)
        tgt = np.clip(it["target"], 0, TF.S2_SCALE)
        lab = labels_fn(it)
        preds = {"gaussian_fill": np.clip(TF._gaussian_fill(s2_in, vis), 0, TF.S2_SCALE),
                 "mean_fill": np.broadcast_to(s2_in[vis].mean(0), s2_in.shape).astype(np.float32)}
        for stem, fn in fusions.items():
            preds[f"fusion:{stem}"] = np.clip(fn(s1, s2_in, valid_in, hide), 0, TF.S2_SCALE)
        smaps = {k: EF.ssim_map(p, tgt) for k, p in preds.items()}
        mets = {k: fill_metrics(p, tgt, hm, smaps[k]) for k, p in preds.items()}
        cls_acc = {}
        for k, p in preds.items():
            err2 = ((p - tgt) ** 2).mean(-1)
            cls_acc[k] = {"sse": [float(err2[hm & (lab == c)].sum()) for c in range(5)],
                          "ssim": [float(smaps[k][hm & (lab == c)].sum()) for c in range(5)],
                          "n": [int((hm & (lab == c)).sum()) for c in range(5)]}
        nh = float(hm.sum())
        base = {"aoi": it["aoi"], "date": it["date"], "level": it["level"], "hidden_frac": float(hm.mean()),
                "class_frac_hidden": [float(((lab == c) & hm).sum() / nh) for c in range(5)],
                "cloud_share_hidden": float((it["cloud"] & hm).sum() / nh),
                "shadow_share_hidden": float((it["shadow"] & hm).sum() / nh), **it["meta"]}
        if it.get("visible_floor"):
            # date-t vs date-t_ref difference on the CLEAR pixels; hidden pixels are set to the reference first so
            # cloud brightness inside the SSIM window does not count against the visible pixels next to it
            vm = ~hide & valid
            floor_img = np.where(hide[..., None] | ~valid[..., None], tgt, np.clip(s2_in, 0, TF.S2_SCALE))
            base["visible_floor"] = fill_metrics(floor_img, tgt, vm) if vm.sum() >= MIN_HIDDEN_PX else None

        # ---- classifiers: one prediction per (fill, classifier), shared by both output formats
        fill_x = lambda p: np.where(fill_m[..., None], p, s2_in).astype(np.float32)  # noqa: E731
        filled = {"gaussian": fill_x(preds["gaussian_fill"])}
        for stem in fusions:
            filled[f"fusion:{stem}"] = fill_x(preds[f"fusion:{stem}"])
        target_raw = it["target"]
        cmaps: Dict[str, np.ndarray] = {}
        if rule is not None:
            cmaps["true|rule"] = rule(s1, target_raw, valid)
            for f, x in filled.items():
                cmaps[f"{f}|rule"] = rule(s1, x, valid_in)
        for cname, cf in clfs.items():
            for f, x in filled.items():
                cmaps[f"{f}|trained:{cname}"] = cf(s1, x, valid_in)
            cmaps[f"true|trained:{cname}"] = cf(s1, target_raw, valid)
            cmaps[f"nofill|trained:{cname}"] = cf(s1, s2_in, valid_in, vis_opt=~hide)
        mean_map = clfs[primary](s1, fill_x(preds["mean_fill"]), valid_in) if (primary and fusions) else None
        if cmaps:
            bench.append({"aoi": it["aoi"], "date": it["date"], "level": it["level"], **{k: base[k] for k in (
                "hidden_frac", "gap_days", "t_ref", "mask_source") if k in base},
                "hidden": {k: EF.confusion(p, lab, hm).tolist() for k, p in cmaps.items()},
                "whole": {k: EF.confusion(p, lab, valid).tolist() for k, p in cmaps.items()}})

        for stem in fusions:
            rec = dict(base)
            rec["model"], rec["gaussian_fill"], rec["mean_fill"] = mets[f"fusion:{stem}"], mets["gaussian_fill"], mets["mean_fill"]
            rec["class_acc"] = {"model": cls_acc[f"fusion:{stem}"], "gaussian_fill": cls_acc["gaussian_fill"],
                                "mean_fill": cls_acc["mean_fill"]}
            if primary is not None:
                dmaps = {"true_optical": cmaps[f"true|trained:{primary}"],
                         "model": cmaps[f"fusion:{stem}|trained:{primary}"],
                         "gaussian_fill": cmaps[f"gaussian|trained:{primary}"], "mean_fill": mean_map,
                         "cloud_masked_sar_fallback": cmaps[f"nofill|trained:{primary}"]}
                rec["downstream_cm"] = {k: EF.confusion(v, lab, hm).tolist() for k, v in dmaps.items()}
            eval_rows[stem].append(rec)
        log(f"  {n + 1}/{len(items)} {it['aoi']} {it['date']} {it['level']} hidden {hm.mean():.0%}")
    return eval_rows, bench


# ================================================================ aggregation (eval_fusion format)
def _mean_metrics(rs: Sequence[Dict], key: str) -> Dict[str, float]:
    return {k: float(np.mean([r[key][k] for r in rs])) for k in rs[0][key]}


def _bin_name(x: float, bins) -> Optional[str]:
    return next((n for n, lo, hi in bins if lo <= x < hi), None)


def aggregate_eval(rows: Sequence[Dict], downstream: bool = True) -> Dict:
    out = {}
    for lv in sorted({r["level"] for r in rows}, key=lambda s: (s != "real", s != "transplant", s)):
        rs = [r for r in rows if r["level"] == lv]
        L = {"overall": {m: _mean_metrics(rs, m) for m in FILLS}}
        L["by_class"] = {}
        for m in FILLS:
            sse = np.sum([r["class_acc"][m]["sse"] for r in rs], 0)
            ss = np.sum([r["class_acc"][m]["ssim"] for r in rs], 0)
            npx = np.sum([r["class_acc"][m]["n"] for r in rs], 0)
            L["by_class"][m] = {CLASS_NAMES[c]: {"psnr": EF.psnr_from_mse(sse[c] / npx[c]) if npx[c] else None,
                                                 "ssim": float(ss[c] / npx[c]) if npx[c] else None,
                                                 "n_px": int(npx[c])} for c in range(5)}
        L["by_aoi"] = {a: {m: {k: float(np.mean([r[m][k] for r in rs if r["aoi"] == a])) for k in ("psnr", "ssim")}
                           for m in FILLS} for a in sorted({r["aoi"] for r in rs})}
        groups = [r["aoi"] for r in rs]
        L["bootstrap_model_vs_gaussian"] = {
            k: EF.bootstrap_gain(np.array([r["model"][k] - r["gaussian_fill"][k] for r in rs]), groups) for k in ("psnr", "ssim")}
        L["by_cover"] = _strata(rs, lambda r: _bin_name(r["hidden_frac"], COVER_BINS))
        gaps = [abs(r["gap_days"]) for r in rs if r.get("gap_days") is not None]
        if gaps and lv == "real":
            L["by_gap"] = _strata(rs, lambda r: None if r.get("gap_days") is None else _bin_name(abs(r["gap_days"]), GAP_BINS))
            L["time_gap_days"] = {"mean_abs": float(np.mean(gaps)), "median_abs": float(np.median(gaps)), "max_abs": int(max(gaps))}
        floors = [r["visible_floor"] for r in rs if r.get("visible_floor")]
        if floors:
            L["visible_floor"] = {k: float(np.mean([f[k] for f in floors])) for k in floors[0]}
        L["shadow_share_hidden"] = float(np.mean([r.get("shadow_share_hidden", 0.0) for r in rs]))
        L["mask_same_aoi_frac"] = float(np.mean([bool(r.get("mask_same_aoi", True)) for r in rs]))
        if downstream and all("downstream_cm" in r for r in rs):
            cms = {m: np.sum([r["downstream_cm"][m] for r in rs], 0) for m in DOWNSTREAM}
            L["downstream"] = {m: {"mIoU": EF.miou(cms[m])[0],
                                   "iou": [None if np.isnan(x) else float(x) for x in EF.miou(cms[m])[1]]} for m in DOWNSTREAM}
            L["downstream_bootstrap_model_vs_gaussian"] = EF.bootstrap_miou(rs, "model", "gaussian_fill")
        out[lv] = L
    return out


def _strata(rs, key_fn) -> Dict:
    out = {}
    for name in sorted({key_fn(r) for r in rs} - {None}):
        sub = [r for r in rs if key_fn(r) == name]
        out[name] = {"n": len(sub), **{m: {k: float(np.mean([r[m][k] for r in sub])) for k in ("psnr", "ssim")} for m in FILLS},
                     "psnr_gain_model_vs_gaussian": float(np.mean([r["model"]["psnr"] - r["gaussian_fill"]["psnr"] for r in sub]))}
    return out


def summarize_eval(res: Dict) -> str:
    lines = [f"# Real-cloud fusion eval ({res['mode']}): {res['ckpt']} on {res['split']}", "",
             f"Caveat: {res['caveat']}", "", EF.summarize(res)]
    for lv, L in res["levels"].items():
        lines.append(f"\n### {lv}: real-cloud strata")
        if "time_gap_days" in L:
            g = L["time_gap_days"]
            lines.append(f"- time gap |t_ref - t|: mean {g['mean_abs']:.1f} d, median {g['median_abs']:.1f} d, max {g['max_abs']} d")
        if "visible_floor" in L:
            f = L["visible_floor"]
            lines.append(f"- visible floor (cloudy scene's visible pixels vs reference): PSNR {f['psnr']:.2f}, SSIM "
                         f"{f['ssim']:.3f}, SAM {f['sam_deg']:.2f} deg. Fills cannot be judged much beyond this.")
        lines.append(f"- shadow share of hidden pixels: {L['shadow_share_hidden']:.1%}; masks from the same AOI: {L['mask_same_aoi_frac']:.0%}")
        for title, key in (("cover", "by_cover"), ("time gap", "by_gap")):
            if L.get(key):
                lines.append(f"\n| {title} | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |\n|---|---|---|---|---|---|---|")
                for b, r in L[key].items():
                    lines.append(f"| {b} | {r['n']} | {r['model']['psnr']:.2f} | {r['gaussian_fill']['psnr']:.2f} | "
                                 f"{r['psnr_gain_model_vs_gaussian']:+.2f} | {r['model']['ssim']:.3f} | {r['gaussian_fill']['ssim']:.3f} |")
    return "\n".join(lines)


# ================================================================ models -> callables
def build_fusions(paths: Sequence[str], device: str = "cpu") -> Dict[str, Tuple[Callable, Dict]]:
    out = {}
    for p in paths:
        model, ck = EF.load_fusion_model(p, device)
        norm = ck["norm"]
        out[os.path.splitext(os.path.basename(p))[0]] = (
            (lambda s1, s2, valid, hide, _m=model, _n=norm: TF._predict_scene(_m, _n, s1, s2, valid, hide, device)), ck)
    return out


def build_clfs(paths: Sequence[str], device: str = "cpu") -> Dict[str, Callable]:
    from semantics.train_classifier import predict_probs
    from semantics.trained_classifier import TrainedLandCoverClassifier

    out = {}
    for p in paths:
        c = TrainedLandCoverClassifier(p, device)
        out[os.path.splitext(os.path.basename(p))[0]] = (
            lambda s1, s2x, valid, vis_opt=None, _c=c: predict_probs(_c.model, _c.norm, s1, s2x, valid, vis_opt=vis_opt,
                                                                    zero_sar=not _c.use_sar, device=device).argmax(-1))
    return out


def build_rule() -> Callable:
    from semantics.land_cover_classifier import LandCoverClassifier

    rule = LandCoverClassifier()

    def pred(s1, s2x, valid):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return rule.predict(np.where(valid[..., None], s1, -20.0), np.where(valid[..., None], s2x, 0.0)).class_map

    return pred


# ================================================================ outputs
def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return _jsonable(o.tolist())
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def _write(path: str, obj=None, text: Optional[str] = None) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        if text is not None:
            f.write(text if text.endswith("\n") else text + "\n")
        else:
            json.dump(_jsonable(obj), f)
    os.replace(tmp, path)
    return path


def rel(p: str) -> str:
    try:
        return os.path.relpath(p, PROJECT_ROOT).replace("\\", "/")
    except ValueError:
        return p


def build_outputs(mode: str, split: str, eval_rows: Dict[str, List[Dict]], bench: List[Dict], fusion_ckpts: Dict,
                  fusion_paths: Sequence[str], clf_paths: Sequence[str], extra: Optional[Dict] = None):
    """-> ({stem: eval-format dict}, benchmark dict {'raw', 'aggregate'} or None, benchmark markdown)."""
    LB = _sibling("landcover_benchmark")
    caveat = TIME_GAP_CAVEAT if mode == "pairs" else TRANSPLANT_CAVEAT
    evals = {}
    for stem, rows in eval_rows.items():
        if not rows:
            continue
        ck = fusion_ckpts.get(stem, {})
        evals[stem] = {"ckpt": rel(next((p for p in fusion_paths if os.path.splitext(os.path.basename(p))[0] == stem), stem)),
                       "config": ck.get("config", {}) if isinstance(ck, dict) else {}, "split": split, "mode": mode,
                       "caveat": caveat, "n_scenes": len({(r["aoi"], r["date"]) for r in rows}),
                       "levels": aggregate_eval(rows), "scenes": rows, **(extra or {})}
    bench_out, md = None, ""
    if bench:
        levels = sorted({s["level"] for s in bench}, key=lambda s: (s != "real", s != "transplant", s))
        raw = {"split": split, "mode": mode, "caveat": caveat, "fusion": [rel(p) for p in fusion_paths],
               "clf": [rel(p) for p in clf_paths], "levels": levels, "scenes": bench, **(extra or {})}
        has_rule = any(k.endswith("|rule") for k in bench[0]["hidden"])
        agg = LB.aggregate(raw) if has_rule else {}
        bench_out = {"raw": raw, "aggregate": agg}
        md = (f"# Real-cloud land-cover benchmark ({mode})\n\nCaveat: {caveat}\n\n" + (LB.to_markdown(agg, raw) if agg else "")
              + ("\n\n" + _gap_note(bench) if mode == "pairs" else ""))
    return evals, bench_out, md


def _gap_note(bench: List[Dict]) -> str:
    gaps = [abs(s["gap_days"]) for s in bench if s.get("gap_days") is not None]
    return (f"Time gap |t_ref - t| over {len(gaps)} pairs: mean {np.mean(gaps):.1f} d, max {max(gaps)} d. "
            "Labels are Dynamic World at t_ref.") if gaps else ""


def save_outputs(out_dir: str, name: str, mode: str, split: str, evals: Dict, bench_out: Optional[Dict], md: str) -> List[str]:
    written = []
    for stem, res in evals.items():
        base = os.path.join(out_dir, f"realcloud_eval_{mode}_{name}_{stem}_{split}")
        written.append(_write(base + ".json", res))
        written.append(_write(base + ".md", text=summarize_eval(res)))
    if bench_out is not None:
        base = os.path.join(out_dir, f"realcloud_benchmark_{mode}_{name}_{split}")
        written.append(_write(base + ".json", bench_out))
        written.append(_write(base + ".md", text=md))
    return written


# ================================================================ CLI
def run_mode(mode: str, a, aois: Sequence[str], fusions, clfs, rule, log=print) -> List[str]:
    if mode == "pairs":
        items = load_pair_items(a.real_dir, aois, a.max_scenes, log)
        if not items:
            log(f"[pairs] no real-cloud pairs under {rel(os.path.join(a.real_dir, 'pairs'))} for {a.split} AOIs; "
                "run data_tools/real_cloud_export.py first")
            return []
    else:
        items = load_transplant_items(a.data_dir, a.real_dir, aois, mask_pool_aois(), a.draws, a.seed, a.mask_pool,
                                      a.max_scenes, log)
        if not items:
            log(f"[transplant] no real masks under {rel(os.path.join(a.real_dir, 'masks'))}; run the export first")
            return []
    log(f"[{mode}] {len(items)} scene-mask items")
    eval_rows, bench = evaluate_items(items, {s: f for s, (f, _) in fusions.items()}, clfs, rule, log=log)
    extra = {"real_dir": rel(a.real_dir), "mask_pool": a.mask_pool if mode == "transplant" else None,
             "draws": a.draws if mode == "transplant" else None, "seed": a.seed}
    evals, bench_out, md = build_outputs(mode, a.split, eval_rows, bench, {s: ck for s, (_, ck) in fusions.items()},
                                         a.fusion, a.clf, extra)
    written = save_outputs(a.out_dir, a.name, mode, a.split, evals, bench_out, md)
    for stem, res in evals.items():
        print(summarize_eval(res).encode("ascii", "replace").decode())
    if md:
        print(md.encode("ascii", "replace").decode())
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description="Fusion fills and land-cover pipelines under real clouds (see module doc).")
    ap.add_argument("--mode", default="both", choices=["pairs", "transplant", "both"])
    ap.add_argument("--name", required=True)
    ap.add_argument("--fusion", nargs="+", required=True, help="fusion checkpoints (CRCDNet / DualEncoderUNet / Flex)")
    ap.add_argument("--clf", nargs="+", default=[DEFAULT_CLF], help="single-date classifier checkpoints; the first "
                    "one feeds the downstream rows of the fusion-eval files")
    ap.add_argument("--split", default="val", choices=["val", "select", "test"])
    ap.add_argument("--phase5-confirmed", action="store_true")
    ap.add_argument("--aois", nargs="*", default=None, help="subset of the split's AOIs (smoke tests)")
    ap.add_argument("--max-scenes", type=int, default=0)
    ap.add_argument("--real-dir", default=REAL_DIR)
    ap.add_argument("--data-dir", default=DATA_DIR)
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--draws", type=int, default=1, help="transplant: masks per clear scene (extra levels)")
    ap.add_argument("--mask-pool", default="same_then_any", choices=["same", "any", "same_then_any"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args(argv)
    aois = restrict(split_aois(a.split, a.phase5_confirmed), a.aois)  # the test refusal happens here, first
    a.out_dir = a.out_dir or os.path.join(PROJECT_ROOT, "results" if a.split == "test" else "logs", "real_clouds")
    have_pairs = os.path.isdir(os.path.join(a.real_dir, "pairs"))
    have_masks = bool(list_masks(os.path.join(a.real_dir, "masks"), mask_pool_aois()))
    if not ((a.mode != "transplant" and have_pairs) or (a.mode != "pairs" and have_masks)):
        raise SystemExit(f"no real-cloud exports under {rel(a.real_dir)} for --mode {a.mode}: run "
                         "data_tools/real_cloud_export.py first (see docs/real_clouds.md)")
    if a.threads:
        import torch

        torch.set_num_threads(a.threads)
    t0 = time.time()
    fusions = build_fusions(a.fusion)
    clfs = build_clfs(a.clf)
    rule = build_rule()
    written = []
    for mode in (["pairs", "transplant"] if a.mode == "both" else [a.mode]):
        written += run_mode(mode, a, aois, fusions, clfs, rule)
    for p in written:
        print(f"saved {rel(p)}")
    if not written:
        raise SystemExit("nothing evaluated: no real-cloud exports found (see docs/real_clouds.md)")
    print(f"({time.time() - t0:.0f}s)")
    return written


if __name__ == "__main__":
    main()
