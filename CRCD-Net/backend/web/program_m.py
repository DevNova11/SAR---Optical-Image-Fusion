"""Program M on the Evaluation page: the post-hoc search for a better fill recipe (added 2026-12-21).

Every number and verdict is copied from a file that the program's own tools wrote; nothing is recomputed. Train + val
only: no file of the test split is read.

    decision   logs/postP5/m_decision.json                         evaluation/m_decide.py: each candidate's val PSNR
                                                                    against the same-seed Stage A model (AOI CI, verdict),
                                                                    whether it qualifies under the 20 Dec rule, the winner
    val s2     logs/postP5/stats/stats_<cand>_s2_vs_base.json         stats.py --vs for a seed run after the decision
                                                                    (v2 seed 2, descriptive only; marked "after")
    land       logs/postP5/stats/stats_<cand>_s<N>_vs_base_landcover.json  stats.py --vs --downstream: land cover
                                                                    (classifier mIoU on each fill), Dynamic World agreement
    real       logs/postP5/stats/rcm_pairs_<cand>_s<N>_vs_base.json   stats.py --vs on the 24 real cloudy val pairs
    radar      logs/postP5/stats/stress_vs_<cand>_s<N>_base.json      stress_vs.py: candidate vs Stage A, current radar zeroed
    loro       logs/postP5/stats/loro_vs_v2_s<N>.json                 loro_vs.py: the winner's LORO folds vs the Stage A
                                                                    recipe's 3 LORO seeds, and the keep rule

The keep decision (written 2026-12-21 17:45, before any LORO v2 result): the mean of the LORO seeds' candidate −
baseline differences, kept if ≥ −0.10 dB; with one seed in, the reading is interim. A missing or broken file drops its
cells and adds an entry to ``errors`` / ``missing``; the page never fails on it.
"""
from __future__ import annotations

import json
import math
import os
from typing import Any, Dict, List, Optional

from backend.web.config import WebConfig

CANDIDATES = {  # recipe in plain words and its settings, from docs/experiments.md section M
    "m1_long3k": ("Trained twice as long", "3000 iterations"),
    "m3_long3k_sardrop": ("Trained twice as long, radar sometimes hidden", "3000 iterations, radar dropout 0.2"),
    "m2_sardrop": ("Radar sometimes hidden", "1500 iterations, radar dropout 0.2"),
}
SEEDS = (0, 1, 2)  # 0 and 1 decided; 2 was added after the decision (descriptive only)
DECISION_SEEDS = (0, 1)
LORO_SEEDS = (0, 1)  # the keep rule's two seeds, and only these
LORO_LATER = (2,)  # trained after the decision: shown, never part of the mean or the rule
MID = 0.10  # dB, the keep rule's tolerance (evaluation/loro_vs.py MID_RULE)


def _post(cfg: WebConfig) -> str:
    return os.path.join(cfg.logs_dir, "postP5")


def sources(cfg: WebConfig) -> List[str]:
    """Every file this module may read (for the results cache signature)."""
    P = _post(cfg)
    out = [os.path.join(P, "m_decision.json")]
    for c in CANDIDATES:
        for s in SEEDS:
            out += [os.path.join(P, "stats", f"stats_{c}_s{s}_vs_base.json")] if s not in DECISION_SEEDS else []
            out += [os.path.join(P, "stats", f"stats_{c}_s{s}_vs_base_landcover.json"),
                    os.path.join(P, "stats", f"rcm_pairs_{c}_s{s}_vs_base.json"),
                    os.path.join(P, "stats", f"stress_vs_{c}_s{s}_base.json")]
    out += [os.path.join(P, "stats", f"loro_vs_v2_s{s}.json") for s in LORO_SEEDS + LORO_LATER]
    return out


def _num(x) -> Optional[float]:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _rel(cfg: WebConfig, p: str) -> str:
    return os.path.relpath(p, cfg.root).replace(os.sep, "/")


def _read(cfg: WebConfig, p: str, errors: List[Dict], missing: Optional[List[str]]) -> Optional[Any]:
    """``missing=None``: an absent file is expected (not run yet, or not for this candidate) and is not reported."""
    if not os.path.isfile(p):
        if missing is not None:
            missing.append(_rel(cfg, p))
        return None
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        errors.append({"file": _rel(cfg, p), "error": f"{type(exc).__name__}: {exc}"[:200]})
        return None


