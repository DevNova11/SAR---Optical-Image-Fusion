"""Does the change reading of the Provenance page (provenance/change_story.py) agree with Dynamic World?

    python -I -u evaluation/change_story_eval.py fit                        # 25 training sites -> logs/change_story/training.json
    python -I -u evaluation/change_story_eval.py score --split selection    # the 4 selection sites, weights of the 21 others
    python -I -u evaluation/change_story_eval.py score --split val          # the 6 validation sites, weights of all 25
    python -I -u evaluation/change_story_eval.py score --split val --two    # the same, but only a site's first and last date is read
    python -I -u evaluation/change_story_eval.py score --split val --together   # the classifier's three runs averaged
    python -I evaluation/change_story_eval.py claims                        # verdicts on the validation rows
    python -I evaluation/change_story_eval.py seasons                       # does Dynamic World see more change between two seasons?

docs/reproduce.md has the commands behind each logged file, those behind the web app's page among them.

The question is always the same: between a site's first and last date, which pixels changed class? The answer to compare
with is Dynamic World's: its class differs between the two dates, on pixels where it is sure of both. That is agreement with
Dynamic World, not ground truth, and part of what it calls a change is its own flicker.

What is compared, each step adding one thing:
    rules      the hand-set rules of August 2026 (run_provenance_pipeline.py), first date against last
    maps       the same comparison with the trained classifier's maps
    story      one switch against none, read over all dates, pixel by pixel
    near       the same, averaged over a 20 m neighbourhood
    full       plus the change in the two images, as a likelihood

`fit` finds the four numbers of `full`. A classifier is too sure of itself on sites it was trained on, so each training site
is read by the leave-one-region-out classifier that never saw its region (semantics/weights/stageD/loro_clf_*.pt), and is
scored with numbers fitted without its region. Another classifier gets numbers of its own, kept beside the first ones:

    ... fit --loro "semantics/weights/soft/x1_{region}_s*.pt" --tag x1      # -> training_x1.json; runs found are averaged
    ... score --split val --together --clf <its files> --tag x1             # with those numbers -> val_averaged_x1.json

Two recipes can be read together, each counting half (section X.3). This is how the web app reads:

    ... fit --loro "semantics/weights/soft/b0_{region}_s0.pt" --second "semantics/weights/soft/s1_{region}_s0.pt" --tag b0_s1
    ... score --split val --together --clf <c06> --second semantics/weights/soft/s1_s0.pt --tag b0_s1

Section AB of docs/experiments.md found that swaps between crops and trees cannot be believed in a new region. With --apart
they are left out; the names of those files end in "_apart". The web app does that with the numbers it always uses, so
nothing is fitted, only scored:
    ... fit <as above> --apart --numbers training_b0_s1                     # -> training_b0_s1_apart.json
    ... score <as above> --apart --numbers training_b0_s1                   # -> val_averaged_b0_s1_apart.json

kinds      by what the reading calls a change, and by what it is on Dynamic World's maps: how much of it is right and found
ap         average precision: how well the pixels are put in order, whatever the bar; chance is the share that changed
p_at_25    of the pixels flagged when a quarter of the changed ones has been found, the share that did change
hotspots   patches of flagged pixels. One can be judged if Dynamic World is sure of at least 30% of it, and it holds up if at
           least half of those pixels changed

Sites with fewer than MIN_CHANGED changed pixels have no meaningful ap and count for the hotspots only. Post hoc work of
December 2026. The test split is spent, so there is no option for it here.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Optional, Sequence

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from provenance import change_story as CS  # noqa: E402

DATA = os.path.join(PROJECT_ROOT, "data")
OUT = os.path.join(PROJECT_ROOT, "logs", "change_story")
LORO = "semantics/weights/stageD/loro_clf_{region}.pt"
APART = "_apart"  # ends the names of the files made without the swaps between crops and trees
RUNS = [os.path.join(PROJECT_ROOT, "semantics", "weights", "exp", f"{c}_s{s}.pt")
        for c in ("c06_p2_balanced", "c01_p2_saropt") for s in range(3)]
STEPS = ("rules", "maps", "story", "near", "full")
MIN_CHANGED = 200  # labelled pixels
SAMPLE = 20_000  # pixels per site for the fit
JUDGED, HELD = 0.3, 0.5
EDGES = (0, .03, .05, .1, .2, .3, .4, .5, .6, .7, .8, 1.01)
KINDS = ("crops to trees", "trees to crops", "to built-up land", "to or from water", "anything else")
MIN_NAMED = 100  # labelled pixels of a kind; with fewer at a site its share says nothing
MID = {"ap": 0.02, "f1": 0.02, "held": 0.05}  # smallest differences that would matter, set before the validation run


def stem(path: str) -> str:
    return os.path.splitext(os.path.basename(path))[0]


def recipes_of(clf) -> List[List[str]]:
    """What `site_rows` reads as one classifier: a file, the files of its runs, or several recipes with the files of each."""
    if isinstance(clf, str):
        return [[clf]]
    return [list(clf)] if isinstance(clf[0], str) else [list(r) for r in clf]


# ---------------------------------------------------------------- scores
def average_precision(score: np.ndarray, truth: np.ndarray) -> Optional[float]:
    if not truth.any():
        return None
    order = np.argsort(-score, kind="stable")
    hit = truth[order]
    # pixels with the same score stand or fall together
    last = np.r_[np.flatnonzero(np.diff(score[order])), len(hit) - 1]
    tp = np.cumsum(hit)[last]
    return float((np.diff(np.r_[0, tp]) * tp / (last + 1)).sum() / truth.sum())


def precision_at(score: np.ndarray, truth: np.ndarray, recall: float = 0.25) -> Optional[float]:
    if not truth.any():
        return None
    order = np.argsort(-score, kind="stable")
    hit = np.cumsum(truth[order])
    last = np.r_[np.flatnonzero(np.diff(score[order])), len(hit) - 1]
    i = last[np.searchsorted(hit[last], recall * truth.sum())]
    return float(hit[i] / (i + 1))


def flagged(mask: np.ndarray, truth: np.ndarray, sure: np.ndarray) -> Dict[str, int]:
    return {"hit": int((mask & truth).sum()), "judged": int((mask & sure).sum()), "pixels": int(mask.sum())}


def judge_patches(rank: np.ndarray, n: int, truth: np.ndarray, sure: np.ndarray) -> List[Dict]:
    """One entry per hotspot 1..n of a label map, in rank order: its size, whether it can be judged and holds up."""
    size, k, t = (np.bincount(rank[m], minlength=n + 1)[1:] for m in (rank > 0, sure & (rank > 0), truth & (rank > 0)))
    return [{"pixels": int(a), "judged": bool(b >= JUDGED * a and b > 0), "held": bool(b > 0 and c >= HELD * b)} for a, b, c in zip(size, k, t)]


def kind_of(before: np.ndarray, after: np.ndarray) -> np.ndarray:
    """Index into KINDS of a change from one class to another; -1 where the two are the same."""
    names = CS.CLASS_NAMES
    urban, water = names.index("Urban"), names.index("Water")
    before, after = np.asarray(before), np.asarray(after)
    return np.select([before == after, (before == CS.FARMLAND) & (after == CS.FOREST), (before == CS.FOREST) & (after == CS.FARMLAND), after == urban,
                      (after == water) | (before == water)], [-1, 0, 1, 2, 3], 4)


def by_pair(before: np.ndarray, after: np.ndarray, *masks: np.ndarray) -> List[List[int]]:
    """[class before, class after, pixels of the first mask, of the first and the second, ...] for every pair that occurs."""
    k = len(CS.CLASS_NAMES)
    code = before.astype(np.int64) * k + after
    n = [np.bincount(code[np.logical_and(masks[0], m)], minlength=k * k) for m in masks]
    return [[int(c // k), int(c % k), *(int(v[c]) for v in n)] for c in np.flatnonzero(n[0])]


# ---------------------------------------------------------------- one site
def _softmax(z: np.ndarray) -> np.ndarray:
    e = np.exp(z - z.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def _rules(aoi: str, dates: Sequence[str], valid: np.ndarray):
    """The August engine as it is -> (two-date score, changed, its hotspots as a rank map, how many, first new date)."""
    from skimage import measure

    from run_provenance_pipeline import run_provenance_pipeline

    r = run_provenance_pipeline(aoi, dates=list(dates), data_dir=DATA)
    probs = np.stack([r.probability_series[0], r.probability_series[-1]])
    label = np.asarray(r.provenance.hotspot_label_matrix)
    by_box = {tuple(p.bbox): p.label for p in measure.regionprops(label)}
    rank = np.zeros(label.shape, np.int32)
    spots = r.provenance.hotspots
    for h in spots:
        rank[label == by_box[tuple(h.bounding_box)]] = h.rank
    return CS.read_story(probs)[0], np.asarray(r.trajectory.changed_mask, bool) & valid, np.where(valid, rank, 0), len(spots), np.asarray(r.persistence.first_detected_step_map)


def site_rows(job) -> List[Dict]:
    """Every step on one site, one row per classifier (a file, or a list of files whose probabilities are averaged, or a list of
    such lists: the runs of each recipe are averaged first, then the recipes).
    `weights`: the four numbers, or None to keep the raw signs too; `ends_only`: only the first and the last date is read, as
    when a visitor of the web app picks just two; `swaps`: those between crops and trees count as well."""
    aoi, clfs, weights, threads, ends_only, swaps = job
    import torch
    from threadpoolctl import threadpool_limits

    from evaluation import classifier_benchmark as CB
    from evaluation.multidate_eval import _labels, without_frame
    from fusion import train_fusion as TF
    from semantics.train_classifier import predict_logits
    from semantics.updated_map import known_probs

    torch.set_num_threads(threads)
    with threadpool_limits(threads):
        store = {k[1]: v for k, v in TF.load_store(DATA, [aoi]).items()}
        dates = sorted(d for d, (s1, s2, v) in store.items() if without_frame(s1, s2, v).sum() > 500)
        if ends_only:
            dates = [dates[0], dates[-1]]
        seen = {d: without_frame(*store[d]) for d in dates}
        valid = np.logical_and.reduce(list(seen.values()))
        labels = np.stack([_labels(aoi, d, valid) for d in dates])
        sure = valid & (labels[0] != 255) & (labels[-1] != 255)
        truth = sure & (labels[0] != labels[-1])
        loose = [known_probs(aoi, d, valid, DATA) for d in (dates[0], dates[-1])]  # sure or not
        known = np.logical_and.reduce([valid] + [~np.isnan(p[..., 0]) if p is not None else np.zeros_like(valid) for p in loose])
        moved = known & (np.argmax(np.nan_to_num(loose[0]), -1) != np.argmax(np.nan_to_num(loose[1]), -1)) if known.any() else known
        # where Dynamic World sees exactly one switch, and when
        all_sure = valid & (labels != 255).all(0)
        jumps = labels[1:] != labels[:-1]
        once = all_sure & (jumps.sum(0) == 1)
        when = jumps.argmax(0) + 1
        r_score, r_mask, r_rank, r_n, r_step = _rules(aoi, dates, valid)
        rows = []
        for path in clfs:
            recipes = recipes_of(path)
            one = lambda c: [_softmax(predict_logits(c["model"], c["norm"], *store[d][:2], seen[d])) for d in dates]  # noqa: E731
            probs = np.mean([np.mean([one(CB.load_classifier(p)) for p in files], 0) for files in recipes], 0)
            read = CS.read_changes([store[d][:2] for d in dates], probs, valid, weights, swaps)
            two = CS.read_story(probs[[0, -1]])
            score = {"rules": r_score, "maps": two[0], "story": np.where(read.aside, 0, CS.read_story(probs)[0]), "near": read.story, "full": read.likelihood}
            enough = truth.sum() >= MIN_CHANGED
            row = {"aoi": aoi, "clf": "&".join("+".join([stem(files[0]), *(stem(p).rsplit("_s", 1)[-1] for p in files[1:])]) for files in recipes), "dates": dates, "valid": int(valid.sum()), "labelled": int(sure.sum()), "changed": int(truth.sum()),
                   "ap": {k: average_precision(s[sure], truth[sure]) if enough else None for k, s in score.items()},
                   "p_at_25": {k: precision_at(s[sure], truth[sure]) if enough else None for k, s in score.items()},
                   "flagged": {"rules": flagged(r_mask, truth, sure), "maps": flagged(valid & (probs[0].argmax(-1) != probs[-1].argmax(-1)), truth, sure)},
                   "any_label": {"changed": int(moved.sum()), "labelled": int(known.sum()), "rules": flagged(r_mask, moved, known)},
                   "hotspots": {"rules": judge_patches(r_rank, r_n, truth, sure)}, "date": {}, "class": {}, "named": {}}
            for name, bar in CS.BARS.items():
                mask = valid & (read.likelihood >= bar)
                spots, rank = CS.patches(read, bar, CS.MIN_PIXELS)
                row["flagged"][name] = flagged(mask, truth, sure)
                row["any_label"][name] = flagged(mask, moved, known)
                row["hotspots"][name] = judge_patches(rank, len(spots), truth, sure)
                before, after, step = CS.named(read, spots, rank)
                row["named"][name] = by_pair(before, after, mask & (step > 0), sure, truth)
                hit = mask & truth & read.own
                row["class"][name] = {"hit": int(hit.sum()), "after": int((hit & (read.after == labels[-1])).sum())}
                m = mask & once & read.own
                row["date"][name] = {"judged": int(m.sum()), "same": int((m & (read.step == when)).sum())} if len(dates) > 2 else None
            row["on_dynamic_world"] = by_pair(labels[0], labels[-1], truth, *(read.likelihood >= bar for bar in CS.BARS.values()))
            m = r_mask & once
            row["date"]["rules"] = {"judged": int(m.sum()), "same": int((m & (r_step == when)).sum())} if len(dates) > 2 else None
            at = np.digitize(read.likelihood[sure], EDGES) - 1
            row["said_and_true"] = [np.bincount(at, minlength=len(EDGES) - 1).tolist(), np.bincount(at[truth[sure]], minlength=len(EDGES) - 1).tolist()]
            if weights is None:
                pick = np.flatnonzero(sure.ravel())
                pick = np.random.default_rng(0).choice(pick, min(SAMPLE, len(pick)), replace=False)
                row["sample"] = (CS.signs(read.story, read.optical, read.radar).reshape(-1, 3)[pick], truth.ravel()[pick])
            rows.append(row)
    return rows


# ---------------------------------------------------------------- the season of the dates
def season_gap(d1: str, d2: str) -> int:
    """Days of the year between two dates, whatever their years: 0 to 182 (web/src/lib/season.ts seasonGap)."""
    import datetime as dt

    a, b = (dt.date(2001, *(int(x) for x in d[5:].replace("02-29", "03-01").split("-"))).timetuple().tm_yday for d in (d1, d2))
    return min(abs(a - b), 365 - abs(a - b))


def season_pairs(aoi: str) -> List[Dict]:
    """Every pair of dates of a site: the share of the ground Dynamic World is sure of on both whose class differs."""
    import datetime as dt
    from itertools import combinations

    from evaluation.multidate_eval import _labels, without_frame
    from fusion import train_fusion as TF

    seen = {k[1]: without_frame(*v) for k, v in TF.load_store(DATA, [aoi]).items()}
    labels = {d: _labels(aoi, d, v) for d, v in sorted(seen.items())}
    rows = []
    for a, b in combinations(labels, 2):
        both = (labels[a] != 255) & (labels[b] != 255)
        if both.sum() >= 2000:
            years = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days / 365.25
            rows.append({"aoi": aoi, "d1": a, "d2": b, "years": round(years, 2), "season_gap": season_gap(a, b), "changed": float((labels[a] != labels[b])[both].mean())})
    return rows


def seasons(rows: List[Dict], one: int = 45) -> Dict:
    """Pairs within one season (`one` days of the year) against pairs from two, on the sites that have both kinds."""
    kind = lambda r: "one" if r["season_gap"] <= one else "two"  # noqa: E731
    by: Dict[str, Dict[str, List]] = {}
    for r in rows:
        by.setdefault(r["aoi"], {"one": [], "two": []})[kind(r)].append((r["changed"], r["years"]))
    sites = {a: {k: {"pairs": len(v), "changed": float(np.mean(v, 0)[0]), "years": float(np.mean(v, 0)[1])} for k, v in x.items()} for a, x in sorted(by.items()) if x["one"] and x["two"]}
    return {"one_season_days": one, "pairs": len(rows), "sites_with_both": sites, "more_between_seasons": sum(s["two"]["changed"] > s["one"]["changed"] for s in sites.values()),
            **{k: {"changed": _mean([s[k]["changed"] for s in sites.values()]), "years": _mean([s[k]["years"] for s in sites.values()])} for k in ("one", "two")}}


def run(jobs, workers: int) -> List[Dict]:
    rows, t = [], time.time()
    with ProcessPoolExecutor(min(workers, len(jobs))) as ex:
        for job, r in zip(jobs, ex.map(site_rows, jobs)):
            rows += r
            print(f"  {job[0]}: {len(r)} readings ({time.time() - t:.0f} s)", flush=True)
    return rows


# ---------------------------------------------------------------- the four numbers
def fit_weights(samples: Sequence) -> Dict[str, float]:
    """Logistic regression of "changed for Dynamic World" on the three signs; every site counts the same."""
    from sklearn.linear_model import LogisticRegression

    x, y = np.concatenate([s[0] for s in samples]), np.concatenate([s[1] for s in samples])
    w = np.concatenate([np.full(len(s[1]), 1 / len(s[1])) for s in samples])
    mu, sd = x.mean(0), x.std(0) + 1e-9
    m = LogisticRegression(C=1.0, max_iter=1000).fit((x - mu) / sd, y, sample_weight=w / w.mean())
    k = m.coef_[0] / sd
    return {"base": round(float(m.intercept_[0] - (k * mu).sum()), 3), **{n: round(float(v), 3) for n, v in zip(("story", "optical", "radar"), k)}}


def fitted(name: str = "training") -> Dict:
    """What a fit wrote down; "training" is the one of section V, with whose four numbers the web app reads."""
    with open(os.path.join(OUT, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def unseen(pattern: str, region: str):
    """The classifier files that never saw a region: one file, or a list whose probabilities are averaged."""
    if "{region}" not in pattern:
        raise SystemExit("--loro needs {region}: a site is only read by a classifier that never saw its region")
    files = sorted(glob.glob(os.path.join(PROJECT_ROOT, pattern.replace("{region}", region))))
    if not files:
        raise SystemExit(f"no classifier without {region}: {pattern}")
    return files if len(files) > 1 else files[0]


def regions() -> Dict[str, str]:
    """{training or validation site: its leave-one-region-out region}"""
    out = {}
    for f in sorted(glob.glob(os.path.join(PROJECT_ROOT, "evaluation", "folds", "loro_*.json"))):
        if not f.endswith(("_select.json", "_summary.json")):
            fold = json.load(open(f, encoding="utf-8"))
            out.update({a: fold["region"] for a in fold["val"]})
    return out


# ---------------------------------------------------------------- tables
def _mean(v) -> Optional[float]:
    v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else None


def per_site(rows: List[Dict], value) -> Dict[str, Optional[float]]:
    """{site: mean over the classifier's runs}; a site without the value is left out."""
    out: Dict[str, List[float]] = {}
    for r in rows:
        v = value(r)
        if v is not None:
            out.setdefault(r["aoi"], []).append(v)
    return {a: float(np.mean(v)) for a, v in out.items()}


def precision(f: Dict[str, int]) -> Optional[float]:
    return f["hit"] / f["judged"] if f["judged"] else None


def f1(f: Dict[str, int], changed: int) -> Optional[float]:
    return 2 * f["hit"] / (f["judged"] + changed) if changed >= MIN_CHANGED else None


def held(spots: List[Dict], first: Optional[int] = None, least: int = 3) -> Optional[float]:
    """Of a site's judged hotspots (or the `first` of them), the share that holds up; None with fewer than `least`."""
    j = [s["held"] for s in spots if s["judged"]][:first]
    return float(np.mean(j)) if len(j) >= least else None


def by_kind(rows: List[Dict]) -> Optional[Dict]:
    """How much can be believed of each kind of change, and how much of it is found. `named`: by what the reading calls it, per
    bar the pixels shown, the share that changed on Dynamic World's maps too (mean over the sites with at least MIN_NAMED
    labelled pixels of the kind, and over all pixels). `there`: by what it is on Dynamic World's maps, the share shown."""
    if not rows or not all("named" in r for r in rows):
        return None
    n_runs = len({r["clf"] for r in rows})

    def total(pairs, kind):
        got = [p[2:] for p in pairs if kind_of(p[0], p[1]) == kind]
        return np.sum(got, 0) if got else None

    def one(pick, over, hit, n):
        """(mean over sites, their number, over all pixels, pixels) of hit / over"""
        v = [(r["aoi"], pick(r)) for r in rows]
        sums = np.sum([x for _, x in v if x is not None] or [np.zeros(n)], 0)
        sites: Dict[str, List[float]] = {}
        for aoi, x in v:
            if x is not None and x[over] >= MIN_NAMED:
                sites.setdefault(aoi, []).append(x[hit] / x[over])
        return {"mean": _mean([float(np.mean(s)) for s in sites.values()]), "sites": len(sites), "all": float(sums[hit] / sums[over]) if sums[over] else None,
                "pixels": float(sums[0] / n_runs)}

    bars = list(CS.BARS)
    return {"named": {b: {k: one(lambda r: total(r["named"][b], i), 1, 2, 3) for i, k in enumerate(KINDS)} for b in bars},
            "there": {b: {k: one(lambda r: total(r["on_dynamic_world"], i), 0, 1 + j, 1 + len(bars)) for i, k in enumerate(KINDS)} for j, b in enumerate(bars)}}


def summary(rows: List[Dict]) -> Dict:
    out: Dict = {}
    for clf in sorted({r["clf"].rsplit("_s", 1)[0] for r in rows}):
        rs = [r for r in rows if r["clf"].rsplit("_s", 1)[0] == clf]
        n_runs = len({r["clf"] for r in rs})
        flags = [k for k in rs[0]["flagged"]]
        out[clf] = {
            "runs": n_runs, "sites": len({r["aoi"] for r in rs}),
            "sites_with_change": len(per_site(rs, lambda r: r["ap"]["full"])),
            "changed_share": _mean(per_site(rs, lambda r: r["changed"] / max(r["labelled"], 1)).values()),
            "steps": {k: {"ap": _mean(per_site(rs, lambda r: r["ap"][k]).values()), "p_at_25": _mean(per_site(rs, lambda r: r["p_at_25"][k]).values())} for k in STEPS},
            "flagged": {k: {
                "share_of_site": _mean(per_site(rs, lambda r: r["flagged"][k]["pixels"] / r["valid"]).values()),
                "precision": _mean(per_site(rs, lambda r: precision(r["flagged"][k]) if r["changed"] >= MIN_CHANGED else None).values()),
                "recall": _mean(per_site(rs, lambda r: r["flagged"][k]["hit"] / r["changed"] if r["changed"] >= MIN_CHANGED else None).values()),
                "f1": _mean(per_site(rs, lambda r: f1(r["flagged"][k], r["changed"])).values()),
                "precision_pooled": sum(r["flagged"][k]["hit"] for r in rs) / max(sum(r["flagged"][k]["judged"] for r in rs), 1),
                "recall_pooled": sum(r["flagged"][k]["hit"] for r in rs) / max(sum(r["changed"] for r in rs), 1),
                "could_be_judged": sum(r["flagged"][k]["judged"] for r in rs) / max(sum(r["flagged"][k]["pixels"] for r in rs), 1),
                "precision_any_label": None if k == "maps" else sum(r["any_label"][k]["hit"] for r in rs) / max(sum(r["any_label"][k]["judged"] for r in rs), 1),
            } for k in flags},
            "hotspots": {k: {
                "per_site": _mean(per_site(rs, lambda r: len(r["hotspots"][k])).values()),
                "judged": sum(s["judged"] for r in rs for s in r["hotspots"][k]) / n_runs,
                "held": sum(s["held"] and s["judged"] for r in rs for s in r["hotspots"][k]) / max(sum(s["judged"] for r in rs for s in r["hotspots"][k]), 1),
                "held_per_site": _mean(per_site(rs, lambda r: held(r["hotspots"][k])).values()),
                "held_first_ten": _mean(per_site(rs, lambda r: held(r["hotspots"][k], 10)).values()),
            } for k in rs[0]["hotspots"]},
            "date": {k: (lambda d: {"judged": sum(x["judged"] for x in d) / n_runs, "same": sum(x["same"] for x in d) / max(sum(x["judged"] for x in d), 1)})(
                [r["date"][k] for r in rs if r["date"][k]]) for k in rs[0]["date"]},
            "kinds": by_kind(rs),
            "class_right": {k: sum(r["class"][k]["after"] for r in rs) / max(sum(r["class"][k]["hit"] for r in rs), 1) for k in rs[0]["class"]},
            "said_and_true": [{"from": a, "pixels": int(n), "changed": h / n if n else None} for a, n, h in zip(
                EDGES, np.sum([r["said_and_true"][0] for r in rs], 0), np.sum([r["said_and_true"][1] for r in rs], 0))],
        }
    return out


def table(s: Dict) -> str:
    pct = lambda v: "-" if v is None else f"{100 * v:.0f}%"  # noqa: E731
    num = lambda v: "-" if v is None else f"{v:.3f}"  # noqa: E731
    text = []
    for clf, x in s.items():
        text += [f"### {clf}: {x['runs']} run(s), {x['sites']} sites, {x['sites_with_change']} with at least {MIN_CHANGED} changed pixels ({pct(x['changed_share'])} changed on average)", "",
                 "| step | average precision | right when a quarter is found |", "|---|---|---|",
                 *(f"| {k} | {num(v['ap'])} | {pct(v['p_at_25'])} |" for k, v in x["steps"].items()), "",
                 "| flagged by | share of the site | of it changed too | of all changed found | F1 | on all labels | hotspots a site | hold up | per site | first ten | same first date |",
                 "|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, f in x["flagged"].items():
            h, d = x["hotspots"].get(k), x["date"].get(k)
            text.append(f"| {k} | {100 * f['share_of_site']:.1f}% | {pct(f['precision'])} | {pct(f['recall'])} | {num(f['f1'])} | {pct(f['precision_any_label'])} | "
                        + (f"{h['per_site']:.0f} | {pct(h['held'])} of {h['judged']:.0f} | {pct(h['held_per_site'])} | {pct(h['held_first_ten'])}" if h else "- | - | - | -")
                        + f" | {pct(d['same']) if d and d['judged'] >= 30 else '-'} |")
        text += ["", "likelihood said, share that changed: " + ", ".join(f"{e['from']}+: {pct(e['changed'])} of {e['pixels']}" for e in x["said_and_true"]),
                 "new class as in Dynamic World, of the pixels rightly flagged: " + ", ".join(f"{k} {pct(v)}" for k, v in x["class_right"].items()), ""]
        if x.get("kinds"):
            text += ["| kind of change, at 30% or more | shown (pixels) | right, mean of the sites | right, all pixels | on Dynamic World's maps (pixels) | found, mean of the sites | found, all pixels |", "|---|---|---|---|---|---|---|"]
            for k in KINDS:
                a, b = x["kinds"]["named"]["balanced"][k], x["kinds"]["there"]["balanced"][k]
                text.append(f"| {k} | {a['pixels']:.0f} | {pct(a['mean'])} ({a['sites']}) | {pct(a['all'])} | {b['pixels']:.0f} | {pct(b['mean'])} ({b['sites']}) | {pct(b['all'])} |")
            text.append("")
    return "\n".join(text)


def write(name: str, res: Dict) -> str:
    from utils.atomic_io import replace_with_retry

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".json")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(res, f)
    replace_with_retry(path + ".tmp", path)
    return os.path.relpath(path, PROJECT_ROOT)


# ---------------------------------------------------------------- verdicts
def claims(rows: List[Dict], clf: str = "c06_p2_balanced") -> List[Dict]:
    """The comparisons fixed before the validation run, by the study's rule (evaluation/stats.py); one value per site, the
    mean over the classifier's three runs."""
    from evaluation import stats as ST

    rs = [r for r in rows if r["clf"].startswith(clf)]
    ap = lambda k: per_site(rs, lambda r: r["ap"][k])  # noqa: E731
    f = lambda k: per_site(rs, lambda r: f1(r["flagged"][k], r["changed"]))  # noqa: E731
    h = lambda k: per_site(rs, lambda r: held(r["hotspots"][k]))  # noqa: E731
    pairs = [("ap_rules", "ap", ap("full"), ap("rules"), "likelihood vs the hand-set rules, average precision"),
             ("f1_rules", "f1", f("balanced"), f("rules"), "likelihood of 30% or more vs what the rules flag, F1"),
             ("held_rules", "held", h("balanced"), h("rules"), "hotspots that hold up, the same two"),
             ("ap_maps", "ap", ap("full"), ap("maps"), "likelihood vs comparing two trained maps, average precision"),
             ("ap_dates", "ap", ap("story"), ap("maps"), "all dates vs the first and the last, average precision"),
             ("ap_near", "ap", ap("near"), ap("story"), "20 m neighbourhood vs single pixels, average precision"),
             ("ap_images", "ap", ap("full"), ap("near"), "with the change in the two images vs without, average precision")]
    out = []
    for key, metric, a, b, name in pairs:
        sites = sorted(set(a) & set(b))
        if sites:
            out.append({"id": key, **ST.compare_metric([a[s] for s in sites], [b[s] for s in sites], sites, name, metric)})
    return ST.family_verdicts(out, mid=MID)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["fit", "score", "claims", "seasons"])
    ap.add_argument("--split", choices=["selection", "val"], default="val")
    ap.add_argument("--clf", nargs="*", default=RUNS)
    ap.add_argument("--two", action="store_true", help="part score: read only the first and the last date of a site")
    ap.add_argument("--together", action="store_true", help="average the runs of a classifier (..._s0, ..._s1, ...) instead of scoring each")
    ap.add_argument("--loro", default=LORO, help="part fit: the classifiers that never saw a region; with a * the runs found are averaged")
    ap.add_argument("--second", nargs="*", default=[], help="the files of a second recipe (part fit: a pattern as in --loro), read together with the first; each counts half")
    ap.add_argument("--tag", default="", help="ends the names of the files read and written, for another classifier with numbers of its own")
    ap.add_argument("--apart", action="store_true", help="leave out swaps between crops and trees")
    ap.add_argument("--numbers", default="", help="take the four numbers of this fit (training, training_b0, ...) instead of the ones that go with the other options")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args(argv)
    if a.second and not (a.tag and (a.part == "fit" or a.together)):
        ap.error("--second needs a --tag of its own and, to score, --together")
    from fusion import train_fusion as TF
    from fusion.protocol import load_selection

    tag, swaps = (f"_{a.tag}" if a.tag else "") + (APART if a.apart else ""), not a.apart
    if a.part == "fit":
        region, train = regions(), sorted(TF.load_splits()["train"])
        files = {g: unseen(a.loro, g) for g in sorted(set(region[s] for s in train))}
        if a.second:
            files = {g: recipes_of(f) + [r for p in a.second for r in recipes_of(unseen(p, g))] for g, f in files.items()}
        if a.numbers:
            weights, fold = (fitted(a.numbers)[k] for k in ("weights", "fold_weights"))
        else:
            rows = run([(s, [files[region[s]]], None, a.threads, False, swaps) for s in train], a.jobs)
            sample = {r["aoi"]: r.pop("sample") for r in rows}
            chosen = set(load_selection())
            fold = {g: fit_weights([v for s, v in sample.items() if region[s] != g]) for g in sorted(set(region[s] for s in train))}
            weights = {"all": fit_weights(list(sample.values())), "without_selection": fit_weights([v for s, v in sample.items() if s not in chosen])}
        print(json.dumps(weights, indent=1))
        rows = run([(s, [files[region[s]]], fold[region[s]], a.threads, False, swaps) for s in train], a.jobs)
        for r in rows:
            r["clf"] = "loro_clf_s0"
        res = {"split": "train", "how": "every site read by the classifier and scored with the numbers of the other five regions", "loro": a.loro, "second": a.second, "swaps": swaps,
               "numbers": a.numbers or "training" + tag, "runs_averaged": max(sum(map(len, recipes_of(f))) for f in files.values()), "weights": weights, "fold_weights": fold,
               "summary": summary(rows), "rows": rows}
        print(table(res["summary"]), "\nwrote", write("training" + tag, res))
    elif a.part == "score":
        sites = sorted(load_selection() if a.split == "selection" else TF.load_splits()["val"])
        source = a.numbers or "training" + tag
        weights = fitted(source)["weights"]["without_selection" if a.split == "selection" else "all"]
        clfs = a.clf
        if a.together:
            clfs = [[p for p in a.clf if stem(p).rsplit("_s", 1)[0] == f] for f in dict.fromkeys(stem(p).rsplit("_s", 1)[0] for p in a.clf)]
        if a.second:
            clfs = [[files, a.second] for files in clfs]
        rows = run([(s, clfs, weights, a.threads, a.two, swaps) for s in sites], a.jobs)
        res = {"split": a.split, "post_hoc": True, "swaps": swaps, "dates": "first and last" if a.two else "all", "runs_averaged": max(sum(map(len, recipes_of(c))) for c in clfs), "second": a.second,
               "numbers": source, "weights": weights, "bars": CS.BARS, "summary": summary(rows), "rows": rows}
        print(table(res["summary"]), "\nwrote", write(a.split + ("_two_dates" if a.two else "") + ("_averaged" if a.together else "") + tag, res))
    elif a.part == "seasons":
        s = TF.load_splits()
        rows = [r for site in sorted(s["train"] + s["val"]) for r in season_pairs(site)]
        res = {"split": "train and val", "post_hoc": True, **seasons(rows), "rows": rows}
        for site, k in res["sites_with_both"].items():
            print(f"  {site:26s}" + "".join(f"  {n} season{'s' if n == 'two' else ' '} {k[n]['changed']:6.1%} ({k[n]['pairs']} pairs, {k[n]['years']:.1f} years apart)" for n in ("one", "two")))
        print(f"mean over these sites: one season {res['one']['changed']:.1%}, two seasons {res['two']['changed']:.1%}; more between seasons at {res['more_between_seasons']} of {len(res['sites_with_both'])}",
              "\nwrote", write("season_pairs", res))
    else:
        from evaluation import stats as ST

        tail = ("_averaged" if a.together else "") + tag
        rows = json.load(open(os.path.join(OUT, f"val{tail}.json"), encoding="utf-8"))["rows"]
        got = {c: claims(rows, c) for c in sorted({r["clf"].rsplit("_s", 1)[0] for r in rows})}
        text = "\n\n".join(ST.to_markdown(v, c).split("\nRule:")[0].rstrip() for c, v in got.items())
        keep = ("id", "name", "metric", "mean_diff", "verdict", "p_aoi_adj", "family_size", "n")
        slim = {c: [{**{k: r[k] for k in keep}, "aoi_ci": r["aoi"]["ci"], "aoi_p": r["aoi"]["p"], "sign_flip_p": r["sign_flip"]["p"], "n_sites": r["aoi"]["n_aois"],
                     "sites_ahead": round(r["effect"]["frac_aois_improved"] * r["aoi"]["n_aois"])} for r in v] for c, v in got.items()}
        print(text, "\nwrote", write("claims_val" + tail, {"split": "val", "post_hoc": True, "mid": MID, "claims": slim}))
        with open(os.path.join(OUT, f"claims_val{tail}.md"), "w", encoding="utf-8") as f:
            f.write(f"# Claims about the change reading (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)\n\n{text}\n\n"
                    "Agreement with Dynamic World, not accuracy against ground truth.\n")


if __name__ == "__main__":
    main()
