"""Tests for evaluation/stats.py: synthetic cases with known answers + consistency with the files already in logs/.

No model, no data/ access, no test split. Run:  python -I -m pytest -q tests/test_stats.py
"""
import glob
import importlib.util
import json
import os

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(ROOT, "logs")

# Load by path: `import evaluation` runs evaluation/__init__.py, which pulls in the whole provenance stack.
_spec = importlib.util.spec_from_file_location("crcd_stats", os.path.join(ROOT, "evaluation", "stats.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

NB = 2000  # bootstrap size for tests (keeps the suite light; production default is 10k)


def _ref_miou(cm):
    """Copy of fusion.eval_fusion.miou (kept here so the test needs no torch-side imports)."""
    tp = np.diag(cm).astype(float)
    union = cm.sum(0) + cm.sum(1) - tp
    present = cm.sum(1) > 0
    iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
    return float(np.nanmean(iou[present])) if present.any() else float("nan"), iou


# ================================================================ confusion-matrix metrics
def test_miou_matches_reference_on_random_matrices():
    rng = np.random.default_rng(3)
    for _ in range(50):
        cm = rng.integers(0, 50, (5, 5))
        cm[rng.integers(5)] = 0  # an absent label class
        m, iou = S.miou(cm)
        rm, riou = _ref_miou(cm)
        assert m == pytest.approx(rm)
        np.testing.assert_allclose(iou, riou, equal_nan=True)


def test_miou_known_values():
    perfect = np.diag([10, 20, 30, 0, 5])
    m, iou = S.miou(perfect)
    assert m == pytest.approx(1.0)  # Bare Land absent from labels -> excluded from the mean
    assert np.isnan(iou[3])
    cm = np.array([[3, 1], [1, 3]])  # IoU = 3 / (3 + 1 + 1) for both classes
    assert S.miou(cm)[0] == pytest.approx(0.6)


def test_miou_batch_equals_loop():
    rng = np.random.default_rng(4)
    cms = rng.integers(0, 30, (7, 5, 5))
    mb, ib = S.miou_batch(cms)
    for k in range(7):
        assert mb[k] == pytest.approx(S.miou(cms[k])[0])
        np.testing.assert_allclose(ib[k], S.miou(cms[k])[1], equal_nan=True)


def test_cm_metric_class_by_name_and_oa():
    cm = np.array([[8, 2, 0, 0, 0], [0, 5, 5, 0, 0], [0, 0, 10, 0, 0], [0] * 5, [0, 0, 0, 0, 4]])
    assert S.cm_metric(cm, "Urban") == pytest.approx(10 / 15)
    assert S.cm_metric(cm, 2) == pytest.approx(10 / 15)
    assert S.cm_metric(cm, "oa") == pytest.approx(27 / 34)


# ================================================================ resampling
def test_weights_rows_sum_to_n_and_cluster_weights_move_whole_clusters():
    w = S.scene_weights(10, 50, seed=1)
    assert w.shape == (50, 10) and np.all(w.sum(1) == 10)
    groups = ["a"] * 3 + ["b"] * 2 + ["c"] * 5
    cw = S.cluster_weights(groups, 200, seed=1)
    gi, _ = S.group_index(groups)
    for g in range(3):
        cols = cw[:, gi == g]
        assert np.all(cols == cols[:, :1])  # every scene of an AOI has the same multiplicity
    # total weight = sum of the drawn clusters' sizes
    assert set(np.unique(cw.sum(1))) <= {3 * i + 2 * j + 5 * k for i in range(4) for j in range(4) for k in range(4)}


def test_fixed_seed_is_deterministic_and_seed_matters():
    rng = np.random.default_rng(0)
    d = rng.normal(0.2, 1, 40)
    g = [f"aoi{i % 6}" for i in range(40)]
    r1 = S.bootstrap_mean_diff(d, groups=g, n_boot=NB, seed=0)
    r2 = S.bootstrap_mean_diff(d, groups=g, n_boot=NB, seed=0)
    r3 = S.bootstrap_mean_diff(d, groups=g, n_boot=NB, seed=1)
    assert r1 == r2
    assert r1["scene"]["ci"] != r3["scene"]["ci"]


# ================================================================ bootstrap: known answers
def test_constant_positive_difference_gives_degenerate_ci_and_min_p():
    a = np.linspace(20, 30, 24)
    b = a - 0.5  # A beats B by exactly 0.5 on every scene, whatever the scene's level
    g = [f"aoi{i // 4}" for i in range(24)]
    r = S.bootstrap_mean_diff(a, b, g, n_boot=NB)
    assert r["mean_diff"] == pytest.approx(0.5)
    assert r["scene"]["ci"] == pytest.approx([0.5, 0.5])
    assert r["aoi"]["ci"] == pytest.approx([0.5, 0.5])
    assert r["scene"]["p"] == pytest.approx(2 / (NB + 1))
    assert r["aoi"]["n_aois"] == 6


def test_identical_methods_give_p_one():
    a = np.random.default_rng(1).normal(size=30)
    r = S.bootstrap_mean_diff(a, a.copy(), [str(i % 5) for i in range(30)], n_boot=NB)
    assert r["mean_diff"] == 0
    assert r["scene"]["p"] == 1.0 and r["aoi"]["p"] == 1.0


def test_normal_case_ci_matches_theory():
    rng = np.random.default_rng(7)
    d = rng.normal(0.5, 1.0, 400)
    r = S.bootstrap_mean_diff(d, n_boot=NB)
    half = 1.96 * d.std(ddof=1) / np.sqrt(d.size)
    lo, hi = r["scene"]["ci"]
    assert lo == pytest.approx(d.mean() - half, abs=0.03)
    assert hi == pytest.approx(d.mean() + half, abs=0.03)
    assert r["scene"]["p"] < 0.001


def test_null_case_p_is_not_small():
    rng = np.random.default_rng(11)
    ps = [S.bootstrap_mean_diff(rng.normal(0, 1, 60), n_boot=500, seed=k)["scene"]["p"] for k in range(40)]
    # under H0 roughly 5% of p-values fall below 0.05; allow generous slack
    assert np.mean(np.array(ps) < 0.05) <= 0.2
    assert np.median(ps) > 0.2


def test_cluster_bootstrap_is_wider_when_scenes_share_an_aoi_effect():
    rng = np.random.default_rng(5)
    aoi_effect = rng.normal(0, 1.0, 6)
    groups = [f"aoi{i}" for i in range(6) for _ in range(4)]
    d = np.array([aoi_effect[int(g[3:])] for g in groups]) + rng.normal(0, 0.05, 24) + 0.3
    r = S.bootstrap_mean_diff(d, groups=groups, n_boot=NB)
    w_scene = np.diff(r["scene"]["ci"])[0]
    w_aoi = np.diff(r["aoi"]["ci"])[0]
    assert w_aoi > 1.5 * w_scene


def test_pairing_removes_shared_scene_variation():
    rng = np.random.default_rng(2)
    scene_level = rng.normal(20, 5, 50)  # huge between-scene spread
    a, b = scene_level + 0.3 + rng.normal(0, 0.05, 50), scene_level
    r = S.bootstrap_mean_diff(a, b, n_boot=NB)
    assert r["scene"]["ci"][0] > 0.2 and r["scene"]["ci"][1] < 0.4


def test_shift_p_value_method():
    boot = np.array([0.9, 1.0, 1.1, 1.2, 0.8])
    assert S.p_two_sided(boot, 1.0, "shift") == pytest.approx(1 / 6)
    assert S.p_two_sided(boot, method="percentile") == pytest.approx(2 / 6)
    with pytest.raises(ValueError):
        S.p_two_sided(boot, None, "shift")


def test_cm_bootstrap_identical_and_better():
    rng = np.random.default_rng(9)
    lab_counts = rng.integers(50, 200, (12, 5))
    good = np.stack([np.diag(c) for c in lab_counts]).astype(float)
    bad = good.copy()
    for k in range(12):  # B sends 30% of every class to the next class
        for c in range(5):
            moved = np.floor(0.3 * good[k, c, c])
            bad[k, c, c] -= moved
            bad[k, c, (c + 1) % 5] += moved
    groups = [f"aoi{k // 2}" for k in range(12)]
    same = S.bootstrap_cm_diff(good, good.copy(), groups, n_boot=NB)
    assert same["mean_diff"] == 0 and same["scene"]["ci"] == [0.0, 0.0] and same["aoi"]["p"] == 1.0
    r = S.bootstrap_cm_diff(good, bad, groups, n_boot=NB)
    assert r["a"] == pytest.approx(1.0)
    assert r["mean_diff"] > 0.3
    assert r["aoi"]["ci"][0] > 0 and r["aoi"]["p"] < 0.01
    assert set(r["aoi"]["per_class"]) == set(S.CLASS_NAMES)
    assert all(v["diff"] > 0 for v in r["aoi"]["per_class"].values())


def test_cm_point_estimate_is_pooled_not_mean_of_scenes():
    a = np.array([np.diag([100, 0, 0, 0, 0]), np.diag([0, 1, 0, 0, 0])], float)
    b = a.copy()
    b[1] = [[0] * 5, [0, 0, 1, 0, 0], [0] * 5, [0] * 5, [0] * 5]
    r = S.bootstrap_cm_diff(a, b, n_boot=200)
    pooled_a, pooled_b = S.miou(a.sum(0))[0], S.miou(b.sum(0))[0]
    assert r["mean_diff"] == pytest.approx(pooled_a - pooled_b)


# ================================================================ multiple comparisons
def test_holm_and_bh_known_values():
    p = [0.01, 0.04, 0.03, 0.005]
    assert S.holm(p) == pytest.approx([0.03, 0.06, 0.06, 0.02])
    assert S.benjamini_hochberg(p) == pytest.approx([0.02, 0.04, 0.04, 0.02])
    assert S.adjust(p, "bonferroni") == pytest.approx([0.04, 0.16, 0.12, 0.02])


def test_adjust_caps_at_one_handles_nan_and_dicts():
    assert S.holm([0.6, 0.7]) == pytest.approx([1.0, 1.0])
    out = S.holm([0.01, float("nan"), 0.02])
    assert out[0] == pytest.approx(0.02) and np.isnan(out[1]) and out[2] == pytest.approx(0.02)
    d = S.adjust({"x": 0.01, "y": 0.04}, "holm")
    assert d == pytest.approx({"x": 0.02, "y": 0.04})


def test_holm_is_monotone_in_sorted_order():
    rng = np.random.default_rng(0)
    p = rng.uniform(0, 0.2, 20)
    adj = np.array(S.holm(p))
    order = np.argsort(p)
    assert np.all(np.diff(adj[order]) >= -1e-12)
    assert np.all(adj >= p)


# ================================================================ effect sizes, sign-flip, verdicts
def test_effect_sizes_known_values():
    e = S.effect_sizes([1.0, 2.0, 3.0], groups=["a", "a", "b"])
    assert e["mean_diff"] == pytest.approx(2.0)
    assert e["sd_diff"] == pytest.approx(1.0)
    assert e["d_z"] == pytest.approx(2.0)
    assert e["aoi_mean_diff"] == pytest.approx({"a": 1.5, "b": 3.0})
    assert e["frac_aois_improved"] == 1.0
    low = S.effect_sizes([-0.1, 0.2, -0.3, -0.1], groups=["a", "b", "c", "d"], lower_is_better=True)
    assert low["frac_aois_improved"] == pytest.approx(0.75)


def test_sign_flip_exact():
    assert S.sign_flip_test([1, 2, 3, 4, 5, 6])["p"] == pytest.approx(2 / 64)
    assert S.sign_flip_test([1, 2, 3, 4, 5, 6])["min_attainable_p"] == pytest.approx(2 / 64)
    assert S.sign_flip_test([1, -1, 1, -1])["p"] == pytest.approx(1.0)
    mc = S.sign_flip_test(np.ones(20), n_perm=5000, seed=0)
    assert not mc["exact"] and mc["p"] < 0.001


def _aoi_scenes(per_aoi, n_per=4, noise=0.01, seed=0):
    rng = np.random.default_rng(seed)
    d, g = [], []
    for k, v in enumerate(per_aoi):
        d += list(v + rng.normal(0, noise, n_per))
        g += [f"aoi{k}"] * n_per
    return np.array(d), g


def test_verdict_real_noise_negligible():
    d, g = _aoi_scenes([0.5, 0.4, 0.6, 0.45, 0.55, 0.5])
    real = S.compare_metric(d, np.zeros_like(d), g, "big consistent", "psnr", n_boot=NB)
    d2, g2 = _aoi_scenes([0.02, 0.03, 0.025, 0.02, 0.03, 0.02], noise=0.001)
    tiny = S.compare_metric(d2, np.zeros_like(d2), g2, "tiny consistent", "psnr", n_boot=NB)
    d3, g3 = _aoi_scenes([0.5, -0.4, 0.3, -0.6, 0.1, -0.2], noise=0.3)
    noisy = S.compare_metric(d3, np.zeros_like(d3), g3, "mixed", "psnr", n_boot=NB)
    S.family_verdicts([real, tiny, noisy])
    assert real["verdict"] == "real"
    assert tiny["verdict"] == "negligible"
    assert noisy["verdict"] == "noise"
    assert real["family_size"] == 3
    assert real["p_aoi_adj"] == pytest.approx(min(1.0, 3 * real["aoi"]["p"]), rel=1e-6) or real["p_aoi_adj"] >= real["aoi"]["p"]


def test_verdict_single_aoi_effect_is_not_real():
    # one AOI (think Dubai) carries a large effect, the other five are ~0
    d, g = _aoi_scenes([3.0, 0.0, 0.0, 0.0, 0.0, 0.0], noise=0.05)
    r = S.compare_metric(d, np.zeros_like(d), g, "one aoi", "psnr", n_boot=NB)
    S.family_verdicts([r])
    assert r["verdict"] in ("suggestive", "noise")


def test_verdict_lower_is_better_direction():
    d, g = _aoi_scenes([-0.01, -0.012, -0.009, -0.011, -0.01, -0.013], noise=0.0005)
    r = S.compare_metric(d, np.zeros_like(d), g, "rmse drop", "rmse", n_boot=NB)
    S.family_verdicts([r])
    assert r["verdict"] == "real"
    assert "A better" in r["verdict_reasons"]
    assert r["effect"]["frac_aois_improved"] == 1.0


def test_per_class_claim_needs_three_aois_with_the_class():
    cms_a, cms_b, groups = [], [], []
    for k in range(6):
        lab = np.array([300, 300, 300, 0, 300])
        if k == 0:
            lab[3] = 5000  # Bare Land only in one AOI
        a = np.diag(lab).astype(float)
        b = a.copy()
        b[3, 3] *= 0.5
        b[3, 4] += a[3, 3] * 0.5
        cms_a.append(a), cms_b.append(b), groups.append(f"aoi{k}")
    r = S.compare_cm(np.array(cms_a), np.array(cms_b), groups, "bare", "Bare Land", n_boot=NB)
    lab, why = S.verdict(r)
    assert lab == "insufficient" and "1 AOI" in why[0]
    S.family_verdicts([r])
    assert r["family_size"] == 0 and r["p_aoi_adj"] is None


def test_rule_text_is_exported():
    assert "REAL" in S.RULE and "Holm" in S.RULE and "MID" in S.RULE


# ================================================================ consistency with saved results in logs/
def _logs(pattern):
    return sorted(glob.glob(os.path.join(LOGS, pattern)))


def _test_aois():
    with open(os.path.join(ROOT, "evaluation", "splits.json")) as f:
        return set(json.load(f)["test"])


@pytest.mark.parametrize("path", _logs("eval_*_val.json") or [None])
def test_eval_files_reproduce_logged_gain_and_bootstrap(path):
    if path is None:
        pytest.skip("no logs/eval_*_val.json yet")
    res = S.load_json(path)
    assert not {s["aoi"] for s in res["scenes"]} & _test_aois(), "a val eval file contains test AOIs"
    for lv in S.eval_levels(res):
        L = res["levels"][lv]
        for m in [m for m in S.FUSION_METRICS if m in L["bootstrap_model_vs_gaussian"]]:
            a, b, g = S.eval_metric_pairs(res, lv, m)
            r = S.bootstrap_mean_diff(a, b, g, n_boot=NB)
            logged = L["bootstrap_model_vs_gaussian"][m]
            assert r["mean_diff"] == pytest.approx(logged["mean_gain"], abs=1e-9)
            assert r["aoi"]["n_aois"] == logged["n_aois"] and r["n"] == logged["n_scenes"]
            span = logged["aoi_ci95"][1] - logged["aoi_ci95"][0]
            # different RNG stream, so equal only up to Monte-Carlo error
            assert r["aoi"]["ci"] == pytest.approx(logged["aoi_ci95"], abs=0.1 * span + 1e-6)
            assert r["scene"]["ci"] == pytest.approx(logged["scene_ci95"], abs=0.1 * span + 1e-6)
        if "downstream_bootstrap_model_vs_gaussian" in L:
            A, g = S.eval_downstream_cms(res, lv, "model")
            B, _ = S.eval_downstream_cms(res, lv, "gaussian_fill")
            r = S.bootstrap_cm_diff(A, B, g, n_boot=NB)
            assert r["mean_diff"] == pytest.approx(L["downstream_bootstrap_model_vs_gaussian"]["gain"], abs=1e-9)
            assert r["a"] == pytest.approx(L["downstream"]["model"]["mIoU"], abs=1e-9)


@pytest.mark.parametrize("path", _logs("landcover_benchmark_*_val.json") or [None])
def test_benchmark_files_reproduce_logged_contrasts(path):
    if path is None:
        pytest.skip("no logs/landcover_benchmark_*_val.json yet")
    res = S.load_json(path)
    raw = S.bench_raw(res)
    assert not {s["aoi"] for s in raw["scenes"]} & _test_aois()
    for lv, L in res["aggregate"].items():
        rows = S.bench_rows(raw, lv)
        assert {S.row_name(k) for k in rows} == set(L["rows"])
        for (ra, rb) in S.default_bench_contrasts(raw, lv):
            A, g = S.bench_cms(raw, lv, rows[ra], "hidden")
            B, _ = S.bench_cms(raw, lv, rows[rb], "hidden")
            r = S.bootstrap_cm_diff(A, B, g, n_boot=NB, per_class=False)
            key = f"{ra[0]} vs {rb[0]} | {ra[1]}"
            assert key in L["contrasts"], key
            c = L["contrasts"][key]
            assert r["mean_diff"] == pytest.approx(c["diff"], abs=1e-9)
            span = c["ci95"][1] - c["ci95"][0]
            assert r["scene"]["ci"] == pytest.approx(c["ci95"], abs=0.15 * span + 1e-6)


def test_analyze_functions_run_on_logs_and_report():
    evals = _logs("eval_*_val.json")
    benches = _logs("landcover_benchmark_*_val.json")
    if not evals and not benches:
        pytest.skip("no result files in logs/")
    if evals:
        recs = S.analyze_eval(S.load_json(evals[0]), n_boot=500)
        assert {r["verdict"] for r in recs} <= {"real", "negligible", "suggestive", "noise", "insufficient"}
        md = S.to_markdown(recs, "t")
        assert "verdict" in md and "Dynamic World" in md
    if benches:
        recs = S.analyze_benchmark(S.load_json(benches[0]), n_boot=300, per_class=True)
        bare = [r for r in recs if r["metric"] == "Bare Land"]
        # val Bare Land is essentially one AOI (Dubai): the rule must refuse to call it
        assert bare and all(r["verdict"] == "insufficient" for r in bare)
        json.dumps(S._jsonable(recs))


def test_cli_writes_json(tmp_path):
    evals = _logs("eval_*_val.json")
    if not evals:
        pytest.skip("no logs/eval_*_val.json yet")
    out = tmp_path / "claims.json"
    S.main([evals[0], "--n-boot", "300", "--json-out", str(out)])
    data = json.loads(out.read_text())
    assert evals[0] in data and data[evals[0]][0]["verdict"]


# ================================================================ Stage B / C / D adapters on hand-built records
AOIS6 = [f"aoi{i}" for i in range(6)]


def _cm(rng, good):
    """5x5 confusion matrix with a `good` share of each class on the diagonal (200 px per class)."""
    off = rng.integers(5, 15, (5, 5)).astype(float)
    np.fill_diagonal(off, 0)
    cm = off / off.sum(1, keepdims=True) * (1 - good) * 200
    np.fill_diagonal(cm, good * 200)
    return np.rint(cm).astype(int).tolist()


def test_classifier_benchmark_adapter_rows_contrasts_and_seed_pooling():
    rng = np.random.default_rng(0)
    keys = [f"{p}|{c}" for p in ("true", "nofill", "gaussian", "fusion:fx_s0", "fusion:fx_s1")
            for c in ("famA_s0", "famA_s1", "famB_s0")]
    good = {"true": 0.9, "nofill": 0.6, "gaussian": 0.5, "fusion:fx_s0": 0.7, "fusion:fx_s1": 0.7}
    scenes = [{"aoi": a, "date": d, "level": "headline_25",
               "hidden": {k: _cm(rng, good[k.split("|")[0]] + (0.1 if k.endswith("famB_s0") else 0)) for k in keys}}
              for a in AOIS6 for d in ("2020", "2021")]
    raw = {"split": "val", "scenes": scenes}
    rows = S.clf_bench_rows(raw, "headline_25")
    assert len(rows[("fusion:fx", "famA")]) == 4 and len(rows[("true", "famB")]) == 1 and len(rows) == 8
    cms, g = S.clf_bench_cms(raw, "headline_25", rows[("nofill", "famA")])
    assert cms.shape == (12, 5, 5) and g[0] == "aoi0"
    assert np.array_equal(cms[0], np.add(scenes[0]["hidden"]["nofill|famA_s0"], scenes[0]["hidden"]["nofill|famA_s1"]))
    recs = S.analyze_classifier_benchmark({"raw": raw}, ref="famA", per_class=True, n_boot=300)
    names = [r["name"] for r in recs if r["claim_family"] == "mIoU"]
    assert names[0] == "famB vs famA @ true" and "nofill vs fusion:fx @ famB" in names
    b = next(r for r in recs if r["name"] == "famB vs famA @ nofill")
    assert b["mean_diff"] > 0.05 and b["verdict"] in {"real", "suggestive"} and b["aoi"]["n_aois"] == 6
    assert sum(r["claim_family"] == "per_class" for r in recs) == 5 * 4  # classes x pipelines, family contrasts only
    assert all("p_aoi_adj" in r for r in recs)


def _loro_summary():
    rng = np.random.default_rng(1)
    regions = {"r1": AOIS6[:2], "r2": AOIS6[2:4], "r3": AOIS6[4:]}
    scenes = []
    for r, aois in regions.items():
        for a in aois:
            for d in ("2020", "2021"):
                scenes.append({"aoi": a, "date": d, "level": "headline_25", "region": r,
                               "model": {"psnr": 22.0 + rng.normal(0.8, 0.2), "ssim": 0.6},
                               "gaussian_fill": {"psnr": 22.0, "ssim": 0.58},
                               "downstream_cm": {m: _cm(rng, q) for m, q in (("model", 0.7), ("gaussian_fill", 0.6),
                                                                              ("cloud_masked_sar_fallback", 0.55),
                                                                              ("true_optical", 0.9))}})
    return {"kind": "fusion", "scenes": scenes}


def test_loro_adapter_clusters_by_region_or_aoi():
    res = _loro_summary()
    rr = S.analyze_loro(res, cluster="region", n_boot=300)
    ra = S.analyze_loro(res, cluster="aoi", n_boot=300)
    assert [r["name"] for r in rr] == [r["name"] for r in ra]
    assert {r["aoi"]["n_aois"] for r in rr} == {3} and {r["aoi"]["n_aois"] for r in ra} == {6}
    assert rr[0]["metric"] == "psnr" and rr[0]["mean_diff"] == pytest.approx(
        np.mean([s["model"]["psnr"] - s["gaussian_fill"]["psnr"] for s in res["scenes"]]))
    assert any(r["name"] == "downstream model vs gaussian_fill [mIoU]" for r in rr)
    clf = {"kind": "classifier", "scenes": [{"aoi": s["aoi"], "date": s["date"], "level": "headline_25", "region": s["region"],
                                             "cm": {"no_fill": s["downstream_cm"]["cloud_masked_sar_fallback"],
                                                    "true_optical": s["downstream_cm"]["true_optical"]}}
                                            for s in res["scenes"]]}
    rc = S.analyze_loro(clf, n_boot=300)
    assert len(rc) == 1 and rc[0]["mean_diff"] < 0  # the cloud costs land-cover agreement
    with pytest.raises(ValueError):
        S.analyze_loro(res, cluster="scene")


def test_stress_adapter_pairs_same_mask_conditions_with_the_baseline():
    rng = np.random.default_rng(2)
    conds = [{"id": "baseline", "mask": ["headline", 0.25, 0]}, {"id": "cloud_rect_50", "mask": ["rect", 0.5, 2]},
             {"id": "sar_noise_3", "mask": ["headline", 0.25, 0]}]
    scenes = []
    for a in AOIS6:
        for d in ("2020", "2021"):
            for c, q, ps in (("baseline", 0.7, 22.0), ("cloud_rect_50", 0.6, 21.0), ("sar_noise_3", 0.62, 21.5)):
                if c == "sar_noise_3" and a == "aoi5" and d == "2021":
                    continue  # a scene missing under one condition drops out of that pair only
                scenes.append({"aoi": a, "date": d, "level": c, "model": {"psnr": ps + rng.normal(0, 0.05)},
                               "downstream_cm": {"cloud_masked_sar_fallback": _cm(rng, q), "model": _cm(rng, q + 0.05)}})
    res = {"conditions": conds, "scenes": scenes}
    assert S.stress_paired_conditions(res) == ["sar_noise_3"]  # cloud conditions hide other pixels: not paired
    recs = S.analyze_stress(res, n_boot=300)
    assert {(r["condition"], r["pipeline"], r["kind"]) for r in recs} == {
        ("sar_noise_3", "cloud_masked_sar_fallback", "cm"), ("sar_noise_3", "model", "cm"), ("sar_noise_3", "model", "scalar")}
    ps = next(r for r in recs if r["kind"] == "scalar")
    assert ps["n"] == 11 and ps["mean_diff"] == pytest.approx(-0.5, abs=0.05)
    assert all(r["mean_diff"] < 0 and r["family_size"] == 3 for r in recs)


def test_uncertainty_adapter_ensemble_vs_single():
    rng = np.random.default_rng(3)
    clf = {"kind": "classifier", "levels": {"clean": {}}, "scenes": [
        {"aoi": a, "date": "2020", "level": "clean", "cm": {"ensemble": _cm(rng, 0.75), "single": _cm(rng, 0.7)}}
        for a in AOIS6]}
    r = S.analyze_uncertainty(clf, n_boot=300)
    assert len(r) == 1 and r[0]["level"] == "clean" and r[0]["mean_diff"] > 0
    fus = {"kind": "fusion", "levels": {"headline_25": {}}, "scenes": [
        {"aoi": a, "date": "2020", "level": "headline_25", "psnr_ensemble_mean": 22.3, "psnr_members": [22.0, 22.2]}
        for a in AOIS6]}
    r = S.analyze_uncertainty(fus, n_boot=300)
    assert r[0]["mean_diff"] == pytest.approx(0.2) and r[0]["kind"] == "scalar"


def test_change_benchmark_adapter_filters_regions_and_never_mutates_the_file():
    def rec(name, region, diff):
        return {"name": name, "metric": "f1_urban_gain", "kind": "cm", "lower_is_better": False, "region": region,
                "type": "urban_gain", "mean_diff": diff, "scene": {"ci": [diff - 0.01, diff + 0.01], "p": 0.001},
                "aoi": {"ci": [diff - 0.02, diff + 0.02], "p": 0.001, "n_aois": 6},
                "effect": {"aoi_diff": dict.fromkeys(AOIS6, diff)}, "sign_flip": {"p": 0.03}}

    blocks = {"headline_25|t2|first_last": {}, "headline_25|t2|all": {"contrasts": [
        rec("nofill vs gaussian | trained:c01 | argmax", "hidden", 0.05),
        rec("nofill vs gaussian | trained:c01 | argmax", "whole", 0.01),
        rec("calibrated vs argmax | gaussian | trained:c01", "whole", 0.015),
        rec("calibrated vs argmax | gaussian | trained:c01", "hidden", 0.2),
        rec("fusion:f vs gaussian | rule | argmax", "hidden", float("nan"))]}}
    res = {"aggregate": {"blocks": blocks}}
    assert S.change_default_block(res) == "headline_25|t2|all"
    recs = S.analyze_change_benchmark(res)
    assert [(r["name"], r["region"]) for r in recs] == [("nofill vs gaussian | trained:c01 | argmax", "hidden"),
                                                         ("calibrated vs argmax | gaussian | trained:c01", "whole")]
    assert [r["verdict"] for r in recs] == ["real", "negligible"]  # 0.015 < the proposed F1 MID of 0.02
    assert [r["mode"] for r in recs] == ["argmax", "calibrated vs argmax"]
    assert "verdict" not in blocks["headline_25|t2|all"]["contrasts"][0]  # the adapter works on copies
    assert S.analyze_change_benchmark(res, mid=0.01)[1]["verdict"] == "real"

    # the report names the change type and region, and keeps every row at the table's 10 columns
    md = S.to_markdown(recs, "t")
    rows = [l for l in md.splitlines() if l.startswith("| nofill") or l.startswith("| calibrated")]
    assert len(rows) == 2 and all(l.count("|") == 11 for l in rows)
    assert "| nofill vs gaussian, trained:c01, argmax, urban_gain (hidden) |" in md
    assert S.claim_label({"name": "a vs b | x", "type": "Water"}) == "a vs b, x"  # non-change records: no suffix


def _clf_bench_file():
    rng = np.random.default_rng(4)
    keys = [f"{p}|{c}" for p in ("true", "nofill") for c in ("famA_s0", "famB_s0")]
    scenes = [{"aoi": a, "date": "2020", "level": "headline_25",
               "hidden": {k: _cm(rng, 0.6 + (0.1 if k.endswith("famB_s0") else 0)) for k in keys}} for a in AOIS6]
    raw = {"split": "val", "calib_split": "select", "levels": ["headline_25"], "clf": ["a.pt", "b.pt"],
           "fusion": [], "scenes": scenes}
    return {"raw": raw, "aggregate": {"headline_25": {"ref": "famA"}}}


def test_result_kind_routes_every_saved_file_type():
    assert S.result_kind(_clf_bench_file()) == "classifier_benchmark"
    assert S.result_kind({"raw": {"split": "val", "scenes": [{"hidden": {}}]}, "aggregate": {}}) == "benchmark"
    assert S.result_kind({"raw": {}, "aggregate": {"blocks": {}, "ap": {}}}) == "change_benchmark"
    assert S.result_kind({"kind": "fusion", "regions_found": ["r1"], "per_region": {}, "scenes": []}) == "loro"
    assert S.result_kind({"kind": "classifier", "members": ["a.pt"], "scenes": []}) == "uncertainty"
    assert S.result_kind({"name": "x", "fusion_ckpt": "f.pt", "clf_ckpt": None, "scenes": []}) == "stress"
    assert S.result_kind({"scenes": [{"aoi": "a", "model": {}}]}) == "eval"
    for path in _logs("eval_*_val.json")[:2]:
        assert S.result_kind(S.load_json(path)) == "eval"
    for path in _logs("landcover_benchmark_*_val.json")[:2]:
        assert S.result_kind(S.load_json(path)) == "benchmark"


def test_cli_sends_classifier_benchmark_files_to_their_adapter(tmp_path):
    src, out = tmp_path / "classifier_benchmark_x_val.json", tmp_path / "claims.json"
    src.write_text(json.dumps(_clf_bench_file()))
    S.main([str(src), "--n-boot", "300", "--json-out", str(out)])
    recs = json.loads(out.read_text())[str(src)]
    assert recs and recs[0]["name"] == "famB vs famA @ true" and recs[0]["claim_family"] == "mIoU"


def _eval_file(with_composite):
    rng = np.random.default_rng(3)
    scenes = []
    for a in AOIS6:
        for d in ("2020", "2021"):
            m = {"psnr": 21.0 + rng.normal(0.3, 0.05), "ssim": 0.50 + rng.normal(0.012, 0.001)}
            g = {"psnr": 21.0, "ssim": 0.50}
            if with_composite:
                m["ssim_composite"], g["ssim_composite"] = 0.48 + rng.normal(0.006, 0.001), 0.48
            scenes.append({"aoi": a, "date": d, "level": "headline_25", "model": m, "gaussian_fill": g})
    return {"scenes": scenes}


def test_analyze_eval_claims_composite_ssim_only_when_the_file_has_it():
    new = S.analyze_eval(_eval_file(True), downstream=False, n_boot=300)
    old = S.analyze_eval(_eval_file(False), downstream=False, n_boot=300)
    assert [r["metric"] for r in new] == ["psnr", "ssim", "ssim_composite"]
    assert [r["metric"] for r in old] == ["psnr", "ssim"]  # old files: exactly the claims they always gave
    comp = new[2]
    assert comp["mean_diff"] == pytest.approx(0.006, abs=0.002)
    assert S.DEFAULT_MID["ssim_composite"] == S.DEFAULT_MID["ssim"]


def test_vs_cli_compares_composite_ssim_when_both_files_have_it(tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text(json.dumps(_eval_file(True)))
    b.write_text(json.dumps(_eval_file(True)))
    out = tmp_path / "o.json"
    S.main([str(a), "--vs", str(b), "--n-boot", "200", "--json-out", str(out)])
    names = [r["name"] for r in json.loads(out.read_text())["pair"]]
    assert len(names) == 3 and names[-1].endswith("[ssim_composite]")


def test_drop_aois_removes_scenes_without_mutating_and_refuses_precomputed_files():
    res = _eval_file(True)
    n0 = len(res["scenes"])
    out = S.drop_aois(res, ["aoi0"])
    assert len(res["scenes"]) == n0 and len(out["scenes"]) == n0 - 2  # input untouched; 2 dates per AOI
    assert "aoi0" not in {s["aoi"] for s in out["scenes"]}
    rec = S.analyze_eval(out, downstream=False, n_boot=200)[0]
    assert rec["aoi"]["n_aois"] == 5
    assert S.drop_aois(res, []) is res
    raw = _clf_bench_file()
    kept = S.drop_aois(raw, [raw["raw"]["scenes"][0]["aoi"]])
    assert len(kept["raw"]["scenes"]) < len(raw["raw"]["scenes"])
    with pytest.raises(ValueError):
        S.drop_aois({"raw": {}, "aggregate": {"blocks": {}}}, ["aoi0"])  # change benchmark without raw pairs to rebuild


def test_cli_exclude_aoi_labels_the_table(tmp_path, capsys):
    a = tmp_path / "e.json"
    a.write_text(json.dumps(_eval_file(True)))
    S.main([str(a), "--exclude-aoi", "aoi1", "--n-boot", "200"])
    assert "without aoi1" in capsys.readouterr().out


def test_drop_aois_on_stress_and_uncertainty_files_recomputes_their_claims():
    rng = np.random.default_rng(5)
    conds = [{"id": "baseline", "mask": ["headline", 0.25, 0]}, {"id": "sar_noise_3", "mask": ["headline", 0.25, 0]}]
    stress = {"clf_ckpt": "c.pt", "conditions": conds, "scenes": [
        {"aoi": a, "date": "2020", "level": c, "model": {"psnr": 22.0 - (0.5 if c != "baseline" else 0)},
         "downstream_cm": {"cloud_masked_sar_fallback": _cm(rng, 0.7), "model": _cm(rng, 0.7)}}
        for a in AOIS6 for c in ("baseline", "sar_noise_3")]}
    unc = {"kind": "classifier", "members": ["a", "b"], "levels": {"clean": {}}, "scenes": [
        {"aoi": a, "date": "2020", "level": "clean", "cm": {"ensemble": _cm(rng, 0.75), "single": _cm(rng, 0.7)}}
        for a in AOIS6]}
    for res, analyze in ((stress, S.analyze_stress), (unc, S.analyze_uncertainty)):
        n0 = len(res["scenes"])
        out = S.drop_aois(res, ["aoi0"])
        assert len(res["scenes"]) == n0 and "aoi0" not in {s["aoi"] for s in out["scenes"]}
        assert {r["aoi"]["n_aois"] for r in analyze(out, n_boot=200)} == {5}


def test_cli_cluster_flag_sets_the_loro_bootstrap_unit(tmp_path):
    a = tmp_path / "loro.json"
    a.write_text(json.dumps(dict(_loro_summary(), regions_found=["r0", "r1", "r2"], per_region={})))
    for cl, n in (("region", 3), ("aoi", 6)):
        out = tmp_path / f"o_{cl}.json"
        S.main([str(a), "--cluster", cl, "--n-boot", "200", "--json-out", str(out)])
        recs = json.loads(out.read_text())[str(a)]
        assert {r["cluster"] for r in recs} == {cl} and {r["aoi"]["n_aois"] for r in recs} == {n}


def _with_cms(res, boost, clf="c.pt"):
    """Adds per-scene 5x5 downstream confusion matrices: the model fill gets `boost` more correct pixels per class."""
    out = {"downstream_clf": clf, "scenes": []}
    for s in res["scenes"]:
        cm = np.full((5, 5), 4.0) + np.eye(5) * 40.0
        out["scenes"].append({**s, "downstream_cm": {"model": (cm + np.eye(5) * boost).tolist(), "gaussian_fill": cm.tolist()}})
    return out


def test_vs_downstream_is_its_own_family_and_needs_the_same_classifier(tmp_path):
    a, b, c = tmp_path / "a.json", tmp_path / "b.json", tmp_path / "c.json"
    a.write_text(json.dumps(_with_cms(_eval_file(True), 6.0)))
    b.write_text(json.dumps(_with_cms(_eval_file(True), 0.0)))
    c.write_text(json.dumps(_with_cms(_eval_file(True), 0.0, clf="other.pt")))
    out, plain = tmp_path / "o.json", tmp_path / "p.json"
    S.main([str(a), "--vs", str(b), "--n-boot", "200", "--json-out", str(plain)])
    S.main([str(a), "--vs", str(b), "--downstream", "--per-class", "--n-boot", "200", "--json-out", str(out)])
    got, ref = json.loads(out.read_text()), json.loads(plain.read_text())
    assert set(ref) == {"pair"} and got["pair"] == ref["pair"]  # reconstruction claims unchanged by the flag
    ds = got["downstream"]
    assert [r["name"].split("[")[-1] for r in ds] == ["mIoU]"] + [f"IoU {k}]" for k in S.CLASS_NAMES]
    assert ds[0]["kind"] == "cm" and ds[0]["mean_diff"] > 0 and ds[0]["verdict"] == "real"
    with pytest.raises(SystemExit):
        S.main([str(a), "--vs", str(c), "--downstream", "--n-boot", "200"])