def _cell(c: Optional[Dict], source: str) -> Optional[Dict]:
    """One stats claim -> {value, ci, verdict, source}."""
    if not isinstance(c, dict):
        return None
    aoi = c.get("aoi") if isinstance(c.get("aoi"), dict) else {}
    ci = aoi.get("ci") if isinstance(aoi.get("ci"), list) and len(aoi["ci"]) == 2 else None
    return {"value": _num(c.get("mean_diff")), "ci": [_num(ci[0]), _num(ci[1])] if ci else None,
            "verdict": c.get("verdict") if isinstance(c.get("verdict"), str) else None, "source": source}


def _pair_psnr(cfg: WebConfig, p: str, errors: List[Dict]) -> Optional[Dict]:
    """The PSNR claim of a ``stats.py --vs`` file (its "pair" list), as a cell; None when absent."""
    d = _read(cfg, p, errors, None)
    pair = d.get("pair") if isinstance(d, dict) else None
    cl = next((x for x in pair or [] if isinstance(x, dict) and str(x.get("name", "")).endswith("[psnr]")), None)
    return _cell(cl, _rel(cfg, p))


def _regions(d: Dict, pooled: float) -> Dict:
    """The file's descriptive region fields (loro_vs.py by_region / drop_one, added 2026-12-27), copied: how many
    held-out regions the candidate leads, and the region whose removal moves the pooled difference most."""
    rows = d.get("by_region") if isinstance(d.get("by_region"), list) else []
    drop = [x for x in (d.get("drop_one") if isinstance(d.get("drop_one"), list) else [])
            if isinstance(x, dict) and isinstance(x.get("region"), str)
            and _num(x.get("cand_minus_base")) is not None and math.isfinite(x["cand_minus_base"])]
    ahead = d.get("n_regions_ahead")
    if not rows or not isinstance(ahead, int) or isinstance(ahead, bool):
        return {}
    top = max(drop, key=lambda x: abs(x["cand_minus_base"] - pooled)) if drop else None
    return {"n_regions": len(rows), "regions_ahead": ahead,
            "without_top": {"region": top["region"], "value": float(top["cand_minus_base"])} if top else None}


def _loro_seed(cfg: WebConfig, s: int, errors: List[Dict]) -> Optional[Dict]:
    """One LORO seed of the winner, from its loro_vs.py file; None when the file is absent or has no such claim."""
    pl = os.path.join(_post(cfg), "stats", f"loro_vs_v2_s{s}.json")
    d = _read(cfg, pl, errors, None)
    if not isinstance(d, dict):
        return None
    claims = d.get("claims") if isinstance(d.get("claims"), list) else []
    vs = next((x for x in claims if isinstance(x, dict) and " vs baseline recipe " in str(x.get("name", ""))), None)
    gain = next((x for x in claims if isinstance(x, dict) and str(x.get("name", "")).startswith(f"{d.get('label')} vs Gaussian")), None)
    cell = _cell(vs, _rel(cfg, pl))
    if cell is None or cell["value"] is None:
        errors.append({"file": _rel(cfg, pl), "error": "no candidate-vs-baseline claim"})
        return None
    g = _cell(gain, _rel(cfg, pl))
    nb = d.get("n_baseline_seeds")
    return {"seed": s, **cell, "gain_vs_gaussian": g["value"] if g else None,
            "n_scenes": d.get("n_scenes") if isinstance(d.get("n_scenes"), int) else None,
            "n_baseline_seeds": nb if isinstance(nb, int) and not isinstance(nb, bool) else None,
            **_regions(d, cell["value"])}


