"""Land-cover benchmark: gap-filling pipelines vs a no-fill, cloud-aware classifier.

    python -I -u evaluation/landcover_benchmark.py --name dev \
        --fusion fusion/weights/exp/p2_crcdnet_s0.pt fusion/weights/exp/p2_crcdnet_s1.pt ... \
        --clf semantics/weights/exp/c01_p2_saropt_s0.pt

Pipelines, all scored against Dynamic World labels (weak labels, NOT ground truth) on the synthetic-cloud
(hidden) pixels, per cloud-cover level and per land-cover class:

                          rule classifier         trained classifier
    Gaussian fill         gaussian|rule           gaussian|trained
    trained fusion fill   fusion:<cfg>|rule       fusion:<cfg>|trained
    no fill               N/A (needs full optical) nofill|trained   <- cloudy optical + SAR + cloud mask
    true optical          true|rule               true|trained     (upper bounds, not pipelines)

"trained" in every row is the SAME checkpoint. Its recipe already trains with random optical masks and a
validity channel, so the no-fill row needs no extra training: the only difference between rows is whether
a reconstruction step runs first. Fusion checkpoints that differ only by _s<seed> are grouped into one
config (mean +/- std over seeds); classifier checkpoints likewise.

Masks are identical to fusion/eval_fusion.py (same seeds), so the numbers line up with the fusion evals.
The test split needs --phase5-confirmed and is only for the single Phase 5 run.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import warnings
from collections import defaultdict
from itertools import product

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion import train_fusion as TF  # noqa: E402
from fusion.eval_fusion import CLASS_NAMES, LEVELS, confusion, level_mask, load_eval_store, load_fusion_model, miou  # noqa: E402

DEFAULT_LEVELS = ["low_10", "headline_25", "medium_30", "high_60"]


def stem(path):
    return re.sub(r"_s\d+$", "", os.path.splitext(os.path.basename(path))[0])


def load_store_for(split, data_dir, phase5_confirmed):
    if split == "test":
        if not phase5_confirmed:
            raise SystemExit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
        return TF.load_store(data_dir, TF.load_splits()["test"])
    return load_eval_store(split, data_dir)


def run(fusion_paths, clf_paths, split="val", levels=None, data_dir=None, phase5_confirmed=False):
    from semantics.dw_labels import load_dw_labels
    from semantics.land_cover_classifier import LandCoverClassifier
    from semantics.train_classifier import predict_probs
    from semantics.trained_classifier import TrainedLandCoverClassifier

    data_dir = data_dir or os.path.join(PROJECT_ROOT, "data")
    levels = levels or DEFAULT_LEVELS
    store = load_store_for(split, data_dir, phase5_confirmed)
    fusions = {os.path.splitext(os.path.basename(p))[0]: load_fusion_model(p) for p in fusion_paths}
    clfs = {os.path.splitext(os.path.basename(p))[0]: TrainedLandCoverClassifier(p) for p in clf_paths}
    rule = LandCoverClassifier()

    def rule_pred(s1, s2x, valid):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return rule.predict(np.where(valid[..., None], s1, -20.0), np.where(valid[..., None], s2x, 0.0)).class_map

    def clf_pred(c, s1, s2x, valid, vis_opt=None):
        return predict_probs(c.model, c.norm, s1, s2x, valid, vis_opt=vis_opt, zero_sar=not c.use_sar).argmax(-1)

    scenes = []
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        lab = load_dw_labels(key[0], key[1], data_dir, valid=valid)
        lab = lab[0] if lab is not None else np.full(valid.shape, 255, np.uint8)
        for lv in levels:
            hide = level_mask(valid.shape, i, lv)
            hm = hide & valid
            if hm.sum() < 100:
                continue
            vis = ~hide & valid
            fills = {"gaussian": np.clip(TF._gaussian_fill(s2, vis), 0, TF.S2_SCALE)}
            for name, (model, ck) in fusions.items():
                fills[f"fusion:{name}"] = np.clip(TF._predict_scene(model, ck["norm"], s1, s2, valid, hide, "cpu"), 0, TF.S2_SCALE)
            preds = {"true|rule": rule_pred(s1, s2, valid)}
            for fname, f in fills.items():
                s2x = np.where(hm[..., None], f, s2).astype(np.float32)
                preds[f"{fname}|rule"] = rule_pred(s1, s2x, valid)
                for cname, c in clfs.items():
                    preds[f"{fname}|trained:{cname}"] = clf_pred(c, s1, s2x, valid)
            for cname, c in clfs.items():
                preds[f"true|trained:{cname}"] = clf_pred(c, s1, s2, valid)
                preds[f"nofill|trained:{cname}"] = clf_pred(c, s1, s2, valid, vis_opt=~hide)
            scenes.append({"aoi": key[0], "date": key[1], "level": lv,
                           "hidden": {k: confusion(p, lab, hm).tolist() for k, p in preds.items()},
                           "whole": {k: confusion(p, lab, valid).tolist() for k, p in preds.items()}})
        print(f"  {i + 1}/{len(store)} {key[0]} {key[1]}", flush=True)
    return {"split": split, "fusion": [os.path.relpath(p, PROJECT_ROOT) for p in fusion_paths],
            "clf": [os.path.relpath(p, PROJECT_ROOT) for p in clf_paths], "levels": levels, "scenes": scenes}


# ---------------------------------------------------------------- aggregation
def pipeline_rows(keys):
    """Group raw keys like 'fusion:p2_crcdnet_s1|trained:c01_p2_saropt_s0' into rows (fill_group, clf_group)."""
    rows = defaultdict(list)
    for k in keys:
        fill, clf = k.split("|")
        fg = fill if ":" not in fill else "fusion:" + stem(fill.split(":", 1)[1])
        cg = clf if ":" not in clf else "trained:" + stem(clf.split(":", 1)[1])
        rows[(fg, cg)].append(k)
    return rows


def bootstrap_diff(scenes, keys_a, keys_b, region="hidden", n=4000, seed=0):
    """Paired scene bootstrap of mIoU(A) - mIoU(B); A/B confusions pooled over their seed members."""
    rng = np.random.default_rng(seed)
    A = np.array([np.sum([s[region][k] for k in keys_a], 0) for s in scenes])
    B = np.array([np.sum([s[region][k] for k in keys_b], 0) for s in scenes])
    full = miou(A.sum(0))[0] - miou(B.sum(0))[0]
    d = np.empty(n)
    for b in range(n):
        idx = rng.integers(0, len(scenes), len(scenes))
        d[b] = miou(A[idx].sum(0))[0] - miou(B[idx].sum(0))[0]
    return {"diff": float(full), "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
            "p_le_0": float((d <= 0).mean())}


def aggregate(res):
    out = {}
    for lv in res["levels"]:
        sc = [s for s in res["scenes"] if s["level"] == lv]
        rows = pipeline_rows(sc[0]["hidden"].keys())
        L = {"rows": {}, "contrasts": {}}
        for (fg, cg), members in rows.items():
            r = {}
            for region in ("hidden", "whole"):
                per = [miou(np.sum([s[region][k] for s in sc], 0)) for k in members]
                r[region] = {"mIoU_mean": float(np.mean([p[0] for p in per])),
                             "mIoU_std": float(np.std([p[0] for p in per], ddof=1)) if len(per) > 1 else None,
                             "n": len(per), "iou": [None if np.isnan(x) else float(x) for x in np.nanmean([p[1] for p in per], 0)]}
            L["rows"][f"{fg} | {cg}"] = r
        trained = sorted({cg for _, cg in rows if cg.startswith("trained")})
        fusions = sorted({fg for fg, _ in rows if fg.startswith("fusion")})
        for cg in trained:
            nf, ga = rows[("nofill", cg)], rows[("gaussian", cg)]
            L["contrasts"][f"nofill vs gaussian | {cg}"] = bootstrap_diff(sc, nf, ga)
            for fg in fusions:
                L["contrasts"][f"nofill vs {fg} | {cg}"] = bootstrap_diff(sc, nf, rows[(fg, cg)])
                L["contrasts"][f"{fg} vs gaussian | {cg}"] = bootstrap_diff(sc, rows[(fg, cg)], ga)
        for fg in fusions:
            L["contrasts"][f"{fg} vs gaussian | rule"] = bootstrap_diff(sc, rows[(fg, "rule")], rows[("gaussian", "rule")])
        out[lv] = L
    return out


def to_markdown(agg, res):
    order = lambda k: (0 if k.startswith("true") else 1 if k.startswith("gaussian") else 2 if k.startswith("fusion") else 3, k)  # noqa: E731
    lines = [f"# Land-cover benchmark on {res['split']} (mIoU vs Dynamic World, weak labels)",
             f"fusion: {', '.join(res['fusion'])}", f"classifier: {', '.join(res['clf'])}",
             "Rows = fill | classifier. mean ± std over seed members (n). `nofill | rule` is N/A: the rule classifier needs complete optical."]
    for lv, L in agg.items():
        lines.append(f"\n## {lv} (scored on hidden pixels; last column = whole scene)")
        lines.append("| pipeline | mIoU hidden | " + " | ".join(CLASS_NAMES) + " | mIoU whole scene |")
        lines.append("|---|---|" + "---|" * len(CLASS_NAMES) + "---|")
        for name in sorted(L["rows"], key=order):
            r = L["rows"][name]
            h, w = r["hidden"], r["whole"]
            sd = f" ± {h['mIoU_std']:.3f}" if h["mIoU_std"] is not None else ""
            sdw = f" ± {w['mIoU_std']:.3f}" if w["mIoU_std"] is not None else ""
            tag = " (upper bound)" if name.startswith("true") else ""
            lines.append(f"| {name}{tag} | {h['mIoU_mean']:.3f}{sd} (n={h['n']}) | "
                         + " | ".join("-" if x is None else f"{x:.2f}" for x in h["iou"]) + f" | {w['mIoU_mean']:.3f}{sdw} |")
        lines.append("\n| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |\n|---|---|---|---|")
        for k, c in L["contrasts"].items():
            lines.append(f"| {k} | {c['diff']:+.4f} | [{c['ci95'][0]:+.4f}, {c['ci95'][1]:+.4f}] | {c['p_le_0']:.3f} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--fusion", nargs="+", required=True)
    ap.add_argument("--clf", nargs="+", required=True)
    ap.add_argument("--split", default="val", choices=["val", "select", "test"])
    ap.add_argument("--phase5-confirmed", action="store_true")
    ap.add_argument("--levels", nargs="*", default=DEFAULT_LEVELS, choices=list(LEVELS))
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args()
    if a.threads:
        import torch

        torch.set_num_threads(a.threads)
    out_dir = a.out_dir or os.path.join(PROJECT_ROOT, "results" if a.split == "test" else "logs")
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    res = run(a.fusion, a.clf, a.split, a.levels, phase5_confirmed=a.phase5_confirmed)
    agg = aggregate(res)
    md = to_markdown(agg, res)
    base = os.path.join(out_dir, f"landcover_benchmark_{a.name}_{a.split}")
    with open(base + ".json", "w") as f:
        json.dump({"raw": res, "aggregate": agg}, f)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(md + "\n")
    print(md.encode("ascii", "replace").decode())
    print(f"\nsaved {base}.json/.md ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
