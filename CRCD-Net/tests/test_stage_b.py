"""Tests for the Stage B code: classifier-trainer options (balanced sampling, stacked dates, fill fine-tuning,
fold splits) and the classifier benchmark (calibration, aggregation, test-split guard). Synthetic data only."""
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

torch = pytest.importorskip("torch")
torch.set_num_threads(2)

import semantics.train_classifier as T  # noqa: E402
from evaluation import classifier_benchmark as CB  # noqa: E402


def toy_store(h=64, w=64, dates=("2020-01-01", "2021-01-01", "2022-06-01"), aois=("a", "b"), skew=False, seed=0):
    rng = np.random.default_rng(seed)
    store = {}
    for aoi in aois:
        for d in dates:
            s1 = rng.normal(-12, 3, (h, w, 2)).astype(np.float32)
            s2 = rng.uniform(0.02, 0.4, (h, w, 4)).astype(np.float32)
            valid = np.ones((h, w), bool)
            if skew:  # class 0 everywhere except a small corner of class 3
                lab = np.zeros((h, w), np.uint8)
                lab[:6, :6] = 3
            else:
                lab = rng.integers(0, 5, (h, w)).astype(np.uint8)
            store[(aoi, d)] = (s1, s2, valid, lab)
    return store


@pytest.fixture(scope="module")
def store():
    return toy_store()


@pytest.fixture(scope="module")
def norm(store):
    return T.compute_norm_stats({k: v[:3] for k, v in store.items()})


# ---------------------------------------------------------------- trainer options
def test_date_neighbours_are_same_aoi_nearest_first(store):
    nb = T.date_neighbours(sorted(store), 2)
    assert nb[("a", "2021-01-01")] == [("a", "2020-01-01"), ("a", "2022-06-01")]
    assert nb[("a", "2022-06-01")] == [("a", "2021-01-01"), ("a", "2020-01-01")]
    assert all(o[0] == k[0] and o != k for k, v in nb.items() for o in v)


def test_stacked_dates_channels_and_missing_dates(store, norm):
    ctx = T.StackedDates({k: v[:3] for k, v in store.items()}, norm, 3)
    blk = ctx[("a", "2020-01-01")][(slice(0, 16), slice(0, 20))]
    assert blk.shape == (16, 20, 3 * T.STACK_CH)
    assert np.all(blk[..., 2 * T.STACK_CH:] == 0)  # only 2 other dates exist -> third block empty (validity 0)
    assert np.all(blk[..., T.STACK_CH - 1] == 1)  # validity channel of a real neighbour
    full = np.asarray(ctx[("a", "2020-01-01")])
    assert full.shape == (64, 64, 3 * T.STACK_CH)


def test_stacked_dates_without_sar_zeroes_neighbour_sar(store, norm):
    ctx = T.StackedDates({k: v[:3] for k, v in store.items()}, norm, 1, use_sar=False)
    blk = np.asarray(ctx[("b", "2021-01-01")])
    assert np.all(blk[..., :2] == 0) and np.any(blk[..., 2:6] != 0)


def test_context_for_and_extra_channels(store, norm):
    assert T.context_for(store, norm, {}) is None
    assert T.extra_channels({"stack_dates": 2}) == 14 and T.extra_channels({"temporal": True}) == T.TEMPORAL_CH
    assert isinstance(T.context_for(store, norm, {"stack_dates": 2}), T.StackedDates)


def test_balanced_sampler_oversamples_the_rare_class():
    st = toy_store(skew=True)
    nm = T.compute_norm_stats({k: v[:3] for k, v in st.items()})
    keys = sorted(st)
    rng = np.random.default_rng(0)
    rare_uniform = rare_bal = 0
    sampler = T.ClassBalancedSampler(st, keys, 16, seed=0)
    for _ in range(20):
        _, y = T.make_batch(st, keys, nm, rng, 16, 8)
        rare_uniform += int((y == 3).sum())
        _, y = T.make_batch(st, keys, nm, rng, 16, 8, sampler=sampler)
        rare_bal += int((y == 3).sum())
    assert sampler.classes == [0, 3]
    assert rare_bal > 3 * max(rare_uniform, 1)


def test_filled_patch_only_replaces_hidden_valid_pixels(store):
    s1, s2, valid, _ = store[("a", "2020-01-01")]
    valid = valid.copy()
    valid[:, :5] = False
    marker = lambda s1_, s2_, v_, hide: np.full(s2_.shape, 0.123, np.float32)  # noqa: E731
    out = T.filled_patch(marker, s1, s2, valid, 10, 10, 24, np.random.default_rng(0))
    changed = np.isclose(out, 0.123).all(-1)
    assert out.shape == (24, 24, 4) and changed.any()
    assert np.array_equal(out[~changed], s2[10:34, 10:34][~changed])


