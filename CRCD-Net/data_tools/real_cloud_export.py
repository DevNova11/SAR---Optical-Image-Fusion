"""Export REAL Sentinel-2 clouds and shadows for CRCD-Net from Google Earth Engine (train and val AOIs only).

Every CRCD-Net result so far hides synthetic rectangles/blobs on cloud-free composites. This script exports what is
needed to repeat the evaluation under real clouds and shadows. It never touches the frozen test AOIs
(evaluation/splits.json["test"]): they are refused before any file or GEE call.

What it writes (all under --out-dir, default data/real_clouds/; nothing in data/ itself is modified)
-----------------------------------------------------------------------------------------------------
(a) masks/{aoi}_{t}_CLOUD.tif      uint8, nodata 255, one single S2 acquisition t whose AOI-local cloud+shadow
                                   cover is 20-80%. Bands:
        cloud_prob   s2cloudless probability 0..100 (COPERNICUS/S2_CLOUD_PROBABILITY)
        cloud        probability >= 40 or SCL cirrus (10): the main pipeline's own "not clear" rule
        shadow       cloud shadow: clouds projected along the solar azimuth (up to 2 km) over dark-NIR,
                     non-water pixels, plus SCL cloud shadow (3); never also a cloud pixel
        hide         (cloud | shadow), opened (2 px) and buffered (50 m) at 20 m. THIS is the realistic hide
                     mask: transplant it onto clear scenes, or use it as the cloud mask of the cloudy scene.
        scl          the Sen2Cor scene classification, for diagnostics only
(b) pairs/{aoi}_{t}_S1.tif         S1 GRD near t: IW, VV+VH, one orbit pass, median over +/-6 days (+/-12 if empty),
                                   7x7 speckle filter, dB. The main pipeline's processing, via
                                   gee_data_collection.build_s1_composite, over a short window.
    pairs/{aoi}_{t}_S2.tif         the cloudy S2 SR scene at t, B2/B3/B4/B8 reflectance (/10000), NOT cloud-masked
    pairs/{aoi}_{t}_S2REF.tif      nearest clear S2 SR within +/-15 days (t_ref, AOI cover <= 2%), its own few
                                   residual cloud/shadow pixels set to NODATA: the reference ("truth") for t
    pairs/{aoi}_{t}_DW.tif         Dynamic World at t_ref (labels), in semantics/dw_labels.py's on-disk format
    The mask of date t is masks/{aoi}_{t}_CLOUD.tif. Files are named by the CLOUDY date t, so the existing loaders
    read them unchanged: fusion.train_fusion.load_store("data/real_clouds/pairs", aois) gives the cloudy S1+S2,
    semantics.dw_labels.load_dw_labels(aoi, t, "data/real_clouds/pairs") the labels.
(c) manifest.json, plan.json       what was planned / exported, with scene ids, cover fractions and the time gap.
The web app also exports the newest cloudy image of a user's own area (plan_newest), and with it the images of the ten days
to either side that show enough ground: near/{aoi}_{date}_S2.tif and _CLOUD.tif, listed under "near" in the manifest. They
help to fill it (docs/experiments.md T.17). Nothing is kept back as a check, so there is no S2REF and no DW file, and t_ref
is None. The study's scenes always have both, and no neighbours.

Conventions (DATA_CONTRACT.md): bands [VV, VH] dB and [B2, B3, B4, B8] reflectance, float32, NODATA = -9999.0,
10 m. Every raster is resampled (nearest) onto the EXACT grid (CRS, transform, shape) of the AOI's existing
data/{aoi}_{date}_S2.tif, so masks transplant pixel for pixel and validate_export.py passes on every pair.
Differences from the training data, which evaluation must state: S2 here is ONE acquisition, not a +/-45-day median
composite, and S1 is a median of 1-3 scenes, not of ~10.

Run it yourself, with your own authenticated GEE project (this script never calls ee.Authenticate()):
    python -I data_tools/real_cloud_export.py --dry-run --offline     # no GEE at all: AOIs, grids, size/time bounds
    python -I data_tools/real_cloud_export.py --dry-run               # GEE metadata only: the dates it would pick
    python -I data_tools/real_cloud_export.py --splits val            # export val first (the evaluation part)
    python -I data_tools/real_cloud_export.py                         # train + val
    python -I data_tools/real_cloud_export.py --from-plan data/real_clouds/plan.json   # exactly a saved plan
Add --project <your-gee-project> to use a project other than gee_data_collection.EE_PROJECT.
Resumable: existing files are skipped (use --overwrite to redo them). --jobs 6 works on six AOIs at a time.
The training sites' pairs of 2026-12-30 (docs/experiments.md, section AF) went to a folder of their own, with
    --splits train --pairs-only --max-pairs-train 4 --out-dir data/real_clouds_train --jobs 6 --aois <23 of the 25>
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

VERSION = 1
SPLITS_PATH = os.path.join(PROJECT_ROOT, "evaluation", "splits.json")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
OUT_DIR = os.path.join(DATA_DIR, "real_clouds")

# The same values as gee_data_collection.py / semantics/dw_labels.py (tests/test_real_cloud.py checks they agree).
# Not imported from there: gee_data_collection imports ee + geemap at import time, and the planner,
# --dry-run --offline and the evaluation script must work without either.
S2_COLLECTION = "COPERNICUS/S2_SR_HARMONIZED"
S2_CLOUD_COLLECTION = "COPERNICUS/S2_CLOUD_PROBABILITY"
S1_COLLECTION = "COPERNICUS/S1_GRD"
DW_COLLECTION = "GOOGLE/DYNAMICWORLD/V1"
S2_BANDS = ["B2", "B3", "B4", "B8"]
S1_BANDS = ["VV", "VH"]
NODATA = -9999.0
DEFAULT_SCALE = 10
DW_BANDS = ["water", "trees", "grass", "flooded_vegetation", "crops", "shrub_and_scrub", "built", "bare", "snow_and_ice"]
DW_PROB_SCALE = 200.0
DW_NODATA = 255

MASK_BANDS = ["cloud_prob", "cloud", "shadow", "hide", "scl"]
MASK_NODATA = 255
SUFFIX = {"mask": "_CLOUD.tif", "s1": "_S1.tif", "s2": "_S2.tif", "ref": "_S2REF.tif", "dw": "_DW.tif"}
PAIR_KINDS = ("s1", "s2", "ref", "dw")
BYTES_PER_PX = {"mask": len(MASK_BANDS), "s1": 4 * len(S1_BANDS), "s2": 4 * len(S2_BANDS), "ref": 4 * len(S2_BANDS),
                "dw": len(DW_BANDS)}  # uncompressed GeoTIFF payload per pixel


@dataclass
class Config:
    start: str = "2018-01-01"            # search window for cloudy dates [start, end)
    end: str = "2025-01-01"
    cover_lo: float = 0.20               # AOI-local cloud+shadow ("hide") fraction of a usable cloudy date
    cover_hi: float = 0.80
    clear_max: float = 0.02              # hide fraction of a usable clear reference
    min_coverage: float = 0.95           # fraction of the AOI inside the S2 swath
    ref_window_days: int = 15            # clear reference within +/- this many days of t
    near_days: int = 10                  # the newest image: how far its neighbours may be from it (= fusion.multidate.NEAR_DAYS)
    near_max: int = 4                    # and how many of them are fetched
    s1_window_days: int = 6              # S1 median window around t; doubled while it is empty, up to s1_max_window_days
    s1_max_window_days: int = 12
    min_sep_days: int = 20               # selected dates of one AOI are at least this far apart
    max_pairs: Dict[str, int] = field(default_factory=lambda: {"val": 4, "train": 2})
    max_masks: Dict[str, int] = field(default_factory=lambda: {"val": 8, "train": 4})  # pair dates included
    cld_prb_thresh: int = 40             # = gee_data_collection.mask_s2_clouds
    nir_dark_thresh: float = 0.15        # shadow candidates: B8 reflectance below this, not SCL water
    cld_prj_dist_km: float = 2.0         # how far a cloud's shadow is searched along the solar azimuth
    buffer_m: int = 50
    scan_scale: int = 60                 # metres; scale of the cover statistics in the date scan
    max_tile_cloud: float = 95.0         # pre-filter on the 110 km tile's CLOUDY_PIXEL_PERCENTAGE
    sec_per_download: float = 15.0       # time model for the estimate (one getDownloadURL + local resample)
    sec_per_scan_chunk: float = 10.0     # one AOI-year of cover statistics
    sec_per_s1_check: float = 2.0


# ================================================================ paths
def mask_path(out_dir: str, aoi: str, t: str) -> str:
    return os.path.join(out_dir, "masks", f"{aoi}_{t}{SUFFIX['mask']}")


def pair_path(out_dir: str, aoi: str, t: str, kind: str) -> str:
    return os.path.join(out_dir, "pairs", f"{aoi}_{t}{SUFFIX[kind]}")


def near_path(out_dir: str, aoi: str, t: str, kind: str) -> str:
    """An image taken a few days from a cloudy one, and its own cloud mask: files of their own, because it is no pair."""
    return os.path.join(out_dir, "near", f"{aoi}_{t}{SUFFIX[kind]}")


def rel(p: str) -> str:
    try:
        return os.path.relpath(p, PROJECT_ROOT).replace("\\", "/")
    except ValueError:
        return p


def _write_json(path: str, obj) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, default=str)
    os.replace(tmp, path)
    return path


# ================================================================ AOIs (split guard)
def load_splits(path: str = SPLITS_PATH) -> Dict[str, List[str]]:
    with open(path, encoding="utf-8") as f:
        s = json.load(f)
    return {k: list(s[k]) for k in ("train", "val", "test")}


def select_aois(splits: Dict[str, List[str]], which: Sequence[str] = ("train", "val"),
                only: Optional[Sequence[str]] = None) -> List[Tuple[str, str]]:
    """[(aoi, split)] for the train/val AOIs. Test AOIs are refused outright, with no override."""
    bad = sorted(set(which) - {"train", "val"})
    if bad:
        raise SystemExit(f"real-cloud export covers train/val AOIs only; refusing split(s) {bad}")
    test = set(splits["test"])
    out = [(a, sp) for sp in which for a in splits[sp]]
    if only:
        leak = sorted(set(only) & test)
        if leak:
            raise SystemExit(f"refusing frozen test AOIs {leak}: they are never exported")
        unknown = sorted(set(only) - {a for a, _ in out})
        if unknown:
            raise SystemExit(f"AOIs not in split(s) {list(which)}: {unknown}")
        keep = set(only)
        out = [(a, sp) for a, sp in out if a in keep]
    if {a for a, _ in out} & test:  # splits.json itself overlapping would be a bug upstream
        raise SystemExit(f"train/val overlap the test split: {sorted({a for a, _ in out} & test)}")
    return out


def aoi_grid(aoi: str, data_dir: str = DATA_DIR, test_aois: Sequence[str] = ()) -> Dict:
    """The AOI's export grid, read from the HEADERS of its existing data/{aoi}_{date}_S2.tif files (pixels are
    not read). The most common grid among its dates wins."""
    if aoi in set(test_aois):
        raise SystemExit(f"refusing to open files of frozen test AOI {aoi}")
    import rasterio
    from rasterio.warp import transform_bounds

    pat = re.compile(re.escape(aoi) + r"_(\d{4}-\d{2}-\d{2})_S2\.tif")
    files = sorted(p for p in glob.glob(os.path.join(data_dir, f"{aoi}_*_S2.tif")) if pat.fullmatch(os.path.basename(p)))
    if not files:
        raise FileNotFoundError(f"no {aoi}_<date>_S2.tif in {data_dir}: the grid comes from the existing export")
    grids = []
    for p in files:
        with rasterio.open(p) as src:
            grids.append((src.crs.to_string(), tuple(round(float(x), 6) for x in src.transform[:6]),
                          int(src.width), int(src.height), tuple(float(x) for x in src.bounds), os.path.basename(p)))
    key = Counter(g[:4] for g in grids).most_common(1)[0][0]
    g = next(x for x in grids if x[:4] == key)
    lon0, lat0, lon1, lat1 = transform_bounds(g[0], "EPSG:4326", *g[4])
    return {"crs": g[0], "transform": list(g[1]), "width": g[2], "height": g[3], "bounds": list(g[4]),
            "ref_file": g[5], "n_files": len(files), "n_grids": len({x[:4] for x in grids}),
            "lonlat_bounds": [lon0, lat0, lon1, lat1], "center_latlon": [round((lat0 + lat1) / 2, 5), round((lon0 + lon1) / 2, 5)]}


# ================================================================ Earth Engine (lazy; never authenticates)
def _ee():
    import ee

    return ee


def init_ee(project: str = "") -> None:
    """ee.Initialize with an existing credential. Never calls ee.Authenticate()."""
    if project:
        ee = _ee()
        try:
            ee.Initialize(project=project)
        except Exception as exc:
            raise RuntimeError(f"ee.Initialize(project={project!r}) failed. Authenticate once yourself "
                               "(`earthengine authenticate`); this script never does.") from exc
    else:
        import gee_data_collection as gdc

        gdc.init()


def region_of(grid: Dict):
    ee = _ee()
    left, bottom, right, top = grid["bounds"]
    return ee.Geometry.Rectangle([left, bottom, right, top], proj=grid["crs"], geodesic=False)


def cloud_shadow_image(img, cfg: Config):
    """uint8 [cloud_prob, cloud, shadow, hide, scl] for one S2 SR image carrying its s2cloudless image in the
    's2cloudless' property. Shadow projection after the s2cloudless tutorial in the Earth Engine docs."""
    ee = _ee()
    prob = ee.Image(img.get("s2cloudless")).select("probability")
    scl = img.select("SCL")
    is_cloud_prob = prob.gte(cfg.cld_prb_thresh)
    cloud = is_cloud_prob.Or(scl.eq(10))
    dark = img.select("B8").lt(cfg.nir_dark_thresh * 10000).And(scl.neq(6))
    azimuth = ee.Number(90).subtract(ee.Number(img.get("MEAN_SOLAR_AZIMUTH_ANGLE")))
    proj = img.select("B2").projection()
    projected = (is_cloud_prob.directionalDistanceTransform(azimuth, int(round(cfg.cld_prj_dist_km * 10)))
                 .reproject(crs=proj, scale=100).select("distance").mask())
    shadow = projected.And(dark).Or(scl.eq(3)).And(cloud.Not())
    hide = (cloud.Or(shadow).focalMin(2).focalMax(cfg.buffer_m * 2 / 20).reproject(crs=proj, scale=20))
    return ee.Image.cat([prob.rename("cloud_prob"), cloud.rename("cloud"), shadow.rename("shadow"),
                         hide.rename("hide"), scl.rename("scl")]).toUint8()


def s2_with_prob(region, start: str, end: str, max_tile_cloud: Optional[float] = None):
    """S2 SR images joined to their s2cloudless image (property 's2cloudless'), like build_s2_composite."""
    ee = _ee()
    s2 = ee.ImageCollection(S2_COLLECTION).filterBounds(region).filterDate(start, end)
    if max_tile_cloud is not None:
        s2 = s2.filter(ee.Filter.lte("CLOUDY_PIXEL_PERCENTAGE", max_tile_cloud))
    prob = ee.ImageCollection(S2_CLOUD_COLLECTION).filterBounds(region).filterDate(start, end)
    joined = ee.Join.saveFirst("s2cloudless").apply(
        primary=s2, secondary=prob, condition=ee.Filter.equals(leftField="system:index", rightField="system:index"))
    return ee.ImageCollection(joined).filter(ee.Filter.notNull(["s2cloudless"]))


def year_chunks(start: str, end: str) -> List[Tuple[str, str]]:
    """[start, end) cut at year boundaries (one cover-statistics request per AOI-year keeps requests small)."""
    s, e = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    out, y = [], s.year
    while dt.date(y, 1, 1) < e:
        a, b = max(s, dt.date(y, 1, 1)), min(e, dt.date(y + 1, 1, 1))
        if a < b:
            out.append((a.isoformat(), b.isoformat()))
        y += 1
    return out


def _utc_date(ms) -> str:
    return dt.datetime.fromtimestamp(float(ms) / 1000.0, tz=dt.timezone.utc).date().isoformat()


def parse_candidates(features: Sequence[Dict]) -> List[Dict]:
    """GEE features -> one candidate per date (the image covering most of the AOI), sorted by date."""
    by_date: Dict[str, Dict] = {}
    for f in features:
        p = f.get("properties", f)
        if any(p.get(k) is None for k in ("index", "time", "hide", "coverage")):
            continue
        rec = {"index": str(p["index"]), "date": _utc_date(p["time"]), "time_ms": int(p["time"]),
               "tile_cloud": None if p.get("tile_cloud") is None else float(p["tile_cloud"]),
               "cloud": float(p.get("cloud") or 0.0), "shadow": float(p.get("shadow") or 0.0),
               "hide": float(p["hide"]), "coverage": float(p["coverage"])}
        old = by_date.get(rec["date"])
        if old is None or (rec["coverage"], -rec["hide"], rec["index"]) > (old["coverage"], -old["hide"], old["index"]):
            by_date[rec["date"]] = rec
    return [by_date[d] for d in sorted(by_date)]


def scan_candidates(region, cfg: Config, retries: int = 1, log: Callable = lambda m: print(m, flush=True)) -> Tuple[List[Dict], int]:
    """AOI-local cloud / shadow / hide fractions and swath coverage of every S2 image in [cfg.start, cfg.end).
    Metadata only (one small getInfo per AOI-year); nothing is exported. -> (candidates, n_chunks)."""
    ee = _ee()

    def annotate(img):
        cs = cloud_shadow_image(img, cfg)
        frac = cs.select(["cloud", "shadow", "hide"]).reduceRegion(
            reducer=ee.Reducer.mean(), geometry=region, scale=cfg.scan_scale, maxPixels=1e9, bestEffort=True)
        cov = (ee.Image.constant(1).updateMask(img.select("B2").mask()).unmask(0).rename("cov")
               .reduceRegion(reducer=ee.Reducer.mean(), geometry=region, scale=cfg.scan_scale, maxPixels=1e9,
                             bestEffort=True))
        return ee.Feature(None, {"index": img.get("system:index"), "time": img.get("system:time_start"),
                                 "tile_cloud": img.get("CLOUDY_PIXEL_PERCENTAGE"), "cloud": frac.get("cloud"),
                                 "shadow": frac.get("shadow"), "hide": frac.get("hide"), "coverage": cov.get("cov")})

    feats, chunks = [], year_chunks(cfg.start, cfg.end)
    for a, b in chunks:
        for attempt in range(retries + 1):
            try:
                info = ee.FeatureCollection(s2_with_prob(region, a, b, cfg.max_tile_cloud).map(annotate)).getInfo()
                feats += list((info or {}).get("features", []))
                break
            except Exception as exc:  # GEE timeouts happen; one AOI-year missing only shrinks the candidate pool
                if attempt == retries:
                    log(f"    scan {a}..{b} failed, skipped: {str(exc)[:140]}")
    return parse_candidates(feats), len(chunks)


def s1_scenes_near(region, t: str, days: int) -> List[Dict]:
    """S1 IW VV+VH acquisitions within +/-days of t: [{'date', 'pass'}] (metadata only)."""
    ee = _ee()
    d = dt.date.fromisoformat(t)
    col = (ee.ImageCollection(S1_COLLECTION).filterBounds(region)
           .filterDate((d - dt.timedelta(days=days)).isoformat(), (d + dt.timedelta(days=days + 1)).isoformat())
           .filter(ee.Filter.eq("instrumentMode", "IW"))
           .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VV"))
           .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VH")))
    info = ee.FeatureCollection(col.map(lambda im: ee.Feature(None, {
        "time": im.get("system:time_start"), "pass": im.get("orbitProperties_pass")}))).getInfo()
    out = {(_utc_date(f["properties"]["time"]), str(f["properties"].get("pass")))
           for f in (info or {}).get("features", []) if f.get("properties", {}).get("time") is not None}
    return [{"date": d_, "pass": p} for d_, p in sorted(out)]


def s1_windows(cfg: Config) -> List[int]:
    """The windows tried one after another: 6 and 12 days, and 24 where cfg allows it."""
    out = [cfg.s1_window_days]
    while out[-1] < cfg.s1_max_window_days:
        out.append(min(2 * out[-1], cfg.s1_max_window_days))
    return out


def s1_lookup_fn(region, cfg: Config) -> Callable[[str], Optional[Dict]]:
    """t -> {'s1_window_days', 's1_pass', 's1_dates'} (the pass build_s1_composite would pick), or None."""
    def lookup(t: str) -> Optional[Dict]:
        for w in s1_windows(cfg):
            scenes = s1_scenes_near(region, t, w)
            if scenes:
                n_asc = sum(s["pass"] == "ASCENDING" for s in scenes)
                n_desc = sum(s["pass"] == "DESCENDING" for s in scenes)
                ps = "ASCENDING" if n_asc >= n_desc else "DESCENDING"
                return {"s1_window_days": w, "s1_pass": ps, "s1_dates": [s["date"] for s in scenes if s["pass"] == ps]}
        return None

    return lookup


# ================================================================ planning (pure python, testable)
def _days(a: str, b: str) -> int:
    return (dt.date.fromisoformat(a) - dt.date.fromisoformat(b)).days


def _far_enough(d: str, picked: Sequence[str], min_sep: int) -> bool:
    return all(abs(_days(d, p)) >= min_sep for p in picked)


def _spread(items: List) -> List:
    """Reorder (date-sorted) items so consecutive picks are far apart in time (van der Corput order)."""
    n, order, seen, k = len(items), [], set(), 0
    while len(order) < n:
        x, denom, i = 0.0, 1.0, k
        while i:
            denom *= 2
            x += (i % 2) / denom
            i //= 2
        j = min(int(x * n), n - 1)
        while j in seen:
            j = (j + 1) % n
        seen.add(j)
        order.append(items[j])
        k += 1
    return order


def cover_bins(cfg: Config) -> List[Tuple[float, float]]:
    edges = np.linspace(cfg.cover_lo, cfg.cover_hi, 4)
    return [(float(edges[i]), float(edges[i + 1]) + (1e-9 if i == 2 else 0.0)) for i in range(3)]


def pair_with_clear(c: Dict, clear: Sequence[Dict], cfg: Config) -> Optional[Dict]:
    """The cloudy date `c` with the clear date nearest to it, or None when none lies within +/-ref_window_days."""
    refs = [r for r in clear if r["date"] != c["date"] and abs(_days(r["date"], c["date"])) <= cfg.ref_window_days]
    if not refs:
        return None
    r = min(refs, key=lambda r: (abs(_days(r["date"], c["date"])), r["hide"], r["date"]))
    return {"t": c["date"], "t_ref": r["date"], "gap_days": _days(r["date"], c["date"]), "cloudy": c, "ref": r}


def plan_dates(cands: Sequence[Dict], cfg: Config, max_pairs: int, max_masks: int,
               s1_lookup: Optional[Callable[[str], Optional[Dict]]] = None) -> Dict:
    """Pick cloudy/clear pairs and mask dates for one AOI from its scanned candidates.

    pairs: cloudy dates (cover in [cover_lo, cover_hi], swath coverage >= min_coverage) with a clear date
           (cover <= clear_max) within +/-ref_window_days; smallest |gap| first, then cover nearest 50%;
           >= min_sep_days apart; S1 must exist near t when s1_lookup is given.
    masks: every pair date, then more cloudy dates round-robin over three cover bins (spread in time),
           >= min_sep_days apart, up to max(max_masks, n_pairs).
    """
    ok = [c for c in cands if c["coverage"] >= cfg.min_coverage]
    cloudy = [c for c in ok if cfg.cover_lo <= c["hide"] <= cfg.cover_hi]
    clear = [c for c in ok if c["hide"] <= cfg.clear_max]
    options = [o for o in (pair_with_clear(c, clear, cfg) for c in cloudy) if o]
    options.sort(key=lambda o: (abs(o["gap_days"]), abs(o["cloudy"]["hide"] - 0.5), o["t"]))
    pairs, no_s1 = [], []
    for o in options:
        if len(pairs) >= max_pairs:
            break
        if not _far_enough(o["t"], [p["t"] for p in pairs], cfg.min_sep_days):
            continue
        if s1_lookup is not None:
            s1 = s1_lookup(o["t"])
            if s1 is None:
                no_s1.append(o["t"])
                continue
            o = {**o, **s1}
        pairs.append(o)
    masks = [p["cloudy"] for p in pairs]
    pools = [_spread([c for c in cloudy if lo <= c["hide"] < hi]) for lo, hi in cover_bins(cfg)]
    target = max(max_masks, len(pairs))
    while len(masks) < target:
        progressed = False
        for pool in pools:
            if len(masks) >= target:
                break
            taken = [m["date"] for m in masks]
            for c in pool:
                if c["date"] not in taken and _far_enough(c["date"], taken, cfg.min_sep_days):
                    masks.append(c)
                    progressed = True
                    break
        if not progressed:
            break
    return {"pairs": sorted(pairs, key=lambda p: p["t"]), "masks": sorted(masks, key=lambda m: m["date"]),
            "n_candidates": len(cands), "n_cloudy": len(cloudy), "n_clear": len(clear),
            "n_pair_options": len(options), "pairs_without_s1": no_s1}


def neighbours(c: Dict, cands: Sequence[Dict], cfg: Config) -> List[Dict]:
    """The images taken within near_days of the cloudy date `c` that show enough ground to help fill it, at most near_max: the
    clearest first (to a tenth of the area), then the nearest."""
    apart = lambda x: abs(_days(x["date"], c["date"]))  # noqa: E731
    got = [x for x in cands if 0 < apart(x) <= cfg.near_days and x["coverage"] >= cfg.min_coverage and x["hide"] <= cfg.cover_hi]
    return sorted(got, key=lambda x: (round(x["hide"], 1), apart(x), x["date"]))[:cfg.near_max]


def plan_newest(cands: Sequence[Dict], cfg: Config, s1_lookup: Callable[[str], Optional[Dict]]) -> Dict:
    """The newest cloudy date that can be filled, with its neighbours. Everything known about those days goes into the fill, so
    nothing is kept back to check it: t_ref is None. {"pairs": [one entry] or [], "passed_over": [(date, why)]}, the newer
    dates that cannot be filled, newest first."""
    passed: List[Tuple[str, str]] = []
    for c in sorted(cands, key=lambda c: c["date"], reverse=True):
        why, s1 = None, None
        if c["coverage"] < cfg.min_coverage:
            why = f"shows only {c['coverage']:.0%} of the area"
        elif not cfg.cover_lo <= c["hide"] <= cfg.cover_hi:
            why = f"{c['hide']:.0%} under cloud or shadow"
        else:
            s1 = s1_lookup(c["date"])
            why = None if s1 else "no radar image near it"
        if why is None:
            return {"pairs": [{"t": c["date"], "t_ref": None, "gap_days": None, "cloudy": c, "ref": None,
                               "near": neighbours(c, cands, cfg), **s1}], "passed_over": passed}
        passed.append((c["date"], why))
    return {"pairs": [], "passed_over": passed}


def estimate(grid: Dict, n_masks: int, n_pairs: int, cfg: Config, n_scan_chunks: int = 0, n_s1_checks: int = 0) -> Dict:
    """Uncompressed size upper bound and a rough wall-clock time for one AOI's exports."""
    px = int(grid["width"]) * int(grid["height"])
    b_masks = n_masks * px * BYTES_PER_PX["mask"]
    b_pairs = n_pairs * px * sum(BYTES_PER_PX[k] for k in PAIR_KINDS)
    downloads = n_masks + len(PAIR_KINDS) * n_pairs
    secs = downloads * cfg.sec_per_download + n_scan_chunks * cfg.sec_per_scan_chunk + n_s1_checks * cfg.sec_per_s1_check
    return {"pixels": px, "bytes_masks": b_masks, "bytes_pairs": b_pairs, "bytes_total": b_masks + b_pairs,
            "downloads": downloads, "seconds": secs}


