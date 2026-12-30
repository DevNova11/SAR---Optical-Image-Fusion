"""Does the land-cover classifier agree better with Dynamic World when it looks more than once?

    python -I -u evaluation/looks_eval.py score --split train       # 25 sites, each read by the classifier that never saw its region
    python -I -u evaluation/looks_eval.py score --split selection   # the 4 selection sites, the web app's classifier (3 runs)
    python -I -u evaluation/looks_eval.py score --split val         # the 6 validation sites, once, with what was chosen before
    python -I evaluation/looks_eval.py claims                       # verdicts on the validation rows

Nothing is trained here. The same network reads a scene in several ways and the class probabilities are averaged:

    one      as it was until now: one run, the scene as it lies
    flip     the scene and its mirror image, 2 readings
    views    all 8 ways to turn and mirror a square (the network was trained on all of them)
    runs     its three training runs, 3 readings
    both     three runs, each on the scene and its mirror image, 6 readings
    all      three runs, 8 ways each, 24 readings
    dates    one reading of this date, supported by the readings of the site's other dates (nearer ones count more)

Each is scored on clear images and, on hidden pixels only, after the multi-date fill of a drawn cloud (fusion/multidate.py as
the web app runs it), and as input of the change reading (provenance/change_story.py). The answer to compare with is Dynamic
World's class at the date itself, where it is sure: agreement, not accuracy against ground truth. The test split is not an
option here. Output: logs/looks/<split>.json.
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

DATA = os.path.join(PROJECT_ROOT, "data")
OUT = os.path.join(PROJECT_ROOT, "logs", "looks")
RUNS = [os.path.join(PROJECT_ROOT, "semantics", "weights", "exp", f"c06_p2_balanced_s{s}.pt") for s in range(3)]
LEVELS = ("headline_25", "high_60")
PRIOR = (0.25, 0.5, 1.0)  # how much the other dates' readings weigh next to this date's; the best one of the training sites is used
FADE_YEARS = 2.0
FLOOR = 0.02
MID = {"mIoU": 0.01, "ap": 0.02}
PAIRS = [  # fixed before the validation run (docs/experiments.md, section W): id, scored on, way, against, in words
    ("W1", "clear", "runs", "one", "three runs vs one, clear images, mIoU"),
    ("W2", "headline_25", "runs", "one", "three runs vs one, 25% hidden and filled, mIoU"),
    ("W3", "high_60", "runs", "one", "three runs vs one, 60% hidden and filled, mIoU"),
    ("W4", "clear", "both", "runs", "with the mirror images vs without, clear images, mIoU"),
    ("W5", "headline_25", "runs+dates0.25", "runs", "with the other dates' readings vs without, 25% hidden and filled, mIoU"),
    ("W6", "high_60", "runs+dates0.25", "runs", "with the other dates' readings vs without, 60% hidden and filled, mIoU"),
    ("W7", "change", "runs", "one", "three runs vs one, the change reading's average precision"),
]


def views(n: int = 8):
    """The first n of the 8 ways to turn and mirror a square, the untouched one first and its mirror image second."""
    return [(k, f) for k in range(4) for f in (False, True)][:n]


def turned(a: np.ndarray, k: int, flip: bool) -> np.ndarray:
    a = np.rot90(a, k)
    return np.ascontiguousarray(a[:, ::-1] if flip else a)


def back(a: np.ndarray, k: int, flip: bool) -> np.ndarray:
    return np.rot90(a[:, ::-1] if flip else a, -k)


def look(c: Dict, s1: np.ndarray, s2: np.ndarray, valid: np.ndarray, k: int = 0, flip: bool = False) -> np.ndarray:
    """(H, W, 5) class probabilities of a scene that was turned and mirrored for the network, as it lies on the ground"""
    from semantics.train_classifier import predict_probs

    p = predict_probs(c["model"], c["norm"], *(turned(a, k, flip) for a in (s1, s2, valid)), zero_sar=not c["use_sar"])
    return back(p, k, flip).astype(np.float32)


def supported(now: np.ndarray, others: List[np.ndarray], years: List[float], weight: float) -> np.ndarray:
    """This date's probabilities and the other dates', which are averaged with exp(-years apart / 2) first."""
    w = np.exp(-np.abs(np.asarray(years)) / FADE_YEARS)
    rest = sum(v * p for v, p in zip(w, others)) / w.sum()
    s = np.log(now + FLOOR) + weight * np.log(rest + FLOOR)
    e = np.exp(s - s.max(-1, keepdims=True))
    return (e / e.sum(-1, keepdims=True)).astype(np.float32)


def readings(clfs: List[Dict], s1, s2, valid, full: bool = True) -> Dict[str, np.ndarray]:
    """{name: (H, W, 5)}: "one.0", "one.1", ... per run, "views.0", ..., and the means over runs"""
    n = 8 if full else 2
    out: Dict[str, np.ndarray] = {}
    for r, c in enumerate(clfs):
        total = np.zeros((*valid.shape, 5), np.float32)
        for i, (k, f) in enumerate(views(n)):
            p = look(c, s1, s2, valid, k, f)
            total += p
            if i == 0:
                out[f"one.{r}"] = p
            if i == 1:
                out[f"flip.{r}"] = total / 2
        if full:
            out[f"views.{r}"] = total / n
    if len(clfs) > 1:
        for name, of in (("runs", "one"), ("both", "flip"), *((("all", "views"),) if full else ())):
            out[f"{name}.0"] = sum(out[f"{of}.{r}"] for r in range(len(clfs))) / len(clfs)
    return out


def site_rows(job) -> List[Dict]:
    aoi, paths, index, a = job
    import torch
    from threadpoolctl import threadpool_limits

    from evaluation import classifier_benchmark as CB
    from evaluation import change_story_eval as SE
    from evaluation.multidate_eval import _labels, fills_of, without_frame
    from fusion import eval_fusion as EF
    from fusion import multidate as MD
    from fusion import train_fusion as TF
    from provenance import change_story as CS

    torch.set_num_threads(a["threads"])
    rows: List[Dict] = []
    with threadpool_limits(a["threads"]):
        clfs = [CB.load_classifier(p) for p in paths]
        site = {k[1]: (s1, s2, without_frame(s1, s2, v)) for k, (s1, s2, v) in TF.load_store(DATA, [aoi]).items()}
        dates = sorted(d for d, v in site.items() if v[2].sum() > 500)
        labels = {d: _labels(aoi, d, site[d][2]) for d in dates}
        # kept for the other dates and the change reading, at half precision: a large site would not fit otherwise
        clear = {d: {n: p.astype(np.float16) for n, p in readings(clfs, *site[d]).items()} for d in dates}

        def add(kind, d, got, hm, extra=()):
            for name, p in (*got.items(), *extra):
                rows.append({"aoi": aoi, "date": d, "on": kind, "looks": name.rsplit(".", 1)[0], "run": int(name.rsplit(".", 1)[1]),
                             "cm": EF.confusion(p.argmax(-1), labels[d], hm).tolist()})

        def with_dates(d, got, base):
            """this date's readings, supported by the other dates' clear ones of the same kind"""
            rest = [q for q in dates if q != d]
            years = [(MD.day_number(q) - MD.day_number(d)) / 365.25 for q in rest]
            return [(f"{base}+dates{w}.{n.rsplit('.', 1)[1]}", supported(got[n].astype(np.float32), [clear[q][n] for q in rest], years, w))
                    for n in got if n.startswith(base + ".") for w in a["prior"]] if rest else []

        layers: Dict = {}
        best = "runs" if len(clfs) > 1 else "one"
        for d in dates:
            s1, s2, valid = site[d]
            add("clear", d, clear[d], valid, with_dates(d, clear[d], best))
            for level in a["levels"]:
                hide = EF.level_mask(valid.shape, index[d], level)
                fill = fills_of(site, d, hide, (), ("regression",), layers=layers, robust=True).get("regression")
                if fill is None:
                    continue
                hm = hide & valid
                got = readings(clfs, s1, np.where(hm[..., None], fill, s2).astype(np.float32), valid, full=False)
                add(level, d, got, hm, with_dates(d, got, best))
        # the change reading on the same probabilities
        if len(dates) > 1:
            valid = np.logical_and.reduce([site[d][2] for d in dates])
            first, last = _labels(aoi, dates[0], valid), _labels(aoi, dates[-1], valid)
            sure = valid & (first != 255) & (last != 255)
            truth = sure & (first != last)
            for name in clear[dates[0]]:
                read = CS.read_changes([site[d][:2] for d in dates], np.stack([clear[d][name] for d in dates]).astype(np.float32), valid)
                enough = truth.sum() >= SE.MIN_CHANGED
                at = np.digitize(read.likelihood[sure], SE.EDGES) - 1
                rows.append({"aoi": aoi, "on": "change", "looks": name.rsplit(".", 1)[0], "run": int(name.rsplit(".", 1)[1]), "changed": int(truth.sum()),
                             "ap": SE.average_precision(read.likelihood[sure], truth[sure]) if enough else None,
                             "p_at_25": SE.precision_at(read.likelihood[sure], truth[sure]) if enough else None,
                             "flagged": {b: SE.flagged(valid & (read.likelihood >= v), truth, sure) for b, v in CS.BARS.items()},
                             "said_and_true": [np.bincount(at, minlength=len(SE.EDGES) - 1).tolist(), np.bincount(at[truth[sure]], minlength=len(SE.EDGES) - 1).tolist()]})
    return rows


# ---------------------------------------------------------------- tables
def summary(rows: List[Dict], ref: str = "one") -> Dict:
    """Per condition and way of looking: mIoU of the pooled pixels (mean over runs where they are read one by one), the
    sites' own mIoU, and how many sites are ahead of `ref`."""
    from evaluation import stats as ST
    from fusion.eval_fusion import miou

    of = lambda cm: float(miou(np.asarray(cm, float))[0])  # noqa: E731
    out: Dict = {}
    for on in dict.fromkeys(r["on"] for r in rows if r["on"] != "change"):
        rs = [r for r in rows if r["on"] == on]
        keys = sorted({(r["aoi"], r["date"]) for r in rs})
        cms = {}
        for name in dict.fromkeys(r["looks"] for r in rs):
            runs = sorted({r["run"] for r in rs if r["looks"] == name})
            by = {(r["aoi"], r["date"], r["run"]): r["cm"] for r in rs if r["looks"] == name}
            if all((*k, i) in by for k in keys for i in runs):
                cms[name] = np.array([[by[(*k, i)] for k in keys] for i in runs], float)
        sites = sorted({k[0] for k in keys})
        own = {n: {s: float(np.mean([of(c[i][[k[0] == s for k in keys]].sum(0)) for i in range(len(c))])) for s in sites} for n, c in cms.items()}
        one = cms[ref]
        out[on] = {n: {"miou": float(np.mean([of(x.sum(0)) for x in c])), "agree": float(np.mean([np.trace(x.sum(0)) / x.sum() for x in c])),
                       "site_miou": float(np.mean(list(own[n].values()))), "sites_ahead": sum(own[n][s] > own[ref][s] for s in sites), "sites": len(sites),
                       **({} if n == ref else {"minus_one": {k: v for k, v in ST.compare_cm(
                           c.sum(0) if len(c) == len(one) else c.sum(0) * len(one), one.sum(0), [k[0] for k in keys], n, n_boot=2000).items()
                           if k in ("mean_diff", "aoi")}})} for n, c in cms.items()}
    ch = [r for r in rows if r["on"] == "change"]
    mean = lambda v: float(np.mean(v)) if len(v) else None  # noqa: E731
    out["change"] = {}
    for name in dict.fromkeys(r["looks"] for r in ch):
        rs = [r for r in ch if r["looks"] == name]
        n, h = (np.sum([r["said_and_true"][i] for r in rs], 0) for i in (0, 1))
        out["change"][name] = {
            "ap": mean([r["ap"] for r in rs if r["ap"] is not None]), "p_at_25": mean([r["p_at_25"] for r in rs if r["p_at_25"] is not None]),
            **{b: {"right": mean([r["flagged"][b]["hit"] / r["flagged"][b]["judged"] for r in rs if r["ap"] is not None and r["flagged"][b]["judged"]]),
                   "found": mean([r["flagged"][b]["hit"] / r["changed"] for r in rs if r["ap"] is not None])} for b in rs[0]["flagged"]},
            "said_and_true": [round(float(b / a), 3) if a else None for a, b in zip(n, h)]}
    return out


