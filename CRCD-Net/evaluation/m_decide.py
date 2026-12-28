"""Program M: apply the v2 decision rule fixed on 2026-12-20 21:52 (docs/experiments.md section M) to the saved files.

Written 2026-12-21 before any seed-1 result of M existed, so the queue can go on from the decision to the LORO runs of
the chosen recipe without waiting for a person. It computes nothing new: it reads the `stats.py --vs` files of each
candidate seed against the same-seed baseline and the val stress file of each dropout candidate.

The rule, as written then:
  (a) val PSNR >= the baseline's for both seeds (point estimate of candidate − baseline >= 0 for s0 and s1), and
      composite SSIM not lower by more than the 0.005 MID (candidate − baseline >= −0.005 for both seeds);
  (b) for a dropout candidate: with current-date SAR missing, the fill is not below the Gaussian fill
      (fill − Gaussian >= 0 at `sar_missing_current` in its seed-0 val stress file);
  among the candidates that qualify, the highest mean val PSNR (mean of the two seeds) wins; if none qualifies there
  is no v2 and the Stage A winner stays the web app's fill.
A candidate with a missing file cannot qualify; that is reported, not guessed.

    python -I evaluation/m_decide.py decide   # -> logs/postP5/m_decision.{json,md}; exit 0 with a winner, 3 without
    python -I evaluation/m_decide.py flags    # the winner's training flags (for the LORO jobs); exit 3 without one
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List, Optional

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POST = os.path.join(ROOT, "logs", "postP5")
BASELINE = "r2_d5_w64_early__l1_ssim__refine"
SEEDS = (0, 1)
LEVEL = "headline_25"
SSIM_MID = 0.005

# Training flags beyond the shared recipe (D5 W64 early fusion, L1+SSIM, refine head, patch 128, eval every 250).
CANDIDATES: Dict[str, Dict] = {
    "m1_long3k": {"flags": "--iters 3000 --patience 6", "dropout": False},
    "m3_long3k_sardrop": {"flags": "--iters 3000 --patience 6 --sar-dropout 0.2", "dropout": True},
    "m2_sardrop": {"flags": "--iters 1500 --patience 3 --sar-dropout 0.2", "dropout": True},
}


def stats_path(cand: str, seed: int, post: str = POST) -> str:
    return os.path.join(post, "stats", f"stats_{cand}_s{seed}_vs_base.json")


def eval_path(cand: str, seed: int, post: str = POST) -> str:
    return os.path.join(post, f"eval_{cand}_s{seed}_val.json")


def stress_path(cand: str, seed: int = 0, post: str = POST) -> str:
    return os.path.join(post, "stress", f"stress_{cand}_s{seed}.json")


def _load(path: str) -> Optional[Dict]:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _claim(stats: Dict, metric: str) -> Optional[Dict]:
    for claims in stats.values():
        for c in claims if isinstance(claims, list) else []:
            if c.get("name", "").endswith(f"[{metric}]"):
                return c
    return None


def _mean_psnr(ev: Dict, level: str = LEVEL) -> Optional[float]:
    v = [s["model"]["psnr"] for s in ev.get("scenes", []) if s.get("level") == level]
    return float(np.mean(v)) if v else None


def judge(cand: str, post: str = POST) -> Dict:
    spec = CANDIDATES[cand]
    out = {"candidate": cand, "flags": spec["flags"], "dropout": spec["dropout"], "seeds": {}, "missing": [],
           "reasons": []}
    psnrs = []
    for s in SEEDS:
        st, ev = _load(stats_path(cand, s, post)), _load(eval_path(cand, s, post))
        if st is None:
            out["missing"].append(os.path.relpath(stats_path(cand, s, post), ROOT).replace(os.sep, "/"))
        if ev is None:
            out["missing"].append(os.path.relpath(eval_path(cand, s, post), ROOT).replace(os.sep, "/"))
        p, c = (_claim(st, "psnr"), _claim(st, "ssim_composite")) if st else (None, None)
        row = {"psnr_diff": p and p["mean_diff"], "psnr_ci": p and p["aoi"]["ci"], "psnr_verdict": p and p.get("verdict"),
               "comp_ssim_diff": c and c["mean_diff"], "comp_ssim_verdict": c and c.get("verdict"),
               "val_psnr": _mean_psnr(ev) if ev else None}
        out["seeds"][s] = row
        if row["val_psnr"] is not None:
            psnrs.append(row["val_psnr"])
        if p is None or c is None:
            out["reasons"].append(f"s{s}: stats claims missing")
            continue
        if p["mean_diff"] < 0:
            out["reasons"].append(f"s{s}: val PSNR {p['mean_diff']:+.3f} dB below the baseline")
        if c["mean_diff"] < -SSIM_MID:
            out["reasons"].append(f"s{s}: composite SSIM {c['mean_diff']:+.4f}, lower by more than {SSIM_MID}")
    out["mean_val_psnr"] = float(np.mean(psnrs)) if len(psnrs) == len(SEEDS) else None
    if spec["dropout"]:
        sr = _load(stress_path(cand, 0, post))
        g = None
        if sr is None:
            out["missing"].append(os.path.relpath(stress_path(cand, 0, post), ROOT).replace(os.sep, "/"))
            out["reasons"].append("s0: SAR-missing stress file missing")
        else:
            g = (sr.get("levels", {}).get("sar_missing_current", {}).get("fusion_gain_model_vs_gaussian") or {}).get("psnr")
            if g is None:
                out["reasons"].append("s0: no sar_missing_current level in the stress file")
            elif g < 0:
                out["reasons"].append(f"s0: with current SAR missing the fill is {g:+.3f} dB against the Gaussian fill")
        out["sar_missing_gain"] = g
    if out["mean_val_psnr"] is None and not any("missing" in r for r in out["reasons"]):
        out["reasons"].append("val eval file missing")
    out["qualifies"] = not out["reasons"] and not out["missing"]
    return out


def decide(post: str = POST, candidates=tuple(CANDIDATES)) -> Dict:
    rows = [judge(c, post) for c in candidates]
    ok = [r for r in rows if r["qualifies"]]
    win = max(ok, key=lambda r: r["mean_val_psnr"]) if ok else None
    return {"rule": "docs/experiments.md section M, 'Decision rule for a v2 model' (fixed 2026-12-20 21:52)",
            "baseline": BASELINE, "seeds": list(SEEDS), "candidates": rows,
            "winner": win and win["candidate"], "winner_flags": win and win["flags"]}


def markdown(d: Dict) -> str:
    out = ["# Program M: v2 decision (post hoc, val only)", "", f"Rule: {d['rule']}. Baseline: the Stage A winner, same seed.", "",
           "| candidate | val PSNR − base, s0 / s1 (dB) | composite SSIM − base, s0 / s1 | SAR missing: fill − Gaussian (s0) | mean val PSNR | qualifies |",
           "|---|---|---|---|---|---|"]
    def f(x, digits=3, sign=True):
        return "–" if x is None else (f"{x:+.{digits}f}" if sign else f"{x:.{digits}f}")

    for r in d["candidates"]:
        s = r["seeds"]
        why = "yes" if r["qualifies"] else "no: " + "; ".join(r["reasons"] + [f"missing {m}" for m in r["missing"]])
        out.append(f"| `{r['candidate']}` | {f(s[0]['psnr_diff'])} / {f(s[1]['psnr_diff'])} | "
                   f"{f(s[0]['comp_ssim_diff'], 4)} / {f(s[1]['comp_ssim_diff'], 4)} | "
                   f"{f(r.get('sar_missing_gain')) if r['dropout'] else 'n/a'} | "
                   f"{f(r['mean_val_psnr'], 3, False)} | {why} |")
    out += ["", f"**v2: {('`' + d['winner'] + '`') if d['winner'] else 'none; the Stage A winner stays the fill'}.**"]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["decide", "flags"])
    ap.add_argument("--post-dir", default=POST)
    args = ap.parse_args(argv)
    if args.cmd == "flags":
        d = _load(os.path.join(args.post_dir, "m_decision.json"))
        if not d or not d.get("winner_flags"):
            print("no v2 winner recorded", file=sys.stderr)
            return 3
        print(d["winner_flags"])
        return 0
    d = decide(args.post_dir)
    with open(os.path.join(args.post_dir, "m_decision.json"), "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1)
    md = markdown(d)
    with open(os.path.join(args.post_dir, "m_decision.md"), "w", encoding="utf-8") as fh:
        fh.write(md + "\n")
    enc = sys.stdout.encoding or "utf-8"
    print(md.encode(enc, "replace").decode(enc))
    return 0 if d["winner"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
