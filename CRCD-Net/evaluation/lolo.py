"""Post hoc (2026-12-08; user: "do all these"): leave-one-LANDSCAPE-out (LOLO) folds and their gap analysis.

Why. Claims Q / Q.2: on AOIs that neither model trained on, the full Stage A model beats each leave-one-region-out
(LORO) model by about 0.3 dB on the same pixels. Q.1 (exploratory) found the per-AOI size leans with landscape
similarity, not distance. Both readings asked for folds held out by landscape type instead of by region. This module
builds them and compares the models on identical pixels.
(Added 2026-12-09: with a third LORO seed for every fold, Q.2 revised the 0.3 dB to about 0.2 dB. The LORO side
here is already the mean of every LORO seed on file, see loro_files.)

Landscape type (fixed rule, chosen before any LOLO result): an AOI's dominant Dynamic World class in
evaluation/folds/aoi_meta.json (class order Forest, Agriculture, Urban, Bare Land, Water). Over the 31 train + val AOIs
that gives urban 14, forest 7, water 5, agriculture 4, bare 1. There is no bare fold: it has one AOI (thar_dunes) and
no unseen AOI.

Folds. For type t: train = the 31 train + val AOIs minus every AOI of type t; the trainers carve the P2 selection
slice (lolo_<t>_select.json) out of it with the LORO rule (fusion_selection.json's 4 AOIs; one of type t is replaced
by the fold-train AOI with the closest class mix, never a protected AOI). The 7 test AOIs are never included.
Training-set size: forest 20, water 22, agriculture 23 (inside the LORO range of 20-24), urban 13 (NOT size-matched:
its result is reported separately and flagged).

Targets. The unseen AOIs of type t: val AOIs plus the 4 selection-slice AOIs, which neither the full model, the LORO
models nor the LOLO model trained on (forest 3, water 3, agriculture 1, urban 3).

Same pixels. fusion.eval_fusion.level_mask is seeded by a scene's index in the store being scored, so a LOLO model
is scored with `evaluation/loro.py eval` on the REGION folds that hold its targets (`--name lolo_<t>_s<N>`): every
target scene then gets exactly the LORO mask the full and LORO models were scored with. On those pixels
(full - LOLO) - (full - LORO) = LORO - LOLO, so the primary contrast is the LORO model against the LOLO model.

    python -I evaluation/lolo.py build     # writes evaluation/folds/lolo_<t>.json, lolo_<t>_select.json, lolo_types.json
    python -I evaluation/lolo.py check     # partition, sizes and test-AOI checks (reads only)
    python -I evaluation/lolo.py gap       # -> logs/postP5/lolo_gap.{json,md} (reads saved eval files; no compute)

Train + val only. Statistics as everywhere else (evaluation/stats.py: AOI-cluster bootstrap, Holm per family). A
claim with fewer than MIN_AOIS (3) target AOIs (agriculture per type: 1) is 'insufficient' and not tested.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from collections import OrderedDict
from typing import Dict, List, Optional, Sequence

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from evaluation import loro as L  # noqa: E402
from evaluation import stats as S  # noqa: E402

TYPE_NAMES = ("forest", "agriculture", "urban", "bare", "water")  # aoi_meta class_mix order
FOLD_TYPES = ("forest", "water", "agriculture", "urban")
SIZE_MATCHED = ("forest", "water", "agriculture")  # training-set size inside the LORO range (20-24 AOIs)
LEVEL = "headline_25"
MIN_AOIS = 3  # as stats.MIN_AOIS_WITH_CLASS and CLF_BENCH_MIN_AOIS: fewer target AOIs -> "insufficient", no test
POST_DIR = os.path.join(ROOT, "logs", "postP5")
STAGED_DIR = os.path.join(ROOT, "logs", "stageD")
TYPES_PATH = os.path.join(L.FOLD_DIR, "lolo_types.json")


def landscape_type(class_mix: Sequence[float]) -> str:
    """Dominant Dynamic World class (ties go to the earlier class in TYPE_NAMES order)."""
    return TYPE_NAMES[int(np.argmax(np.asarray(class_mix, float)))]


def types_of(meta: Dict[str, Dict]) -> Dict[str, str]:
    return {a: landscape_type(d["class_mix"]) for a, d in sorted(meta.items())}


def unseen_aois(meta: Dict[str, Dict], base_sel: Sequence[str]) -> List[str]:
    """AOIs no model in the comparison trained on: the val AOIs and the P2 selection slice."""
    return sorted(a for a, d in meta.items() if d["split"] == "val" or a in set(base_sel))


def fold_paths(t: str, fold_dir: str = L.FOLD_DIR):
    return os.path.join(fold_dir, f"lolo_{t}.json"), os.path.join(fold_dir, f"lolo_{t}_select.json")


def build_folds(meta: Dict[str, Dict], splits=None, base_sel=None, fold_types: Sequence[str] = FOLD_TYPES,
                regions=L.REGIONS) -> "OrderedDict[str, Dict]":
    """type -> {"fold", "select", "targets", "eval_regions", "n_train"} (pure; nothing written)."""
    s = splits or L.official_splits()
    base_sel = list(base_sel or L.load_json(L.SELECTION_PATH)["selection"])
    cv = L.cv_aois(s)
    if set(cv) != set(meta):
        raise ValueError(f"aoi_meta.json and the train + val AOIs differ: {sorted(set(cv) ^ set(meta))}")
    test = set(s["test"])
    typ, reg = types_of(meta), L.region_of(regions)
    unseen = set(unseen_aois(meta, base_sel))
    out = OrderedDict()
    for t in fold_types:
        held = sorted(a for a in cv if typ[a] == t)
        if not held:
            raise ValueError(f"no AOI of type {t}")
        train = [a for a in cv if a not in held]
        sel = L.selection_for(t, train, base_sel, meta, regions={t: held})
        if (set(train) | set(held)) & test:
            raise ValueError(f"fold {t} contains test AOIs")
        targets = sorted(a for a in held if a in unseen)
        fold = {"_note": f"Post hoc LOLO fold: hold out landscape type '{t}' (dominant Dynamic World class in "
                         "aoi_meta.json). Train = the other train+val AOIs of splits.json v2; the 7 test AOIs are never "
                         f"included. The trainers carve the P2 selection slice (lolo_{t}_select.json) out of this train list.",
                "landscape_type": t, "base_split": "v2", "train": train, "val": held}
        select = {"_note": f"P2 checkpoint-selection slice for fold lolo_{t}, carved out of that fold's train with the "
                           "LORO rule: fusion_selection.json's 4 AOIs where possible; one of the held-out type is replaced "
                           "by the fold-train AOI with the closest Dynamic World class mix (L1), never a protected AOI.",
                  "base_split": "v2", "fold": f"lolo_{t}", "selection": sel["selection"],
                  "substituted": sel["substituted"], "slice_class_mix": L.slice_mix(sel["selection"], meta),
                  "class_names": L.C.CLASS_NAMES}
        out[t] = {"fold": fold, "select": select, "targets": targets,
                  "eval_regions": sorted({reg[a] for a in targets}),
                  "n_train": len([a for a in train if a not in sel["selection"]])}
    return out


def write_folds(meta: Dict[str, Dict], fold_dir: str = L.FOLD_DIR, splits=None) -> List[str]:
    folds = build_folds(meta, splits)
    os.makedirs(fold_dir, exist_ok=True)
    written = []
    for t, d in folds.items():
        fp, sp = fold_paths(t, fold_dir)
        for path, obj in ((fp, d["fold"]), (sp, d["select"])):
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    if json.load(f) != json.loads(json.dumps(obj)):
                        raise SystemExit(f"{path} exists with different content; refusing to overwrite")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(obj, f, indent=1)
            written.append(path)
    typ = types_of(meta)
    summary = {"_note": "Post hoc LOLO landscape types over the 31 train+val AOIs (rule: dominant Dynamic World class in "
                        "aoi_meta.json; see evaluation/lolo.py).",
               "types": typ, "counts": {t: sum(v == t for v in typ.values()) for t in TYPE_NAMES},
               "folds": {t: {k: d[k] for k in ("targets", "eval_regions", "n_train")} | {"held_out": d["fold"]["val"],
                             "selection": d["select"]["selection"]} for t, d in folds.items()},
               "size_matched": list(SIZE_MATCHED)}
    path = os.path.join(fold_dir, "lolo_types.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    written.append(path)
    return written


# ---------------------------------------------------------------- gap analysis (reads saved eval files only)
def _rows(path: str, aois: Sequence[str], level: str = LEVEL) -> Dict[tuple, Dict]:
    res = L.load_json(path)
    return {(s["aoi"], s["date"]): s for s in res["scenes"] if s["level"] == level and s["aoi"] in set(aois)}


def loro_files(region: str, staged_dir: str = STAGED_DIR, post_dir: str = POST_DIR) -> List[str]:
    """The LORO fold model of this region, every seed that has been evaluated (seed 0 lives in logs/stageD)."""
    out = [os.path.join(staged_dir, f"loro_fus_{region}.json")]
    out += sorted(glob.glob(os.path.join(post_dir, f"loro_fus_s[0-9]_{region}.json")))
    return [p for p in out if os.path.exists(p)]


def full_files(region: str, post_dir: str = POST_DIR) -> List[str]:
    return sorted(glob.glob(os.path.join(post_dir, f"loro_fullA_s[0-9]_{region}.json")))


def lolo_files(t: str, region: str, post_dir: str = POST_DIR) -> List[str]:
    return sorted(glob.glob(os.path.join(post_dir, f"loro_lolo_{t}_s[0-9]_{region}.json")))


def seed_mean(files: Sequence[str], aois: Sequence[str], level: str = LEVEL) -> Dict[tuple, Dict]:
    """Scene -> {"psnr", "gauss_psnr", "hidden_frac", "n_seeds"}: the model's PSNR averaged over seed files.
    Every seed file must hold the same scenes on the same pixels (hidden fraction and Gaussian fill identical)."""
    per = [_rows(p, aois, level) for p in files]
    if not per:
        return {}
    keys = set(per[0])
    for p, rows in zip(files, per):
        if set(rows) != keys:
            raise ValueError(f"{os.path.basename(p)} holds other scenes than {os.path.basename(files[0])}")
    out = {}
    for k in sorted(keys):
        rs = [rows[k] for rows in per]
        for r in rs[1:]:
            if abs(r["hidden_frac"] - rs[0]["hidden_frac"]) > 1e-12 or \
                    abs(r["gaussian_fill"]["psnr"] - rs[0]["gaussian_fill"]["psnr"]) > 1e-6:
                raise ValueError(f"seed files score {k} on different pixels")
        out[k] = {"psnr": float(np.mean([r["model"]["psnr"] for r in rs])),
                  "gauss_psnr": rs[0]["gaussian_fill"]["psnr"], "hidden_frac": rs[0]["hidden_frac"], "n_seeds": len(rs)}
    return out


def collect(types_summary: Dict, post_dir: str = POST_DIR, staged_dir: str = STAGED_DIR,
            fold_types: Sequence[str] = FOLD_TYPES) -> List[Dict]:
    """One row per target scene: full, LORO and LOLO PSNR (seed means) on identical pixels."""
    rows = []
    for t in fold_types:
        f = types_summary["folds"][t]
        for region in f["eval_regions"]:
            tg = [a for a in f["targets"] if L.region_of()[a] == region]
            fam = {"full": seed_mean(full_files(region, post_dir), tg),
                   "loro": seed_mean(loro_files(region, staged_dir, post_dir), tg),
                   "lolo": seed_mean(lolo_files(t, region, post_dir), tg)}
            if not fam["lolo"]:
                continue  # this LOLO model has not been evaluated on this region yet
            for k in sorted(fam["lolo"]):
                if k not in fam["full"] or k not in fam["loro"]:
                    raise ValueError(f"{k}: missing in the full or LORO files of region {region}")
                ref = fam["lolo"][k]
                for name in ("full", "loro"):
                    o = fam[name][k]
                    if abs(o["hidden_frac"] - ref["hidden_frac"]) > 1e-12 or abs(o["gauss_psnr"] - ref["gauss_psnr"]) > 1e-6:
                        raise ValueError(f"{k}: {name} and LOLO were scored on different pixels")
                rows.append({"type": t, "region": region, "aoi": k[0], "date": k[1], "gauss": ref["gauss_psnr"],
                             **{n: fam[n][k]["psnr"] for n in fam},
                             "n_seeds": {n: fam[n][k]["n_seeds"] for n in fam}})
    return rows


def family_verdicts(recs: List[Dict], min_aois: int = MIN_AOIS) -> List[Dict]:
    """stats.family_verdicts over the claims with >= min_aois target AOIs; the others are 'insufficient' and leave the
    Holm family. With one AOI the AOI-cluster bootstrap resamples the same AOI every time: a zero-width interval and the
    smallest possible p, which the plain rule would call real (added 2026-12-09, before any LOLO result was computed)."""
    testable = [r for r in recs if r.get("aoi", {}).get("n_aois", 0) >= min_aois]
    S.family_verdicts(testable)
    for r in recs:
        if not any(r is t for t in testable):
            n = r.get("aoi", {}).get("n_aois", 0)
            r["verdict"] = "insufficient"
            r["verdict_reasons"] = [f"only {n} target AOI(s) (< {min_aois}): no test, not in the Holm family"]
            r.pop("p_aoi_adj", None)
    return recs


def analyse(rows: List[Dict], n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED) -> Dict:
    def recs_for(sub, label):
        g = [r["aoi"] for r in sub]
        return [S.compare_metric([r["loro"] for r in sub], [r["lolo"] for r in sub], g,
                                 f"LORO model vs LOLO model, same pixels @ {label} [psnr]", "psnr", n_boot, seed),
                S.compare_metric([r["full"] for r in sub], [r["lolo"] for r in sub], g,
                                 f"full model vs LOLO model, same pixels @ {label} [psnr]", "psnr", n_boot, seed),
                S.compare_metric([r["full"] for r in sub], [r["loro"] for r in sub], g,
                                 f"full model vs LORO model, same pixels @ {label} [psnr] (reference: claims Q)", "psnr",
                                 n_boot, seed)]

    primary = [r for r in rows if r["type"] in SIZE_MATCHED]
    fam1 = recs_for(primary, "size-matched folds (forest + water + agriculture)") if primary else []
    family_verdicts(fam1)
    fam2 = []
    for t in FOLD_TYPES:
        sub = [r for r in rows if r["type"] == t]
        if sub:
            fam2 += recs_for(sub, t + (" (NOT size-matched: 13 training AOIs)" if t not in SIZE_MATCHED else ""))[:1]
    family_verdicts(fam2)
    per_aoi = OrderedDict()
    for r in rows:
        a = per_aoi.setdefault(r["aoi"], {"type": r["type"], "region": r["region"], "scenes": 0,
                                          "full": [], "loro": [], "lolo": [], "n_seeds": r["n_seeds"]})
        a["scenes"] += 1
        for n in ("full", "loro", "lolo"):
            a[n].append(r[n] - r["gauss"])  # gain over the Gaussian fill, dB
    for a in per_aoi.values():
        for n in ("full", "loro", "lolo"):
            a[n] = round(float(np.mean(a[n])), 4)
        a["loro_minus_lolo"] = round(a["loro"] - a["lolo"], 4)
    return {"level": LEVEL, "n_scenes": len(rows), "primary": fam1, "by_type": fam2, "per_aoi": per_aoi}


def markdown(rep: Dict) -> str:
    out = ["# Leave-one-landscape-out vs leave-one-region-out, same pixels (post hoc, train + val only)", "",
           f"Level {rep['level']}, {rep['n_scenes']} target scenes. Fill quality on synthetic clouds over cloud-free "
           "scenes, not ground truth. Positive LORO − LOLO = the model that never saw the landscape type does worse than "
           "the one that never saw the region.", ""]
    if "n_boot" in rep:
        out += [f"AOI-cluster bootstrap: {rep['n_boot']} draws, seed {rep['seed']}; claims with fewer than "
                f"{rep.get('min_aois', MIN_AOIS)} target AOIs are 'insufficient' (no test). Inputs: "
                f"{len(rep.get('inputs', []))} eval files (listed in the JSON).", ""]
    if rep.get("types_not_evaluated") or rep.get("missing_targets"):
        out += ["**Incomplete:** " + "; ".join(
            [f"no LOLO eval yet for {', '.join(rep['types_not_evaluated'])}"] * bool(rep.get("types_not_evaluated"))
            + [f"{t} lacks {', '.join(m)}" for t, m in rep.get("missing_targets", {}).items()]) + ".", ""]
    if len(rep.get("seed_counts", [])) > 1:
        out += ["Seed counts differ between AOIs (see the per-AOI table).", ""]
    for title, recs in (("Primary family (size-matched folds)", rep["primary"]), ("By landscape type", rep["by_type"])):
        if not recs:
            continue
        out += [f"## {title}", "", "| claim (A vs B) | diff A−B | AOI 95% CI | AOIs | verdict |", "|---|---|---|---|---|"]
        for r in recs:
            aoi = r.get("aoi", {})
            ci = aoi.get("ci") or [float("nan"), float("nan")]
            out.append(f"| {r['name']} | {r['mean_diff']:+.3f} | [{ci[0]:+.3f}, {ci[1]:+.3f}] | {aoi.get('n_aois', '–')} | "
                       f"**{r.get('verdict', '')}** |")
        out.append("")
    out += ["## Per AOI (gain over the Gaussian fill, dB; seed means)", "",
            "| AOI | type | region | scenes | full | LORO | LOLO | LORO − LOLO | seeds (full / LORO / LOLO) |",
            "|---|---|---|---|---|---|---|---|---|"]
    for a, d in rep["per_aoi"].items():
        out.append(f"| {a} | {d['type']} | {d['region']} | {d['scenes']} | {d['full']:+.2f} | {d['loro']:+.2f} | "
                   f"{d['lolo']:+.2f} | {d['loro_minus_lolo']:+.2f} | "
                   f"{' / '.join(str(d['n_seeds'].get(k, '?')) for k in ('full', 'loro', 'lolo'))} |")
    return "\n".join(out) + "\n"


def input_files(types_summary: Dict, post_dir: str = POST_DIR, staged_dir: str = STAGED_DIR,
                fold_types: Sequence[str] = FOLD_TYPES) -> List[str]:
    """The eval files collect() reads (full, LORO and LOLO, every seed) for the types that have a LOLO eval, relative
    to the project root where possible, for the report's provenance."""
    out = set()
    for t in fold_types:
        for region in types_summary["folds"][t]["eval_regions"]:
            lolo = lolo_files(t, region, post_dir)
            if lolo:
                out.update(lolo + full_files(region, post_dir) + loro_files(region, staged_dir, post_dir))
    rel = []
    for p in out:
        r = os.path.relpath(p, ROOT) if os.path.splitdrive(p)[0] == os.path.splitdrive(ROOT)[0] else p
        rel.append((p if r.startswith("..") else r).replace(os.sep, "/"))
    return sorted(rel)


