"""The August "Research Evaluation & Ablation Suite" (``evaluation/benchmark_suite.py``,
``dashboard/pages/3_Research_Ablation_Suite.py``) for the web app, cached under ``web_cache/ablation/<key>/``.

It builds on a provenance run that is already cached (the Provenance page's run for the same dates) and on the
2-date baseline (``backend/web/baseline.py``) for the first and last of those dates, then adds the cheap stages:

  1  optical only       the two dates' optical bands differenced, Otsu threshold
  2  radar only         the two dates' radar bands differenced, Otsu threshold
  3  50/50 blend        the baseline (August's Baselines A and B: one change map, B adds a direction label)
  4  reliability blend  ``fuse_reliability_aware`` per date, differenced, Otsu threshold
  5  + classes          the rule-based classifier at both dates; a pixel counts if its class differs
  6  + persistence      the provenance run's persistence levels over all its dates
  7  full system        the provenance run's changed pixels, hotspots and confidence

Three changes from August, all so the stages can be read side by side: stages 1 and 2 use Otsu's threshold (August
flagged the top 15% of differences, so both always read 15%); stages 1, 2 and 4 now report a changed share (August
gave none for stage 4); and every share counts only pixels valid at the dates involved. August's prose verdicts
("filters out X% of anomalies") are left out: nothing here was checked against a reference, so the table shows how
much each stage flags, not which stage is right.
"""
from __future__ import annotations

import datetime
import os
import threading
import time
from typing import Dict, Optional

import numpy as np

from backend.web import baseline as BL
from backend.web import cache as C
from backend.web import provenance as PROV
from backend.web.catalog import Catalog, NotFound, SceneCache
from backend.web.compare import INFERENCE_LOCK, limited_threads
from backend.web.config import WebConfig

VERSION = 4  # 4 (2026-12-29): wording; the empty frame of an export is not ground
PIXEL_KM2 = 1e-4  # one 10 m pixel
DISCLAIMER = ("Each stage adds one piece, and the table shows how much of the site that stage flags. None of these maps "
              "was checked against a reference, so a smaller or larger share is not better or worse; the classifier, "
              "persistence, evidence and priority steps are hand-set rules that were never evaluated.")


def _share(mask: np.ndarray, valid: np.ndarray) -> Dict:
    n = int(valid.sum())
    px = int((mask & valid).sum())
    return {"changed_pixels": px, "changed_fraction": px / n if n else None, "changed_area_km2": px * PIXEL_KM2,
            "valid_pixels": n}


def _level(shares, *ids) -> Optional[float]:
    vals = [s["fraction"] for s in shares or [] if s.get("id") in ids]
    return float(sum(vals)) if vals else None


