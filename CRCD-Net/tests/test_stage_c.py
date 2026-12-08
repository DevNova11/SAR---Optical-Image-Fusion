"""Tests for Stage C (change detection): change maps, calibration, the benchmark, stories, the change head, the planner.

Synthetic arrays only; no data/, no weights, no test split. Run: python -I -m pytest -q tests/test_stage_c.py
"""
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from change_detection import semantic_change as SC  # noqa: E402
from semantics.change_models import COMPACT, Pred  # noqa: E402
from semantics.land_cover_classifier import CLASS_NAMES  # noqa: E402

F, A, U, B, W = (CLASS_NAMES.index(n) for n in ("Forest", "Agriculture", "Urban", "Bare Land", "Water"))
NORM = {"s1_mean": [-12.0, -19.0], "s1_std": [4.0, 4.0],
        "s2_mean": [0.08, 0.1, 0.12, 0.25], "s2_std": [0.03, 0.04, 0.05, 0.07]}
DATES = ["2019-02-01", "2020-06-01", "2021-10-01", "2023-02-01"]


# ---------------------------------------------------------------- synthetic AOIs
def _labels(j, h=24, w=20):
    lab = np.full((h, w), A, np.uint8)
    lab[:, :5] = F
    lab[18:, :] = W
    if j >= 1:
        lab[2:8, 8:16] = U  # urban gain between date 0 and 1
    if j >= 2:
        lab[:12, :2] = A  # forest loss between 1 and 2
        lab[18:20, :6] = A  # water -> non-water between 1 and 2
    return lab


def _aoi(name, n_dates=3, seed=0, h=24, w=20):
    """(store, labels): s1[..., 0] encodes the DW class (the oracle model reads it); s1[..., 1] carries P(Urban) for
    the 'under-confident' model; one invalid pixel and one unlabelled pixel per date."""
    rng = np.random.default_rng(seed)
    store, labels = {}, {}
    for j, d in enumerate(DATES[:n_dates]):
        lab = _labels(j, h, w)
        pu = np.where(lab == U, 0.4, 0.1).astype(np.float32)
        s1 = np.stack([lab.astype(np.float32), pu], -1)
        s2 = rng.uniform(0.02, 0.3, (h, w, 4)).astype(np.float32)
        valid = np.ones((h, w), bool)
        valid[0, -1] = False
        lab = lab.copy()
        lab[h - 1, w - 1] = SC.IGNORE
        store[(name, d)] = (s1, s2, valid)
        labels[(name, d)] = np.where(valid, lab, SC.IGNORE).astype(np.uint8)
    return store, labels


def _two_aois():
    s1, l1 = _aoi("aoi_a", 3, 0)
    s2, l2 = _aoi("aoi_b", 4, 1)
    return {**s1, **s2}, {**l1, **l2}


class Oracle:
    """Reads the DW class out of s1[..., 0]: perfect agreement with DW whatever the optical."""
    kind, full_optical_only, multi_date, temporal = "trained", False, False, False

    def __init__(self, name="oracle_s0"):
        self.name, self.key, self.cfg = name, f"trained:{name}", {"protocol": "P2", "excluded_aois": []}

    def excluded_aois(self):
        return []

    def context_dates(self, k, keys):
        return []

    def predict_date(self, s1, s2x, valid, vis_opt=None, extra=None):
        cls = np.clip(np.rint(s1[..., 0]), 0, 4).astype(np.uint8)
        return Pred.from_probs(np.eye(5, dtype=np.float32)[cls])


class UnderConfident(Oracle):
    """Dubai-like: P(Urban) rises 0.1 -> 0.4 on new urban but Bare Land stays the argmax everywhere."""

    def predict_date(self, s1, s2x, valid, vis_opt=None, extra=None):
        pu = s1[..., 1]
        p = np.zeros(s1.shape[:2] + (5,), np.float32)
        p[..., U] = pu
        p[..., B] = 0.9 - pu
        p[..., [F, A, W]] = 0.1 / 3
        return Pred.from_probs(p)


def _fills():
    from semantics.train_classifier import make_fill

    return {"gaussian": make_fill("gaussian"),
            "fusion:fake_s0": lambda s1, s2, valid, hide: np.full(s2.shape, 0.1, np.float32)}


# ---------------------------------------------------------------- change maps and scores
def test_class_ids_come_from_class_names():
    assert (SC.FOREST, SC.URBAN, SC.WATER) == (F, U, W)
    assert COMPACT == (F, U, W)


def test_label_change_types():
    la = np.array([[A, U, F, W, F]], np.uint8)
    lb = np.array([[U, U, A, A, F]], np.uint8)
    ch = SC.label_change(la, lb)
    assert ch["urban_gain"].tolist() == [[True, False, False, False, False]]
    assert ch["forest_loss"].tolist() == [[False, False, True, False, False]]
    assert ch["water_change"].tolist() == [[False, False, False, True, False]]
    assert SC.label_change(lb, la)["water_change"].tolist() == [[False, False, False, True, False]]  # both directions
    assert SC.labelled_both(np.array([0, 255, 1]), np.array([0, 0, 255])).tolist() == [True, False, False]


