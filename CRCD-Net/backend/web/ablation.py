"""What each step of the change reading adds, and how often it is right: the measured numbers of the Provenance page.

Copied from logs/change_story/{val,val_two_dates,claims_val}_averaged*.json, which evaluation/change_story_eval.py wrote with
the networks averaged as the page does it; nothing is recomputed. A site was read with all its dates, and once more with only
the first and the last: the page quotes the one that fits what the visitor picked. `apart` holds the same for the reading that
leaves out swaps between farmland and forest (the files that end in _apart). The files with _b0_s1 in their names belong to
the two recipes read together, those without to the web app's classifier alone, which a page without the second file uses.
Post hoc, on the validation sites, agreement with Dynamic World and not ground truth (docs/experiments.md sections V, X.3, AB).

`new_region` answers another question: how often is it right where the networks never saw the region? The 25 training sites
were read by leave-one-region-out networks for that (training*.json), one run of each recipe. `kinds` splits those by the
kind of change.

Until 29 December 2026 this module ran the August console's seven stages on the site on show and told how much of it each
stage flags. None of that was checked against anything. The console still has it (dashboard/pages/3_Research_Ablation_Suite.py).
"""
from __future__ import annotations

import os
from typing import Callable, Dict, List, Optional

import numpy as np

from backend.web import cache as C
from backend.web.catalog import NotFound
from backend.web.config import WebConfig

FAMILY = "c06_p2_balanced"  # the web app's classifier, its three runs averaged
PAIR = "_b0_s1"  # the logs of the same read together with the second recipe (backend/web/provenance.py SECOND)
BY_KIND = {PAIR: PAIR, "": "_b0"}  # the log whose networks have the recipes of a reading, each trained without one region
APART = "_apart"  # the logs of the reading without swaps between farmland and forest
STEPS = [  # id, what it does
    ("rules", "Hand‑set rules", "The August engine: NDVI and radar thresholds, first date against last."),
    ("maps", "Two trained maps", "The trained classifiers’ maps of the first and the last date, compared."),
    ("story", "All dates together", "One class throughout, weighed against another class from some date on."),
    ("near", "The neighbourhood", "The same evidence, averaged over 20 m."),
    ("full", "The two images", "Plus how far the optical and the radar image moved: the likelihood on this page."),
]
MIN_CHANGED = 200  # the evaluation's: with fewer changed pixels a site has no meaningful share
MIN_NAMED = 100  # the same for the pixels of one kind of change
NOTE = ("Validation sites, first date against last, on pixels where Dynamic World is sure of both. Agreement with Dynamic "
        "World, not ground truth. Made after the study’s one test run and never scored on its test sites.")


def _log(cfg: WebConfig, name: str) -> Optional[Dict]:
    return C.read_json(os.path.join(cfg.logs_dir, "change_story", name + ".json"))


def _new_region(cfg: WebConfig, tail: str) -> Optional[Dict]:
    s = ((_log(cfg, "training" + tail) or {}).get("summary") or {}).get("loro_clf")
    if not s:
        return None
    pick = lambda k: {x: v for x, v in _flags(s, k).items() if x in ("right", "found", "held")}  # noqa: E731
    return {"sites": s["sites"], "sites_with_change": s["sites_with_change"], "rules": pick("rules"),
            "bars": {k: pick(k) for k in ("more", "balanced", "surer")}}


def _ours(by_classifier: Optional[Dict]):
    """The entry of the web app's classifier, whatever was read together with it."""
    return next((v for k, v in (by_classifier or {}).items() if k.startswith(FAMILY)), None)


def _summary(res: Optional[Dict]) -> Optional[Dict]:
    return _ours((res or {}).get("summary")) if (res or {}).get("split") == "val" else None


def _record(res: Dict, s: Dict) -> Dict:
    from backend.web.provenance import LIKELIHOOD, LIKELIHOOD_FROM

    color = {f: "#%02x%02x%02x" % c for f, (_, _, c) in zip(LIKELIHOOD_FROM, LIKELIHOOD)}  # a bar has the colour the map gives it
    rows = [r for r in res["rows"] if r["clf"].startswith(FAMILY)]
    return {"bars": {k: {"from": bar, "color": color.get(bar), **_flags(s, k)} for k, bar in res["bars"].items()},
            "places": _places(rows, MIN_CHANGED), "beyond_swaps": _beyond_swaps(rows, list(res["bars"])),
            "said_and_true": s["said_and_true"]}


def _beyond_swaps(rows: List[Dict], bars: List[str]) -> Optional[Dict]:
    """`swaps`: of all pixels that changed on Dynamic World's maps the share that only swapped between farmland and forest.
    Per bar, the share shown of those (`found_swaps`) and of all the others (`found`): means over the sites with at least
    MIN_CHANGED such pixels, `sites` of them for the others."""
    from provenance.change_story import is_swap

    if not rows or not all("on_dynamic_world" in r for r in rows):
        return None
    changed, swapped, shown = 0, 0, {True: {}, False: {}}
    for r in rows:
        there = np.array(r["on_dynamic_world"] or np.zeros((0, 3 + len(bars)))).reshape(-1, 3 + len(bars))
        swap = is_swap(there[:, 0], there[:, 1])
        changed, swapped = changed + there[:, 2].sum(), swapped + there[swap, 2].sum()
        for which, v in shown.items():
            n = there[swap == which, 2:].sum(0)
            if n[0] >= MIN_CHANGED:
                v.setdefault(r["aoi"], []).append(n[1:] / n[0])
    mean = lambda v: dict(zip(bars, np.mean([np.mean(x, 0) for x in v.values()], 0).tolist() if v else [None] * len(bars)))  # noqa: E731
    return {"swaps": float(swapped / changed) if changed else None, "sites": len(shown[False]),
            "found": mean(shown[False]), "found_swaps": mean(shown[True])}


