"""GeoTIFF outputs of one comparison, for use in a GIS (added 2026-12-21).

Each finished method gets its filled optical image (same bands, units, grid and CRS as the scene's S2 GeoTIFF; the
visible pixels are the original values, only the hidden ones are filled) and its land-cover map; the comparison gets
the mask of hidden pixels. They are written next to the PNGs in the result folder and go into the ZIP download.

    <method>_filled.tif     float32, the source's band count; nodata −9999 outside the valid pixels
    <method>_landcover.tif  uint8 class index (0..4, CLASS_NAMES order), 255 = no data
    <method>_landcover_sure.tif  uint8, hidden pixels only: how likely Dynamic World agrees with that class, in percent
                            (semantics/sureness.py); 255 elsewhere. Only for the methods whose numbers held on the validation sites
    hidden_mask.tif         uint8: 1 = hidden by the cloud and filled, 0 = visible, 255 = no data

Nothing here changes a score: the arrays are the ones the scores were computed from.
"""
from __future__ import annotations

import os
import re
from typing import Dict, Iterable, List, Optional

import numpy as np

TIF_RE = re.compile(r"^[a-z0-9_]{1,64}\.tif$")
NODATA_F = -9999.0
NODATA_U8 = 255


def _profile(src_path: str):
    import rasterio

    with rasterio.open(src_path) as src:
        p = src.profile.copy()
        desc = list(src.descriptions)
    for k in ("blockxsize", "blockysize", "tiled", "interleave", "photometric"):
        p.pop(k, None)
    return p, desc


def _write(path: str, arr: np.ndarray, profile: Dict, dtype: str, nodata, descriptions=None, tags=None) -> None:
    import rasterio

    a = arr if arr.ndim == 3 else arr[..., None]
    p = {**profile, "driver": "GTiff", "dtype": dtype, "count": int(a.shape[2]), "nodata": nodata,
         "height": int(a.shape[0]), "width": int(a.shape[1]), "compress": "deflate",
         "predictor": 3 if dtype == "float32" else 2}
    with rasterio.open(path, "w", **p) as dst:
        dst.write(np.moveaxis(a, -1, 0).astype(dtype))
        for i, d in enumerate(descriptions or []):
            if d:
                dst.set_band_description(i + 1, d)
        if tags:
            dst.update_tags(**{k: str(v) for k, v in tags.items()})