def test_probability_scores_catch_what_argmax_misses():
    pa = np.zeros((1, 1, 5), np.float32)
    pa[..., B], pa[..., U] = 0.8, 0.1
    pb = pa.copy()
    pb[..., B], pb[..., U] = 0.5, 0.4
    assert not SC.label_change(pa.argmax(-1), pb.argmax(-1))["urban_gain"].any()
    s = SC.prob_scores(pa, pb)["urban_gain"]
    assert np.isclose(s, 0.3).all() and SC.flag(SC.score_bins(s), 20).all()
    p3a, p3b = pa[..., list(COMPACT)], pb[..., list(COMPACT)]
    from semantics.change_models import COMPACT_CH

    assert np.allclose(SC.prob_scores(p3a, p3b, COMPACT_CH)["urban_gain"], s)


def test_score_bins_are_exact_on_the_grid_and_flag_uses_bins():
    s = np.array([-0.5, 0.0, 0.005, 0.29, 0.2899, 0.5, 0.999, 1.0, np.nan])
    b = SC.score_bins(s)
    assert b.tolist() == [0, 0, 0, 29, 28, 50, 99, 99, 0]
    assert SC.flag(b, 29).tolist() == [False, False, False, True, False, True, True, True, False]


def test_counts_prf_and_nan_rules():
    p = np.array([1, 1, 0, 0, 1], bool)
    t = np.array([1, 0, 1, 0, 1], bool)
    c = SC.counts(p, t, np.ones(5, bool))
    assert c == [2, 1, 1, 1]
    s = SC.prf(c)
    assert np.isclose(s["precision"], 2 / 3) and np.isclose(s["recall"], 2 / 3) and np.isclose(s["f1"], 2 / 3)
    assert np.isclose(s["area_ratio"], 1.0)
    assert np.isnan(SC.prf([0, 0, 0, 10])["f1"])  # no change anywhere: undefined, not 0 or 1
    assert SC.prf([0, 0, 5, 10])["f1"] == 0.0 and SC.prf([0, 0, 5, 10])["area_ratio"] == 0.0  # all missed
    assert SC.f1_of(np.array([[2, 1, 1, 0], [0, 0, 0, 3]])).shape == (2,)


def test_fit_threshold_finds_the_separating_bin_and_ap():
    rng = np.random.default_rng(0)
    pos_s, neg_s = rng.uniform(0.4, 1.0, 500), rng.uniform(0.0, 0.3, 5000)
    s = np.concatenate([pos_s, neg_s])
    t = np.concatenate([np.ones(500, bool), np.zeros(5000, bool)])
    pos, neg = SC.histogram(SC.score_bins(s), t, np.ones_like(t))
    f = SC.fit_threshold(pos, neg)
    assert 30 <= f["bin"] <= 40 and np.isclose(f["f1"], 1.0) and f["n_pos"] == 500
    assert np.isclose(SC.average_precision(pos, neg), 1.0)
    r_pos, r_neg = SC.histogram(SC.score_bins(rng.uniform(0, 1, 5500)), t, np.ones_like(t))
    assert abs(SC.average_precision(r_pos, r_neg) - 500 / 5500) < 0.05
    none = SC.fit_threshold(np.zeros(SC.N_BINS, int), neg)
    assert none["bin"] is None and np.isnan(SC.average_precision(np.zeros(SC.N_BINS, int), neg))


def test_date_pairs_and_magnitude():
    assert SC.date_pairs(["d1"]) == []
    assert SC.date_pairs(["d2", "d1"]) == [("d1", "d2", ["first_last", "consecutive"])]
    p = SC.date_pairs(["a", "b", "c", "d"])
    assert [(x, y) for x, y, _ in p] == [("a", "b"), ("a", "d"), ("b", "c"), ("c", "d")]
    assert dict(((x, y), k) for x, y, k in p)[("a", "d")] == ["first_last"]
    assert SC.date_pairs(["a", "b", "c"], ["first_last"]) == [("a", "c", ["first_last"])]
    m = SC.magnitude(0.021, 0.205)
    assert m["sign_agrees"] and np.isclose(m["ratio"], 0.021 / 0.205)
    assert not SC.magnitude(-0.1, 0.2)["sign_agrees"] and SC.magnitude(0.1, 0.0)["ratio"] is None
    tc = SC.transition_counts(np.array([B, B, U]), np.array([B, U, U]), np.ones(3, bool))
    assert tc[B, B] == 1 and tc[B, U] == 1 and tc[U, U] == 1
    assert SC.top_transitions(tc, 1)[0][1] == pytest.approx(1 / 3)


