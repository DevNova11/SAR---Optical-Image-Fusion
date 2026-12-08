"""Tests for Stage D (robustness): LORO folds, stress transforms, ensemble-uncertainty metrics, fold/stress/uncertainty
runners on tiny synthetic scenes, the split guards and the job plan. No real data is loaded except the fold JSONs;
evaluation/*.py are loaded by path so evaluation/__init__ (the provenance stack) is not imported.

    python -I -m pytest -q tests/test_stage_d.py
"""
import hashlib
import importlib.util
import json
import math
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _load(stem):
    name = f"_crcd_eval_{stem}"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "evaluation", f"{stem}.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


C = _load("stage_d_common")
L = _load("loro")
S = _load("stress_test")
U = _load("uncertainty")
from program import stage_d as SD  # noqa: E402

SPLITS = L.official_splits()
TEST = set(SPLITS["test"])
CV = set(SPLITS["train"]) | set(SPLITS["val"])
META = L.load_meta()
NODATA = -9999.0


def _md5(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


# ================================================================ folds
def test_regions_partition_the_31_train_val_aois_and_never_include_test():
    allr = [a for aois in L.REGIONS.values() for a in aois]
    assert len(CV) == 31 and len(allr) == 31 and set(allr) == CV
    assert len(allr) == len(set(allr))
    assert not set(allr) & TEST
    assert 5 <= len(L.REGIONS) <= 7
    assert all(3 <= len(v) <= 7 for v in L.REGIONS.values())
    assert set(META) == CV  # metadata was computed for train+val only


def test_written_fold_files_partition_and_never_contain_test_aois():
    from fusion.protocol import load_fold_splits, p2_splits

    held_union = []
    fresh = L.build_folds(META)
    for r, aois in L.REGIONS.items():
        fp, sp = L.fold_paths(r)
        raw = json.load(open(fp))
        sel = json.load(open(sp))
        assert not raw.get("test")
        fold = load_fold_splits(fp)  # the trainers' loader: refuses any test AOI
        assert sorted(fold["val"]) == sorted(aois)
        assert not set(fold["train"]) & set(fold["val"])
        assert set(fold["train"]) | set(fold["val"]) == CV
        assert not (set(fold["train"]) | set(fold["val"]) | set(sel["selection"])) & TEST
        held_union += fold["val"]
        # on-disk files are what build_folds produces now (not stale)
        assert raw["train"] == fresh[r]["fold"]["train"] and sel["selection"] == fresh[r]["select"]["selection"]
        # what train_flex.py / train_classifier.py do with --splits F --select-file S
        sp2 = p2_splits(fold, sp)
        assert len(sp2["select"]) == 4 and not set(sp2["select"]) & set(aois)
        assert set(sp2["train"]) | set(sp2["select"]) == set(fold["train"])
        assert not set(sp2["train"]) & set(sp2["select"])
    assert sorted(held_union) == sorted(CV) and len(held_union) == len(set(held_union))


def test_selection_keeps_the_p2_slice_and_substitutes_by_closest_class_mix():
    base = json.load(open(os.path.join(ROOT, "evaluation", "fusion_selection.json")))["selection"]
    for r, aois in L.REGIONS.items():
        sel = json.load(open(L.fold_paths(r)[1]))
        kept = [a for a in base if a not in aois]
        assert all(a in sel["selection"] for a in kept)
        assert set(sel["substituted"]) == {a for a in base if a in aois}
        assert not set(sel["selection"]) & L.PROTECTED - set(base)
        train = [a for a in sorted(CV) if a not in aois]
        for old, s in sel["substituted"].items():
            pool = [c for c in train if c not in base and c not in L.PROTECTED]
            best = min(L.l1(META[old]["class_mix"], META[c]["class_mix"]) for c in pool)
            assert math.isclose(L.l1(META[old]["class_mix"], META[s["by"]]["class_mix"]), best, abs_tol=1e-9)
    # regions without a base-selection AOI keep the slice exactly
    assert json.load(open(L.fold_paths("tn_coast")[1]))["selection"] == base


def test_spatially_near_aois_share_a_region_and_mixing_them_is_refused():
    near = L.check_spatial(META)
    assert ("custom_11p0100_76p9505", "custom_11p0104_76p9499") in near  # the same Coimbatore scene
    assert ("custom_25p2900_55p3400", "dubai_islands_v2") in near       # train/val overlap in splits.json v2
    bad = {k: list(v) for k, v in L.REGIONS.items()}
    bad["gulf"].remove("dubai_islands_v2")
    bad["tn_coast"].append("dubai_islands_v2")
    with pytest.raises(ValueError, match="spatial leakage"):
        L.check_spatial(META, bad)


def test_check_partition_refuses_test_aois_missing_or_duplicated_aois():
    t = sorted(TEST)[0]
    with pytest.raises(ValueError, match="test AOIs"):
        L.check_partition({**L.REGIONS, "x": [t]})
    with pytest.raises(ValueError):
        L.check_partition({k: v[1:] if k == "gulf" else v for k, v in L.REGIONS.items()})
    with pytest.raises(ValueError, match="more than one region"):
        L.check_partition({**L.REGIONS, "dup": ["thar_dunes"]})


def test_load_fold_refuses_a_fold_file_with_a_test_aoi(tmp_path):
    fp, sp = L.fold_paths("tn_coast")
    raw = json.load(open(fp))
    raw["train"] = raw["train"] + [sorted(TEST)[0]]
    json.dump(raw, open(tmp_path / "loro_tn_coast.json", "w"))
    with pytest.raises(ValueError):
        L.load_fold("tn_coast", str(tmp_path))


def test_name_coords_and_bbox_near():
    assert L.name_coords("custom_25p1181_55p1333") == (25.1181, 55.1333)
    assert L.name_coords("thar_dunes") is None
    b = [70.0, 26.0, 70.04, 26.04]
    assert L.bbox_near(b, [70.1, 26.0, 70.14, 26.04], km=10)       # ~6 km apart
    assert not L.bbox_near(b, [70.3, 26.0, 70.34, 26.04], km=10)   # ~26 km apart


# ================================================================ stress transforms
@pytest.mark.parametrize("frac", [0.1, 0.3, 0.5, 0.7, 0.9])
def test_blob_mask_hides_exactly_frac_deterministically_in_blobs(frac):
    m = S.blob_mask((64, 80), frac, seed=5)
    assert m.sum() == round(frac * 64 * 80)
    assert np.array_equal(m, S.blob_mask((64, 80), frac, seed=5))
    assert not np.array_equal(m, S.blob_mask((64, 80), frac, seed=6))
    if frac == 0.5:  # spatially coherent: most hidden pixels have a hidden right neighbour (random would be ~0.5)
        assert (m[:, :-1] & m[:, 1:]).sum() / m[:, :-1].sum() > 0.85


@pytest.mark.parametrize("frac", [0.1, 0.5, 0.9])
def test_rect_mask_covers_at_least_frac_and_is_deterministic(frac):
    m = S.rect_mask((64, 64), frac, seed=3)
    assert m.mean() >= frac - 1e-9
    assert np.array_equal(m, S.rect_mask((64, 64), frac, seed=3))


def test_sar_noise_has_the_requested_db_std_and_leaves_nodata_alone():
    rng = np.random.default_rng(0)
    s1 = rng.normal(-14, 2, (120, 120, 2)).astype(np.float32)
    s1[:10, :10] = NODATA
    for sigma in S.SAR_SIGMAS:
        out = S.add_sar_noise(s1, sigma, seed=1)
        v = S.s1_valid(s1)
        d = (out - s1)[v]
        assert abs(d.std() - sigma) / sigma < 0.03 and abs(d.mean()) < 0.05
        assert np.all(out[:10, :10] == NODATA)
        assert np.array_equal(out, S.add_sar_noise(s1, sigma, seed=1))
    assert np.array_equal(S.add_sar_noise(s1, 0.0, seed=1), s1)


def _store(dates=("2018-02-01", "2019-06-15", "2021-01-10"), aoi="synth_a", h=48, w=48, seed=0):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w] / max(h, w)
    base2 = np.stack([0.05 + 0.05 * yy, 0.07 + 0.05 * xx, 0.09 + 0.1 * yy * xx, 0.2 + 0.15 * np.sin(3 * xx)], -1)
    base1 = np.stack([-12 + 3 * yy, -19 + 2 * xx], -1)
    out = {}
    for k, d in enumerate(dates):
        s2 = (base2 + rng.normal(0, 0.01, base2.shape)).astype(np.float32)
        s1 = (base1 + rng.normal(0, 1.0, base1.shape) + 0.5 * k).astype(np.float32)
        valid = np.ones((h, w), bool)
        s1[:3, :3] = NODATA
        s2[:3, :3] = NODATA
        valid[:3, :3] = False
        out[(aoi, d)] = (s1, s2, valid)
    return out