def _log(msg: str) -> None:
    print(msg, flush=True)


def plan(cfg: Config, which: Sequence[str] = ("train", "val"), only: Optional[Sequence[str]] = None,
         data_dir: str = DATA_DIR, offline: bool = False, splits: Optional[Dict] = None, log: Callable = _log, jobs: int = 1) -> Dict:
    """The export plan. offline=True: grids and upper-bound estimates only, no GEE call at all.
    Otherwise: GEE metadata queries (cover statistics, S1 availability), `jobs` AOIs at a time; still no export."""
    splits = splits or load_splits()
    aois = select_aois(splits, which, only)  # refuses test before any file is opened
    out = {"version": VERSION, "created": dt.datetime.now().isoformat(timespec="seconds"), "offline": offline,
           "config": asdict(cfg), "aois": []}

    def one(job) -> Dict:
        aoi, sp = job
        grid = aoi_grid(aoi, data_dir, splits["test"])
        mp, mm = int(cfg.max_pairs.get(sp, 0)), int(cfg.max_masks.get(sp, 0))
        rec = {"aoi": aoi, "split": sp, "grid": grid, "max_pairs": mp, "max_masks": mm}
        n_chunks = len(year_chunks(cfg.start, cfg.end))
        if offline:
            rec.update(pairs=[], masks=[], estimate=estimate(grid, max(mm, mp), mp, cfg, n_chunks, 2 * mp),
                       note="offline: dates unknown; sizes and time are upper bounds")
        else:
            log(f"  scanning {aoi} ({sp}) {cfg.start}..{cfg.end}")
            region = region_of(grid)
            cands, n_chunks = scan_candidates(region, cfg, log=log)
            checks = []
            lookup = s1_lookup_fn(region, cfg)

            def counted(t, _lookup=lookup):
                checks.append(t)
                return _lookup(t)

            sel = plan_dates(cands, cfg, mp, mm, counted)
            rec.update(sel)
            rec["estimate"] = estimate(grid, len(sel["masks"]), len(sel["pairs"]), cfg, n_chunks, len(checks))
        return rec

    with ThreadPoolExecutor(max(1, jobs)) as ex:
        out["aois"] = list(ex.map(one, aois))  # in the order of the splits, however many work at a time
    out["totals"] = {k: sum(a["estimate"][k] for a in out["aois"])
                     for k in ("bytes_masks", "bytes_pairs", "bytes_total", "downloads", "seconds")}
    out["totals"]["n_aois"] = len(out["aois"])
    out["totals"]["n_pairs"] = sum(len(a["pairs"]) for a in out["aois"])
    out["totals"]["n_masks"] = sum(len(a["masks"]) for a in out["aois"])
    return out