# ---------------------------------------------------------------- split guards
def test_test_split_is_refused_before_any_data_is_loaded(monkeypatch):
    from evaluation import change_benchmark as CB
    from fusion import train_fusion as TF

    monkeypatch.setattr(TF, "load_store", lambda *a, **k: pytest.fail("data loaded"))
    with pytest.raises(SystemExit, match="Phase 5"):
        CB.split_aois("test")
    with pytest.raises(SystemExit, match="Phase 5"):
        CB.main(["--name", "x", "--split", "test"])
    with pytest.raises(SystemExit, match="not in the val split"):
        CB.load_store_for("val", "data", aois=["thar_dunes"])


def test_thresholds_must_come_from_the_selection_slice(tmp_path):
    from evaluation.change_benchmark import load_thresholds

    p = tmp_path / "t.json"
    p.write_text(json.dumps({"split": "val", "keys": {}}))
    with pytest.raises(SystemExit, match="selection slice"):
        load_thresholds(str(p))
    p.write_text(json.dumps({"split": "select", "keys": {}}))
    assert load_thresholds(str(p))["split"] == "select"


# ---------------------------------------------------------------- multi-date context
torch = pytest.importorskip("torch")


def _tiny_clf(name="tiny_s0", stack=0, temporal=False, use_sar=True, excluded=(), seed=0):
    from semantics.change_models import ClassifierModel
    from semantics.train_classifier import IN_CH, STACK_CH, TEMPORAL_CH, build_model

    torch.manual_seed(seed)
    in_ch = IN_CH + STACK_CH * stack + (TEMPORAL_CH if temporal else 0)
    norm = dict(NORM)
    if temporal:
        norm.update({"t_mean": [0.3, 0.1, 1.0, 1.0], "t_std": [0.2, 0.1, 1.0, 1.0]})
    cfg = {"base": 4, "in_ch": in_ch, "use_sar": use_sar, "stack_dates": stack, "temporal": temporal,
           "protocol": "P2", "excluded_aois": list(excluded)}
    m = build_model(4, in_ch)
    return ClassifierModel(ck={"config": cfg, "norm": norm, "state_dict": m.state_dict()}, name=name)


def test_stacked_context_equals_train_classifier_and_hides_cloudy_partner():
    from semantics.train_classifier import context_for

    store, _ = _aoi("aoi_a", 4)
    clf = _tiny_clf(stack=2)
    ref = context_for(store, clf.norm, clf.cfg)
    for k in store:
        assert np.array_equal(clf.context(store, k, {}), np.asarray(ref[k]))
    k, partner = ("aoi_a", DATES[1]), ("aoi_a", DATES[0])
    assert partner in clf.context_dates(k, sorted(store))
    hide = np.zeros(store[partner][2].shape, bool)
    hide[5:15, 5:15] = True
    s1, s2, valid = store[partner]
    ctx = clf.context(store, k, {partner: (s2, valid & ~hide)})  # no-fill view of the cloudy partner
    j = clf.context_dates(k, sorted(store)).index(partner) * 7
    clean = clf.context(store, k, {})
    assert np.all(ctx[hide][:, j + 2:j + 6] == 0) and np.all(ctx[hide][:, j + 6] == 0)  # optical + validity hidden
    assert np.array_equal(ctx[..., j:j + 2], clean[..., j:j + 2])  # SAR of the partner kept
    assert np.array_equal(ctx[~hide], clean[~hide])


def test_temporal_context_equals_train_classifier_and_drops_hidden_ndvi():
    from semantics.train_classifier import context_for

    store, _ = _aoi("aoi_a", 4)
    clf = _tiny_clf(temporal=True)
    ref = context_for(store, clf.norm, clf.cfg)
    for k in store:
        assert np.allclose(clf.context(store, k, {}), ref[k], equal_nan=True)
    k, cloudy = ("aoi_a", DATES[3]), ("aoi_a", DATES[0])
    hide = np.ones(store[cloudy][2].shape, bool)
    s1, s2, valid = store[cloudy]
    got = clf.temporal_all(store, {cloudy: (s2, valid & ~hide)})[k]
    rest = {kk: v for kk, v in store.items() if kk != cloudy}
    from semantics.train_classifier import normalize_temporal, raw_temporal_features

    want = normalize_temporal(raw_temporal_features(rest), clf.norm)[k]
    assert np.allclose(got[..., :2], want[..., :2], atol=1e-5)  # NDVI stats from the other clear dates only


# ---------------------------------------------------------------- the benchmark end to end
def _run(models, split="select", thresholds=None, scenarios=("t2", "both"), levels=("headline_25",)):
    from evaluation.change_benchmark import run

    store, labels = _two_aois()
    return run(split=split, levels=list(levels), scenarios=list(scenarios), store=store,
               label_fn=lambda k, valid: labels[k], models=models, fills=_fills(), thresholds=thresholds,
               info={m.key: {"protocol": "P2"} for m in models})