def coverage(types_summary: Dict, rows: List[Dict], fold_types: Sequence[str] = FOLD_TYPES) -> Dict:
    """What the analysis does not cover yet: types with no LOLO eval, target AOIs missing from an evaluated type, and
    the seed counts in use (a partial run must say so, not silently analyse fewer AOIs)."""
    seen = {t: {r["aoi"] for r in rows if r["type"] == t} for t in fold_types}
    seeds = sorted({tuple(sorted(r["n_seeds"].items())) for r in rows})
    return {"types_not_evaluated": [t for t in fold_types if not seen[t]],
            "missing_targets": {t: sorted(set(types_summary["folds"][t]["targets"]) - seen[t])
                                for t in fold_types if seen[t] and set(types_summary["folds"][t]["targets"]) - seen[t]},
            "seed_counts": [dict(s) for s in seeds]}


def run_gap(types_path: str = TYPES_PATH, post_dir: str = POST_DIR, staged_dir: str = STAGED_DIR,
            out_stem: Optional[str] = None, n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED) -> Dict:
    summary = L.load_json(types_path)
    rows = collect(summary, post_dir, staged_dir)
    if not rows:
        raise SystemExit("no LOLO eval files yet (logs/postP5/loro_lolo_<type>_s<N>_<region>.json)")
    rep = analyse(rows, n_boot, seed)
    rep.update(n_boot=n_boot, seed=seed, min_aois=MIN_AOIS, inputs=input_files(summary, post_dir, staged_dir),
               **coverage(summary, rows))
    stem = out_stem or os.path.join(post_dir, "lolo_gap")
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, default=float)
    with open(stem + ".md", "w", encoding="utf-8") as f:
        f.write(markdown(rep))
    return rep


