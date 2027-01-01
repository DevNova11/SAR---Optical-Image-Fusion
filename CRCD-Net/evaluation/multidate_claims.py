"""Verdicts on the claims about the multi-date fill, by the study's own rule (evaluation/stats.py, RULE).

    python -I evaluation/multidate_claims.py      # reads logs/multidate/, writes logs/multidate/claims_val.{json,md} about the web
                                                  # app's fill and claims_straight_val.{json,md} about the straight fit before it
    python -I evaluation/multidate_claims.py --split train   # real clouds at the training sites: claims_train.{json,md}

Only the saved rows of evaluation/multidate_eval.py are read, and for the curved fit those of more_eval.py. Five families, Holm
within each: drawn clouds, real clouds, images of the same days, land cover, the curved fit against the straight one. Post hoc,
validation sites (one claim: squares of no split); the claims list is docs/claims.md section U.

--split train: the three families of docs/experiments.md, section AF, and the decisions that hang on them, both written before an
image was fetched. What follows from a result is worked out here, not chosen after reading it.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Callable, Dict, List, Optional

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from evaluation import multidate_eval as E  # noqa: E402
from evaluation import stats as ST  # noqa: E402

HEAD = "headline_25"
STRAIGHT, CURVED = "T2", "T5"  # the runs without and with --curved (docs/experiments.md, sections T and AD)
NEAR = {STRAIGHT: "T4"}  # images of the same days were scored under another name before
AWAY = CURVED  # the runs at the training sites carry the same names
SHOWN = {"claims": CURVED, "claims_straight": STRAIGHT}  # file -> the fill its first four families are about: the web app's, and the one before it


def rows_of(folder: str, name: str, split: str = "val") -> Optional[List[Dict]]:
    path = os.path.join(folder, f"{name}_{split}.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)["rows"]


def psnr(key: str, a: Dict, b: Dict, name: str) -> Optional[Dict]:
    """a, b: {(site, date): PSNR}; the scenes that both have. The record holds both means too, as those of `land` do."""
    keys = sorted(k for k in set(a) & set(b) if a[k] is not None and b[k] is not None)
    if not keys:
        return None
    va, vb = ([x[k] for k in keys] for x in (a, b))
    return {"id": key, **ST.compare_metric(va, vb, [k[0] for k in keys], name, "psnr"), "a": float(np.mean(va)), "b": float(np.mean(vb))}


def land(key: str, a: Dict, b: Dict, name: str) -> Optional[Dict]:
    """a, b: {(site, date): confusion matrix, summed over the classifier's runs}"""
    keys = sorted(set(a) & set(b))
    return {"id": key, **ST.compare_cm(np.stack([a[k] for k in keys]), np.stack([b[k] for k in keys]), [k[0] for k in keys], name)} if keys else None


def pick(rows: Optional[List[Dict]], value: Callable[[Dict], object] = lambda r: r["psnr"], **want) -> Dict:
    return {(r["aoi"], r["date"]): value(r) for r in rows or [] if all(r.get(k) == v for k, v in want.items())}


def matrices(rows: Optional[List[Dict]], clf: str, **want) -> Dict:
    out: Dict = {}
    for r in rows or []:
        if (not r["clf"] or r["clf"].startswith(clf)) and all(r.get(k) == v for k, v in want.items()):
            out[(r["aoi"], r["date"])] = out.get((r["aoi"], r["date"]), 0) + np.array(r["cm"], float)
    return out


def real_matrices(rows: Optional[List[Dict]], clf: str, way: str) -> Dict:
    """The same under real clouds, where a scene's matrices stand together in one row."""
    return {k: sum(np.array(cm, float) for name, cm in v.items() if name.startswith(f"{way}|trained:{clf}"))
            for k, v in pick(rows, lambda r: r["hidden"], fill="cms").items()}


def claims(folder: str, run: str = CURVED) -> Dict[str, List[Dict]]:
    """{family: records of evaluation/stats.py with their verdicts}; a file that is missing leaves its claims out. `run`: the scored
    set the first four families are about."""
    fill, nets, stray = rows_of(folder, f"fill_{run}"), rows_of(folder, "fill_T_nets"), {x: rows_of(folder, f"fill_{run}_stray{x}") for x in (25, 60)}
    at = lambda name, rows=fill: pick(rows, level=HEAD, fill=name)  # noqa: E731
    study = {k[:2]: v[0] for k, v in E.study_rows().items() if k[2] == HEAD}
    out = {"drawn clouds, 25%": [
        psnr("gaussian", at("regression"), at("gaussian"), "multi-date fill vs Gaussian fill"),
        psnr("study", at("regression"), study, "multi-date fill vs the study's fill (mean of its 3 seeds)"),
        psnr("past", at("regression_past"), at("gaussian"), "the same from earlier dates only vs Gaussian fill"),
        psnr("radar", at("regression"), at("regression_nosar"), "multi-date fill with radar vs without"),
        *(psnr(f"cloudy_{x}", at("regression", stray[x]), at("gaussian", stray[x]), f"other dates {x}% cloudy too vs Gaussian fill") for x in (25, 60)),
        psnr("network", at("net:t1_b32_s0", nets), at("regression", nets), "a network on top of the straight fill vs that fill")]}
    real = rows_of(folder, f"real_{run}")
    model = lambda name: pick(real, lambda r: r["model"]["psnr"], fill=name)  # noqa: E731
    out["real clouds"] = [
        psnr("real_gaussian", model("regression"), pick(real, lambda r: r["gaussian_fill"]["psnr"], fill="regression"), "multi-date fill vs Gaussian fill"),
        psnr("real_study", model("regression"), {k: v[0] for k, v in E.saved_real().items()}, "multi-date fill vs the study's fill (mean of its 3 seeds)")]
    near = rows_of(folder, f"near_{NEAR.get(run, run)}")
    of = lambda name, level, part="psnr": pick(near, lambda r: r[part], level=level, fill=name)  # noqa: E731
    out["an image of the same days"] = [
        psnr("near", of("far_near", HEAD), of("far", HEAD), "with it vs without, whole gap, 25% cloud"),
        psnr("near_60", of("far_near", "high_60"), of("far", "high_60"), "with it vs without, whole gap, 60% cloud"),
        psnr("near_shown", of("far_near", HEAD, "psnr_shown"), of("far", HEAD, "psnr_shown"), "with it vs without, where it shows the ground, 25%"),
        psnr("near_copied", of("copied", HEAD, "psnr_shown"), of("far", HEAD, "psnr_shown"), "pasted in as it is vs the fill without it, same ground")]
    lc, maps = rows_of(folder, f"landcover_{run}"), rows_of(folder, f"map_{run}")
    m = lambda name, level, scope="all": matrices(maps, "c06", level=level, scope=scope, map=name)  # noqa: E731
    one = lambda clf, name: matrices(lc, clf, level=HEAD, fill=name)  # noqa: E731
    under = lambda clf, way: real_matrices(real, clf, way)  # noqa: E731
    # a map without a classifier has one matrix per scene, the others one per run: a matrix scales out of the mIoU
    out["land cover (mIoU against Dynamic World)"] = [
        land("map_c06", one("c06", "regression"), one("c06", "nofill"), "class-balanced classifier: after the multi-date fill vs gap left open, 25%"),
        land("map_c01", one("c01", "regression"), one("c01", "nofill"), "the study's classifier: the same"),
        land("map_real_c06", under("c06", "fusion:regression"), under("c06", "nofill"), "class-balanced classifier: the same, real clouds"),
        land("map_real_c01", under("c01", "fusion:regression"), under("c01", "nofill"), "the study's classifier: the same, real clouds"),
        land("updated", m("updated", HEAD), m("fill", HEAD), "updated map vs our map after the fill, 25%"),
        land("updated_real", m("updated", "real"), m("fill", "real"), "updated map vs our map after the fill, real clouds"),
        land("old", m("updated", HEAD), m("old", HEAD), "updated map vs the old maps alone, 25%"),
        land("old_real", m("updated", "real"), m("old", "real"), "updated map vs the old maps alone, real clouds"),
        land("old_past", m("updated", HEAD, "_past"), m("old", HEAD, "_past"), "updated map vs the old maps alone, 25%, earlier dates only")]
    bent, there = {p: rows_of(folder, f"{p}_{CURVED}") for p in ("fill", "real")}, squares(folder)
    out["the curved fit against the straight one"] = [
        psnr("curved_fresh", pick(there, fill="curved"), pick(there, fill="multidate"), "25 squares that nothing was chosen on, one other date, drawn 25% cloud"),
        psnr("curved_val", at("regression", bent["fill"]) if bent["fill"] else {}, at("regression", rows_of(folder, f"fill_{STRAIGHT}")), "validation sites, all other dates, drawn 25% cloud"),
        psnr("curved_real", pick(bent["real"], lambda r: r["model"]["psnr"], fill="regression"),
             pick(rows_of(folder, f"real_{STRAIGHT}"), lambda r: r["model"]["psnr"], fill="regression"), "validation sites, real clouds")]
    return {k: ST.family_verdicts([r for r in v if r]) for k, v in out.items() if any(v)}


def mean_of(runs: List[Dict]) -> Dict:
    """{scene: mean over the runs of a network}, of the scenes that every run has"""
    return {k: float(np.mean([r[k] for r in runs])) for k in set.intersection(*(set(r) for r in runs))}


def claims_train(folder: str) -> Dict[str, List[Dict]]:
    """Real clouds at the training sites. A classifier or network is one that never saw the region of the site, except the study's
    own network, which was trained on these sites and stands here with that advantage."""
    real, straight, nets, maps, near = (rows_of(folder, n, "train") for n in (f"real_{AWAY}", f"real_{STRAIGHT}", f"networks_{AWAY}", f"map_{AWAY}", f"near_{AWAY}"))
    fill = lambda name, rows=real, by="model": pick(rows, lambda r: r[by]["psnr"], fill=name)  # noqa: E731
    network = lambda name, by="model": mean_of([fill(f"{name}_s{i}", nets, by) for i in range(3)])  # noqa: E731
    judged = lambda d: {k: cm for k, cm in d.items() if cm.sum() > 0}  # noqa: E731  Dynamic World has no image near some of the clear days
    m = lambda name: judged(matrices(maps, "b0", level="real", scope="all", map=name))  # noqa: E731
    under = lambda clf, way: judged(real_matrices(real, clf, way))  # noqa: E731
    of = lambda name, level, part="psnr": pick(near, lambda r: r[part], level=level, fill=name)  # noqa: E731
    out = {
        "fills": [
            psnr("gaussian", fill("regression"), fill("regression", by="gaussian_fill"), "multi-date fill vs Gaussian fill"),
            psnr("study", fill("regression"), network("study"), "multi-date fill vs the study's fill (mean of its 3 seeds, trained on these sites)"),
            psnr("study_away", network("study_away"), network("study_away", "gaussian_fill"), "the study's fill trained without the region (mean of 3 seeds) vs Gaussian fill"),
            psnr("curved", fill("regression"), fill("regression", straight), "the curved fit vs the straight one"),
            psnr("radar", fill("regression"), fill("regression_nosar"), "multi-date fill with radar vs without")],
        "land cover (mIoU against Dynamic World)": [
            land("map", under("b0", "fusion:regression"), under("b0", "nofill"), "class-balanced recipe: after the multi-date fill vs gap left open"),
            land("map_study", under("study", "fusion:regression"), under("study", "nofill"), "the study's recipe: the same"),
            land("updated", m("updated"), m("fill"), "updated map vs our map after the fill"),
            land("old", m("updated"), m("old"), "updated map vs the old maps alone")],
        "an image of the same days": [
            psnr("near", of("far_near", HEAD), of("far", HEAD), "with it vs without, whole gap, 25% cloud"),
            psnr("near_60", of("far_near", "high_60"), of("far", "high_60"), "with it vs without, whole gap, 60% cloud"),
            psnr("near_shown", of("far_near", HEAD, "psnr_shown"), of("far", HEAD, "psnr_shown"), "with it vs without, where it shows the ground, 25%"),
            psnr("near_copied", of("copied", HEAD, "psnr_shown"), of("far", HEAD, "psnr_shown"), "pasted in as it is vs the fill without it, same ground")]}
    return {k: ST.family_verdicts([r for r in v if r]) for k, v in out.items() if any(v)}


def described_train(folder: str) -> Dict:
    """What AF only describes: {name: mean difference in dB, its interval over sites, the mean per site}, without a verdict, the gain
    over the Gaussian fill in parts, and the sites where there is none, with what covers most of them."""
    from evaluation.change_story_eval import regions
    from semantics.land_cover_classifier import CLASS_NAMES

    real, nets, expect = (rows_of(folder, f"{n}_{AWAY}", "train") for n in ("real", "networks", "expect"))
    ours = [r for r in real or [] if r["fill"] == "regression"]
    fill, zero = ({(r["aoi"], r["date"]): r[by]["psnr"] for r in ours} for by in ("model", "gaussian_fill"))
    past = pick(real, lambda r: r["model"]["psnr"], fill="regression_past")
    floor = {(r["aoi"], r["date"]): r["visible_floor"]["psnr"] for r in ours if r.get("visible_floor")}
    known = [r for r in expect or [] if r["scope"] == "all" and r["expected"] is not None]
    mine, there = ({(r["aoi"], r["date"]): r[x] for r in known} for x in ("expected", "psnr"))
    pairs = {"earlier dates only vs Gaussian fill": (past, zero), "multi-date fill vs the visible ground itself, one day against the other": (fill, floor),
             "the fill's own estimate vs what is measured": (mine, there)}
    if nets:
        net = {n: mean_of([pick(nets, lambda r: r["model"]["psnr"], fill=f"{n}_s{i}") for i in range(3)]) for n in ("study", "study_away", "v2_away")}
        pairs.update({"the web app's network trained without the region vs Gaussian fill": (net["v2_away"], zero), "the same vs the study's network without it": (net["v2_away"], net["study_away"]),
                      "multi-date fill vs the web app's network without the region": (fill, net["v2_away"]), "the study's network, which knows these sites, vs Gaussian fill": (net["study"], zero)})
    out = {}
    for name, (a, b) in pairs.items():
        keys = sorted(set(a) & set(b))
        if keys:
            out[name] = E._sites([a[k] - b[k] for k in keys], [k[0] for k in keys])
    region = regions()
    third = lambda x, cuts, names: names[sum(x >= c for c in cuts)]  # noqa: E731
    parts = {"region": lambda r: region[r["aoi"]], "hidden": lambda r: third(r["scene_hide_frac"], (0.45, 0.55), ("under 45%", "45 to 55%", "over 55%")),
             "other dates": lambda r: third(len(r["refs"]), (3, 4), ("2", "3", "4 or more")), "days to the check image": lambda r: str(abs(r["gap_days"])), "under the mask": lambda r: "a cloud one can see" if r["blue_under_mask"] >= E.SEEN_CLOUD else "thin haze or nothing"}
    split: Dict = {}
    for name, of in parts.items():
        for r in ours:
            split.setdefault(name, {}).setdefault(of(r), []).append(r["model"]["psnr"] - r["gaussian_fill"]["psnr"])
    with open(os.path.join(PROJECT_ROOT, "evaluation", "folds", "aoi_meta.json"), encoding="utf-8") as f:
        cover = {a: max(zip(v["class_mix"], CLASS_NAMES)) for a, v in json.load(f)["aois"].items()}  # (share, class) of the labelled ground
    site = {s: float(np.mean([fill[k] - zero[k] for k in fill if k[0] == s])) for s in sorted({k[0] for k in fill})}
    behind = [{"aoi": s, "mean": v, "share": cover.get(s, (None, None))[0], "cover": cover.get(s, (None, None))[1]} for s, v in site.items() if v < 0]
    return {"differences": out, "sites behind the Gaussian fill": behind, "gain over the Gaussian fill": {n: {k: {"n": len(v), "mean": float(np.mean(v))} for k, v in sorted(d.items())} for n, d in split.items()}}


def decisions(got: Dict[str, List[Dict]]) -> Dict[str, bool]:
    """What was to follow from the results (AF, fixed before them). The doubt map's part is in evaluation/sure_eval.py."""
    by = {r["id"]: r for v in got.values() for r in v}
    seen = lambda k: k in by and by[k]["verdict"] in ("real", "suggestive")  # noqa: E731
    return {"the web app goes back to the straight fit for real clouds": seen("curved") and by["curved"]["mean_diff"] <= -0.10,
            "the map after the fill beats the open gap": seen("map") and by["map"]["mean_diff"] > 0 and by["map"]["effect"]["frac_aois_improved"] >= 2 / 3 - 1e-9}


def squares(folder: str) -> List[Dict]:
    """The fresh squares with the straight and the curved fit (evaluation/more_eval.py curved), next to `folder`."""
    path = os.path.join(os.path.dirname(os.path.abspath(folder)), "more", "fills_curved.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)["rows"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=E.OUT)
    ap.add_argument("--split", choices=["val", "train"], default="val")
    a = ap.parse_args(argv)
    if a.split == "train":
        got = claims_train(a.logs)
        more = described_train(a.logs)
        write(a.logs, "claims", got, "train", {"decisions": decisions(got), "described": more})
        print("\n" + "\n".join(f"{k}: {'yes' if v else 'no'}" for k, v in decisions(got).items()) + "\n")
        for k, v in more["differences"].items():
            print(f"{k}: {v['mean']:+.2f} dB [{v['ci_sites'][0]:+.2f}, {v['ci_sites'][1]:+.2f}], {sum(x > 0 for x in v['sites'].values())} of {len(v['sites'])} sites, {v['n']} scenes")
        for k, v in more["gain over the Gaussian fill"].items():
            print(f"gain by {k}: " + ", ".join(f"{n} {x['mean']:+.2f} dB ({x['n']})" for n, x in v.items()))
        for s in more["sites behind the Gaussian fill"]:
            print(f"behind: {s['aoi']} {s['mean']:+.2f} dB" + (f", {s['share']:.0%} {s['cover']}" if s["cover"] else ""))
        return
    for name, run in SHOWN.items():
        write(a.logs, name, claims(a.logs, run))


def write(folder: str, name: str, got: Dict[str, List[Dict]], split: str = "val", more: Optional[Dict] = None) -> None:
    keep = ("id", "name", "metric", "a", "b", "mean_diff", "verdict", "p_aoi_adj", "family_size", "n")
    slim = {k: [{**{x: r[x] for x in keep}, "aoi_ci": r["aoi"]["ci"], "aoi_p": r["aoi"]["p"], "sign_flip_p": r["sign_flip"]["p"], "n_sites": r["aoi"]["n_aois"],
                 "sites_ahead": round(r["effect"]["frac_aois_improved"] * r["aoi"]["n_aois"]),
                 **({"site_mean": r["effect"]["mean_aoi_diff"]} if "mean_aoi_diff" in r["effect"] else {}),  # mIoU is scored on all pixels together
                 **({"scenes_ahead": round(r["effect"]["frac_scenes_improved"] * r["n"])} if "frac_scenes_improved" in r["effect"] else {})} for r in v] for k, v in got.items()}
    text = "\n\n".join(ST.to_markdown(v, k).split("\nRule:")[0].rstrip() for k, v in got.items())
    path = os.path.join(folder, f"{name}_{split}")
    where = "validation sites" if split == "val" else "real clouds at training sites, with models that never saw the region except where a line says so"
    with open(path + ".json", "w", encoding="utf-8") as f:
        json.dump({"split": split, "post_hoc": True, "families": slim, **(more or {})}, f, indent=1)
    with open(path + ".md", "w", encoding="utf-8") as f:
        f.write(f"# Claims about the multi-date fill{', the straight fit' if name.endswith('straight') else ''} (post hoc, {where}; verdicts by the rule in evaluation/stats.py)\n\n{text}\n\n"
                "Land-cover scores are agreement with Dynamic World, not accuracy against ground truth.\n")
    print(f"\n{name}_{split}\n\n{text}")


if __name__ == "__main__":
    main()
