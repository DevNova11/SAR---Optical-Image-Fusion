"""More places to learn the land cover from, drawn by lot (docs/experiments.md, section AC).

    python -I -u data_tools/more_sites.py pick              # draw the sites, once -> evaluation/more_sites.json
    python -I -u data_tools/more_sites.py pull --jobs 4     # fetch them from Earth Engine -> data/more/ (goes on where it stopped)
    python -I    data_tools/more_sites.py check             # what arrived: scenes, visible ground, classes

The study's 25 training sites learned three quarters of all bare ground from one desert and two thirds of all water from one
lagoon. These are 100 squares of 4.4 km more, 75 to learn from and 25 "fresh" ones that nothing is trained on or chosen by.
Nobody picked them: random points in each of the five classes of ESA WorldCover, kept where that class is the largest in the
square and leaves room for others, far from every site of the study and from each other. Two dates each, one in the dry months
and one in the rest of the year.

They are not part of the study: evaluation/splits.json stays as it is, and the images lie in a folder of their own that is
never committed. Of the test sites only the position is read, to keep away from them. Names are coordinates, because nobody
has looked up what the places are called.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

LIST = os.path.join(PROJECT_ROOT, "evaluation", "more_sites.json")
OUT = os.path.join(PROJECT_ROOT, "data", "more")
SEED = 2026
HALF = 0.02  # degrees: squares of about 4.4 km, as the study's sites (pull_training_aois.py)
FRAME = {"South Asia": (68.0, 8.0, 93.0, 32.0), "Arabia": (43.0, 17.0, 59.5, 28.0)}  # west, south, east, north
HIGHEST = 1500  # metres
CLASSES = ("Forest", "Agriculture", "Urban", "Bare Land", "Water")
WORLDCOVER = {10: 0, 20: 0, 95: 0, 30: 1, 40: 1, 90: 1, 50: 2, 60: 3, 70: 3, 100: 3, 80: 4}  # as semantics/dw_labels.py merges
WANTED = {"Forest": 17, "Agriculture": 24, "Urban": 16, "Bare Land": 24, "Water": 19}
FRESH = 5  # of each class
SHARE = (0.35, 0.90)  # of the square under its main class
FROM_STUDY_KM, APART_KM, FROM_REGION_KM = 25.0, 50.0, 150.0
YEARS = (2018, 2025)
SPARES = 2  # dates to fall back on, per season
KINDS = ("S2", "DW", "S1")  # the order they are moved into place: a date is there once its S1 is


# ================================================================ drawing (no Earth Engine)
def km(a: Sequence[float], b: Sequence[float]) -> float:
    """Between two (lat, lon), good enough at these distances."""
    lat = math.radians((a[0] + b[0]) / 2)
    return math.hypot((a[0] - b[0]) * 110.574, (a[1] - b[1]) * 111.320 * math.cos(lat))


def name_of(lat: float, lon: float) -> str:
    return f"more_{lat:.4f}_{lon:.4f}".replace(".", "p")


def box(lat: float, lon: float) -> List[float]:
    return [round(lon - HALF, 5), round(lat - HALF, 5), round(lon + HALF, 5), round(lat + HALF, 5)]


def fits(shares: Sequence[float], main: int) -> bool:
    """The square is all mapped, `main` is its largest class and leaves room for others."""
    return sum(shares) >= 0.98 and int(np.argmax(shares)) == main and SHARE[0] <= shares[main] <= SHARE[1]


def draw(candidates: Dict[int, List[Dict]], known: Sequence[Sequence[float]], wanted: Dict[int, int]) -> List[Dict]:
    """Go round the classes and take the next candidate of each that is far enough from the study and from those taken,
    until every class has what is wanted of it. `candidates` come in random order."""
    left, taken = {c: list(v) for c, v in candidates.items()}, []
    need = dict(wanted)
    while any(need.values()):
        for c in sorted(need):
            while need[c]:
                if not left.get(c):
                    raise RuntimeError(f"too few candidates of {CLASSES[c]}: {need[c]} still wanted")
                x = left[c].pop(0)
                at = (x["lat"], x["lon"])
                if all(km(at, k) >= FROM_STUDY_KM for k in known) and all(km(at, (t["lat"], t["lon"])) >= APART_KM for t in taken):
                    taken.append({**x, "main": c})
                    need[c] -= 1
                    break
    return taken


def roles(taken: List[Dict], fresh: int, rng: np.random.Generator) -> List[Dict]:
    """`fresh` of each class, by lot, are kept to be read once at the end."""
    out = [{**x, "role": "learn"} for x in taken]
    for c in sorted({x["main"] for x in out}):
        of = [i for i, x in enumerate(out) if x["main"] == c]
        for i in rng.choice(of, fresh, replace=False):
            out[int(i)]["role"] = "fresh"
    return out


def two_dates(rng: np.random.Generator, today: Optional[dt.date] = None) -> List[List[str]]:
    """Two lists of dates, the first of each to be used and the others to fall back on: December to mid-March, and April to
    November, of two different years."""
    def day(first: dt.date, last: dt.date) -> str:
        return (first + dt.timedelta(days=int(rng.integers((last - first).days + 1)))).isoformat()

    years = rng.permutation(np.arange(YEARS[0], YEARS[1] + 1))
    dry = [day(dt.date(int(y) - 1, 12, 1), dt.date(int(y), 3, 15)) for y in years[: SPARES + 1]]
    rest = [day(dt.date(int(y), 4, 1), dt.date(int(y), 11, 30)) for y in years[SPARES + 1 : 2 * SPARES + 2]]
    return [dry, rest]


def read_list(path: str = LIST) -> Dict[str, Dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["sites"]


def names(role: str = "learn", without: Sequence[Sequence[float]] = (), path: str = LIST) -> List[str]:
    """The sites of one role, without those within FROM_REGION_KM of any of the (lat, lon) in `without`."""
    return sorted(n for n, s in read_list(path).items()
                  if s["role"] == role and all(km((s["lat"], s["lon"]), k) >= FROM_REGION_KM for k in without))


def study_positions() -> List[Tuple[float, float]]:
    """(lat, lon) of the middle of every site of the study. Of the test sites nothing but the outline of their files is read,
    and nothing about them is written down."""
    from backend.web import live as LIVE
    from backend.web.config import from_env

    with open(os.path.join(PROJECT_ROOT, "evaluation", "folds", "aoi_meta.json"), encoding="utf-8") as f:
        out = [(a["lat"], a["lon"]) for a in json.load(f)["aois"].values()]
    test = LIVE.test_footprints(from_env())
    with open(os.path.join(PROJECT_ROOT, "evaluation", "splits.json"), encoding="utf-8") as f:
        if len(test) != len(json.load(f)["test"]):
            raise SystemExit("the outline of a test site is missing; drawing nothing")
    return out + [((s + n) / 2, (w + e) / 2) for s, w, n, e in test]


# ================================================================ Earth Engine
def _five():
    """ESA WorldCover 2021 in the study's five classes."""
    import ee

    return ee.ImageCollection("ESA/WorldCover/v200").first().remap(list(WORLDCOVER), list(WORLDCOVER.values())).rename("c").toByte()


