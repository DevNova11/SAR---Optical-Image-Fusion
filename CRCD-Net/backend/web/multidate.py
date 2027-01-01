"""The multi-date fill on the Evaluation page (added 2026-12-29; docs/experiments.md section T).

Every number is copied from the `summary` that evaluation/multidate_eval.py wrote to logs/multidate/; nothing is
recomputed, only the scenes and sites that gain are counted. Post hoc: made after the study's one test run, scored on
the validation sites (and, under `elsewhere`, on squares that belong to no split), never on the test sites.

    fill       fill_<NAME>_val.json        reconstruction under the study's drawn clouds, per level (and, as
               fill_<NAME>_noframe_val.json, with the empty borders of the exports treated as missing data)
    real       real_<NAME>_val.json        the 24 real cloudy scenes, checked against a clear date
    landcover  landcover_<NAME>_val.json   a classifier on the filled image against Dynamic World
    change     change_<NAME>_val.json      Dynamic World change between two dates, the later one 25% cloudy
    map        map_<NAME>_val.json         the map under the cloud: older Dynamic World maps, a classifier, and both
                                           together (semantics/updated_map.py)
    cloudy     fill_<NAME>_stray<25|60>_val.json  the fill at 25% cloud when every other date is that cloudy as well
    expect     expect_<NAME>_val.json      the PSNR the fill foretells itself, against the measured one
    near       near_<NAME>_val.json        the fill with one more image, taken a few days from the day itself, and
               near_<NAME>_across_val.json what such an image is worth the further away it was taken
    several    several_<NAME>_val.json     all images of the same days at once, against the clearest of them alone
    claims     claims_val.json             the verdicts of the study's rule (evaluation/multidate_claims.py)
    real_more  claims_train.json           92 more real cloudy scenes, at 23 training sites, with the verdicts (section AF)
    elsewhere  ../more/claims_fills_curved.json   the fills at 100 places drawn by lot, which belong to no split and which no network
                                           has seen (evaluation/more_eval.py)

An absent file is listed under ``missing`` and a broken one under ``errors``; the page never fails on either.
"""
from __future__ import annotations

import json
import math
import os
from typing import Any, Dict, List, Optional

from backend.web.config import WebConfig

NAME = "T5"  # the scored set the page shows: the fill as the apps run it, the curved fit with its haze step (section AD)
PARTS = ("fill", "real", "landcover", "change", "map")
NO_FRAME = "fill_no_frame"  # fill_<NAME>_noframe_val.json: the empty borders of the exports as missing data
CLOUDY = {"headline_25": "stray25", "high_60": "stray60"}  # cloud of the other dates -> the run it was scored in
CHANGE_KIND = "first_last"  # the study's main pairing: a site's first and last date
COUNTS_DB = 0.1  # a smaller gain in PSNR counts as none, as in the study's verdicts (evaluation/stats.py DEFAULT_MID)
NOTE = ("Post hoc: made after the study's one test run and scored on the validation sites, on real cloudy scenes of training sites and on places of no split, never on the test sites. "
        "The study's fill sees one date only; this one sees every other clear date of the site.")
FILES = {**{p: f"{p}_{{}}" for p in PARTS}, NO_FRAME: "fill_{}_noframe", **{f"cloudy_{lv}": f"fill_{{}}_{run}" for lv, run in CLOUDY.items()},
         "expect": "expect_{}", "near": "near_{}", "near_across": "near_{}_across", "several": "several_{}", "claims": "claims", "real_more": None, "elsewhere": None}
SPLIT = {"real_more": "train", "elsewhere": "drawn"}  # what a file must be about; every part not named here: the validation sites


def _path(cfg: WebConfig, part: str) -> str:
    if part == "elsewhere":
        return os.path.join(cfg.logs_dir, "more", "claims_fills_curved.json")
    if part == "real_more":
        return os.path.join(cfg.logs_dir, "multidate", "claims_train.json")
    return os.path.join(cfg.logs_dir, "multidate", f"{FILES[part].format(NAME)}_val.json")


def sources(cfg: WebConfig) -> List[str]:
    """Every file this module may read (for the results cache signature)."""
    return [_path(cfg, p) for p in FILES]


def _num(x) -> Optional[float]:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else None


