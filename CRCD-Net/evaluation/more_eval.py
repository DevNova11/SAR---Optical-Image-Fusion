"""The fills at places none of their networks has seen: the 100 squares drawn by lot (data_tools/more_sites.py).

    python -I -u evaluation/more_eval.py score --jobs 2 --threads 4     # -> logs/more/fills.json
    python -I    evaluation/more_eval.py claims                         # verdicts, one family (Holm) -> logs/more/claims_fills.{json,md}
    python -I -u evaluation/more_eval.py curved --jobs 4 --threads 3    # the 25 fresh squares with the curved fit -> logs/more/fills_curved.json
    python -I -u evaluation/more_eval.py curved --places learn          # the other 75 -> logs/more/fills_curved_learn.json
    python -I    evaluation/more_eval.py claims --fill curved           # all 100, the curved fit as the multi-date fill -> logs/more/claims_fills_curved.{json,md}

PSNR on the hidden pixels under the study's drawn cloud of 25%, the empty frame of an export left out as in the web app:
gaussian    the study's baseline, no radar, nothing learned
study_s0..2 the study's network, three seeds
v2_s0..2    the web app's network, three seeds
multidate   the web app's default fill. These squares have one other date only, from another season and often another year;
            where it is missing there is no such row. `expected` is what the fill says of itself before anybody checks
curved      the same with the curved fit (section AD), the web app's fill since. Its settings were chosen on the 75 squares to
            learn from, so only the 25 fresh ones can judge it (verdicts in evaluation/multidate_claims.py). The table of all
            100 has a row of its own for them

Fixed before the first run (docs/experiments.md, section AC): the comparisons in PAIRS, a network counts with the mean of its
three seeds, a scene counts from MIN_HIDDEN hidden pixels of ground on. Post hoc; the study's test split is not read.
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

OUT = os.path.join(PROJECT_ROOT, "logs", "more")
LEVEL = "headline_25"
FITS = {"multidate": {}}  # fill -> how fusion/multidate.py regression_fill is called, on top of the haze step
MIN_HIDDEN = 5000
_W = os.path.join(PROJECT_ROOT, "fusion", "weights")
NETS = {**{f"study_s{s}": os.path.join(_W, "stageA", f"r2_d5_w64_early__l1_ssim__refine_s{s}.pt") for s in range(3)},
        **{f"v2_s{s}": os.path.join(_W, "postP5", f"m3_long3k_sardrop_s{s}.pt") for s in range(3)}}
PAIRS = [("study", "gaussian", "the study's network against the Gaussian fill"), ("v2", "gaussian", "the web app's network against the Gaussian fill"),
         ("multidate", "gaussian", "the multi-date fill, one other date, against the Gaussian fill"),
         ("multidate", "study", "the multi-date fill, one other date, against the study's network")]


def site_rows(job) -> List[Dict]:
    """One row per scene and fill."""
    aoi, index, data, nets, threads, *more = job
    fits = more[0] if more else FITS
    from threadpoolctl import threadpool_limits

    from evaluation.multidate_eval import without_frame
    from fusion import eval_fusion as EF
    from fusion import multidate as MD
    from fusion import train_fusion as TF

    rows: List[Dict] = []
    if nets:
        import torch

        torch.set_num_threads(threads)
    with threadpool_limits(threads):
        site = {k[1]: (s1, s2, without_frame(s1, s2, v)) for k, (s1, s2, v) in TF.load_store(data, [aoi]).items()}
        loaded = {n: _net(p) for n, p in nets.items()}
        for d, (s1, s2, valid) in sorted(site.items()):
            hide = EF.level_mask(valid.shape, index[d], LEVEL)
            hm, visible = hide & valid, ~hide & valid
            if hm.sum() < MIN_HIDDEN or visible.sum() < MIN_HIDDEN:
                continue
            tgt = np.clip(s2, 0, TF.S2_SCALE)

            def add(name, fill, **more):
                e = ((np.clip(fill, 0, TF.S2_SCALE) - tgt) ** 2).mean(-1)[hm].mean()  # noqa: B023
                rows.append({"aoi": aoi, "date": d, "fill": name, "psnr": EF.psnr_from_mse(float(e)), "hidden": int(hm.sum()), **more})  # noqa: B023

            add("gaussian", TF._gaussian_fill(s2, visible))
            for name, (model, norm) in loaded.items():
                add(name, TF._predict_scene(model, norm, s1, s2, valid, hide, "cpu"))
            others = [q for q in MD.other_dates(list(site), d, min_gap=MD.SHARED_DAYS) if (site[q][2] & visible).sum() >= MD.MIN_VISIBLE]
            for name, how in fits.items() if others else ():
                info: Dict = {}
                fill, _ = MD.regression_fill(s2, visible, MD.date_layers(s1, np.zeros_like(s2), valid), [MD.date_layers(*site[q]) for q in others],
                                             robust=True, info=info, **how, **({"need": hide} if how.get("curved") else {}))  # as in the app
                add(name, fill, expected=MD.expected_psnr(**info), shown=float(site[others[0]][2][hm].mean()),
                    days=abs(MD.day_number(others[0]) - MD.day_number(d)))
    return rows


_LOADED: Dict = {}


def _net(path: str):
    """(network, norm), kept for the next site of the same worker."""
    if path not in _LOADED:
        from fusion.eval_fusion import load_fusion_model

        model, ck = load_fusion_model(path, "cpu")
        _LOADED[path] = (model.eval(), ck["norm"])
    return _LOADED[path]


def by_scene(rows: List[Dict], fill: str) -> Dict:
    """{(site, date): PSNR}; "study" and "v2" stand for the mean of their seeds, where all of them are there."""
    seeds = [fill] if fill in {r["fill"] for r in rows} else sorted({r["fill"] for r in rows if r["fill"].startswith(fill + "_s")})
    got: Dict = {}
    for r in rows:
        if r["fill"] in seeds:
            got.setdefault((r["aoi"], r["date"]), []).append(r["psnr"])
    return {k: float(np.mean(v)) for k, v in got.items() if len(v) == len(seeds)}


def claims(rows: List[Dict]) -> List[Dict]:
    from evaluation import stats as ST

    out = []
    for a, b, words in PAIRS:
        x, y = by_scene(rows, a), by_scene(rows, b)
        keys = sorted(set(x) & set(y))
        if keys:
            out.append({"id": f"{a}_{b}", "scenes": len(keys), **ST.compare_metric([x[k] for k in keys], [y[k] for k in keys], [k[0] for k in keys], words, "psnr")})
    return ST.family_verdicts(out)


def groups(rows: List[Dict], sites: Dict[str, Dict], aside: bool = False) -> List[Dict]:
    """The gains over the Gaussian fill per kind of place with their intervals over sites. A description: the verdicts are in `claims`.
    `aside`: with a last row for the fresh squares, on which no setting of the fill was chosen."""
    from evaluation import stats as ST

    base, out = by_scene(rows, "gaussian"), []
    of = [("all", lambda s, d: True)] + [(c, lambda s, d, c=c: s["main"] == c) for c in dict.fromkeys(s["main"] for s in sites.values())]
    of += [("South Asia", lambda s, d: s["lon"] > 60), ("Arabia", lambda s, d: s["lon"] < 60),
           ("December to mid-March", lambda s, d: d[5:] >= "12-01" or d[5:] <= "03-15"), ("April to November", lambda s, d: "04-01" <= d[5:] <= "11-30")]
    of += [("set aside", lambda s, d: s["role"] == "fresh")] if aside else []
    for name, takes in of:
        row: Dict = {"places": name}
        for fill in ("study", "v2", "multidate"):
            x = by_scene(rows, fill)
            keys = sorted(k for k in x if k in base and takes(sites[k[0]], k[1]))
            v, at = np.array([x[k] - base[k] for k in keys]), [k[0] for k in keys]
            ci = ST.bootstrap_mean_diff(v, 0 * v, at, n_boot=5000)["aoi"]["ci"] if len(set(at)) > 2 else None
            up = sum(np.mean([g for g, s in zip(v, at) if s == one]) > 0 for one in set(at))
            row[fill] = {"scenes": len(v), "sites": len(set(at)), "gain": float(v.mean()) if len(v) else None, "ci": ci,
                         "ahead": float((v > 0).mean()) if len(v) else None, "sites_ahead": int(up)}
        out.append(row)
    return out


def said(rows: List[Dict]) -> Dict:
    """How far the multi-date fill's own expectation was off."""
    from fusion.multidate import MARGIN_DB

    off = np.array([r["psnr"] - r["expected"] for r in rows if r["fill"] == "multidate" and r.get("expected") is not None])
    return {"scenes": len(off), "within": float((np.abs(off) <= MARGIN_DB).mean()), "worse_than_said": float((off < -MARGIN_DB).mean()),
            "median": float(np.median(off)), "margin_db": MARGIN_DB}


