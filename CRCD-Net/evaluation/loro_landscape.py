"""Post-Phase 5, exploratory (2026-12-05): does land-cover similarity to the training AOIs explain the per-AOI LORO gap?

evaluation/loro_gap.py showed that on the 10 AOIs neither model trained on, the full Stage A model beats each LORO fold
model by +0.27 to +0.34 dB on identical pixels, and that centre distance to the nearest training AOI does not predict
which AOIs gain most. The open question (paper/results_discussion.md, Conclusion) is whether landscape type does: the
full model has seen training AOIs from the held-out AOI's own region, so it may have seen a similar landscape that the
LORO model has not.

Hypothesis and test, fixed before any number was computed (2026-12-05 ~17:00):
  - similarity of two AOIs = 1 - 0.5 * L1 distance between their Dynamic World class mixes (Forest, Agriculture,
    Urban, Bare Land, Water over all dates; evaluation/folds/aoi_meta.json), i.e. the histogram intersection, 0..1;
  - for each AOI a that neither model trained on: s_full = similarity to the most similar AOI the full model trained on
    (train minus the P2 selection slice); s_loro = the same for the AOIs that a's LORO fold model trained on (fold
    train minus the fold's selection slice);
  - primary predictor: delta_sim = s_full - s_loro (how much closer a landscape match only the full model saw);
  - primary test: Spearman(model effect, delta_sim) over the 10 AOIs, expected > 0, for each seed and for the
    per-AOI mean over the 3 seeds. Exploratory: no real/noise verdict; rho and its two-sided p are reported.
  - secondary, descriptive only: the AOI's water fraction, s_full and s_loro alone; and the primary test without
    nagarjuna_sagar (the largest per-AOI effect) and without dubai_islands_v2 (the known split leak).
At n = 10, |rho| must exceed about 0.65 for p < 0.05, so only a strong relationship can show.

Second measure, added AFTER seeing the class-mix result (so post hoc on post hoc), fixed before it was computed
(2026-12-05 ~17:00): the class mix gives the two largest effects (nagarjuna_sagar, jaisalmer_desert_town) a delta near
0, because a class fraction cannot tell an Indian reservoir from the Gulf sea, or desert sand from other bare land.
So each AOI is also described by the median of each input band (VV, VH, B2, B3, B4, B8) over all its valid pixels and
dates, z-scored per band across the 31 train + val AOIs; d = Euclidean distance in that space to the nearest AOI a
model trained on, and delta_spec = d_loro - d_full (> 0: only the full model saw a spectrally closer AOI). Expected:
Spearman(model effect, delta_spec) > 0. Reported whatever it shows, with the same sensitivity runs.

Reads (no model): logs/postP5/loro_gap_<full>.json, evaluation/folds/*.json, evaluation/splits.json,
evaluation/fusion_selection.json, and the S1/S2 GeoTIFFs of the 31 train + val AOIs (band medians are cached in
logs/postP5/loro_landscape_features.json). Train + val only; a test AOI is refused, and no test file is opened.

    python -I evaluation/loro_landscape.py     # -> logs/postP5/loro_landscape.{json,md}
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List, Optional, Sequence, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

REGIONS = ("gulf", "northwest", "east_coast", "deccan_south", "western_ghats", "tn_coast")
CLASSES = ("Forest", "Agriculture", "Urban", "Bare Land", "Water")
FOLD_DIR = os.path.join(ROOT, "evaluation", "folds")
POST_DIR = os.path.join(ROOT, "logs", "postP5")
FULL_NAMES = ("fullA_s0", "fullA_s1", "fullA_s2")
SENSITIVITY = ("nagarjuna_sagar", "dubai_islands_v2")
UNSEEN = ("val", "selection")
BANDS = ("VV", "VH", "B2", "B3", "B4", "B8")  # DATA_CONTRACT.md order: S1 [VV, VH], S2 [B2, B3, B4, B8]
NODATA = -9999.0
DATA_DIR = os.path.join(ROOT, "data")
FEATURES = os.path.join(POST_DIR, "loro_landscape_features.json")


def load(path: str) -> Dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def similarity(a: Sequence[float], b: Sequence[float]) -> float:
    """Histogram intersection of two class mixes (each normalised to sum 1): 1 = identical, 0 = no class in common."""
    if len(a) != len(b):
        raise ValueError("class mixes differ in length")
    sa, sb = float(sum(a)), float(sum(b))
    if sa <= 0 or sb <= 0:
        raise ValueError("empty class mix")
    return 1.0 - 0.5 * sum(abs(x / sa - y / sb) for x, y in zip(a, b))


def training_pools(fold_dir: str = FOLD_DIR, splits_path: str = os.path.join(ROOT, "evaluation", "splits.json"),
                   selection_path: str = os.path.join(ROOT, "evaluation", "fusion_selection.json")
                   ) -> Tuple[List[str], Dict[str, List[str]], Dict[str, List[str]]]:
    """(AOIs the full model trained on, {region: AOIs that fold's LORO model trained on}, {region: held-out AOIs})."""
    sp, sel = load(splits_path), set(load(selection_path)["selection"])
    full_train = [a for a in sp["train"] if a not in sel]
    fold_train, held = {}, {}
    test = set(sp["test"])
    for region in REGIONS:
        fold = load(os.path.join(fold_dir, f"loro_{region}.json"))
        fsel = set(load(os.path.join(fold_dir, f"loro_{region}_select.json")).get("selection", []))
        fold_train[region] = [a for a in fold["train"] if a not in fsel]
        held[region] = list(fold["val"])
        if test & (set(fold_train[region]) | set(held[region])):
            raise SystemExit(f"a test AOI appears in fold {region}")
    return full_train, fold_train, held


def nearest(a: str, pool: Sequence[str], meta: Dict[str, Dict]) -> Tuple[float, str]:
    best = max(((similarity(meta[a]["class_mix"], meta[b]["class_mix"]), b) for b in pool if b != a and b in meta),
               default=None)
    if best is None:
        raise ValueError(f"no training AOI with metadata for {a}")
    return best


def landscape_rows(reports: Dict[str, Dict], meta: Dict[str, Dict], full_train: Sequence[str],
                   fold_train: Dict[str, Sequence[str]], held: Dict[str, Sequence[str]]) -> List[Dict]:
    """One row per AOI that neither model trained on (group val or selection in the loro_gap reports)."""
    names = list(reports)
    rows = []
    for region in REGIONS:
        for a in held.get(region, []):
            per = [reports[n]["per_aoi"].get(a) for n in names]
            if any(p is None for p in per) or per[0]["group"] not in UNSEEN or a not in meta:
                continue
            s_full, nb_full = nearest(a, full_train, meta)
            s_loro, nb_loro = nearest(a, fold_train[region], meta)
            eff = {n: round(p["full_loro_masks"] - p["loro"], 4) for n, p in zip(names, per)}
            rows.append({"aoi": a, "region": region, "group": per[0]["group"],
                         "class_mix": [round(x, 3) for x in meta[a]["class_mix"]],
                         "water": round(meta[a]["class_mix"][CLASSES.index("Water")], 3),
                         "sim_full": round(s_full, 3), "nearest_full": nb_full,
                         "sim_loro": round(s_loro, 3), "nearest_loro": nb_loro,
                         "delta_sim": round(s_full - s_loro, 3),
                         "effect": eff, "effect_mean": round(sum(eff.values()) / len(eff), 4)})
    return rows


def aoi_dates(aoi: str, data_dir: str = DATA_DIR) -> List[str]:
    """Dates with an S2 file for exactly this AOI (a name that merely starts with it does not match)."""
    import re

    pat = re.compile(rf"^{re.escape(aoi)}_(\d{{4}}-\d{{2}}-\d{{2}})_S2\.tif$")
    return sorted(m.group(1) for m in map(pat.match, os.listdir(data_dir)) if m)


def band_medians(aoi: str, data_dir: str = DATA_DIR) -> List[float]:
    """Median of each band (BANDS order) over all valid pixels of all dates of one AOI."""
    import numpy as np
    import rasterio

    dates = aoi_dates(aoi, data_dir)
    if not dates:
        raise FileNotFoundError(f"no S2 files for {aoi} in {data_dir}")
    vals: List[List] = [[] for _ in BANDS]
    for d in dates:
        for sensor, idx in (("S1", (0, 1)), ("S2", (2, 3, 4, 5))):
            with rasterio.open(os.path.join(data_dir, f"{aoi}_{d}_{sensor}.tif")) as src:
                arr = src.read().astype(np.float64)
            if arr.shape[0] != len(idx):
                raise ValueError(f"{aoi}_{d}_{sensor}.tif has {arr.shape[0]} bands, expected {len(idx)}")
            for k, b in enumerate(idx):
                x = arr[k]
                vals[b].append(x[np.isfinite(x) & (x != NODATA)])
    return [float(np.median(np.concatenate(v))) for v in vals]


def spectral_features(aois: Sequence[str], data_dir: str = DATA_DIR, cache: Optional[str] = FEATURES,
                      test: Sequence[str] = ()) -> Dict[str, List[float]]:
    """Band medians per AOI, read once from data/ and cached. Refuses any test AOI before opening a file."""
    bad = set(test) & set(aois)
    if bad:
        raise SystemExit(f"test AOIs requested: {sorted(bad)}")
    feats = load(cache).get("medians", {}) if cache and os.path.exists(cache) else {}
    missing = [a for a in aois if a not in feats]
    for a in missing:
        feats[a] = [round(v, 6) for v in band_medians(a, data_dir)]
    if missing and cache:
        with open(cache, "w", encoding="utf-8") as fh:
            json.dump({"_note": "median of each band over all valid pixels and dates, train + val AOIs only "
                                "(evaluation/loro_landscape.py)", "bands": list(BANDS), "medians": feats}, fh, indent=1)
    return {a: feats[a] for a in aois}


def standardise(feats: Dict[str, Sequence[float]]) -> Dict[str, List[float]]:
    """z-score each band across the given AOIs (population SD; a constant band becomes 0)."""
    names = list(feats)
    nb = len(next(iter(feats.values())))
    mu = [sum(feats[a][j] for a in names) / len(names) for j in range(nb)]
    sd = [(sum((feats[a][j] - mu[j]) ** 2 for a in names) / len(names)) ** 0.5 for j in range(nb)]
    return {a: [(feats[a][j] - mu[j]) / sd[j] if sd[j] > 0 else 0.0 for j in range(nb)] for a in names}


def add_spectral(rows: List[Dict], z: Dict[str, Sequence[float]], full_train: Sequence[str],
                 fold_train: Dict[str, Sequence[str]]) -> None:
    """Adds d_full / d_loro (distance to the spectrally nearest training AOI of each model) and delta_spec in place."""
    def near(a, pool):
        return min((sum((x - y) ** 2 for x, y in zip(z[a], z[b])) ** 0.5, b) for b in pool if b != a and b in z)

    for r in rows:
        (d_full, nb_full), (d_loro, nb_loro) = near(r["aoi"], full_train), near(r["aoi"], fold_train[r["region"]])
        r.update(d_full=round(d_full, 3), nearest_full_spec=nb_full, d_loro=round(d_loro, 3),
                 nearest_loro_spec=nb_loro, delta_spec=round(d_loro - d_full, 3))


def spearman(rows: List[Dict], x: str, y: Optional[str] = None, exclude: Sequence[str] = ()) -> Dict:
    """Spearman rho and two-sided p of row[x] vs the model effect (row['effect'][y], or the 3-seed mean if y is None)."""
    from scipy.stats import spearmanr

    keep = [r for r in rows if r["aoi"] not in set(exclude)]
    xs = [r[x] for r in keep]
    ys = [r["effect_mean"] if y is None else r["effect"][y] for r in keep]
    if len(keep) < 3 or len(set(xs)) < 2 or len(set(ys)) < 2:
        return {"n_aois": len(keep), "spearman_rho": None, "p": None}
    res = spearmanr(xs, ys)
    return {"n_aois": len(keep), "spearman_rho": round(float(res.statistic), 3), "p": round(float(res.pvalue), 3)}


def analyse(reports: Dict[str, Dict], meta: Dict[str, Dict], pools,
            z: Optional[Dict[str, Sequence[float]]] = None) -> Dict:
    full_train, fold_train, held = pools
    rows = landscape_rows(reports, meta, full_train, fold_train, held)
    names = list(reports)
    primary = {n: spearman(rows, "delta_sim", n) for n in names}
    primary["mean of seeds"] = spearman(rows, "delta_sim")
    spectral = None
    if z is not None:
        add_spectral(rows, z, full_train, fold_train)
        spectral = {n: spearman(rows, "delta_spec", n) for n in names}
        spectral["mean of seeds"] = spearman(rows, "delta_spec")
        spectral.update({f"without {a} (mean of seeds)": spearman(rows, "delta_spec", exclude=[a])
                         for a in SENSITIVITY})
    return {
        "question": "does land-cover similarity to the training AOIs explain the per-AOI LORO model effect?",
        "predictor": "delta_sim = s_full - s_loro (histogram intersection of DW class mixes; see module docstring)",
        "full_models": names,
        "full_ckpts": {n: reports[n].get("full_ckpt") for n in names},
        "n_full_train": len(full_train),
        "n_fold_train": {r: len(v) for r, v in fold_train.items()},
        "rows": rows,
        "primary": primary,
        "sensitivity": {f"without {a}": spearman(rows, "delta_sim", exclude=[a]) for a in SENSITIVITY},
        "secondary": {k: spearman(rows, k) for k in ("water", "sim_full", "sim_loro")},
        "spectral": spectral,
        "spectral_predictor": "delta_spec = d_loro - d_full (Euclidean distance between z-scored band medians "
                              "VV, VH, B2, B3, B4, B8; post hoc on post hoc, see module docstring)",
        "note": "exploratory, post hoc, train + val only; 10 AOIs; no verdict words",
    }


def _fmt(d: Dict) -> str:
    if d.get("spearman_rho") is None:
        return f"n/a (n {d['n_aois']})"
    return f"{d['spearman_rho']:+.2f} (p {d['p']:.2f}, n {d['n_aois']})"


def markdown(rep: Dict) -> str:
    names = rep["full_models"]
    out = ["# LORO gap vs landscape similarity (exploratory, post hoc)", "",
           f"Question: {rep['question']}  ",
           f"Predictor: {rep['predictor']}.  ",
           "Model effect = full-model gain minus LORO-model gain over the Gaussian fill, same pixels (dB PSNR, "
           "from `loro_gap_<full>.json`). Train + val only; the test split is not read. "
           "10 AOIs: |rho| > ~0.65 is needed for p < 0.05.", "",
           "| AOI | group | region | water | nearest (full model) | s_full | nearest (LORO model) | s_loro | "
           "delta_sim | " + " | ".join(f"effect {n}" for n in names) + " |",
           "|---|---|---|---|---|---|---|---|---|" + "---|" * len(names)]
    for r in sorted(rep["rows"], key=lambda r: -r["delta_sim"]):
        out.append(f"| {r['aoi']} | {r['group']} | {r['region']} | {r['water']:.2f} | {r['nearest_full']} | "
                   f"{r['sim_full']:.2f} | {r['nearest_loro']} | {r['sim_loro']:.2f} | {r['delta_sim']:+.2f} | "
                   + " | ".join(f"{r['effect'][n]:+.2f}" for n in names) + " |")
    out += ["", "**Primary (fixed before computing): Spearman(model effect, delta_sim), expected > 0**", ""]
    out += [f"- {k}: {_fmt(v)}" for k, v in rep["primary"].items()]
    out += ["", "Sensitivity (mean of seeds):", ""] + [f"- {k}: {_fmt(v)}" for k, v in rep["sensitivity"].items()]
    out += ["", "Secondary, descriptive (mean of seeds vs the AOI's own value):", ""]
    out += [f"- {k}: {_fmt(v)}" for k, v in rep["secondary"].items()]
    if rep.get("spectral"):
        out += ["", "## Second measure: spectral distance (added after the class-mix result; post hoc on post hoc)", "",
                f"Predictor: {rep['spectral_predictor']}. Expected > 0.", "",
                "| AOI | nearest (full model) | d_full | nearest (LORO model) | d_loro | delta_spec | mean effect |",
                "|---|---|---|---|---|---|---|"]
        for r in sorted(rep["rows"], key=lambda r: -r["delta_spec"]):
            out.append(f"| {r['aoi']} | {r['nearest_full_spec']} | {r['d_full']:.2f} | {r['nearest_loro_spec']} | "
                       f"{r['d_loro']:.2f} | {r['delta_spec']:+.2f} | {r['effect_mean']:+.2f} |")
        out += [""] + [f"- {k}: {_fmt(v)}" for k, v in rep["spectral"].items()]
    return "\n".join(out) + "\n"


def run(names: Sequence[str] = FULL_NAMES, post_dir: str = POST_DIR, out_stem: Optional[str] = None,
        meta: Optional[Dict[str, Dict]] = None, pools=None, features: Optional[Dict[str, Sequence[float]]] = None,
        spectral: bool = True) -> Dict:
    reports = {n: load(os.path.join(post_dir, f"loro_gap_{n}.json")) for n in names}
    for n, r in reports.items():
        if r.get("excluded_aois"):
            raise ValueError(f"loro_gap_{n}.json is a sensitivity run (excluded {r['excluded_aois']}); use the full one")
    if meta is None:
        from evaluation import loro as L
        meta = L.load_meta()
    z = None
    if spectral:
        if features is None:
            test = load(os.path.join(ROOT, "evaluation", "splits.json"))["test"]
            features = spectral_features(sorted(meta), test=test)  # meta holds the 31 train + val AOIs only
        z = standardise(features)
    rep = analyse(reports, meta, pools or training_pools(), z)
    stem = out_stem or os.path.join(post_dir, "loro_landscape")
    with open(stem + ".json", "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1)
    with open(stem + ".md", "w", encoding="utf-8") as fh:
        fh.write(markdown(rep))
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--full", action="append", default=None, help="loro_gap names (default: fullA_s0..s2)")
    a = ap.parse_args(argv)
    print(markdown(run(a.full or FULL_NAMES)))


if __name__ == "__main__":
    main()