def _labels(store, seed=0):
    rng = np.random.default_rng(seed)
    out = {}
    for key, (_, _, valid) in store.items():
        lab = rng.integers(0, 5, valid.shape).astype(np.uint8)
        lab[rng.random(valid.shape) < 0.1] = 255
        lab[~valid] = 255
        out[key] = lab
    return out


def test_shifted_sar_uses_the_rank_th_nearest_other_date_and_both_validities():
    st = _store(dates=("2018-02-01", "2018-05-01", "2019-02-01", "2022-02-01"))
    key = ("synth_a", "2018-05-01")
    other = ("synth_a", "2019-02-01")
    st[other][0][10, 10] = NODATA  # SAR missing at one pixel on the other date
    ranked = S.ranked_others(st)
    assert [k[1] for k in ranked[key]] == ["2018-02-01", "2019-02-01", "2022-02-01"]
    s1o, v, o = S.shifted_sar(st, key, 2, ranked)
    assert o == other and np.array_equal(s1o, st[other][0])
    assert not v[10, 10] and not v[0, 0] and v.sum() == st[key][2].sum() - 1
    assert S.shifted_sar(st, key, 4, ranked) is None


def test_far_neighbours_are_farther_in_time_than_the_default_context():
    from semantics.train_classifier import date_neighbours

    st = _store(dates=("2018-02-01", "2018-05-01", "2019-02-01", "2022-02-01", "2024-02-01"))
    near, far = date_neighbours(sorted(st), 2), S.far_neighbours(sorted(st), 2)
    for key in st:
        assert len(far[key]) == 2 and key not in far[key]
        assert S.mean_abs_days(key, far[key]) >= S.mean_abs_days(key, near[key])
    key = ("synth_a", "2018-05-01")
    assert [k[1] for k in far[key]] == ["2024-02-01", "2022-02-01"]


