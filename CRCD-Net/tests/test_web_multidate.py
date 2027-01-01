"""backend/web/multidate.py: the multi-date fill's block on the Evaluation page, read from synthetic files in a temp
logs/ (no real log is read). Numbers are copied as written, scenes and sites that gain are counted, and an absent or
broken file only drops its own part.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from backend.web import multidate as MD  # noqa: E402
from backend.web import results as R  # noqa: E402
from backend.web.config import WebConfig  # noqa: E402
from evaluation import stats as ST  # noqa: E402


def _write(root, part, obj, after=""):
    p = root / "logs" / "multidate" / f"{part}_{MD.NAME}{after}_val.json"
    os.makedirs(p.parent, exist_ok=True)
    p.write_text(obj if isinstance(obj, str) else json.dumps(obj), encoding="utf-8")


def _gain(mean, lo, hi, sites):
    return {"mean": mean, "ci_sites": [lo, hi], "sites": sites, "n": 4}


@pytest.fixture
def cfg(tmp_path):
    root = tmp_path / "root"
    (root / "logs").mkdir(parents=True)
    return WebConfig(root=str(root), data_dir=str(root / "data"), cache_dir=str(tmp_path / "cache"), logs_dir=str(root / "logs"),
                     splits_path=str(root / "splits.json"))


FILL = {"split": "val", "summary": {"headline_25": {
    "n": 4, "gaussian_psnr": 21.0, "gaussian_ssim": 0.49, "fills": {
        "gaussian": {"psnr": 21.0, "gain": _gain(0, 0, 0, {"a": 0, "b": 0})},
        "study": {"psnr": 21.6, "ssim": 0.5, "gain": _gain(0.6, 0.3, 1.1, {"a": 0.7, "b": 0.5})},
        "regression": {"psnr": 27.6, "ssim": 0.8, "gain": _gain(6.6, 4.5, 8.8, {"a": 13.4, "b": -0.2}), "gain_changed": 4.0, "gain_same": 7.5,
                       "over_study": _gain(6.0, 3.9, 7.9, {"a": 12.7, "b": -0.7})}}}},
    "rows": [{"aoi": "a", "date": "2020-01-01", "level": "headline_25", "fill": f, "psnr": v} for f, v in (("gaussian", 20.0), ("regression", 33.4))]
    + [{"aoi": "b", "date": "2020-01-01", "level": "headline_25", "fill": f, "psnr": v} for f, v in (("gaussian", 22.0), ("regression", 21.8))]}
REAL = {"split": "val", "summary": {
    "regression": {"psnr": 22.8, "gaussian": 18.6, "study": 19.3, "gain": _gain(4.2, 1.9, 7.2, {"a": 4.2}), "scenes_better": 4,
                   "over_study": _gain(3.5, 1.3, 6.8, {"a": 3.5})},
    "miou": {"nofill|trained:c01_s0": 0.3, "nofill|trained:c01_s1": 0.4, "fusion:regression|trained:c01_s0": 0.5, "fusion:regression|trained:c01_s1": 0.6}}}


def test_nothing_scored_yet(cfg):
    assert MD.collect(cfg) is None


def test_numbers_are_copied_and_gains_counted(cfg, tmp_path):
    _write(tmp_path / "root", "fill", FILL)
    _write(tmp_path / "root", "real", REAL)
    d = MD.collect(cfg)
    lv = d["fill"]["headline_25"]
    rows = {r["id"]: r for r in lv["rows"]}
    assert set(rows) == {"study", "regression"} and lv["gaussian_psnr"] == 21.0  # the Gaussian fill is the zero line
    r = rows["regression"]
    assert r["gain"] == {"value": 6.6, "ci": [4.5, 8.8], "n": 4, "n_sites": 2, "sites_ahead": 1}
    assert (r["scenes_ahead"], r["changed"], r["same"], r["over_study"]["value"]) == (1, 4.0, 7.5, 6.0)
    assert rows["study"]["scenes_ahead"] is None and rows["study"]["over_study"] is None
    q = d["real"]["rows"][0]
    assert (q["id"], q["scenes_ahead"], q["study_psnr"], q["gain"]["ci"]) == ("regression", 4, 19.3, [1.9, 7.2])
    assert d["real"]["miou"]["regression"]["c01"] == pytest.approx(0.55) and d["real"]["miou"]["nofill"]["c01"] == pytest.approx(0.35)
    left = [f"{p}_{MD.NAME}" for p in ("landcover", "change", "map")] + [f"fill_{MD.NAME}_{x}" for x in ("noframe", "stray25", "stray60")] + ["expect_T5", "near_T5", "near_T5_across", "several_T5", "claims"]
    assert d["landcover"] is None and d["cloudy"] is None and d["missing"] == [f"logs/multidate/{x}_val.json" for x in left] + ["logs/multidate/claims_train.json", "logs/more/claims_fills_curved.json"]
    assert "never on the test sites" in d["note"] and not d["errors"]


def test_the_foretold_psnr_stands_beside_the_measured_one(cfg, tmp_path):
    p = tmp_path / "root" / "logs" / "multidate" / "expect_T5_val.json"
    p.parent.mkdir(parents=True)
    one = {"n": 18, "expected": 26.8, "measured": 27.1, "bias": {"mean": -0.3}, "miss": {"mean": 1.1}, "within": 17 / 18, "margin": 2.5, "r": 0.9, "guess": 3.3}
    row = {"aoi": "a", "date": "2020-01-01", "level": "headline_25", "scope": "all", "dates": ["2019-01-01"], "expected": 30.0, "psnr": 31.5}
    p.write_text(json.dumps({"split": "val", "summary": {"headline_25": {"all": one, "past": one}},
                             "rows": [row, {**row, "scope": "past"}, {**row, "date": "2021-01-01", "expected": None}]}), encoding="utf-8")
    d = MD.collect(cfg)
    got = {"n": 18, "measured": 27.1, "miss": 1.1, "lower": -0.3, "n_within": 17, "margin": 2.5, "guess": 3.3}
    scenes = [{"aoi": "a", "date": "2020-01-01", "expected": 30.0, "measured": 31.5}]  # one dot a scene, and none without an estimate
    assert d["expect"] == {"headline_25": {"all": {**got, "scenes": scenes}, "past": got}}


def test_what_an_image_of_the_same_days_adds(cfg, tmp_path):
    folder = tmp_path / "root" / "logs" / "multidate"
    folder.mkdir(parents=True)
    lead = lambda x: {**_gain(x, x - 1, x + 1, {"a": x, "b": x}), "better": 3, "median": x}  # noqa: E731
    fills = {"far": {"psnr": 28.0}, "far_near": {"psnr": 29.1, "lead": lead(1.1), "lead_shown": lead(3.0), "told_off_by": 1.2},
             "copied": {"psnr": 25.0, "lead": lead(-2.4), "lead_shown": lead(-4.4)}}
    row = {"level": "headline_25", "fill": "far_near", "expected": 29.0, "psnr": 28.0}
    (folder / "near_T5_val.json").write_text(json.dumps({"split": "val", "summary": {"headline_25": {"n": 4, "shown": 0.48, "fills": fills}},
                                                         "rows": [row, {**row, "psnr": 24.0}, {**row, "fill": "far", "psnr": 1.0}]}), encoding="utf-8")
    groups = [{"from": 0, "to": 10, "days": [2, 5, 10], **lead(3.1)}, {"from": 11, "to": 60, "days": [15, 45], **lead(0.4)}]
    (folder / "near_T5_across_val.json").write_text(json.dumps({"split": "val", "summary": {"headline_25": {"n": 4, "by_days": groups}}}), encoding="utf-8")
    d = MD.collect(cfg)
    got = d["near"]["headline_25"]
    assert (got["n"], got["shown"], got["scenes_ahead"], got["miss"], got["n_within"], got["margin"]) == (4, 0.48, 3, 1.2, 1, 2.5) and got["measured"] == 29.1
    assert [got[k]["value"] for k in ("gain", "gain_shown", "copied")] == [1.1, 3.0, -4.4] and got["gain"]["ci"] == pytest.approx([0.1, 2.1])
    assert [(x["from"], x["to"], x["gain"]["value"], x["gain"]["n"]) for x in d["near_across"]["headline_25"]] == [(2, 10, 3.1, 4), (15, 45, 0.4, 4)]


def test_several_images_and_the_verdicts(cfg, tmp_path):
    folder = tmp_path / "root" / "logs" / "multidate"
    folder.mkdir(parents=True)
    images = [{"aoi": "a", "lead": 1.2}, {"aoi": "a", "lead": -0.1}, {"aoi": "b", "lead": 1.1}, {"aoi": "b", "lead": 0.004}]
    (folder / "several_T5_val.json").write_text(json.dumps({"split": "val", "summary": {"headline_25": {"lead": 0.73, "images": images}}}), encoding="utf-8")
    claim = {"id": "map_real_c06", "name": "x", "metric": "mIoU", "mean_diff": 0.277, "aoi_ci": [-0.004, 0.34], "verdict": "suggestive", "n": 24, "n_sites": 6, "sites_ahead": 4}
    (folder / "claims_val.json").write_text(json.dumps({"split": "val", "families": {"land cover": [claim], "real clouds": [{**claim, "id": "other", "verdict": "real"}]}}), encoding="utf-8")
    d = MD.collect(cfg)
    assert d["several"] == {"headline_25": {"images": 4, "places": 2, "lead": 0.73, "images_ahead": 2}}  # +0.004 dB is no gain
    assert MD.COUNTS_DB == ST.DEFAULT_MID["psnr"]
    assert d["claims"]["map_real_c06"] == {"value": 0.277, "ci": [-0.004, 0.34], "verdict": "suggestive", "n": 24, "n_sites": 6, "sites_ahead": 4}
    assert d["claims"]["other"]["verdict"] == "real" and not d["errors"]


def test_more_real_clouds_at_the_training_sites(cfg, tmp_path):
    folder = tmp_path / "root" / "logs" / "multidate"
    folder.mkdir(parents=True)
    claim = {"id": "gaussian", "name": "x", "metric": "psnr", "a": 24.0, "b": 20.0, "mean_diff": 4.0, "aoi_ci": [3.0, 5.0], "verdict": "real", "n": 92, "n_sites": 23, "sites_ahead": 22, "scenes_ahead": 80, "site_mean": 3.9}
    said = {"differences": {"earlier dates only vs Gaussian fill": _gain(3.6, 3.0, 4.2, {"a": 4, "b": -1}), "the fill's own estimate vs what is measured": {"mean": 3.2}, "multi-date fill vs the visible ground itself, one day against the other": {"mean": -1.2}},
            "gain over the Gaussian fill": {"under the mask": {"a cloud one can see": {"n": 64, "mean": 4.5}}, "days to the check image": {"5": {"n": 88, "mean": 4}, "12": {"n": 4, "mean": 2}}},
            "sites behind the Gaussian fill": [{"aoi": "s", "mean": -0.3, "share": 0.99, "cover": "Water"}]}
    d = {"split": "train", "families": {"fills": [claim], "land cover": [{**claim, "id": "map", "a": 0.6, "b": 0.4, "mean_diff": 0.2, "scenes_ahead": None, "site_mean": None}]}, "described": said}
    (folder / "claims_train.json").write_text(json.dumps(d), encoding="utf-8")
    got = MD.collect(cfg)["real_more"]
    assert got["claims"]["gaussian"] == {"value": 4.0, "ci": [3.0, 5.0], "verdict": "real", "n": 92, "n_sites": 23, "sites_ahead": 22, "a": 24.0, "b": 20.0, "scenes_ahead": 80, "site_mean": 3.9}
    assert got["claims"]["map"]["site_mean"] is None  # a file from before it was saved
    assert (got["claims"]["map"]["a"], got["seen"], got["thin"], got["foretold_over"], got["over_open_ground"]) == (0.6, {"n": 64, "gain": 4.5}, None, 3.2, -1.2)
    assert got["behind"] == [{"gain": -0.3, "cover": "Water", "share": 0.99}] and got["days"] == [5, 12] and got["past"] == {"value": 3.6, "ci": [3.0, 4.2], "n": 4, "n_sites": 2, "sites_ahead": 1}
    (folder / "claims_train.json").write_text(json.dumps({**d, "split": "test"}), encoding="utf-8")
    broken = MD.collect(cfg)
    assert broken["real_more"] is None and broken["errors"][0]["file"] == "logs/multidate/claims_train.json"


def test_the_places_drawn_by_lot(cfg, tmp_path):
    folder = tmp_path / "root" / "logs" / "more"
    folder.mkdir(parents=True)
    cell = lambda x, ci=(0.1, 0.3): {"scenes": 40, "sites": 20, "gain": x, "ci": list(ci) if ci else None, "ahead": 0.725, "sites_ahead": 15}  # noqa: E731
    d = {"split": "drawn", "level": "headline_25", "claims": [{"id": "multidate_gaussian", "verdict": "real"}], "said": {"scenes": 194, "within": 150 / 194, "margin_db": 2.5},
         "seasons": {"validation": {"scenes": 24, "same": 16, "none": 4}, "drawn": {"scenes": 200, "same": 6, "none": 194}},
         "groups": [{"places": "all", "multidate": cell(2.0), "study": cell(0.2), "v2": cell(0.1)}, {"places": "Forest", "multidate": cell(None, None), "study": cell(0.3), "v2": cell(0.2)},
                    {"places": "set aside", "multidate": cell(1.9), "study": cell(0.2), "v2": cell(0.1)}]}
    (folder / "claims_fills_curved.json").write_text(json.dumps(d), encoding="utf-8")
    got = MD.collect(cfg)["elsewhere"]
    assert (got["level"], got["n"], got["n_within"], got["margin"], got["verdicts"]) == ("headline_25", 194, 150, 2.5, {"multidate_gaussian": "real"})
    first, second = got["places"]
    assert got["seasons"]["validation"]["same"] == 16
    assert first["name"] == "all" and first["multidate"] == {"value": 2.0, "ci": [0.1, 0.3], "n": 40, "n_sites": 20, "sites_ahead": 15, "scenes_ahead": 29}
    assert second["multidate"]["value"] is None and second["multidate"]["ci"] is None and second["study"]["value"] == 0.3
    assert got["aside"]["value"] == 1.9 and got["aside"]["scenes_ahead"] == 29  # and it is no kind of place of its own
    (folder / "claims_fills_curved.json").write_text(json.dumps({**d, "groups": d["groups"][:2]}), encoding="utf-8")
    assert MD.collect(cfg)["elsewhere"]["aside"] is None
    (folder / "claims_fills_curved.json").write_text(json.dumps({**d, "split": "val"}), encoding="utf-8")  # they belong to no split
    broken = MD.collect(cfg)
    assert broken["elsewhere"] is None and broken["errors"][0]["file"] == "logs/more/claims_fills_curved.json"


def test_the_scores_without_the_empty_borders_stand_beside_the_others(cfg, tmp_path):
    _write(tmp_path / "root", "fill", FILL)
    _write(tmp_path / "root", "fill", {**FILL, "summary": {"headline_25": {**FILL["summary"]["headline_25"], "gaussian_psnr": 21.3}}}, "_noframe")
    d = MD.collect(cfg)
    assert (d["fill"]["headline_25"]["gaussian_psnr"], d["fill_no_frame"]["headline_25"]["gaussian_psnr"]) == (21.0, 21.3)


def test_the_updated_map_and_the_cloudy_dates(cfg, tmp_path):
    one = lambda miou, **k: {"miou": miou, "std": 0.0, "agree": 0.9, "changed_share": 0.04, "found": 0.3, "right": 0.5, **k}  # noqa: E731
    maps = {"updated": one(0.85), "old": one(0.83, updated_minus={"mean_diff": 0.02, "scene": {}, "aoi": {"ci": [0.01, 0.03]}}), "copied": one(0.8, found=None)}
    _write(tmp_path / "root", "map", {"split": "val", "summary": {"headline_25": {"all": {"n": 24, "maps": maps}, "past": {"n": 18, "maps": {"updated": one(0.8)}}}}})
    _write(tmp_path / "root", "fill", {**FILL, "ref_cloud": "high_60"}, "_stray60")
    d = MD.collect(cfg)
    m = d["map"]["headline_25"]
    assert (m["all"]["n"], m["past"]["n"], m["past"]["maps"]["updated"]["miou"]) == (24, 18, 0.8)
    assert m["all"]["maps"]["old"]["updated_minus"] == {"value": 0.02, "ci": [0.01, 0.03]} and m["all"]["maps"]["updated"]["updated_minus"] is None
    assert m["all"]["maps"]["copied"]["found"] is None and m["all"]["maps"]["updated"]["right"] == 0.5
    assert list(d["cloudy"]) == ["high_60"] and d["cloudy"]["high_60"]["gain"]["value"] == 6.6
    assert not any(k.startswith("cloudy_") for k in d)


def test_landcover_and_change(cfg, tmp_path):
    _write(tmp_path / "root", "landcover", {"split": "val", "summary": {"headline_25": {"c01": {
        "nofill": {"miou": 0.44, "std": 0.02, "agree": 0.7},
        "regression": {"miou": 0.55, "std": 0.03, "agree": 0.8, "minus_nofill": {"mean_diff": 0.11, "aoi": {"ci": [0.02, 0.2]}}}}}}})
    _write(tmp_path / "root", "change", {"split": "val", "summary": {"headline_25": {
        "first_last": {"c01": {"true": {"urban_gain": {"precision": 0.5, "recall": 0.5, "f1": 0.5}, "water": {"precision": float("nan"), "recall": 0.0, "f1": 0.0}}}},
        "consecutive": {"c01": {"true": {"urban_gain": {"precision": 0.1, "recall": 0.1, "f1": 0.1}}}}}}})
    d = MD.collect(cfg)
    rows = {r["id"]: r for r in d["landcover"]["headline_25"]["c01"]}
    assert rows["nofill"]["minus_nofill"] is None and rows["regression"]["minus_nofill"] == {"value": 0.11, "ci": [0.02, 0.2]}
    assert d["change"]["headline_25"] == {"c01": {"true": {  # first and last date only; a precision with nothing found has no value
        "urban_gain": {"precision": 0.5, "recall": 0.5, "f1": 0.5}, "water": {"precision": None, "recall": 0.0, "f1": 0.0}}}}


def test_a_broken_or_test_split_file_drops_its_part_only(cfg, tmp_path):
    _write(tmp_path / "root", "fill", "{not json")
    _write(tmp_path / "root", "real", {**REAL, "split": "test"})
    _write(tmp_path / "root", "landcover", {"split": "val", "summary": {}})
    d = MD.collect(cfg)
    assert d["fill"] is None and d["real"] is None and d["landcover"] == {}
    assert [e["file"] for e in d["errors"]] == [f"logs/multidate/{p}_{MD.NAME}_val.json" for p in ("fill", "real")]


def test_the_results_page_carries_it_and_notices_a_new_file(cfg, tmp_path):
    cache = R.ResultsCache()
    assert cache.get(cfg, set())["multidate"] is None
    _write(tmp_path / "root", "fill", FILL)
    out = cache.get(cfg, set())
    assert out["multidate"]["fill"]["headline_25"]["n"] == 4 and json.dumps(out)
