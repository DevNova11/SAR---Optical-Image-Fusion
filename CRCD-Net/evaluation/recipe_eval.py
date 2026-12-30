"""Training recipes of the land-cover classifier side by side, on sites their networks have never seen.

    python -I -u evaluation/recipe_eval.py score --split train --recipes study=semantics/weights/stageD/loro_clf_{region}.pt \\
                                                                        x1=semantics/weights/soft/x1_{region}_s0.pt
    python -I -u evaluation/recipe_eval.py score --split val --recipes c06=semantics/weights/exp/c06_p2_balanced_s{run}.pt \\
                                                                      x1=semantics/weights/soft/x1_s{run}.pt
    python -I evaluation/recipe_eval.py claims --split val --name c06_x1     # verdicts on those rows, one family (Holm)
    python -I -u evaluation/recipe_eval.py score --split learn --recipes c06=semantics/weights/exp/c06_p2_balanced_s{run}.pt
    python -I evaluation/recipe_eval.py seasons --split learn --name c06     # the same rows, one half of the year at a time

On the training split a recipe's pattern must hold {region}: each of the 25 sites is read by the network that was trained
without its region. {run} stands for 0, 1, 2; patterns joined by & are read together, their probabilities averaged. Scored on: clear images,
and only on hidden pixels with 25% and 60% of the scene under a drawn cloud, once as the cloud leaves it (the network has to
use the radar there) and once after the multi-date fill: the straight fit, on which all recipes were compared, or with
`--curved` the one the web app runs since 2026-12-30. The change reading's average precision is taken before the four fitted
numbers, which belong to one classifier. Agreement with Dynamic World, not accuracy against ground truth. The test split is
not an option.

`--split learn` and `--split fresh` are the squares drawn by lot (data_tools/more_sites.py; docs/experiments.md, section AC), which
are not part of the study's split. The fresh ones are for one last comparison; nothing is chosen by them.

The first recipe is the one the others are set against. Output: logs/soft/compare_<name>_<split>.json, claims_<...>.{json,md}.
"""
from __future__ import annotations

import argparse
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

from evaluation.looks_eval import DATA, LEVELS, MID, claims, slim_and_table, summary, table  # noqa: E402

OUT = os.path.join(PROJECT_ROOT, "logs", "soft")
ON = [  # what every recipe is compared on, fixed before the validation run (docs/experiments.md, section X)
    ("clear", "clear images, mIoU"), ("filled_headline_25", "25% hidden and filled, mIoU"), ("nofill_headline_25", "25% hidden, radar only, mIoU"),
    ("filled_high_60", "60% hidden and filled, mIoU"), ("nofill_high_60", "60% hidden, radar only, mIoU"), ("change", "the change reading's average precision"),
]


DRAWN = ("learn", "fresh")  # roles of data_tools/more_sites.py, not splits of the study


def where(split: str):
    """(sites, region of each, folder of their scenes)"""
    if split in DRAWN:
        from data_tools import more_sites as MS

        sites = MS.names(split)
        return sites, dict.fromkeys(sites, ""), MS.OUT
    from evaluation.change_story_eval import regions
    from fusion.train_fusion import load_splits

    return sorted(load_splits()[split]), regions(), DATA


def files_of(pattern: str, region: str, runs: int = 3) -> List[str]:
    """The weight files a pattern stands for at one site, one per run that exists ("a.pt&b.pt" for two read together)."""
    full = lambda p: p if os.path.isabs(p) else os.path.join(PROJECT_ROOT, p)  # noqa: E731
    found = ["&".join(full(p) for p in pattern.format(region=region, run=r).split("&")) for r in (range(runs) if "{run}" in pattern else (0,))]
    return [f for f in found if all(os.path.exists(p) for p in f.split("&"))]


def refuse_known_sites(clf: Dict, aoi: str) -> None:
    """A network of the second recipe carries the list of its training sites: never score it on one of them."""
    if aoi in (clf["cfg"].get("sites") or ()):
        raise SystemExit(f"{os.path.basename(clf['path'])} was trained on {aoi}")