def _gain(g: Optional[Dict]) -> Dict:
    """A `_sites` record -> value, interval over sites, scenes, and how many sites gain."""
    g = g if isinstance(g, dict) else {}
    ci = g.get("ci_sites")
    sites = g.get("sites") if isinstance(g.get("sites"), dict) else {}
    return {"value": _num(g.get("mean")), "ci": [_num(ci[0]), _num(ci[1])] if isinstance(ci, list) and len(ci) == 2 else None,
            "n": g.get("n"), "n_sites": len(sites), "sites_ahead": sum((_num(v) or 0) > 0 for v in sites.values())}


def _ahead(rows: List[Dict], level: str, fill: str) -> Optional[int]:
    """Scenes on which `fill` comes closer than the Gaussian fill."""
    by = {(r["aoi"], r["date"], r["fill"]): r["psnr"] for r in rows if r.get("level") == level and r.get("fill") in (fill, "gaussian")}
    got = [v > by[(a, d, "gaussian")] for (a, d, f), v in by.items() if f == fill and (a, d, "gaussian") in by]
    return sum(got) if got else None


def _fill(d: Dict) -> Dict:
    out = {}
    for level, t in d["summary"].items():
        out[level] = {"n": t.get("n"), "gaussian_psnr": _num(t.get("gaussian_psnr")), "gaussian_ssim": _num(t.get("gaussian_ssim")),
                      "rows": [{"id": k, "psnr": _num(v.get("psnr")), "ssim": _num(v.get("ssim")), "gain": _gain(v.get("gain")),
                                "over_study": _gain(v["over_study"]) if v.get("over_study") else None,
                                "changed": _num(v.get("gain_changed")), "same": _num(v.get("gain_same")),
                                "scenes_ahead": _ahead(d.get("rows") or [], level, k)}
                               for k, v in t["fills"].items() if k != "gaussian"]}
    return out


def _real(d: Dict) -> Dict:
    s = d["summary"]
    rows = [{"id": k, "psnr": _num(v.get("psnr")), "gaussian_psnr": _num(v.get("gaussian")), "gain": _gain(v.get("gain")),
             "over_study": _gain(v["over_study"]) if v.get("over_study") else None, "study_psnr": _num(v.get("study")),
             "scenes_ahead": v.get("scenes_better")} for k, v in s.items() if k != "miou"]
    # "fusion:regression|trained:c01_p2_saropt_s0" -> {"regression": {"c01_p2_saropt": mean over its seeds}}
    acc: Dict[str, Dict[str, List[float]]] = {}
    for key, v in (s.get("miou") or {}).items():
        pipe, _, clf = key.partition("|trained:")
        if clf and _num(v) is not None:
            acc.setdefault(pipe.replace("fusion:", ""), {}).setdefault(clf.rsplit("_s", 1)[0], []).append(float(v))
    return {"rows": rows, "miou": {p: {c: sum(x) / len(x) for c, x in m.items()} for p, m in acc.items()}}


def _landcover(d: Dict) -> Dict:
    def row(k: str, v: Dict) -> Dict:
        m = v.get("minus_nofill") if isinstance(v.get("minus_nofill"), dict) else None
        ci = ((m or {}).get("aoi") or {}).get("ci")
        return {"id": k, "miou": _num(v.get("miou")), "std": _num(v.get("std")), "agree": _num(v.get("agree")),
                "minus_nofill": {"value": _num(m.get("mean_diff")), "ci": ci} if m else None}

    return {lv: {fam: [row(k, v) for k, v in t.items()] for fam, t in fams.items()} for lv, fams in d["summary"].items()}


def _change(d: Dict) -> Dict:
    """{level: {classifier: {fill: {kind of change: precision, recall, f1}}}} for the study's main pairing of dates."""
    score = lambda v: {k: _num(v.get(k)) for k in ("precision", "recall", "f1")}  # noqa: E731
    return {lv: {clf: {f: {ty: score(v) for ty, v in t.items()} for f, t in fills.items()}
                 for clf, fills in (kinds.get(CHANGE_KIND) or {}).items()} for lv, kinds in d["summary"].items()}


def _map(d: Dict) -> Dict:
    """{level: {scope: {n, maps: {map: scores}}}}; scope 'all' may use later dates too, 'past' only earlier ones."""
    def one(v: Dict) -> Dict:
        m = v.get("updated_minus") if isinstance(v.get("updated_minus"), dict) else None
        return {**{k: _num(v.get(k)) for k in ("miou", "std", "agree", "changed_share", "found", "right")},
                "updated_minus": {"value": _num(m.get("mean_diff")), "ci": (m.get("aoi") or {}).get("ci")} if m else None}

    return {lv: {scope: {"n": t.get("n"), "maps": {k: one(v) for k, v in t["maps"].items()}} for scope, t in scopes.items()}
            for lv, scopes in d["summary"].items()}


