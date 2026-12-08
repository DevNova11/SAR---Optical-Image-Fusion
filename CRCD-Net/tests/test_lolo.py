"""evaluation/lolo.py: landscape types, LOLO folds and the same-pixel gap analysis (train + val only; no model run).

    python -I -m pytest -q tests/test_lolo.py
"""
import importlib.util
import json
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("_crcd_lolo", os.path.join(ROOT, "evaluation", "lolo.py"))
LO = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LO)
L = LO.L


@pytest.fixture(scope="module")
def meta():
    return L.load_meta()


@pytest.fixture(scope="module")
def folds(meta):
    return LO.build_folds(meta)


def test_landscape_type_is_the_dominant_class():
    assert LO.landscape_type([0.1, 0.2, 0.6, 0.0, 0.1]) == "urban"
    assert LO.landscape_type([0.0, 0.0, 0.0, 0.0, 1.0]) == "water"
    assert LO.landscape_type([0.5, 0.5, 0.0, 0.0, 0.0]) == "forest"  # tie -> earlier class


def test_folds_hold_out_exactly_one_type_and_never_test(meta, folds):
    test = set(L.official_splits()["test"])
    typ = LO.types_of(meta)
    for t, d in folds.items():
        held, train, sel = set(d["fold"]["val"]), set(d["fold"]["train"]), set(d["select"]["selection"])
        assert held == {a for a, v in typ.items() if v == t}
        assert not held & train and not (held | train) & test
        assert held | train == set(meta)
        assert sel <= train and len(sel) == 4
        assert not {a for a in sel if typ[a] == t}
        assert set(d["targets"]) <= held
        assert set(d["targets"]) <= set(LO.unseen_aois(meta, L.load_json(L.SELECTION_PATH)["selection"]))


def test_size_matched_folds_sit_in_the_loro_range(folds):
    for t in LO.SIZE_MATCHED:
        assert 20 <= folds[t]["n_train"] <= 24, (t, folds[t]["n_train"])
    assert folds["urban"]["n_train"] < 20  # flagged as not size-matched


def test_targets_cover_the_ten_unseen_aois(meta, folds):
    unseen = set(LO.unseen_aois(meta, L.load_json(L.SELECTION_PATH)["selection"]))
    assert len(unseen) == 10
    assert set().union(*(set(d["targets"]) for d in folds.values())) == unseen


def test_write_folds_refuses_to_overwrite_changed_files(meta, tmp_path):
    paths = LO.write_folds(meta, str(tmp_path))
    assert len(paths) == 2 * len(LO.FOLD_TYPES) + 1
    LO.write_folds(meta, str(tmp_path))  # same content: fine
    fp, _ = LO.fold_paths("forest", str(tmp_path))
    with open(fp, "w", encoding="utf-8") as f:
        json.dump({"train": [], "val": []}, f)
    with pytest.raises(SystemExit):
        LO.write_folds(meta, str(tmp_path))


def _scene(aoi, date, psnr, gauss=20.0, hidden=0.25):
    return {"aoi": aoi, "date": date, "level": "headline_25", "hidden_frac": hidden,
            "model": {"psnr": psnr}, "gaussian_fill": {"psnr": gauss}}


def _write(path, scenes, region):
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"region": region, "scenes": scenes}, f)


@pytest.fixture()
def fake_logs(tmp_path):
    """Two forest targets in western_ghats + east_coast; full, LORO (2 seeds) and LOLO (1 seed) on the same pixels."""
    post, staged = tmp_path / "post", tmp_path / "staged"
    post.mkdir()
    staged.mkdir()
    sc = {"western_ghats": [("madikeri_forest_town", "2020-01-01"), ("madikeri_forest_town", "2021-01-01")],
          "east_coast": [("custom_18p6600_81p2000", "2020-01-01"), ("godavari_delta", "2020-01-01")]}
    for region, keys in sc.items():
        _write(post / f"loro_fullA_s0_{region}.json", [_scene(a, d, 22.0) for a, d in keys], region)
        _write(staged / f"loro_fus_{region}.json", [_scene(a, d, 21.6) for a, d in keys], region)
        _write(post / f"loro_fus_s1_{region}.json", [_scene(a, d, 21.8) for a, d in keys], region)
        _write(post / f"loro_lolo_forest_s0_{region}.json", [_scene(a, d, 21.2) for a, d in keys], region)
    summary = {"folds": {"forest": {"targets": ["custom_18p6600_81p2000", "godavari_delta", "madikeri_forest_town"],
                                    "eval_regions": ["east_coast", "western_ghats"]}}}
    return summary, str(post), str(staged)


def test_collect_averages_seeds_on_identical_pixels(fake_logs):
    summary, post, staged = fake_logs
    rows = LO.collect(summary, post, staged, fold_types=("forest",))
    assert len(rows) == 4
    for r in rows:
        assert r["loro"] == pytest.approx(21.7)  # mean of the two LORO seeds
        assert r["full"] == pytest.approx(22.0) and r["lolo"] == pytest.approx(21.2)
        assert r["n_seeds"] == {"full": 1, "loro": 2, "lolo": 1}
    rep = LO.analyse(rows, n_boot=200, seed=0)
    first = rep["primary"][0]
    assert first["name"].startswith("LORO model vs LOLO model")
    assert first["mean_diff"] == pytest.approx(0.5)
    assert rep["per_aoi"]["madikeri_forest_town"]["loro_minus_lolo"] == pytest.approx(0.5)
    assert "LORO − LOLO" in LO.markdown(rep)


def test_collect_refuses_different_pixels(fake_logs, tmp_path):
    summary, post, staged = fake_logs
    keys = [("madikeri_forest_town", "2020-01-01"), ("madikeri_forest_town", "2021-01-01")]
    _write(os.path.join(post, "loro_lolo_forest_s0_western_ghats.json"),
           [_scene(a, d, 21.2, hidden=0.3) for a, d in keys], "western_ghats")
    with pytest.raises(ValueError):
        LO.collect(summary, post, staged, fold_types=("forest",))


def test_seed_files_must_hold_the_same_scenes(fake_logs):
    _, post, _ = fake_logs
    _write(os.path.join(post, "loro_fullA_s1_east_coast.json"), [_scene("godavari_delta", "2020-01-01", 22.0)],
           "east_coast")
    with pytest.raises(ValueError):
        LO.seed_mean(LO.full_files("east_coast", post), ["godavari_delta", "custom_18p6600_81p2000"])


def test_collect_skips_types_not_yet_evaluated(fake_logs):
    summary, post, staged = fake_logs
    summary = {"folds": dict(summary["folds"], water={"targets": ["nagarjuna_sagar"], "eval_regions": ["east_coast"]})}
    rows = LO.collect(summary, post, staged, fold_types=("forest", "water"))
    assert {r["type"] for r in rows} == {"forest"}
