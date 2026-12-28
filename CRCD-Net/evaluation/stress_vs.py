"""Paired claims between two saved stress files (no compute): how two fusion checkpoints fare under one stress condition.

Post hoc (2026-12-21, program M; written after the point values of the first M stress file were read). `stats.py` on a
stress file compares each condition with its own baseline; it has no claim for "the fill against the Gaussian fill
under a condition", nor for "checkpoint A against checkpoint B under the same condition". This tool adds both, on
identical pixels (the two files must hold the same scenes with the same hidden fraction and the same Gaussian fill),
with the project's AOI-cluster bootstrap, Holm over the claims of one call and the usual verdict rule (`stats.RULE`).

    python -I evaluation/stress_vs.py A.json B.json [--conditions baseline,sar_missing_current] [--json-out out.json]
    python -I evaluation/stress_vs.py A.json [--json-out out.json]      # one file: only "A fill vs Gaussian fill @ c"

Claims per condition c (PSNR at the hidden pixels):
  A fill vs Gaussian fill @ c,  B fill vs Gaussian fill @ c,  A fill vs B fill @ c.
With one file (added 2026-12-21 for the web app's Fig. 3, so each baseline seed's verdict does not depend on which
candidate it was compared with) the family is the A claims alone, one per condition.
Scores are reconstruction of synthetic-cloud pixels, not ground truth. Val stress files only; a test file is refused.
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

DEFAULT_CONDITIONS = ("baseline", "sar_missing_current")


def _rows(res: Dict, condition: str) -> Dict[tuple, Dict]:
    return {(s["aoi"], s["date"]): s for s in res["scenes"] if s["level"] == condition}


def paired(res_a: Dict, res_b: Dict, condition: str, metric: str = "psnr"):
    """-> (keys, A fill, B fill, Gaussian fill, AOI groups) on the scenes both files hold, checked to be the same pixels."""
    ra, rb = _rows(res_a, condition), _rows(res_b, condition)
    if not ra or not rb:
        raise ValueError(f"condition {condition!r} missing from {'A' if not ra else 'B'}")
    if set(ra) != set(rb):
        raise ValueError(f"the two files hold different scenes at {condition!r}")
    keys = sorted(ra)
    for k in keys:
        if abs(ra[k]["hidden_frac"] - rb[k]["hidden_frac"]) > 1e-12 or \
                abs(ra[k]["gaussian_fill"][metric] - rb[k]["gaussian_fill"][metric]) > 1e-6:
            raise ValueError(f"{k} is scored on different pixels in the two files")
    a = np.array([ra[k]["model"][metric] for k in keys], float)
    b = np.array([rb[k]["model"][metric] for k in keys], float)
    g = np.array([ra[k]["gaussian_fill"][metric] for k in keys], float)
    return keys, a, b, g, [k[0] for k in keys]


def analyse(res_a: Dict, res_b: Optional[Dict], conditions: Sequence[str] = DEFAULT_CONDITIONS, metric: str = "psnr",
            n_boot: int = S.DEFAULT_N_BOOT, seed: int = S.DEFAULT_SEED, label_a: str = "A", label_b: str = "B") -> Dict:
    """``res_b=None``: one file, only "A fill vs Gaussian fill" per condition (Holm over those)."""
    for r in (res_a, res_b):
        if r is not None and r.get("split") != "val":
            raise ValueError(f"val stress files only (got split {r.get('split')!r})")
    recs: List[Dict] = []
    for c in conditions:
        _, a, b, g, groups = paired(res_a, res_a if res_b is None else res_b, c, metric)
        recs.append(S.compare_metric(a, g, groups, f"{label_a} fill vs Gaussian fill @ {c} [{metric}]", metric, n_boot, seed))
        if res_b is None:
            continue
        recs.append(S.compare_metric(b, g, groups, f"{label_b} fill vs Gaussian fill @ {c} [{metric}]", metric, n_boot, seed))
        recs.append(S.compare_metric(a, b, groups, f"{label_a} fill vs {label_b} fill @ {c} [{metric}]", metric, n_boot, seed))
    S.family_verdicts(recs)
    return {"a": label_a, "b": None if res_b is None else label_b, "metric": metric, "conditions": list(conditions),
            "n_boot": n_boot, "seed": seed, "claims": recs}


def markdown(rep: Dict) -> str:
    who = f"{rep['a']} vs {rep['b']}" if rep.get("b") else f"{rep['a']} vs the Gaussian fill"
    out = [f"### {who} under stress (val, {rep['metric']}, Holm over {len(rep['claims'])} claims)", "",
           "| claim | diff | AOI 95% CI | AOIs | AOI p (Holm) | verdict |", "|---|---|---|---|---|---|"]
    for r in rep["claims"]:
        lo, hi = r["aoi"]["ci"]
        out.append(f"| {r['name']} | {r['mean_diff']:+.3f} | [{lo:+.3f}, {hi:+.3f}] | {r['aoi'].get('n_aois', '?')} | "
                   f"{r['p_aoi_adj']:.3g} | **{r['verdict']}** |")
    out.append("")
    out.append("Post hoc. Reconstruction of synthetic-cloud pixels on val, not ground truth.")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("a")
    ap.add_argument("b", nargs="?", help="second stress file; omit for the fill-vs-Gaussian claims of A alone")
    ap.add_argument("--conditions", default=",".join(DEFAULT_CONDITIONS))
    ap.add_argument("--metric", default="psnr")
    ap.add_argument("--n-boot", type=int, default=S.DEFAULT_N_BOOT)
    ap.add_argument("--seed", type=int, default=S.DEFAULT_SEED)
    ap.add_argument("--json-out")
    args = ap.parse_args(argv)
    res_a = S.load_json(args.a)
    res_b = S.load_json(args.b) if args.b else None
    name = lambda p, r: r.get("name") or os.path.splitext(os.path.basename(p))[0]  # noqa: E731
    rep = analyse(res_a, res_b, [c for c in args.conditions.split(",") if c], args.metric, args.n_boot, args.seed,
                  name(args.a, res_a), name(args.b, res_b) if res_b is not None else "B")
    rep["files"] = [args.a] + ([args.b] if args.b else [])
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
