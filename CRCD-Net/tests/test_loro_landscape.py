"""evaluation/loro_landscape.py on a synthetic world (no data/, no models, no test split).

    python -I -m pytest -q tests/test_loro_landscape.py
"""
import importlib.util
import json
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("_crcd_loro_landscape", os.path.join(ROOT, "evaluation", "loro_landscape.py"))
LL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LL)

# Class mixes are Forest / Agriculture / Urban / Bare Land / Water.
META = {
    "t1": {"class_mix": [1, 0, 0, 0, 0]},
    "t2": {"class_mix": [0, 0, 0, 0, 1]},
    "t3": {"class_mix": [0, 0, 1, 0, 0]},
    "vag": {"class_mix": [0, 1, 0, 0, 0]},      # a val AOI of another region: only the LORO model trained on it
    "u1": {"class_mix": [0, 0, 0, 0, 1]},        # water: only the full model saw water (t2)  -> delta +1
    "u2": {"class_mix": [0.25, 0, 0, 0, 0.75]},  # mostly water                                 -> delta +0.5
    "u3": {"class_mix": [0, 0, 0.25, 0, 0.75]},  # both models saw t2                           -> delta 0
    "u4": {"class_mix": [0, 1, 0, 0, 0]},        # only the LORO model saw agriculture (vag)   -> delta -1
    "t9": {"class_mix": [1, 0, 0, 0, 0]},
}
POOLS = (["t1", "t2", "t3"], {"gulf": ["t1", "t3"], "northwest": ["t1", "t2", "vag"]},
         {"gulf": ["u1", "u2", "t9"], "northwest": ["u3", "u4"]})
GROUPS = {"u1": "val", "u2": "selection", "u3": "val", "u4": "val", "t9": "train"}
EFFECT = {"u1": 0.9, "u2": 0.5, "u3": 0.2, "u4": -0.1, "t9": 0.0}


def _reports(shift=(0.0, 0.1)):
    out = {}
    for i, s in enumerate(shift):
        per = {a: {"group": g, "full_loro_masks": 1.0 + EFFECT[a] + s, "loro": 1.0} for a, g in GROUPS.items()}
        out[f"m_s{i}"] = {"per_aoi": per, "full_ckpt": f"m_s{i}", "excluded_aois": []}
    return out


def test_similarity_is_the_histogram_intersection():
    assert LL.similarity([1, 0, 0, 0, 0], [1, 0, 0, 0, 0]) == pytest.approx(1.0)
    assert LL.similarity([1, 0, 0, 0, 0], [0, 1, 0, 0, 0]) == pytest.approx(0.0)
    assert LL.similarity([0.25, 0, 0, 0, 0.75], [0, 0, 0, 0, 1]) == pytest.approx(0.75)
    assert LL.similarity([2, 0, 0, 0, 6], [0, 0, 0, 0, 1]) == pytest.approx(0.75)  # mixes are normalised
    with pytest.raises(ValueError):
        LL.similarity([1, 0], [1, 0, 0])
    with pytest.raises(ValueError):
        LL.similarity([0, 0, 0, 0, 0], [1, 0, 0, 0, 0])


def test_rows_find_each_models_nearest_landscape():
    rows = {r["aoi"]: r for r in LL.landscape_rows(_reports(), META, *POOLS)}
    assert set(rows) == {"u1", "u2", "u3", "u4"}  # the train-group AOI is skipped
    assert rows["u1"]["nearest_full"] == "t2" and rows["u1"]["delta_sim"] == pytest.approx(1.0)
    assert rows["u2"]["sim_full"] == pytest.approx(0.75) and rows["u2"]["sim_loro"] == pytest.approx(0.25)
    assert rows["u3"]["nearest_loro"] == "t2" and rows["u3"]["delta_sim"] == pytest.approx(0.0)
    assert rows["u4"]["nearest_loro"] == "vag" and rows["u4"]["delta_sim"] == pytest.approx(-1.0)
    assert rows["u1"]["effect"] == {"m_s0": pytest.approx(0.9), "m_s1": pytest.approx(1.0)}
    assert rows["u1"]["effect_mean"] == pytest.approx(0.95) and rows["u1"]["water"] == pytest.approx(1.0)
    assert rows["u2"]["group"] == "selection" and rows["u4"]["region"] == "northwest"


def test_analyse_reports_the_primary_correlation_and_sensitivities():
    rep = LL.analyse(_reports(), META, POOLS)
    assert rep["primary"]["m_s0"]["spearman_rho"] == pytest.approx(1.0)
    assert rep["primary"]["mean of seeds"] == {"n_aois": 4, "spearman_rho": pytest.approx(1.0), "p": 0.0}
    assert set(rep["sensitivity"]) == {f"without {a}" for a in LL.SENSITIVITY}
    assert set(rep["secondary"]) == {"water", "sim_full", "sim_loro"}
    assert LL.spearman(rep["rows"], "delta_sim", exclude=["u1", "u2"])["spearman_rho"] is None  # n < 3
    assert LL.markdown(rep).startswith("# LORO gap vs landscape similarity")