def _mb(b: float) -> str:
    return f"{b / 2**20:.1f} MB"


def format_plan(p: Dict) -> str:
    cfg = p["config"]
    lines = [f"Real-cloud export plan ({'OFFLINE: no GEE queried; counts are upper bounds' if p['offline'] else 'GEE metadata only; nothing exported'})",
             f"search {cfg['start']}..{cfg['end']}, cloudy cover {cfg['cover_lo']:.0%}-{cfg['cover_hi']:.0%}, clear <= "
             f"{cfg['clear_max']:.0%}, reference within +/-{cfg['ref_window_days']} d, S1 within +/-{cfg['s1_window_days']} d "
             f"(max {cfg['s1_max_window_days']})", ""]
    lines.append(f"{'aoi':26s} {'split':5s} {'grid':>9s} {'centre lat,lon':>18s} {'masks':>5s} {'pairs':>5s} {'size':>9s} {'time':>7s}")
    for a in p["aois"]:
        g, e = a["grid"], a["estimate"]
        nm = len(a["masks"]) if not p["offline"] else max(a["max_masks"], a["max_pairs"])
        npair = len(a["pairs"]) if not p["offline"] else a["max_pairs"]
        lines.append(f"{a['aoi']:26s} {a['split']:5s} {g['width']:>4d}x{g['height']:<4d} "
                     f"{g['center_latlon'][0]:>8.4f},{g['center_latlon'][1]:<9.4f} {nm:>5d} {npair:>5d} "
                     f"{_mb(e['bytes_total']):>9s} {e['seconds'] / 60:>5.1f}m")
        if not p["offline"]:
            lines.append(f"    candidates {a['n_candidates']}, cloudy {a['n_cloudy']}, clear {a['n_clear']}, "
                         f"pair options {a['n_pair_options']}" + (f", dropped (no S1): {a['pairs_without_s1']}" if a["pairs_without_s1"] else ""))
            for pr in a["pairs"]:
                lines.append(f"    pair t={pr['t']} cover {pr['cloudy']['hide']:.0%} (cloud {pr['cloudy']['cloud']:.0%}, "
                             f"shadow {pr['cloudy']['shadow']:.0%})  ref={pr['t_ref']} ({pr['gap_days']:+d} d, cover "
                             f"{pr['ref']['hide']:.1%})  S1 {pr.get('s1_pass', '?')} {','.join(pr.get('s1_dates', []))}")
            extra = [m["date"] + f" ({m['hide']:.0%})" for m in a["masks"] if m["date"] not in {pr["t"] for pr in a["pairs"]}]
            if extra:
                lines.append(f"    masks only: {', '.join(extra)}")
    t = p["totals"]
    if p["offline"]:
        n_masks = "<=" + str(sum(max(a["max_masks"], a["max_pairs"]) for a in p["aois"]))
        n_pairs = "<=" + str(sum(a["max_pairs"] for a in p["aois"]))
    else:
        n_masks, n_pairs = str(t["n_masks"]), str(t["n_pairs"])
    lines += ["", f"TOTAL {t['n_aois']} AOIs, {n_masks} masks, {n_pairs} pairs, {t['downloads']} downloads, "
              f"{_mb(t['bytes_total'])} uncompressed (deflate shrinks masks ~10-20x, float rasters ~1.5-2x), "
              f"~{t['seconds'] / 3600:.1f} h at {cfg['sec_per_download']:.0f} s per download",
              "Test AOIs are never planned or exported."]
    return "\n".join(lines)


