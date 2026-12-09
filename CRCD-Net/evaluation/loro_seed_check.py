"""Post-Phase 5 (2026-12-05): is the section Q model effect robust to the LORO model's seed?

Section Q (evaluation/loro_gap.py) compared the full Stage A model (seeds 0-2) with ONE LORO fold model per region
(seed 0), so the LORO side's seed spread was unmeasured. Seed-1 LORO fusion models were trained afterwards for the
folds that hold most unseen AOIs (same recipe as Stage D's D_loro_fus_<r>, only --seed 1; files
logs/postP5/loro_fus_s1_<region>.json). This script reads (no compute):
  logs/stageD/loro_fus_<region>.json          LORO model, seed 0, on its held-out region (LORO masks)
  logs/postP5/loro_fus_s1_<region>.json        LORO model, seed 1, same scenes and masks
  logs/postP5/loro_<full>_<region>.json        full Stage A model, seed k, same scenes and masks
for every region that has a seed-1 file, and reports on identical pixels:
  - LORO s1 vs LORO s0 (the LORO seed spread), on the unseen AOIs and on all held-out AOIs of those regions;
  - for each full seed k: full sk - LORO s1 and full sk - LORO s0, on the unseen AOIs of those regions.
Expected, fixed before the seed-1 runs finished: if the section Q effect is a training-coverage effect and not an
unlucky LORO seed, full - LORO s1 stays positive and of similar size to full - LORO s0.
Statistics as everywhere else (evaluation/stats.py, AOI-cluster bootstrap, Holm over this file's claims).
Train + val only; the test split is not read.

Added after seeing the per-AOI table of the first run (2026-12-05 ~20:45), so exploratory and without verdict words:
section Q.1's Spearman correlations (evaluation/loro_landscape.py, logs/postP5/loro_landscape.json) recomputed with
the LORO side averaged over seeds 0 and 1 where a seed-1 model exists (8 of the 10 unseen AOIs in the 3-fold run; the
other 2 keep seed 0). Reason: Q.1 read per-AOI effects against one LORO seed, and the LORO seed moves some AOIs by
much more than the full model's seed does. Reported whatever it shows.

Extended after seeing the 3-fold result (decided 2026-12-05 ~20:50): seed-1 models for northwest and western_ghats
as well, which hold the last 2 unseen AOIs (tn_coast holds none). The 3-fold output is kept as it was; the 5-fold run
writes to its own files. run() refuses to overwrite an output that was written for other regions.

Three LORO seeds (added 2026-12-09, after the seed-2 runs of experiments.md "the remaining LORO fusion seeds";
expectations written there at 2026-12-07 21:42, before any of those runs finished): with --three-seeds the LORO side
is seeds 0, 1 and 2 (logs/postP5/loro_fus_s2_<region>.json) for every region that has all three, and the claims are
  - LORO s2 vs LORO s0 and LORO s2 vs LORO s1 (unseen AOIs; all held-out AOIs);
  - for each full seed k: full sk - LORO s2, and full sk - the LORO mean (per scene, the mean PSNR of the 3 seeds);
plus, per AOI, each model's gain spread over its 3 seeds (max - min), described without a test.

    python -I evaluation/loro_seed_check.py --regions east_coast deccan_south gulf   # -> logs/postP5/loro_seed_check.{json,md}
    python -I evaluation/loro_seed_check.py --out-stem logs/postP5/loro_seed_check_5folds   # every region with a seed-1 model
    python -I evaluation/loro_seed_check.py --three-seeds   # -> logs/postP5/loro_seed_check_3seeds.{json,md}
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List, Optional, Sequence

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from evaluation import stats as S  # noqa: E402
from evaluation import loro_gap as G  # noqa: E402
from evaluation import loro_landscape as LL  # noqa: E402

FULL_NAMES = ("fullA_s0", "fullA_s1", "fullA_s2")
UNSEEN = ("val", "selection")


def regions_with(post_dir: str, name: str = "fus_s1", *more: str) -> List[str]:
    """Regions (in G.REGIONS order) that have a loro_<name>_<region>.json for every name given."""
    names = (name,) + more
    return [r for r in G.REGIONS if all(os.path.exists(os.path.join(post_dir, f"loro_{n}_{r}.json")) for n in names)]


def _rows(paths: Sequence[str]) -> List[Dict]:
    files = [G.load(p) for p in paths]
    return G.pooled_scenes(files)


def _check_same_pixels(pairs) -> None:
    for a, b in pairs:
        if abs(a["gaussian_fill"]["psnr"] - b["gaussian_fill"]["psnr"]) > 1e-6:
            raise ValueError(f"Gaussian fill differs for {(a['aoi'], a['date'])}: not the same pixels")


def compare(a_rows: List[Dict], b_rows: List[Dict], groups: Dict[str, str], keep_groups: Sequence[str], name: str,
            n_boot: int, seed: int) -> Optional[Dict]:
    pairs = [(a, b) for a, b in G.pair(a_rows, b_rows, check_masks=True) if groups.get(a["aoi"]) in keep_groups]
    if not pairs:
        return None
    _check_same_pixels(pairs)
    return S.compare_metric([a["model"]["psnr"] for a, _ in pairs], [b["model"]["psnr"] for _, b in pairs],
                            [a["aoi"] for a, _ in pairs], name, "psnr", n_boot, seed)


def analyse(loro0: List[Dict], loro1: List[Dict], fulls: Dict[str, List[Dict]], groups: Dict[str, str],
            n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED) -> Dict:
    test_free = all(groups.get(r["aoi"]) in ("val", "selection", "train") for r in loro0 + loro1)
    if not test_free:
        raise SystemExit("an AOI outside train + val appears in the LORO files")
    recs = []
    for label, gs in (("unseen (val + selection)", UNSEEN), ("all held-out AOIs", ("val", "selection", "train"))):
        r = compare(loro1, loro0, groups, gs, f"LORO s1 vs LORO s0, same pixels @ {label} [psnr]", n_boot, seed)
        if r:
            recs.append(r)
    for n, rows in fulls.items():
        for who, lr in (("LORO s1", loro1), ("LORO s0", loro0)):
            r = compare(rows, lr, groups, UNSEEN, f"{n} vs {who}, same pixels @ unseen (val + selection) [psnr]",
                        n_boot, seed)
            if r:
                recs.append(r)
    if not recs:
        raise SystemExit("nothing to compare")
    S.family_verdicts(recs)
    per_aoi: Dict[str, Dict] = {}
    for tag, rows in [("loro_s0", loro0), ("loro_s1", loro1)] + list(fulls.items()):
        for r in rows:
            if r["aoi"] not in {x["aoi"] for x in loro1}:
                continue
            a = per_aoi.setdefault(r["aoi"], {"group": groups.get(r["aoi"], "?"), "region": r.get("region", "")})
            a.setdefault(tag, []).append(G.gain(r))
    for a in per_aoi.values():
        for k, v in list(a.items()):
            if isinstance(v, list):
                a[k] = round(float(np.mean(v)), 4)
    return {"level": G.LEVEL, "records": recs, "per_aoi": per_aoi, "full_models": list(fulls)}


def landscape_sensitivity(per_aoi: Dict[str, Dict], landscape: Dict, tol: float = 2e-3,
                          seed_keys: Sequence[str] = ("loro_s0", "loro_s1")) -> Dict:
    """Q.1's correlations with effect = full - mean(LORO seeds in seed_keys) where an AOI has more than seed 0,
    else full - LORO s0.

    landscape: the loro_landscape.json report (rows with 'effect' per full seed vs LORO s0, delta_sim, delta_spec).
    Checks that its seed-0 effects match this file's per-AOI gains (same scenes, same pixels) before shifting them."""
    names = landscape["full_models"]
    rows = []
    for r in landscape["rows"]:
        a, shift = r["aoi"], 0.0
        p = per_aoi.get(a)
        ks = [k for k in seed_keys if p is not None and k in p]
        many = len(ks) > 1 and "loro_s0" in ks
        if many:
            for n in names:
                if abs((p[n] - p["loro_s0"]) - r["effect"][n]) > tol:
                    raise ValueError(f"{a}: loro_landscape effect {n} does not match the seed-check gains")
            shift = sum(p[k] for k in ks) / len(ks) - p["loro_s0"]
        eff = {n: round(r["effect"][n] - shift, 4) for n in names}
        rows.append(dict(r, effect=eff, effect_mean=round(sum(eff.values()) / len(eff), 4),
                         effect_mean_s0=r["effect_mean"], loro_seeds=len(ks) if many else 1))
    out = {"n_aois": len(rows), "n_two_loro_seeds": sum(r["loro_seeds"] == 2 for r in rows),
           "n_all_loro_seeds": sum(r["loro_seeds"] == len(seed_keys) for r in rows), "rows": rows}
    for x in ("delta_sim", "delta_spec"):
        if all(x in r for r in rows):
            out[x] = {"mean of seeds": LL.spearman(rows, x),
                      **{f"without {e} (mean of seeds)": LL.spearman(rows, x, exclude=[e]) for e in LL.SENSITIVITY}}
    return out