def test_oracle_gets_f1_one_on_true_optical_and_counts_are_consistent():
    from evaluation.change_benchmark import aggregate, to_markdown

    res = _run([Oracle()])
    assert {r["aoi"] for r in res["pairs"]} == {"aoi_a", "aoi_b"}
    agg = aggregate(res, n_boot=200)
    B = agg["blocks"]["headline_25|both|all"]
    for fill in ("true", "nofill", "gaussian", "fusion:fake"):  # the oracle reads SAR, so every pipeline is perfect
        for t in SC.CHANGE_TYPES:
            e = B["rows"][f"{fill} | trained:oracle"]["argmax"]["whole"][t]
            assert e["f1"] == pytest.approx(1.0) and e["area_ratio"] == pytest.approx(1.0)
    r0 = res["pairs"][0]
    for k, d in r0["argmax"]["whole"].items():
        for t, c in d.items():
            assert sum(c) == r0["n_px"]["whole"] and c[0] + c[2] == r0["dw_change_px"]["whole"][t]
    # true optical: identical whole-region counts in every scenario
    by = {}
    for r in res["pairs"]:
        by.setdefault((r["aoi"], r["t1"], r["t2"]), []).append(r["argmax"]["whole"]["true|trained:oracle_s0"])
    assert all(all(x == v[0] for x in v) for v in by.values())
    md = to_markdown(agg, res)
    assert "upper bound" in md and "urban_gain" in md
    json.dumps({"raw": res, "aggregate": agg})


def test_dropping_an_aoi_rebuilds_change_claims_from_the_raw_pairs_without_mutating():
    from evaluation import stats as S
    from evaluation.change_benchmark import aggregate

    res = _run([Oracle()])
    full = {"raw": res, "aggregate": aggregate(res, n_boot=200)}
    n_pairs = len(res["pairs"])
    out = S.drop_aois(full, ["aoi_b"])
    assert len(res["pairs"]) == n_pairs and full["aggregate"]["blocks"]["headline_25|t2|all"]["n_aois"] == 2
    assert {p["aoi"] for p in out["raw"]["pairs"]} == {"aoi_a"} and out["raw"]["aois"] == ["aoi_a"]
    assert all(B["n_aois"] == 1 for B in out["aggregate"]["blocks"].values())
    assert all("aoi_b" not in by for H in out["raw"]["hist"].values() for by in H.values())
    assert S.result_kind(out) == "change_benchmark" and S.analyze_change_benchmark(out)  # still analyzable
    with pytest.raises(ValueError):
        S.drop_aois(full, ["aoi_a", "aoi_b"])  # nothing left


def test_calibration_fixes_dubai_like_under_detection():
    """Approach (a): P(Urban) rises on new urban but never wins the argmax -> argmax misses all of it; a threshold
    fit on the 'select' run recovers it on an independent run."""
    from evaluation.change_benchmark import aggregate, fit_thresholds

    m = UnderConfident("underconf_s0")
    sel = _run([m], split="select")
    th = fit_thresholds(sel)
    f = th["keys"]["true|trained:underconf_s0"]["urban_gain"]
    assert 1 <= f["bin"] <= 30 and f["f1"] == pytest.approx(1.0)
    val = _run([m], split="val", thresholds={**th, "_path": "x"})
    B = aggregate(val, n_boot=200)["blocks"]["headline_25|t2|all"]
    row = B["rows"]["true | trained:underconf"]
    assert row["argmax"]["whole"]["urban_gain"]["f1"] == 0.0 and row["argmax"]["whole"]["urban_gain"]["area_ratio"] == 0.0
    assert row["calibrated"]["whole"]["urban_gain"]["f1"] == pytest.approx(1.0)
    c = [x for x in B["contrasts"] if x["name"] == "calibrated vs argmax | true | trained:underconf"
         and x["region"] == "whole" and x["type"] == "urban_gain"][0]
    assert c["mean_diff"] == pytest.approx(1.0) and c["aoi"]["ci"][0] > 0 and c["kind"] == "cm"
    from evaluation import stats as ST

    ST.family_verdicts([c])  # records are stats.py-compatible
    assert c["verdict"] in {"real", "negligible", "suggestive", "noise", "insufficient"}