# ================================================================ export (needs an initialised ee, geemap, rasterio)
def download_to_grid(image, grid: Dict, out_path: str, dtype, nodata: float, band_names: Sequence[str],
                     tags: Optional[Dict] = None, overwrite: bool = False) -> str:
    """Download one ee.Image (geemap, synchronous, in the grid's CRS at 10 m) and resample it (nearest) onto the
    EXACT AOI grid. Writes {out_path} atomically with the nodata tag, band names and provenance tags."""
    if os.path.exists(out_path) and not overwrite:
        return out_path
    import geemap
    import rasterio
    from rasterio.transform import Affine
    from rasterio.warp import Resampling, reproject

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    tmp = out_path + ".download.tif"
    geemap.ee_export_image(image.unmask(nodata), filename=tmp, scale=DEFAULT_SCALE, crs=grid["crs"],
                           region=region_of(grid), file_per_band=False)
    if not os.path.exists(tmp):
        raise RuntimeError(f"GEE download produced no file for {rel(out_path)} (see the geemap message above)")
    h, w = int(grid["height"]), int(grid["width"])
    dst_transform = Affine(*grid["transform"])
    with rasterio.open(tmp) as src:
        if src.count != len(band_names):
            raise RuntimeError(f"{rel(out_path)}: downloaded {src.count} bands, expected {len(band_names)}")
        arr = np.full((src.count, h, w), nodata, dtype=dtype)
        for b in range(src.count):
            reproject(source=rasterio.band(src, b + 1), destination=arr[b], src_transform=src.transform,
                      src_crs=src.crs, src_nodata=nodata, dst_transform=dst_transform, dst_crs=grid["crs"],
                      dst_nodata=nodata, resampling=Resampling.nearest)
    profile = {"driver": "GTiff", "dtype": np.dtype(dtype).name, "count": len(band_names), "height": h, "width": w,
               "crs": grid["crs"], "transform": dst_transform, "nodata": nodata, "compress": "deflate"}
    part = out_path + ".part.tif"
    with rasterio.open(part, "w", **profile) as dst:
        dst.write(arr)
        for i, name in enumerate(band_names, 1):
            dst.set_band_description(i, name)
        dst.update_tags(**{k: (json.dumps(v) if isinstance(v, (list, dict)) else str(v)) for k, v in (tags or {}).items()})
    os.replace(part, out_path)
    os.remove(tmp)
    return out_path


