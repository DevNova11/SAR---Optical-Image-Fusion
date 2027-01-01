"""Tests for the real-cloud tooling: data_tools/real_cloud_export.py and evaluation/real_cloud_eval.py.

No GEE, no network, no model weights, no frozen test data. The export planner runs against a fake `ee` module
(a small catalogue of S2 / S1 metadata); exports go through a fake `geemap` that writes a GeoTIFF. The evaluation
runs on synthetic GeoTIFFs written to tmp_path and on synthetic arrays, with tiny callables in place of models.

    python -I -m pytest -q tests/test_real_cloud.py
"""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import types
from unittest import mock

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from data_tools import real_cloud_export as RCE  # noqa: E402


def _load(name, rel_path):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel_path))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


RCV = _load("_test_rc_eval", "evaluation/real_cloud_eval.py")  # imports fusion.train_fusion (real ee/geemap import)
ST = _load("_test_rc_stats", "evaluation/stats.py")

SPLITS = RCE.load_splits()
VAL_AOI, VAL_AOI2 = "telangana_rural", "mandya_city"
TRAIN_AOI = "punjab_rural"
TEST_AOI = "kutch_flats"
CRS = "EPSG:32644"


def test_fixture_aois_are_in_the_expected_splits():
    assert VAL_AOI in SPLITS["val"] and VAL_AOI2 in SPLITS["val"]
    assert TRAIN_AOI in SPLITS["train"] and TEST_AOI in SPLITS["test"]


