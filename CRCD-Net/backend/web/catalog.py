"""AOI catalogue, the test-split guard, and an in-memory LRU of loaded scenes.

The guard FAILS CLOSED: if ``evaluation/splits.json`` cannot be read, no scene is listed or served (the test split
is frozen until the user's Phase 5 sign-off, and without the file we cannot tell which AOIs are test). Test AOIs
are matched case-insensitively (Windows file names are), refused with 403 before any file is touched, never listed,
and their names never appear in a response. A request must also name an AOI that is in the catalogue exactly.
"""
from __future__ import annotations

import os
import re
import threading
from collections import OrderedDict
from typing import Dict, List, Optional

import numpy as np

from backend.web.config import WebConfig
from dashboard import methods as MT

AOI_RE = re.compile(r"^[A-Za-z0-9_-]{1,120}$")
LIVE_PREFIX = "live_"  # live areas (backend/web/live.py) are named live_<s>_<w>_<n>_<e> and saved in cfg.live
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class WebError(Exception):
    status = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class BadRequest(WebError):
    status = 400


class Refused(WebError):
    status = 403


class NotFound(WebError):
    status = 404


class Unavailable(WebError):
    status = 503


TEST_REFUSAL = ("this AOI is in the frozen test split; it stays hidden until the Phase 5 sign-off "
                "(only train and val AOIs are served)")


# ================================================================ splits / guard
def _mtime(path: str) -> float:
    try:
        return os.path.getmtime(path)
    except OSError:
        return -1.0


def read_splits(cfg: WebConfig) -> Dict[str, List[str]]:
    import json

    try:
        with open(cfg.splits_path, encoding="utf-8") as f:
            s = json.load(f)
        test = s["test"]
        if not isinstance(test, list):
            raise ValueError("'test' is not a list")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise Unavailable(f"evaluation/splits.json could not be read ({type(exc).__name__}); scenes are not served "
                          "because test-split AOIs could not be screened out") from exc
    return {k: [str(a) for a in s.get(k, []) if isinstance(a, str)] for k in ("train", "val", "test")}


def test_names(cfg: WebConfig) -> set:
    return {a.lower() for a in read_splits(cfg)["test"]}


def is_test(aoi: str, cfg: WebConfig) -> bool:
    return str(aoi).strip().lower() in test_names(cfg)


def check_name(aoi) -> str:
    if not isinstance(aoi, str) or not AOI_RE.match(aoi):
        raise BadRequest("aoi must be letters, digits, '_' or '-'")
    return aoi


def check_date(date) -> str:
    if not isinstance(date, str) or not DATE_RE.match(date):
        raise BadRequest("date must be YYYY-MM-DD")
    return date


def is_live(aoi) -> bool:
    return isinstance(aoi, str) and aoi.startswith(LIVE_PREFIX)


def scene_dir(cfg: WebConfig, aoi: str) -> str:
    """The folder holding an AOI's GeoTIFFs: live areas apart from the study's data/."""
    return cfg.live if is_live(aoi) else cfg.data_dir


def split_label(aoi: str, splits: Dict[str, List[str]]) -> str:
    for k in ("train", "val"):
        if aoi in splits.get(k, []):
            return k
    return "unassigned"


# ================================================================ catalogue
class Catalog:
    """aoi -> {aoi, split, dates, dw_dates, bounds (s, w, n, e), center (lat, lon)}; rebuilt when data/, the live
    folder or splits.json changes (a directory's mtime changes when files are added or removed). Live areas get
    split "live": they are outside the study (no split), pulled on request."""

    def __init__(self):
        self._lock = threading.Lock()
        self._key = None
        self._items: Dict[str, Dict] = {}

    def items(self, cfg: WebConfig) -> Dict[str, Dict]:
        splits = read_splits(cfg)  # fail closed before anything is listed
        key = (cfg.data_dir, cfg.live, cfg.splits_path, _mtime(cfg.splits_path), _mtime(cfg.data_dir), _mtime(cfg.live))
        with self._lock:
            if key != self._key:
                self._items = self._build(cfg, splits)
                self._key = key
            return self._items

    @staticmethod
    def _build(cfg: WebConfig, splits) -> Dict[str, Dict]:
        banned = {a.lower() for a in splits["test"]}
        out: Dict[str, Dict] = {}
        found = []
        if os.path.isdir(cfg.data_dir):
            found += [(a, d, cfg.data_dir) for a, d in MT.list_scenes(cfg.data_dir, cfg.splits_path).items()
                      if not is_live(a)]
        if os.path.isdir(cfg.live):
            found += [(a, d, cfg.live) for a, d in MT.list_scenes(cfg.live, cfg.splits_path).items() if is_live(a)]
        for aoi, dates, folder in found:
            if aoi.lower() in banned or not AOI_RE.match(aoi):
                continue
            bounds = None
            try:
                from dashboard.leaflet_map import bounds_from_geotiff

                bounds = [round(x, 6) for x in bounds_from_geotiff(os.path.join(folder, f"{aoi}_{dates[0]}_S2.tif"))]
            except Exception:  # a map position is optional
                bounds = None
            out[aoi] = {
                "aoi": aoi,
                "split": "live" if is_live(aoi) else split_label(aoi, splits),
                "dates": list(dates),
                "dw_dates": [d for d in dates if os.path.exists(os.path.join(folder, f"{aoi}_{d}_DW.tif"))],
                "bounds": bounds,
                "center": None if bounds is None else [round((bounds[0] + bounds[2]) / 2, 5),
                                                       round((bounds[1] + bounds[3]) / 2, 5)],
            }
        return out

    def resolve(self, cfg: WebConfig, aoi, date=None) -> Dict:
        """Validate a request: well-formed name, NOT a test AOI (403, checked before existence), in the catalogue,
        and (if given) one of its dates. Returns the catalogue entry."""
        check_name(aoi)
        if is_test(aoi, cfg):
            raise Refused(TEST_REFUSAL)
        item = self.items(cfg).get(aoi)
        if item is None:
            raise NotFound("unknown AOI (train and val AOIs, and live areas, with an S1/S2 pair only)")
        if date is not None:
            check_date(date)
            if date not in item["dates"]:
                raise NotFound(f"no S1/S2 pair for this AOI on {date}")
        return item