def write_outputs(out_dir: str, src_s2: Optional[str], results: Dict[str, Dict], methods: Iterable[str],
                  hide: np.ndarray, valid: np.ndarray, settings: Optional[Dict] = None) -> List[str]:
    """Write the GeoTIFFs; returns the file names written. No source GeoTIFF (or no rasterio) -> nothing, no error."""
    if not src_s2 or not os.path.exists(src_s2):
        return []
    try:
        profile, desc = _profile(src_s2)
    except Exception:
        return []
    from utils.visualization import CLASS_NAMES

    valid = np.asarray(valid, bool)
    if profile.get("height") != valid.shape[0] or profile.get("width") != valid.shape[1]:
        return []  # the arrays are not on the source grid: never write a misplaced raster
    tags = {"source": "CRCD-Net web app (research prototype)",
            "note": "only the pixels marked 1 in hidden_mask.tif are model output; the others are the input image",
            **{k: v for k, v in (settings or {}).items() if k in ("aoi", "date", "split", "cloud", "seed", "mode", "t_ref")}}
    written = []
    hm = np.where(valid, np.asarray(hide, bool).astype(np.uint8), NODATA_U8)
    _write(os.path.join(out_dir, "hidden_mask.tif"), hm, profile, "uint8", NODATA_U8,
           ["1 = hidden by the cloud (filled), 0 = visible"], tags)
    written.append("hidden_mask.tif")
    for m in methods:
        r = results.get(m) or {}
        if r.get("status") != "ok":
            continue
        if r.get("filled") is not None:
            f = np.asarray(r["filled"], np.float32)
            if f.shape[:2] == valid.shape:
                f = np.where(valid[..., None], f, NODATA_F)
                _write(os.path.join(out_dir, f"{m}_filled.tif"), f, profile, "float32", NODATA_F,
                       desc[: f.shape[2]], {**tags, "method": m, "label": r.get("label"), "checkpoint": r.get("ckpt"),
                                            **({"other_dates": ",".join(r["refs"])} if r.get("refs") else {}),
                                            **({"same_days": ",".join(r["near"])} if r.get("near") else {})})
                written.append(f"{m}_filled.tif")
        if r.get("class_map") is not None:
            c = np.asarray(r["class_map"])
            if c.shape == valid.shape:
                c = np.where(valid & (c >= 0) & (c < len(CLASS_NAMES)), c, NODATA_U8).astype(np.uint8)
                _write(os.path.join(out_dir, f"{m}_landcover.tif"), c, profile, "uint8", NODATA_U8, ["class index"],
                       {**tags, "method": m, "classes": ",".join(f"{i}={n}" for i, n in enumerate(CLASS_NAMES)),
                        "classifier": r.get("classifier"), **({"other_dates": ",".join(r["refs"])} if r.get("refs") else {})})
                written.append(f"{m}_landcover.tif")
                if r.get("sure") is not None:
                    s = np.where(valid & np.asarray(hide, bool), np.rint(100 * np.asarray(r["sure"])), NODATA_U8).astype(np.uint8)
                    _write(os.path.join(out_dir, f"{m}_landcover_sure.tif"), s, profile, "uint8", NODATA_U8, ["likelihood that Dynamic World agrees, %"], {**tags, "method": m})
                    written.append(f"{m}_landcover_sure.tif")
    return written


# ================================================================ two-date change (added 2026-12-21)
# change_type.tif codes, in the precedence of the Change page's map (render.change_png).
CHANGE_TYPE_CODES = {0: "no change", 1: "urban gain", 2: "forest loss", 3: "water change", 4: "other class change"}


def pixel_area_m2(src_s2: Optional[str]) -> Optional[float]:
    """Area of one pixel in m² from the source GeoTIFF; None for a geographic CRS (degrees) or a missing file."""
    if not src_s2 or not os.path.exists(src_s2):
        return None
    try:
        import rasterio

        with rasterio.open(src_s2) as src:
            if src.crs is None or not src.crs.is_projected:
                return None
            unit = (src.crs.linear_units or "").lower()
            if unit not in ("metre", "meter", "m"):
                return None
            return float(abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d))
    except Exception:
        return None


