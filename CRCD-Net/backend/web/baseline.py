"""The August dashboard's 2-date baseline (``dashboard/pages/2_Baseline_2Date_Analysis.py``) for the web app, cached
under ``web_cache/baseline/<key>/``.

Same functions as the August page: ``fusion.baseline.fuse`` blends each date's radar and optical (weighted 0.5 / 0.5)
and ``change_detection.compare`` differences the two blends (min-max normalised mean absolute difference, Otsu
threshold, morphological clean-up), with its heuristic direction label. One change from August: pixels outside the
valid mask are filled with each band's median before fusing (so -9999 nodata cannot dominate the min-max scaling) and
are never counted as change.

It detects any change in brightness, not land-cover change, and was never checked against a reference.
"""
from __future__ import annotations

import datetime
import io
import os
import threading
import time
from typing import Dict

import numpy as np

from backend.web import cache as C
from backend.web import render as R
from backend.web.catalog import BadRequest, Catalog, SceneCache, source_mtime
from backend.web.compare import INFERENCE_LOCK, limited_threads
from backend.web.config import WebConfig

VERSION = 3  # 3 (2026-12-29): the empty frame of an export is not ground (dashboard/methods.py valid_mask)
CHANGED = (255, 55, 95)
DISCLAIMER = ("Baseline from the August dashboard: each date's radar and optical are blended 50/50, the two blends are "
              "differenced pixel by pixel, and Otsu's threshold splits changed from unchanged. It finds any change in "
              "brightness (season, moisture, haze), not land-cover change, and was never checked against a reference. "
              "It is here to compare with the land-cover change maps.")


def _filled(scene):
    """S1 and S2 with invalid pixels set to each band's median over the valid pixels."""
    s1, s2 = scene.s1.astype(np.float32).copy(), scene.s2.astype(np.float32).copy()
    v = scene.valid
    for arr in (s1, s2):
        for k in range(arr.shape[-1]):
            band = arr[..., k]
            band[~v] = float(np.median(band[v])) if v.any() else 0.0
    return s1, s2


def _rgb(fused: np.ndarray, valid: np.ndarray) -> np.ndarray:
    """A blend's red, green, blue (bands B4, B3, B2 of the fused stack), stretched 2-98% over the valid pixels."""
    rgb = fused[..., [2, 1, 0]].astype(np.float64)
    if valid.any():
        lo, hi = np.percentile(rgb[valid], 2), np.percentile(rgb[valid], 98)
        rgb = np.clip((rgb - lo) / max(hi - lo, 1e-6), 0, 1)
    rgb[~valid] = 0
    return rgb


def _change_png(change: np.ndarray, valid: np.ndarray) -> bytes:
    from PIL import Image

    h, w = change.shape
    rgb = np.zeros((h, w, 3), np.uint8)
    alpha = np.zeros((h, w), np.uint8)
    stable = valid & ~change
    rgb[stable], alpha[stable] = (128, 128, 140), 70
    hit = valid & change
    rgb[hit], alpha[hit] = CHANGED, 255
    buf = io.BytesIO()
    Image.fromarray(np.dstack([rgb, alpha])).save(buf, format="PNG", compress_level=6)
    return buf.getvalue()


def run_baseline(cfg: WebConfig, aoi, d1, d2, catalog: Catalog, scenes: SceneCache,
                 lock: threading.Lock = INFERENCE_LOCK) -> Dict:
    from change_detection import compare
    from fusion.baseline import fuse

    item = catalog.resolve(cfg, aoi)  # the guard: test AOIs are refused here
    for d in (d1, d2):
        if not d:
            raise BadRequest("both dates (d1, d2) are required")
        catalog.resolve(cfg, aoi, d)
    if d1 == d2:
        raise BadRequest("pick two different dates")
    d1, d2 = sorted((d1, d2))
    settings = {"aoi": aoi, "split": item["split"], "d1": d1, "d2": d2}
    sig = [source_mtime(cfg, aoi, d, kinds=("S1", "S2")) for d in (d1, d2)]
    key = C.key_of({"v": VERSION, "kind": "baseline", **settings, "src": sig})
    final = os.path.join(C.ensure_dir(cfg.cache_dir, "baseline"), key)
    man = C.read_json(os.path.join(final, "manifest.json"))
    if man:
        return {**man, "cached": True}

    t0 = time.time()
    sa, sb = scenes.load(cfg, aoi, d1), scenes.load(cfg, aoi, d2)
    if sa.valid.shape != sb.valid.shape:
        raise BadRequest("the two dates are not on the same pixel grid")
    valid = sa.valid & sb.valid
    with lock, limited_threads(cfg.threads):
        f1 = fuse(*_filled(sa), data_layout="HWC")
        f2 = fuse(*_filled(sb), data_layout="HWC")
        res = compare(f1, f2, metadata={"aoi": aoi, "date1": d1, "date2": d2, "pixel_size": 10.0},
                      config={"enable_direction_heuristics": True})
    change = np.asarray(res.change_map, bool) & valid
    n = int(valid.sum())
    changed = int(change.sum())
    st = res.statistics or {}
    direction = res.metadata.get("direction_heuristics") or {}
    with C.ResultDir(final) as tmp:
        C.write_bytes(os.path.join(tmp, "fused_1.png"), R.to_png(_rgb(f1, sa.valid), sa.valid))
        C.write_bytes(os.path.join(tmp, "fused_2.png"), R.to_png(_rgb(f2, sb.valid), sb.valid))
        C.write_bytes(os.path.join(tmp, "change.png"), _change_png(change, valid))
        man = {
            "key": key, "version": VERSION,
            "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "settings": settings,
            "stats": {
                "valid_pixels": n,
                "changed_pixels": changed,
                "changed_fraction": changed / n if n else None,
                "changed_area_km2": changed * 100.0 / 1e6,
                "regions": st.get("num_change_regions"),
                "largest_region_pixels": st.get("largest_region_pixels"),
                "threshold": res.metadata.get("threshold_used"),
                "threshold_method": res.metadata.get("threshold_method"),
            },
            "direction": {"label": direction.get("label"), "note": direction.get("note")},
            "images": {"fused_1": "fused_1.png", "fused_2": "fused_2.png", "change": "change.png"},
            "change_color": "#%02x%02x%02x" % CHANGED,
            "elapsed": round(time.time() - t0, 2),
            "disclaimer": DISCLAIMER,
        }
        C.write_json(os.path.join(tmp, "manifest.json"), man)
    return {**C.jsonable(man), "cached": False}