def table(s: Dict, ref: str = "one") -> str:
    text = []
    for on, t in s.items():
        if on == "change":
            text += ["", "change reading | AP | right at a quarter | " + " | ".join(f"{b}: right/found" for b in ("more", "balanced", "surer"))]
            text += [f"  {n:22s} {x['ap']:.3f}  {x['p_at_25']:.2f}   " + "   ".join(f"{x[b]['right']:.2f}/{x[b]['found']:.2f}" for b in ("more", "balanced", "surer"))
                     + "   " + " ".join("-" if v is None else f"{v:.2f}" for v in x["said_and_true"]) for n, x in t.items()]
            continue
        text += ["", f"{on} | mIoU | agree | mean over sites | sites ahead | minus {ref}"]
        text += [f"  {n:22s} {x['miou']:.4f}  {x['agree']:.4f}  {x['site_miou']:.4f}  {x['sites_ahead']}/{x['sites']}"
                 + ("" if n == ref else f"  {x['minus_one']['mean_diff']:+.4f} [{x['minus_one']['aoi']['ci'][0]:+.4f}, {x['minus_one']['aoi']['ci'][1]:+.4f}]") for n, x in t.items()]
    return "\n".join(text)


def claims(rows: List[Dict], pairs=PAIRS) -> List[Dict]:
    """The comparisons of PAIRS, one family, by the study's rule (evaluation/stats.py)."""
    from evaluation import stats as ST

    out = []
    for key, on, a, b, name in pairs:
        rs = [r for r in rows if r["on"] == on]
        if on == "change":
            val = lambda n: {s: float(np.mean(v)) for s, v in _by_site(rs, n).items()}  # noqa: E731, B023
            x, y = val(a), val(b)
            sites = sorted(set(x) & set(y))
            out.append({"id": key, **ST.compare_metric([x[s] for s in sites], [y[s] for s in sites], sites, name, "ap")})
            continue
        keys = sorted({(r["aoi"], r["date"]) for r in rs})
        pooled = {}
        for n in (a, b):
            by: Dict = {}
            for r in rs:
                if r["looks"] == n:
                    by.setdefault((r["aoi"], r["date"]), []).append(r["cm"])
            pooled[n] = np.array([np.mean(by[k], 0) for k in keys])
        out.append({"id": key, **ST.compare_cm(pooled[a], pooled[b], [k[0] for k in keys], name, "mIoU")})
    return ST.family_verdicts(out, mid=MID)