def _s2_image(index: str, with_prob: bool = False):
    ee = _ee()
    img = ee.Image(f"{S2_COLLECTION}/{index}")
    if with_prob:
        img = img.set("s2cloudless", ee.Image(f"{S2_CLOUD_COLLECTION}/{index}"))
    return img


def _mask_tags(aoi: str, c: Dict, cfg: Config) -> Dict:
    return {"aoi": aoi, "date": c["date"], "s2_index": c["index"], "cloud_frac": round(c["cloud"], 4),
            "shadow_frac": round(c["shadow"], 4), "hide_frac": round(c["hide"], 4), "coverage": round(c["coverage"], 4),
            "cld_prb_thresh": cfg.cld_prb_thresh, "cld_prj_dist_km": cfg.cld_prj_dist_km, "buffer_m": cfg.buffer_m,
            "nir_dark_thresh": cfg.nir_dark_thresh, "bands": ",".join(MASK_BANDS), "real_clouds_version": VERSION}


def export_mask(aoi: str, grid: Dict, c: Dict, cfg: Config, out_dir: str, overwrite: bool = False) -> str:
    cs = cloud_shadow_image(_s2_image(c["index"], with_prob=True), cfg)
    return download_to_grid(cs, grid, mask_path(out_dir, aoi, c["date"]), np.uint8, MASK_NODATA, MASK_BANDS,
                            _mask_tags(aoi, c, cfg), overwrite)