def site_rows(job) -> List[Dict]:
    aoi, recipes, index, a = job
    import torch
    from threadpoolctl import threadpool_limits

    from evaluation import change_story_eval as SE
    from evaluation import classifier_benchmark as CB
    from evaluation.multidate_eval import _labels, fills_of, without_frame
    from fusion import eval_fusion as EF
    from fusion import multidate as MD
    from fusion import train_fusion as TF
    from provenance import change_story as CS
    from semantics.train_classifier import predict_probs

    torch.set_num_threads(a["threads"])
    rows: List[Dict] = []
    with threadpool_limits(a["threads"]):
        loaded = {p: CB.load_classifier(p) for paths in recipes.values() for f in paths for p in f.split("&")}
        nets = [(name, run, [loaded[p] for p in f.split("&")]) for name, paths in recipes.items() for run, f in enumerate(paths)]
        for c in loaded.values():
            refuse_known_sites(c, aoi)
        site = {k[1]: (s1, s2, without_frame(s1, s2, v)) for k, (s1, s2, v) in TF.load_store(a["data"], [aoi]).items()}
        dates = sorted(d for d, v in site.items() if v[2].sum() > 500)
        labels = {d: _labels(aoi, d, site[d][2], a["data"]) for d in dates}
        known: Dict = {}  # what each network said last, for the recipes that share it

        def read(cs, s1, s2, valid, vis=None, at=None):
            for c in cs:
                if (c["path"], at) not in known:
                    known[c["path"], at] = predict_probs(c["model"], c["norm"], s1, s2, valid, vis_opt=vis, zero_sar=not c["use_sar"])
            return np.mean([known[c["path"], at] for c in cs], 0)

        clear: Dict = {}

        def add(on, d, name, run, p, hm):
            rows.append({"aoi": aoi, "date": d, "on": on, "looks": name, "run": run, "cm": EF.confusion(p.argmax(-1), labels[d], hm).tolist()})

        layers: Dict = {}
        for d in dates:
            s1, s2, valid = site[d]
            for name, run, c in nets:
                p = clear[(name, run, d)] = read(c, s1, s2, valid, at="clear").astype(np.float32)
                add("clear", d, name, run, p, valid)
            for level in a["levels"]:
                hide = EF.level_mask(valid.shape, index[d], level)
                hm = hide & valid
                fill = fills_of(site, d, hide, (), ("regression",), layers=layers, robust=True, curved=a.get("curved", False)).get("regression") if MD.other_dates(list(site), d, min_gap=MD.SHARED_DAYS) else None
                s2f = None if fill is None else np.where(hm[..., None], fill, s2).astype(np.float32)
                for name, run, c in nets:
                    add(f"nofill_{level}", d, name, run, read(c, s1, s2, valid, ~hide, at=("nofill", level)), hm)
                    if s2f is not None:
                        add(f"filled_{level}", d, name, run, read(c, s1, s2f, valid, at=("filled", level)), hm)
            known.clear()
        if len(dates) > 1:
            valid = np.logical_and.reduce([site[d][2] for d in dates])
            first, last = _labels(aoi, dates[0], valid, a["data"]), _labels(aoi, dates[-1], valid, a["data"])
            sure = valid & (first != 255) & (last != 255)
            truth = sure & (first != last)
            if truth.sum() >= SE.MIN_CHANGED:
                for name, run, _ in nets:
                    probs = np.stack([clear[(name, run, d)] for d in dates])
                    near = CS.read_changes([site[d][:2] for d in dates], probs, valid).story
                    rows.append({"aoi": aoi, "on": "change", "looks": name, "run": run, "changed": int(truth.sum()),
                                 "ap": SE.average_precision(near[sure], truth[sure]), "p_at_25": SE.precision_at(near[sure], truth[sure])})
    return rows


def change_table(rows: List[Dict]) -> str:
    """The change reading per recipe: mean over sites of the average precision, runs averaged first."""
    out = ["", "change reading, story averaged over 20 m | average precision | right at a quarter | sites"]
    for name in dict.fromkeys(r["looks"] for r in rows):
        by: Dict[str, List] = {}
        for r in rows:
            if r["looks"] == name and r["ap"] is not None:
                by.setdefault(r["aoi"], []).append((r["ap"], r["p_at_25"]))
        v = np.array([np.mean(x, 0) for x in by.values()])
        out.append(f"  {name:22s} {v[:, 0].mean():.4f}  {v[:, 1].mean():.3f}  {len(v)}")
    return "\n".join(out)


def pairs(names: List[str]) -> List:
    """Every recipe against the first, on everything it was scored on."""
    return [(f"{n}_{on}", on, n, names[0], f"{n} vs {names[0]}, {words}") for n in names[1:] for on, words in ON]