def _cloudy(d: Dict) -> Dict:
    """The gain of the fill over the Gaussian fill at the study's 25% cloud, for one share of cloud on the other dates."""
    return {"level": "headline_25", "gain": _gain(d["summary"]["headline_25"]["fills"]["regression"]["gain"])}


def _expect(d: Dict) -> Dict:
    """{level: {scope: how far the foretold PSNR lies from the measured one}}; scopes as in _map. `lower` is by how much the
    measured value falls short on average, `guess` the miss of guessing the mean of the other sites. Under `scenes`, for
    the plot: both values of every scene, filled from all its other dates."""
    def one(v: Dict) -> Dict:
        return {"n": v.get("n"), "measured": _num(v.get("measured")), "miss": _num(v["miss"].get("mean")), "lower": _num(v["bias"].get("mean")),
                "n_within": round(v["within"] * v["n"]), "margin": _num(v.get("margin")), "guess": _num(v.get("guess"))}

    out = {lv: {scope: one(v) for scope, v in scopes.items()} for lv, scopes in d["summary"].items()}
    for r in d.get("rows") or []:
        if r.get("scope") == "all" and "all" in out.get(r.get("level"), {}) and _num(r.get("expected")) is not None and _num(r.get("psnr")) is not None:
            out[r["level"]]["all"].setdefault("scenes", []).append({"aoi": r["aoi"], "date": r["date"], "expected": r["expected"], "measured": r["psnr"]})
    return out


def _near(d: Dict) -> Dict:
    """{level: what an image of the same days adds to the fill from the other dates}: over the whole gap (`gain`), where that
    image shows the ground (`gain_shown`), and there if it is only pasted in (`copied`). `n_within` of the scenes the fill
    foretold within the margin, `miss` dB off on average."""
    from fusion.multidate import MARGIN_DB

    out = {}
    for lv, t in d["summary"].items():
        f, rows = t["fills"]["far_near"], [r for r in d.get("rows") or [] if r.get("level") == lv and r.get("fill") == "far_near"]
        told = [abs(r["expected"] - r["psnr"]) for r in rows if _num(r.get("expected")) is not None and _num(r.get("psnr")) is not None]
        out[lv] = {"n": t.get("n"), "shown": _num(t.get("shown")), "scenes_ahead": f["lead"].get("better"), "gain": _gain(f["lead"]),
                   "gain_shown": _gain(f["lead_shown"]), "copied": _gain(t["fills"]["copied"]["lead_shown"]), "measured": _num(f.get("psnr")),
                   "miss": _num(f.get("told_off_by")), "margin": MARGIN_DB, "n_within": sum(x <= MARGIN_DB for x in told) if told else None}
    return out


def _across(d: Dict) -> Dict:
    """{level: [{from, to, gain, scenes_ahead}]}, by the days between the two images (the least and the most of each group)."""
    return {lv: [{"from": min(b["days"]), "to": max(b["days"]), "gain": _gain(b), "scenes_ahead": b.get("better")} for b in t.get("by_days") or []]
            for lv, t in d["summary"].items()}


def _several(d: Dict) -> Dict:
    """{level: by how much the fill from all images of the same days leads the one from the clearest alone}; `images_ahead`
    counts the images that gain at least COUNTS_DB, on average over their clouds."""
    return {lv: {"images": len(t["images"]), "places": len({i["aoi"] for i in t["images"]}), "lead": _num(t.get("lead")),
                 "images_ahead": sum((_num(i.get("lead")) or 0) >= COUNTS_DB for i in t["images"])} for lv, t in d["summary"].items()}


def _claims(d: Dict) -> Dict:
    """{id: difference, interval over sites, verdict}"""
    return {r["id"]: {"value": _num(r.get("mean_diff")), "ci": [_num(x) for x in r["aoi_ci"]], "verdict": r["verdict"], "n": r.get("n"),
                      "n_sites": r.get("n_sites"), "sites_ahead": r.get("sites_ahead")} for v in d["families"].values() for r in v}


