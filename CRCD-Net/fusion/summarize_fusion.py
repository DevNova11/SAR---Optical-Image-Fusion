"""Aggregate post-hoc fusion evaluations (logs/eval_<name>_val.json) into the Phase 1 summary tables.

    python -I fusion/summarize_fusion.py                      # every eval_*_val.json in logs/
    python -I fusion/summarize_fusion.py --pair p2_unet_full_s0 p2_unet_nosar_s0

- Runs whose names differ only by a trailing _s<seed> are grouped: mean +/- std over seeds (std is the
  sample std, ddof=1; with one seed it is shown as "n=1").
- --pair A B: paired bootstrap over the same val scenes (identical masks) of A minus B, scene and AOI level.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import defaultdict

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion.eval_fusion import bootstrap_gain  # noqa: E402

LOGS = os.path.join(PROJECT_ROOT, "logs")


def load(name):
    with open(os.path.join(LOGS, f"eval_{name}_val.json")) as f:
        return json.load(f)


def row(res, level="headline_25"):
    L = res["levels"][level]
    r = {"psnr": L["overall"]["model"]["psnr"], "ssim": L["overall"]["model"]["ssim"],
         "gauss_psnr": L["overall"]["gaussian_fill"]["psnr"], "gauss_ssim": L["overall"]["gaussian_fill"]["ssim"],
         "gain_psnr": L["bootstrap_model_vs_gaussian"]["psnr"]["mean_gain"],
         "gain_psnr_aoi_ci": L["bootstrap_model_vs_gaussian"]["psnr"]["aoi_ci95"],
         "gain_ssim": L["bootstrap_model_vs_gaussian"]["ssim"]["mean_gain"]}
    if "downstream" in L:
        r["miou"] = L["downstream"]["model"]["mIoU"]
        r["gauss_miou"] = L["downstream"]["gaussian_fill"]["mIoU"]
    return r


def fmt(vals, nd):
    vals = [v for v in vals if v is not None]
    if not vals:
        return "-"
    if len(vals) == 1:
        return f"{vals[0]:.{nd}f} (n=1)"
    return f"{np.mean(vals):.{nd}f} ± {np.std(vals, ddof=1):.{nd}f} (n={len(vals)})"


def table(names, level="headline_25"):
    groups = defaultdict(list)
    for n in names:
        groups[re.sub(r"_s\d+$", "", n)].append(n)
    out = [f"| config | PSNR | SSIM | PSNR gain vs Gaussian | SSIM gain | downstream mIoU (fill) |",
           "|---|---|---|---|---|---|"]
    gauss = None
    for g, ns in sorted(groups.items()):
        rs = [row(load(n), level) for n in ns]
        gauss = gauss or rs[0]
        out.append(f"| {g} | {fmt([r['psnr'] for r in rs], 2)} | {fmt([r['ssim'] for r in rs], 3)} | "
                   f"{fmt([r['gain_psnr'] for r in rs], 2)} | {fmt([r['gain_ssim'] for r in rs], 3)} | "
                   f"{fmt([r.get('miou') for r in rs], 3)} |")
    if gauss:
        out.append(f"| gaussian_fill_no_sar (reference) | {gauss['gauss_psnr']:.2f} | {gauss['gauss_ssim']:.3f} | 0 | 0 | "
                   f"{gauss.get('gauss_miou', float('nan')):.3f} |")
    return "\n".join(out)


def pair(a, b, level="headline_25"):
    A, B = load(a), load(b)
    ra = [r for r in A["scenes"] if r["level"] == level]
    rb = {(r["aoi"], r["date"]): r for r in B["scenes"] if r["level"] == level}
    common = [r for r in ra if (r["aoi"], r["date"]) in rb]
    lines = [f"paired {a} minus {b} at {level} over {len(common)} scenes:"]
    for k in ("psnr", "ssim"):
        d = np.array([r["model"][k] - rb[(r["aoi"], r["date"])]["model"][k] for r in common])
        bs = bootstrap_gain(d, [r["aoi"] for r in common])
        lines.append(f"  {k}: {bs['mean_gain']:+.3f}  scene CI [{bs['scene_ci95'][0]:+.3f}, {bs['scene_ci95'][1]:+.3f}]  "
                     f"AOI CI [{bs['aoi_ci95'][0]:+.3f}, {bs['aoi_ci95'][1]:+.3f}]  {bs['scenes_with_gain']}/{bs['n_scenes']} scenes")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--names", nargs="*")
    ap.add_argument("--level", default="headline_25")
    ap.add_argument("--pair", nargs=2)
    a = ap.parse_args()
    if a.pair:
        print(pair(*a.pair, level=a.level))
        return
    names = a.names or sorted(re.sub(r"^eval_|_val\.json$", "", os.path.basename(p))
                              for p in glob.glob(os.path.join(LOGS, "eval_*_val.json")))
    print(table(names, a.level))


if __name__ == "__main__":
    main()