def test_condition_sets_depend_on_the_classifier_kind():
    single = {c["id"] for c in S.build_conditions(multi_date="")}
    stack = {c["id"] for c in S.build_conditions(multi_date="stack")}
    temporal = {c["id"] for c in S.build_conditions(multi_date="temporal")}
    assert {"baseline", "cloud_rect_10", "cloud_blob_90", "sar_noise_0.5", "sar_noise_3", "sar_missing_current",
            "sar_shift_r1", "sar_shift_r3"} <= single
    assert not single & {"sar_missing_context", "sar_missing_all", "ctx_far"}
    assert {"sar_missing_context", "sar_missing_all", "ctx_far"} <= stack
    assert {"sar_missing_context", "sar_missing_all"} <= temporal and "ctx_far" not in temporal
    ids = [c["id"] for c in S.build_conditions(multi_date="stack")]
    assert len(ids) == len(set(ids))
    assert [c["frac"] for c in S.build_conditions(["cloud"]) if c.get("shape") == "blob"] == S.CLOUD_FRACS


def test_temporal_context_without_sar_only_resets_the_sar_channels():
    from fusion.train_fusion import compute_norm_stats
    from semantics.train_classifier import raw_temporal_features, temporal_stats

    st = _store()
    norm = compute_norm_stats(st)
    norm.update(temporal_stats(raw_temporal_features(st)))
    v = S.context_variants(st, norm, {"temporal": True})
    for key in st:
        a, b = v["normal"][key], v["no_sar"][key]
        assert np.array_equal(a[..., :2], b[..., :2]) and np.all(b[..., 2:4] == 0)