def _real_more(d: Dict) -> Dict:
    """The real cloudy scenes of the training sites: the claims with both levels (`a` against `b`), the mean difference of a site
    (`site_mean`) and the scenes that gain, the gain from dates before the cloudy one alone (`past`), where the mask lies on a cloud one
    can see (`seen`) and where on thin haze or nothing (`thin`), how the fill under the cloud compares with ground that lay open on
    both days (`over_open_ground`), by how much the fill foretells too high a PSNR (`foretold_over`), the sites where the Gaussian
    fill is closer, with their main land cover (`behind`), and how many days the cloudy and the clear image are apart (`days`)."""
    raw = {r["id"]: r for v in d["families"].values() for r in v}
    under, differences = d["described"]["gain over the Gaussian fill"].get("under the mask") or {}, d["described"]["differences"]
    part = lambda name: {"n": under[name]["n"], "gain": _num(under[name]["mean"])} if name in under else None  # noqa: E731
    past = differences.get("earlier dates only vs Gaussian fill")
    days = sorted(int(x) for x in d["described"]["gain over the Gaussian fill"].get("days to the check image") or {})
    more = lambda r: {"a": _num(r.get("a")), "b": _num(r.get("b")), "scenes_ahead": r.get("scenes_ahead"), "site_mean": _num(r.get("site_mean"))}  # noqa: E731
    return {"claims": {k: {**v, **more(raw[k])} for k, v in _claims(d).items()},
            "past": _gain(past) if past else None, "days": [days[0], days[-1]] if days else None,
            "seen": part("a cloud one can see"), "thin": part("thin haze or nothing"),
            "over_open_ground": _num((differences.get("multi-date fill vs the visible ground itself, one day against the other") or {}).get("mean")),
            "foretold_over": _num((differences.get("the fill's own estimate vs what is measured") or {}).get("mean")),
            "behind": [{"gain": _num(s["mean"]), "cover": s["cover"], "share": _num(s["share"])} for s in d["described"].get("sites behind the Gaussian fill", [])]}


def _elsewhere(d: Dict) -> Dict:
    """{level, places: [{name, multidate, study, v2: gain over the Gaussian fill}] (everywhere first, then by kind of place), n and
    n_within of the scenes the fill foretold within `margin`, verdicts, seasons: how many scenes have only (`same`) or no (`none`)
    other dates of their own time of year, here (`drawn`) and on the validation sites, aside: the gain at the places no setting of
    the fill was chosen on}"""
    def gain(c: Dict) -> Dict:
        ci = c.get("ci")
        return {"value": _num(c.get("gain")), "ci": [_num(ci[0]), _num(ci[1])] if ci else None, "n": c.get("scenes"), "n_sites": c.get("sites"),
                "sites_ahead": c.get("sites_ahead"), "scenes_ahead": round((_num(c.get("ahead")) or 0) * (c.get("scenes") or 0))}

    s, aside = d["said"], next((g for g in d["groups"] if g["places"] == "set aside"), None)
    return {"level": d["level"], "places": [{"name": g["places"], **{f: gain(g[f]) for f in ("multidate", "study", "v2")}} for g in d["groups"] if g is not aside],
            "aside": gain(aside["multidate"]) if aside else None,
            "n": s["scenes"], "n_within": round(s["within"] * s["scenes"]), "margin": _num(s.get("margin_db")),
            "verdicts": {c["id"]: c["verdict"] for c in d["claims"]}, "seasons": d.get("seasons")}


PARSE = {"fill": _fill, NO_FRAME: _fill, "real": _real, "landcover": _landcover, "change": _change, "map": _map, "expect": _expect,
         "near": _near, "near_across": _across, "several": _several, "claims": _claims, "real_more": _real_more, "elsewhere": _elsewhere,
         **{f"cloudy_{lv}": _cloudy for lv in CLOUDY}}


def collect(cfg: WebConfig) -> Optional[Dict[str, Any]]:
    """The multi-date block, or None when nothing has been scored yet."""
    parts = tuple(FILES)
    out: Dict[str, Any] = {p: None for p in parts}
    errors, missing = [], []
    for p in parts:
        path = _path(cfg, p)
        rel = os.path.relpath(path, cfg.root).replace(os.sep, "/")
        if not os.path.isfile(path):
            missing.append(rel)
            continue
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
            if d.get("split") != SPLIT.get(p, "val"):
                raise ValueError("not the split this part is about")
            out[p] = PARSE[p](d)
        except Exception as exc:  # a broken file drops its part, never the page
            errors.append({"file": rel, "error": f"{type(exc).__name__}: {exc}"[:200]})
    if all(out[p] is None for p in parts) and not errors:
        return None
    cloudy = {lv: out.pop(f"cloudy_{lv}") for lv in CLOUDY}
    return {**out, "cloudy": {lv: x for lv, x in cloudy.items() if x} or None, "note": NOTE, "errors": errors, "missing": missing}
