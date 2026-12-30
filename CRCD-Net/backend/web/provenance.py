"""Where a site changed over its dates, how likely that is, and since when: the Provenance page, cached under
``web_cache/provenance/<key>/``.

``provenance/change_story.py`` does the reading. The trained classifiers give every pixel five class probabilities on each
date; "one class throughout" is weighed against "another class from some date on"; together with how far the optical and
the radar image moved this becomes a likelihood.
    - two recipes are read together, the three runs of the web app's classifier and one run of ``SECOND``, each recipe
      counting half: on the validation sites more of what they show is right (section X.3). Without that file, or with
      another classifier, a site is read by the classifier alone, with the four numbers that belong to it;
    - every date must be in the catalogue, so each one is a real observation, and test-split AOIs are refused there before
      anything runs;
    - there are three bars (``change_story.BARS``): pixels are shown from 15%, 30% or 50% on. Each has its own maps, its own
      hotspots and a GeoJSON of their outlines; one GeoTIFF holds the numbers behind all three;
    - swaps between farmland and forest are a kind of their own, since they are right about one time in four in a region new
      to the classifier (section AB). An area outside the study is therefore read without them unless ``swaps=1`` asks for
      them, a site of the study with them unless ``swaps=0``; a run without them says how much ground that is.

How often it is right at each bar was measured on the validation sites (docs/experiments.md sections V, X.3 and AB). Those
numbers are not part of a run: ``backend/web/ablation.py`` reads them from the logs. They hold for the classifiers they were
measured with, so a run names its own and the page compares.

Until 29 December 2026 this page ran the hand-set rules of August (``run_provenance_pipeline.py``, still in the repository
and in the Streamlit console). On the same sites those were right for 15% of the pixels they flagged.
"""
from __future__ import annotations

import datetime
import io
import os
import re
import threading
import time
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from backend.web import cache as C
from backend.web import geotiff as GT
from backend.web import render as R
from backend.web.catalog import BadRequest, Catalog, NotFound, SceneCache, scene_dir, source_mtime
from backend.web.compare import INFERENCE_LOCK, WEB_DEFAULT_CLASSIFIER, _ckpt_sig, classified, limited_threads, load_runs, recipe_of, resolve_checkpoint, run_files
from backend.web.config import WebConfig
from dashboard import methods as MT
from provenance import change_story as CS

VERSION = 10  # 5 (2026-12-29): the measured change reading instead of the hand-set rules; 8 (2026-12-30): swaps are a kind of their own;
# 9: a GeoTIFF without swaps does not name them either; 10: two recipes read together
SECOND = "semantics/weights/soft/s1_s0.pt"  # soft targets, averaged weights and jitter, all 25 training sites (section X.3)
MIN_DATES, MAX_DATES = 2, 8
MAX_HOTSPOTS = 400
PIXEL_M = 10.0
HECTARES = PIXEL_M ** 2 / 1e4  # per pixel
MIN_JUDGED, MIN_CHANGED = 30, 200  # pixels; with fewer a share says nothing (the evaluation's limit for the second)
GIS_FILES = re.compile(r"^(hotspots_[a-z]{1,16}\.geojson|change\.tif)$")

NOTE = ("Each likelihood is how often Dynamic World's class changed too, on pixels like that one. It is agreement with "
        "Dynamic World, not ground truth, and it was measured after the study's one test run, on the validation sites.")

# ---------------------------------------------------------------- palettes (RGB); names always travel with them
LIKELIHOOD = [("15", "15 to 30%", (133, 92, 62)), ("30", "30 to 50%", (201, 121, 44)), ("50", "50 to 70%", (247, 176, 52)),
              ("70", "Over 70%", (255, 236, 153))]
LIKELIHOOD_FROM = (0.15, 0.30, 0.50, 0.70)
# the same hues as the two-date change map (render.CHANGE_COLORS), so a colour means one thing in the whole app
KINDS = [
    ("urban", "Urban expansion", R.CHANGE_COLORS["urban_gain"], ("URBANIZATION",)),
    ("veg_loss", "Vegetation loss or clearing", R.CHANGE_COLORS["forest_loss"],
     ("DEFORESTATION", "LAND_DEGRADATION")),
    ("water", "Water gain or loss", R.CHANGE_COLORS["water_change"], ("WATER_LOSS", "INUNDATION")),
    ("regrowth", "Regrowth or greening", (61, 201, 126), ("REVEGETATION", "GREENING")),
    ("swap", "Between farmland and forest", (242, 234, 140), ()),
    ("other", "Other class change", R.CHANGE_COLORS["other"], ("REDEVELOPMENT",)),
]
SINCE = np.array([(104, 78, 168), (74, 148, 196), (150, 214, 160), (250, 244, 170)], float)  # the first date to the last