# ================================================================ uncertainty metrics
def test_auroc_matches_pairwise_definition_and_edge_cases():
    rng = np.random.default_rng(0)
    for _ in range(5):
        s = rng.integers(0, 6, 40).astype(float)  # many ties
        y = rng.random(40) < 0.4
        pos, neg = s[y], s[~y]
        brute = np.mean([(p > q) + 0.5 * (p == q) for p in pos for q in neg])
        assert math.isclose(U.auroc(s, y), brute, abs_tol=1e-12)
    assert U.auroc([1, 2, 3, 4], [0, 0, 1, 1]) == 1.0
    assert U.auroc([4, 3, 2, 1], [0, 0, 1, 1]) == 0.0
    assert U.auroc([1, 1, 1, 1], [0, 1, 0, 1]) == 0.5
    assert math.isnan(U.auroc([1, 2], [1, 1]))


def test_spearman_matches_scipy_and_is_rank_invariant():
    from scipy.stats import spearmanr

    rng = np.random.default_rng(1)
    x, y = rng.random(200), rng.random(200)
    assert math.isclose(U.spearman(x, y), spearmanr(x, y).statistic, abs_tol=1e-12)
    assert math.isclose(U.spearman(x, np.exp(3 * x)), 1.0, abs_tol=1e-12)
    assert math.isclose(U.spearman(x, -x), -1.0, abs_tol=1e-12)
    assert math.isnan(U.spearman(np.ones(10), x[:10]))


def test_risk_coverage_on_a_hand_worked_example():
    good = U.risk_coverage([0.1, 0.2, 0.3, 0.4], [0, 0, 1, 1], coverage=[0.25, 0.5, 0.75, 1.0])
    assert good["risk"] == [0.0, 0.0, pytest.approx(1 / 3), 0.5]
    assert good["aurc"] == pytest.approx((0 + 0 + 1 / 3 + 0.5) / 4) and good["eaurc"] == pytest.approx(0.0)
    bad = U.risk_coverage([0.4, 0.3, 0.2, 0.1], [0, 0, 1, 1], coverage=[0.25, 1.0])
    assert bad["risk"] == [1.0, 0.5]
    assert bad["aurc"] == pytest.approx((1 + 1 + 2 / 3 + 0.5) / 4)
    assert bad["eaurc"] == pytest.approx(bad["aurc"] - good["aurc"])


def test_entropy_and_mutual_information_on_toy_ensembles():
    p = np.array([[0.7, 0.2, 0.1]])
    same = np.stack([p, p, p])  # (M=3, N=1, K=3)
    assert U.mutual_information(same)[0] == pytest.approx(0.0, abs=1e-9)
    assert U.entropy(np.full(5, 0.2)) == pytest.approx(math.log(5))
    split = np.array([[[1.0, 0.0]], [[0.0, 1.0]]])  # confident members that disagree
    assert U.mutual_information(split)[0] == pytest.approx(math.log(2), abs=1e-6)
    sc = U.classifier_scores(np.stack([np.array([[0.2, 0.7, 0.1]]), np.array([[0.6, 0.3, 0.1]]),
                                       np.array([[0.7, 0.2, 0.1]])]))  # mean [0.5, 0.4, 0.1]
    assert sc["_pred"][0] == 0 and sc["_pred_single"][0] == 1 and sc["mutual_info"][0] > 0
    assert sc["single_one_minus_maxp"][0] == pytest.approx(0.3) and sc["one_minus_maxp"][0] == pytest.approx(0.5)


def test_fusion_pixel_stats_and_flagging_on_toy_heteroscedastic_data():
    rng = np.random.default_rng(2)
    tgt = rng.random((20, 20, 4)).astype(np.float32)
    d = 0.05
    preds = np.stack([tgt - d, tgt + d])
    hm = np.ones((20, 20), bool)
    u, e, mean = U.fusion_pixel_stats(preds, tgt, hm)
    assert np.allclose(u, d, atol=1e-6) and np.allclose(e, 0, atol=1e-6) and np.allclose(mean, tgt, atol=1e-6)
    sigma = rng.uniform(0.01, 0.2, 20_000)  # error spread grows with the uncertainty
    err = np.abs(rng.normal(0, sigma))
    fl = U.flag_scores({"u": sigma, "noise": rng.random(20_000)}, err)
    assert fl["auroc"]["u"] > 0.7 and abs(fl["auroc"]["noise"] - 0.5) < 0.05
    assert fl["spearman"]["u"] > 0.3 and abs(fl["frac_flagged"] - 0.1) < 0.01
    curve = U.binned_curve(sigma, err)
    assert sum(b["n"] for b in curve) == 20_000 and curve[-1]["err_mean"] > 3 * curve[0]["err_mean"]


