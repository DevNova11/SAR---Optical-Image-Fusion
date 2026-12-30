"""data_tools/more_sites.py: the draw, without Earth Engine."""
import datetime as dt
import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_tools import more_sites as MS  # noqa: E402


def _cand(lat, lon, main=1, share=0.6):
    s = [0.0] * 5
    s[main], s[(main + 1) % 5] = share, 1 - share
    return {"lat": lat, "lon": lon, "shares": s}


def test_distances_and_names():
    assert MS.km((10.0, 77.0), (11.0, 77.0)) == pytest.approx(110.6, abs=0.1)
    assert MS.km((25.0, 55.0), (25.0, 56.0)) == pytest.approx(100.9, abs=0.2)
    assert MS.name_of(23.4, 78.123) == "more_23p4000_78p1230"
    w, s, e, n = MS.box(23.4, 78.123)
    assert e - w == pytest.approx(0.04) and n - s == pytest.approx(0.04) and (s + n) / 2 == pytest.approx(23.4)


def test_a_square_fits_when_its_class_leads_and_leaves_room():
    assert MS.fits([0.1, 0.6, 0.1, 0.1, 0.1], 1)
    assert not MS.fits([0.1, 0.6, 0.1, 0.1, 0.1], 0)  # another class is larger
    assert not MS.fits([0.0, 0.95, 0.05, 0.0, 0.0], 1)  # nothing else in it
    assert not MS.fits([0.25, 0.3, 0.2, 0.15, 0.1], 1)  # no class leads clearly
    assert not MS.fits([0.0, 0.5, 0.2, 0.0, 0.0], 1)  # a third of it is not mapped


def test_the_draw_keeps_its_distances_and_takes_turns():
    near_study, near_first = _cand(20.1, 80.0), _cand(22.2, 80.0)
    c = {1: [near_study, _cand(22.0, 80.0), near_first, _cand(24.0, 80.0)], 3: [_cand(26.0, 75.0, 3), _cand(28.0, 75.0, 3)]}
    got = MS.draw(c, [(20.0, 80.0)], {1: 2, 3: 1})
    assert [(x["lat"], x["main"]) for x in got] == [(22.0, 1), (26.0, 3), (24.0, 1)]
    assert len(c[1]) == 4  # the lists handed in are left alone
    with pytest.raises(RuntimeError, match="too few candidates of Agriculture"):
        MS.draw(c, [(20.0, 80.0)], {1: 3, 3: 1})


def test_the_fresh_ones_are_drawn_from_every_class():
    taken = [{**_cand(10 + i, 80.0, i % 5), "main": i % 5} for i in range(20)]
    a, b = (MS.roles(taken, 2, np.random.default_rng(3)) for _ in range(2))
    assert a == b  # the seed decides
    assert [sum(x["role"] == "fresh" and x["main"] == c for x in a) for c in range(5)] == [2] * 5
    assert "role" not in taken[0]


def test_two_dates_of_two_seasons_and_years():
    rng = np.random.default_rng(0)
    for _ in range(50):
        dry, rest = MS.two_dates(rng)
        assert len(dry) == len(rest) == MS.SPARES + 1
        d, r = ([dt.date.fromisoformat(x) for x in v] for v in (dry, rest))
        assert all(x.month in (12, 1, 2, 3) and (x.month, x.day) != (3, 16) for x in d) and all(4 <= x.month <= 11 for x in r)
        season = lambda x: x.year + (x.month == 12)  # noqa: E731
        assert len({season(x) for x in d + r}) == 2 * (MS.SPARES + 1)  # no year twice
        assert min(d + r) >= dt.date(2017, 12, 1) and max(d + r) <= dt.date(2025, 11, 30)


def test_what_is_wanted_adds_up_to_the_plan():
    assert sum(MS.WANTED.values()) == 100 and set(MS.WANTED) == set(MS.CLASSES)
    assert sum(MS.WANTED.values()) - MS.FRESH * len(MS.CLASSES) == 75


def test_names_leaves_out_what_is_near_a_region(tmp_path):
    p = tmp_path / "list.json"
    s = lambda lat, lon, role: {"lat": lat, "lon": lon, "role": role}  # noqa: E731
    p.write_text(json.dumps({"sites": {"a": s(20.0, 80.0, "learn"), "b": s(25.0, 80.0, "learn"), "c": s(25.5, 80.0, "fresh")}}))
    assert MS.names(path=str(p)) == ["a", "b"] and MS.names("fresh", path=str(p)) == ["c"]
    assert MS.names(without=[(21.0, 80.0)], path=str(p)) == ["b"]  # 111 km from a


def test_packing_a_file_loses_nothing(tmp_path):
    rasterio = pytest.importorskip("rasterio")
    from rasterio.transform import from_origin

    a = np.random.default_rng(1).normal(size=(2, 40, 50)).astype(np.float32)
    src, dst = str(tmp_path / "a.tif"), str(tmp_path / "b.tif")
    with rasterio.open(src, "w", driver="GTiff", height=40, width=50, count=2, dtype="float32", crs="EPSG:32643", nodata=-9999.0, transform=from_origin(5e5, 2e6, 10, 10)) as f:
        f.write(a)
        f.update_tags(role="x")
        f.set_band_description(2, "VH")
    MS.squeeze(src, dst)
    with rasterio.open(src) as x, rasterio.open(dst) as y:
        assert np.array_equal(x.read(), y.read()) and x.transform == y.transform and x.crs == y.crs and y.nodata == -9999.0
        assert y.tags()["role"] == "x" and y.descriptions[1] == "VH" and y.profile["compress"] == "deflate"


def test_the_list_that_was_drawn_keeps_the_rules():
    if not os.path.exists(MS.LIST):
        pytest.skip("not drawn yet")
    sites = MS.read_list()
    of = lambda role: [s for s in sites.values() if s["role"] == role]  # noqa: E731
    assert (len(of("learn")), len(of("fresh"))) == (75, 25)
    assert {c: sum(s["main"] == c for s in sites.values()) for c in MS.CLASSES} == MS.WANTED
    assert all(sum(s["main"] == c for s in of("fresh")) == MS.FRESH for c in MS.CLASSES)
    at = [(s["lat"], s["lon"]) for s in sites.values()]
    assert min(MS.km(a, b) for i, a in enumerate(at) for b in at[i + 1 :]) >= MS.APART_KM
    with open(os.path.join(MS.PROJECT_ROOT, "evaluation", "splits.json"), encoding="utf-8") as f:
        split = json.load(f)
    assert not set(sites) & {a for k in ("train", "val", "test") for a in split[k]}  # the study's split does not know them
    with open(os.path.join(MS.PROJECT_ROOT, "evaluation", "folds", "aoi_meta.json"), encoding="utf-8") as f:
        assert min(MS.km(a, (m["lat"], m["lon"])) for m in json.load(f)["aois"].values() for a in at) >= MS.FROM_STUDY_KM