def collect(cfg: WebConfig) -> Optional[Dict]:
    """The program M block, or None when the decision file does not exist yet."""
    P = _post(cfg)
    errors: List[Dict] = []
    missing: List[str] = []
    pd = os.path.join(P, "m_decision.json")
    dec = _read(cfg, pd, errors, None)
    if not isinstance(dec, dict) or not isinstance(dec.get("candidates"), list):
        if dec is not None:
            errors.append({"file": _rel(cfg, pd), "error": "no candidates list"})
        return None if not errors else {"candidates": [], "loro": None, "winner": None, "errors": errors,
                                        "missing": missing, "source": _rel(cfg, pd)}
    winner = dec.get("winner") if isinstance(dec.get("winner"), str) else None
    cands = []
    for c in dec["candidates"]:
        if not isinstance(c, dict) or not isinstance(c.get("candidate"), str):
            continue
        cid = c["candidate"]
        name, detail = CANDIDATES.get(cid, (cid, c.get("flags") or ""))
        row = {"id": cid, "recipe": name, "detail": detail, "flags": c.get("flags"),
               "qualifies": bool(c.get("qualifies")), "reasons": [str(r) for r in c.get("reasons") or []],
               "winner": cid == winner, "val": [], "real": [], "radar": [], "landcover": []}
        seeds = c.get("seeds") if isinstance(c.get("seeds"), dict) else {}
        for s in SEEDS:
            after = s not in DECISION_SEEDS
            tag = {"after": True} if after else {}
            v = seeds.get(str(s))
            if isinstance(v, dict) and not after:
                ci = v.get("psnr_ci") if isinstance(v.get("psnr_ci"), list) and len(v["psnr_ci"]) == 2 else None
                row["val"].append({"seed": s, "value": _num(v.get("psnr_diff")),
                                   "ci": [_num(ci[0]), _num(ci[1])] if ci else None,
                                   "verdict": v.get("psnr_verdict") if isinstance(v.get("psnr_verdict"), str) else None,
                                   "source": _rel(cfg, pd)})
            elif after:
                cell = _pair_psnr(cfg, os.path.join(P, "stats", f"stats_{cid}_s{s}_vs_base.json"), errors)
                if cell:
                    row["val"].append({"seed": s, **cell, **tag})
            cell = _pair_psnr(cfg, os.path.join(P, "stats", f"rcm_pairs_{cid}_s{s}_vs_base.json"), errors)
            if cell:
                row["real"].append({"seed": s, **cell, **tag})
            pl = os.path.join(P, "stats", f"stats_{cid}_s{s}_vs_base_landcover.json")
            d = _read(cfg, pl, errors, None)
            ds = d.get("downstream") if isinstance(d, dict) else None
            cl = next((x for x in ds or [] if isinstance(x, dict) and str(x.get("name", "")).endswith("[mIoU]")), None)
            cell = _cell(cl, _rel(cfg, pl))
            if cell:
                row["landcover"].append({"seed": s, **cell, **tag})
            ps = os.path.join(P, "stats", f"stress_vs_{cid}_s{s}_base.json")
            d = _read(cfg, ps, errors, None)
            if isinstance(d, dict) and d.get("a") and d.get("b"):
                name = f"{d['a']} fill vs {d['b']} fill @ sar_missing_current [psnr]"
                cl = next((x for x in d.get("claims") or [] if isinstance(x, dict) and x.get("name") == name), None)
                cell = _cell(cl, _rel(cfg, ps))
                if cell:
                    row["radar"].append({"seed": s, **cell, **tag})
        cands.append(row)

    loro = None
    if winner:
        seeds_in = [x for x in (_loro_seed(cfg, s, errors) for s in LORO_SEEDS) if x]
        mean = sum(x["value"] for x in seeds_in) / len(seeds_in) if seeds_in else None
        status = "pending" if not seeds_in else "decided" if len(seeds_in) == len(LORO_SEEDS) else "interim"
        later = [{**x, "after": True} for x in (_loro_seed(cfg, s, errors) for s in LORO_LATER) if x]
        loro = {"seeds": seeds_in, "later": later, "mean": mean, "status": status, "mid": MID,
                "kept": (mean >= -MID) if mean is not None and status == "decided" else None,
                "rule": (f"kept as the web app's default fill if the mean over the {len(LORO_SEEDS)} LORO seeds of "
                         f"candidate − Stage A recipe is ≥ −{MID:.2f} dB (rule fixed 2026-12-20, seed mean fixed "
                         "2026-12-21 before any LORO result)")}
    return {"candidates": cands, "winner": winner, "rule": dec.get("rule"), "loro": loro, "source": _rel(cfg, pd),
            "errors": errors, "missing": missing,
            "note": ("Post hoc, after the one test run: chosen on validation and checked on LORO folds of train + val; "
                     "no candidate was scored on the test split. PSNR on the hidden pixels, candidate minus the "
                     "same-seed Stage A model, with the site-level (AOI) 95% interval; LORO uses the region interval.")}
