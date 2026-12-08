"""Post-Phase 5 analysis (2026-12-05): why is the LORO reconstruction gain (+0.19 dB) smaller than val's (+0.67-0.72)?

Earlier evidence (docs/claims.md, "LORO vs val") was indicative only, because LORO and the val protocol hide different
pixels: both use fusion.eval_fusion.level_mask, but it is seeded by the scene's index in the store being scored.
This analysis removes that confound. It reads (no compute here):
  logs/stageD/loro_fus_<region>.json          each LORO fold model on its held-out region (LORO masks)
  logs/postP5/loro_<full>_<region>.json        the full Stage A model on the SAME held-out scenes and masks
                                               (made by: evaluation/loro.py eval --kind fusion --name <full> ...)
  logs/eval_<ckpt>_val.json                   the SAME full checkpoint on val (val-protocol masks); <ckpt> is read
                                               from the fold files, and a val file of another checkpoint is refused
and splits the gap into
  - a model effect: full model vs LORO model on the same pixels, on AOIs neither model trained on
    (the 6 val AOIs and the 4 P2 selection-slice AOIs, which the full model never trained on either; the slice did
    pick the full model's checkpoint, so the val-only rows are the cleanest);
  - a mask effect: the full model's gain on val under val masks vs under LORO masks (same scenes, other pixels).
For reference it also scores the full model on the 21 train AOIs it did train on (in sample; not a fair comparison).
Same statistics as everywhere else (evaluation/stats.py: AOI-cluster bootstrap, Holm over this file's family, the
real/suggestive/noise rule). Train + val only; the test split is not read. The LORO fold models exist for seed 0 only,
so running this for full-model seeds 0-2 varies the full side of the comparison, not the LORO side.

    python -I evaluation/loro_gap.py --full fullA_s0     # -> logs/postP5/loro_gap_fullA_s0.{json,md}
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from evaluation import stats as S  # noqa: E402

REGIONS = ("gulf", "northwest", "east_coast", "deccan_south", "western_ghats", "tn_coast")
LEVEL = "headline_25"
LORO_DIR = os.path.join(ROOT, "logs", "stageD")
POST_DIR = os.path.join(ROOT, "logs", "postP5")
LOGS = os.path.join(ROOT, "logs")


def load(path: str) -> Dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def ckpt_key(path: Optional[str]) -> Optional[str]:
    """'fusion\\weights\\stageA\\r2_..._s1.pt' -> 'r2_..._s1' (files written on Windows and POSIX compare equal)."""
    return os.path.splitext(os.path.basename(path.replace("\\", "/")))[0] if path else None


def val_eval_for(ckpt: Optional[str], logs: str = LOGS) -> str:
    """The val-protocol eval file of the same checkpoint the full-model fold files were made with."""
    if not ckpt:
        raise ValueError("the full-model fold files do not name their checkpoint; pass val_eval explicitly")
    return os.path.join(logs, f"eval_{ckpt}_val.json")


def groups_of(splits_path: str = os.path.join(ROOT, "evaluation", "splits.json"),
              selection_path: str = os.path.join(ROOT, "evaluation", "fusion_selection.json")) -> Dict[str, str]:
    """AOI -> 'val' | 'selection' (P2 selection slice: never trained on by the full model) | 'train' (trained on)."""
    sp, sel = load(splits_path), set(load(selection_path)["selection"])
    out = {a: "val" for a in sp["val"]}
    out.update({a: ("selection" if a in sel else "train") for a in sp["train"]})
    return out


def pooled_scenes(files: Sequence[Dict], level: str = LEVEL) -> List[Dict]:
    """Held-out scenes of all fold files at one level (each AOI is held out in exactly one fold)."""
    out = []
    for res in files:
        for s in res["scenes"]:
            if s["level"] == level:
                out.append(dict(s, region=res.get("region", "")))
    return sorted(out, key=lambda s: (s["aoi"], s["date"]))


def pair(a_rows: List[Dict], b_rows: List[Dict], check_masks: bool = True) -> List[Tuple[Dict, Dict]]:
    """Pair rows on (aoi, date). With check_masks, the hidden fraction must match exactly (same pixels by design)."""
    kb = {(r["aoi"], r["date"]): r for r in b_rows}
    out = []
    for r in a_rows:
        k = (r["aoi"], r["date"])
        if k not in kb:
            continue
        if check_masks and abs(r["hidden_frac"] - kb[k]["hidden_frac"]) > 1e-12:
            raise ValueError(f"masks differ for {k}: hidden_frac {r['hidden_frac']} vs {kb[k]['hidden_frac']}")
        out.append((r, kb[k]))
    return out


def gain(r: Dict, metric: str = "psnr") -> float:
    return r["model"][metric] - r["gaussian_fill"][metric]


def analyse(full_rows: List[Dict], loro_rows: List[Dict], val_rows: List[Dict], groups: Dict[str, str],
            n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED) -> Dict:
    pairs = pair(full_rows, loro_rows, check_masks=True)
    if not pairs:
        raise SystemExit("no common scenes between the full-model and LORO files")
    for f, l in pairs:  # the Gaussian fill does not depend on the model: a cheap check that the pixels match
        if abs(f["gaussian_fill"]["psnr"] - l["gaussian_fill"]["psnr"]) > 1e-6:
            raise ValueError(f"Gaussian fill differs for {(f['aoi'], f['date'])}: not the same pixels")
    sets = {"unseen (val + selection)": ("val", "selection"), "val": ("val",), "selection": ("selection",),
            "train (full model in sample)": ("train",)}
    recs = []
    for label, gs in sets.items():
        sub = [(f, l) for f, l in pairs if groups.get(f["aoi"]) in gs]
        if not sub:
            continue
        g = [f["aoi"] for f, _ in sub]
        for metric in ("psnr", "ssim_composite"):
            if not all(metric in f["model"] and metric in l["model"] for f, l in sub):
                continue
            recs.append(S.compare_metric([f["model"][metric] for f, _ in sub], [l["model"][metric] for _, l in sub], g,
                                         f"full vs LORO model, same pixels @ {label} [{metric}]", metric, n_boot, seed))
        if label == "unseen (val + selection)":
            for who, idx in (("full", 0), ("LORO", 1)):
                recs.append(S.compare_metric([p[idx]["model"]["psnr"] for p in sub],
                                             [p[idx]["gaussian_fill"]["psnr"] for p in sub], g,
                                             f"{who} model vs gaussian_fill, LORO masks @ {label} [psnr]", "psnr",
                                             n_boot, seed))
            cm = [(f, l) for f, l in sub if "downstream_cm" in f and "downstream_cm" in l]
            if cm:
                recs.append(S.compare_cm(np.array([f["downstream_cm"]["model"] for f, _ in cm], float),
                                         np.array([l["downstream_cm"]["model"] for _, l in cm], float),
                                         [f["aoi"] for f, _ in cm],
                                         f"downstream full fill vs LORO fill (fold's LORO classifier) @ {label} [mIoU]",
                                         "mIoU", n_boot, seed))
    # mask effect: the same full model on the same val scenes, val-protocol masks vs LORO masks
    vp = pair([r for r in val_rows if groups.get(r["aoi"]) == "val" and r.get("level", LEVEL) == LEVEL],
              [f for f, _ in pairs if groups.get(f["aoi"]) == "val"], check_masks=False)
    if vp:
        recs.append(S.compare_metric([gain(v) for v, _ in vp], [gain(f) for _, f in vp], [v["aoi"] for v, _ in vp],
                                     "full model gain over gaussian_fill: val masks vs LORO masks @ val [psnr]", "psnr",
                                     n_boot, seed))
    S.family_verdicts(recs)
    per_aoi = {}
    for f, l in pairs:
        a = per_aoi.setdefault(f["aoi"], {"group": groups.get(f["aoi"], "?"), "region": f.get("region", ""),
                                          "full_loro_masks": [], "loro": [], "full_val_masks": []})
        a["full_loro_masks"].append(gain(f))
        a["loro"].append(gain(l))
    for v, _ in vp:
        per_aoi[v["aoi"]]["full_val_masks"].append(gain(v))
    for a in per_aoi.values():
        for k in ("full_loro_masks", "loro", "full_val_masks"):
            a[k] = round(float(np.mean(a[k])), 4) if a[k] else None
    return {"level": LEVEL, "n_pairs": len(pairs), "n_val_mask_pairs": len(vp), "records": recs, "per_aoi": per_aoi}


def markdown(rep: Dict, full: str) -> str:
    lines = [f"# LORO vs val gap: full Stage A model (`{full}`) vs the LORO fold models", "",
             f"Post hoc (2026-12-05), train + val only. {rep['n_pairs']} held-out scenes paired on identical pixels "
             f"(25 % cloud); {rep['n_val_mask_pairs']} val scenes for the mask comparison. Holm over the claims below."
             + (f" Excluded AOIs: {', '.join(rep['excluded_aois'])}." if rep.get("excluded_aois") else "")
             + (f" Full checkpoint `{rep['full_ckpt']}`; val masks from `{rep['val_eval']}`." if rep.get("val_eval") else "")
             + " 'Unseen' = val + selection AOIs: neither model trained on them, but the selection slice picked the full"
             " model's checkpoint, so the val-only rows are the cleanest. The LORO fold models are one seed (0).", "",
             S.to_markdown(rep["records"]), "", "## Per AOI (mean PSNR gain over the Gaussian fill, dB)", "",
             "| AOI | group | LORO region | full model, val masks | full model, LORO masks | LORO model, LORO masks "
             "| nearest training AOI, full / LORO model (km) |",
             "|---|---|---|---|---|---|---|"]
    order = {"val": 0, "selection": 1, "train": 2}

    def f(x):
        return "–" if x is None else f"{x:+.3f}"

    def km(r):
        return f"{r['nearest_train_km_full']:.0f} / {r['nearest_train_km_loro']:.0f}" if "nearest_train_km_full" in r else ""

    for a, r in sorted(rep["per_aoi"].items(), key=lambda kv: (order.get(kv[1]["group"], 3), kv[1]["region"], kv[0])):
        lines.append(f"| {a} | {r['group']} | {r['region']} | {f(r['full_val_masks'])} | {f(r['full_loro_masks'])} "
                     f"| {f(r['loro'])} | {km(r)} |")
    dv = rep.get("distance_vs_effect")
    if dv:
        lines += ["", f"Exploratory: Spearman of the per-AOI model effect (full minus LORO gain) vs the extra distance to "
                      f"the LORO model's nearest training AOI = {dv['spearman_rho']:+.2f} (p {dv['p']:.2f}, "
                      f"{dv['n_aois']} AOIs)."]
    return "\n".join(lines) + "\n"


def training_distances(per_aoi: Dict[str, Dict], fold_dir: str = os.path.join(ROOT, "evaluation", "folds")) -> Dict:
    """Exploratory: for each AOI neither model trained on, the centre distance (km) to the nearest AOI each model DID
    train on: the full model's 21 (train minus the P2 selection slice) vs that fold's LORO training AOIs (fold train
    minus the fold's selection slice). Adds both distances to per_aoi in place; returns Spearman(effect, extra km)."""
    from scipy.stats import spearmanr

    from evaluation import loro as L

    meta = L.load_meta()
    sp = load(os.path.join(ROOT, "evaluation", "splits.json"))
    sel = set(load(os.path.join(ROOT, "evaluation", "fusion_selection.json"))["selection"])
    full_train = [a for a in sp["train"] if a not in sel]
    eff, delta = [], []
    for region in REGIONS:
        fold = load(os.path.join(fold_dir, f"loro_{region}.json"))
        fsel = set(load(os.path.join(fold_dir, f"loro_{region}_select.json")).get("selection", []))
        fold_train = [a for a in fold["train"] if a not in fsel]
        for a in fold["val"]:
            r = per_aoi.get(a)
            if r is None or r["group"] not in ("val", "selection") or a not in meta:
                continue
            c = (meta[a]["lat"], meta[a]["lon"])

            def near(pool):
                return round(min(L.haversine_km(c, (meta[b]["lat"], meta[b]["lon"])) for b in pool if b != a), 1)

            r["nearest_train_km_full"], r["nearest_train_km_loro"] = near(full_train), near(fold_train)
            eff.append(r["full_loro_masks"] - r["loro"])
            delta.append(r["nearest_train_km_loro"] - r["nearest_train_km_full"])
    if len(eff) < 3:
        return {}
    rho = spearmanr(eff, delta)
    return {"n_aois": len(eff), "spearman_rho": round(float(rho.statistic), 3), "p": round(float(rho.pvalue), 3),
            "note": "exploratory: model effect (full minus LORO gain) vs how much farther the LORO model's nearest "
                    "training AOI is"}


def run(full: str, loro: str = "fus", loro_dir: str = LORO_DIR, post_dir: str = POST_DIR, val_eval: Optional[str] = None,
        n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED, out_stem: Optional[str] = None,
        exclude: Sequence[str] = ()) -> Dict:
    full_files = [load(os.path.join(post_dir, f"loro_{full}_{r}.json")) for r in REGIONS]
    loro_files = [load(os.path.join(loro_dir, f"loro_{loro}_{r}.json")) for r in REGIONS]
    test = set(load(os.path.join(ROOT, "evaluation", "splits.json"))["test"])
    for res in full_files + loro_files:
        if test & {s["aoi"] for s in res["scenes"]}:
            raise SystemExit("a test AOI appears in a LORO file")
    ckpts = {ckpt_key(f.get("ckpt")) for f in full_files}
    if len(ckpts) != 1:
        raise ValueError(f"the {full} fold files come from different checkpoints: {sorted(map(str, ckpts))}")
    ckpt = ckpts.pop()
    val_eval = val_eval or val_eval_for(ckpt, LOGS)
    val = load(val_eval)
    if ckpt and val.get("ckpt") and ckpt_key(val["ckpt"]) != ckpt:  # the mask effect must compare one model with itself
        raise ValueError(f"{os.path.basename(val_eval)} is from {ckpt_key(val['ckpt'])}, the fold files from {ckpt}")
    ex = set(exclude)
    keep = lambda rows: [r for r in rows if r["aoi"] not in ex]  # noqa: E731
    rep = analyse(keep(pooled_scenes(full_files)), keep(pooled_scenes(loro_files)), keep(val["scenes"]),
                  groups_of(), n_boot, seed)
    rep["full_ckpt"] = ckpt
    rep["val_eval"] = os.path.relpath(val_eval, ROOT).replace(os.sep, "/")
    rep["excluded_aois"] = sorted(ex)
    rep["distance_vs_effect"] = training_distances(rep["per_aoi"])
    tag = "_without_" + "_".join(sorted(ex)) if ex else ""
    stem = out_stem or os.path.join(post_dir, f"loro_gap_{full}{tag}")
    with open(stem + ".json", "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, default=float)
    with open(stem + ".md", "w", encoding="utf-8") as fh:
        fh.write(markdown(rep, full))
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--full", required=True, help="name used with loro.py eval for the full model, e.g. fullA_s0")
    ap.add_argument("--loro", default="fus")
    ap.add_argument("--n-boot", type=int, default=S.DEFAULT_N_BOOT)
    ap.add_argument("--seed", type=int, default=S.DEFAULT_SEED)
    ap.add_argument("--exclude-aoi", action="append", default=[], metavar="AOI", help="sensitivity: drop an AOI")
    a = ap.parse_args(argv)
    rep = run(a.full, a.loro, n_boot=a.n_boot, seed=a.seed, exclude=a.exclude_aoi)
    print(markdown(rep, a.full))


if __name__ == "__main__":
    main()