def test_benchmark_runs_trained_stacked_temporal_rule_and_head(tmp_path):
    from evaluation.change_benchmark import aggregate, fit_thresholds, to_markdown
    from semantics.change_models import HEAD_IN, ChangeHeadModel, RuleModel, build_head

    base = _tiny_clf("tinybase_s0")
    head = build_head(8, HEAD_IN)
    p = tmp_path / "cchead_s0.pt"
    torch.save({"state_dict": head.state_dict(), "norm": base.norm,
                "config": {"kind": "change_head", "width": 8, "in_ch": HEAD_IN, "excluded_aois": []},
                "base": {"state_dict": base.model.state_dict(), "config": base.cfg, "norm": base.norm},
                "meta": {"thresholds": {}}}, p)
    hm = ChangeHeadModel(str(p))
    models = [_tiny_clf("tiny_s0"), _tiny_clf("tiny_s1", seed=1), _tiny_clf("stack_s0", stack=2),
              _tiny_clf("temp_s0", temporal=True), RuleModel(), hm]
    res = _run(models, scenarios=("t2", "t1", "both"))
    keys = set(res["pairs"][0]["argmax"]["whole"])
    assert "nofill|rule" not in keys and "gaussian|rule" in keys and "nofill|head:cchead_s0" in keys
    agg = aggregate(res, n_boot=100)
    rows = agg["blocks"]["headline_25|both|all"]["rows"]
    assert rows["gaussian | trained:tiny"]["argmax"]["whole"]["urban_gain"]["n_members"] == 2  # seeds grouped
    th = fit_thresholds(res)
    assert set(th["keys"]) == keys
    val = _run(models, split="val", thresholds={**th, "_path": "x"})
    assert "calibrated" in val["pairs"][0]
    md = to_markdown(aggregate(val, n_boot=100), val)
    assert "calibrated" in md and "head:cchead" in md
    with pytest.raises(ValueError):
        from semantics.change_models import ClassifierModel

        ClassifierModel(str(p))


def test_stacked_model_is_rerun_when_its_partner_is_cloudy():
    from evaluation.change_benchmark import AOIData
    from fusion.eval_fusion import level_mask

    store, labels = _aoi("aoi_a", 3)
    clf = _tiny_clf(stack=1)
    data = AOIData(store, labels, _fills())
    ks = sorted(store)
    data.set_level({k: level_mask(store[k][2].shape, i, "high_60") for i, k in enumerate(ks)})
    data.set_pipe("nofill")
    a, b = ks[0], ks[1]
    assert a in clf.context_dates(b, ks)
    p_clear_partner = data.predict(clf, b, (b,)).p3  # only b cloudy
    p_cloudy_partner = data.predict(clf, b, (a, b)).p3  # a cloudy too, and a is b's context date
    assert not np.allclose(p_clear_partner, p_cloudy_partner)
    single = _tiny_clf()
    assert data.predict(single, b, (b,)) is data.predict(single, b, (a, b))  # single-date: one memo entry


# ---------------------------------------------------------------- stories
def test_story_eligibility_rules():
    from evaluation.change_stories import eligibility
    from semantics.change_models import RuleModel

    splits = {"train": ["bengaluru_sarjapur"], "val": ["dubai_islands_v2"], "test": ["krs_reservoir"]}
    seen, held = Oracle(), Oracle()
    held.excluded_aois = lambda: ["bengaluru_sarjapur"]
    assert eligibility("dubai_islands_v2", seen, splits)[0]
    assert not eligibility("bengaluru_sarjapur", seen, splits)[0]
    assert eligibility("bengaluru_sarjapur", held, splits)[0]
    assert eligibility("bengaluru_sarjapur", RuleModel(), splits)[0]
    assert not eligibility("krs_reservoir", held, splits)[0]