def test_fill_batches_mark_everything_observed(store, norm):
    fill = T.make_fill("gaussian")
    x, _ = T.make_batch(store, sorted(store), norm, np.random.default_rng(0), 24, 4, p_cloud=1.0, fill=fill)
    assert torch.all(x[:, 6] == 1)  # validity channel: fills are fed as observed optical (benchmark convention)


def test_default_batches_are_deterministic_per_seed(store, norm):
    a = T.make_batch(store, sorted(store), norm, np.random.default_rng(5), 24, 4)
    b = T.make_batch(store, sorted(store), norm, np.random.default_rng(5), 24, 4)
    assert torch.equal(a[0], b[0]) and torch.equal(a[1], b[1])


def test_evaluate_reports_filled_condition_for_a_stacked_model(store, norm):
    cfg = {"stack_dates": 1}
    m = T.build_model(8, 7 + T.extra_channels(cfg))
    res = T.evaluate(m, store, norm, rule_based=False, temporal=T.context_for(store, norm, cfg), fill_fn=T.make_fill("gaussian"))
    assert "trained_filled" in res and 0 <= res["trained_filled"]["mIoU"] <= 1


def test_predict_probs_is_softmax_of_logits(store, norm):
    m = T.build_model(8)
    s1, s2, valid, _ = store[("a", "2020-01-01")]
    z = T.predict_logits(m, norm, s1, s2, valid)
    p = T.predict_probs(m, norm, s1, s2, valid)
    assert np.allclose(p, T.softmax_np(z)) and np.allclose(p.sum(-1), 1, atol=1e-5)


def test_fold_splits_refuse_test_aois(tmp_path):
    from fusion.protocol import load_fold_splits
    from fusion.train_fusion import load_splits

    sp = load_splits()
    ok = tmp_path / "ok.json"
    ok.write_text(json.dumps({"train": sp["train"][:5], "val": sp["val"][:2]}))
    assert load_fold_splits(str(ok))["test"] == []
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"train": sp["train"][:5], "val": [sp["test"][0]]}))
    with pytest.raises(ValueError):
        load_fold_splits(str(bad))


# ---------------------------------------------------------------- calibration
def test_temperature_recovers_known_overconfidence():
    rng = np.random.default_rng(0)
    z0 = rng.normal(0, 1.5, (20000, 5))
    p0 = np.exp(z0) / np.exp(z0).sum(-1, keepdims=True)
    y = np.array([rng.choice(5, p=p) for p in p0])
    t = CB.fit_temperature(z0 * 2.0, y)  # logits twice too sharp -> T near 2
    assert 1.7 < t < 2.3
    assert CB.nll(z0 * 2.0, y, t) < CB.nll(z0 * 2.0, y)


def test_reliability_ece_matches_the_trainer_ece_and_round_trips():
    rng = np.random.default_rng(1)
    z = rng.normal(0, 2, (5000, 5))
    y = rng.integers(0, 5, 5000)
    r = CB.Reliability()
    r.add(z[:2500], y[:2500])
    r2 = CB.Reliability()
    r2.add(z[2500:], y[2500:])
    r.merge(r2)
    p = T.softmax_np(z)
    assert abs(r.ece() - T.ece(p, y.astype(np.uint8))) < 1e-9
    back = CB.Reliability.from_dict(r.to_dict())
    assert abs(back.ece() - r.ece()) < 1e-12 and back.n == r.n


# ---------------------------------------------------------------- aggregation
def fake_result(seed=0):
    rng = np.random.default_rng(seed)
    keys = [f"{p}|{c}" for p in ("true", "nofill", "gaussian", "fusion:fx_s0", "fusion:fx_s1")
            for c in ("famA_s0", "famA_s1", "famB_s0")]
    scenes = []
    for aoi in ("x", "y", "z"):
        for d in ("2020", "2021"):
            hid = {}
            for k in keys:
                cm = rng.integers(0, 20, (5, 5)) + np.diag(rng.integers(50, 100, 5))
                if k.endswith("famB_s0"):
                    cm = cm + np.diag([0, 40, 0, 0, 0])  # family B better on class 1
                hid[k] = cm.tolist()
            scenes.append({"aoi": aoi, "date": d, "level": "headline_25", "hidden": hid, "whole": hid})
    return {"split": "val", "levels": ["headline_25"], "clf": [], "fusion": [], "scenes": scenes, "reliability": {}}


def test_rows_group_seeds_and_fusion_members():
    rows = CB.rows_of(fake_result()["scenes"][0]["hidden"].keys())
    assert len(rows[("fusion:fx", "famA")]) == 4 and len(rows[("true", "famB")]) == 1
    assert len(rows) == 4 * 2