def cmd_check(meta_path: str = L.META_PATH) -> None:
    meta = L.load_meta(meta_path)
    folds = build_folds(meta)
    typ = types_of(meta)
    print("types:", {t: sum(v == t for v in typ.values()) for t in TYPE_NAMES})
    for t, d in folds.items():
        print(f"{t:12s} held {len(d['fold']['val']):2d}  trains on {d['n_train']:2d}  selection {d['select']['selection']}"
              f"  targets {d['targets']}  eval regions {d['eval_regions']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    sub.add_parser("check")
    g = sub.add_parser("gap")
    g.add_argument("--n-boot", type=int, default=S.DEFAULT_N_BOOT)
    g.add_argument("--seed", type=int, default=S.DEFAULT_SEED)
    a = ap.parse_args(argv)
    if a.cmd == "build":
        for p in write_folds(L.load_meta()):
            print("wrote", os.path.relpath(p, ROOT))
    elif a.cmd == "check":
        cmd_check()
    else:
        rep = run_gap(n_boot=a.n_boot, seed=a.seed)
        # The files are the record. A Windows pipe (cp1252) cannot encode the "−" in the headers, which crashed this
        # print on the first real run (2026-12-09 23:49, after both files were written): replace what it cannot show.
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(errors="replace")
        print(markdown(rep))


if __name__ == "__main__":
    main()