def since_palette(dates: Sequence[str]) -> List[tuple]:
    """One entry per date a change can first show on, dark for the early ones, light for the recent ones."""
    n = len(dates) - 1
    at = np.linspace(0, len(SINCE) - 1, n) if n > 1 else np.array([len(SINCE) - 1.0])
    rgb = np.stack([np.interp(at, np.arange(len(SINCE)), SINCE[:, k]) for k in range(3)], 1).round().astype(int)
    return [(d, d, tuple(int(v) for v in c)) for d, c in zip(dates[1:], rgb)]


def _legend(entries) -> List[Dict]:
    return [{"id": e[0], "label": e[1], "color": "#%02x%02x%02x" % tuple(e[2])} for e in entries]


# ---------------------------------------------------------------- request
def parse_dates(raw: Optional[str], available: Sequence[str]) -> List[str]:
    """'a,b,c' -> sorted unique dates, each one of the site's catalogued dates; default: all of them (the last
    MAX_DATES when there are more)."""
    if raw is None or not str(raw).strip():
        dates = list(available)[-MAX_DATES:]
    else:
        dates = sorted({d.strip() for d in str(raw).split(",") if d.strip()})
        bad = [d for d in dates if d not in available]
        if bad:
            raise BadRequest(f"not a date of this site: {', '.join(bad[:3])}")
    if len(dates) < MIN_DATES:
        have = f"this site has only {len(available)}" if len(available) < MIN_DATES else "pick more"
        raise BadRequest(f"at least {MIN_DATES} dates are needed to see a change; {have}")
    if len(dates) > MAX_DATES:
        raise BadRequest(f"at most {MAX_DATES} dates per run")
    return sorted(dates)


# ---------------------------------------------------------------- maps
def _rgba(level_map: np.ndarray, palette, mask: np.ndarray) -> bytes:
    from PIL import Image

    h, w = level_map.shape
    out = np.zeros((h, w, 4), np.uint8)
    for i, entry in enumerate(palette):
        out[mask & (level_map == i)] = (*entry[2], 255)
    buf = io.BytesIO()
    Image.fromarray(out).save(buf, format="PNG", compress_level=6)
    return buf.getvalue()


def map_shares(level_map: np.ndarray, palette, mask: np.ndarray, n_valid: int) -> List[dict]:
    """Pixels and share of the site per level, counted over the pixels the map draws (``mask``)."""
    out = []
    for i, entry in enumerate(palette):
        px = int((mask & (level_map == i)).sum())
        out.append({"id": entry[0], "pixels": px, "fraction": px / max(1, n_valid)})
    return out


def kind_table() -> np.ndarray:
    """(5, 5) index into KINDS for a change from one class (row) to another (column); -1 on the diagonal."""
    from provenance.trajectory_engine import TRANSITION_DEFINITIONS

    ids = [k[0] for k in KINDS]
    other = ids.index("other")
    of = {cat: i for i, k in enumerate(KINDS) for cat in k[3]}
    out = np.full((5, 5), other, np.int16)
    for (a, b), (_name, _severity, category) in TRANSITION_DEFINITIONS.items():
        out[a, b] = of.get(category, other)
    a, b = np.indices(out.shape)
    out[CS.is_swap(a, b)] = ids.index("swap")
    np.fill_diagonal(out, -1)
    return out