def export_near(aoi: str, grid: Dict, c: Dict, cfg: Config, out_dir: str, overwrite: bool = False) -> Dict[str, str]:
    """A neighbour of a cloudy date: its optical image and its cloud mask. It comes without a radar image."""
    s2 = _s2_image(c["index"]).select(S2_BANDS).divide(10000).toFloat()
    mask = cloud_shadow_image(_s2_image(c["index"], with_prob=True), cfg)
    return {"mask": download_to_grid(mask, grid, near_path(out_dir, aoi, c["date"], "mask"), np.uint8, MASK_NODATA, MASK_BANDS,
                                     _mask_tags(aoi, c, cfg), overwrite),
            "s2": download_to_grid(s2, grid, near_path(out_dir, aoi, c["date"], "s2"), np.float32, NODATA, S2_BANDS,
                                   {"aoi": aoi, "t": c["date"], "s2_index": c["index"], "role": "S2 a few days from a cloudy image, not cloud-masked",
                                    "real_clouds_version": VERSION}, overwrite)}


def dw_image(region, ref_index: str, t_ref: str):
    """Dynamic World for the reference scene (same system:index as S2), else the nearest DW scene within 3 days."""
    ee = _ee()
    col = ee.ImageCollection(DW_COLLECTION).filter(ee.Filter.eq("system:index", ref_index))
    if col.size().getInfo() > 0:
        img, source = ee.Image(col.first()), ref_index
    else:
        from land_cover import build_dw_snapshot

        img, source = build_dw_snapshot(region, t_ref, window_days=3, bands=DW_BANDS), f"nearest to {t_ref}"
    return img.select(DW_BANDS).multiply(DW_PROB_SCALE).round().toUint8(), source