def candidates(per_class: int, seed: int = SEED, log=print) -> Dict[int, List[Dict]]:
    """{class: [{lat, lon, shares}]} in random order: random points in each class whose square fits."""
    import ee

    import gee_data_collection as gdc

    gdc.init()
    five = _five()
    low = ee.Image("CGIAR/SRTM90_V4").unmask(0).lt(HIGHEST)
    frame = ee.Geometry.MultiPolygon([ee.Geometry.Rectangle(list(b)).coordinates() for b in FRAME.values()], None, False)
    points = five.updateMask(low).stratifiedSample(numPoints=per_class, classBand="c", region=frame, scale=1000, seed=seed, geometries=True, tileScale=4)
    got = [(int(f["properties"]["c"]), f["geometry"]["coordinates"]) for f in points.getInfo()["features"]]
    log(f"{len(got)} random points")
    rng = np.random.default_rng(seed)
    got = [got[int(i)] for i in rng.permutation(len(got))]
    out: Dict[int, List[Dict]] = {c: [] for c in range(len(CLASSES))}
    for i in range(0, len(got), 100):
        part = got[i : i + 100]
        squares = ee.FeatureCollection([ee.Feature(ee.Geometry.Rectangle(box(round(y, 4), round(x, 4))), {"i": j}) for j, (_, (x, y)) in enumerate(part)])
        table = five.unmask(9).reduceRegions(collection=squares, reducer=ee.Reducer.frequencyHistogram(), scale=30).getInfo()
        for f in table["features"]:
            c, (x, y) = part[f["properties"]["i"]]
            h = {int(float(k)): v for k, v in f["properties"]["histogram"].items()}
            shares = [round(h.get(k, 0) / sum(h.values()), 3) for k in range(len(CLASSES))]
            if fits(shares, c):
                out[c].append({"lat": round(y, 4), "lon": round(x, 4), "shares": shares})
        log(f"  {i + len(part)} squares measured, {[len(v) for v in out.values()]} fit")
    return out


