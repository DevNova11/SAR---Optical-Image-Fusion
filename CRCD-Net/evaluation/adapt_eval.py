"""Does the land-cover classifier agree better with Dynamic World when it is fitted to the scene it reads? Nothing is trained.

    python -I -u evaluation/adapt_eval.py score --split train       # 25 sites, each read by the classifier that never saw its region
    python -I -u evaluation/adapt_eval.py score --split val --ways as_is own_0.25    # the 6 validation sites, once, with what was chosen

A network trained in one place reads another in other light, on other soil. Two old remedies, both at reading time:

    own_A    every normalisation layer takes A parts of its mean and spread from the scene on show and the rest from training
             (A from 0 to 1; 1 is "prediction-time batch normalisation")
    level    the optical bands of a date are first brought to the site's usual light: per band the median and the spread of the
             date are moved to their mean over the site's dates
    level+own_A   both

Scored on clear images and as input of the change reading (its average precision before the four fitted numbers), as in
evaluation/recipe_eval.py. Agreement with Dynamic World, not accuracy against ground truth. The test split is not an option.
Output: logs/looks/adapt_<split>.json.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from evaluation.looks_eval import DATA, OUT, RUNS, summary, table  # noqa: E402

WAYS = ("as_is", "own_0.1", "own_0.25", "own_0.5", "own_1", "level", "level+own_0.25")


@contextlib.contextmanager
def fitted_to(model, seen: np.ndarray, share: float):
    """Within it, the normalisation layers of `model` mix `share` of the scene's own statistics, taken over the pixels that
    were seen, into those of the training scenes. The network is left as it was."""
    import torch
    import torch.nn.functional as F

    if share <= 0:
        yield
        return
    h, w = seen.shape
    mask = torch.from_numpy(np.pad(seen, ((0, -h % 8), (0, -w % 8))).astype(np.float32))[None, None]

    def forward(layer):
        def run(x):
            m = F.interpolate(mask, size=x.shape[-2:], mode="nearest")
            n = m.sum().clamp(min=1)
            mean = (x * m).sum((0, 2, 3)) / n
            var = ((x - mean[None, :, None, None]) ** 2 * m).sum((0, 2, 3)) / n
            mean = (1 - share) * layer.running_mean + share * mean
            var = (1 - share) * layer.running_var + share * var
            y = (x - mean[None, :, None, None]) / torch.sqrt(var[None, :, None, None] + layer.eps)
            return y * layer.weight[None, :, None, None] + layer.bias[None, :, None, None]
        return run

    layers = [m for m in model.modules() if isinstance(m, torch.nn.BatchNorm2d)]
    try:
        for m in layers:
            m.forward = forward(m)
        yield
    finally:
        for m in layers:
            m.__dict__.pop("forward", None)


def levelled(images: List[np.ndarray], seen: List[np.ndarray]) -> List[np.ndarray]:
    """The dates of a site in the same light: per band, median and spread (16th to 84th percentile) moved to their mean over
    the dates."""
    q = np.stack([np.percentile(s2[v], [16, 50, 84], axis=0) for s2, v in zip(images, seen)])  # date, percentile, band
    mid, spread = q[:, 1], np.maximum(q[:, 2] - q[:, 0], 1e-4)
    return [np.clip((s2 - mid[i]) * (spread.mean(0) / spread[i]) + mid.mean(0), 0, 1).astype(np.float32) for i, s2 in enumerate(images)]


def parsed(way: str):
    """'level+own_0.25' -> (True, 0.25)"""
    parts = way.split("+")
    own = [float(p[4:]) for p in parts if p.startswith("own_")]
    return "level" in parts, own[0] if own else 0.0


def site_rows(job) -> List[Dict]:
    aoi, paths, a = job
    import torch
    from threadpoolctl import threadpool_limits

    from evaluation import change_story_eval as SE
    from evaluation import classifier_benchmark as CB
    from evaluation.multidate_eval import _labels, without_frame
    from fusion import eval_fusion as EF
    from fusion import train_fusion as TF
    from provenance import change_story as CS
    from semantics.train_classifier import predict_probs

    torch.set_num_threads(a["threads"])
    rows: List[Dict] = []
    with threadpool_limits(a["threads"]):
        nets = [CB.load_classifier(p) for p in paths]
        site = {k[1]: (s1, s2, without_frame(s1, s2, v)) for k, (s1, s2, v) in TF.load_store(DATA, [aoi]).items()}
        dates = sorted(d for d, v in site.items() if v[2].sum() > 500)
        labels = {d: _labels(aoi, d, site[d][2]) for d in dates}
        even = dict(zip(dates, levelled([site[d][1] for d in dates], [site[d][2] for d in dates])))
        probs: Dict = {}
        for way in a["ways"]:
            level, own = parsed(way)
            for d in dates:
                s1, s2, valid = site[d]
                for run, c in enumerate(nets):
                    with fitted_to(c["model"], valid, own):
                        p = predict_probs(c["model"], c["norm"], s1, even[d] if level else s2, valid).astype(np.float32)
                    probs[(way, run, d)] = p
                    rows.append({"aoi": aoi, "date": d, "on": "clear", "looks": way, "run": run, "cm": EF.confusion(p.argmax(-1), labels[d], valid).tolist()})
        if len(dates) > 1:
            valid = np.logical_and.reduce([site[d][2] for d in dates])
            first, last = _labels(aoi, dates[0], valid), _labels(aoi, dates[-1], valid)
            sure = valid & (first != 255) & (last != 255)
            truth = sure & (first != last)
            if truth.sum() >= SE.MIN_CHANGED:
                for way in a["ways"]:
                    for run in range(len(nets)):
                        near = CS.read_changes([site[d][:2] for d in dates], np.stack([probs[(way, run, d)] for d in dates]), valid).story
                        rows.append({"aoi": aoi, "on": "change", "looks": way, "run": run, "changed": int(truth.sum()),
                                     "ap": SE.average_precision(near[sure], truth[sure]), "p_at_25": SE.precision_at(near[sure], truth[sure])})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", choices=["score"])
    ap.add_argument("--split", choices=["train", "val"], default="train")
    ap.add_argument("--ways", nargs="*", default=list(WAYS), help="the first is the one the others are set against")
    ap.add_argument("--sites", nargs="*", help="only these of the split, for a trial")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args(argv)
    from evaluation.change_story_eval import regions
    from evaluation.recipe_eval import change_table
    from fusion import train_fusion as TF

    region = regions()
    sites = sorted(s for s in TF.load_splits()[a.split] if not a.sites or s in a.sites)
    of = lambda s: [os.path.join(PROJECT_ROOT, "semantics", "weights", "stageD", f"loro_clf_{region[s]}.pt")] if a.split == "train" else RUNS  # noqa: E731
    jobs, t0, rows = [(s, of(s), {"threads": a.threads, "ways": a.ways}) for s in sites], time.time(), []
    with ProcessPoolExecutor(min(a.jobs, len(jobs))) as ex:
        for job, r in zip(jobs, ex.map(site_rows, jobs)):
            rows += r
            print(f"  {job[0]}: {len(r)} rows ({time.time() - t0:.0f} s)", flush=True)
    s = summary([r for r in rows if r["on"] != "change"], ref=a.ways[0])
    s.pop("change", None)
    print(table(s, ref=a.ways[0]) + "\n" + change_table([r for r in rows if r["on"] == "change"]))
    if not a.sites:
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, f"adapt_{a.split}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"split": a.split, "post_hoc": True, "ways": a.ways, "summary": s, "rows": rows}, f)
        print("wrote", os.path.relpath(path, PROJECT_ROOT))


if __name__ == "__main__":
    main()