def _flags(s: Dict, k: str) -> Dict:
    f, h, d = s["flagged"][k], s["hotspots"].get(k) or {}, s["date"].get(k) or {}
    return {"share_of_site": f["share_of_site"], "right": f["precision"], "found": f["recall"], "f1": f["f1"],
            "hotspots": h.get("per_site"), "held": h.get("held"), "judged": h.get("judged"), "same_date": d.get("same") if d.get("judged") else None,
            "class_right": s["class_right"].get(k)}


def _places(rows: List[Dict], least: int) -> List[Dict]:
    """Site by site, the mean over the classifier's runs: how much changed for Dynamic World, and what each bar shows of it."""
    out = []
    for aoi in sorted({r["aoi"] for r in rows}):
        rs = [r for r in rows if r["aoi"] == aoi]
        changed, labelled = rs[0]["changed"], max(rs[0]["labelled"], 1)

        def share(k, whole):
            v = [r["flagged"][k]["hit"] / whole(r) for r in rs if whole(r)]
            return sum(v) / len(v) if v and changed >= least else None

        out.append({"aoi": aoi, "changed": changed / labelled, **{
            k: {"right": share(k, lambda r, k=k: r["flagged"][k]["judged"]), "found": share(k, lambda r: r["changed"])}
            for k in rs[0]["flagged"] if k != "maps"}})
    return out


def _kinds(cfg: WebConfig, tail: str) -> Optional[Dict]:
    """By kind of change, at the training sites read by networks that never saw their region: of the ground shown as that kind
    the share that changed on Dynamic World's maps too, and of the ground that changed that way there the share shown,
    whatever it is called. Means over the `sites` with at least MIN_NAMED such pixels."""
    from backend.web.provenance import KINDS, kind_table

    rows = (_log(cfg, "training" + BY_KIND[tail]) or {}).get("rows")
    if not rows or not all("named" in r for r in rows):
        return None
    table, bars = kind_table(), list(rows[0]["named"])

    def share(pairs: Callable[[Dict], List[List[int]]], kind: int, over: int, hit: int) -> Dict:
        v = []
        for r in rows:
            got = np.sum([p[2:] for p in pairs(r) if table[p[0], p[1]] == kind] or [[0] * 4], 0)
            if got[over] >= MIN_NAMED:
                v.append(got[hit] / got[over])
        return {"share": float(np.mean(v)) if v else None, "sites": len(v)}

    return {"sites": len({r["aoi"] for r in rows}), "least": MIN_NAMED, "rows": [{"id": i, "label": name, "bars": {b: {
        "right": share(lambda r, b=b: r["named"][b], k, 1, 2),
        "found": share(lambda r: r["on_dynamic_world"], k, 0, 1 + j)} for j, b in enumerate(bars)}} for k, (i, name, _, _) in enumerate(KINDS)]}


def _read(cfg: WebConfig, tail: str) -> Optional[Dict]:
    """What was measured for one of the two readings; None where it was not."""
    val, two = (_log(cfg, n + tail) for n in ("val_averaged", "val_two_dates_averaged"))
    s, s2 = _summary(val), _summary(two)
    if not s:
        return None
    return {**_record(val, s), "two_dates": _record(two, s2) if s2 else None, "new_region": _new_region(cfg, tail)}


def measured(cfg: WebConfig) -> Dict:
    """{classifier, second, sites, sites_with_change, steps, bars, rules, maps, places, said_and_true, beyond_swaps, two_dates,
    new_region, apart, kinds, claims, note} of the reading the page makes here; NotFound without a scored run."""
    from backend.web.compare import resolve_checkpoint
    from backend.web.provenance import name_of, second_recipe

    second = name_of(second_recipe(cfg, resolve_checkpoint("classifier", None, cfg)))
    tail = PAIR if second else ""
    val, verdicts = _log(cfg, "val_averaged" + tail), _log(cfg, "claims_val_averaged" + tail)
    s = _summary(val)
    if not s:
        raise NotFound(f"the change reading has not been scored here (logs/change_story/val_averaged{tail}.json)")
    keep = ("id", "name", "metric", "mean_diff", "verdict", "aoi_ci", "sites_ahead", "n_sites")
    return C.jsonable({
        "classifier": FAMILY, "second": second, "runs": val.get("runs_averaged", 1), "sites": s["sites"], "sites_with_change": s["sites_with_change"], "chance": s["changed_share"],
        "steps": [{"id": k, "name": name, "what": what, "ap": s["steps"][k]["ap"], "right_at_a_quarter": s["steps"][k]["p_at_25"]} for k, name, what in STEPS],
        "rules": _flags(s, "rules"), "maps": _flags(s, "maps"),
        **_read(cfg, tail),
        "apart": _read(cfg, tail + APART),
        "kinds": _kinds(cfg, tail),
        "claims": [{k: r.get(k) for k in keep} for r in _ours((verdicts or {}).get("claims")) or []],
        "note": NOTE,
    })