def pick(per_class: int, path: str = LIST) -> None:
    if os.path.exists(path):
        raise SystemExit(f"{os.path.relpath(path, PROJECT_ROOT)} exists: the sites are drawn once")
    known = study_positions()
    cands = candidates(per_class)
    rng = np.random.default_rng(SEED + 1)
    got = roles(draw(cands, known, {CLASSES.index(k): v for k, v in WANTED.items()}), FRESH, rng)
    sites = {name_of(x["lat"], x["lon"]): {"lat": x["lat"], "lon": x["lon"], "role": x["role"], "main": CLASSES[x["main"]],
                                         "worldcover": dict(zip(CLASSES, x["shares"])), "dates": two_dates(rng)} for x in got}
    note = ("Squares of 4.4 km drawn by lot (data_tools/more_sites.py; docs/experiments.md, section AC). Not part of the study's split. "
            "role learn: may be trained on; role fresh: never trained on or chosen by, read once. dates: per season the date to use, then those to fall back on.")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"_note": note, "seed": SEED, "half_deg": HALF, "drawn": dt.datetime.now().isoformat(timespec="minutes"), "sites": dict(sorted(sites.items()))}, f, indent=1)
    print(f"{len(sites)} sites -> {os.path.relpath(path, PROJECT_ROOT)}")


def have(name: str, date: str, out: str = OUT) -> bool:
    return all(os.path.exists(os.path.join(out, f"{name}_{date}_{k}.tif")) for k in KINDS)


def squeeze(src: str, dst: str) -> None:
    """The same GeoTIFF, packed without loss."""
    import rasterio

    with rasterio.open(src) as a:
        profile = {**a.profile, "compress": "deflate", "predictor": 3 if a.dtypes[0].startswith("float") else 2, "tiled": False}
        profile.pop("blockxsize", None), profile.pop("blockysize", None)
        with rasterio.open(dst, "w", **profile) as b:
            b.write(a.read())
            b.update_tags(**a.tags())
            for i, d in enumerate(a.descriptions, 1):
                if d:
                    b.set_band_description(i, d)


def pull_date(name: str, site: Dict, date: str, out: str = OUT) -> None:
    """One date by the study's own recipe (gee_data_collection.collect_date), and Dynamic World on the same grid."""
    import ee

    import gee_data_collection as gdc
    from backend.web import live as LIVE
    from backend.web.config import from_env
    from data_tools import real_cloud_export as RCE
    from land_cover import build_dw_snapshot
    from semantics.dw_labels import DW_CLASS_BANDS
    from utils.atomic_io import replace_with_retry
    from validate_export import validate_geotiff_pair

    b = box(site["lat"], site["lon"])
    if LIVE.overlaps_test(from_env(), b):
        raise RuntimeError("too near a site held out for testing")
    gdc.init()
    tmp = os.path.join(out, ".partial", f"{name}_{date}")
    os.makedirs(tmp, exist_ok=True)
    paths = gdc.collect_date(ee.Geometry.Rectangle(b), date, name, out_dir=tmp)
    validate_geotiff_pair(paths["s1"], paths["s2"])
    grid = RCE.aoi_grid(name, data_dir=tmp)
    dw = build_dw_snapshot(RCE.region_of(grid), date, window_days=gdc.DEFAULT_WINDOW_DAYS, bands=DW_CLASS_BANDS)
    RCE.download_to_grid(dw.multiply(200).round().toUint8(), grid, os.path.join(tmp, f"{name}_{date}_DW.tif"), np.uint8, 255, DW_CLASS_BANDS,
                         {"dw_scene": f"nearest scene with coverage to {date} (+/-{gdc.DEFAULT_WINDOW_DAYS} d)", "prob_scale": "200",
                          "bands": ",".join(DW_CLASS_BANDS), "more_sites": "1"})
    for k in KINDS:
        file = f"{name}_{date}_{k}.tif"
        squeeze(os.path.join(tmp, file), os.path.join(tmp, "packed.tif"))
        replace_with_retry(os.path.join(tmp, "packed.tif"), os.path.join(out, file))
    shutil.rmtree(tmp, ignore_errors=True)  # only what this pull wrote itself


