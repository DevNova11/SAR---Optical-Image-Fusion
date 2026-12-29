"""The out-of-region check of a candidate fusion recipe (program M, docs/experiments.md section M): its pooled LORO
gain against the baseline recipe's LORO seeds, on identical pixels. No compute; reads `loro.py aggregate` summaries.

Written 2026-12-21, before any LORO run of a candidate recipe. The rule it serves was fixed on 2026-12-20 21:52:
"v2 is kept as the web app's fill only if its pooled LORO PSNR gain over the Gaussian fill is not lower than the
baseline recipe's by more than the 0.10 dB MID". The baseline side is the mean over its seed summaries, scene by
scene; every file must hold the same scenes with the same hidden fraction and the same Gaussian fill.

    python -I evaluation/loro_vs.py logs/postP5/loro_<cand>_summary.json \\
        --vs logs/stageD/loro_fus_summary.json logs/postP5/loro_fus_s1_summary.json logs/postP5/loro_fus_s2_summary.json \\
        [--cluster region|aoi] [--json-out out.json]

Claims (PSNR at the hidden pixels, headline level; Holm over the three): candidate fill vs Gaussian fill, baseline
(seed mean) vs Gaussian fill, candidate vs baseline. The bootstrap resamples the 6 held-out regions by default.

Descriptive, no test (added 2026-12-27 after the seed-0 result, which rested mostly on one region): `by_region`, the
scene-mean differences inside each held-out region, and `drop_one`, the pooled candidate − baseline with each region
left out in turn. They change no claim and no rule.

Descriptive (added 2026-12-29, after the seed-2 result was read): `--more-seeds` averages the candidate's own seeds scene
by scene, as the baseline side always was, so 3 seeds can be compared with 3. The keep rule was fixed for the two
single-seed files and is not applied to such a mean.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Sequence

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from evaluation import stats as S  # noqa: E402

LEVEL = "headline_25"
MID_RULE = 0.10  # dB: the pre-registered tolerance on candidate − baseline


def _rows(res: Dict, level: str) -> Dict[tuple, Dict]:
    if res.get("split") == "test":
        raise ValueError("a test file is never read")
    if "scenes" not in res:
        raise ValueError("not a LORO summary (no scenes)")
    return {(s["aoi"], s["date"]): s for s in res["scenes"] if s["level"] == level}


def seed_mean(cands: Sequence[Dict], level: str = LEVEL, metric: str = "psnr") -> Dict:
    """One recipe's seeds as one summary: `model[metric]` averaged scene by scene. The files must hold the same scenes,
    scored on the same pixels (`paired` checks both)."""
    first = _rows(cands[0], level)
    if len(cands) == 1:
        return cands[0]
    keys, _, mean, _, _ = paired(cands[0], cands, level, metric)
    return {**{k: v for k, v in cands[0].items() if k != "scenes"},
            "scenes": [{**first[k], "model": {metric: float(m)}} for k, m in zip(keys, mean)]}


def paired(cand: Dict, bases: Sequence[Dict], level: str = LEVEL, metric: str = "psnr"):
    rc = _rows(cand, level)
    rbs = [_rows(b, level) for b in bases]
    if not rc or not rbs or not all(rbs):
        raise ValueError(f"no scenes at {level!r}")
    for i, rb in enumerate(rbs):
        if set(rb) != set(rc):
            raise ValueError(f"baseline file {i} holds other scenes than the candidate")
    keys = sorted(rc)
    for k in keys:
        for rb in rbs:
            if abs(rb[k]["hidden_frac"] - rc[k]["hidden_frac"]) > 1e-12 or \
                    abs(rb[k]["gaussian_fill"][metric] - rc[k]["gaussian_fill"][metric]) > 1e-6:
                raise ValueError(f"{k} is scored on different pixels")
    a = np.array([rc[k]["model"][metric] for k in keys], float)
    b = np.array([np.mean([rb[k]["model"][metric] for rb in rbs]) for k in keys], float)
    g = np.array([rc[k]["gaussian_fill"][metric] for k in keys], float)
    return keys, a, b, g, [rc[k].get("region") for k in keys]


def analyse(cand: Dict, bases: Sequence[Dict], cluster: str = "region", level: str = LEVEL, metric: str = "psnr",
            n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED, label: str = "candidate") -> Dict:
    keys, a, b, g, regions = paired(cand, bases, level, metric)
    if cluster == "region":
        if any(r is None for r in regions):
            raise ValueError("region clustering needs a 'region' on every scene (a loro.py aggregate summary)")
        groups = regions
    else:
        groups = [k[0] for k in keys]
    nb = len(bases)
    recs: List[Dict] = [
        S.compare_metric(a, g, groups, f"{label} vs Gaussian fill, LORO pooled [{metric}]", metric, n_boot, seed),
        S.compare_metric(b, g, groups, f"baseline recipe ({nb}-seed mean) vs Gaussian fill, LORO pooled [{metric}]", metric, n_boot, seed),
        S.compare_metric(a, b, groups, f"{label} vs baseline recipe ({nb}-seed mean), LORO pooled [{metric}]", metric, n_boot, seed),
    ]
    S.family_verdicts(recs)
    diff = float(recs[2]["mean_diff"])
    return {"label": label, "metric": metric, "level": level, "cluster": cluster, "n_scenes": len(keys),
            "n_baseline_seeds": nb, "n_boot": n_boot, "seed": seed, "claims": recs,
            **(by_region(a, b, g, regions) if all(r is not None for r in regions) else {}),
            "rule": {"mid": MID_RULE, "candidate_minus_baseline": diff, "kept": bool(diff >= -MID_RULE),
                     "text": f"kept if candidate − baseline ≥ −{MID_RULE} dB (point estimate; fixed 2026-12-20)"}}


def by_region(a, b, g, regions) -> Dict:
    """Descriptive: per held-out region, the scene means of candidate − baseline, candidate − Gaussian and
    baseline − Gaussian; and the pooled scene-mean candidate − baseline with each region left out (no test)."""
    a, b, g = (np.asarray(x, float) for x in (a, b, g))
    reg = np.asarray(regions, dtype=object)
    rows, drop = [], []
    for r in sorted(set(regions)):
        m = reg == r
        rows.append({"region": r, "n_scenes": int(m.sum()), "cand_minus_base": float(np.mean(a[m] - b[m])),
                     "cand_minus_gauss": float(np.mean(a[m] - g[m])), "base_minus_gauss": float(np.mean(b[m] - g[m]))})
        if (~m).any():
            drop.append({"region": r, "cand_minus_base": float(np.mean(a[~m] - b[~m]))})
    return {"by_region": rows, "drop_one": drop,
            "n_regions_ahead": sum(1 for x in rows if x["cand_minus_base"] > 0)}


def markdown(rep: Dict) -> str:
    out = [f"### {rep['label']}: out-of-region check (LORO pooled, {rep['n_scenes']} scenes, {rep['level']}, "
           f"{rep['cluster']} bootstrap, Holm over 3)", "",
           "| claim | diff | 95% CI | clusters | p (Holm) | verdict |", "|---|---|---|---|---|---|"]
    for r in rep["claims"]:
        lo, hi = r["aoi"]["ci"]
        out.append(f"| {r['name']} | {r['mean_diff']:+.3f} | [{lo:+.3f}, {hi:+.3f}] | {r['aoi'].get('n_aois', '?')} | "
                   f"{r['p_aoi_adj']:.3g} | **{r['verdict']}** |")
    ru = rep.get("rule")
    out += ["", f"Rule: {ru['text']}: {ru['candidate_minus_baseline']:+.3f} dB → **{'kept' if ru['kept'] else 'not kept'}**."
            if ru else f"Descriptive: the candidate is the scene mean of {rep['n_candidate_seeds']} seeds; no rule is applied to it."]
    if rep.get("by_region"):
        drop = {x["region"]: x["cand_minus_base"] for x in rep.get("drop_one", [])}
        out += ["", f"By held-out region (scene means, descriptive, no test; candidate ahead in {rep['n_regions_ahead']} "
                f"of {len(rep['by_region'])}):", "",
                "| region | scenes | candidate − baseline | candidate − Gaussian | baseline − Gaussian | pooled without it |",
                "|---|---|---|---|---|---|"]
        for x in rep["by_region"]:
            w = drop.get(x["region"])
            out.append(f"| {x['region']} | {x['n_scenes']} | {x['cand_minus_base']:+.3f} | {x['cand_minus_gauss']:+.3f} | "
                       f"{x['base_minus_gauss']:+.3f} | {'–' if w is None else f'{w:+.3f}'} |")
    out += ["",
            "Post hoc; train + val only. Reconstruction of synthetic-cloud pixels, not ground truth."]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("candidate")
    ap.add_argument("--vs", nargs="+", required=True)
    ap.add_argument("--more-seeds", nargs="+", default=[], help="the candidate's other seeds: compare its seed mean (descriptive)")
    ap.add_argument("--cluster", choices=["region", "aoi"], default="region")
    ap.add_argument("--level", default=LEVEL)
    ap.add_argument("--n-boot", type=int, default=S.DEFAULT_N_BOOT)
    ap.add_argument("--seed", type=int, default=S.DEFAULT_SEED)
    ap.add_argument("--json-out")
    args = ap.parse_args(argv)
    cand = S.load_json(args.candidate)
    label = cand.get("name") or os.path.splitext(os.path.basename(args.candidate))[0]
    n = 1 + len(args.more_seeds)
    if n > 1:
        cand = seed_mean([cand] + [S.load_json(p) for p in args.more_seeds], args.level)
        label = f"{re.sub(r'_s[0-9]+$', '', label)} ({n}-seed mean)"
    rep = analyse(cand, [S.load_json(p) for p in args.vs], args.cluster, args.level, "psnr", args.n_boot, args.seed, label)
    rep["files"] = {"candidate": args.candidate, "baseline": list(args.vs)}
    if n > 1:
        rep["files"]["candidate"] = [args.candidate, *args.more_seeds]
        rep["n_candidate_seeds"] = n
        del rep["rule"]
    md = markdown(rep)
    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1, default=float)
        with open(os.path.splitext(args.json_out)[0] + ".md", "w", encoding="utf-8") as f:
            f.write(md + "\n")
    enc = sys.stdout.encoding or "utf-8"
    print(md.encode(enc, "replace").decode(enc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