# ================================================================ runners on tiny synthetic scenes (torch)
NORM = {"s1_mean": [-12.0, -18.5], "s1_std": [2.0, 1.5], "s2_mean": [0.07, 0.09, 0.12, 0.27],
        "s2_std": [0.02, 0.02, 0.03, 0.05]}


def _tiny_fusion(seed=0):
    torch = pytest.importorskip("torch")
    from fusion.flex_model import FlexFusionNet

    torch.manual_seed(seed)
    m = FlexFusionNet(depth=2, base=4, fusion="mid", sar_branch="separate", norm=NORM).eval()
    torch.nn.init.normal_(m.head.weight, std=0.3)  # break the zero init so SAR changes the output
    return m


def _tiny_clf(in_ch=7, seed=0):
    torch = pytest.importorskip("torch")
    from semantics.train_classifier import build_model

    torch.manual_seed(seed)
    return build_model(4, in_ch).eval()


@pytest.fixture(autouse=True)
def _two_threads():
    try:
        import torch

        torch.set_num_threads(2)
    except ImportError:
        pass


def test_classifier_fold_eval_counts_every_labelled_hidden_pixel():
    st = _store()
    lab = _labels(st)
    cfg = {"base": 4, "in_ch": 7, "use_sar": True, "min_prob": 0.5}
    res = L.run_classifier_eval(_tiny_clf(), NORM, cfg, st, lab, levels=["headline_25", "high_60"])
    from fusion.eval_fusion import level_mask

    for i, key in enumerate(sorted(st)):
        rec = next(r for r in res["scenes"] if (r["aoi"], r["date"], r["level"]) == (*key, "high_60"))
        hm = level_mask(st[key][2].shape, i, "high_60") & st[key][2]
        n = int((hm & (lab[key] != 255)).sum())
        assert np.sum(rec["cm"]["no_fill"]) == n == np.sum(rec["cm"]["true_optical"])
        clean = next(r for r in res["scenes"] if (r["aoi"], r["date"], r["level"]) == (*key, "clean"))
        assert np.sum(clean["cm"]["sar_only"]) == int((st[key][2] & (lab[key] != 255)).sum())
    assert set(res["levels"]) == {"clean", "headline_25", "high_60"}
    assert 0 <= res["levels"]["high_60"]["pooled"]["no_fill"]["mIoU"] <= 1
    json.dumps(C.jsonable(res))


def test_fusion_fold_eval_with_downstream_and_the_aggregate(tmp_path):
    st = _store()
    lab = _labels(st)
    cfg = {"base": 4, "in_ch": 7, "use_sar": True}
    res = L.run_fusion_eval(_tiny_fusion(), NORM, st, ["headline_25"], lab, (_tiny_clf(), NORM, cfg, None))
    r0 = res["scenes"][0]
    assert {"model", "gaussian_fill", "mean_fill", "downstream_cm"} <= set(r0)
    assert set(r0["downstream_cm"]) == set(L.FUSION_DOWNSTREAM)
    assert all(np.isfinite(r0[m]["psnr"]) for m in L.FILLS)
    # two fake folds -> aggregate: per-region rows, mean ± std over folds, pooled scenes in eval_fusion format
    vals = {}
    for k, region in enumerate(["gulf", "tn_coast"]):
        st_k = {(f"{region}_aoi", d): v for (_, d), v in _store(seed=k + 1).items()}
        lab_k = _labels(st_k, seed=k)
        rk = L.run_fusion_eval(_tiny_fusion(), NORM, st_k, ["headline_25"], lab_k, (_tiny_clf(), NORM, cfg, None))
        C.write_json(str(tmp_path / f"loro_fus_{region}.json"),
                     {"kind": "fusion", "name": "fus", "region": region, "ckpt": "x", "held_out": [f"{region}_aoi"], **rk})
        vals[region] = rk["levels"]["headline_25"]["gain_model_vs_gaussian"]["psnr"]
    agg = L.aggregate("fus", str(tmp_path), stats_preview=False)
    assert agg["regions_found"] == ["gulf", "tn_coast"] and len(agg["regions_missing"]) == len(L.REGIONS) - 2
    ms = agg["across_folds_mean_std"]["headline_25"]["gain_psnr"]
    assert ms["mean"] == pytest.approx(np.mean(list(vals.values())))
    assert ms["std"] == pytest.approx(np.std(list(vals.values()), ddof=1))
    assert {s["region"] for s in agg["scenes"]} == {"gulf", "tn_coast"} and "downstream" in agg["levels"]["headline_25"]
    assert (tmp_path / "loro_fus_summary.md").read_text(encoding="utf-8").startswith("# LORO fus (fusion)")