# ---------------------------------------------------------------- places
class _Grid:
    """Rows and columns of a scene to longitude and latitude, from its GeoTIFF. Without one (or without rasterio)
    `ok` is False and a run has no coordinates."""

    def __init__(self, path: str, shape):
        self.ok = False
        try:
            import rasterio

            with rasterio.open(path) as src:
                self.transform, self.crs = src.transform, src.crs
                self.ok = src.crs is not None and (src.height, src.width) == tuple(shape)
        except Exception:
            pass

    def lonlat(self, row: float, col: float) -> Optional[List[float]]:
        if not self.ok:
            return None
        from rasterio.transform import xy
        from rasterio.warp import transform

        x, y = xy(self.transform, row, col)  # the pixel's centre
        lon, lat = transform(self.crs, "EPSG:4326", [float(x)], [float(y)])
        return [round(lon[0], 6), round(lat[0], 6)]

    def outlines(self, rank: np.ndarray) -> Dict[int, Dict]:
        """{rank: GeoJSON geometry in longitude and latitude}"""
        if not self.ok:
            return {}
        from rasterio.features import shapes
        from rasterio.warp import transform_geom

        out: Dict[int, Dict] = {}
        for geom, v in shapes(rank.astype(np.int32), mask=rank > 0, connectivity=8, transform=self.transform):
            g = transform_geom(self.crs, "EPSG:4326", geom, precision=6)
            if int(v) in out:  # one hotspot in several rings: keep them together
                a = out[int(v)]
                parts = a["coordinates"] if a["type"] == "MultiPolygon" else [a["coordinates"]]
                out[int(v)] = {"type": "MultiPolygon", "coordinates": [*parts, g["coordinates"]]}
            else:
                out[int(v)] = g
        return out


def second_opinion(labels: Sequence[Optional[np.ndarray]], valid: np.ndarray) -> Optional[Tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Dynamic World's word on the first and the last date: (where it is sure of both, where its class changed, where it changed
    other than between farmland and forest). None when one of the two dates has no labels. The first two are the masks of
    evaluation/change_story_eval.py."""
    first, last = labels[0], labels[-1]
    if first is None or last is None:
        return None
    sure = valid & (first != 255) & (last != 255)
    moved = sure & (first != last)
    return (sure, moved, moved & ~CS.is_swap(first, last)) if sure.any() else None


def agreement(shown: np.ndarray, sure: np.ndarray, moved: np.ndarray, rest: np.ndarray) -> Dict[str, Optional[float]]:
    """Of the pixels shown the share that changed for Dynamic World too (`right`), of all that changed there the share shown
    (`found`), and the same without swaps between farmland and forest (`found_rest`)."""
    judged, hit = int((shown & sure).sum()), int((shown & moved).sum())
    part = lambda m: int((shown & m).sum()) / int(m.sum()) if int(m.sum()) >= MIN_CHANGED else None  # noqa: E731
    return {"right": hit / judged if judged >= MIN_JUDGED else None, "found": part(moved), "found_rest": part(rest)}


def hotspot_records(spots: List[CS.Patch], rank: np.ndarray, probs: np.ndarray, dates: Sequence[str], classes: Sequence[str],
                    kinds: np.ndarray, grid: _Grid, opinion=None) -> List[Dict]:
    """The hotspots as the page lists them. ``trajectory``: per date the class with the highest mean probability over the
    hotspot, and that probability. ``dw``: of its pixels the share Dynamic World is sure of on both dates, and of those the
    share that changed there too."""
    n = len(spots)
    if not n:
        return []
    inside = rank > 0
    at = rank[inside]
    size = np.maximum(np.bincount(at, minlength=n + 1), 1)
    mean = np.stack([[np.bincount(at, weights=probs[t][inside][:, k], minlength=n + 1) / size for k in range(probs.shape[-1])]
                     for t in range(len(dates))])  # (T, K, n + 1)
    sure, moved = (np.bincount(rank[inside & m], minlength=n + 1) for m in opinion[:2]) if opinion else (None, None)
    out = []
    for s in spots:
        p = mean[:, :, s.rank]
        out.append({
            "rank": s.rank, "bounding_box": list(s.box), "centre": list(s.centre), "lonlat": grid.lonlat(*s.centre),
            "area_pixels": s.pixels, "area_hectares": round(s.pixels * HECTARES, 2),
            "likelihood": round(s.likelihood, 3), "expected_hectares": round(s.expected * HECTARES, 2),
            "kind": KINDS[kinds[s.before, s.after]][0], "previous_class": classes[s.before], "current_class": classes[s.after],
            "same_kind": round(s.share, 3), "first_seen": dates[s.step], "last_before": dates[s.step - 1],
            "optical": round(s.optical, 2), "radar": round(s.radar, 2),
            "dw": {"sure": round(float(sure[s.rank] / size[s.rank]), 3),
                   "changed": round(float(moved[s.rank] / sure[s.rank]), 3) if sure[s.rank] else None} if opinion else None,
            "trajectory": [{"class": classes[int(q.argmax())], "probability": round(float(q.max()), 3)} for q in p],
        })
    return out


def geojson(records: List[Dict], outlines: Dict[int, Dict], settings: Dict, bar: float) -> Dict:
    keep = ("rank", "previous_class", "current_class", "likelihood", "area_hectares", "first_seen", "last_before", "optical", "radar")
    return {"type": "FeatureCollection", "name": f"crcd_changes_{settings['aoi']}",
            "note": f"CRCD-Net change reading, {settings['dates'][0]} to {settings['dates'][-1]}, pixels of {bar:.0%} likelihood or more"
                    f"{'' if settings['swaps'] else ', without swaps between farmland and forest'}. {NOTE}",
            "features": [{"type": "Feature", "geometry": outlines[r["rank"]], "properties": {k: r[k] for k in keep}}
                         for r in records if r["rank"] in outlines]}


# ---------------------------------------------------------------- run
def second_recipe(cfg: WebConfig, ckpt: Optional[str]) -> Optional[str]:
    """The file read together with the classifier `ckpt`: only the web app's own has one, and only where it is on disk."""
    ours = bool(ckpt and WEB_DEFAULT_CLASSIFIER) and recipe_of(ckpt) == recipe_of(WEB_DEFAULT_CLASSIFIER)
    return SECOND if ours and os.path.isfile(MT.resolve(SECOND, cfg.root)) else None


