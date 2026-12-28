"""Post hoc (2026-12-20): SAR dropout in fusion.train_unet.make_batch, and eval_fusion --out-dir."""
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

torch = pytest.importorskip("torch")

from fusion import train_fusion as TF  # noqa: E402
from fusion.train_unet import make_batch  # noqa: E402


def _store(n=3, h=40, w=40, seed=0):
    rng = np.random.default_rng(seed)
    st = {}
    for i in range(n):
        s1 = rng.normal(-12, 3, (h, w, 2)).astype(np.float32)
        s2 = rng.uniform(0.02, 0.4, (h, w, 4)).astype(np.float32)
        st[f"aoi{i}_2020-01-0{i + 1}"] = (s1, s2, np.ones((h, w), bool))
    return st


def _batch(p, seed=3):
    st = _store()
    norm = TF.compute_norm_stats(st)
    return make_batch(st, sorted(st), norm, np.random.default_rng(seed), 32, 6, "mix", True, p)


def test_zero_dropout_is_bit_identical_to_the_old_call():
    st = _store()
    norm = TF.compute_norm_stats(st)
    old = make_batch(st, sorted(st), norm, np.random.default_rng(3), 32, 6, "mix", True)
    new = _batch(0.0)
    for a, b in zip(old, new):
        assert torch.equal(a, b)


def test_full_dropout_sets_sar_to_the_train_mean_and_keeps_optical():
    xs, xo, tg, hm, vm = _batch(1.0)
    assert torch.count_nonzero(xs) == 0          # normalised SAR 0 = train mean (the Stage D zero_sar stress)
    xs0, xo0, tg0, _, _ = _batch(0.0)
    assert torch.count_nonzero(xs0) > 0
    assert tg.shape == tg0.shape and xo.shape == xo0.shape


def test_partial_dropout_drops_some_samples_only():
    xs, *_ = _batch(0.5, seed=11)
    dropped = [bool(torch.count_nonzero(x) == 0) for x in xs]
    assert any(dropped) and not all(dropped)


def test_eval_out_dir_refuses_test_split(tmp_path):
    from fusion import eval_fusion

    with pytest.raises(SystemExit):
        eval_fusion.main(["--ckpt", "x.pt", "--name", "x", "--split", "test", "--phase5-confirmed",
                          "--out-dir", str(tmp_path)])