def test_stress_runner_single_date_classifier_and_fusion():
    st = _store()
    lab = _labels(st)
    cfg = {"base": 4, "in_ch": 7, "use_sar": True}
    res = S.run_stress(st, lab, (_tiny_fusion(), NORM), (_tiny_clf(), NORM, cfg), log_every=0)
    by = {}
    for r in res["scenes"]:
        by.setdefault(r["level"], {})[(r["aoi"], r["date"])] = r
    assert "sar_shift_r3" not in by and len(by["sar_shift_r2"]) == 3  # 3 dates per AOI -> only 2 other dates
    k0 = sorted(st)[0]
    base = by["baseline"][k0]
    for lv in ("sar_noise_3", "sar_missing_current", "sar_shift_r1"):
        r = by[lv][k0]
        if lv != "sar_shift_r1":  # same mask and valid pixels -> the SAR-free Gaussian fill is unchanged
            assert r["gaussian_fill"] == base["gaussian_fill"]
        assert r["model"]["psnr"] != base["model"]["psnr"]  # the model does see the stressed SAR
        assert set(r["downstream_cm"]) == set(S.PIPELINES)
    assert by["sar_shift_r1"][k0]["sar_date"] != k0[1]
    for lv in ("cloud_blob_10", "cloud_blob_90"):
        assert abs(by[lv][k0]["hidden_frac"] - float(lv[-2:]) / 100) < 0.02
    md = S.to_markdown({"name": "t", "split": "synthetic", "n_scenes": 3, **res})
    assert "cloud_rect_50" in md and "sar_missing_current" in md


def test_stress_runner_stacked_date_classifier_only():
    st = _store(dates=("2018-02-01", "2018-05-01", "2019-02-01", "2022-02-01"))
    lab = _labels(st)
    cfg = {"base": 4, "in_ch": 7 + 7 * 2, "use_sar": True, "stack_dates": 2}
    res = S.run_stress(st, lab, None, (_tiny_clf(7 + 14), NORM, cfg), axes=["sar_missing", "date_shift"], log_every=0)
    lv = res["levels"]
    assert {"sar_missing_context", "sar_missing_all", "ctx_far"} <= set(lv)
    assert lv["ctx_far"]["context_mean_abs_days"] > lv["ctx_far"]["context_mean_abs_days_normal"]
    assert "model" not in lv["baseline"]["landcover"] and "fusion" not in lv["baseline"]
    assert "mIoU_delta_vs_baseline" in lv["sar_missing_context"]