def seasons(there: Dict[str, List[str]], near: int = 30) -> Dict:
    """Of the scenes that have another date to be filled from: how many have only dates of the same time of year (within `near`
    days, whatever the year), and how many have none of it."""
    import datetime as dt

    def apart(a: str, b: str) -> int:
        x = abs(dt.date.fromisoformat(a).timetuple().tm_yday - dt.date.fromisoformat(b).timetuple().tm_yday)
        return min(x, 365 - x)

    gaps = [[apart(d, q) for q in v if q != d] for v in there.values() for d in v if len(v) > 1]
    return {"scenes": len(gaps), "same": sum(max(g) <= near for g in gaps), "none": sum(min(g) > near for g in gaps)}


def _rows_of(name: str) -> List[Dict]:
    with open(os.path.join(OUT, name + ".json"), encoding="utf-8") as f:
        return json.load(f)["rows"]


def write_claims(fill: str = "multidate") -> None:
    """fill = "curved": the same table with the curved fit in the place of the multi-date fill."""
    from data_tools import more_sites as MS
    from data_tools.more_sites import read_list
    from fusion.train_fusion import list_scenes, load_splits

    rows, curved = _rows_of("fills"), fill == "curved"
    if curved:
        rows = [r for r in rows if r["fill"] != "multidate"] + [{**r, "fill": "multidate"} for name in ("fills_curved", "fills_curved_learn") for r in _rows_of(name) if r["fill"] == "curved"]
    got, sites = claims(rows), read_list()
    lines = ["| claim | scenes | difference in dB [95% interval over sites] | sites ahead | p (Holm) | verdict |", "|---|---|---|---|---|---|"]
    slim = []
    for r in got:
        n, ci = r["aoi"]["n_aois"], r["aoi"]["ci"]
        ahead = round(r["effect"]["frac_aois_improved"] * n)
        slim.append({**{k: r[k] for k in ("id", "name", "scenes", "metric", "mean_diff", "verdict", "p_aoi_adj", "family_size")}, "aoi_ci": ci, "n_sites": n, "sites_ahead": ahead})
        lines.append(f"| {r['name']} | {r['scenes']} | {r['mean_diff']:+.2f} [{ci[0]:+.2f}, {ci[1]:+.2f}] | {ahead} of {n} | {r['p_aoi_adj']:.3f} | **{r['verdict']}** |")
    show = lambda g: "–" if g["gain"] is None else f"{g['gain']:+.2f}" + (f" [{g['ci'][0]:+.2f}, {g['ci'][1]:+.2f}]" if g["ci"] else "") + f", ahead on {100 * g['ahead']:.0f}% of {g['scenes']}"  # noqa: E731
    table = groups(rows, sites, aside=curved)
    lines += ["", "| places | the study's network | the web app's network | the multi-date fill |", "|---|---|---|---|",
              *(f"| {g['places']} | {show(g['study'])} | {show(g['v2'])} | {show(g['multidate'])} |" for g in table)]
    s = said(rows)
    lines += ["", f"The multi-date fill's own expectation held within {s['margin_db']} dB on {100 * s['within']:.0f}% of {s['scenes']} scenes; {100 * s['worse_than_said']:.0f}% came out worse than that. Median difference {s['median']:+.1f} dB."]
    val, study = load_splits()["val"], list_scenes(os.path.join(PROJECT_ROOT, "data"))
    when = {"validation": seasons({k: v for k, v in study.items() if k in val}), "drawn": seasons({k: v for k, v in list_scenes(MS.OUT).items() if k in sites})}
    for name, w in when.items():
        lines.append(f"Seasons, {name}: of {w['scenes']} scenes, {w['same']} have only other dates of the same time of year (30 days), {w['none']} have none of it.")
    level = {f: float(np.mean(list(by_scene(rows, f).values()))) for f in ("gaussian", "study", "v2", "multidate")}
    lines += ["", "Mean PSNR in dB: " + ", ".join(f"{k} {v:.2f}" for k, v in level.items()) + "."]
    text = "\n".join(lines)
    print(text)
    name, section = ("claims_fills_curved", "AD.3") if curved else ("claims_fills", "AC.1")
    with open(os.path.join(OUT, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump({"split": "drawn", "post_hoc": True, "level": LEVEL, "fill": fill, "claims": slim, "groups": table, "said": s, "seasons": when, "psnr": level}, f)
    with open(os.path.join(OUT, f"{name}.md"), "w", encoding="utf-8") as f:
        f.write(f"# The fills at 100 places drawn by lot (post hoc; docs/experiments.md, section {section}; verdicts by the rule in evaluation/stats.py)\n\n" + text + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", choices=["score", "claims", "curved"])
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--sites", nargs="*", help="only these, for a trial that is not written down")
    ap.add_argument("--places", choices=["fresh", "learn"], default="fresh", help="curved: which squares")
    ap.add_argument("--fill", choices=["multidate", "curved"], default="multidate", help="claims: which fit is the multi-date fill")
    a = ap.parse_args(argv)
    if a.part == "claims":
        return write_claims(a.fill)
    from data_tools import more_sites as MS
    from fusion.train_fusion import list_scenes

    there = {s: v for s, v in list_scenes(MS.OUT).items() if s in MS.read_list()}
    keys = sorted((s, d) for s, v in there.items() for d in v)
    curved = a.part == "curved"
    nets, fits, take = ({}, {**FITS, "curved": {"curved": True}}, set(MS.names(a.places))) if curved else (NETS, FITS, set(there))
    jobs = [(s, {d: keys.index((s, d)) for d in there[s]}, MS.OUT, nets, a.threads, fits) for s in sorted(there) if s in take and (not a.sites or s in a.sites)]
    t0, rows = time.time(), []
    with ProcessPoolExecutor(min(a.jobs, len(jobs))) as ex:
        for i, (job, r) in enumerate(zip(jobs, ex.map(site_rows, jobs)), 1):
            rows += r
            if i % 10 == 0 or i == len(jobs):
                print(f"  {i} of {len(jobs)} sites ({time.time() - t0:.0f} s)", flush=True)
    if a.sites:
        print(json.dumps(rows, indent=1))
        return
    os.makedirs(OUT, exist_ok=True)
    name = ("fills_curved.json" if a.places == "fresh" else f"fills_curved_{a.places}.json") if curved else "fills.json"
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump({"level": LEVEL, "post_hoc": True, "sites": len(jobs), "scenes": sum(len(j[1]) for j in jobs), "nets": {k: os.path.relpath(v, PROJECT_ROOT).replace(os.sep, "/") for k, v in nets.items()}, "rows": rows}, f)
    print(f"wrote logs/more/{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