def test_aggregate_rows_cis_contrasts_and_verdicts():
    agg = CB.aggregate(fake_result(), ref="famA", n_boot=300)["headline_25"]
    r = agg["rows"]["nofill | famA"]["hidden"]
    assert r["mIoU_std"] is not None and r["aoi_ci"]["mIoU"][0] <= r["mIoU"] <= r["aoi_ci"]["mIoU"][1]
    names = [c["name"] for c in agg["contrasts"]]
    assert "famB vs famA @ nofill" in names and "nofill vs gaussian @ famA" in names and "nofill vs fusion:fx @ famB" in names
    assert all("verdict" in c and "p_aoi_adj" in c for c in agg["contrasts"] + agg["class_contrasts"])
    agri = [c for c in agg["class_contrasts"] if c["name"] == "famB vs famA @ true : Agriculture"][0]
    assert agri["mean_diff"] > 0


def test_markdown_renders():
    res = fake_result()
    md = CB.to_markdown(CB.aggregate(res, ref="famA", n_boot=200), res)
    assert "| nofill | famA |" in md and "contrast (mIoU, hidden)" in md


def test_test_split_is_refused_without_phase5_flag():
    with pytest.raises(SystemExit):
        CB.load_store_for("test", os.path.join(ROOT, "data"))


def test_pipeline_logits_and_fills_on_a_toy_scene(store, norm):
    m = T.build_model(8)
    c = {"model": m, "norm": norm, "cfg": {}, "use_sar": True}
    s1, s2, valid, _ = store[("a", "2020-01-01")]
    hide = np.zeros(valid.shape, bool)
    hide[10:30, 10:30] = True
    fills = CB.scene_fills({}, s1, s2, valid, hide)
    assert set(fills) == {"gaussian"} and np.array_equal(fills["gaussian"][~hide], s2[~hide])
    out = CB.pipeline_logits(c, None, ("a", "2020-01-01"), s1, s2, valid, hide, fills)
    assert set(out) == {"true", "nofill", "gaussian"} and out["true"].shape == (64, 64, 5)


def test_fewer_than_three_aois_gives_no_verdict():
    res = fake_result()
    res["scenes"] = [s for s in res["scenes"] if s["aoi"] in ("x", "y")]
    agg = CB.aggregate(res, ref="famA", n_boot=200)["headline_25"]
    assert {c["verdict"] for c in agg["contrasts"] + agg["class_contrasts"]} == {"insufficient"}


# ---------------------------------------------------------------- job plan
def test_stage_b_plan_is_complete_ordered_and_test_free():
    from program.stage_b import BENCH_FAMILIES, jobs

    js = jobs()
    ids = [j[0] for j in js]
    assert len(ids) == len(set(ids)) and ids[-1] == "B_barrier"
    for fam in BENCH_FAMILIES:  # every benchmarked checkpoint is produced by an earlier job (or by plan_initial)
        for s in (0, 1, 2):
            n = f"{fam}_s{s}"
            assert n in ids or (s == 0 and fam in ("c01_p2_saropt", "c02_p2_optonly", "c03_p2_focal", "c04_p2_temporal"))
            if n in ids:
                assert ids.index(n) < ids.index("bench_stageB")
    for s in (1, 2):  # fine-tuning starts from a c01 seed queued before it
        assert ids.index(f"c01_p2_saropt_s{s}") < ids.index(f"c08_p2_ftgauss_s{s}")
    flat = " ".join(" ".join(j[1]) for j in js)
    assert "--split test" not in flat and "phase5" not in flat


def test_per_pipeline_temperatures_are_fitted_and_applied_per_group():
    """Stage B finding: one pooled T over-softens the confident pipelines. Per group, each T is recovered."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("cb_pp", os.path.join(ROOT, "evaluation", "classifier_benchmark.py"))
    CB = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(CB)
    rng = np.random.default_rng(0)

    def draw(T_true, n=6000):
        z = rng.normal(0, 2.0, (n, CB.K))
        p = np.exp(z / T_true - (z / T_true).max(1, keepdims=True))
        p /= p.sum(1, keepdims=True)
        y = np.array([rng.choice(CB.K, p=row) for row in p])
        return z, y

    zt, yt = draw(0.5)   # under-confident logits -> fitted T ~ 0.5 (sharpen)
    zf, yf = draw(3.0)   # over-confident logits -> fitted T ~ 3 (soften)
    fit = CB.fit_temps({("c", "true"): ([zt], [yt]), ("c", "fusion"): ([zf], [yf])})
    assert fit[("c", "true")]["T"] == pytest.approx(0.5, rel=0.2)
    assert fit[("c", "fusion")]["T"] == pytest.approx(3.0, rel=0.2)
    temps = {"c": {"T": 1.7, "by_pipeline": {"true": fit[("c", "true")], "fusion": fit[("c", "fusion")]}}}
    assert CB.temp_group("fusion:p2_crcdnet_s3") == "fusion" and CB.temp_group("nofill") == "nofill"
    assert CB.temperature_for(temps, "c", "fusion:p2_crcdnet_s1") == fit[("c", "fusion")]["T"]
    assert CB.temperature_for(temps, "c", "nofill") == 1.7       # group not fitted -> pooled T
    assert CB.temperature_for({"c": {"T": 2.0}}, "c", "true") == 2.0
    assert CB.temperature_for({}, "c", "true") == 1.0