def write_claims(name: str, split: str) -> None:
    with open(os.path.join(OUT, f"compare_{name}_{split}.json"), encoding="utf-8") as f:
        res = json.load(f)
    slim, text = slim_and_table(claims(res["rows"], pairs(list(res["recipes"]))))
    print(text)
    with open(os.path.join(OUT, f"claims_{name}_{split}.json"), "w", encoding="utf-8") as f:
        json.dump({"split": split, "post_hoc": True, "mid": MID, "claims": slim}, f)
    with open(os.path.join(OUT, f"claims_{name}_{split}.md"), "w", encoding="utf-8") as f:
        f.write(f"# Training recipes of the land-cover classifier ({split} sites, post hoc; verdicts by the rule in evaluation/stats.py)\n\n{text}\n\n"
                "Agreement with Dynamic World, not accuracy against ground truth.\n")


SEASONS = {"December to mid-March": lambda d: d[5:] >= "12-01" or d[5:] <= "03-15", "the rest of the year": lambda d: "03-15" < d[5:] < "12-01"}


def write_seasons(name: str, split: str) -> None:
    """The saved rows, one half of the year at a time. Most of the study's images are of 1 February, so this shows what a network
    that learned from them is worth in the rest of the year. A description beside the claims, not one of them."""
    with open(os.path.join(OUT, f"compare_{name}_{split}.json"), encoding="utf-8") as f:
        res = json.load(f)
    ref, out = next(iter(res["recipes"])), {}
    for season, takes in SEASONS.items():
        rows = [r for r in res["rows"] if r["on"] != "change" and takes(r["date"])]
        if rows:
            s = out[season] = summary(rows, ref=ref)
            s.pop("change", None)
            s["scenes"] = len({(r["aoi"], r["date"]) for r in rows})
            print(f"\n{season}, {s['scenes']} scenes" + table({k: v for k, v in s.items() if k != "scenes"}, ref=ref))
    with open(os.path.join(OUT, f"seasons_{name}_{split}.json"), "w", encoding="utf-8") as f:
        json.dump({"split": split, "post_hoc": True, "recipes": res["recipes"], "seasons": out}, f)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", choices=["score", "claims", "seasons"])
    ap.add_argument("--split", choices=["train", "val", *DRAWN], default="train")
    ap.add_argument("--recipes", nargs="+", default=[], metavar="NAME=PATTERN")
    ap.add_argument("--name", default="", help="of the output file; the recipes' names by default")
    ap.add_argument("--sites", nargs="*", help="only these of the split, for a trial; written down only with a --name")
    ap.add_argument("--curved", action="store_true", help="fill the gaps with the curved fit, as the web app does")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--threads", type=int, default=3)
    a = ap.parse_args(argv)
    if a.part != "score":
        return {"claims": write_claims, "seasons": write_seasons}[a.part](a.name, a.split)
    if not a.recipes:
        ap.error("part score needs --recipes")
    from fusion import train_fusion as TF

    recipes = dict(r.split("=", 1) for r in a.recipes)
    if a.split == "train" and not all("{region}" in p for p in recipes.values()):
        raise SystemExit("on the training split a recipe is scored region by region: its pattern needs {region}")
    sites, region, data = where(a.split)
    sites = [s for s in sites if not a.sites or s in a.sites]
    there = TF.list_scenes(data)
    keys = sorted((s, d) for s in sites for d in there.get(s, []))
    jobs = [(s, {n: files_of(p, region[s]) for n, p in recipes.items()}, {d: keys.index((s, d)) for k, d in keys if k == s},
             {"threads": a.threads, "levels": LEVELS, "data": data, "curved": a.curved}) for s in sites if s in there]
    missing = sorted({f"{n} for {region[j[0]]}" for j in jobs for n, p in j[1].items() if not p})
    if missing:
        raise SystemExit(f"no weights: {missing}")
    t0, rows = time.time(), []
    with ProcessPoolExecutor(min(a.jobs, len(jobs))) as ex:
        for job, r in zip(jobs, ex.map(site_rows, jobs)):
            rows += r
            print(f"  {job[0]}: {len(r)} rows ({time.time() - t0:.0f} s)", flush=True)
    land = [r for r in rows if r["on"] != "change"]
    s = summary(land, ref=next(iter(recipes)))
    s.pop("change", None)
    print(table(s, ref=next(iter(recipes))) + "\n" + change_table([r for r in rows if r["on"] == "change"]))
    if a.name or not a.sites:
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, f"compare_{a.name or '_'.join(recipes)}_{a.split}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"split": a.split, "sites": len(jobs), "post_hoc": True, "curved": a.curved, "recipes": recipes, "summary": s, "rows": rows}, f)
        print("wrote", os.path.relpath(path, PROJECT_ROOT))


if __name__ == "__main__":
    main()
