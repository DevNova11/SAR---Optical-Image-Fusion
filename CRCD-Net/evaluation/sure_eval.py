"""Does the land-cover map know where it is right? The numbers of semantics/sureness.py: their fit and their check.

    python -I -u evaluation/sure_eval.py fit --loro semantics/weights/soft/b0_{region}_s0.pt        # -> logs/sure/training.json
    python -I -u evaluation/sure_eval.py fit --again                                                # the same fit from its saved counts
    python -I -u evaluation/sure_eval.py score --clf semantics/weights/exp/c06_p2_balanced_s{run}.pt   # -> logs/sure/val.json
    python -I -u evaluation/sure_eval.py real --loro semantics/weights/soft/b0_{region}_s*.pt       # -> logs/sure/training_real.json

fit    every training site is read by the classifier that never saw its region, under drawn clouds of 25% and 60%, once per way
       of handling the gap. Two numbers per way turn the probability of the class put down into the share of pixels on which
       Dynamic World agrees; every site counts alike. The table is made with numbers fitted without the site's region.
score  the validation sites with those numbers, under the same drawn clouds and under their real clouds. A way holds if in
       every tenth of likelihood with at least 2% of the hidden pixels the share that agrees lies within 10 points of what is
       said (docs/experiments.md Z, fixed before the run). `kept` names the ways the web app shows: HOLDS in semantics/sureness.py.
real   the training sites under their real clouds (data/real_clouds_train, docs/experiments.md AF), by the same rule. The numbers were
       fitted on these sites under drawn clouds, so every site gets those fitted without its region.

Only pixels Dynamic World labels with at least 50% can be judged. The test split is not an option.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Sequence

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from semantics import sureness as SU  # noqa: E402

OUT = os.path.join(PROJECT_ROOT, "logs", "sure")
LEVELS = ("headline_25", "high_60")
WAYS = ("multidate", "baseline", "cloud_aware", "updated")  # as the web app names them (baseline: the Gaussian fill); "fusion" is only checked
FUSION = os.path.join(PROJECT_ROOT, "fusion", "weights", "postP5", "m3_long3k_sardrop_s0.pt")  # the web app's fill model
EDGES = np.concatenate([[0], 1 / (1 + np.exp(-np.linspace(-1.4, 9, 105))), [1.0001]])  # fine near 1, where most pixels are
MIDDLE = np.clip((EDGES[:-1] + EDGES[1:]) / 2, 0.15, 0.99999)
TENTHS = np.array([0, .3, .4, .5, .6, .7, .8, .9, 1.0001])
MIN_SHARE, MAX_OFF = 0.02, 0.10


def counted(probs: np.ndarray, labels: np.ndarray, mask: np.ndarray) -> Dict:
    """How many hidden pixels lie in each bin of the largest probability, and on how many of them Dynamic World agrees."""
    m = mask & (labels != 255)
    p, right = probs.max(-1)[m], (probs.argmax(-1)[m] == labels[m]).astype(float)
    return {"n": np.histogram(p, EDGES)[0].tolist(), "right": np.histogram(p, EDGES, weights=right)[0].astype(int).tolist(), "unlabelled": int((mask & (labels == 255)).sum())}


def site_rows(job) -> List[Dict]:
    aoi, clfs, index, a = job
    import torch
    from threadpoolctl import threadpool_limits

    from evaluation import classifier_benchmark as CB
    from evaluation import real_cloud_eval as RC
    from evaluation.multidate_eval import CHECK_DAYS, DATA, _labels, fills_of, without_frame
    from evaluation.recipe_eval import refuse_known_sites
    from fusion import eval_fusion as EF
    from fusion import multidate as MD
    from fusion import train_fusion as TF
    from semantics import updated_map as UM
    from semantics.train_classifier import predict_logits, softmax_np

    torch.set_num_threads(a["threads"])
    rows: List[Dict] = []
    with threadpool_limits(a["threads"]):
        nets = [CB.load_classifier(p) for p in clfs]
        for c in nets:
            refuse_known_sites(c, aoi)
        fusion = EF.load_fusion_model(FUSION, "cpu") if a["fusion"] else None
        site = {k[1]: (s1, s2, without_frame(s1, s2, v)) for k, (s1, s2, v) in TF.load_store(DATA, [aoi]).items()}
        site = {d: v for d, v in site.items() if v[2].sum() > 500}
        old = {d: UM.known_probs(aoi, d, v[2], DATA) for d, v in site.items()}
        scenes = [(d, level, *site[d], EF.level_mask(site[d][2].shape, index[d], level), site[d][2], _labels(aoi, d, site[d][2]), ()) for d in sorted(site) for level in a.get("levels", LEVELS)]
        for it in RC.load_pair_items(a.get("pairs") or RC.REAL_DIR, [aoi], log=lambda *_: None) if a["real"] else ():
            near = tuple(q for q in site if abs(MD.day_number(q) - MD.day_number(it["meta"]["t_ref"])) <= CHECK_DAYS)
            open_ = without_frame(it["s1"], it["s2_in"], it["valid_in"]) if a.get("pairs") else it["valid_in"]  # the empty border left out, as in the web app
            scenes.append((it["date"], "real", it["s1"], it["s2_in"], open_, it["hide"], it["valid"] & open_, RC.item_labels(it), near))
        layers: Dict = {}
        for d, level, s1, s2, valid, hide, scored, labels, drop in scenes:
            hm = hide & scored
            if labels is None or not (hm & (labels != 255)).any():
                continue
            fills = fills_of(site, d, hide, (), ("regression", "gaussian"), exclude=drop, scene=(s1, s2, valid), layers=layers, robust=True, curved=True)  # the fill of the web app
            if fusion is not None:
                fills["fusion"] = TF._predict_scene(fusion[0], fusion[1]["norm"], s1, s2, valid, hide, "cpu")
            dates = [q for q in MD.other_dates(list(site), d, exclude=drop, min_gap=MD.SHARED_DAYS) if old[q] is not None]
            before = UM.old_map([old[q] for q in dates], [(MD.day_number(d) - MD.day_number(q)) / 365.25 for q in dates]) if dates else None
            for run, c in enumerate(nets):
                look = lambda x, vis=None: predict_logits(c["model"], c["norm"], s1, x, valid, vis_opt=vis, zero_sar=not c["use_sar"])  # noqa: E731, B023
                z = {"cloud_aware": look(s2, ~hide)}
                for name, way in (("regression", "multidate"), ("gaussian", "baseline"), ("fusion", "fusion")):
                    if name in fills:
                        z[way] = look(np.where((hide & valid)[..., None], fills[name], s2).astype(np.float32))
                probs = {k: softmax_np(v) for k, v in z.items()}
                if before is not None and "multidate" in z:
                    probs["updated"] = UM.updated_map(before, z["multidate"], z["cloud_aware"])
                rows += [{"aoi": aoi, "date": d, "level": level, "run": run, "way": k, **counted(p, labels, hm)} for k, p in probs.items()]
    return rows


# ---------------------------------------------------------------- the numbers
def fit(rows: Sequence[Dict], rounds: int = 200) -> List[float]:
    """[a, b] of a logistic regression of "agrees" on the logit of the probability; every site weighs the same."""
    by: Dict[str, List] = {}
    for r in rows:
        by.setdefault(r["aoi"], []).append((r["n"], r["right"]))
    n, k = (sum(np.sum([x[i] for x in v], 0) / max(np.sum([x[0] for x in v]), 1) for v in by.values()) for i in (0, 1))
    x = np.stack([np.ones(len(MIDDLE)), SU.logit(MIDDLE)], 1)

    def loss(w):  # minus the log-likelihood: one valley, so a step that goes down leads to the one answer
        z = x @ w
        return float((n * np.logaddexp(0, z) - k * z).sum())

    w = np.array([0.0, 1.0])
    for _ in range(rounds):
        p = 1 / (1 + np.exp(-(x @ w)))
        step = np.linalg.solve((x * (n * p * (1 - p))[:, None]).T @ x + 1e-9 * np.eye(2), x.T @ (k - n * p))
        while loss(w + step) > loss(w) and np.abs(step).max() >= 1e-9:  # a full Newton step can jump over the valley and away
            step = step / 2
        w = w + step
        if np.abs(step).max() < 1e-9:
            return [round(float(v), 4) for v in w]
    raise RuntimeError(f"the fit did not settle: {w}")


def reliability(rows: Sequence[Dict], numbers) -> Dict:
    """What is said against what is true, in tenths of likelihood, with all pixels of `rows` in one pot. `numbers`: the two of a
    way, or a function that names them for a row."""
    by: Dict = {}
    for r in rows:
        by.setdefault(tuple(numbers(r) if callable(numbers) else numbers), []).append(r)
    n, k = (np.concatenate([np.sum([r[x] for r in rs], 0) for rs in by.values()]).astype(float) for x in ("n", "right"))
    said = np.concatenate([SU.translate(MIDDLE, w) for w in by])
    at = np.digitize(said, TENTHS) - 1
    total = max(n.sum(), 1)
    bins = []
    for i in range(len(TENTHS) - 1):
        m = at == i
        if n[m].sum():
            bins.append({"from": float(TENTHS[i]), "to": float(min(TENTHS[i + 1], 1)), "share": float(n[m].sum() / total), "said": float((said[m] * n[m]).sum() / n[m].sum()), "agrees": float(k[m].sum() / n[m].sum())})
    order = np.argsort(said)
    wrong_below = np.cumsum((n - k)[order]) - (n - k)[order] / 2
    over = lambda t: {"share": float(n[said >= t].sum() / total), "agrees": float(k[said >= t].sum() / max(n[said >= t].sum(), 1))}  # noqa: E731
    under = lambda t: {"share": float(n[said < t].sum() / total), "agrees": float(k[said < t].sum() / max(n[said < t].sum(), 1))}  # noqa: E731
    return {"pixels": int(total), "agrees": float(k.sum() / total), "bins": bins, "holds": all(abs(b["said"] - b["agrees"]) <= MAX_OFF for b in bins if b["share"] >= MIN_SHARE),
            "auc": float((k[order] * wrong_below).sum() / max(k.sum() * (n - k).sum(), 1)), "sure": over(0.9), "unsure": under(0.6)}


def kept(summary: Dict[str, Dict], clouds: str) -> List[str]:
    """The ways that may show their doubt under these clouds: those that hold. Ways with the same two numbers stand or fall
    together, since numbers that miss where they were made are right elsewhere only by luck."""
    ways = (*WAYS, *SU.SAME)
    failed = {SU.SAME.get(w, w) for w in ways if not summary[f"{w}_{clouds}"]["holds"]}
    return [w for w in ways if SU.SAME.get(w, w) not in failed]


def table(name: str, r: Dict) -> str:
    head = f"{name}: agrees {r['agrees']:.3f}, right above wrong {r['auc']:.2f}, {'holds' if r['holds'] else 'DOES NOT HOLD'}; >=90%: {r['sure']['share']:.0%} of the pixels, {r['sure']['agrees']:.0%} agree; <60%: {r['unsure']['share']:.0%}, {r['unsure']['agrees']:.0%}"
    return "\n".join([head, *(f"    {b['from']:.1f}-{b['to']:.1f}  {b['share']:6.1%}  says {b['said']:.2f}  agrees {b['agrees']:.2f}" for b in r["bins"])])


def write(name: str, res: Dict) -> str:
    from utils.atomic_io import replace_with_retry

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".json")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(res, f)
    replace_with_retry(path + ".tmp", path)
    return os.path.relpath(path, PROJECT_ROOT)


def read_sites(split: str, files, a, **more) -> List[Dict]:
    from evaluation.multidate_eval import DATA
    from fusion import train_fusion as TF

    sites = sorted(s for s in TF.load_splits()[split] if not a.sites or s in a.sites)
    keys = sorted((s, d) for s in sites for d in TF.list_scenes(DATA).get(s, []))
    jobs = [(s, files(s), {d: i for i, (k, d) in enumerate(keys) if k == s}, {"threads": a.threads, "fusion": False, "real": False, **more}) for s in sites]
    rows: List[Dict] = []
    with ProcessPoolExecutor(a.jobs) as ex:
        for job, got in zip(jobs, ex.map(site_rows, jobs)):
            rows += got
            print(job[0], len(got), flush=True)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", choices=["fit", "score", "real"])
    ap.add_argument("--loro", help="parts fit and real: the classifiers that never saw a {region}")
    ap.add_argument("--again", action="store_true", help="part fit: from the counts saved before, without reading a site")
    ap.add_argument("--clf", help="part score: the classifier's runs, with {run} for 0, 1, 2")
    ap.add_argument("--tag", default="", help="ends the names of the files, for another recipe")
    ap.add_argument("--sites", nargs="*", help="only these, for a trial (nothing is written)")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--threads", type=int, default=3)
    a = ap.parse_args(argv)
    from evaluation.change_story_eval import regions, unseen
    from evaluation.recipe_eval import files_of

    tag, t0 = f"_{a.tag}" if a.tag else "", time.time()
    if a.part == "fit":
        region = regions()
        if a.again:
            with open(os.path.join(OUT, f"training{tag}.json"), encoding="utf-8") as f:
                saved = json.load(f)
            a.loro, rows = saved["loro"], saved["rows"]
        elif a.loro:
            never_saw = lambda s: np.atleast_1d(unseen(a.loro, region[s])).tolist()  # noqa: E731
            rows = read_sites("train", never_saw, a)
        else:
            ap.error("part fit needs --loro or --again")
        weights = {w: fit([r for r in rows if r["way"] == w]) for w in WAYS}
        fold = {g: {w: fit([r for r in rows if r["way"] == w and region[r["aoi"]] != g]) for w in WAYS} for g in sorted({region[r["aoi"]] for r in rows})}
        seen: Dict = {}
        for w in WAYS:  # each region with the numbers of the others: the tables add up over regions
            parts = [reliability([r for r in rows if r["way"] == w and region[r["aoi"]] == g], fold[g][w]) for g in fold if any(r["way"] == w and region[r["aoi"]] == g for r in rows)]
            seen[w] = {"pixels": sum(p["pixels"] for p in parts), "agrees": sum(p["agrees"] * p["pixels"] for p in parts) / sum(p["pixels"] for p in parts), "by_region": parts}
            print(table(f"{w} (numbers of all sites {weights[w]})", reliability([r for r in rows if r["way"] == w], weights[w])))
        res = {"split": "train", "loro": a.loro, "levels": LEVELS, "weights": weights, "fold_weights": fold, "with_fold_weights": seen,
               "summary": {w: reliability([r for r in rows if r["way"] == w], weights[w]) for w in WAYS}, "edges": EDGES.tolist(), "rows": rows}
        name = "training" + tag
    elif a.part == "real":
        from evaluation.multidate_eval import TRAIN_PAIRS
        from fusion import train_fusion as TF

        if not a.loro:
            ap.error("part real needs --loro")
        with open(os.path.join(OUT, f"training{tag}.json"), encoding="utf-8") as f:
            saved = json.load(f)
        region, there = regions(), sorted(TF.list_scenes(os.path.join(TRAIN_PAIRS, "pairs")))
        a.sites, trial = [s for s in there if not a.sites or s in a.sites], bool(a.sites)
        rows = read_sites("train", lambda s: np.atleast_1d(unseen(a.loro, region[s])).tolist(), a, real=True, levels=(), pairs=TRAIN_PAIRS)
        a.sites = trial
        summary, apps = {}, {}
        for w in WAYS:
            rs = [r for r in rows if r["way"] == w]
            summary[f"{w}_real"] = reliability(rs, lambda r: saved["fold_weights"][region[r["aoi"]]][w])  # noqa: B023
            apps[f"{w}_real"] = reliability(rs, SU.WEIGHTS[w])
            print(table(f"{w}, numbers fitted without the region", summary[f"{w}_real"]) + "\n" + table(f"{w}, the web app's numbers", apps[f"{w}_real"]))
        res = {"split": "train", "post_hoc": True, "loro": a.loro, "levels": ["real"], "fold_weights": saved["fold_weights"], "rule": {"min_share": MIN_SHARE, "max_off": MAX_OFF},
               "summary": summary, "with_the_apps_numbers": apps, "edges": EDGES.tolist(), "rows": rows}
        name = "training_real" + tag
    else:
        if not a.clf:
            ap.error("part score needs --clf")
        with open(os.path.join(OUT, f"training{tag}.json"), encoding="utf-8") as f:
            weights = json.load(f)["weights"]
        rows = read_sites("val", lambda s: files_of(a.clf, ""), a, fusion=True, real=True)
        summary: Dict = {}
        for w in (*WAYS, "fusion"):
            for on, levels in (("drawn", LEVELS), ("real", ("real",))):
                rs = [r for r in rows if r["way"] == w and r["level"] in levels]
                if rs:
                    summary[f"{w}_{on}"] = reliability(rs, weights[SU.SAME.get(w, w)])
                    print(table(f"{w}, {on} clouds", summary[f"{w}_{on}"]))
        res = {"split": "val", "post_hoc": True, "clf": a.clf, "runs": len(files_of(a.clf, "")), "levels": [*LEVELS, "real"], "weights": weights,
               "rule": {"min_share": MIN_SHARE, "max_off": MAX_OFF}, "summary": summary, "edges": EDGES.tolist(), "rows": rows}
        name = "val" + tag
    print(f"{time.time() - t0:.0f} s", "" if a.sites else write(name, res))


if __name__ == "__main__":
    main()