def test_uncertainty_runners_on_tiny_ensembles():
    st = _store()
    lab = _labels(st)
    fu = U.run_fusion_uncertainty([(_tiny_fusion(0), NORM), (_tiny_fusion(1), NORM)], st, ["headline_25"], max_px=500)
    L0 = fu["levels"]["headline_25"]
    assert L0["n_scenes"] == 3 and 0 <= L0["auroc_large_err"]["ensemble_std"] <= 1
    assert set(L0["binned"]) == {"ensemble_std", "dist_to_visible", "gauss_disagreement"}
    assert len(fu["scenes"][0]["psnr_members"]) == 2
    cfg = {"base": 4, "in_ch": 7, "use_sar": True}
    cu = U.run_classifier_uncertainty([(_tiny_clf(seed=s), NORM, cfg, None) for s in range(3)], st, lab, ["headline_25"])
    assert set(cu["levels"]) == {"clean", "headline_25"}
    rec = cu["scenes"][0]
    assert np.sum(rec["cm"]["ensemble"]) == rec["n_px"] and len(rec["cm_members"]) == 3
    rc = cu["levels"]["clean"]["risk_coverage"]["entropy"]
    assert rc["risk"][-1] == pytest.approx(cu["levels"]["clean"]["error_rate"]) and rc["eaurc"] >= -1e-12
    json.dumps(C.jsonable(cu))


# ================================================================ split guards
def test_test_split_is_refused_without_phase5_flag(tmp_path):
    with pytest.raises(SystemExit, match="Phase 5"):
        C.load_split_store("test", data_dir=str(tmp_path / "nowhere"))
    with pytest.raises(SystemExit, match="Phase 5"):
        S.main(["--name", "x", "--clf-ckpt", "missing.pt", "--split", "test"])
    with pytest.raises(SystemExit, match="Phase 5"):
        U.main(["classifier", "--name", "x", "--ckpts", "a.pt", "b.pt", "--split", "test"])
    assert set(C.split_aois("val")) == set(SPLITS["val"])
    with pytest.raises(ValueError):
        C.assert_no_test([sorted(TEST)[0]])


def test_uncertainty_needs_two_existing_members(tmp_path):
    with pytest.raises(SystemExit, match=">= 2"):
        U.resolve_members("fusion", [str(tmp_path / "a.pt")], "no_such_family", "0,1")


# ================================================================ job plan
def test_stage_d_job_spec_is_consistent_and_does_not_touch_the_queue():
    before = _md5(SD.add.__globals__["JOBS"])
    jobs = SD.jobs_spec()
    assert _md5(SD.add.__globals__["JOBS"]) == before  # jobs_spec is pure; plan() is never called here
    ids = [j["id"] for j in jobs]
    assert len(ids) == len(set(ids)) and all(i.startswith("D_") for i in ids)
    regs = list(L.REGIONS)
    for r in regs:
        assert f"D_loro_clf_{r}" in ids and f"D_loro_fus_{r}" in ids and f"D_loro_eval_fus_{r}" in ids
    for j in jobs:
        assert j["cmd"][:3] == ["python", "-I", "-u"] and j["est_hours"] > 0 and 0 < j["max_hours"] <= 6
        assert "test" not in j["cmd"] and "--phase5-confirmed" not in j["cmd"]
        assert j["done"].startswith("logs/stageD/")
        for tok in j["cmd"]:
            if tok.startswith("evaluation/folds/"):
                assert os.path.exists(os.path.join(ROOT, tok))
    flex = next(j for j in jobs if j["id"] == "D_loro_fus_gulf")["cmd"]
    for k, v in [("--depth", "4"), ("--base", "32"), ("--fusion", "mid"), ("--sar-branch", "separate"),
                 ("--loss", "l1_ssim"), ("--iters", "1500"), ("--patch", "128"), ("--seed", "0")]:
        assert flex[flex.index(k) + 1] == v
    # the done file each trainer writes matches the job's done path
    assert next(j for j in jobs if j["id"] == "D_loro_fus_gulf")["done"] == "logs/stageD/train/loro_fus_gulf.done"
    assert next(j for j in jobs if j["id"] == "D_loro_clf_gulf")["done"] == "logs/stageD/train/loro_clf_gulf.json"


def test_stage_d_fusion_args_parameter_and_reserved_flags():
    jobs = SD.jobs_spec(fusion_args="--depth 5 --base 48 --fusion xattn --sar-branch shared --loss l1_ssim_sam --iters 900",
                        fusion_tag="fusx", loro_classifier=False)
    cmd = next(j for j in jobs if j["id"] == "D_loro_fusx_gulf")["cmd"]
    assert cmd[cmd.index("--fusion") + 1] == "xattn" and cmd[cmd.index("--iters") + 1] == "900" and cmd.count("--iters") == 1
    assert "--clf-ckpt" not in next(j for j in jobs if j["id"] == "D_loro_eval_fusx_gulf")["cmd"]
    with pytest.raises(ValueError, match="must not set"):
        SD.fusion_train_args("--depth 4 --splits x.json")
    with pytest.raises(ValueError):
        SD.jobs_spec(stress_splits=("test",))