def test_story_table_on_synthetic_aois():
    from evaluation.change_stories import run, to_markdown

    splits = {"train": ["bengaluru_sarjapur", "chimakurthy_quarry"], "val": ["dubai_islands_v2"], "test": []}

    def store_fn(aoi):
        st, _ = _aoi(aoi, 4)
        return st

    def label_fn(k, valid):
        lab = _aoi(k[0], 4)[1][k].copy()
        if k[1] == DATES[0]:
            lab[3:7, 9:15] = SC.IGNORE  # DW gap at t1 only, on the new-urban block
        return lab

    def foot(aoi, date):
        m = np.zeros((24, 20), bool)
        m[:, 10:] = True
        return m, ["custom_train_aoi"]

    res = run(models=[Oracle(), UnderConfident("uc_s0")], fills=_fills(), info={}, store_fn=store_fn,
              label_fn=label_fn, splits=splits, footprint_fn=foot, only=["dubai_islands_v2", "bengaluru_sarjapur"],
              nodata_fn=lambda k, valid: np.zeros(valid.shape, bool))
    assert "bengaluru_sarjapur" not in res["stories"]
    assert any(s["aoi"] == "bengaluru_sarjapur" and "seen" in s["reason"] for s in res["skipped"])
    S = res["stories"]["dubai_islands_v2"]
    assert S["type"] == "urban_gain" and S["train_footprints_inside"] == ["custom_train_aoi"]
    true_or = [r for r in S["rows"] if r["pipeline"] == "true" and r["model"] == "trained:oracle_s0"][0]
    g = true_or["regions"]["all"]
    assert g["argmax"]["net"] == pytest.approx(g["dw"]["net"]) and g["argmax"]["ratio"] == pytest.approx(1.0)
    assert g["argmax"]["sign_agrees"] and g["dw"]["net"] > 0 and "outside_train" in true_or["regions"]
    assert "story_check_convention" in true_or
    assert set(S["dw_coverage"]) == set(DATES) and S["dw_coverage"][DATES[0]]["labelled"] < S["dw_coverage"][DATES[3]]["labelled"]
    assert S["t2_only_labelled"]["px_frac"] == pytest.approx(24 / (24 * 20 - 1)) and S["t2_only_labelled"]["dw_t2"]["Urban"] == 1.0
    assert true_or["t2_only_labelled_clf"]["t2"]["Urban"] == 1.0  # the oracle sees the urban the DW gap hides at t1
    tl = true_or["timeline"]
    assert [d["date"] for d in tl] == DATES and tl[0]["dw_labelled_share_of_X"] == 0.0
    assert tl[1]["X_dw"] == tl[1]["X_clf_same_px"] == 1.0 and tl[0]["X_clf_all"] == 0.0  # oracle == DW wherever labelled
    uc =[r for r in S["rows"] if r["pipeline"] == "true" and r["model"] == "trained:uc_s0"][0]["regions"]["all"]
    assert uc["argmax"]["net"] == 0 and uc["soft"]["net"] > 0 and uc["dw_change_goes_to"][0][0] == "Bare Land->Bare Land"
    md = to_markdown(res)
    assert "dubai_islands_v2" in md and "outside_train" in md


# ---------------------------------------------------------------- change head training (approach c)
def _labeled(aoi="aoi_a", n=3, seed=0):
    st, lab = _aoi(aoi, n, seed, h=40, w=36)
    return {k: (*v, lab[k]) for k, v in st.items()}


def test_head_shapes_pairs_weights_and_one_training_step():
    from semantics.change_models import HEAD_IN, build_head
    from semantics.train_change import (ChangeSampler, bench_pairs, change_loss, forward_pairs, make_batch,
                                        pos_weights)

    store = {**_labeled("aoi_a", 3), **_labeled("aoi_b", 4, 1)}
    fp, bp = forward_pairs(store), bench_pairs(store)
    assert len(fp) == 3 + 6 and len(bp) == 3 + 4
    pw, frac = pos_weights(store, fp)
    assert pw.shape == (3,) and (pw >= 1).all() and all(0 <= f < 0.5 for f in frac)
    head = build_head(8, HEAD_IN)
    assert head(torch.randn(1, HEAD_IN, 37, 45)).shape == (1, 3, 37, 45)
    base = _tiny_clf("tb_s0")
    base.output = "logits"
    rng = np.random.default_rng(0)
    sampler = ChangeSampler(store, fp, 16)
    x, y, m = make_batch(store, sampler, base, None, rng, 16, 4, p_cloud=1.0, margin=8)
    assert x.shape == (4, HEAD_IN, 16, 16) and y.shape == (4, 3, 16, 16) and m.shape == (4, 16, 16)
    assert float(x[:, -2:].min()) == 0.0  # p_cloud=1: some optical hidden
    opt = torch.optim.Adam(head.parameters(), lr=1e-2)
    pwt = torch.from_numpy(pw)
    l0 = change_loss(head(x), y, m, pwt)
    for _ in range(5):
        loss = change_loss(head(x), y, m, pwt)
        opt.zero_grad()
        loss.backward()
        opt.step()
    assert torch.isfinite(l0) and change_loss(head(x), y, m, pwt).item() < l0.item()


def test_head_evaluation_and_slice_thresholds():
    from fusion.eval_fusion import level_mask
    from semantics.change_models import HEAD_IN, build_head
    from semantics.train_change import bench_pairs, base_cache, evaluate, fit_slice_thresholds, select_score

    store = _labeled("aoi_a", 3)
    base = _tiny_clf("tb_s0")
    base.output = "logits"
    hides = {k: level_mask(store[k][2].shape, i, "headline_25") for i, k in enumerate(sorted(store))}
    cache = base_cache(base, store, None, hides)
    res = evaluate(build_head(8, HEAD_IN), store, bench_pairs(store), cache)
    assert set(res) == {"clean", "cloudy"} and set(res["clean"]) == set(SC.CHANGE_TYPES)
    thr = fit_slice_thresholds(res)
    assert all(v is None or 1 <= v < SC.N_BINS for v in thr.values())
    assert isinstance(select_score(res), float)
    res2 = evaluate(build_head(8, HEAD_IN), store, bench_pairs(store), cache, thresholds=thr)
    assert any("at_slice_threshold" in res2["clean"][t] for t in SC.CHANGE_TYPES if thr[t] is not None)


