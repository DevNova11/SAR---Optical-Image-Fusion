"""tools/phase5_aoi_meta.py on synthetic footprints (no data/ reads, no test files opened).

    python -I -m pytest -q tests/test_phase5_aoi_meta.py
"""
import importlib.util
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("_crcd_phase5_aoi_meta", os.path.join(ROOT, "tools", "phase5_aoi_meta.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def _box(lat, lon, half):
    return [lon - half, lat - half, lon + half, lat + half]


def test_overlap_share_is_the_share_of_the_first_box():
    big, small = _box(18.66, 81.20, 0.025), _box(18.66, 81.20, 0.009)
    assert M.overlap_share(big, big) == pytest.approx(1.0)
    assert M.overlap_share(small, big) == pytest.approx(1.0)  # small lies wholly inside big
    assert M.overlap_share(big, small) == pytest.approx((0.009 / 0.025) ** 2, rel=1e-3)
    assert M.overlap_share(big, _box(18.66, 81.40, 0.025)) == 0.0  # disjoint
    assert M.bbox_area([1, 1, 1, 2]) == 0.0
    # a ~0.04 deg square near the equator is ~4.45 km across
    assert M.bbox_area(_box(0.0, 0.0, 0.02)) == pytest.approx(4.453 * 4.423, rel=1e-3)


def test_relations_find_overlaps_near_aois_and_nearest_per_split():
    test = {"lat": 18.66, "lon": 81.20, "bbox": _box(18.66, 81.20, 0.025)}
    meta = {
        "val_inside": {"split": "val", "lat": 18.66, "lon": 81.20, "bbox": _box(18.66, 81.20, 0.009)},
        "train_near": {"split": "train", "lat": 18.66, "lon": 81.30, "bbox": _box(18.66, 81.30, 0.02)},  # ~5 km gap
        "train_far": {"split": "train", "lat": 20.0, "lon": 81.20, "bbox": _box(20.0, 81.20, 0.02)},
        "val_far": {"split": "val", "lat": 12.0, "lon": 77.0, "bbox": _box(12.0, 77.0, 0.02)},
    }
    r = M.relations(test, meta, near_km=10)
    assert [o["aoi"] for o in r["overlaps"]] == ["val_inside"]
    assert r["overlaps"][0]["share_of_test_footprint"] == pytest.approx((0.009 / 0.025) ** 2, abs=1e-3)
    assert [n["aoi"] for n in r["near"]] == ["val_inside", "train_near"]  # sorted by centre distance
    assert r["nearest_train"]["aoi"] == "train_near" and 10 < r["nearest_train"]["centre_km"] < 11
    assert r["nearest_val"] == {"aoi": "val_inside", "centre_km": 0.0}


def test_pooled_weights_by_labelled_pixels():
    e = {"a": {"class_counts": [30, 0, 0, 0, 10], "n_px": 50, "n_dates": 2},
         "b": {"class_counts": [0, 0, 0, 60, 0], "n_px": 100, "n_dates": 4}}
    p = M.pooled(e)
    assert p["n_aois"] == 2 and p["n_scenes"] == 6 and p["n_labelled_px"] == 100
    assert p["class_mix"] == [0.3, 0.0, 0.0, 0.6, 0.1]
    assert p["ignored_frac"] == pytest.approx(1 - 100 / 150, abs=1e-4)


def test_refuses_without_allow_test(tmp_path):
    with pytest.raises(SystemExit, match="allow-test"):
        M.main(["--out", str(tmp_path / "x.json")])
    assert not (tmp_path / "x.json").exists()