def test_job_commands_only_use_flags_the_scripts_define():
    import re

    srcs = {p: open(os.path.join(ROOT, p), encoding="utf-8").read() for p in
            ("fusion/train_flex.py", "semantics/train_classifier.py", "evaluation/loro.py", "evaluation/stress_test.py",
             "evaluation/uncertainty.py")}
    for j in SD.jobs_spec():
        script = j["cmd"][3]
        for tok in j["cmd"][4:]:
            if tok.startswith("--"):
                assert re.search(r"add_argument\(\s*\"" + re.escape(tok) + r"\"", srcs[script]), (script, tok)


def test_best_stage_a_args_parses_promote2(tmp_path):
    p = tmp_path / "promote2.json"
    p.write_text(json.dumps({"top3": [["d5_w48_xattn_shared", "l1_ssim_sam", 22.1], ["d3_w32_early", "l1", 21.0]]}))
    assert SD.best_stage_a_args(str(p)) == ["--depth", "5", "--base", "48", "--fusion", "xattn", "--sar-branch", "shared",
                                            "--loss", "l1_ssim_sam"]
    assert SD.best_stage_a_args(str(tmp_path / "missing.json")) is None


def test_stage_a_winner_ranks_rung2_configs_by_mean_selection_psnr_over_seeds(tmp_path):
    def run(name, psnr, ssim, head="plain", seed=0, final=True):
        cfg = {"depth": 5, "base": 64, "fusion": "early", "sar_branch": "separate", "loss": "l1_ssim", "head": head,
               "seed": seed}
        (tmp_path / f"{name}.json").write_text(json.dumps({"name": name, "config": cfg, "final": final,
                                                           "select": {"psnr": psnr, "ssim": ssim}}))

    assert SD.stage_a_winner(str(tmp_path)) is None
    run("r2_d5_w64_early__l1_ssim_s0", 21.10, 0.43)  # best single seed, but a worse mean
    run("r2_d5_w64_early__l1_ssim_s1", 20.80, 0.43, seed=1)
    run("r2_d5_w64_early__l1_ssim__refine_s0", 21.00, 0.43, head="refine")
    run("r2_d5_w64_early__l1_ssim__refine_s1", 21.02, 0.43, head="refine", seed=1)
    run("r2_d5_w64_early__l1_ssim__refine_s2", 25.00, 0.50, head="refine", seed=2, final=False)  # unfinished: ignored
    (tmp_path / "r1_d3_w48_early.json").write_text(json.dumps({"name": "r1_d3_w48_early"}))  # other rungs: ignored
    w = SD.stage_a_winner(str(tmp_path))
    assert w["stem"] == "r2_d5_w64_early__l1_ssim__refine" and w["seeds"] == [0, 1]
    assert abs(w["psnr"] - 21.01) < 1e-9
    assert w["args"] == ["--depth", "5", "--base", "64", "--fusion", "early", "--sar-branch", "separate",
                         "--loss", "l1_ssim", "--head", "refine"]
    assert SD.stage_a_winner(str(tmp_path / "missing")) is None


def test_fusion_ensembles_take_a_family_or_explicit_checkpoints():
    jobs = SD.jobs_spec(fusion_ensembles={"fam": ("p2_crcdnet", "0,1"), "pts": ["a_s0.pt", "a_s1.pt", "a_s2.pt"]},
                        stress=(), loro_classifier=False, loro_fusion=False, clf_families={})
    cmd = {j["id"]: j["cmd"] for j in jobs}
    assert cmd["D_unc_fus_fam"][-4:] == ["--family", "p2_crcdnet", "--seeds", "0,1"]
    assert cmd["D_unc_fus_pts"][-4:] == ["--ckpts", "a_s0.pt", "a_s1.pt", "a_s2.pt"]