# ---------------------------------------------------------------- planner
def test_stage_c_plan_and_queue_never_touch_the_real_queue(tmp_path, monkeypatch):
    from program import jobs as JOBS
    from program import stage_c as C

    real = JOBS.JOBS
    before = os.path.getmtime(real) if os.path.exists(real) else None
    added = []
    monkeypatch.setattr(C, "add", lambda job_id, stage, cmd=None, **kw: added.append((job_id, cmd or [], kw)) or True)
    monkeypatch.setattr(C, "ROOT", str(tmp_path))
    for p in ["semantics/weights/exp/c01_p2_saropt_s0.pt", "semantics/weights/exp/c01_p2_saropt_s1.pt",
              "semantics/weights/exp/c05_p2_storyholdout_s0.pt", "semantics/weights/exp/c02_p2_optonly_s0.pt",
              "semantics/weights/classifier_dw.pt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt",
              "fusion/weights/exp/p2_crcdnet_s0.pt", "fusion/weights/exp/p2_unet_full_s0.pt"]:
        (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / p).write_bytes(b"")
    est = C.estimate()
    assert not (tmp_path / "logs").exists() and not added  # the dry run writes and queues nothing
    assert not any("c02_p2_optonly" in j[0] for j in est)  # not a default Stage C family
    assert any(j[0] == "C_sel_c02_p2_optonly" for j in C.estimate(all_groups=True))
    C.plan()
    assert [a[0] for a in added] == ["C_queue"]
    added.clear()
    C.queue()
    ids = [a[0] for a in added]
    for s in (0, 1, 2):
        assert f"C_train_cc01_p2_saropt_s{s}" in ids and f"C_train_cc05_p2_storyholdout_s{s}" in ids
    cmd = dict((a[0], a[1]) for a in added)
    assert "semantics/weights/exp/c01_p2_saropt_s1.pt" in cmd["C_train_cc01_p2_saropt_s1"]
    assert "semantics/weights/exp/c01_p2_saropt_s0.pt" in cmd["C_train_cc01_p2_saropt_s2"]  # falls back to _s0
    for g in ("c01_p2_saropt", "c05_p2_storyholdout", "shipped", "cc01_p2_saropt", "cc05_p2_storyholdout"):
        assert ids.index(f"C_sel_{g}") < min(i for i, x in enumerate(ids) if x.startswith(f"C_val_{g}"))
        assert f"C_story_{g}" in ids
    assert max(ids.index(i) for i in ids if i.startswith("C_train_")) < ids.index("C_sel_cc01_p2_saropt")
    assert ids[-2:] == ["C_summary", "C_barrier"]
    for jid, c, kw in added:
        assert "test" not in c and "--phase5-confirmed" not in c
        if jid.startswith("C_val_") or jid.startswith("C_story_"):
            g = jid.split("_", 2)[2]
            g = next(x for x in ("c01_p2_saropt", "c05_p2_storyholdout", "shipped", "cc01_p2_saropt", "cc05_p2_storyholdout")
                     if g.startswith(x))
            assert c[c.index("--thresholds") + 1] == f"logs/change_thresholds_{g}.json"
        if jid.startswith(("C_sel_", "C_val_", "C_story_")):
            assert ("--no-rule" in c) == ("shipped" not in jid)
            assert "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt" in c  # the Stage A winner, existing seeds only
            assert "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt" not in c
            assert "fusion/weights/exp/p2_crcdnet_s0.pt" not in c and "fusion/weights/exp/p2_unet_full_s0.pt" not in c
    assert (tmp_path / "logs" / "stageC" / "queue.json").exists()
    assert (os.path.getmtime(real) if os.path.exists(real) else None) == before


def test_stage_c_summary_writes_results_from_logs(tmp_path, monkeypatch):
    from evaluation.change_benchmark import aggregate
    from program import stage_c as C

    monkeypatch.setattr(C, "ROOT", str(tmp_path))
    (tmp_path / "logs").mkdir()
    (tmp_path / "docs").mkdir()
    res = _run([Oracle()], split="val", scenarios=("both",))
    (tmp_path / "logs" / "change_benchmark_x_val.json").write_text(json.dumps({"raw": res, "aggregate": aggregate(res, n_boot=50)}))
    C.summary()
    txt = (tmp_path / "docs" / "stageC_results.md").read_text(encoding="utf-8")
    assert "true | trained:oracle" in txt and "1.000" in txt


# ---------------------------------------------------------------- the CLIs end to end (loaders patched to synthetic data)
def _save_tiny_clf(path, stack=0):
    c = _tiny_clf(stack=stack)
    torch.save({"config": c.cfg, "norm": c.norm, "state_dict": c.model.state_dict()}, path)
    return str(path)