def write_change(out_dir: str, src_s2: Optional[str], ca: np.ndarray, cb: np.ndarray, mask: np.ndarray,
                 typed: Dict[str, np.ndarray], change_types: Iterable[str], settings: Optional[Dict] = None) -> List[str]:
    """GeoTIFFs of one two-date change result: both class maps, the change type and the from-to transition.

        t1_landcover.tif   uint8 class index of the earlier date, 255 = no data
        t2_landcover.tif   the same for the later date
        change_type.tif    uint8 CHANGE_TYPE_CODES, 255 = no data
        transition.tif     uint8 10 × from-class + to-class (e.g. 12 = Agriculture → Urban; 11 = Agriculture, no
                           change), 255 = no data
    Returns the file names written; nothing (and no error) without the source GeoTIFF or on a grid mismatch."""
    if not src_s2 or not os.path.exists(src_s2):
        return []
    try:
        profile, _ = _profile(src_s2)
    except Exception:
        return []
    from utils.visualization import CLASS_NAMES

    mask = np.asarray(mask, bool)
    if profile.get("height") != mask.shape[0] or profile.get("width") != mask.shape[1]:
        return []
    n = len(CLASS_NAMES)
    ca, cb = np.asarray(ca), np.asarray(cb)
    ok = mask & (ca >= 0) & (ca < n) & (cb >= 0) & (cb < n)
    classes = ",".join(f"{i}={c}" for i, c in enumerate(CLASS_NAMES))
    tags = {"source": "CRCD-Net web app (research prototype)",
            "note": "land-cover change between two maps; agreement with Dynamic World, not ground truth",
            **{k: v for k, v in (settings or {}).items() if k in ("aoi", "split", "d1", "d2", "source", "maps")}}
    written = []
    for name, c, d in (("t1_landcover.tif", ca, (settings or {}).get("d1")), ("t2_landcover.tif", cb, (settings or {}).get("d2"))):
        _write(os.path.join(out_dir, name), np.where(ok, c, NODATA_U8).astype(np.uint8), profile, "uint8", NODATA_U8,
               ["class index"], {**tags, "date": d, "classes": classes})
        written.append(name)
    code = np.zeros(mask.shape, np.uint8)
    painted = np.zeros(mask.shape, bool)
    for i, t in enumerate(change_types, start=1):
        m = np.asarray(typed[t], bool) & ok & ~painted
        code[m] = i
        painted |= m
    code[ok & (ca != cb) & ~painted] = 4
    code[~ok] = NODATA_U8
    _write(os.path.join(out_dir, "change_type.tif"), code, profile, "uint8", NODATA_U8, ["change type"],
           {**tags, "codes": ",".join(f"{k}={v}" for k, v in CHANGE_TYPE_CODES.items())})
    written.append("change_type.tif")
    tr = np.where(ok, 10 * ca.astype(np.int64) + cb.astype(np.int64), NODATA_U8).astype(np.uint8)
    _write(os.path.join(out_dir, "transition.tif"), tr, profile, "uint8", NODATA_U8, ["10 x from-class + to-class"],
           {**tags, "classes": classes})
    written.append("transition.tif")
    return written


# ================================================================ change over several dates (added 2026-12-29)
def write_story(out_dir: str, src_s2: Optional[str], likelihood: np.ndarray, before: np.ndarray, after: np.ndarray,
                step: np.ndarray, valid: np.ndarray, settings: Optional[Dict] = None) -> List[str]:
    """The numbers behind the Provenance page as one GeoTIFF, change.tif, uint8 with 255 = no data:

        band 1  likelihood of a change, percent
        band 2  class before, band 3 class after (CLASS_NAMES order); equal where no switch explains the dates better
        band 4  number of the first date with the new class (1 = the second date); 0 where there is none
    Where swaps between farmland and forest were left out, they are told as one class throughout, and a tag says so.
    Returns the file names written; nothing (and no error) without the source GeoTIFF or on a grid mismatch."""
    if not src_s2 or not os.path.exists(src_s2):
        return []
    try:
        profile, _ = _profile(src_s2)
    except Exception:
        return []
    from utils.visualization import CLASS_NAMES

    valid = np.asarray(valid, bool)
    if profile.get("height") != valid.shape[0] or profile.get("width") != valid.shape[1]:
        return []
    bands = np.stack([np.round(100 * np.clip(likelihood, 0, 1)), before, after, step], -1)
    dates = list((settings or {}).get("dates") or [])
    _write(os.path.join(out_dir, "change.tif"), np.where(valid[..., None], bands, NODATA_U8).astype(np.uint8), profile, "uint8", NODATA_U8,
           ["likelihood, percent", "class before", "class after", "first date with the new class"],
           {"source": "CRCD-Net web app (research prototype)", "note": "agreement with Dynamic World, not ground truth",
            "classes": ",".join(f"{i}={c}" for i, c in enumerate(CLASS_NAMES)),
            "dates": ",".join(f"{i}={d}" for i, d in enumerate(dates)),
            "swaps_between_farmland_and_forest": "counted" if (settings or {}).get("swaps", True) else "left out",
            **{k: v for k, v in (settings or {}).items() if k in ("aoi", "split", "classifier")}})
    return ["change.tif"]
