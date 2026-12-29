"""Two-date land-cover change for the web app, cached under ``web_cache/change/<key>/``.

Sources:
    dw          Dynamic World labels of both dates (weak labels; includes DW's own date-to-date flicker)
    classifier  the trained classifier on each date's cloud-free optical + SAR (argmax), scored against DW change

Change types and transition counts come from ``change_detection.semantic_change`` (the Stage C definitions), so the
numbers mean the same thing as in the change benchmark. A score is agreement with DW change, never accuracy.
"""
from __future__ import annotations

import datetime
import os
import threading
import time
from typing import Dict, Optional

import numpy as np

from backend.web import cache as C
from backend.web import geotiff as GT
from backend.web import render as R
from backend.web.catalog import BadRequest, Catalog, NotFound, SceneCache, Unavailable, scene_dir
from backend.web.compare import INFERENCE_LOCK, _ckpt_sig, limited_threads, resolve_checkpoint
from backend.web.config import WebConfig
from dashboard import methods as MT

VERSION = 4  # 2 (2026-12-21): GeoTIFFs and the pixel area for the ZIP download; 4 (2026-12-29): the empty
#               frame of an export is not ground (dashboard/methods.py valid_mask)
SOURCES = ("dw", "classifier")
DISCLAIMER = ("Change between two dates' land-cover maps. With the Dynamic World source the maps are weak labels from "
              "a pretrained model; with the classifier source the agreement figures compare against Dynamic World "
              "change, which includes DW's own date-to-date flicker. Neither is ground truth.")


def run_change(cfg: WebConfig, aoi, d1, d2, source: str, classifier_ckpt, catalog: Catalog, scenes: SceneCache,
               backends: MT.Backends, lock: threading.Lock = INFERENCE_LOCK) -> Dict:
    from change_detection import semantic_change as SC
    from utils.visualization import CLASS_NAMES

    item = catalog.resolve(cfg, aoi)
    for d in (d1, d2):
        if not d:
            raise BadRequest("both dates (d1, d2) are required")
        catalog.resolve(cfg, aoi, d)
    if d1 == d2:
        raise BadRequest("pick two different dates")
    if source not in SOURCES:
        raise BadRequest(f"source must be one of {list(SOURCES)}")
    d1, d2 = sorted((d1, d2))
    ckpt = resolve_checkpoint("classifier", classifier_ckpt, cfg) if source == "classifier" else None
    settings = {"aoi": aoi, "split": item["split"], "d1": d1, "d2": d2, "source": source, "classifier_ckpt": ckpt}
    key = C.key_of({"v": VERSION, **settings, "clf_sig": _ckpt_sig(ckpt, cfg)})
    final = os.path.join(C.ensure_dir(cfg.cache_dir, "change"), key)
    man = C.read_json(os.path.join(final, "manifest.json"))
    if man:
        return {**man, "cached": True}

    t0 = time.time()
    sa, sb = scenes.load(cfg, aoi, d1), scenes.load(cfg, aoi, d2)
    if sa.valid.shape != sb.valid.shape:
        raise BadRequest("the two dates are not on the same pixel grid")
    valid = sa.valid & sb.valid
    la, lb = sa.labels, sb.labels
    have_dw = la is not None and lb is not None
    if source == "dw":
        if not have_dw:
            raise NotFound("Dynamic World labels are missing for one of these dates")
        ca, cb = la.astype(np.int64), lb.astype(np.int64)
        mask = valid & SC.labelled_both(la, lb)
        used = "Dynamic World labels"
    else:
        clf, msg = MT._cached_load(backends, "classifier", backends.load_classifier, ckpt, cfg.root)
        if clf is None:
            raise Unavailable(f"the trained classifier is unavailable: {msg}")
        with lock, limited_threads(cfg.threads):
            pa = backends.classify(clf, sa.s1, sa.s2, sa.valid, None)
            pb = backends.classify(clf, sb.s1, sb.s2, sb.valid, None)
        ca, cb = np.asarray(pa).argmax(-1), np.asarray(pb).argmax(-1)
        mask = valid
        used = f"trained classifier ({os.path.splitext(os.path.basename(ckpt or ''))[0]})"

    n = int(mask.sum())
    if n == 0:
        raise NotFound("no pixel is valid (and labelled) on both dates")
    tc = SC.transition_counts(ca, cb, mask)
    typed = SC.label_change(ca, cb)
    off = [(int(i), int(j), int(tc[i, j])) for i in range(len(CLASS_NAMES)) for j in range(len(CLASS_NAMES)) if i != j]
    off.sort(key=lambda t: -t[2])
    agreement: Optional[Dict] = None
    if source == "classifier" and have_dw:
        dw_typed = SC.label_change(la, lb)
        m2 = valid & SC.labelled_both(la, lb)
        agreement = {}
        for t in R.CHANGE_TYPES:
            c = SC.counts(typed[t], dw_typed[t], m2)
            agreement[t] = {**SC.prf(c), "counts": c, "dw_fraction": float(dw_typed[t][m2].mean()) if m2.any() else None}

    with C.ResultDir(final) as tmp:
        C.write_bytes(os.path.join(tmp, "t1.png"), R.class_png(ca, mask))
        C.write_bytes(os.path.join(tmp, "t2.png"), R.class_png(cb, mask))
        C.write_bytes(os.path.join(tmp, "change.png"), R.change_png(ca, cb, mask, typed))
        src = os.path.join(scene_dir(cfg, aoi), f"{aoi}_{d1}_S2.tif")
        tifs = GT.write_change(tmp, src, ca, cb, mask, typed, R.CHANGE_TYPES, {**settings, "maps": used})
        px = GT.pixel_area_m2(src)
        man = {
            "key": key, "version": VERSION,
            "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "settings": settings, "maps": used, "n_pixels": n,
            "classes": list(CLASS_NAMES),
            "fractions": {"t1": [SC.class_fraction(ca, c, mask) for c in range(len(CLASS_NAMES))],
                          "t2": [SC.class_fraction(cb, c, mask) for c in range(len(CLASS_NAMES))]},
            "transitions": (tc / n).tolist(),
            "pixel_area_m2": px, "area_km2": n * px / 1e6 if px else None,
            "changed_fraction": float(((ca != cb) & mask).sum() / n),
            "by_type": {t: float((typed[t] & mask).sum() / n) for t in R.CHANGE_TYPES},
            "top_changes": [{"from": CLASS_NAMES[i], "to": CLASS_NAMES[j], "fraction": c / n} for i, j, c in off[:5] if c],
            "agreement": agreement,
            "images": {"t1": "t1.png", "t2": "t2.png", "change": "change.png"},
            "change_legend": [{"type": t, "label": R.CHANGE_LABELS[t], "color": "#%02x%02x%02x" % R.CHANGE_COLORS[t]}
                              for t in (*R.CHANGE_TYPES, "other")],
            "geotiffs": tifs,
            "elapsed": round(time.time() - t0, 2),
            "disclaimer": DISCLAIMER,
        }
        C.write_json(os.path.join(tmp, "manifest.json"), man)
    return {**C.jsonable(man), "cached": False}