def _by_site(rs, looks) -> Dict[str, List[float]]:
    out: Dict[str, List[float]] = {}
    for r in rs:
        if r["looks"] == looks and r["ap"] is not None:
            out.setdefault(r["aoi"], []).append(r["ap"])
    return out


def write(name: str, res: Dict) -> str:
    from utils.atomic_io import replace_with_retry

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".json")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(res, f)
    replace_with_retry(path + ".tmp", path)
    return os.path.relpath(path, PROJECT_ROOT)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", choices=["score", "claims"])
    ap.add_argument("--split", choices=["train", "selection", "val"], default="train")
    ap.add_argument("--prior", type=float, nargs="*", default=list(PRIOR))
    ap.add_argument("--sites", nargs="*", help="only these of the split, for a trial")
    ap.add_argument("--jobs", type=int, default=7)
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args(argv)
    if a.part == "claims":
        return _write_claims()
    from evaluation.change_story_eval import regions
    from fusion import train_fusion as TF
    from fusion.protocol import load_selection

    sites = sorted(load_selection() if a.split == "selection" else TF.load_splits()[a.split])
    if a.sites:
        sites = [s for s in sites if s in a.sites]
    region = regions()
    of = lambda s: [os.path.join(PROJECT_ROOT, "semantics", "weights", "stageD", f"loro_clf_{region[s]}.pt")] if a.split == "train" else RUNS  # noqa: E731
    # the clouds of the study: numbered over the split's scenes, as in evaluation/multidate_eval.py
    keys = sorted((s, d) for s in sites for d in _dates(s))
    cfg = {"threads": a.threads, "levels": LEVELS, "prior": a.prior}
    jobs = [(s, of(s), {d: keys.index((s, d)) for k, d in keys if k == s}, cfg) for s in sites]
    t0, rows = time.time(), []
    with ProcessPoolExecutor(min(a.jobs, len(jobs))) as ex:
        for job, r in zip(jobs, ex.map(site_rows, jobs)):
            rows += r
            print(f"  {job[0]}: {len(r)} rows ({time.time() - t0:.0f} s)", flush=True)
    res = {"split": a.split, "post_hoc": True, "classifiers": sorted({os.path.basename(p) for j in jobs for p in j[1]}), "summary": summary(rows), "rows": rows}
    print(table(res["summary"]))
    if not a.sites:
        print("wrote", write(a.split, res))