# ================================================================ helpers
def write_tif(path, arr, dtype, nodata, transform, crs=CRS, names=None, tags=None):
    import rasterio

    a = arr[None] if arr.ndim == 2 else np.moveaxis(arr, -1, 0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with rasterio.open(path, "w", driver="GTiff", dtype=dtype, count=a.shape[0], height=a.shape[1], width=a.shape[2],
                       crs=crs, transform=transform, nodata=nodata) as dst:
        dst.write(a.astype(dtype))
        for i, n in enumerate(names or [], 1):
            dst.set_band_description(i, n)
        if tags:
            dst.update_tags(**{k: str(v) for k, v in tags.items()})
    return path


def grid_transform(x0=300000.0, y0=2000000.0, res=10.0):
    from rasterio.transform import Affine

    return Affine(res, 0.0, x0, 0.0, -res, y0)


def ms(date: str, hour: int = 5) -> int:
    d = dt.date.fromisoformat(date)
    return int(dt.datetime(d.year, d.month, d.day, hour, 30, tzinfo=dt.timezone.utc).timestamp() * 1000)


# ================================================================ conventions match the main pipeline
def _assigned_constants(path, names):
    tree = ast.parse(open(path, encoding="utf-8").read())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in names:
                    out[t.id] = ast.literal_eval(node.value)
    return out


def test_constants_match_gee_data_collection_and_dw_labels():
    names = {"S2_COLLECTION", "S2_CLOUD_COLLECTION", "S1_COLLECTION", "S2_BANDS", "S1_BANDS", "NODATA", "DEFAULT_SCALE"}
    gdc_src = os.path.join(ROOT, "gee_data_collection.py")
    consts = _assigned_constants(gdc_src, names)
    assert consts.keys() == names
    for k, v in consts.items():
        assert getattr(RCE, k) == v, k
    thr = re.findall(r"clouds\.lt\((\d+)\)", open(gdc_src, encoding="utf-8").read())
    assert thr and int(thr[0]) == RCE.Config().cld_prb_thresh

    from semantics import dw_labels
    from validate_export import NODATA

    assert RCE.DW_BANDS == dw_labels.DW_CLASS_BANDS
    assert RCE.DW_PROB_SCALE == dw_labels.PROB_SCALE and RCE.DW_NODATA == dw_labels.DW_NODATA
    assert RCE.NODATA == NODATA


def test_paths_pair_with_existing_loaders():
    assert RCE.pair_path("R", "a", "2019-07-10", "s1").endswith(os.path.join("pairs", "a_2019-07-10_S1.tif"))
    assert RCE.pair_path("R", "a", "2019-07-10", "s2").endswith("a_2019-07-10_S2.tif")
    assert RCE.pair_path("R", "a", "2019-07-10", "dw").endswith("a_2019-07-10_DW.tif")
    assert RCE.mask_path("R", "a", "2019-07-10").endswith(os.path.join("masks", "a_2019-07-10_CLOUD.tif"))
    # S2REF must not look like an S2 file to fusion.train_fusion.list_scenes
    assert not RCE.pair_path("R", "a", "2019-07-10", "ref").endswith("_S2.tif")


# ================================================================ split guard (export)
def test_select_aois_never_includes_test():
    out = RCE.select_aois(SPLITS)
    assert {a for a, _ in out} == set(SPLITS["train"]) | set(SPLITS["val"])
    assert not {a for a, _ in out} & set(SPLITS["test"])
    assert RCE.select_aois(SPLITS, ("val",), [VAL_AOI]) == [(VAL_AOI, "val")]
    with pytest.raises(SystemExit, match="test"):
        RCE.select_aois(SPLITS, ("train", "val"), [TEST_AOI])
    with pytest.raises(SystemExit):
        RCE.select_aois(SPLITS, ("test",))
    with pytest.raises(SystemExit):
        RCE.select_aois(SPLITS, ("val",), [TRAIN_AOI])  # not in the selected split
    with pytest.raises(SystemExit):
        RCE.aoi_grid(TEST_AOI, "nowhere", SPLITS["test"])


def test_cli_refuses_test_split_and_test_aois():
    with pytest.raises(SystemExit):
        RCE.main(["--dry-run", "--offline", "--splits", "test"])
    with pytest.raises(SystemExit, match="test"):
        RCE.main(["--dry-run", "--offline", "--aois", TEST_AOI])
    with pytest.raises(SystemExit):
        RCE.main(["--offline"])  # --offline without --dry-run


# ================================================================ pure planning
def _cand(date, hide, cov=1.0, idx=None, cloud=None, shadow=None):
    return {"index": idx or f"{date.replace('-', '')}T050000_X_T44QKE", "date": date, "time_ms": ms(date),
            "tile_cloud": 50.0, "cloud": hide * 0.8 if cloud is None else cloud,
            "shadow": hide * 0.2 if shadow is None else shadow, "hide": hide, "coverage": cov}


def test_year_chunks():
    assert RCE.year_chunks("2018-03-01", "2020-02-01") == [("2018-03-01", "2019-01-01"), ("2019-01-01", "2020-01-01"),
                                                          ("2020-01-01", "2020-02-01")]
    assert RCE.year_chunks("2019-01-01", "2019-01-01") == []


def test_spread_order_is_a_permutation_that_starts_far_apart():
    items = list(range(9))
    order = RCE._spread(items)
    assert sorted(order) == items
    assert abs(order[0] - order[1]) >= 4


def test_plan_dates_pairs_masks_and_constraints():
    cfg = RCE.Config()
    cands = [_cand("2019-07-10", 0.50), _cand("2019-07-15", 0.00),       # pair, gap +5
             _cand("2019-07-20", 0.45),                                   # too close to 07-10 (min_sep 20)
             _cand("2020-08-01", 0.30), _cand("2020-08-20", 0.01),        # clear ref 19 d away: mask only
             _cand("2021-09-05", 0.70), _cand("2021-09-17", 0.00),        # pair, gap +12
             _cand("2022-06-01", 0.90),                                   # cover too high
             _cand("2018-10-10", 0.25, cov=0.5)]                          # outside the swath
    sel = RCE.plan_dates(cands, cfg, max_pairs=4, max_masks=8)
    assert [(p["t"], p["t_ref"], p["gap_days"]) for p in sel["pairs"]] == [("2019-07-10", "2019-07-15", 5),
                                                                            ("2021-09-05", "2021-09-17", 12)]
    dates = [m["date"] for m in sel["masks"]]
    assert dates == ["2019-07-10", "2020-08-01", "2021-09-05"]
    assert sel["n_cloudy"] == 4 and sel["n_clear"] == 3 and sel["n_pair_options"] == 3
    for p in sel["pairs"]:
        assert cfg.cover_lo <= p["cloudy"]["hide"] <= cfg.cover_hi and abs(p["gap_days"]) <= cfg.ref_window_days
        assert p["ref"]["hide"] <= cfg.clear_max
    one = RCE.plan_dates(cands, cfg, max_pairs=1, max_masks=1)
    assert [p["t"] for p in one["pairs"]] == ["2019-07-10"] and [m["date"] for m in one["masks"]] == ["2019-07-10"]
    no_s1 = RCE.plan_dates(cands, cfg, 4, 8, s1_lookup=lambda t: None if t == "2021-09-05" else
                           {"s1_window_days": 6, "s1_pass": "DESCENDING", "s1_dates": [t]})
    assert [p["t"] for p in no_s1["pairs"]] == ["2019-07-10"] and no_s1["pairs_without_s1"] == ["2021-09-05"]
    assert no_s1["pairs"][0]["s1_pass"] == "DESCENDING"


def test_plan_newest_takes_the_newest_date_that_can_be_filled():
    cfg = RCE.Config(cover_lo=0.05, cover_hi=0.80)
    radar = lambda t: None if t == "2026-12-14" else {"s1_window_days": 6, "s1_pass": "ASCENDING", "s1_dates": [t]}  # noqa: E731
    cands = [_cand("2026-11-20", 0.40), _cand("2026-12-04", 0.12), _cand("2026-12-24", 0.03), _cand("2026-12-14", 0.30),
             _cand("2026-12-19", 0.95), _cand("2026-12-17", 0.30, cov=0.6)]
    sel = RCE.plan_newest(cands, cfg, radar)
    (p,) = sel["pairs"]
    assert p["t"] == "2026-12-04" and p["t_ref"] is None and p["ref"] is None and p["gap_days"] is None
    assert p["cloudy"]["hide"] == 0.12 and p["s1_dates"] == ["2026-12-04"]
    assert sel["passed_over"] == [("2026-12-24", "3% under cloud or shadow"), ("2026-12-19", "95% under cloud or shadow"),
                                  ("2026-12-17", "shows only 60% of the area"), ("2026-12-14", "no radar image near it")]
    assert [n["date"] for n in p["near"]] == ["2026-12-14"]  # without a radar image of its own it can still show the ground
    assert RCE.plan_newest(cands[2:3], cfg, radar) == {"pairs": [], "passed_over": [("2026-12-24", "3% under cloud or shadow")]}
    (p,) = RCE.plan_newest([*cands, _cand("2026-12-09", 0.0)], cfg, radar)["pairs"]  # a clear image five days later helps to fill,
    assert p["t"] == "2026-12-04" and p["t_ref"] is None  # is no check, and does not make the cloudy one needless
    assert [n["date"] for n in p["near"]] == ["2026-12-09", "2026-12-14"]


def test_the_radar_image_is_looked_for_further_and_further_away(monkeypatch):
    asked, taken = [], {"2026-12-08": "DESCENDING"}

    def scenes(region, t, days):
        import datetime as dt

        asked.append(days)
        return [{"date": d, "pass": p} for d, p in taken.items() if abs((dt.date.fromisoformat(d) - dt.date.fromisoformat(t)).days) <= days]

    monkeypatch.setattr(RCE, "s1_scenes_near", scenes)
    study, newest = RCE.Config(), RCE.Config(s1_max_window_days=24)
    assert RCE.s1_windows(study) == [6, 12] and RCE.s1_windows(newest) == [6, 12, 24]
    assert RCE.s1_windows(RCE.Config(s1_max_window_days=6)) == [6] and RCE.s1_windows(RCE.Config(s1_max_window_days=20)) == [6, 12, 20]
    assert RCE.s1_lookup_fn("region", study)("2026-12-28") is None and asked == [6, 12]  # 20 days before: too far for the study's pairs
    del asked[:]
    got = RCE.s1_lookup_fn("region", newest)("2026-12-28")
    assert got == {"s1_window_days": 24, "s1_pass": "DESCENDING", "s1_dates": ["2026-12-08"]} and asked == [6, 12, 24]
    del asked[:]
    assert RCE.s1_lookup_fn("region", newest)("2026-12-13")["s1_window_days"] == 6 and asked == [6]  # the nearest window that has one


def test_neighbours_are_the_clearest_images_of_the_ten_days_around():
    from fusion.multidate import NEAR_DAYS

    cfg = RCE.Config()
    c = _cand("2026-12-14", 0.4)
    names = lambda cands: [n["date"] for n in RCE.neighbours(c, [c, *cands], cfg)]  # noqa: E731
    assert cfg.near_days == NEAR_DAYS
    assert names([_cand("2026-12-04", 0.5), _cand("2026-12-24", 0.5), _cand("2026-12-03", 0.1), _cand("2026-12-25", 0.1)]) == ["2026-12-04", "2026-12-24"]
    assert names([_cand("2026-12-09", 0.62), _cand("2026-12-19", 0.31), _cand("2026-12-24", 0.29)]) == ["2026-12-19", "2026-12-24", "2026-12-09"]
    assert names([_cand("2026-12-09", 0.85), _cand("2026-12-19", 0.3, cov=0.5)]) == []  # too cloudy; only a part of the area
    assert names([_cand("2026-12-09", 0.4), _cand("2026-12-19", 0.01), _cand("2026-12-24", 0.0)]) == ["2026-12-19", "2026-12-24", "2026-12-09"]
    many = [_cand(f"2026-12-{d:02d}", 0.5) for d in (5, 7, 10, 16, 18, 21)]
    assert names(many) == ["2026-12-16", "2026-12-10", "2026-12-18", "2026-12-07"]  # at most four, the nearest of the equally clear


def test_export_without_a_clear_date_writes_no_reference(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "ee", make_fake_ee({}))
    wrote = []
    monkeypatch.setattr(RCE, "download_to_grid", lambda image, grid, path, dtype, nodata, names, tags, overwrite=False: wrote.append((path, tags)) or path)
    import gee_data_collection as gdc
    monkeypatch.setattr(gdc, "build_s1_composite", lambda *a, **k: mock.MagicMock())
    grid = {"crs": CRS, "transform": list(grid_transform())[:6], "width": 24, "height": 20, "bounds": [300000.0, 1999800.0, 300240.0, 2000000.0]}
    pr = {"t": "2026-12-04", "t_ref": None, "gap_days": None, "ref": None, "cloudy": _cand("2026-12-04", 0.3), "s1_window_days": 6}
    plan = {"config": RCE.asdict(RCE.Config()), "aois": [{"aoi": "live_x", "split": "live", "grid": grid, "masks": [], "pairs": [pr]}]}
    said = []
    man = RCE.run_export(plan, str(tmp_path), test_aois=SPLITS["test"], log=said.append)
    done = man["aois"]["live_x"]["pairs"]["2026-12-04"]
    assert done["status"] == "ok" and done["t_ref"] is None and sorted(done["files"]) == ["mask", "s1", "s2"]
    assert sorted(os.path.basename(p).rsplit("_", 1)[1] for p, _ in wrote) == ["CLOUD.tif", "S1.tif", "S2.tif"]
    assert not any(k.startswith(("ref", "t_ref", "gap")) for _, tags in wrote for k in tags)
    assert any("no clear image near it" in m for m in said)


def test_export_brings_the_neighbours_as_files_of_their_own(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "ee", make_fake_ee({}))
    wrote = {}

    def download(image, grid, path, dtype, nodata, names, tags, overwrite=False):
        if "2026-12-09" in path and path.endswith("_S2.tif"):
            raise RuntimeError("no luck")
        wrote[os.path.relpath(path, tmp_path).replace(os.sep, "/")] = tags
        return path

    monkeypatch.setattr(RCE, "download_to_grid", download)
    import gee_data_collection as gdc
    monkeypatch.setattr(gdc, "build_s1_composite", lambda *a, **k: mock.MagicMock())
    grid = {"crs": CRS, "transform": list(grid_transform())[:6], "width": 24, "height": 20, "bounds": [300000.0, 1999800.0, 300240.0, 2000000.0]}
    pr = {"t": "2026-12-04", "t_ref": None, "gap_days": None, "ref": None, "cloudy": _cand("2026-12-04", 0.3), "s1_window_days": 6,
          "near": [_cand("2026-11-29", 0.2), _cand("2026-12-09", 0.4)]}
    plan = {"config": RCE.asdict(RCE.Config()), "aois": [{"aoi": "live_x", "split": "live", "grid": grid, "masks": [], "pairs": [pr]}]}
    said = []
    man = RCE.run_export(plan, str(tmp_path), test_aois=SPLITS["test"], log=said.append)
    done = man["aois"]["live_x"]["pairs"]["2026-12-04"]
    assert done["status"] == "ok" and [n["date"] for n in done["near"]] == ["2026-11-29"]  # one failed: the image is filled without it
    assert {"near/live_x_2026-11-29_S2.tif", "near/live_x_2026-11-29_CLOUD.tif"} <= set(wrote)
    assert wrote["near/live_x_2026-11-29_S2.tif"]["t"] == "2026-11-29" and "pairs/live_x_2026-11-29_S2.tif" not in wrote
    assert list(man["aois"]["live_x"]["pairs"]) == ["2026-12-04"]  # a neighbour is no scene of its own
    assert any("FAIL 2026-12-09" in m for m in said) and any("OK   2026-11-29, 5 days from 2026-12-04" in m for m in said)


def test_parse_candidates_dedupes_dates_and_drops_incomplete():
    feats = [{"properties": {"index": "A", "time": ms("2019-07-10"), "hide": 0.5, "coverage": 0.6, "cloud": 0.4, "shadow": 0.1}},
             {"properties": {"index": "B", "time": ms("2019-07-10", 6), "hide": 0.4, "coverage": 1.0, "cloud": 0.3, "shadow": 0.1}},
             {"properties": {"index": "C", "time": ms("2019-07-11"), "hide": None, "coverage": 1.0}}]
    out = RCE.parse_candidates(feats)
    assert [(c["date"], c["index"]) for c in out] == [("2019-07-10", "B")]


def test_estimate_formula():
    cfg = RCE.Config()
    e = RCE.estimate({"width": 10, "height": 20}, n_masks=3, n_pairs=2, cfg=cfg, n_scan_chunks=7, n_s1_checks=2)
    assert e["bytes_masks"] == 3 * 200 * 5
    assert e["bytes_pairs"] == 2 * 200 * (8 + 16 + 16 + 9)
    assert e["downloads"] == 3 + 4 * 2
    assert e["seconds"] == pytest.approx(11 * cfg.sec_per_download + 7 * cfg.sec_per_scan_chunk + 2 * cfg.sec_per_s1_check)


# ================================================================ the planner against a mocked `ee`
class FakeCollection:
    def __init__(self, cid, catalogue, log):
        self.cid, self.catalogue, self.log, self.window = cid, catalogue, log, None

    def filterBounds(self, g):
        return self

    def filterDate(self, a, b):
        self.window = (a, b)
        return self

    def filter(self, f):
        return self

    def map(self, fn):
        fn(mock.MagicMock(name="ee.Image"))  # the server-side function must at least run in Python
        return self

    def getInfo(self):
        a, b = self.window
        self.log.append((self.cid, a, b))
        rows = [r for r in self.catalogue.get(self.cid, []) if a <= RCE._utc_date(r["time"]) < b]
        return {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": dict(r)} for r in rows]}


def make_fake_ee(catalogue):
    ee = types.ModuleType("ee")
    ee.log = []
    ee.ImageCollection = lambda x: x if isinstance(x, FakeCollection) else FakeCollection(x, catalogue, ee.log)
    ee.FeatureCollection = lambda x: x
    ee.Join = types.SimpleNamespace(saveFirst=lambda name: types.SimpleNamespace(
        apply=lambda primary, secondary, condition: primary))
    for n in ("Image", "Filter", "Reducer", "Geometry", "Number", "Feature", "Date", "Dictionary"):
        setattr(ee, n, mock.MagicMock(name=f"ee.{n}"))
    ee.Initialize, ee.Authenticate, ee.batch = mock.MagicMock(), mock.MagicMock(), mock.MagicMock()
    return ee


def s2_row(date, hide, cov=1.0, idx=None):
    return {"index": idx or f"{date.replace('-', '')}T050000_X", "time": ms(date), "tile_cloud": 40.0,
            "cloud": hide * 0.8, "shadow": hide * 0.2, "hide": hide, "coverage": cov}


CATALOGUE = {
    RCE.S2_COLLECTION: [s2_row("2019-07-10", 0.5), s2_row("2019-07-10", 0.6, cov=0.4, idx="OTHER_TILE"),
                        s2_row("2019-07-15", 0.0), s2_row("2020-08-01", 0.3), s2_row("2021-09-05", 0.7),
                        s2_row("2021-09-17", 0.0), s2_row("2022-06-01", 0.9)],
    RCE.S1_COLLECTION: [{"time": ms("2019-07-08", 12), "pass": "ASCENDING"},
                        {"time": ms("2019-07-12", 0), "pass": "DESCENDING"},
                        {"time": ms("2019-07-14", 0), "pass": "DESCENDING"}],  # nothing near 2021-09-05
}


@pytest.fixture
def grid_data_dir(tmp_path):
    d = tmp_path / "data"
    rng = np.random.default_rng(0)
    write_tif(str(d / f"{VAL_AOI}_2018-02-01_S2.tif"), rng.uniform(0, 0.3, (20, 24, 4)).astype(np.float32),
              "float32", RCE.NODATA, grid_transform())
    write_tif(str(d / f"{VAL_AOI}_extra_2018-02-01_S2.tif"), rng.uniform(0, 0.3, (5, 5, 4)).astype(np.float32),
              "float32", RCE.NODATA, grid_transform())  # a different AOI whose name starts with ours: ignored
    return str(d)


def test_aoi_grid_reads_headers(grid_data_dir):
    g = RCE.aoi_grid(VAL_AOI, grid_data_dir)
    assert (g["width"], g["height"], g["crs"]) == (24, 20, CRS) and g["n_files"] == 1
    assert g["transform"][:3] == [10.0, 0.0, 300000.0]
    assert -90 < g["center_latlon"][0] < 90


def test_planner_with_mocked_ee(monkeypatch, grid_data_dir, capsys):
    fake_ee, fake_geemap = make_fake_ee(CATALOGUE), mock.MagicMock(name="geemap")
    monkeypatch.setitem(sys.modules, "ee", fake_ee)
    monkeypatch.setitem(sys.modules, "geemap", fake_geemap)
    cfg = RCE.Config(start="2019-01-01", end="2023-01-01")
    p = RCE.plan(cfg, ("val",), [VAL_AOI], data_dir=grid_data_dir, splits=SPLITS, log=lambda m: None)
    (a,) = p["aois"]
    assert a["aoi"] == VAL_AOI and a["split"] == "val"
    assert [(x["t"], x["t_ref"], x["gap_days"]) for x in a["pairs"]] == [("2019-07-10", "2019-07-15", 5)]
    pr = a["pairs"][0]
    assert pr["cloudy"]["index"] == "20190710T050000_X"  # the full-coverage tile won the date
    assert pr["s1_pass"] == "DESCENDING" and pr["s1_dates"] == ["2019-07-12", "2019-07-14"] and pr["s1_window_days"] == 6
    assert a["pairs_without_s1"] == ["2021-09-05"]
    assert [m["date"] for m in a["masks"]] == ["2019-07-10", "2020-08-01", "2021-09-05"]
    s2_windows = [(x, y) for c, x, y in fake_ee.log if c == RCE.S2_COLLECTION]
    assert s2_windows == RCE.year_chunks("2019-01-01", "2023-01-01")  # one metadata request per AOI-year
    assert a["estimate"]["downloads"] == 3 + 4 * 1
    assert p["totals"]["n_pairs"] == 1 and p["totals"]["n_masks"] == 3
    text = RCE.format_plan(p)
    assert "pair t=2019-07-10" in text and "ref=2019-07-15" in text and "masks only: 2020-08-01" in text
    assert fake_ee.Authenticate.call_count == 0 and fake_ee.batch.mock_calls == []
    assert fake_geemap.mock_calls == []  # planning never downloads


def test_cli_dry_run_with_mocked_ee_exports_nothing(monkeypatch, grid_data_dir, tmp_path, capsys):
    fake_ee, fake_geemap = make_fake_ee(CATALOGUE), mock.MagicMock(name="geemap")
    monkeypatch.setitem(sys.modules, "ee", fake_ee)
    monkeypatch.setitem(sys.modules, "geemap", fake_geemap)
    monkeypatch.setattr(RCE, "run_export", mock.MagicMock(side_effect=AssertionError("dry run must not export")))
    out_dir = tmp_path / "real_clouds"
    p = RCE.main(["--dry-run", "--splits", "val", "--aois", VAL_AOI, "--data-dir", grid_data_dir, "--out-dir",
                  str(out_dir), "--project", "my-own-project", "--start", "2019-01-01", "--end", "2023-01-01"])
    fake_ee.Initialize.assert_called_once_with(project="my-own-project")
    assert fake_ee.Authenticate.call_count == 0 and fake_geemap.mock_calls == []
    assert not out_dir.exists()
    assert len(p["aois"][0]["pairs"]) == 1
    printed = capsys.readouterr().out
    assert "nothing exported" in printed and VAL_AOI in printed and "2019-07-10" in printed


class _NoEE(types.ModuleType):
    def __getattr__(self, name):
        raise AssertionError(f"offline plan touched ee.{name}")


def test_offline_dry_run_never_touches_ee(monkeypatch, grid_data_dir, capsys):
    monkeypatch.setitem(sys.modules, "ee", _NoEE("ee"))
    p = RCE.main(["--dry-run", "--offline", "--splits", "val", "--aois", VAL_AOI, "--data-dir", grid_data_dir])
    (a,) = p["aois"]
    assert a["pairs"] == [] and a["masks"] == [] and p["offline"]
    assert a["estimate"]["downloads"] == RCE.Config().max_masks["val"] + 4 * RCE.Config().max_pairs["val"]
    assert "OFFLINE" in capsys.readouterr().out


def test_cloud_shadow_image_builds_five_bands(monkeypatch):
    fake_ee = make_fake_ee({})
    monkeypatch.setitem(sys.modules, "ee", fake_ee)
    RCE.cloud_shadow_image(mock.MagicMock(name="img"), RCE.Config())
    parts = fake_ee.Image.cat.call_args[0][0]
    assert len(parts) == len(RCE.MASK_BANDS)


def test_download_to_grid_resamples_onto_the_exact_aoi_grid(monkeypatch, tmp_path):
    """The fake geemap writes a download that is 1 px offset and larger; the result must sit on the AOI grid."""
    import rasterio

    monkeypatch.setitem(sys.modules, "ee", make_fake_ee({}))
    src = np.arange(22 * 26, dtype=np.float32).reshape(22, 26)
    src_stack = np.stack([src, src + 1000], -1)
    src_stack[5, 5, :] = RCE.NODATA

    def ee_export_image(image, filename, scale, crs, region, file_per_band):
        assert scale == 10 and crs == CRS and not file_per_band
        write_tif(filename, src_stack, "float32", RCE.NODATA, grid_transform(300000.0 - 10, 2000000.0 + 10))

    monkeypatch.setitem(sys.modules, "geemap", types.SimpleNamespace(ee_export_image=ee_export_image))
    grid = {"crs": CRS, "transform": list(grid_transform())[:6], "width": 24, "height": 20,
            "bounds": [300000.0, 2000000.0 - 200, 300000.0 + 240, 2000000.0]}
    image = mock.MagicMock(name="image")
    out = str(tmp_path / "masks" / "x_2019-07-10_S2.tif")
    RCE.download_to_grid(image, grid, out, np.float32, RCE.NODATA, ["B2", "B3"], {"t": "2019-07-10", "s1_dates": ["a"]})
    image.unmask.assert_called_once_with(RCE.NODATA)
    with rasterio.open(out) as f:
        arr = f.read()
        assert (f.width, f.height, f.nodata) == (24, 20, RCE.NODATA)
        assert tuple(f.transform)[:6] == tuple(grid["transform"])
        assert f.descriptions == ("B2", "B3") and f.tags()["t"] == "2019-07-10"
        assert json.loads(f.tags()["s1_dates"]) == ["a"]
        assert f.profile.get("compress", "").lower() == "deflate"
    np.testing.assert_array_equal(arr[0], src_stack[1:21, 1:25, 0])  # dst pixel (r, c) = download pixel (r+1, c+1)
    np.testing.assert_array_equal(arr[1], src_stack[1:21, 1:25, 1])
    assert arr[0, 4, 4] == RCE.NODATA
    assert not [p for p in os.listdir(os.path.dirname(out)) if p.endswith((".download.tif", ".part.tif"))]
    # resumable: an existing file is not downloaded again
    monkeypatch.setitem(sys.modules, "geemap", types.SimpleNamespace(ee_export_image=mock.MagicMock(side_effect=AssertionError)))
    RCE.download_to_grid(image, grid, out, np.float32, RCE.NODATA, ["B2", "B3"])


def test_several_sites_at_a_time_give_the_plan_and_the_manifest_of_one(monkeypatch, tmp_path):
    import threading

    monkeypatch.setattr(RCE, "aoi_grid", lambda aoi, *a: {"width": 24, "height": 20, "bounds": [0, 0, 1, 1], "crs": CRS})
    monkeypatch.setattr(RCE, "region_of", lambda grid: "region")
    monkeypatch.setattr(RCE, "s1_scenes_near", lambda region, t, days: [{"date": t, "pass": "ASCENDING"}])
    monkeypatch.setattr(RCE, "scan_candidates", lambda region, cfg, log: ([_cand("2019-07-10", 0.5), _cand("2019-07-15", 0.0), _cand("2020-08-01", 0.4), _cand("2020-08-03", 0.0)], 1))
    quiet = lambda m: None  # noqa: E731
    one, six = (RCE.plan(RCE.Config(), ("train",), splits=SPLITS, log=quiet, jobs=n) for n in (1, 6))
    assert [a["aoi"] for a in six["aois"]] == SPLITS["train"]  # in the order of the splits, whoever is ready first
    assert one["aois"] == six["aois"] and one["totals"] == six["totals"]

    together, most = threading.Barrier(3, timeout=20), []

    def export_pair(aoi, grid, pr, cfg, out_dir, overwrite):
        if pr["t"] == "2019-07-10" and aoi in SPLITS["train"][:3]:
            together.wait()  # passes only when three sites are being fetched at once
            most.append(aoi)
        if aoi == TRAIN_AOI and pr["t"] == "2020-08-01":
            raise RuntimeError("no luck")
        return {k: RCE.pair_path(out_dir, aoi, pr["t"], k) for k in ("s1", "s2", "ref", "dw")} | {"mask": RCE.mask_path(out_dir, aoi, pr["t"])}

    monkeypatch.setattr(RCE, "export_pair", export_pair)
    said = []
    man = RCE.run_export(six, str(tmp_path), pairs_only=True, test_aois=SPLITS["test"], log=said.append, jobs=6)
    assert sorted(most) == sorted(SPLITS["train"][:3])
    assert man == RCE.load_manifest(str(tmp_path)) and set(man["aois"]) == set(SPLITS["train"])
    assert all(sorted(e["pairs"]) == ["2019-07-10", "2020-08-01"] for e in man["aois"].values())
    status = {(a, t): p["status"] for a, e in man["aois"].items() for t, p in e["pairs"].items()}
    assert status.pop((TRAIN_AOI, "2020-08-01")) == "failed: no luck" and set(status.values()) == {"ok"}
    assert any(f"FAIL {TRAIN_AOI} pair 2020-08-01" in m for m in said) and any("49 ok, 1 failed" in m for m in said)


def test_run_export_refuses_plans_with_test_aois(tmp_path):
    p = {"config": RCE.asdict(RCE.Config()), "aois": [{"aoi": TEST_AOI, "split": "val", "grid": {}, "masks": [], "pairs": []}]}
    with pytest.raises(SystemExit, match="test"):
        RCE.run_export(p, str(tmp_path), test_aois=SPLITS["test"])
    assert not (tmp_path / "manifest.json").exists()


# ================================================================ evaluation: guards and readers
def test_eval_split_guard_refuses_test_before_loading(monkeypatch):
    monkeypatch.setattr(RCV.TF, "load_store", mock.MagicMock(side_effect=AssertionError("loaded data")))
    monkeypatch.setattr(RCV, "build_fusions", mock.MagicMock(side_effect=AssertionError("loaded models")))
    with pytest.raises(SystemExit, match="Phase 5"):
        RCV.main(["--name", "x", "--fusion", "none.pt", "--split", "test"])
    with pytest.raises(SystemExit, match="Phase 5"):
        RCV.split_aois("test")
    assert RCV.split_aois("test", phase5_confirmed=True) == SPLITS["test"]
    assert RCV.split_aois("val") == SPLITS["val"]
    assert not set(RCV.mask_pool_aois()) & set(SPLITS["test"])
    with pytest.raises(SystemExit):
        RCV.restrict(SPLITS["val"], [TEST_AOI])


def test_eval_cli_fails_cleanly_without_exports(tmp_path, monkeypatch):
    monkeypatch.setattr(RCV, "build_fusions", mock.MagicMock(side_effect=AssertionError("loaded models")))
    with pytest.raises(SystemExit, match="no real-cloud exports"):
        RCV.main(["--name", "x", "--fusion", "none.pt", "--real-dir", str(tmp_path / "nothing")])


def test_fit_mask():
    m = np.zeros((10, 12), bool)
    m[2:5, 3:9] = True
    assert np.array_equal(RCV.fit_mask(m, (10, 12)), m)
    big = RCV.fit_mask(m, (25, 31), np.random.default_rng(0))
    assert big.shape == (25, 31) and 0 < big.mean() < 1
    small = RCV.fit_mask(m, (4, 5), np.random.default_rng(1))
    assert small.shape == (4, 5)
    a = RCV.fit_mask(m, (25, 31), np.random.default_rng(3))
    b = RCV.fit_mask(m, (25, 31), np.random.default_rng(3))
    assert np.array_equal(a, b)


H, W = 48, 48


def mask_array(h=H, w=W, y0=8, y1=30, x0=10, x1=34, shadow_rows=3):
    """[cloud_prob, cloud, shadow, hide, scl] uint8 with a rectangular cloud, a shadow band and a nodata corner."""
    cloud = np.zeros((h, w), np.uint8)
    cloud[y0:y1, x0:x1] = 1
    shadow = np.zeros((h, w), np.uint8)
    shadow[y1:y1 + shadow_rows, x0:x1] = 1
    hide = ((cloud + shadow) > 0).astype(np.uint8)
    prob = (cloud * 90).astype(np.uint8)
    scl = np.full((h, w), 4, np.uint8)
    arr = np.stack([prob, cloud, shadow, hide, scl], -1)
    arr[:2, :2, :] = RCE.MASK_NODATA
    return arr


def write_mask(real_dir, aoi, date, arr=None, tags=None):
    return write_tif(RCE.mask_path(real_dir, aoi, date), mask_array() if arr is None else arr, "uint8", RCE.MASK_NODATA,
                     grid_transform(), names=RCE.MASK_BANDS, tags=tags or {"hide_frac": 0.3})


def test_read_and_list_masks(tmp_path):
    real = str(tmp_path / "rc")
    write_mask(real, VAL_AOI, "2019-07-10")
    write_mask(real, TEST_AOI, "2019-07-10")
    mk = RCV.read_mask(RCE.mask_path(real, VAL_AOI, "2019-07-10"))
    assert mk["hide"].shape == (H, W) and mk["hide"].sum() == 22 * 24 + 3 * 24
    assert mk["shadow"].sum() == 3 * 24 and not (mk["shadow"] & mk["cloud"]).any()
    assert not mk["valid"][0, 0] and mk["valid"][5, 5] and not mk["hide"][0, 0]
    listed = RCV.list_masks(os.path.join(real, "masks"), RCV.mask_pool_aois())
    assert list(listed) == [VAL_AOI]  # the test-AOI file is never listed


# ================================================================ evaluation on synthetic pairs
CLOUD_VALUE = 0.45  # bright cloud reflectance in the cloudy scene; must never reach a classifier as "visible"


def make_pair(real_dir, aoi=VAL_AOI, t="2019-07-10", t_ref="2019-07-15", seed=0):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    base = np.stack([0.05 + 0.002 * xx, 0.06 + 0.001 * yy, 0.07 + 0.001 * (xx + yy), 0.25 + 0.002 * yy], -1)
    ref = (base + rng.normal(0, 0.005, base.shape)).astype(np.float32)
    cloudy = (base + rng.normal(0, 0.01, base.shape)).astype(np.float32)
    mk = mask_array()
    hide = mk[..., 3] == 1
    cloudy[hide] = CLOUD_VALUE
    ref[40:44, 40:44] = RCE.NODATA  # residual cloud in the reference: not scored
    s1 = np.stack([-10 + rng.normal(0, 1, (H, W)), -17 + rng.normal(0, 1, (H, W))], -1).astype(np.float32)
    dw = np.zeros((H, W, 9), np.uint8)
    dw[:, : W // 2, RCE.DW_BANDS.index("trees")] = 180
    dw[:, W // 2:, RCE.DW_BANDS.index("crops")] = 180
    tags = {"t": t, "t_ref": t_ref, "gap_days": RCE._days(t_ref, t), "s2_index": "S", "ref_index": "R"}
    tf = grid_transform()
    write_tif(RCE.pair_path(real_dir, aoi, t, "s1"), s1, "float32", RCE.NODATA, tf, names=RCE.S1_BANDS)
    write_tif(RCE.pair_path(real_dir, aoi, t, "s2"), cloudy, "float32", RCE.NODATA, tf, names=RCE.S2_BANDS)
    write_tif(RCE.pair_path(real_dir, aoi, t, "ref"), ref, "float32", RCE.NODATA, tf, names=RCE.S2_BANDS, tags=tags)
    write_tif(RCE.pair_path(real_dir, aoi, t, "dw"), dw, "uint8", RCE.DW_NODATA, tf, names=RCE.DW_BANDS)
    write_mask(real_dir, aoi, t, mk)
    return hide


class Recorder:
    """Fake classifier: thresholds NIR; records every optical input it was given."""

    def __init__(self):
        self.calls = []

    def __call__(self, s1, s2x, valid, vis_opt=None):
        self.calls.append((s2x.copy(), None if vis_opt is None else vis_opt.copy()))
        return np.where(s2x[..., 3] > 0.3, 1, 0).astype(np.int64)


def fake_fusion(s1, s2, valid, hide):
    """Fake 'fusion' that cheats in no way: Gaussian fill of the visible optical plus a constant offset."""
    return RCV.TF._gaussian_fill(s2, ~hide & valid) + 0.001


def rule_fn(s1, s2x, valid):
    return np.where(s2x[..., 3] > 0.32, 1, 0).astype(np.int64)


def test_pairs_end_to_end_on_synthetic_exports(tmp_path, capsys):
    real = str(tmp_path / "real_clouds")
    hide = make_pair(real)
    make_pair(real, aoi=TRAIN_AOI)  # present on disk, but not part of the val evaluation
    items = RCV.load_pair_items(real, SPLITS["val"])
    assert [(i["aoi"], i["date"], i["level"]) for i in items] == [(VAL_AOI, "2019-07-10", "real")]
    it = items[0]
    assert it["meta"]["gap_days"] == 5 and it["meta"]["t_ref"] == "2019-07-15"
    assert not it["valid"][41, 41] and it["valid_in"][41, 41]       # reference nodata: not scored, still an input
    assert not it["valid"][0, 0] and not it["valid_in"][0, 0]        # mask nodata
    assert np.array_equal(it["hide"], hide)

    clf = Recorder()
    eval_rows, bench = RCV.evaluate_items(items, {"fakefus_s0": fake_fusion}, {"fakeclf": clf}, rule_fn, log=lambda m: None)
    (rec,) = eval_rows["fakefus_s0"]
    for m in RCV.FILLS:
        assert set(rec[m]) == {"psnr", "ssim", "rmse", "sam_deg"}
    assert rec["gap_days"] == 5 and rec["visible_floor"]["psnr"] > 25  # ~0.01 noise between t and t_ref
    assert rec["shadow_share_hidden"] == pytest.approx(3 * 24 / (22 * 24 + 3 * 24), abs=0.02)
    assert set(rec["downstream_cm"]) == set(RCV.DOWNSTREAM)
    hm = it["hide"] & it["valid_in"]
    for s2x, vis_opt in clf.calls:
        if vis_opt is None:  # a filled (or reference) input: no cloud pixel may survive as optical
            assert not np.isclose(s2x[hm], CLOUD_VALUE).all(-1).any()
        else:  # nofill: the cloudy optical goes in, with the hidden pixels marked missing
            assert not vis_opt[hm].any()
    (sc,) = bench
    keys = set(sc["hidden"])
    assert {"gaussian|rule", "fusion:fakefus_s0|rule", "true|rule", "gaussian|trained:fakeclf",
            "fusion:fakefus_s0|trained:fakeclf", "true|trained:fakeclf", "nofill|trained:fakeclf"} == keys
    assert np.array(sc["hidden"]["true|rule"]).sum() > 0

    evals, bench_out, md = RCV.build_outputs("pairs", "val", eval_rows, bench, {"fakefus_s0": {"config": {}}},
                                             ["fusion/weights/exp/fakefus_s0.pt"], ["semantics/weights/fakeclf.pt"])
    res = evals["fakefus_s0"]
    assert res["levels"]["real"]["time_gap_days"]["max_abs"] == 5 and "visible_floor" in res["levels"]["real"]
    assert "t_ref" in res["caveat"] and "Real-cloud" in RCV.summarize_eval(res)
    assert "Time gap" in md and "contrast" in md
    written = RCV.save_outputs(str(tmp_path / "out"), "t", "pairs", "val", evals, bench_out, md)
    assert len(written) == 4

    # evaluation/stats.py reads both files
    recs = ST.analyze_eval(ST.load_json(written[0]), level="real")
    assert recs and recs[0]["name"].startswith("model vs gaussian_fill")
    brecs = ST.analyze_benchmark(ST.load_json(written[2]), level="real")
    assert any("nofill vs gaussian" in r["name"] for r in brecs)
    ST.main([written[0], written[2], "--level", "real", "--n-boot", "200"])
    assert "verdict" in capsys.readouterr().out


# ================================================================ evaluation: real-mask transplant
def test_transplant_uses_same_aoi_masks_then_pool_never_test(tmp_path, monkeypatch):
    real = str(tmp_path / "real_clouds")
    write_mask(real, VAL_AOI, "2019-07-10")
    write_mask(real, TRAIN_AOI, "2020-08-01", mask_array(30, 30, 2, 20, 3, 25))  # another grid: cropped/mirrored
    write_mask(real, TEST_AOI, "2019-07-10", mask_array(h=H, w=W, y0=0, y1=48, x0=0, x1=48))  # must never be used
    rng = np.random.default_rng(0)
    store = {}
    for aoi in (VAL_AOI, VAL_AOI2):
        s2 = rng.uniform(0.02, 0.4, (H, W, 4)).astype(np.float32)
        s1 = rng.normal(-12, 2, (H, W, 2)).astype(np.float32)
        store[(aoi, "2018-02-01")] = (s1, s2, np.ones((H, W), bool))
    seen = []

    def fake_load_store(data_dir, aois):
        seen.append(list(aois))
        return {k: v for k, v in store.items() if k[0] in aois}

    monkeypatch.setattr(RCV.TF, "load_store", fake_load_store)
    items = RCV.load_transplant_items("data", real, [VAL_AOI, VAL_AOI2], RCV.mask_pool_aois(), draws=2, seed=0,
                                      log=lambda m: None)
    assert seen == [[VAL_AOI, VAL_AOI2]]
    by = {(i["aoi"], i["level"]): i for i in items}
    assert set(by) == {(a, lv) for a in (VAL_AOI, VAL_AOI2) for lv in ("transplant", "transplant_d1")}
    assert by[(VAL_AOI, "transplant")]["meta"]["mask_source"] == f"{VAL_AOI}:2019-07-10"
    assert by[(VAL_AOI, "transplant")]["meta"]["mask_same_aoi"]
    for i in items:
        assert not i["meta"]["mask_source"].startswith(TEST_AOI)
        assert i["hide"].shape == (H, W) and 0 < i["hide"].mean() < 1
        assert i["target"] is i["s2_in"] and i["meta"]["gap_days"] == 0
    same_only = RCV.load_transplant_items("data", real, [VAL_AOI, VAL_AOI2], RCV.mask_pool_aois(), pool="same",
                                          log=lambda m: None)
    assert {i["aoi"] for i in same_only} == {VAL_AOI}
    with pytest.raises(ValueError):
        RCV.load_transplant_items("data", real, [VAL_AOI], [VAL_AOI, TEST_AOI])

    labels = lambda it: np.where(np.arange(W)[None, :] < W // 2, 0, 1).repeat(H, 0).astype(np.uint8)  # noqa: E731
    eval_rows, bench = RCV.evaluate_items(items, {"fakefus_s0": fake_fusion}, {"fakeclf": Recorder()}, rule_fn,
                                          labels_fn=labels, log=lambda m: None)
    rows = eval_rows["fakefus_s0"]
    assert len(rows) == 4 and all("visible_floor" not in r for r in rows)
    evals, bench_out, md = RCV.build_outputs("transplant", "val", eval_rows, bench, {}, ["x/fakefus_s0.pt"], ["y/fakeclf.pt"])
    L = evals["fakefus_s0"]["levels"]
    assert set(L) == {"transplant", "transplant_d1"} and "time_gap_days" not in L["transplant"]
    assert ST.analyze_eval(evals["fakefus_s0"], level="transplant")
    assert ST.analyze_benchmark(bench_out, level="transplant_d1")
