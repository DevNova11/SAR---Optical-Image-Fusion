"""Verdicts on the claims about the multi-date fill, by the study's own rule (evaluation/stats.py, RULE).

    python -I evaluation/multidate_claims.py      # reads logs/multidate/, writes logs/multidate/claims_val.{json,md} about the web
                                                  # app's fill and claims_straight_val.{json,md} about the straight fit before it

Only the saved rows of evaluation/multidate_eval.py are read, and for the curved fit those of more_eval.py. Five families, Holm
within each: drawn clouds, real clouds, images of the same days, land cover, the curved fit against the straight one. Post hoc,
validation sites (one claim: squares of no split); the claims list is docs/claims.md section U.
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
SHOWN = {"claims": CURVED, "claims_straight": STRAIGHT}  # file -> the fill its first four families are about: the web app's, and the one before it


def rows_of(folder: str, name: str) -> Optional[List[Dict]]:
    path = os.path.join(folder, f"{name}_val.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)["rows"]


def psnr(key: str, a: Dict, b: Dict, name: str) -> Optional[Dict]:
    """a, b: {(site, date): PSNR}; the scenes that both have."""
    keys = sorted(k for k in set(a) & set(b) if a[k] is not None and b[k] is not None)
    return {"id": key, **ST.compare_metric([a[k] for k in keys], [b[k] for k in keys], [k[0] for k in keys], name, "psnr")} if keys else None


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
    a = ap.parse_args(argv)
    for name, run in SHOWN.items():
        write(a.logs, name, claims(a.logs, run))


def write(folder: str, name: str, got: Dict[str, List[Dict]]) -> None:
    keep = ("id", "name", "metric", "mean_diff", "verdict", "p_aoi_adj", "family_size", "n")
    slim = {k: [{**{x: r[x] for x in keep}, "aoi_ci": r["aoi"]["ci"], "aoi_p": r["aoi"]["p"], "sign_flip_p": r["sign_flip"]["p"], "n_sites": r["aoi"]["n_aois"],
                 "sites_ahead": round(r["effect"]["frac_aois_improved"] * r["aoi"]["n_aois"])} for r in v] for k, v in got.items()}
    text = "\n\n".join(ST.to_markdown(v, k).split("\nRule:")[0].rstrip() for k, v in got.items())
    path = os.path.join(folder, f"{name}_val")
    with open(path + ".json", "w", encoding="utf-8") as f:
        json.dump({"split": "val", "post_hoc": True, "families": slim}, f, indent=1)
    with open(path + ".md", "w", encoding="utf-8") as f:
        f.write(f"# Claims about the multi-date fill{', the straight fit' if name.endswith('straight') else ''} (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)\n\n{text}\n\n"
                "Land-cover scores are agreement with Dynamic World, not accuracy against ground truth.\n")
    print(f"\n{name}_val\n\n{text}")


if __name__ == "__main__":
    main()