def export_pair(aoi: str, grid: Dict, pr: Dict, cfg: Config, out_dir: str, overwrite: bool = False) -> Dict[str, str]:
    """The files of one cloudy date: mask, S2, S1 and, unless there is none near it (plan_newest), the clear S2 and its labels."""
    import gee_data_collection as gdc

    region = region_of(grid)
    t, t_ref, c, r = pr["t"], pr["t_ref"], pr["cloudy"], pr["ref"]
    common = {"aoi": aoi, "t": t, "s2_index": c["index"], "hide_frac": round(c["hide"], 4), "real_clouds_version": VERSION}
    if r:
        common.update(t_ref=t_ref, gap_days=pr["gap_days"], ref_index=r["index"], ref_hide_frac=round(r["hide"], 4))
    files = {"mask": export_mask(aoi, grid, c, cfg, out_dir, overwrite)}
    s2 = _s2_image(c["index"]).select(S2_BANDS).divide(10000).toFloat()  # NOT cloud-masked: the real cloudy input
    files["s2"] = download_to_grid(s2, grid, pair_path(out_dir, aoi, t, "s2"), np.float32, NODATA, S2_BANDS,
                                   {**common, "role": "cloudy S2 at t, not cloud-masked"}, overwrite)
    if r:
        ref_cs = cloud_shadow_image(_s2_image(r["index"], with_prob=True), cfg)
        ref = _s2_image(r["index"]).select(S2_BANDS).divide(10000).toFloat().updateMask(ref_cs.select("hide").eq(0))
        files["ref"] = download_to_grid(ref, grid, pair_path(out_dir, aoi, t, "ref"), np.float32, NODATA, S2_BANDS,
                                        {**common, "role": "clear S2 reference at t_ref (residual cloud/shadow = NODATA)"},
                                        overwrite)
    w = int(pr.get("s1_window_days") or cfg.s1_window_days)
    d = dt.date.fromisoformat(t)
    s1 = gdc.build_s1_composite(region, (d - dt.timedelta(days=w)).isoformat(),
                                (d + dt.timedelta(days=w + 1)).isoformat()).toFloat()
    files["s1"] = download_to_grid(s1, grid, pair_path(out_dir, aoi, t, "s1"), np.float32, NODATA, S1_BANDS,
                                   {**common, "role": "S1 near t", "s1_window_days": w,
                                    "s1_pass": pr.get("s1_pass", ""), "s1_dates": pr.get("s1_dates", [])}, overwrite)
    if not r:
        return files
    dw_path = pair_path(out_dir, aoi, t, "dw")
    if overwrite or not os.path.exists(dw_path):
        dw, source = dw_image(region, r["index"], t_ref)
        files["dw"] = download_to_grid(dw, grid, dw_path, np.uint8, DW_NODATA, DW_BANDS,
                                       {**common, "role": "Dynamic World at t_ref (labels for t)", "dw_scene": source,
                                        "prob_scale": str(int(DW_PROB_SCALE)), "bands": ",".join(DW_BANDS)}, overwrite)
    else:
        files["dw"] = dw_path
    return files