def run_ablation(cfg: WebConfig, aoi, raw_dates, catalog: Catalog, scenes: SceneCache,
                 lock: threading.Lock = INFERENCE_LOCK) -> Dict:
    from change_detection import compare
    from fusion.reliability_fusion import fuse_reliability_aware
    from semantics.land_cover_classifier import LandCoverClassifier

    # the guard (test AOIs refused) and date parsing happen in run_provenance; peek: never start the slow engine here
    try:
        prov = PROV.run_provenance(cfg, aoi, raw_dates, catalog, scenes, peek=True)
    except NotFound:
        raise NotFound("run the screening for these dates first: the ablation builds on it") from None
    dates = list(prov["settings"]["dates"])
    d1, d2 = dates[0], dates[-1]
    base = BL.run_baseline(cfg, aoi, d1, d2, catalog, scenes, lock=lock)
    settings = {"aoi": aoi, "split": prov["settings"]["split"], "dates": dates}
    key = C.key_of({"v": VERSION, "kind": "ablation", "prov": prov["key"], "base": base["key"]})
    final = os.path.join(C.ensure_dir(cfg.cache_dir, "ablation"), key)
    man = C.read_json(os.path.join(final, "manifest.json"))
    if man:
        return {**man, "cached": True}

    t0 = time.time()
    sa, sb = scenes.load(cfg, aoi, d1), scenes.load(cfg, aoi, d2)
    valid = sa.valid & sb.valid
    (s1a, s2a), (s1b, s2b) = BL._filled(sa), BL._filled(sb)
    md = {"aoi": aoi, "date1": d1, "date2": d2, "pixel_size": 10.0}
    timing = {}
    with lock, limited_threads(cfg.threads):
        t = time.time()
        opt = np.asarray(compare(s2a, s2b, metadata=md).change_map, bool)
        timing["optical"] = time.time() - t
        t = time.time()
        sar = np.asarray(compare(s1a, s1b, metadata=md).change_map, bool)
        timing["sar"] = time.time() - t
        t = time.time()
        fa, wa, _, rel_a = fuse_reliability_aware(s1a, s2a)
        fb, _, _, _ = fuse_reliability_aware(s1b, s2b)
        rel = np.asarray(compare(np.asarray(fa, np.float32), np.asarray(fb, np.float32), metadata=md).change_map, bool)
        timing["reliability"] = time.time() - t
        t = time.time()
        clf = LandCoverClassifier()
        ca = np.asarray(clf.predict(s1a, s2a).class_map)
        cb = np.asarray(clf.predict(s1b, s2b).class_map)
        timing["semantic"] = time.time() - t
    w_sar = float(np.mean(np.asarray(wa)[valid])) if valid.any() else None

    bs = base["stats"]
    shares = prov.get("map_shares") or {}
    pri = prov.get("priority_summary") or {}
    conf = prov.get("confidence_breakdown") or {}
    stages = [
        {"stage": 1, "id": "optical", "name": "Optical only", "dates": 2,
         "what": "The two dates' optical bands (B2, B3, B4, B8) differenced; Otsu's threshold.",
         **_share(opt, valid), "seconds": round(timing["optical"], 2), "extra": []},
        {"stage": 2, "id": "sar", "name": "Radar only", "dates": 2,
         "what": "The two dates' radar bands (VV, VH) differenced; Otsu's threshold.",
         **_share(sar, valid), "seconds": round(timing["sar"], 2), "extra": []},
        {"stage": 3, "id": "blend", "name": "Radar and optical, blended 50/50", "dates": 2,
         "what": "The Change page's 2-date baseline: fixed 50/50 blend per date, differenced; Otsu's threshold.",
         "changed_pixels": bs["changed_pixels"], "changed_fraction": bs["changed_fraction"],
         "changed_area_km2": bs["changed_area_km2"], "valid_pixels": bs["valid_pixels"],
         "seconds": base.get("elapsed"),
         "extra": [{"label": "Direction (rule of thumb)", "value": base["direction"].get("label")}]},
        {"stage": 4, "id": "reliability", "name": "Reliability‑weighted blend", "dates": 2,
         "what": "Hand-built per-pixel weights favour radar where optical looks unreliable; differenced, Otsu's threshold.",
         **_share(rel, valid), "seconds": round(timing["reliability"], 2),
         "extra": [{"label": f"Mean radar weight, {d1}", "value": w_sar},
                   {"label": "Modality balance (entropy)", "value": (rel_a or {}).get("modality_balance_entropy")}]},
        {"stage": 5, "id": "semantic", "name": "Plus land‑cover classes", "dates": 2,
         "what": "The rule-based classifier (hand-set NDVI and radar thresholds) at both dates; a pixel counts when its class differs.",
         **_share(ca != cb, valid), "seconds": round(timing["semantic"], 2), "extra": []},
        {"stage": 6, "id": "persistence", "name": "Plus persistence over all dates", "dates": len(dates),
         "what": "Of the pixels whose class moved at any date, how many the persistence rule calls lasting.",
         "changed_pixels": None, "changed_fraction": _level(shares.get("persistence"), "Persistent", "Confirmed"),
         "changed_area_km2": None, "valid_pixels": None, "seconds": None,
         "extra": [{"label": "Moved at some date", "value": prov.get("moved_fraction"), "kind": "pct"},
                   {"label": "Called temporary", "value": _level(shares.get("persistence"), "Temporary"), "kind": "pct"},
                   {"label": "Confirmed", "value": _level(shares.get("persistence"), "Confirmed"), "kind": "pct"}]},
        {"stage": 7, "id": "full", "name": "Full rule‑based system", "dates": len(dates),
         "what": "Persistence plus sensor evidence, confidence and priority, grouped into ranked hotspots.",
         "changed_pixels": None, "changed_fraction": prov.get("changed_fraction"), "changed_area_km2": None,
         "valid_pixels": None, "seconds": prov.get("elapsed"),
         "extra": [{"label": "Hotspots", "value": prov.get("hotspots_total")},
                   {"label": "Critical or high priority",
                    "value": (pri.get("critical_hotspots") or 0) + (pri.get("high_hotspots") or 0) if pri else None},
                   {"label": "Mean confidence score, 0 to 1 (rule-based, not a probability)", "value": conf.get("mean_composite_confidence")}]},
    ]
    with C.ResultDir(final) as tmp:
        man = {
            "key": key, "version": VERSION,
            "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "settings": settings, "pair": [d1, d2],
            "provenance_key": prov["key"], "baseline_key": base["key"],
            "stages": stages,
            "elapsed": round(time.time() - t0, 2),
            "disclaimer": DISCLAIMER,
        }
        C.write_json(os.path.join(tmp, "manifest.json"), man)
    return {**C.jsonable(man), "cached": False}
