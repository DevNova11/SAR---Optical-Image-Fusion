"""Live areas: Sentinel-1, Sentinel-2 and Dynamic World pulled from Earth Engine for a box drawn anywhere.

This brings back the August Streamlit dashboard's "Custom Location (live GEE pull)" on the web app, with the same
pipeline (``gee_data_collection.collect_date``: cloud-masked S2 median and speckle-filtered S1 median over +/-45
days, on the AOI's UTM grid at 10 m) plus Dynamic World on the same grid (``semantics/dw_labels.py`` format). The
pulled GeoTIFFs go to ``cfg.live`` (default ``data/live/``), NEVER to the study's frozen ``data/``: a live area is
outside the study, has no split, and nothing computed on it is evidence.

Guards (all checked before Earth Engine is touched):
  * the box must not overlap any test-split AOI's footprint (1 km margin); the refusal never names the AOI, and
    without a readable splits.json nothing is pulled (fail closed, same rule as the catalogue);
  * each side 1..10 km, area at most 25 km2 (CPU inference and a synchronous download);
  * dates between EARLIEST and today - MIN_DAYS_OLD, start before end, far enough apart for distinct dates;
  * one pull at a time (Earth Engine quota, and the CPU is shared with training).

A pull runs in a background thread; the client polls the job. Dates that fail (no cloud-free image in the window,
no radar pass, a download error) are reported and skipped; the area is usable with the dates that succeeded.
Files are written under ``.partial/`` and moved into place only when a date's S1, S2 and DW all exist, S1 last
(the catalogue lists a date once S1 and S2 are both present).

Real clouds for a live area (added 2026-12-21): for an area already pulled, scan a date window for REAL cloudy
Sentinel-2 acquisitions and export cloudy/clear pairs with ``data_tools/real_cloud_export.py``, the tool and rules of
the study's 24 validation pairs (20-80 % cloud + shadow over the area, a clear date within 15 days as the reference,
Sentinel-1 within 6-12 days). They go to ``cfg.live_real`` and open in the Explorer's real-cloud mode. Same guards:
live areas only, never near a test site, one Earth Engine job at a time.

The newest image (added 2026-12-29): the same export for the newest acquisition with 5-80 % of the area under cloud or
shadow. That is the case the fill is for: a cloudy image that has just arrived. The images of the ten days to either side
come with it and go into the multi-date fill, which they bring about 3 dB closer where they show the ground
(docs/experiments.md T.17). A clear one is used as well instead of being kept back as a check, so nothing on this image is
scored, and the Explorer says so. To test the fills there is the search above.
"""
from __future__ import annotations

import datetime as dt
import math
import os
import shutil
import threading
import time
import uuid
from collections import OrderedDict
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from backend.web import catalog as CAT
from backend.web.config import WebConfig

MIN_SIDE_KM = 1.0
MAX_SIDE_KM = 10.0
MAX_AREA_KM2 = 25.0
EARLIEST = "2017-04-01"  # Sentinel-2 surface reflectance coverage is patchy before this
MIN_DAYS_OLD = 10  # same as the August dashboard (dashboard/common.py)
MIN_DATES, MAX_DATES, DEFAULT_DATES = 2, 6, 4
MIN_GAP_DAYS = 30  # between consecutive spread dates
SAME_DAY = 30  # two dates so close in the year count as the same day of it (spread_dates)
TEST_MARGIN_DEG = 0.01  # ~1 km around every test footprint
KEEP_JOBS = 20

DISCLAIMER = ("Live area: pulled from Earth Engine on request, outside the study (no split, never trained on or "
              "scored in the evaluation). Scores here, on synthetic clouds or on real clouds checked against a clear "
              "date some days apart, are agreement with Dynamic World weak labels and that image: an illustration "
              "only, not evidence.")
TEST_OVERLAP = ("this box overlaps a site held out for testing; draw it somewhere else "
                "(the test sites are not shown in this app)")