def load_manifest(out_dir: str) -> Dict:
    p = os.path.join(out_dir, "manifest.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {"version": VERSION, "aois": {}}


def _export_neighbours(aoi: str, grid: Dict, pr: Dict, cfg: Config, out_dir: str, overwrite: bool, log: Callable) -> List[Dict]:
    """Those of pr["near"] that arrived. The cloudy image can be filled without them, so one that fails is only named."""
    got = []
    for c in pr["near"]:
        ts = time.time()
        try:
            export_near(aoi, grid, c, cfg, out_dir, overwrite)
            got.append(c)
            log(f"   OK   {c['date']}, {abs(_days(c['date'], pr['t']))} days from {pr['t']}, {c['hide']:.0%} under cloud ({time.time() - ts:.0f}s)")
        except Exception as exc:
            log(f"   FAIL {c['date']}, a neighbour of {pr['t']}: {str(exc)[:140]}")
    return got


def run_export(p: Dict, out_dir: str, overwrite: bool = False, masks_only: bool = False, pairs_only: bool = False,
               test_aois: Sequence[str] = (), log: Callable = _log, jobs: int = 1) -> Dict:
    """Fetch what the plan names, `jobs` AOIs at a time. The manifest is written after every date, by one thread at a time."""
    cfg = Config(**p["config"])
    leak = sorted({a["aoi"] for a in p["aois"]} & set(test_aois))
    if leak:
        raise SystemExit(f"plan contains frozen test AOIs {leak}; refusing")
    man = load_manifest(out_dir)
    man["config"] = p["config"]
    mpath = os.path.join(out_dir, "manifest.json")
    n: Counter = Counter()
    lock = threading.Lock()
    t0 = time.time()

    def done(entry: Dict, date: str, rec: Dict, kind: str, line: str) -> None:
        with lock:
            entry[date] = rec
            n[kind] += 1
            log(line)
            _write_json(mpath, man)

    def one(a: Dict) -> None:
        aoi, grid = a["aoi"], a["grid"]
        who = f"{aoi} " if jobs > 1 else ""  # the lines of several AOIs come mixed
        with lock:
            e = man["aois"].setdefault(aoi, {"split": a["split"], "grid": grid, "masks": {}, "pairs": {}})
            log(f"== {aoi} ({a['split']}): {len(a['masks'])} masks, {len(a['pairs'])} pairs")
        pair_dates = {pr["t"] for pr in a["pairs"]}
        if not pairs_only:
            for c in a["masks"]:
                if c["date"] in pair_dates and not masks_only:
                    continue  # exported with its pair below
                ts = time.time()
                try:
                    f = export_mask(aoi, grid, c, cfg, out_dir, overwrite)
                    done(e["masks"], c["date"], {**c, "file": rel(f), "status": "ok"}, "ok", f"   OK   {who}mask {c['date']} ({time.time() - ts:.0f}s)")
                except Exception as exc:
                    done(e["masks"], c["date"], {**c, "status": f"failed: {str(exc)[:200]}"}, "failed", f"   FAIL {who}mask {c['date']}: {str(exc)[:140]}")
        if not masks_only:
            for pr in a["pairs"]:
                ts = time.time()
                rec = dict(pr)
                try:
                    files = export_pair(aoi, grid, pr, cfg, out_dir, overwrite)
                    if "near" in rec:
                        rec["near"] = _export_neighbours(aoi, grid, pr, cfg, out_dir, overwrite, log)
                    with lock:
                        e["masks"][pr["t"]] = {**pr["cloudy"], "file": rel(files["mask"]), "status": "ok"}
                    done(e["pairs"], pr["t"], {**rec, "files": {k: rel(v) for k, v in files.items()}, "status": "ok"}, "ok",
                         f"   OK   {who}{pr['t']}, {'checked against ' + pr['t_ref'] if pr['t_ref'] else 'no clear image near it'} ({time.time() - ts:.0f}s)")
                except Exception as exc:
                    done(e["pairs"], pr["t"], {**rec, "status": f"failed: {str(exc)[:200]}"}, "failed", f"   FAIL {who}pair {pr['t']}: {str(exc)[:140]}")

    with ThreadPoolExecutor(max(1, jobs)) as ex:
        list(ex.map(one, p["aois"]))
    log(f"done: {n['ok']} ok, {n['failed']} failed in {(time.time() - t0) / 60:.1f} min; manifest {rel(mpath)}")
    return man


# ================================================================ CLI
def config_from_args(a) -> Config:
    cfg = Config(start=a.start, end=a.end, cover_lo=a.cover_lo, cover_hi=a.cover_hi, clear_max=a.clear_max,
                 ref_window_days=a.ref_window_days, s1_window_days=a.s1_window_days, min_sep_days=a.min_sep_days)
    cfg.s1_max_window_days = max(cfg.s1_window_days, cfg.s1_max_window_days)
    cfg.max_pairs = {"val": a.max_pairs_val, "train": a.max_pairs_train}
    cfg.max_masks = {"val": a.max_masks_val, "train": a.max_masks_train}
    if a.sec_per_download:
        cfg.sec_per_download = a.sec_per_download
    return cfg


def main(argv=None):
    d = Config()
    ap = argparse.ArgumentParser(description="Export real S2 cloud/shadow masks and cloudy/clear pairs (train/val only).")
    ap.add_argument("--dry-run", action="store_true", help="print the plan (AOIs, dates, sizes); export nothing")
    ap.add_argument("--offline", action="store_true", help="with --dry-run: no GEE at all (grids + upper bounds)")
    ap.add_argument("--splits", nargs="+", default=["train", "val"], choices=["train", "val"])
    ap.add_argument("--aois", nargs="*", default=None, help="subset of the selected splits' AOIs")
    ap.add_argument("--project", default="", help="GEE project (default: gee_data_collection.EE_PROJECT)")
    ap.add_argument("--data-dir", default=DATA_DIR, help="existing exports; their S2 headers define each AOI grid")
    ap.add_argument("--out-dir", default=OUT_DIR)
    ap.add_argument("--start", default=d.start)
    ap.add_argument("--end", default=d.end)
    ap.add_argument("--cover-lo", type=float, default=d.cover_lo)
    ap.add_argument("--cover-hi", type=float, default=d.cover_hi)
    ap.add_argument("--clear-max", type=float, default=d.clear_max)
    ap.add_argument("--ref-window-days", type=int, default=d.ref_window_days)
    ap.add_argument("--s1-window-days", type=int, default=d.s1_window_days)
    ap.add_argument("--min-sep-days", type=int, default=d.min_sep_days)
    ap.add_argument("--max-pairs-val", type=int, default=d.max_pairs["val"])
    ap.add_argument("--max-pairs-train", type=int, default=d.max_pairs["train"])
    ap.add_argument("--max-masks-val", type=int, default=d.max_masks["val"])
    ap.add_argument("--max-masks-train", type=int, default=d.max_masks["train"])
    ap.add_argument("--sec-per-download", type=float, default=0.0, help="time model for the estimate")
    ap.add_argument("--plan-out", default="", help="also save the plan JSON here")
    ap.add_argument("--from-plan", default="", help="export exactly this saved plan (skips the scan)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--masks-only", action="store_true")
    g.add_argument("--pairs-only", action="store_true", help="pairs (each with its own mask) but no extra masks")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--jobs", type=int, default=1, help="AOIs planned and fetched at a time")
    a = ap.parse_args(argv)
    if a.offline and not a.dry_run:
        ap.error("--offline only makes sense with --dry-run")
    splits = load_splits()

    if a.from_plan:
        with open(a.from_plan, encoding="utf-8") as f:
            p = json.load(f)
        select_aois(splits, sorted({x["split"] for x in p["aois"]}), [x["aoi"] for x in p["aois"]])  # guard
    else:
        cfg = config_from_args(a)
        if not a.offline:
            init_ee(a.project)
        p = plan(cfg, a.splits, a.aois, a.data_dir, offline=a.offline, splits=splits, jobs=a.jobs)
    print(format_plan(p))
    if a.plan_out:
        print(f"plan saved to {_write_json(a.plan_out, p)}")
    if a.dry_run:
        print("\n--dry-run: nothing exported.")
        return p
    if p.get("offline"):
        raise SystemExit("an offline plan has no dates; re-plan without --offline")
    if a.from_plan:
        init_ee(a.project)
    _write_json(os.path.join(a.out_dir, "plan.json"), p)
    return run_export(p, a.out_dir, a.overwrite, a.masks_only, a.pairs_only, splits["test"], jobs=a.jobs)


if __name__ == "__main__":
    main()