def slim_and_table(got: List[Dict]):
    """(what a claims file keeps of each verdict, the same as a Markdown table)"""
    lines = ["| | claim | difference [95% interval over sites] | sites ahead | p (Holm) | verdict |", "|---|---|---|---|---|---|"]
    slim = []
    for r in got:
        n, ci = r["aoi"]["n_aois"], r["aoi"]["ci"]
        ahead = round(r["effect"]["frac_aois_improved"] * n)
        slim.append({**{k: r[k] for k in ("id", "name", "metric", "mean_diff", "verdict", "p_aoi_adj", "family_size")}, "aoi_ci": ci, "aoi_p": r["aoi"]["p"], "n_sites": n, "sites_ahead": ahead})
        lines.append(f"| {r['id']} | {r['name']} | {r['mean_diff']:+.4f} [{ci[0]:+.4f}, {ci[1]:+.4f}] | {ahead} of {n} | {r['p_aoi_adj']:.3f} | **{r['verdict']}** |")
    return slim, "\n".join(lines)


def _write_claims() -> None:
    with open(os.path.join(OUT, "val.json"), encoding="utf-8") as f:
        slim, text = slim_and_table(claims(json.load(f)["rows"]))
    print(text, "\nwrote", write("claims_val", {"split": "val", "post_hoc": True, "mid": MID, "claims": slim}))
    with open(os.path.join(OUT, "claims_val.md"), "w", encoding="utf-8") as f:
        f.write(f"# Claims about looking more than once (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)\n\n{text}\n\n"
                "Agreement with Dynamic World, not accuracy against ground truth.\n")


def _dates(aoi: str) -> List[str]:
    from fusion.train_fusion import list_scenes

    return sorted(list_scenes(DATA).get(aoi, []))


if __name__ == "__main__":
    main()