def pull_season(job) -> Dict:
    """The first date of a season that can be had."""
    name, site, season, out = job
    said, t0 = [], time.time()
    for date in site["dates"][season]:
        if have(name, date, out):
            return {"name": name, "season": season, "date": date, "failed": said, "seconds": 0.0}
        for again in range(2):  # a time-out is worth a second try, a missing image is not
            try:
                pull_date(name, site, date, out)
                return {"name": name, "season": season, "date": date, "failed": said, "seconds": round(time.time() - t0, 1)}
            except Exception as exc:
                why = f"{type(exc).__name__}: {exc}".splitlines()[0][:160]
                if "No cloud-free" in why or "No Sentinel-1" in why or "No Dynamic World" in why or again:
                    said.append(f"{date}: {why}")
                    break
                time.sleep(5)
    return {"name": name, "season": season, "date": None, "failed": said, "seconds": round(time.time() - t0, 1)}


def pull(jobs: int, only: Sequence[str] = (), out: str = OUT) -> None:
    sites = {n: s for n, s in read_list().items() if not only or n in only}
    os.makedirs(out, exist_ok=True)
    todo = [(n, s, k, out) for n, s in sites.items() for k in (0, 1)]
    t0, ok = time.time(), 0
    with ProcessPoolExecutor(jobs) as ex:
        for i, f in enumerate(as_completed([ex.submit(pull_season, j) for j in todo]), 1):
            r = f.result()
            ok += r["date"] is not None
            print(f"{i:3d}/{len(todo)} {r['name']} {r['date'] or 'NOTHING'} ({r['seconds']:.0f} s){'; not ' + '; '.join(r['failed']) if r['failed'] else ''}", flush=True)
    print(f"done: {ok} of {len(todo)} dates in {(time.time() - t0) / 60:.1f} min")


def check(out: str = OUT) -> Dict:
    """Scenes, visible ground and classes of what arrived, per role."""
    from semantics.dw_labels import IGNORE_INDEX
    from semantics.train_soft import load_scenes

    res = {}
    for role in ("learn", "fresh"):
        store = load_scenes(names(role), out)
        n = np.zeros(len(CLASSES))
        for v in store.values():
            n += np.bincount(v[3][v[3] != IGNORE_INDEX], minlength=len(CLASSES))
        res[role] = {"sites": len({k[0] for k in store}), "scenes": len(store), "visible": round(float(np.mean([v[2].mean() for v in store.values()])), 3),
                     "sure": round(float(np.mean([(v[3] != IGNORE_INDEX).mean() for v in store.values()])), 3),
                     "classes": dict(zip(CLASSES, (n / n.sum()).round(3).tolist()))}
    print(json.dumps(res, indent=1))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", choices=["pick", "pull", "check"])
    ap.add_argument("--per-class", type=int, default=400, help="pick: random points per class")
    ap.add_argument("--jobs", type=int, default=4, help="pull: dates at a time")
    ap.add_argument("--only", nargs="*", default=[], help="pull: these sites only")
    a = ap.parse_args(argv)
    {"pick": lambda: pick(a.per_class), "pull": lambda: pull(a.jobs, a.only), "check": check}[a.part]()


if __name__ == "__main__":
    main()