def test_run_writes_files_and_refuses_sensitivity_reports(tmp_path):
    reps = _reports()
    for n, r in reps.items():
        (tmp_path / f"loro_gap_{n}.json").write_text(json.dumps(r))
    rep = LL.run(list(reps), post_dir=str(tmp_path), meta=META, pools=POOLS, spectral=False)
    assert rep["full_ckpts"] == {"m_s0": "m_s0", "m_s1": "m_s1"} and rep["spectral"] is None
    assert (tmp_path / "loro_landscape.json").exists() and (tmp_path / "loro_landscape.md").exists()
    rep = LL.run(list(reps), post_dir=str(tmp_path), meta=META, pools=POOLS, features=FEATS)
    assert rep["spectral"]["mean of seeds"]["spearman_rho"] == pytest.approx(1.0)
    assert "Second measure" in (tmp_path / "loro_landscape.md").read_text()
    bad = dict(reps["m_s0"], excluded_aois=["u1"])
    (tmp_path / "loro_gap_m_s0.json").write_text(json.dumps(bad))
    with pytest.raises(ValueError, match="sensitivity run"):
        LL.run(list(reps), post_dir=str(tmp_path), meta=META, pools=POOLS, spectral=False)


# One-band "spectra" (padded to 6 bands with a constant). Distances to the nearest training AOI
# (full pool t1 0, t2 5, t3 8; LORO gulf pool t1, t3; LORO northwest pool t1, t2, vag 9):
# u1 (5): full t2 at 0, LORO t3 at 3 -> delta_spec +3;  u2 (6): full t2 at 1, LORO t3 at 2 -> +1
# u3 (5.5): both t2 at 0.5 -> 0;  u4 (9): full t3 at 1, LORO vag at 0 -> -1.  So delta_spec ranks like the effect.
FEATS = {a: [v, 0, 0, 0, 0, 0] for a, v in
         {"t1": 0.0, "t2": 5.0, "t3": 8.0, "vag": 9.0, "u1": 5.0, "u2": 6.0, "u3": 5.5, "u4": 9.0, "t9": 0.0}.items()}


def test_standardise_and_spectral_distances():
    z = LL.standardise({"a": [1.0, 3.0], "b": [3.0, 3.0]})
    assert z == {"a": [-1.0, 0.0], "b": [1.0, 0.0]}  # constant band -> 0
    rows = LL.landscape_rows(_reports(), META, *POOLS)
    LL.add_spectral(rows, {a: list(v) for a, v in FEATS.items()}, POOLS[0], POOLS[1])
    by = {r["aoi"]: r for r in rows}
    assert by["u1"]["nearest_full_spec"] == "t2" and by["u1"]["delta_spec"] == pytest.approx(3.0)
    assert by["u2"]["d_full"] == pytest.approx(1.0) and by["u2"]["nearest_loro_spec"] == "t3"
    assert by["u3"]["delta_spec"] == pytest.approx(0.0)
    assert by["u4"]["nearest_loro_spec"] == "vag" and by["u4"]["delta_spec"] == pytest.approx(-1.0)


def _tif(path, bands):
    import numpy as np
    import rasterio
    from rasterio.transform import from_origin

    arr = np.asarray(bands, dtype="float32")
    with rasterio.open(path, "w", driver="GTiff", height=arr.shape[1], width=arr.shape[2], count=arr.shape[0],
                       dtype="float32", nodata=-9999.0, transform=from_origin(0, 0, 10, 10), crs="EPSG:32643") as dst:
        dst.write(arr)


def test_band_medians_pool_dates_skip_nodata_and_refuse_test(tmp_path):
    nd = -9999.0
    for d, base in (("2018-02-01", 0.0), ("2020-02-01", 10.0)):
        _tif(tmp_path / f"a_{d}_S1.tif", [[[base + 1, base + 2], [base + 3, nd]], [[-20, -20], [-20, -20]]])
        _tif(tmp_path / f"a_{d}_S2.tif", [[[0.1, 0.1], [0.1, 0.1]]] * 3 + [[[base, nd], [nd, nd]]])
    _tif(tmp_path / "a_b_2018-02-01_S2.tif", [[[9.0]]] * 4)  # another AOI whose name starts with "a_"
    assert LL.aoi_dates("a", str(tmp_path)) == ["2018-02-01", "2020-02-01"]
    med = LL.band_medians("a", str(tmp_path))
    assert med[0] == pytest.approx(7.0)  # median of 1, 2, 3, 11, 12, 13 (nodata dropped)
    assert med[1] == pytest.approx(-20.0) and med[2] == pytest.approx(0.1) and med[5] == pytest.approx(5.0)
    cache = tmp_path / "feats.json"
    feats = LL.spectral_features(["a"], data_dir=str(tmp_path), cache=str(cache))
    assert json.loads(cache.read_text())["medians"]["a"] == feats["a"]
    with pytest.raises(SystemExit, match="test AOIs"):
        LL.spectral_features(["a", "x_test"], data_dir=str(tmp_path), cache=None, test=["x_test"])
    with pytest.raises(FileNotFoundError):
        LL.band_medians("missing", str(tmp_path))


def test_real_training_pools_cover_train_and_val_only():
    full_train, fold_train, held = LL.training_pools()
    splits = json.load(open(os.path.join(ROOT, "evaluation", "splits.json"), encoding="utf-8"))
    test = set(splits["test"])
    assert len(full_train) == 21 and not test & set(full_train)
    assert sum(len(v) for v in held.values()) == 31
    for region in LL.REGIONS:
        assert not set(held[region]) & set(fold_train[region])  # a fold never trains on its held-out region
        assert not test & set(fold_train[region])
