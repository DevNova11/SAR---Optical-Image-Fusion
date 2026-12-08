"""Tests for the dual-encoder U-Net fusion model and its training utilities."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

torch = pytest.importorskip("torch")

from fusion.train_unet import blob_hide_mask, hide_mask, loss_fn  # noqa: E402
from fusion.unet_model import DualEncoderUNet  # noqa: E402

NORM = {"s2_mean": [0.08, 0.1, 0.12, 0.25], "s2_std": [0.03, 0.04, 0.05, 0.07]}


@pytest.mark.parametrize("depth", [2, 3, 4])
@pytest.mark.parametrize("use_sar", [True, False])
def test_shapes_and_range(depth, use_sar):
    m = DualEncoderUNet(depth=depth, base=8, use_sar=use_sar, norm=NORM).eval()
    with torch.no_grad():
        out = m(torch.randn(2, 2, 64, 64), torch.randn(2, 9, 64, 64))
    assert out.shape == (2, 4, 64, 64)
    assert torch.isfinite(out).all() and out.min() >= 0 and out.max() <= 1


def test_odd_sizes_are_padded_and_cropped():
    m = DualEncoderUNet(depth=4, base=8, norm=NORM).eval()
    with torch.no_grad():
        out = m(torch.randn(1, 2, 37, 53), torch.randn(1, 9, 37, 53))
    assert out.shape == (1, 4, 37, 53)


def test_untrained_model_reproduces_context_prior():
    """Zero-initialised head: iteration 0 equals the no-SAR Gaussian fill, so training starts at the baseline."""
    m = DualEncoderUNet(depth=3, base=8, norm=NORM).eval()
    x_opt = torch.randn(1, 9, 32, 32)
    with torch.no_grad():
        out = m(torch.randn(1, 2, 32, 32), x_opt)
    assert torch.allclose(out, m._prior01(x_opt), atol=1e-5)


def test_no_sar_model_ignores_sar_input():
    m = DualEncoderUNet(depth=3, base=8, use_sar=False, norm=NORM).eval()
    x_opt = torch.randn(1, 9, 32, 32)
    with torch.no_grad():
        a = m(torch.randn(1, 2, 32, 32), x_opt)
        b = m(torch.randn(1, 2, 32, 32), x_opt)
    assert torch.equal(a, b)


def test_hide_masks_cover_target_fraction():
    rng = np.random.default_rng(0)
    for kind in ("rect", "blob", "mix"):
        frac = np.mean([hide_mask(128, 128, rng, kind).mean() for _ in range(20)])
        assert 0.05 < frac < 0.6, kind
    assert blob_hide_mask(64, 64, rng).dtype == bool


def test_loss_is_zero_for_perfect_prediction_and_ignores_unmasked_pixels():
    t = torch.rand(2, 4, 32, 32)
    hm = torch.zeros(2, 32, 32)
    hm[:, 8:24, 8:24] = 1
    vm = 1 - hm
    loss, parts = loss_fn(t.clone(), t, hm, vm)
    assert float(loss) < 1e-4 and parts["hidden"] < 1e-6
    noisy = t.clone()
    noisy[:, :, :2, :2] += 0.5  # only outside the hidden region
    _, parts2 = loss_fn(noisy, t, hm, vm)
    assert parts2["hidden"] < 1e-6
