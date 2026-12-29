"""How far the final fill's gain carries beyond the validation masks, read from saved stats (added 2026-12-20).

Every number and verdict here is copied from a file that ``evaluation/stats.py`` (or ``evaluation/lolo.py``) wrote;
nothing is recomputed. Train + val only: no file of the test split is read.

    val          logs/stageA/stats/stats_winner_s<N>.json            fill vs Gaussian fill, 24 val scenes, 25 % synthetic
    landcover    the same files                                      mIoU of the land-cover map after the fill minus after the
                                                                     Gaussian fill (agreement with Dynamic World)
    real         logs/real_clouds/stats/rc1_pairs_fill.json         the same on 24 real cloudy scenes, vs the nearest clear date
    loro         logs/stageD/stats/stats_loro_fus_region.json (s0),  models trained without the site's region, 115 held-out
                 logs/postP5/stats/stats_loro_fus_s<N>_region.json   scenes of 31 AOIs, region-cluster CI (6 regions)
    sar_missing  logs/postP5/stats/stress_fill_stagea_s<N>.json      fill vs Gaussian fill with the current radar zeroed, AOI CI
                 (evaluation/stress_vs.py on the seed's stress file alone; s0 from logs/stageD/stress_stagea_c01.json,
                 s1/s2 from logs/postP5/stress/stress_stagea_s<N>.json); without that file, seed 0 falls back to the
                 point value in its stress file. logs/stageD/stats/stats_stress_stagea_c01.json: seed 0's drop from radar on
    lolo         logs/postP5/lolo_gap.json                           models trained without the site's landscape type
    frame        logs/frame_check/frame_check_val_{a,b}.json         the same gain per cloud level as scored, and with the empty
                                                                     frame of the exports marked as missing (2026-12-29)

A missing or broken file drops its rows and adds an entry to ``errors`` / ``missing``; the page never fails on it.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

from backend.web.config import WebConfig

WINNER = "r2_d5_w64_early__l1_ssim__refine"  # the final (Stage A) fill
PSNR_CLAIM = "model vs gaussian_fill [psnr]"
MIOU_CLAIM = "downstream model vs gaussian_fill [mIoU]"
SEEDS = (0, 1, 2)
GROUPS = {
    "val": "Validation scenes, synthetic cloud",
    "real": "Real clouds, against the nearest clear date",
    "loro": "A region the model never trained on (LORO)",
    "sar_missing": "Radar missing when filling",
}


def sources(cfg: WebConfig) -> List[str]:
    """Every file this module may read (for the results cache signature)."""
    L = cfg.logs_dir
    out = [os.path.join(L, "stageA", "stats", f"stats_winner_s{s}.json") for s in SEEDS]
    out += [os.path.join(L, "real_clouds", "stats", "rc1_pairs_fill.json"),
            os.path.join(L, "stageD", "stats", "stats_loro_fus_region.json"),
            os.path.join(L, "stageD", "stress_stagea_c01.json"),
            os.path.join(L, "stageD", "stats", "stats_stress_stagea_c01.json"),
            os.path.join(L, "postP5", "lolo_gap.json")]
    out += _frame_files(L)
    out += [os.path.join(L, "postP5", "stats", f"stats_loro_fus_s{s}_region.json") for s in SEEDS[1:]]
    out += [os.path.join(L, "postP5", "stats", f"stress_fill_stagea_s{s}.json") for s in SEEDS]
    out += [os.path.join(L, "postP5", "stress", f"stress_stagea_s{s}.json") for s in SEEDS[1:]]
    return out


def _frame_files(logs_dir: str) -> List[str]:
    return [os.path.join(logs_dir, "frame_check", f"frame_check_val_{part}.json") for part in "ab"]


def _num(x) -> Optional[float]:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _rel(cfg: WebConfig, p: str) -> str:
    return os.path.relpath(p, cfg.root).replace(os.sep, "/")


def _read(cfg: WebConfig, p: str, errors: List[Dict], missing: List[str]) -> Optional[Any]:
    if not os.path.isfile(p):
        missing.append(_rel(cfg, p))
        return None
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        errors.append({"file": _rel(cfg, p), "error": f"{type(exc).__name__}: {exc}"[:300]})
        return None


def claim_row(c: Dict, **extra) -> Dict:
    """One stats.py claim -> a chart row: mean difference, cluster CI and the verdict as written."""
    aoi = c.get("aoi") if isinstance(c.get("aoi"), dict) else {}
    ci = aoi.get("ci") if isinstance(aoi.get("ci"), list) and len(aoi["ci"]) == 2 else None
    return {"value": _num(c.get("mean_diff")), "ci": [_num(ci[0]), _num(ci[1])] if ci else None,
            "verdict": c.get("verdict") if isinstance(c.get("verdict"), str) else None,
            "n_scenes": c.get("n") if isinstance(c.get("n"), int) else None,
            "n_clusters": aoi.get("n_aois") if isinstance(aoi.get("n_aois"), int) else None, **extra}


def _claims(d: Any) -> List[Dict]:
    """stats.py JSON: {input file: [claim, ...]} -> all claims."""
    if not isinstance(d, dict):
        return []
    return [c for v in d.values() if isinstance(v, list) for c in v if isinstance(c, dict)]


def _find(claims: List[Dict], name: str) -> Optional[Dict]:
    return next((c for c in claims if c.get("name") == name), None)


def frame_levels(cfg: WebConfig, errors: List[Dict], missing: List[str]) -> Dict[str, List[Dict]]:
    """Cloud level -> one entry per seed of the final fill: its gain as scored and with the exports' empty frame marked
    as missing data (evaluation/frame_check.py; docs/experiments.md section N)."""
    def gain(r: Any) -> Optional[Dict]:
        if not isinstance(r, dict) or _num(r.get("gain")) is None:
            return None
        ci = r.get("aoi_ci95")
        return {"value": _num(r["gain"]), "ci": [_num(x) for x in ci] if isinstance(ci, list) and len(ci) == 2 else None,
                "verdict": r.get("verdict") if isinstance(r.get("verdict"), str) else None}

    out: Dict[str, List[Dict]] = {}
    for p in _frame_files(cfg.logs_dir):
        d = _read(cfg, p, errors, missing)
        runs = d.get("runs") if isinstance(d, dict) else None
        for s in SEEDS:
            summary = ((runs or {}).get(f"{WINNER}_s{s}") or {}).get("summary") or {}
            for lv, r in summary.items():
                scored, without = gain((r or {}).get("as_scored")), gain((r or {}).get("no_data"))
                if scored and without:
                    out.setdefault(lv, []).append({"seed": s, "as_scored": scored, "no_data": without, "source": _rel(cfg, p)})
    return out


def collect(cfg: WebConfig) -> Dict:
    L = cfg.logs_dir
    rows: List[Dict] = []
    landcover: List[Dict] = []
    errors: List[Dict] = []
    missing: List[str] = []

    def add(group: str, seed: int, c: Optional[Dict], src: str, cluster: str) -> None:
        if c is not None:
            rows.append(claim_row(c, group=group, seed=seed, cluster=cluster, source=_rel(cfg, src)))

    for s in SEEDS:
        p = os.path.join(L, "stageA", "stats", f"stats_winner_s{s}.json")
        claims = _claims(_read(cfg, p, errors, missing))
        add("val", s, _find(claims, PSNR_CLAIM), p, "aoi")
        c = _find(claims, MIOU_CLAIM)
        if c is not None:
            landcover.append(claim_row(c, seed=s, source=_rel(cfg, p)))

    p = os.path.join(L, "real_clouds", "stats", "rc1_pairs_fill.json")
    d = _read(cfg, p, errors, missing)
    if isinstance(d, dict):
        for s in SEEDS:
            key = next((k for k in d if f"{WINNER}_s{s}_val" in k), None)
            add("real", s, _find(d.get(key) or [], PSNR_CLAIM) if key else None, p, "aoi")

    for s in SEEDS:
        p = (os.path.join(L, "stageD", "stats", "stats_loro_fus_region.json") if s == 0
             else os.path.join(L, "postP5", "stats", f"stats_loro_fus_s{s}_region.json"))
        add("loro", s, _find(_claims(_read(cfg, p, errors, missing)), PSNR_CLAIM), p, "region")

    # radar missing: per seed, the fill vs the Gaussian fill from stress_vs.py on that seed's stress file alone; the
    # seed must be the final fill's (checked in the stress file the stats name). Seed 0 also carries the fill's drop.
    for s in SEEDS:
        pf = os.path.join(L, "postP5", "stats", f"stress_fill_stagea_s{s}.json")
        row = None
        if os.path.isfile(pf):
            d = _read(cfg, pf, errors, missing)
            c = next((c for c in (d or {}).get("claims", []) if isinstance(c, dict)
                      and str(c.get("name", "")).endswith(" fill vs Gaussian fill @ sar_missing_current [psnr]")),
                     None) if isinstance(d, dict) else None
            src = (d.get("files") or [None])[0] if isinstance(d, dict) else None
            st = _read(cfg, os.path.join(cfg.root, src), errors, missing) if isinstance(src, str) else None
            ck = str((st or {}).get("fusion_ckpt", "")).replace("\\", "/") if isinstance(st, dict) else ""
            if c is not None and ck.endswith(f"{WINNER}_s{s}.pt"):
                row = claim_row(c, group="sar_missing", seed=s, cluster="aoi", source=_rel(cfg, pf))
            elif c is not None:
                errors.append({"file": _rel(cfg, pf), "error": f"its stress file is not the final fill's seed {s}"})
        if row is None and s == 0:  # the point value in the Stage D stress file, no interval
            p = os.path.join(L, "stageD", "stress_stagea_c01.json")
            st = _read(cfg, p, errors, missing)
            lv = ((st or {}).get("levels") or {}).get("sar_missing_current") if isinstance(st, dict) else None
            if isinstance(lv, dict):
                gain = (lv.get("fusion_gain_model_vs_gaussian") or {}).get("psnr")
                row = {"group": "sar_missing", "seed": 0, "value": _num(gain), "ci": None, "verdict": None,
                       "n_scenes": lv.get("n_scenes"), "n_clusters": lv.get("n_aois"), "cluster": None,
                       "source": _rel(cfg, p)}
        if row is None:
            continue
        if s == 0:
            ps = os.path.join(L, "stageD", "stats", "stats_stress_stagea_c01.json")
            drop = _find(_claims(_read(cfg, ps, errors, missing)), "sar_missing_current vs baseline @ fusion fill [psnr]")
            if drop is not None:
                row["drop"] = claim_row(drop, source=_rel(cfg, ps))
        rows.append(row)

    lolo = None
    p = os.path.join(L, "postP5", "lolo_gap.json")
    g = _read(cfg, p, errors, missing)
    if isinstance(g, dict) and isinstance(g.get("primary"), list):
        names = {"loro_minus_lolo": "LORO model vs LOLO model", "full_minus_lolo": "full model vs LOLO model",
                 "full_minus_loro": "full model vs LORO model"}
        lolo = {"source": _rel(cfg, p), "seed_counts": (g.get("seed_counts") or [None])[0],
                "n_scenes": g.get("n_scenes")}
        for k, prefix in names.items():
            c = next((c for c in g["primary"] if isinstance(c, dict) and str(c.get("name", "")).startswith(prefix)), None)
            lolo[k] = claim_row(c) if c else None

    return {"rows": rows, "groups": GROUPS, "lolo": lolo, "landcover": landcover,
            "frame": frame_levels(cfg, errors, missing), "errors": errors, "missing": missing,
            "metric": "PSNR gain of the fusion fill over the Gaussian fill, dB, on the hidden pixels",
            "note": ("Verdicts are copied from the stats files (evaluation/stats.py: cluster bootstrap, Holm, the 0.1 dB "
                     "minimum difference). Train and validation sites only; the test split is not read.")}