def networks(cfg: WebConfig, ckpt: Optional[str]) -> List[str]:
    """The files a site is read with: the runs of the classifier, then the second recipe."""
    second = second_recipe(cfg, ckpt)
    return [*run_files(ckpt, cfg), *([second] if second else [])]


def _run_key(cfg: WebConfig, settings: Dict) -> str:
    """The cache key of a run: its settings, the engine version, the classifiers and the source files' times."""
    sig = [source_mtime(cfg, settings["aoi"], d, kinds=("S1", "S2")) for d in settings["dates"]]
    return C.key_of({"v": VERSION, **settings, "src": sig, "clf_sig": [_ckpt_sig(p, cfg) for p in networks(cfg, settings["classifier_ckpt"])]})


def run_provenance(cfg: WebConfig, aoi, raw_dates, catalog: Catalog, scenes: SceneCache, backends: MT.Backends,
                   lock: threading.Lock = INFERENCE_LOCK, swaps: Optional[bool] = None) -> Dict:
    from utils.visualization import CLASS_NAMES, s2_to_rgb, stretch_limits

    item = catalog.resolve(cfg, aoi)  # the guard: test AOIs are refused here, before anything runs
    dates = parse_dates(raw_dates, item["dates"])
    for d in dates:
        catalog.resolve(cfg, aoi, d)
    ckpt = resolve_checkpoint("classifier", None, cfg)
    swaps = item["split"] != "live" if swaps is None else bool(swaps)
    settings = {"aoi": aoi, "split": item["split"], "dates": dates, "swaps": swaps, "classifier_ckpt": ckpt}
    key = _run_key(cfg, settings)
    final = os.path.join(C.ensure_dir(cfg.cache_dir, "provenance"), key)
    man = C.read_json(os.path.join(final, "manifest.json"))
    if man:
        return {**man, "cached": True}

    t0 = time.time()
    sc = [scenes.load(cfg, aoi, d) for d in dates]
    if any(s.valid.shape != sc[0].valid.shape for s in sc):
        raise BadRequest("the dates of this site are not on one pixel grid")
    valid = np.logical_and.reduce([s.valid for s in sc])
    if not valid.any():
        raise NotFound("no pixel was seen on all of these dates")
    runs = load_runs(networks(cfg, ckpt), cfg, backends)
    second = SECOND if any(p == SECOND for p, _ in runs) else None  # what was read, not what was asked for: the numbers go with it
    with lock, limited_threads(cfg.threads):
        probs = np.stack([classified(cfg, aoi, d, s, runs, backends) for d, s in zip(dates, sc)])
        read = CS.read_changes([(s.s1, s.s2) for s in sc], probs, valid, CS.PAIR if second else CS.WEIGHTS, swaps=swaps)

    n_valid = int(valid.sum())
    limits = stretch_limits(np.concatenate([s.s2 for s in sc], 0), np.concatenate([s.valid for s in sc], 0))
    since = since_palette(dates)
    kinds = kind_table()
    src = os.path.join(scene_dir(cfg, aoi), f"{aoi}_{dates[-1]}_S2.tif")
    grid = _Grid(src, valid.shape)
    level = np.digitize(read.likelihood, LIKELIHOOD_FROM) - 1
    opinion = second_opinion([s.labels for s in sc], valid)

    with C.ResultDir(final) as tmp:
        def put(name: str, data: bytes) -> str:
            C.write_bytes(os.path.join(tmp, name), data)
            return name

        frames = []
        for i, (d, s) in enumerate(zip(dates, sc)):
            cls = probs[i].argmax(-1)
            frames.append({"index": i, "date": d,
                           "images": {"optical": put(f"opt_{i}.png", R.to_png(s2_to_rgb(s.s2, limits, s.valid), s.valid)),
                                      "sar": put(f"sar_{i}.png", R.to_png(R.sar_false_color(s.s1, s.valid), s.valid)),
                                      "landcover": put(f"lc_{i}.png", R.class_png(cls, s.valid))},
                           "class_fractions": [float(((cls == c) & valid).sum() / n_valid) for c in range(len(CLASS_NAMES))]})
        bars = {}
        for name, bar in CS.BARS.items():
            shown = valid & (read.likelihood >= bar)
            spots, rank = CS.patches(read, bar, CS.MIN_PIXELS)
            before, after, step = CS.named(read, spots, rank)
            told = shown & (step > 0)
            layers = {"likelihood": (level, LIKELIHOOD, shown), "kind": (kinds[before, after], KINDS, told), "since": (step - 1, since, told)}
            records = hotspot_records(spots[:MAX_HOTSPOTS], np.where(rank <= MAX_HOTSPOTS, rank, 0), probs, dates, CLASS_NAMES, kinds,
                                      grid, opinion)
            if grid.ok:
                C.write_json(os.path.join(tmp, f"hotspots_{name}.geojson"),
                             geojson(records, grid.outlines(np.where(rank <= MAX_HOTSPOTS, rank, 0)), settings, bar))
            bars[name] = {
                "from": bar,
                "maps": {k: put(f"{k}_{name}.png", _rgba(*v)) for k, v in layers.items()},
                "map_shares": {k: map_shares(*v, n_valid) for k, v in layers.items()},
                "shown_fraction": int(shown.sum()) / n_valid, "shown_hectares": round(int(shown.sum()) * HECTARES, 2),
                "aside_fraction": None if swaps else int((valid & (read.every >= bar) & ~shown).sum()) / n_valid,
                "agreement": agreement(shown, *opinion) if opinion else None,
                "hotspots": records, "hotspots_total": len(spots),
            }
        tifs = GT.write_story(tmp, src, read.likelihood, read.before, read.after, read.step, valid, {**settings, "classifier": " and ".join(_stem(p) for p in (ckpt, second) if p)})
        man = {
            "key": key, "version": VERSION,
            "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "settings": settings, "shape": list(valid.shape), "pixel_size_m": PIXEL_M, "classes": list(CLASS_NAMES),
            "frames": frames, "bars": bars,
            "legends": {"likelihood": _legend(LIKELIHOOD), "kind": _legend(KINDS), "since": _legend(since)},
            "files": {"geotiff": bool(tifs), "geojson": grid.ok},
            "classifier": _stem(ckpt), "second": name_of(second), "runs": len(runs), "elapsed": round(time.time() - t0, 2), "note": NOTE,
        }
        C.write_json(os.path.join(tmp, "manifest.json"), man)
    return {**C.jsonable(man), "cached": False}


def _stem(path: Optional[str]) -> str:
    return os.path.splitext(os.path.basename(path or ""))[0]


def name_of(ckpt: Optional[str]) -> Optional[str]:
    """What a recipe is called in a run and in its record: the file without its folder, seed and ending."""
    return _stem(recipe_of(ckpt)) if ckpt else None


def download_name(man: Dict, filename: str) -> str:
    """What a saved file is called on the visitor's disk."""
    s = man["settings"]
    name, kind = os.path.splitext(filename)
    return f"crcd_{name}{'' if s['swaps'] else '_without_swaps'}_{s['aoi']}_{s['dates'][0]}_{s['dates'][-1]}{kind}"