# ================================================================ scenes
def _read_tif(path: str) -> np.ndarray:
    import rasterio

    with rasterio.open(path) as src:
        return np.moveaxis(src.read().astype("float32"), 0, -1)


def load_scene(cfg: WebConfig, aoi: str, date: str) -> MT.Scene:
    """Same result as ``dashboard.methods.load_scene`` (validated pair, valid mask, DW labels, WGS84 bounds), but it
    reads the pair through ``validate_export`` directly: ``local_preprocessing`` pulls in the Earth Engine client,
    which costs ~15 s on a busy CPU before the first map layer could be drawn."""
    if is_test(aoi, cfg):
        raise Refused(TEST_REFUSAL)
    from semantics.dw_labels import load_dw_labels
    from validate_export import validate_geotiff_pair

    folder = scene_dir(cfg, aoi)
    s1_p = os.path.join(folder, f"{aoi}_{date}_S1.tif")
    s2_p = os.path.join(folder, f"{aoi}_{date}_S2.tif")
    validate_geotiff_pair(s1_p, s2_p)
    s1, s2 = _read_tif(s1_p), _read_tif(s2_p)
    valid = MT.valid_mask(s1, s2)
    lab = load_dw_labels(aoi, date, folder, valid=valid)
    try:
        from dashboard.leaflet_map import bounds_from_geotiff

        bounds = bounds_from_geotiff(s2_p)
    except Exception:
        bounds = None
    return MT.Scene(aoi, date, s1, s2, valid, None if lab is None else lab[0], bounds)


class SceneCache:
    """Small LRU of loaded scenes (a map view asks for three layers of the same scene at once)."""

    def __init__(self, maxsize: int = 6, loader=load_scene):
        self.maxsize = maxsize
        self.loader = loader
        self._lock = threading.Lock()
        self._d: "OrderedDict[tuple, MT.Scene]" = OrderedDict()

    def load(self, cfg: WebConfig, aoi: str, date: str) -> MT.Scene:
        folder = scene_dir(cfg, aoi)
        key = (folder, aoi, date, _mtime(os.path.join(folder, f"{aoi}_{date}_S2.tif")))
        with self._lock:  # scenes are ~1 MB and load in well under a second: serialising is fine
            if key in self._d:
                self._d.move_to_end(key)
                return self._d[key]
            sc = self.loader(cfg, aoi, date)
            self._d[key] = sc
            while len(self._d) > self.maxsize:
                self._d.popitem(last=False)
            return sc


def source_mtime(cfg: WebConfig, aoi: str, date: str, kinds=("S1", "S2", "DW")) -> float:
    folder = scene_dir(cfg, aoi)
    return max(_mtime(os.path.join(folder, f"{aoi}_{date}_{k}.tif")) for k in kinds)


def public_item(item: Dict) -> Dict:
    return {k: item[k] for k in ("aoi", "split", "dates", "dw_dates", "bounds", "center")}


def counts(cfg: WebConfig, items: Optional[Dict[str, Dict]] = None) -> Dict[str, int]:
    splits = read_splits(cfg)
    items = items if items is not None else {}
    return {"train": sum(1 for i in items.values() if i["split"] == "train"),
            "val": sum(1 for i in items.values() if i["split"] == "val"),
            "live": sum(1 for i in items.values() if i["split"] == "live"),
            "test_withheld": len(splits["test"]),
            "scenes": sum(len(i["dates"]) for i in items.values() if i["split"] != "live")}  # the study's scenes
