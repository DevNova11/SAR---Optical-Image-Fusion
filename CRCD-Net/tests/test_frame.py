"""The empty frame around the exports (utils/frame.py) and the check of what it does to the scores
(evaluation/frame_check.py). Synthetic arrays, no data/ scene, no model.

    python -I -m pytest -q tests/test_frame.py
"""
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from utils.frame import empty_frame  # noqa: E402

H = W = 40


def _scene(frame=2, seed=0):
    rng = np.random.default_rng(seed)
    s1 = rng.uniform(-20, -5, (H, W, 2)).astype(np.float32)
    s2 = rng.uniform(0.05, 0.3, (H, W, 4)).astype(np.float32)
    edge = np.ones((H, W), bool)
    edge[frame:H - frame, frame:W - frame] = False
    s1[edge], s2[edge] = 0.0, 0.0
    return s1, s2, np.ones((H, W), bool), edge


def test_the_frame_is_found_and_dark_ground_inside_is_not():
    s1, s2, valid, edge = _scene()
    s1[20:22, 20:22], s2[20:22, 20:22] = 0.0, 0.0  # zeros in the middle: not connected to the edge
    s2[10:14, 10:14] = 0.0  # dark water: the radar still sees it
    assert (empty_frame(s1, s2, valid) == edge).all()


def test_a_frame_behind_nodata_counts_and_nodata_itself_does_not():
    s1, s2, valid, _ = _scene(frame=0)
    valid[:, :3] = False
    s1[:, :3], s2[:, :3] = -9999.0, -9999.0
    s1[:, 3:5], s2[:, 3:5] = 0.0, 0.0
    f = empty_frame(s1, s2, valid)
    assert f[:, 3:5].all() and f.sum() == 2 * H


def test_no_frame():
    s1, s2, valid, _ = _scene(frame=0)
    assert not empty_frame(s1, s2, valid).any()


def test_the_apps_leave_the_frame_out_of_the_ground():
    """Every page of both apps takes its valid pixels from here (scores, fills, maps and pictures)."""
    from dashboard import methods as MT

    s1, s2, _, edge = _scene()
    s1[5, 5], s2[6, 6, 1] = MT.NODATA, np.nan  # missing in one sensor is still missing
    v = MT.valid_mask(s1, s2)
    assert not v[edge].any() and not v[5, 5] and not v[6, 6] and v.sum() == (~edge).sum() - 2


def test_scoring_with_and_without_the_frame():
    pytest.importorskip("scipy")
    from evaluation import frame_check as FC

    s1, s2, valid, edge = _scene()
    s2 = s2 * 0 + np.where(edge[..., None], 0.0, 0.1).astype(np.float32)
    hide = np.zeros((H, W), bool)
    hide[:20, :20] = True
    seen = []

    def fill(a, b, v, h):  # right about the ground, and it never learned about the frame
        seen.append(int(v.sum()))
        return np.full_like(b, 0.11)

    r = FC.scene_rows(fill, s1, s2, valid, hide)
    assert r["not_scored"]["model"]["rmse"] == pytest.approx(0.01, abs=1e-6)  # the ground alone
    assert r["as_scored"]["model"]["rmse"] > 0.02  # the frame counted as ground costs it
    assert seen == [H * W, int((~edge).sum())]  # as_scored sees the frame, no_data does not
    n = int((hide & edge).sum())
    assert r["frame_share_hidden"] == pytest.approx(n / hide.sum()) and r["frame_share_valid"] == pytest.approx(edge.mean())


def test_the_summary_uses_the_site_level_interval():
    from evaluation import frame_check as FC

    rows = [{"aoi": f"a{i // 4}", "level": "headline_25", "as_scored": {"model": {"psnr": 21.0 + i / 100},
                                                                        "gaussian_fill": {"psnr": 20.5}}} for i in range(24)]
    s = FC.summary(rows, "headline_25", "as_scored")
    assert s["gain"] == pytest.approx(0.615) and s["aoi_ci95"][0] > 0.5 and s["verdict"] == "real" and s["n_scenes"] == 24


def test_the_test_split_is_not_offered():
    from evaluation import frame_check as FC

    with pytest.raises(SystemExit):
        FC.main(["--split", "test", "--out", "x.json"])