def markdown(rep: Dict) -> str:
    cols = ["loro_s0", "loro_s1"] + rep["full_models"]
    out = ["# Is the LORO-gap model effect robust to the LORO seed? (post hoc, train + val only)", "",
           f"Regions with a seed-1 LORO model: {', '.join(rep['regions'])}. Identical pixels (25 % cloud). "
           "Holm over the claims below.", "", S.to_markdown(rep["records"]), "",
           "## Per AOI (mean PSNR gain over the Gaussian fill, dB)", "",
           "| AOI | group | region | " + " | ".join(cols) + " |", "|---|---|---|" + "---|" * len(cols)]
    order = {"val": 0, "selection": 1, "train": 2}
    for a, r in sorted(rep["per_aoi"].items(), key=lambda kv: (order.get(kv[1]["group"], 3), kv[1]["region"], kv[0])):
        out.append(f"| {a} | {r['group']} | {r['region']} | "
                   + " | ".join(f"{r[c]:+.3f}" if c in r else "–" for c in cols) + " |")
    ls = rep.get("landscape_sensitivity")
    if ls:
        keys = [k for k in ("delta_sim", "delta_spec") if k in ls]
        out += ["", "## Section Q.1 with the LORO side averaged over seeds 0 and 1 (exploratory; added after seeing "
                "the table above)", "",
                f"{ls['n_two_loro_seeds']} of {ls['n_aois']} AOIs have two LORO seeds"
                + ("; the others keep seed 0. " if ls["n_two_loro_seeds"] < ls["n_aois"] else ". ")
                + "Spearman rho (two-sided p) of the mean-of-full-seeds effect against each similarity measure.", "",
                "| | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
        for row in ls[keys[0]]:
            out.append(f"| {row} | " + " | ".join(
                f"{ls[k][row]['spearman_rho']:+.2f} (p {ls[k][row]['p']:.2f})" if ls[k][row]["spearman_rho"] is not None
                else "n/a" for k in keys) + " |")
        out += ["", "| AOI | region | LORO seeds | delta_sim | delta_spec | effect vs LORO s0 | effect vs LORO mean |",
                "|---|---|---|---|---|---|---|"]
        for r in sorted(ls["rows"], key=lambda r: -r["effect_mean"]):
            out.append(f"| {r['aoi']} | {r['region']} | {r['loro_seeds']} | {r['delta_sim']:+.3f} | "
                       f"{r.get('delta_spec', float('nan')):+.3f} | {r['effect_mean_s0']:+.3f} | {r['effect_mean']:+.3f} |")
    return "\n".join(out) + "\n"


LORO_SEEDS = ("loro_s0", "loro_s1", "loro_s2")


def mean_rows(seed_rows: Sequence[List[Dict]]) -> List[Dict]:
    """Per scene, the mean model PSNR over several seeds' rows of the same scenes (masks and Gaussian fill must match)."""
    keyed = [{(r["aoi"], r["date"]): r for r in rows} for rows in seed_rows[1:]]
    out = []
    for r in seed_rows[0]:
        k = (r["aoi"], r["date"])
        if any(k not in kk for kk in keyed):
            raise ValueError(f"{k} is missing from one of the seeds")
        others = [kk[k] for kk in keyed]
        for o in others:
            if abs(o["hidden_frac"] - r["hidden_frac"]) > 1e-12:
                raise ValueError(f"masks differ for {k}: hidden_frac {r['hidden_frac']} vs {o['hidden_frac']}")
        _check_same_pixels([(r, o) for o in others])
        psnr = float(np.mean([r["model"]["psnr"]] + [o["model"]["psnr"] for o in others]))
        out.append(dict(r, model=dict(r["model"], psnr=psnr)))
    if sum(len(rows) for rows in seed_rows[1:]) != len(seed_rows[0]) * len(keyed):
        raise ValueError("the seeds do not hold the same scenes")
    return out


def _spread(vals: Sequence[float]) -> Dict:
    return {"range": round(float(max(vals) - min(vals)), 4), "sd": round(float(np.std(vals, ddof=1)), 4)}


def analyse_seeds(loros: Dict[str, List[Dict]], fulls: Dict[str, List[Dict]], groups: Dict[str, str],
                  n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED) -> Dict:
    """loros: {'loro_s0': rows, 'loro_s1': rows, 'loro_s2': rows} on the same scenes; fulls: {'fullA_s0': rows, ...}."""
    allrows = [r for rows in loros.values() for r in rows]
    if not all(groups.get(r["aoi"]) in ("val", "selection", "train") for r in allrows):
        raise SystemExit("an AOI outside train + val appears in the LORO files")
    l0, l1, l2 = (loros[k] for k in LORO_SEEDS)
    lmean = mean_rows([l0, l1, l2])
    recs = []
    for label, gs in (("unseen (val + selection)", UNSEEN), ("all held-out AOIs", ("val", "selection", "train"))):
        for other, rows in (("LORO s0", l0), ("LORO s1", l1)):
            r = compare(l2, rows, groups, gs, f"LORO s2 vs {other}, same pixels @ {label} [psnr]", n_boot, seed)
            if r:
                recs.append(r)
    for n, rows in fulls.items():
        for who, lr in (("LORO s2", l2), ("LORO mean of s0-s2", lmean)):
            r = compare(rows, lr, groups, UNSEEN, f"{n} vs {who}, same pixels @ unseen (val + selection) [psnr]",
                        n_boot, seed)
            if r:
                recs.append(r)
    if not recs:
        raise SystemExit("nothing to compare")
    S.family_verdicts(recs)
    per_aoi: Dict[str, Dict] = {}
    for tag, rows in list(loros.items()) + list(fulls.items()):
        for r in rows:
            a = per_aoi.setdefault(r["aoi"], {"group": groups.get(r["aoi"], "?"), "region": r.get("region", "")})
            a.setdefault(tag, []).append(G.gain(r))
    for a in per_aoi.values():
        for k, v in list(a.items()):
            if isinstance(v, list):
                a[k] = round(float(np.mean(v)), 4)
        a["loro_spread"] = _spread([a[k] for k in loros])
        a["full_spread"] = _spread([a[k] for k in fulls])
    spread = {}
    for label, gs in (("unseen", UNSEEN), ("all held-out", ("val", "selection", "train"))):
        xs = [a for a in per_aoi.values() if a["group"] in gs]
        spread[label] = {"n_aois": len(xs),
                         "loro_range_larger": sum(a["loro_spread"]["range"] > a["full_spread"]["range"] for a in xs),
                         "median_loro_range": round(float(np.median([a["loro_spread"]["range"] for a in xs])), 4),
                         "median_full_range": round(float(np.median([a["full_spread"]["range"] for a in xs])), 4)}
    return {"level": G.LEVEL, "records": recs, "per_aoi": per_aoi, "full_models": list(fulls),
            "loro_seeds": list(loros), "spread_summary": spread}


def markdown_seeds(rep: Dict) -> str:
    cols = list(rep["loro_seeds"]) + rep["full_models"]
    out = ["# The LORO-gap model effect with three LORO seeds (post hoc, train + val only)", "",
           f"Regions with LORO seeds 0, 1 and 2: {', '.join(rep['regions'])}. Identical pixels (25 % cloud). "
           "'LORO mean of s0-s2' is, per scene, the mean PSNR of the three LORO models. Holm over the claims below.", "",
           S.to_markdown(rep["records"]), "",
           "## Per AOI (mean PSNR gain over the Gaussian fill, dB; spread = max - min over each model's 3 seeds)", "",
           "| AOI | group | region | " + " | ".join(cols) + " | LORO spread | full spread |",
           "|---|---|---|" + "---|" * (len(cols) + 2)]
    order = {"val": 0, "selection": 1, "train": 2}
    for a, r in sorted(rep["per_aoi"].items(), key=lambda kv: (order.get(kv[1]["group"], 3), kv[1]["region"], kv[0])):
        out.append(f"| {a} | {r['group']} | {r['region']} | "
                   + " | ".join(f"{r[c]:+.3f}" if c in r else "–" for c in cols)
                   + f" | {r['loro_spread']['range']:.3f} | {r['full_spread']['range']:.3f} |")
    out += ["", "| AOIs | n | LORO spread larger | median LORO spread | median full spread |", "|---|---|---|---|---|"]
    for label, x in rep["spread_summary"].items():
        out.append(f"| {label} | {x['n_aois']} | {x['loro_range_larger']} | {x['median_loro_range']:.3f} | "
                   f"{x['median_full_range']:.3f} |")
    ls = rep.get("landscape_sensitivity")
    if ls:
        keys = [k for k in ("delta_sim", "delta_spec") if k in ls]
        out += ["", "## Section Q.1 with the LORO side averaged over seeds 0, 1 and 2 (exploratory)", "",
                f"{ls['n_all_loro_seeds']} of {ls['n_aois']} AOIs have three LORO seeds. Spearman rho (two-sided p) "
                "of the mean-of-full-seeds effect against each similarity measure.", "",
                "| | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
        for row in ls[keys[0]]:
            out.append(f"| {row} | " + " | ".join(
                f"{ls[k][row]['spearman_rho']:+.2f} (p {ls[k][row]['p']:.2f})" if ls[k][row]["spearman_rho"] is not None
                else "n/a" for k in keys) + " |")
    return "\n".join(out) + "\n"


def _guard_stem(stem: str, regions: Sequence[str]) -> None:
    if os.path.exists(stem + ".json"):
        with open(stem + ".json", encoding="utf-8") as fh:
            old = json.load(fh).get("regions")
        if old is not None and list(old) != list(regions):
            raise SystemExit(f"{stem}.json was written for regions {old}, not {list(regions)}: "
                             "pass another --out-stem instead of overwriting it")


def run_seeds(full_names: Sequence[str] = FULL_NAMES, loro_dir: str = G.LORO_DIR, post_dir: str = G.POST_DIR,
              n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED, out_stem: Optional[str] = None,
              groups: Optional[Dict[str, str]] = None, landscape_path: Optional[str] = None) -> Dict:
    """The three-seed check on every region that has LORO seeds 1 and 2 (seed 0 is Stage D's file)."""
    regions = regions_with(post_dir, "fus_s1", "fus_s2")
    if not regions:
        raise SystemExit(f"no region has both loro_fus_s1_<region>.json and loro_fus_s2_<region>.json in {post_dir}")
    stem = out_stem or os.path.join(post_dir, "loro_seed_check_3seeds")
    _guard_stem(stem, regions)
    loros = {"loro_s0": _rows([os.path.join(loro_dir, f"loro_fus_{r}.json") for r in regions]),
             "loro_s1": _rows([os.path.join(post_dir, f"loro_fus_s1_{r}.json") for r in regions]),
             "loro_s2": _rows([os.path.join(post_dir, f"loro_fus_s2_{r}.json") for r in regions])}
    fulls = {n: _rows([os.path.join(post_dir, f"loro_{n}_{r}.json") for r in regions]) for n in full_names}
    rep = analyse_seeds(loros, fulls, groups or G.groups_of(), n_boot, seed)
    rep["regions"] = regions
    lp = landscape_path or os.path.join(post_dir, "loro_landscape.json")
    if os.path.exists(lp):
        with open(lp, encoding="utf-8") as fh:
            rep["landscape_sensitivity"] = landscape_sensitivity(rep["per_aoi"], json.load(fh), seed_keys=LORO_SEEDS)
    with open(stem + ".json", "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, default=float)
    with open(stem + ".md", "w", encoding="utf-8") as fh:
        fh.write(markdown_seeds(rep))
    return rep


def run(full_names: Sequence[str] = FULL_NAMES, loro_dir: str = G.LORO_DIR, post_dir: str = G.POST_DIR,
        n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED, out_stem: Optional[str] = None,
        groups: Optional[Dict[str, str]] = None, landscape_path: Optional[str] = None,
        regions: Optional[Sequence[str]] = None) -> Dict:
    have = regions_with(post_dir)
    if not have:
        raise SystemExit(f"no loro_fus_s1_<region>.json in {post_dir}")
    if regions is None:
        regions = have
    else:
        missing = [r for r in regions if r not in have]
        if missing:
            raise SystemExit(f"no seed-1 LORO file for {missing} in {post_dir}")
        regions = [r for r in G.REGIONS if r in regions]
    stem = out_stem or os.path.join(post_dir, "loro_seed_check")
    _guard_stem(stem, regions)
    loro0 = _rows([os.path.join(loro_dir, f"loro_fus_{r}.json") for r in regions])
    loro1 = _rows([os.path.join(post_dir, f"loro_fus_s1_{r}.json") for r in regions])
    fulls = {n: _rows([os.path.join(post_dir, f"loro_{n}_{r}.json") for r in regions]) for n in full_names}
    rep = analyse(loro0, loro1, fulls, groups or G.groups_of(), n_boot, seed)
    rep["regions"] = regions
    lp = landscape_path or os.path.join(post_dir, "loro_landscape.json")
    if os.path.exists(lp):
        with open(lp, encoding="utf-8") as fh:
            rep["landscape_sensitivity"] = landscape_sensitivity(rep["per_aoi"], json.load(fh))
    with open(stem + ".json", "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, default=float)
    with open(stem + ".md", "w", encoding="utf-8") as fh:
        fh.write(markdown(rep))
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n-boot", type=int, default=S.DEFAULT_N_BOOT)
    ap.add_argument("--seed", type=int, default=S.DEFAULT_SEED)
    ap.add_argument("--regions", nargs="+", default=None,
                    help="only these LORO regions (default: every region with a seed-1 file)")
    ap.add_argument("--out-stem", default=None, help="output path without extension (default logs/postP5/loro_seed_check)")
    ap.add_argument("--three-seeds", action="store_true",
                    help="LORO seeds 0, 1 and 2 on every region that has all three (default out: loro_seed_check_3seeds)")
    a = ap.parse_args(argv)
    if a.three_seeds:
        if a.regions:
            ap.error("--three-seeds uses every region with all three LORO seeds; --regions does not apply")
        print(markdown_seeds(run_seeds(n_boot=a.n_boot, seed=a.seed, out_stem=a.out_stem)))
        return
    print(markdown(run(n_boot=a.n_boot, seed=a.seed, regions=a.regions, out_stem=a.out_stem)))


if __name__ == "__main__":
    main()
