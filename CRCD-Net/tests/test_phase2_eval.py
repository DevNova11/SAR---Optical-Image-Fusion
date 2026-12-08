"""Tests for the Phase 1/2 evaluation and training helpers (protocol, bootstrap, classifier options)."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fusion.eval_fusion import bootstrap_gain, confusion, miou  # noqa: E402
from fusion.protocol import load_selection, p2_splits  # noqa: E402
from fusion.train_fusion import load_splits  # noqa: E402
from semantics.train_classifier import (  # noqa: E402
    IN_CH, TEMPORAL_CH, class_weights, make_inputs, normalize_temporal, raw_temporal_features, temporal_stats,
)


# ---------------------------------------------------------------- protocol
def test_p2_selection_is_carved_from_train_and_never_touches_val_or_test():
    splits = load_splits()
    sp = p2_splits(splits)
    sel = load_selection()
    assert set(sel) <= set(splits["train"])
    assert not set(sp["train"]) & set(sel)
    assert set(sp["train"]) | set(sel) == set(splits["train"])
    assert sp["val"] == splits["val"]
    assert "test" not in sp
    for aois in sp.values():
        assert not set(aois) & set(splits["test"])


# ---------------------------------------------------------------- bootstrap / metrics
def test_bootstrap_detects_a_clear_gain_and_not_a_null_one():
    rng = np.random.default_rng(0)
    groups = [f"a{i // 4}" for i in range(24)]
    pos = bootstrap_gain(0.4 + rng.normal(0, 0.1, 24), groups, n=2000)
    assert pos["scene_ci95"][0] > 0 and pos["aoi_ci95"][0] > 0
    null = bootstrap_gain(rng.normal(0, 0.5, 24), groups, n=2000)
    assert null["scene_ci95"][0] < 0 < null["scene_ci95"][1]


def test_aoi_cluster_ci_is_wider_than_scene_ci_when_scenes_are_correlated():
    # 6 AOIs, each with its own offset shared by its 4 scenes -> scene-level resampling is overconfident
    offsets = np.repeat(np.array([0.8, -0.4, 0.6, -0.2, 0.5, 0.1]), 4)
    groups = [f"a{i // 4}" for i in range(24)]
    r = bootstrap_gain(offsets + np.random.default_rng(1).normal(0, 0.02, 24), groups, n=4000)
    w_scene = r["scene_ci95"][1] - r["scene_ci95"][0]
    w_aoi = r["aoi_ci95"][1] - r["aoi_ci95"][0]
    assert w_aoi > w_scene


def test_miou_and_confusion_ignore_label_255_and_mask():
    lab = np.array([[0, 1], [2, 255]], np.uint8)
    pred = np.array([[0, 1], [3, 4]], np.int32)
    cm = confusion(pred, lab, np.ones((2, 2), bool))
    assert cm.sum() == 3 and cm[2, 3] == 1
    m, iou = miou(cm)
    assert iou[0] == 1.0 and iou[1] == 1.0 and iou[2] == 0.0 and np.isclose(m, 2 / 3)


# ---------------------------------------------------------------- classifier options
def _store(n_dates=3, h=6, w=5, seed=0):
    rng = np.random.default_rng(seed)
    st = {}
    for d in range(n_dates):
        s1 = rng.normal(-12, 2, (h, w, 2)).astype(np.float32)
        s2 = rng.uniform(0.02, 0.4, (h, w, 4)).astype(np.float32)
        valid = np.ones((h, w), bool)
        valid[0, 0] = False
        st[("aoi", f"2020-0{d + 1}-01")] = (s1, s2, valid)
    return st


def test_temporal_features_are_leave_current_date_out():
    st = _store()
    f = raw_temporal_features(st)
    keys = sorted(st)
    s2 = [st[k][1] for k in keys]
    nd = [(x[..., 3] - x[..., 2]) / (x[..., 3] + x[..., 2]) for x in s2]
    expected_mean_0 = (nd[1] + nd[2]) / 2  # date 0 sees only dates 1 and 2
    assert np.allclose(f[keys[0]][1:, :, 0], expected_mean_0[1:, :], atol=1e-5)
    assert f[keys[0]].shape == (6, 5, TEMPORAL_CH)


def test_normalized_temporal_has_no_nans_and_inputs_have_expected_channels():
    st = _store()
    raw = raw_temporal_features(st)
    norm = temporal_stats(raw)
    t = normalize_temporal(raw, norm)
    k = sorted(st)[0]
    assert np.isfinite(t[k]).all()
    s1, s2, valid = st[k]
    x = make_inputs(s1, s2, valid, t[k])
    assert x.shape == (IN_CH + TEMPORAL_CH, 6, 5)
    assert make_inputs(s1, s2, valid).shape == (IN_CH, 6, 5)


@pytest.mark.parametrize("mode", ["invsqrt", "inv", "none"])
def test_class_weight_modes(mode):
    lab = np.zeros((10, 10), np.uint8)
    lab[:2] = 1  # class 1 rare
    store = {("a", "d"): (None, None, None, lab)}
    w, freq = class_weights(store, mode)
    assert np.isclose(freq.sum(), 1.0)
    if mode == "none":
        assert np.allclose(w[freq > 0], w[freq > 0][0])
    else:
        assert w[1] > w[0]


def test_focal_loss_downweights_easy_pixels():
    torch = pytest.importorskip("torch")
    from semantics.train_classifier import seg_loss

    y = torch.zeros(1, 4, 4, dtype=torch.long)
    easy = torch.zeros(1, 5, 4, 4)
    easy[:, 0] = 6.0
    wt = torch.ones(5)
    assert float(seg_loss(easy, y, wt, "focal")) < float(seg_loss(easy, y, wt, "ce"))
    y[0, 0, 0] = 255
    assert torch.isfinite(seg_loss(easy, y, wt, "focal"))