def _patch_data(monkeypatch, aois, h=40, w=36):
    """Synthetic scenes for any AOI name; records every AOI the code asks for."""
    from fusion import train_fusion as TF
    from semantics import dw_labels as DWL

    asked = []
    cache = {a: _aoi(a, 3, i, h, w) for i, a in enumerate(aois)}

    def load_store(data_dir, names):
        asked.extend(names)
        return {k: v for a in names if a in cache for k, v in cache[a][0].items()}

    monkeypatch.setattr(TF, "load_store", load_store)
    monkeypatch.setattr(DWL, "load_dw_labels", lambda a, d, data_dir="data", valid=None, min_prob=0.5:
                        (cache[a][1][(a, d)], None) if a in cache else None)
    monkeypatch.setattr(DWL, "load_dw_probs", lambda a, d, data_dir="data": None)
    return asked, cache


def test_benchmark_and_story_clis_select_then_val(tmp_path, monkeypatch):
    from evaluation import change_benchmark as CB
    from evaluation import change_stories as CS
    from fusion.protocol import load_selection
    from fusion.train_fusion import load_splits

    sel, val = load_selection(), load_splits()["val"]
    asked, _ = _patch_data(monkeypatch, sel + val)
    clf = _save_tiny_clf(tmp_path / "tinyclf_s0.pt")
    out = str(tmp_path / "out")
    CB.main(["--name", "t", "--split", "select", "--clf", clf, "--n-boot", "50", "--out-dir", out])
    th = os.path.join(out, "change_thresholds_t.json")
    assert os.path.exists(th) and os.path.exists(os.path.join(out, "change_benchmark_t_select.md"))
    CB.main(["--name", "t", "--split", "val", "--clf", clf, "--thresholds", th, "--n-boot", "50", "--out-dir", out,
             "--levels", "headline_25", "high_60", "--scenarios", "t2", "t1", "both"])
    d = json.load(open(os.path.join(out, "change_benchmark_t_val.json")))
    assert d["raw"]["thresholds"] and "headline_25|t1|all" in d["aggregate"]["blocks"]
    assert any("calibrated" in r for r in d["raw"]["pairs"])
    monkeypatch.setattr(CS, "footprint_mask", lambda aoi, date, data_dir, others: (np.zeros((40, 36), bool), []))
    CS.main(["--name", "t", "--clf", clf, "--thresholds", th, "--out-dir", out])
    s = json.load(open(os.path.join(out, "change_stories_t.json")))
    assert "dubai_islands_v2" in s["stories"] and "bengaluru_sarjapur" not in s["stories"]
    assert not set(asked) & set(load_splits()["test"])


def test_train_change_cli_p2_end_to_end(tmp_path, monkeypatch):
    from change_detection.semantic_change import CHANGE_TYPES
    from fusion import train_fusion as TF
    from semantics.change_models import ChangeHeadModel
    from semantics.train_change import main

    splits = {"train": ["t_a", "t_b", "t_c"], "val": ["v_a"], "test": ["x_test"]}
    monkeypatch.setattr(TF, "load_splits", lambda path=None: splits)
    asked, cache = _patch_data(monkeypatch, ["t_a", "t_b", "t_c", "v_a"])
    import semantics.train_classifier as TC

    def labeled(data_dir, aois, min_prob):
        assert "x_test" not in aois
        asked.extend(aois)
        return {k: (*v, cache[a][1][k]) for a in aois for k, v in cache[a][0].items()}

    monkeypatch.setattr(TC, "load_labeled_store", labeled)
    selfile = tmp_path / "sel.json"
    selfile.write_text(json.dumps({"selection": ["t_c"]}))
    base = _save_tiny_clf(tmp_path / "base_s0.pt", stack=1)
    out, jd = str(tmp_path / "cc_s0.pt"), str(tmp_path / "logs")
    main(["--init", base, "--name", "cc_s0", "--out", out, "--json-dir", jd, "--select-file", str(selfile),
          "--iters", "4", "--eval-every", "2", "--batch", "2", "--patch", "16", "--margin", "4", "--width", "8",
          "--exclude-aois", "t_b"])
    ck = torch.load(out, map_location="cpu")
    assert ck["config"]["kind"] == "change_head" and ck["config"]["protocol"] == "P2"
    assert ck["config"]["excluded_aois"] == ["t_b"] and set(ck["meta"]["thresholds"]) == set(CHANGE_TYPES)
    summ = json.load(open(os.path.join(jd, "cc_s0.json")))
    assert set(summ["val"]) == {"clean", "cloudy"} and summ["config"]["base_stack_dates"] == 1
    assert asked.count("t_b") == 0 and "x_test" not in asked  # excluded and test AOIs never loaded
    hm = ChangeHeadModel(out)
    assert hm.base.stack == 1 and hm.excluded_aois() == ["t_b"]
