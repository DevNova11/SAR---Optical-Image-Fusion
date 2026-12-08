"""Stage D: leave-one-region-out (LORO) cross-validation over the 31 train+val AOIs of splits.json v2.

    python -I evaluation/loro.py meta        # AOI footprints + DW class mix -> evaluation/folds/aoi_meta.json (reads data/)
    python -I evaluation/loro.py build       # fold + selection files      -> evaluation/folds/loro_<region>[_select].json
    python -I evaluation/loro.py check       # partition / no-test / spatial-overlap checks, prints the fold table
    python -I -u evaluation/loro.py eval --kind fusion --ckpt fusion/weights/stageD/loro_fus_gulf.pt --region gulf \
        --name fus [--clf-ckpt semantics/weights/stageD/loro_clf_gulf.pt]
    python -I -u evaluation/loro.py eval --kind classifier --ckpt semantics/weights/stageD/loro_clf_gulf.pt --region gulf --name clf
    python -I evaluation/loro.py aggregate --name fus          # -> logs/stageD/loro_fus_summary.{json,md}

The 7 test AOIs are never part of any fold (the test split stays frozen until Phase 5 sign-off). Fold files are
read through fusion.protocol.load_fold_splits, which refuses any test AOI, and every loaded scene is re-checked.

Regions (6 folds, 3-7 AOIs each). Mapping by AOI centre (decoded from custom_<lat>p<..>_<lon>p<..> names, and read
from the S2 GeoTIFF bounds for the others; see aoi_meta.json), grouped by physiographic region:
    gulf           Dubai / UAE coast (4): 3 custom_25p* AOIs + dubai_islands_v2. Desert-coast urban, water, reclaimed bare.
    northwest      Thar desert + Punjab plains (4): thar_dunes, jaisalmer_desert_town, punjab_rural, ludhiana_city.
    east_coast     Telangana / coastal Andhra / Odisha, Godavari-Krishna basins + Chilika (7).
    deccan_south   Southern Deccan plateau, Bengaluru-Kolar-Mandya-Anantapur-Sandur (6).
    western_ghats  Kodagu-Nilgiris-Coimbatore, the forested Ghats and the Palakkad-gap towns at their foot (7).
    tn_coast       Coromandel coast: Cauvery delta + Chennai (3).
Rationale: (1) a fold must hold out a contiguous area whose landscape and acquisition geometry the model has not
seen, so neighbouring AOIs stay together; (2) every pair of AOIs whose footprints overlap or lie within 10 km
of each other is in the same region (check_spatial); this matters: custom_11p0100_76p9505 and
custom_11p0104_76p9499 are the same Coimbatore scene, and custom_25p2900_55p3400 / custom_25p3333_55p2681 (train)
overlap dubai_islands_v2 (val), a train/val leak in splits.json v2 that LORO removes; (3) folds of 3-7 AOIs.
Pure distance clustering (average/complete/Ward, k=6) gives one 16-AOI southern cluster and a 1-AOI Chilika fold,
so the southern block was split along physiography (plateau / Ghats / coast), Chilika joined the east coast
(its nearest neighbours) and the two 2-AOI north-western clusters were merged.

Selection slices (protocol P2 per fold): evaluation/fusion_selection.json's 4 AOIs where possible. A selection AOI
inside the held-out region is replaced by the fold-train AOI with the closest DW class mix (L1 over the 5 class
fractions; ties: more dates, then name), never by thar_dunes, chilika_lagoon or the demo/known-story AOIs (the
same AOIs fusion_selection.json keeps in training).

Fold evaluator: the held-out region's scenes, hidden pixels of fusion.eval_fusion.level_mask (same seeds, so
fusion and classifier folds score the same pixels).
    fusion      PSNR/SSIM/RMSE/SAM of the model vs the Gaussian fill (and mean fill), per scene; optionally the
                downstream confusion matrices with that fold's LORO classifier (true optical / model fill /
                Gaussian fill / no-fill), key names as in eval_fusion so evaluation/stats.py reads the files.
    classifier  mIoU + per-class IoU on hidden pixels: no fill (cloud-aware: optical marked missing) and the
                true-optical upper bound; plus clean-scene true-optical and SAR-only on all labelled pixels.
Scores are agreement with Dynamic World weak labels / reconstruction of synthetic-cloud pixels, not ground truth.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import sys
import time
from collections import OrderedDict
from typing import Dict, List, Optional

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def _common():
    import importlib.util

    if "_crcd_eval_stage_d_common" not in sys.modules:
        spec = importlib.util.spec_from_file_location("_crcd_eval_stage_d_common", os.path.join(HERE, "stage_d_common.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
    return sys.modules["_crcd_eval_stage_d_common"]


C = _common()

FOLD_DIR = os.path.join(HERE, "folds")
META_PATH = os.path.join(FOLD_DIR, "aoi_meta.json")
REGIONS_PATH = os.path.join(FOLD_DIR, "regions.json")
SPLITS_PATH = os.path.join(HERE, "splits.json")
SELECTION_PATH = os.path.join(HERE, "fusion_selection.json")
LEVELS = ["headline_25", "low_10", "medium_30", "high_60"]
BUFFER_KM = 10.0

REGIONS: "OrderedDict[str, List[str]]" = OrderedDict([
    ("gulf", ["custom_25p1181_55p1333", "custom_25p2900_55p3400", "custom_25p3333_55p2681", "dubai_islands_v2"]),
    ("northwest", ["jaisalmer_desert_town", "ludhiana_city", "punjab_rural", "thar_dunes"]),
    ("east_coast", ["chilika_lagoon", "chimakurthy_quarry", "custom_18p6600_81p2000", "godavari_delta", "guntur_city",
                    "nagarjuna_sagar", "telangana_rural"]),
    ("deccan_south", ["anantapur_city", "bengaluru_sarjapur", "custom_12p7400_77p8300", "kolar_town", "mandya_city",
                      "sandur_mining"]),
    ("western_ghats", ["bandipur_dry_forest", "custom_11p0100_76p9505", "custom_11p0104_76p6499", "custom_11p0104_76p9499",
                       "madikeri_forest_town", "nagarhole_forest", "ooty_town"]),
    ("tn_coast", ["cauvery_rural", "chennai_oragadam", "thanjavur_city"]),
])
RATIONALE = {
    "gulf": "Dubai/UAE coast; the only non-Indian region. Desert-coast urban, sea, reclaimed bare land.",
    "northwest": "Thar desert (bare dunes, Jaisalmer) + Punjab plains (cropland, Ludhiana); arid/irrigated NW India.",
    "east_coast": "Telangana, coastal Andhra and Odisha: Godavari-Krishna basins, Eastern Ghats forest, Chilika lagoon.",
    "deccan_south": "Southern Deccan plateau (Karnataka/Rayalaseema): Bengaluru, Kolar, Mandya, Anantapur, Sandur.",
    "western_ghats": "Kodagu-Nilgiris forests and the Coimbatore/Palakkad-gap towns at the foot of the Ghats.",
    "tn_coast": "Coromandel coast of Tamil Nadu: Cauvery delta paddy (Thanjavur) and the Chennai industrial belt.",
}
# kept in every fold's training set, like evaluation/fusion_selection.json does (never moved into a selection slice)
PROTECTED = {"thar_dunes", "chilika_lagoon", "bengaluru_sarjapur", "chimakurthy_quarry", "chennai_oragadam",
             "dubai_islands_v2"}


# ---------------------------------------------------------------- splits / meta
def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def official_splits(path: str = SPLITS_PATH) -> Dict[str, List[str]]:
    s = load_json(path)
    return {k: list(s[k]) for k in ("train", "val", "test")}


def cv_aois(splits=None) -> List[str]:
    """The 31 train+val AOIs that LORO may use (never test)."""
    s = splits or official_splits()
    return sorted(s["train"] + s["val"])


def name_coords(aoi: str):
    """custom_25p1181_55p1333 -> (25.1181, 55.1333); None for named AOIs."""
    m = re.match(r"custom_(\d+)p(\d+)_(\d+)p(\d+)$", aoi)
    return (float(f"{m.group(1)}.{m.group(2)}"), float(f"{m.group(3)}.{m.group(4)}")) if m else None


def compute_meta(data_dir: Optional[str] = None, splits=None) -> Dict:
    """AOI centre/bbox (from the first S2 GeoTIFF header) and DW class mix over all dates. Train+val AOIs ONLY."""
    import rasterio
    from rasterio.warp import transform_bounds

    from fusion.train_fusion import list_scenes
    from semantics.dw_labels import load_dw_labels

    data_dir = data_dir or C.DATA_DIR
    s = splits or official_splits()
    aois = cv_aois(s)
    C.assert_no_test(aois, "compute_meta")
    avail = list_scenes(data_dir)
    out = {}
    for aoi in aois:
        dates = avail.get(aoi, [])
        if not dates:
            raise SystemExit(f"no S1+S2 scenes for {aoi} in {data_dir}")
        with rasterio.open(os.path.join(data_dir, f"{aoi}_{dates[0]}_S2.tif")) as src:
            w, so, e, n = transform_bounds(src.crs, "EPSG:4326", *src.bounds)
        cnt = np.zeros(C.NUM_CLASSES)
        for d in dates:
            lab = load_dw_labels(aoi, d, data_dir)
            if lab is not None:
                y = lab[0]
                cnt += np.bincount(y[y != C.IGNORE].ravel(), minlength=C.NUM_CLASSES)[: C.NUM_CLASSES]
        out[aoi] = {"split": "train" if aoi in s["train"] else "val", "lat": round((so + n) / 2, 4),
                    "lon": round((w + e) / 2, 4), "bbox": [round(w, 4), round(so, 4), round(e, 4), round(n, 4)],
                    "n_dates": len(dates), "class_mix": [round(float(x), 4) for x in cnt / max(cnt.sum(), 1)],
                    "n_labelled_px": int(cnt.sum())}
    return {"_note": "Stage D LORO metadata, train+val AOIs of splits.json v2 only (test never read). bbox = "
                     "[west, south, east, north] in degrees from the first S2 GeoTIFF; class_mix = Dynamic World merged "
                     "classes " + "/".join(C.CLASS_NAMES) + " over all dates (min_prob 0.5).", "aois": out}


def load_meta(path: str = META_PATH) -> Dict[str, Dict]:
    return load_json(path)["aois"]


def haversine_km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def _buffered(bbox, km):
    w, s, e, n = bbox
    dlat = km / 111.0
    dlon = km / (111.0 * max(math.cos(math.radians((s + n) / 2)), 1e-6))
    return w - dlon, s - dlat, e + dlon, n + dlat


def bbox_near(b1, b2, km: float = BUFFER_KM) -> bool:
    """True if bbox b1 grown by `km` intersects b2 ([west, south, east, north] degrees)."""
    w, s, e, n = _buffered(b1, km)
    return not (e < b2[0] or b2[2] < w or n < b2[1] or b2[3] < s)


def region_of(regions=REGIONS) -> Dict[str, str]:
    return {a: r for r, aois in regions.items() for a in aois}


# ---------------------------------------------------------------- checks
def check_partition(regions=REGIONS, splits=None) -> None:
    s = splits or official_splits()
    all_aois = [a for aois in regions.values() for a in aois]
    if len(all_aois) != len(set(all_aois)):
        dup = sorted({a for a in all_aois if all_aois.count(a) > 1})
        raise ValueError(f"AOIs in more than one region: {dup}")
    bad = sorted(set(all_aois) & set(s["test"]))
    if bad:
        raise ValueError(f"test AOIs in LORO regions: {bad}")
    if sorted(all_aois) != cv_aois(s):
        raise ValueError(f"regions must cover exactly the train+val AOIs: missing "
                         f"{sorted(set(cv_aois(s)) - set(all_aois))}, extra {sorted(set(all_aois) - set(cv_aois(s)))}")


def check_spatial(meta, regions=REGIONS, km: float = BUFFER_KM) -> List[tuple]:
    """Every pair of AOIs within `km` of each other must share a region. Returns the near pairs (all same-region)."""
    reg = region_of(regions)
    names = sorted(meta)
    near, bad = [], []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if bbox_near(meta[a]["bbox"], meta[b]["bbox"], km):
                near.append((a, b))
                if reg.get(a) != reg.get(b):
                    bad.append((a, reg.get(a), b, reg.get(b)))
    if bad:
        raise ValueError(f"AOIs within {km} km in different regions (spatial leakage): {bad}")
    return near


def leak_notes_for_test_split(meta, splits=None, km: float = BUFFER_KM) -> List[str]:
    """Name-decoded test AOI centres that fall inside (or within km of) a train/val footprint. Reads names only."""
    s = splits or official_splits()
    notes = []
    for t in s["test"]:
        c = name_coords(t)
        if c is None:
            continue
        for a, m in sorted(meta.items()):
            if bbox_near(m["bbox"], [c[1], c[0], c[1], c[0]], km):
                inside = m["bbox"][0] <= c[1] <= m["bbox"][2] and m["bbox"][1] <= c[0] <= m["bbox"][3]
                notes.append(f"test AOI {t} (centre {c[0]}, {c[1]}) is {'INSIDE' if inside else 'within %g km of' % km} "
                             f"the footprint of {m['split']} AOI {a}")
    return notes


# ---------------------------------------------------------------- folds
def l1(a, b) -> float:
    return float(np.abs(np.asarray(a, float) - np.asarray(b, float)).sum())


def selection_for(region: str, fold_train: List[str], base_sel: List[str], meta, regions=REGIONS,
                  protected=PROTECTED) -> Dict:
    held = set(regions[region])
    pool = [a for a in sorted(fold_train) if a not in base_sel and a not in protected and a not in held]
    out, subs = [], {}
    for a in base_sel:
        if a not in held:
            out.append(a)
            continue
        cands = [c for c in pool if c not in out]
        if not cands:
            raise ValueError(f"no substitute available for {a} in fold {region}")
        best = min(cands, key=lambda c: (l1(meta[a]["class_mix"], meta[c]["class_mix"]), -meta[c]["n_dates"], c))
        subs[a] = {"by": best, "l1_class_mix": round(l1(meta[a]["class_mix"], meta[best]["class_mix"]), 4),
                   "reason": f"{a} is in the held-out region {region}"}
        out.append(best)
    return {"selection": out, "substituted": subs}


def slice_mix(aois, meta) -> List[float]:
    px = np.zeros(C.NUM_CLASSES)
    for a in aois:
        px += np.asarray(meta[a]["class_mix"]) * meta[a]["n_labelled_px"]
    return [round(float(x), 4) for x in px / max(px.sum(), 1)]


def build_folds(meta, splits=None, base_sel=None, regions=REGIONS) -> Dict[str, Dict]:
    """region -> {"fold": {...}, "select": {...}} (pure; nothing written)."""
    s = splits or official_splits()
    base_sel = base_sel or list(load_json(SELECTION_PATH)["selection"])
    check_partition(regions, s)
    out = OrderedDict()
    for region, held in regions.items():
        train = [a for a in cv_aois(s) if a not in held]
        sel = selection_for(region, train, base_sel, meta, regions)
        fold = {"_note": f"Stage D LORO fold: hold out region '{region}' ({RATIONALE.get(region, '')}). Train = the other "
                         "train+val AOIs of splits.json v2; the 7 test AOIs are never included. The trainers carve the "
                         f"P2 selection slice (loro_{region}_select.json) out of this train list.",
                "region": region, "base_split": "v2", "train": train, "val": sorted(held)}
        select = {"_note": f"P2 checkpoint-selection slice for fold loro_{region}, carved out of that fold's train. "
                           "fusion_selection.json's 4 AOIs where possible; any inside the held-out region is replaced by "
                           "the fold-train AOI with the closest Dynamic World class mix (L1), never thar_dunes, "
                           "chilika_lagoon or a demo/known-story AOI.",
                  "base_split": "v2", "fold": f"loro_{region}", "selection": sel["selection"],
                  "substituted": sel["substituted"], "slice_class_mix": slice_mix(sel["selection"], meta),
                  "class_names": C.CLASS_NAMES}
        out[region] = {"fold": fold, "select": select}
    return out


def fold_paths(region: str, fold_dir: str = FOLD_DIR):
    return os.path.join(fold_dir, f"loro_{region}.json"), os.path.join(fold_dir, f"loro_{region}_select.json")


def write_folds(meta, fold_dir: str = FOLD_DIR, splits=None) -> List[str]:
    folds = build_folds(meta, splits)
    os.makedirs(fold_dir, exist_ok=True)
    written = []
    for region, d in folds.items():
        fp, sp = fold_paths(region, fold_dir)
        for path, obj in ((fp, d["fold"]), (sp, d["select"])):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(obj, f, indent=1)
            written.append(path)
    reg = region_of()
    summary = {"_note": "Stage D LORO regions over the 31 train+val AOIs (see evaluation/loro.py for the rationale).",
               "buffer_km": BUFFER_KM, "regions": {}, "near_pairs_same_region": check_spatial(meta),
               "test_split_notes": leak_notes_for_test_split(meta, splits)}
    for region, aois in REGIONS.items():
        others = [a for a in meta if reg[a] != region]
        dmin = min(haversine_km((meta[a]["lat"], meta[a]["lon"]), (meta[b]["lat"], meta[b]["lon"]))
                   for a in aois for b in others)
        summary["regions"][region] = {
            "aois": aois, "rationale": RATIONALE[region], "n_aois": len(aois), "n_scenes": sum(meta[a]["n_dates"] for a in aois),
            "from_val": [a for a in aois if meta[a]["split"] == "val"], "class_mix": slice_mix(aois, meta),
            "nearest_other_region_km": round(dmin, 1), "selection": folds[region]["select"]["selection"],
            "substituted": {k: v["by"] for k, v in folds[region]["select"]["substituted"].items()}}
    with open(REGIONS_PATH if fold_dir == FOLD_DIR else os.path.join(fold_dir, "regions.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    return written


def load_fold(region: str, fold_dir: str = FOLD_DIR) -> Dict[str, List[str]]:
    """Fold split via fusion.protocol.load_fold_splits (refuses test AOIs), re-checked against REGIONS."""
    from fusion.protocol import load_fold_splits

    if region not in REGIONS:
        raise SystemExit(f"unknown region {region!r}; choices {list(REGIONS)}")
    fp, _ = fold_paths(region, fold_dir)
    fold = load_fold_splits(fp)
    C.assert_no_test(fold["train"] + fold["val"], fp)
    if sorted(fold["val"]) != sorted(REGIONS[region]):
        raise ValueError(f"{fp}: held-out AOIs {fold['val']} do not match region {region}")
    return fold


def load_fold_store(region: str, data_dir: Optional[str] = None, fold_dir: str = FOLD_DIR):
    """Scenes of the held-out region (fusion.eval_fusion.load_eval_store only knows val/select)."""
    from fusion import train_fusion as TF

    fold = load_fold(region, fold_dir)
    store = TF.load_store(data_dir or C.DATA_DIR, fold["val"])
    C.assert_no_test({k[0] for k in store}, f"fold {region}")
    return fold, store


# ---------------------------------------------------------------- fold evaluation (cores take arrays: testable)
FILLS = ["model", "gaussian_fill", "mean_fill"]
FUSION_DOWNSTREAM = ["true_optical", "model", "gaussian_fill", "cloud_masked_sar_fallback"]


def run_fusion_eval(model, norm, store, levels=None, labels=None, clf=None, device="cpu") -> Dict:
    """Per-scene fusion metrics on hidden pixels (+ downstream CMs if clf=(model, norm, cfg, ctx) and labels)."""
    from fusion import train_fusion as TF
    from fusion.eval_fusion import level_mask

    levels = levels or LEVELS
    scenes = []
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        tgt = np.clip(s2, 0, TF.S2_SCALE)
        p_true = None
        for lv in levels:
            hide = level_mask(valid.shape, i, lv)
            hm = hide & valid
            if hm.sum() < 100:
                continue
            vis = ~hide & valid
            preds = {"model": C.fusion_predict(model, norm, s1, s2, valid, hide, device=device),
                     "gaussian_fill": C.gaussian_fill(s2, vis),
                     "mean_fill": np.broadcast_to(np.clip(s2[vis].mean(0), 0, TF.S2_SCALE), s2.shape).astype(np.float32)}
            rec = {"aoi": key[0], "date": key[1], "level": lv, "hidden_frac": float(hm.mean())}
            for m, p in preds.items():
                rec[m] = C.fusion_metrics(p, tgt, hm)
            if clf is not None and labels is not None:
                cm_, cn, ccfg, ctx = clf
                lab = labels[key]
                ex = ctx[key] if ctx is not None else None
                if p_true is None:
                    p_true = C.clf_probs(cm_, cn, ccfg, s1, s2, valid, extra=ex, device=device).argmax(-1)
                ds = {"true_optical": p_true,
                      "cloud_masked_sar_fallback": C.clf_probs(cm_, cn, ccfg, s1, s2, valid, vis_opt=~hide, extra=ex,
                                                                device=device).argmax(-1)}
                for m in ("model", "gaussian_fill"):
                    filled = np.where(hm[..., None], preds[m], s2).astype(np.float32)
                    ds[m] = C.clf_probs(cm_, cn, ccfg, s1, filled, valid, extra=ex, device=device).argmax(-1)
                rec["downstream_cm"] = {m: C.confusion(ds[m], lab, hm).tolist() for m in FUSION_DOWNSTREAM}
            scenes.append(rec)
    return {"scenes": scenes, "levels": summarize_fusion_levels(scenes)}


def summarize_fusion_levels(scenes) -> Dict:
    out = {}
    for lv in dict.fromkeys(r["level"] for r in scenes):
        rs = [r for r in scenes if r["level"] == lv]
        keys = list(rs[0]["model"])
        L = {"n_scenes": len(rs), "n_aois": len({r["aoi"] for r in rs}),
             "overall": {m: {k: float(np.mean([r[m][k] for r in rs])) for k in keys} for m in FILLS if m in rs[0]},
             "gain_model_vs_gaussian": {k: float(np.mean([r["model"][k] - r["gaussian_fill"][k] for r in rs])) for k in keys},
             "by_aoi": {a: {m: {k: float(np.mean([r[m][k] for r in rs if r["aoi"] == a])) for k in keys}
                            for m in ("model", "gaussian_fill")} for a in sorted({r["aoi"] for r in rs})}}
        if all("downstream_cm" in r for r in rs):
            L["downstream"] = {m: C.cm_summary(np.sum([r["downstream_cm"][m] for r in rs], 0)) for m in FUSION_DOWNSTREAM}
        out[lv] = L
    return out


def run_classifier_eval(model, norm, cfg, store, labels, ctx=None, levels=None, device="cpu") -> Dict:
    """Per-scene confusion matrices: hidden pixels (no fill vs true optical) and clean scenes (true optical, SAR only)."""
    from fusion.eval_fusion import level_mask

    levels = levels or LEVELS
    scenes = []
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        lab = labels[key]
        ex = ctx[key] if ctx is not None else None
        p_true = C.clf_probs(model, norm, cfg, s1, s2, valid, extra=ex, device=device).argmax(-1)
        p_sar = C.clf_probs(model, norm, cfg, s1, s2, valid, vis_opt=np.zeros_like(valid), extra=ex, device=device).argmax(-1)
        scenes.append({"aoi": key[0], "date": key[1], "level": "clean", "hidden_frac": 0.0,
                       "cm": {"true_optical": C.confusion(p_true, lab, valid).tolist(),
                              "sar_only": C.confusion(p_sar, lab, valid).tolist()}})
        for lv in levels:
            hide = level_mask(valid.shape, i, lv)
            hm = hide & valid
            if hm.sum() < 100:
                continue
            p_nf = C.clf_probs(model, norm, cfg, s1, s2, valid, vis_opt=~hide, extra=ex, device=device).argmax(-1)
            scenes.append({"aoi": key[0], "date": key[1], "level": lv, "hidden_frac": float(hm.mean()),
                           "cm": {"true_optical": C.confusion(p_true, lab, hm).tolist(),
                                  "no_fill": C.confusion(p_nf, lab, hm).tolist()}})
    return {"scenes": scenes, "levels": summarize_classifier_levels(scenes)}


def summarize_classifier_levels(scenes) -> Dict:
    out = {}
    for lv in dict.fromkeys(r["level"] for r in scenes):
        rs = [r for r in scenes if r["level"] == lv]
        conds = list(rs[0]["cm"])
        L = {"n_scenes": len(rs), "n_aois": len({r["aoi"] for r in rs}),
             "pooled": {c: C.cm_summary(np.sum([r["cm"][c] for r in rs], 0)) for c in conds},
             "by_aoi": {a: {c: C.miou(np.sum([r["cm"][c] for r in rs if r["aoi"] == a], 0))[0] for c in conds}
                        for a in sorted({r["aoi"] for r in rs})}}
        if "no_fill" in conds:
            L["gap_true_minus_nofill_mIoU"] = L["pooled"]["true_optical"]["mIoU"] - L["pooled"]["no_fill"]["mIoU"]
        out[lv] = L
    return out


def eval_fold(kind: str, ckpt: str, region: str, name: str, clf_ckpt: str = "", levels=None, data_dir=None,
              out_dir: str = C.OUT_DIR, device: str = "cpu") -> str:
    t0 = time.time()
    fold, store = load_fold_store(region, data_dir)
    if not store:
        raise SystemExit(f"no scenes loaded for region {region}")
    from semantics.train_classifier import context_for

    out = {"kind": kind, "name": name, "region": region, "ckpt": C.rel(ckpt), "held_out": fold["val"],
           "n_train_aois": len(fold["train"]), "n_scenes": len(store), "levels_order": levels or LEVELS,
           "note": "LORO fold evaluation on the held-out region (hidden pixels of fusion.eval_fusion.level_mask). "
                   "Agreement with Dynamic World / synthetic-cloud reconstruction, not ground truth."}
    if kind == "fusion":
        model, norm, cfg = C.load_fusion(ckpt, device)
        clf = labels = None
        if clf_ckpt:
            if os.path.exists(clf_ckpt):
                cm_, cn, ccfg = C.load_classifier(clf_ckpt, device)
                labels = C.labels_for(store, data_dir, ccfg.get("min_prob", 0.5))
                clf = (cm_, cn, ccfg, context_for(store, cn, ccfg))
                out["clf_ckpt"] = C.rel(clf_ckpt)
            else:
                print(f"WARNING: --clf-ckpt {clf_ckpt} not found; downstream skipped", flush=True)
                out["clf_ckpt_missing"] = C.rel(clf_ckpt)
        out["config"] = cfg
        out.update(run_fusion_eval(model, norm, store, levels, labels, clf, device))
    elif kind == "classifier":
        model, norm, cfg = C.load_classifier(ckpt, device)
        labels = C.labels_for(store, data_dir, cfg.get("min_prob", 0.5))
        out["config"] = cfg
        out.update(run_classifier_eval(model, norm, cfg, store, labels, context_for(store, norm, cfg), levels, device))
    else:
        raise SystemExit(f"--kind must be fusion or classifier, not {kind!r}")
    out["seconds"] = round(time.time() - t0)
    path = C.write_json(os.path.join(out_dir, f"loro_{name}_{region}.json"), out)
    print(f"saved {path} ({out['seconds']} s)", flush=True)
    return path


# ---------------------------------------------------------------- aggregate
def _fold_row(res, level) -> Dict:
    L = res["levels"].get(level)
    if L is None:
        return {}
    if res["kind"] == "fusion":
        row = {"n_scenes": L["n_scenes"], "n_aois": L["n_aois"]}
        for k in ("psnr", "ssim", "rmse", "sam_deg"):
            row[f"model_{k}"] = L["overall"]["model"][k]
            row[f"gauss_{k}"] = L["overall"]["gaussian_fill"][k]
            row[f"gain_{k}"] = L["gain_model_vs_gaussian"][k]
        for m, s in L.get("downstream", {}).items():
            row[f"mIoU_{m}"] = s["mIoU"]
        return row
    row = {"n_scenes": L["n_scenes"], "n_aois": L["n_aois"]}
    for c, s in L["pooled"].items():
        row[f"mIoU_{c}"] = s["mIoU"]
        for cls, v in s["iou"].items():
            row[f"iou_{c}_{cls}"] = v
    if "gap_true_minus_nofill_mIoU" in L:
        row["gap_true_minus_nofill"] = L["gap_true_minus_nofill_mIoU"]
    return row


def aggregate(name: str, in_dir: str = C.OUT_DIR, regions=REGIONS, stats_preview: bool = True) -> Dict:
    found, missing = OrderedDict(), []
    for r in regions:
        p = os.path.join(in_dir, f"loro_{name}_{r}.json")
        if os.path.exists(p):
            found[r] = load_json(p)
        else:
            missing.append(r)
    if not found:
        raise SystemExit(f"no fold files logs/stageD/loro_{name}_<region>.json found in {in_dir}")
    kinds = {v["kind"] for v in found.values()}
    if len(kinds) != 1:
        raise SystemExit(f"mixed kinds across folds: {kinds}")
    kind = kinds.pop()
    scenes = [dict(s, region=r) for r, res in found.items() for s in res["scenes"]]
    levels = list(dict.fromkeys(lv for res in found.values() for lv in res["levels"]))
    per_region = {lv: {r: _fold_row(res, lv) for r, res in found.items()} for lv in levels}
    across = {}
    for lv in levels:
        cols = sorted({c for row in per_region[lv].values() for c in row if c not in ("n_scenes", "n_aois")})
        across[lv] = {c: C.mean_std([row.get(c) for row in per_region[lv].values()]) for c in cols}
    pooled = summarize_fusion_levels(scenes) if kind == "fusion" else summarize_classifier_levels(scenes)
    out = {"kind": kind, "name": name, "regions_found": list(found), "regions_missing": missing,
           "n_aois": len({s["aoi"] for s in scenes}), "folds": {r: {"held_out": v["held_out"], "ckpt": v["ckpt"]}
                                                                for r, v in found.items()},
           "per_region": per_region, "across_folds_mean_std": across, "levels": pooled, "scenes": scenes,
           "note": "per_region = fold-level numbers; across_folds_mean_std = mean and sample std over folds; levels = "
                   "all held-out scenes pooled (each AOI is held out exactly once, so the pooled set covers all "
                   "31 train+val AOIs). scenes keep the eval_fusion per-scene format (fusion) for evaluation/stats.py; "
                   "classifier scenes carry per-scene confusion matrices under 'cm'."}
    if stats_preview and kind == "fusion" and len({s["aoi"] for s in scenes}) >= 2:
        try:
            st = C.sibling("stats")
            lv = "headline_25" if "headline_25" in levels else levels[0]
            recs = st.analyze_eval({"scenes": [s for s in scenes if s["level"] == lv]}, lv,
                                   downstream=any("downstream_cm" in s for s in scenes))
            out["stats_preview"] = {"level": lv, "records": st._jsonable(recs),
                                    "markdown": st.to_markdown(recs, f"LORO {name}, all held-out AOIs pooled ({lv})")}
        except Exception as exc:  # the preview must never fail the aggregate; Stage E reruns it anyway
            out["stats_preview"] = {"error": str(exc)[:300]}
    path = C.write_json(os.path.join(in_dir, f"loro_{name}_summary.json"), out)
    C.write_text(os.path.join(in_dir, f"loro_{name}_summary.md"), summary_markdown(out))
    print(f"saved {path}", flush=True)
    return out


def summary_markdown(res) -> str:
    f = C.fmt
    lv = "headline_25" if "headline_25" in res["per_region"] else next(iter(res["per_region"]))
    rows, acr, pooled = res["per_region"][lv], res["across_folds_mean_std"][lv], res["levels"][lv]
    ms = lambda c, nd=3, s=False: (f"{f(acr[c]['mean'], nd, s)} ± {f(acr[c]['std'], nd)}" if c in acr else "-")  # noqa: E731
    lines = [f"# LORO {res['name']} ({res['kind']}), {len(res['regions_found'])} folds, {res['n_aois']} held-out AOIs",
             f"Level {lv}. Missing folds: {res['regions_missing'] or 'none'}. Weak labels (Dynamic World) / synthetic "
             "clouds, not ground truth.", ""]
    if res["kind"] == "fusion":
        ds = any("mIoU_model" in r for r in rows.values())
        hdr = "| region | AOIs | scenes | model PSNR | Gauss PSNR | gain | model SSIM | Gauss SSIM | gain | RMSE | SAM |"
        if ds:
            hdr += " mIoU model fill | Gauss fill | no fill | true opt |"
        lines += [hdr, "|" + "---|" * (hdr.count("|") - 1)]
        for r, row in rows.items():
            s = (f"| {r} | {row['n_aois']} | {row['n_scenes']} | {f(row['model_psnr'], 2)} | {f(row['gauss_psnr'], 2)} | "
                 f"{f(row['gain_psnr'], 2, True)} | {f(row['model_ssim'])} | {f(row['gauss_ssim'])} | "
                 f"{f(row['gain_ssim'], 3, True)} | {f(row['model_rmse'], 4)} | {f(row['model_sam_deg'], 2)} |")
            if ds:
                s += "".join(f" {f(row.get('mIoU_' + m))} |" for m in ("model", "gaussian_fill", "cloud_masked_sar_fallback", "true_optical"))
            lines.append(s)
        s = (f"| **mean ± std over folds** | | | {ms('model_psnr', 2)} | {ms('gauss_psnr', 2)} | {ms('gain_psnr', 2, True)} | "
             f"{ms('model_ssim')} | {ms('gauss_ssim')} | {ms('gain_ssim', 3, True)} | {ms('model_rmse', 4)} | {ms('model_sam_deg', 2)} |")
        if ds:
            s += "".join(f" {ms('mIoU_' + m)} |" for m in ("model", "gaussian_fill", "cloud_masked_sar_fallback", "true_optical"))
        lines.append(s)
        o, g = pooled["overall"]["model"], pooled["gain_model_vs_gaussian"]
        lines.append(f"| **pooled ({pooled['n_scenes']} scenes)** | {pooled['n_aois']} | | {f(o['psnr'], 2)} | "
                     f"{f(pooled['overall']['gaussian_fill']['psnr'], 2)} | {f(g['psnr'], 2, True)} | {f(o['ssim'])} | "
                     f"{f(pooled['overall']['gaussian_fill']['ssim'])} | {f(g['ssim'], 3, True)} | {f(o['rmse'], 4)} | "
                     f"{f(o['sam_deg'], 2)} |" + ("".join(f" {f(pooled['downstream'][m]['mIoU'])} |" for m in
                     ("model", "gaussian_fill", "cloud_masked_sar_fallback", "true_optical")) if ds and "downstream" in pooled else ""))
        lines += ["", "PSNR gain over the Gaussian fill per cloud level (fold rows):",
                  "| region | " + " | ".join(res["per_region"]) + " |", "|---|" + "---|" * len(res["per_region"])]
        for r in rows:
            lines.append(f"| {r} | " + " | ".join(f(res["per_region"][l].get(r, {}).get("gain_psnr"), 2, True)
                                                   for l in res["per_region"]) + " |")
        if "markdown" in res.get("stats_preview", {}):
            lines += ["", "## Paired bootstrap preview (evaluation/stats.py, AOI clusters = all held-out AOIs)",
                      res["stats_preview"]["markdown"]]
    else:
        lines += ["| region | AOIs | scenes | no-fill mIoU (hidden) | true-optical mIoU (hidden) | gap | " +
                  " | ".join(f"no-fill {c}" for c in C.CLASS_NAMES) + " |", "|" + "---|" * (6 + len(C.CLASS_NAMES))]
        for r, row in rows.items():
            lines.append(f"| {r} | {row['n_aois']} | {row['n_scenes']} | {f(row.get('mIoU_no_fill'))} | "
                         f"{f(row.get('mIoU_true_optical'))} | {f(row.get('gap_true_minus_nofill'), 3, True)} | " +
                         " | ".join(f(row.get(f"iou_no_fill_{c}"), 2) for c in C.CLASS_NAMES) + " |")
        lines.append(f"| **mean ± std over folds** | | | {ms('mIoU_no_fill')} | {ms('mIoU_true_optical')} | "
                     f"{ms('gap_true_minus_nofill', 3, True)} | " + " | ".join(ms(f"iou_no_fill_{c}", 2) for c in C.CLASS_NAMES) + " |")
        p = pooled["pooled"]
        lines.append(f"| **pooled** | {pooled['n_aois']} | {pooled['n_scenes']} | {f(p['no_fill']['mIoU'])} | "
                     f"{f(p['true_optical']['mIoU'])} | {f(pooled.get('gap_true_minus_nofill_mIoU'), 3, True)} | " +
                     " | ".join(f(p['no_fill']['iou'][c], 2) for c in C.CLASS_NAMES) + " |")
        if "clean" in res["per_region"]:
            lines += ["", "Clean scenes, all labelled pixels:", "| region | true-optical mIoU | SAR-only mIoU |", "|---|---|---|"]
            for r, row in res["per_region"]["clean"].items():
                lines.append(f"| {r} | {f(row.get('mIoU_true_optical'))} | {f(row.get('mIoU_sar_only'))} |")
            ac = res["across_folds_mean_std"]["clean"]
            lines.append(f"| **mean ± std** | {f(ac['mIoU_true_optical']['mean'])} ± {f(ac['mIoU_true_optical']['std'])} | "
                         f"{f(ac['mIoU_sar_only']['mean'])} ± {f(ac['mIoU_sar_only']['std'])} |")
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI
def cmd_check(meta_path=META_PATH) -> None:
    s = official_splits()
    check_partition(REGIONS, s)
    meta = load_meta(meta_path)
    near = check_spatial(meta)
    folds = build_folds(meta, s)
    print(f"{len(REGIONS)} regions over {len(cv_aois(s))} train+val AOIs; no test AOI in any fold; "
          f"{len(near)} near/overlapping pairs, all within one region: {near}")
    for region, d in folds.items():
        fp, sp = fold_paths(region)
        on_disk = os.path.exists(fp) and load_json(fp)["train"] == d["fold"]["train"] and \
            os.path.exists(sp) and load_json(sp)["selection"] == d["select"]["selection"]
        print(f"  {region:14s} held out {len(d['fold']['val'])} AOIs, train {len(d['fold']['train'])} "
              f"(selection {d['select']['selection']}, substituted {list(d['select']['substituted']) or '-'}) "
              f"files {'OK' if on_disk else 'MISSING/STALE: run build'}")
    for n in leak_notes_for_test_split(meta, s):
        print("  NOTE:", n)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("meta")
    sub.add_parser("build")
    sub.add_parser("check")
    e = sub.add_parser("eval")
    e.add_argument("--kind", required=True, choices=["fusion", "classifier"])
    e.add_argument("--ckpt", required=True)
    e.add_argument("--region", required=True, choices=list(REGIONS))
    e.add_argument("--name", required=True, help="model tag: output logs/stageD/loro_<name>_<region>.json")
    e.add_argument("--clf-ckpt", default="", help="fusion only: classifier for downstream CMs (that fold's LORO classifier)")
    e.add_argument("--levels", default=",".join(LEVELS))
    e.add_argument("--threads", type=int, default=0)
    e.add_argument("--out-dir", default=C.OUT_DIR)
    g = sub.add_parser("aggregate")
    g.add_argument("--name", required=True)
    g.add_argument("--in-dir", default=C.OUT_DIR)
    a = ap.parse_args(argv)
    if a.cmd == "meta":
        meta = compute_meta()
        os.makedirs(FOLD_DIR, exist_ok=True)
        with open(META_PATH, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1)
        print(f"saved {META_PATH} ({len(meta['aois'])} AOIs)")
    elif a.cmd == "build":
        for p in write_folds(load_meta()):
            print("wrote", C.rel(p))
        cmd_check()
    elif a.cmd == "check":
        cmd_check()
    elif a.cmd == "eval":
        C.set_threads(a.threads)
        eval_fold(a.kind, a.ckpt, a.region, a.name, a.clf_ckpt, [x for x in a.levels.split(",") if x], out_dir=a.out_dir)
    elif a.cmd == "aggregate":
        aggregate(a.name, a.in_dir)


if __name__ == "__main__":
    main()