REAL_MIN_DAYS, REAL_MAX_DAYS = 30, 3 * 366  # the scan costs about 10 s per year of the window
REAL_PAIRS = {"min": 1, "max": 4, "default": 2}
NEWEST_DAYS = 90  # how far back the search for the newest cloudy image goes
NEWEST_COVER = (0.05, 0.80)  # less needs no fill, more leaves too little ground to fit to
NEWEST_RADAR = 24  # days: the radar passes over some places only every 12 to 24, and the networks learned from medians of 45 either side
NEAR_DAYS = 10  # the images this many days to either side come with it (= data_tools/real_cloud_export.py Config.near_days)
NO_NEWEST = (f"no image of the last {NEWEST_DAYS} days has {NEWEST_COVER[0]:.0%} to {NEWEST_COVER[1]:.0%} of the area under cloud "
             "and a radar image near it")
NO_REAL_PAIR = ("no cloudy date with 20-80% cloud and shadow over the area, a clear date within 15 days and radar "
                "near it was found in this window; try a longer window or the rainy season")


class Busy(CAT.WebError):
    status = 409


# ================================================================ geometry, names, dates
def _num(v, what: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
        raise CAT.BadRequest(f"{what} must be a number")
    return float(v)


def side_km(bbox: Sequence[float]) -> Tuple[float, float]:
    """(width, height) in km of a WGS84 box [west, south, east, north] (equirectangular; fine at these sizes)."""
    w, s, e, n = bbox
    mid = math.radians((s + n) / 2)
    return (e - w) * 111.320 * math.cos(mid), (n - s) * 110.574


def _coord(x: float) -> str:
    return f"{abs(x):.4f}".replace(".", "p") if x >= 0 else "m" + f"{abs(x):.4f}".replace(".", "p")


def live_name(bbox: Sequence[float]) -> str:
    """live_<south>_<west>_<north>_<east>, 4 decimals (~10 m), '.' -> 'p', '-' -> 'm'; the same box, the same name."""
    w, s, e, n = bbox
    return CAT.LIVE_PREFIX + "_".join(_coord(x) for x in (s, w, n, e))


def parse_bbox(raw) -> List[float]:
    if not isinstance(raw, (list, tuple)) or len(raw) != 4:
        raise CAT.BadRequest("bbox must be [west, south, east, north] in degrees")
    w, s, e, n = (round(_num(v, "bbox"), 4) for v in raw)
    if not (-180 <= w < e <= 180):
        raise CAT.BadRequest("bbox: west must be less than east, both within -180..180")
    if not (-56 <= s < n <= 84):
        raise CAT.BadRequest("bbox: south must be less than north, within -56..84 (Sentinel-2 coverage)")
    width, height = side_km((w, s, e, n))
    if min(width, height) < MIN_SIDE_KM:
        raise CAT.BadRequest(f"the box is {width:.2f} x {height:.2f} km; each side must be at least {MIN_SIDE_KM:g} km")
    if max(width, height) > MAX_SIDE_KM or width * height > MAX_AREA_KM2:
        raise CAT.BadRequest(f"the box is {width:.1f} x {height:.1f} km; keep each side under {MAX_SIDE_KM:g} km "
                             f"and the area under {MAX_AREA_KM2:g} km2")
    return [w, s, e, n]


def _day(v, what: str) -> dt.date:
    try:
        return dt.date.fromisoformat(CAT.check_date(v))
    except ValueError as exc:
        raise CAT.BadRequest(f"{what} is not a real date") from exc


def latest_date(today: Optional[dt.date] = None) -> dt.date:
    return (today or dt.date.today()) - dt.timedelta(days=MIN_DAYS_OLD)


def _years_on(day: dt.date, years: int) -> dt.date:
    """The same day `years` later; 29 February becomes the 28th where there is none."""
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        return day.replace(year=day.year + years, day=28)


def spread_dates(start: dt.date, end: dt.date, n: int) -> List[str]:
    """n dates from start to end inclusive. Where the two lie whole years apart, to within SAME_DAY days, and there are
    enough years for it, the dates between fall on the same day of other years, as most of the study's do, so that no
    season passes for a change. Otherwise they are evenly spaced (the August dashboard spread 4 that way)."""
    span = (end - start).days
    years = round(span / 365.25)
    if years >= n - 1 and abs((end - _years_on(start, years)).days) <= SAME_DAY:
        between = [_years_on(start, round(i * years / (n - 1))) for i in range(n - 1)]
        return [d.isoformat() for d in between + [end]]
    return [(start + dt.timedelta(days=round(i * span / (n - 1)))).isoformat() for i in range(n)]


def parse_dates(body: Dict, today: Optional[dt.date] = None) -> List[str]:
    start, end = _day(body.get("start"), "start"), _day(body.get("end"), "end")
    n = body.get("n_dates", DEFAULT_DATES)
    if isinstance(n, bool) or not isinstance(n, int) or not MIN_DATES <= n <= MAX_DATES:
        raise CAT.BadRequest(f"n_dates must be an integer in {MIN_DATES}..{MAX_DATES}")
    first, last = dt.date.fromisoformat(EARLIEST), latest_date(today)
    if start < first or end > last:
        raise CAT.BadRequest(f"dates must be between {first.isoformat()} and {last.isoformat()}")
    if (end - start).days < MIN_GAP_DAYS * (n - 1):
        raise CAT.BadRequest(f"{n} dates need at least {MIN_GAP_DAYS * (n - 1)} days between start and end")
    return spread_dates(start, end, n)


# ================================================================ the test-split guard
_fp_lock = threading.Lock()
_fp_cache: Dict[tuple, List[Tuple[float, float, float, float]]] = {}


def test_footprints(cfg: WebConfig) -> List[Tuple[float, float, float, float]]:
    """(south, west, north, east) of every test AOI, from the HEADERS of its S2 files (pixels are never read and
    nothing about them is returned to a client). Fails closed through read_splits."""
    import glob

    test = CAT.read_splits(cfg)["test"]
    key = (cfg.data_dir, tuple(test), CAT._mtime(cfg.data_dir))
    with _fp_lock:
        if key in _fp_cache:
            return _fp_cache[key]
    from dashboard.leaflet_map import bounds_from_geotiff

    out = []
    for a in test:
        files = sorted(glob.glob(os.path.join(cfg.data_dir, f"{glob.escape(a)}_*_S2.tif")))
        for p in files[:1]:
            try:
                out.append(tuple(bounds_from_geotiff(p)))
            except Exception:
                continue
    with _fp_lock:
        _fp_cache.clear()
        _fp_cache[key] = out
    return out


def overlaps_test(cfg: WebConfig, bbox: Sequence[float]) -> bool:
    w, s, e, n = bbox
    m = TEST_MARGIN_DEG
    return any(not (e < fw - m or w > fe + m or n < fs - m or s > fn + m) for fs, fw, fn, fe in test_footprints(cfg))


def parse_request(body, cfg: WebConfig, today: Optional[dt.date] = None) -> Dict:
    if not isinstance(body, dict):
        raise CAT.BadRequest("send a JSON object: {bbox: [west, south, east, north], start, end, n_dates?}")
    bbox = parse_bbox(body.get("bbox"))
    dates = parse_dates(body, today)
    if overlaps_test(cfg, bbox):
        raise CAT.Refused(TEST_OVERLAP)
    width, height = side_km(bbox)
    return {"aoi": live_name(bbox), "bbox": bbox, "dates": dates,
            "size_km": [round(width, 2), round(height, 2)], "area_km2": round(width * height, 2)}


def bbox_of(aoi: str) -> List[float]:
    """[west, south, east, north] from a live name (the inverse of live_name)."""
    if not CAT.is_live(aoi):
        raise CAT.BadRequest("not a live area")
    parts = aoi[len(CAT.LIVE_PREFIX):].split("_")
    if len(parts) != 4:
        raise CAT.BadRequest("not a live area name")
    try:
        s, w, n, e = (-float(p[1:].replace("p", ".")) if p.startswith("m") else float(p.replace("p", ".")) for p in parts)
    except ValueError as exc:
        raise CAT.BadRequest("not a live area name") from exc
    return [w, s, e, n]


def _pulled_area(body, cfg: WebConfig, catalog, expects: str) -> Tuple[str, List[float]]:
    """(aoi, bbox) of a request about a live area that is already pulled. Refused near a test site (the box is re-checked:
    the test split may have grown since the pull)."""
    if not isinstance(body, dict):
        raise CAT.BadRequest(f"send a JSON object: {expects}")
    aoi = body.get("aoi")
    if not CAT.is_live(aoi):
        raise CAT.BadRequest("real clouds are searched for live areas only: pull the area first")
    catalog.resolve(cfg, aoi)  # well-formed, not a test AOI, pulled (has an S1/S2 date)
    bbox = bbox_of(aoi)
    if overlaps_test(cfg, bbox):
        raise CAT.Refused(TEST_OVERLAP)
    return aoi, bbox


def parse_newest_request(body, cfg: WebConfig, catalog, today: Optional[dt.date] = None) -> Dict:
    """{aoi} -> the job request: the last NEWEST_DAYS days up to today."""
    aoi, bbox = _pulled_area(body, cfg, catalog, "{aoi}")
    end = today or dt.date.today()
    start = end - dt.timedelta(days=NEWEST_DAYS)
    return {"aoi": aoi, "bbox": bbox, "start": start.isoformat(), "end": end.isoformat(),
            "dates": [f"{start.isoformat()}..{end.isoformat()}"]}


def parse_real_request(body, cfg: WebConfig, catalog, today: Optional[dt.date] = None) -> Dict:
    """{aoi, start, end, max_pairs?} for a live area that is already pulled -> the job request."""
    aoi, bbox = _pulled_area(body, cfg, catalog, "{aoi, start, end, max_pairs?}")
    start, end = _day(body.get("start"), "start"), _day(body.get("end"), "end")
    first, last = dt.date.fromisoformat(EARLIEST), latest_date(today)
    if start < first or end > last:
        raise CAT.BadRequest(f"dates must be between {first.isoformat()} and {last.isoformat()}")
    span = (end - start).days
    if not REAL_MIN_DAYS <= span <= REAL_MAX_DAYS:
        raise CAT.BadRequest(f"the window must be {REAL_MIN_DAYS} days to 3 years long")
    n = body.get("max_pairs", REAL_PAIRS["default"])
    if isinstance(n, bool) or not isinstance(n, int) or not REAL_PAIRS["min"] <= n <= REAL_PAIRS["max"]:
        raise CAT.BadRequest(f"max_pairs must be an integer in {REAL_PAIRS['min']}..{REAL_PAIRS['max']}")
    return {"aoi": aoi, "bbox": bbox, "start": start.isoformat(), "end": end.isoformat(), "max_pairs": n,
            "dates": [f"{start.isoformat()}..{end.isoformat()}"]}


# ================================================================ files
def live_dir(cfg: WebConfig) -> str:
    """Create the live folder with a .gitignore of '*' (pulled imagery never goes into git)."""
    d = cfg.live
    os.makedirs(d, exist_ok=True)
    gi = os.path.join(d, ".gitignore")
    if not os.path.exists(gi):
        try:
            with open(gi, "w") as f:
                f.write("# live areas pulled by the CRCD-Net web app from Earth Engine; never commit them\n*\n")
        except OSError:
            pass
    return d


KINDS = ("S2", "DW", "S1")  # move order: S1 last, so a date is listed only once it is complete


def have_date(cfg: WebConfig, aoi: str, date: str) -> bool:
    return all(os.path.exists(os.path.join(cfg.live, f"{aoi}_{date}_{k}.tif")) for k in KINDS)


def pull_date(cfg: WebConfig, req: Dict, date: str, log: Callable[[str], None]) -> None:
    """The real pull: one date's S2 + S1 (gee_data_collection, the study's own recipe) and Dynamic World on the S2
    grid. Never calls ee.Authenticate()."""
    import numpy as np

    import gee_data_collection as gdc
    from data_tools import real_cloud_export as RCE
    from land_cover import build_dw_snapshot
    from semantics.dw_labels import DW_CLASS_BANDS
    from validate_export import validate_geotiff_pair

    gdc.init()
    import ee

    aoi = req["aoi"]
    out = live_dir(cfg)
    tmp = os.path.join(out, ".partial", f"{aoi}_{date}")
    os.makedirs(tmp, exist_ok=True)
    w, s, e, n = req["bbox"]
    geom = ee.Geometry.Rectangle([w, s, e, n])
    crs = gdc.get_utm_epsg(geom)
    log(f"{date}: Sentinel-2 and Sentinel-1 composites (+/-{gdc.DEFAULT_WINDOW_DAYS} days, {crs})")
    paths = gdc.collect_date(geom, date, aoi, out_dir=tmp, crs=crs)
    validate_geotiff_pair(paths["s1"], paths["s2"])
    log(f"{date}: Dynamic World labels")
    grid = RCE.aoi_grid(aoi, data_dir=tmp)
    dw = build_dw_snapshot(RCE.region_of(grid), date, window_days=gdc.DEFAULT_WINDOW_DAYS, bands=DW_CLASS_BANDS)
    RCE.download_to_grid(dw.multiply(200).round().toUint8(), grid, os.path.join(tmp, f"{aoi}_{date}_DW.tif"),
                         np.uint8, 255, DW_CLASS_BANDS,
                         {"dw_scene": f"nearest scene with coverage to {date} (+/-{gdc.DEFAULT_WINDOW_DAYS} d)",
                          "prob_scale": "200", "bands": ",".join(DW_CLASS_BANDS), "live_area": "1"})
    for k in KINDS:
        os.replace(os.path.join(tmp, f"{aoi}_{date}_{k}.tif"), os.path.join(out, f"{aoi}_{date}_{k}.tif"))
    shutil.rmtree(tmp, ignore_errors=True)  # only this pull's own scratch files


def _scan(cfg: WebConfig, req: Dict, log: Callable[[str], None], **rules):
    """(grid, export settings, candidate dates, radar lookup) of req's window. Never calls ee.Authenticate()."""
    import gee_data_collection as gdc
    from data_tools import real_cloud_export as RCE

    gdc.init()
    live_dir(cfg)  # the live folder's .gitignore covers live_real too
    grid = RCE.aoi_grid(req["aoi"], data_dir=cfg.live)  # the grid of the area's own pulled S2 files
    region = RCE.region_of(grid)
    end_excl = (dt.date.fromisoformat(req["end"]) + dt.timedelta(days=1)).isoformat()
    rcfg = RCE.Config(start=req["start"], end=end_excl, **rules)
    log(f"scanning Sentinel-2 from {req['start']} to {req['end']} for real clouds over the area")
    cands, _ = RCE.scan_candidates(region, rcfg, log=log)
    return grid, rcfg, cands, RCE.s1_lookup_fn(region, rcfg)


def _export(cfg: WebConfig, req: Dict, grid: Dict, rcfg, pairs: List[Dict], log: Callable[[str], None]) -> None:
    """Export the chosen dates and set req["result"] = {"pairs": [t, ...]}."""
    from dataclasses import asdict

    from data_tools import real_cloud_export as RCE

    aoi = req["aoi"]
    plan = {"config": asdict(rcfg), "aois": [{"aoi": aoi, "split": "live", "grid": grid, "pairs": pairs, "masks": []}]}
    os.makedirs(cfg.live_real, exist_ok=True)
    man = RCE.run_export(plan, cfg.live_real, test_aois=CAT.read_splits(cfg)["test"], log=log)
    done = man["aois"][aoi]["pairs"]
    req["result"] = {"pairs": sorted(p["t"] for p in pairs if (done.get(p["t"]) or {}).get("status") == "ok")}
    if not req["result"]["pairs"]:
        raise RuntimeError("cloudy dates were found but none could be exported; try again later")


def find_newest(cfg: WebConfig, req: Dict, window: str, log: Callable[[str], None]) -> None:
    """The newest image of a pulled area with a cloud worth filling, exported with its radar image, its mask and the images of
    the same days (data_tools/real_cloud_export.py plan_newest). req["result"] names those that came with it, and the newer
    images with why each was left: the newest one may simply be clear."""
    from backend.web.realclouds import near_hide
    from data_tools import real_cloud_export as RCE

    grid, rcfg, cands, radar = _scan(cfg, req, log, cover_lo=NEWEST_COVER[0], cover_hi=NEWEST_COVER[1], near_days=NEAR_DAYS,
                                     s1_max_window_days=NEWEST_RADAR)
    sel = RCE.plan_newest(cands, rcfg, radar)
    for d, why in sel["passed_over"]:
        log(f"{d}: {why}, passed over")
    if not sel["pairs"]:
        raise RuntimeError(NO_NEWEST)
    (pair,), t = sel["pairs"], sel["pairs"][0]["t"]
    log(f"{t}: {pair['cloudy']['hide']:.0%} under cloud or shadow, and {len(pair['near'])} more of the {rcfg.near_days} days around it")
    log(f"{t}: radar of {', '.join(pair['s1_dates'])}")
    known = lambda: ((RCE.load_manifest(cfg.live_real)["aois"].get(req["aoi"]) or {}).get("pairs") or {}).get(t) or {}  # noqa: E731
    dates = lambda p: {n["date"] for n in p.get("near") or ()}  # noqa: E731
    if known().get("status") == "ok" and "near" in known() and dates(pair) <= dates(known()):  # nothing new to fetch
        log(f"{t}: already here")
        req["result"] = {"pairs": [t]}
    else:
        _export(cfg, req, grid, rcfg, sel["pairs"], log)
    req["result"]["near"] = [{"t": n["date"], "hide": near_hide(cfg, req["aoi"], n["date"], n["hide"])} for n in known().get("near") or ()]
    req["result"]["passed_over"] = [{"t": d, "why": why} for d, why in sel["passed_over"]]


def find_real_pairs(cfg: WebConfig, req: Dict, window: str, log: Callable[[str], None]) -> None:
    """Scan req's window for real cloudy dates of a pulled live area and export up to max_pairs cloudy/clear pairs
    (data_tools/real_cloud_export.py: its scan, its pair rules, its export)."""
    from data_tools import real_cloud_export as RCE

    grid, rcfg, cands, radar = _scan(cfg, req, log)
    sel = RCE.plan_dates(cands, rcfg, req["max_pairs"], 0, radar)
    log(f"{sel['n_candidates']} acquisitions: {sel['n_cloudy']} cloudy enough, {sel['n_clear']} clear, "
        f"{sel['n_pair_options']} cloudy dates with a clear date within {rcfg.ref_window_days} days")
    if sel.get("pairs_without_s1"):
        log(f"no radar near {', '.join(sel['pairs_without_s1'])}: skipped")
    if not sel["pairs"]:
        raise RuntimeError(NO_REAL_PAIR)
    _export(cfg, req, grid, rcfg, sel["pairs"], log)


def _real_found(cfg: WebConfig, req: Dict, window: str) -> bool:
    return bool((req.get("result") or {}).get("pairs"))


# ================================================================ jobs
SEARCHES = ("realclouds", "newest")  # kinds of job whose one "date" is a window to search


def _now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


class Jobs:
    """At most one pull at a time; the last KEEP_JOBS jobs stay readable (in memory: a restart forgets them, the
    files stay)."""

    def __init__(self):
        self._lock = threading.Lock()
        self._jobs: "OrderedDict[str, Dict]" = OrderedDict()

    def _public(self, job: Dict) -> Dict:
        return {k: (list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v) for k, v in job.items()}

    def get(self, job_id: str) -> Dict:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise CAT.NotFound("no such live pull (the API may have restarted; the files it finished are kept)")
            return self._public(job)

    def list(self) -> List[Dict]:
        with self._lock:
            return [self._public(j) for j in reversed(self._jobs.values())]

    def start(self, cfg: WebConfig, req: Dict, puller: Callable = pull_date, background: bool = True,
              kind: str = "pull") -> Dict:
        """kind "pull": req["dates"] are dates to download (puller = pull_date); kind "realclouds" or "newest":
        req["dates"] is one window to search for real cloudy dates (puller = find_real_pairs or find_newest), and
        job["result"] lists what was found."""
        with self._lock:
            if any(j["state"] in ("queued", "running") for j in self._jobs.values()):
                raise Busy("another area is downloading; wait for it to finish")
            job = {"id": uuid.uuid4().hex[:20], "kind": kind, "result": None,
                   "aoi": req["aoi"], "bbox": list(req["bbox"]), "dates": list(req["dates"]),
                   "size_km": req.get("size_km"), "area_km2": req.get("area_km2"), "state": "queued",
                   "done": 0, "total": len(req["dates"]), "ok": [], "failed": {}, "log": [], "error": None,
                   "started": _now(), "finished": None, "seconds": None}
            self._jobs[job["id"]] = job
            while len(self._jobs) > KEEP_JOBS:
                self._jobs.popitem(last=False)
        have = _real_found if kind in SEARCHES else (lambda c, r, d: have_date(c, r["aoi"], d))
        if background:
            threading.Thread(target=self._run, args=(cfg, req, job, puller, have), daemon=True,
                             name=f"live-{job['id']}").start()
        else:
            self._run(cfg, req, job, puller, have)
        return self.get(job["id"])

    def _run(self, cfg: WebConfig, req: Dict, job: Dict, puller: Callable, have: Callable) -> None:
        t0 = time.time()

        def log(msg: str) -> None:
            with self._lock:
                job["log"].append(f"{dt.datetime.now().strftime('%H:%M:%S')} {msg}")
                del job["log"][:-50]

        with self._lock:
            job["state"] = "running"
        try:
            live_dir(cfg)
            for d in req["dates"]:
                if have(cfg, req, d):
                    log(f"{d}: already downloaded")
                    ok = True
                else:
                    try:
                        puller(cfg, req, d, log)
                        ok = have(cfg, req, d)
                        if not ok:
                            raise RuntimeError("the download finished without all three files")
                        log(f"{d}: done")
                    except Exception as exc:  # one date failing does not stop the others
                        msg = f"{type(exc).__name__}: {exc}".splitlines()[0][:240]
                        log(f"{d}: failed ({msg})")
                        with self._lock:
                            job["failed"][d] = msg
                        ok = False
                with self._lock:
                    job["done"] += 1
                    if ok:
                        job["ok"].append(d)
            with self._lock:
                job["state"] = "done" if job["ok"] else "failed"
                job["result"] = req.get("result")
                if not job["ok"]:
                    job["error"] = (next(iter(job["failed"].values()), NO_REAL_PAIR).removeprefix("RuntimeError: ")
                                    if job["kind"] in SEARCHES
                                    else "no date could be downloaded; try other dates or a box over land")
        except Exception as exc:
            with self._lock:
                job["state"] = "failed"
                job["error"] = f"{type(exc).__name__}: {exc}".splitlines()[0][:300]
        finally:
            with self._lock:
                job["finished"] = _now()
                job["seconds"] = round(time.time() - t0, 1)


def limits(today: Optional[dt.date] = None) -> Dict:
    return {"min_side_km": MIN_SIDE_KM, "max_side_km": MAX_SIDE_KM, "max_area_km2": MAX_AREA_KM2,
            "earliest": EARLIEST, "latest": latest_date(today).isoformat(), "min_gap_days": MIN_GAP_DAYS,
            "n_dates": {"min": MIN_DATES, "max": MAX_DATES, "default": DEFAULT_DATES}, "disclaimer": DISCLAIMER,
            "real": {"min_days": REAL_MIN_DAYS, "max_days": REAL_MAX_DAYS, "pairs": dict(REAL_PAIRS)},
            "newest": {"days": NEWEST_DAYS, "cover": list(NEWEST_COVER), "near_days": NEAR_DAYS}}
