"""Fitting the classifier to the scene it reads (evaluation/adapt_eval.py, docs/experiments.md Y): the two remedies do what they
say and leave no trace. Invented images and an untrained network only.

    python -I -m pytest -q tests/test_adapt_eval.py
"""
import os
import sys

import numpy as np
import pytest

torch = pytest.importorskip("torch")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from evaluation import adapt_eval as AD  # noqa: E402


@pytest.fixture
def net():
    torch.manual_seed(0)
    m = torch.nn.Sequential(torch.nn.Conv2d(3, 6, 3, padding=1), torch.nn.BatchNorm2d(6), torch.nn.ReLU(), torch.nn.MaxPool2d(2), torch.nn.Conv2d(6, 4, 3, padding=1), torch.nn.BatchNorm2d(4))
    return m.eval()


def test_no_share_of_the_scene_changes_nothing_and_no_dose_leaves_a_trace(net):
    x = torch.from_numpy(np.random.default_rng(0).normal(3, 2, (1, 3, 16, 24)).astype(np.float32))
    seen = np.ones((16, 24), bool)
    before = net(x)
    with AD.fitted_to(net, seen, 0):
        assert torch.equal(net(x), before)
    with AD.fitted_to(net, seen, .25):
        some = net(x)
    with pytest.raises(RuntimeError), AD.fitted_to(net, seen, 1):
        raise RuntimeError("a scene that fails")
    assert not torch.allclose(some, before) and torch.equal(net(x), before)
    assert all(torch.equal(m.running_mean, torch.zeros_like(m.running_mean)) for m in net if isinstance(m, torch.nn.BatchNorm2d))


def test_all_of_the_scene_means_its_own_mean_and_spread_over_what_was_seen(net):
    x = torch.from_numpy(np.random.default_rng(1).normal(3, 2, (1, 3, 16, 24)).astype(np.float32))
    seen = np.ones((16, 24), bool)
    seen[:, 16:] = False
    x[..., 16:] = 1e3  # a cloud: its values may not count
    with AD.fitted_to(net, seen, 1):
        y = net(x)[0].detach().numpy()[:, :, :7]  # away from the cloud's edge
    with torch.no_grad():
        plain = net(x)[0].numpy()[:, :, :7]
    assert np.abs(y).max() < np.abs(plain).max() and np.abs(y.mean((1, 2))).max() < 1


def test_the_dates_of_a_site_come_to_the_same_light():
    g = np.random.default_rng(2)
    ground = g.uniform(.05, .4, (40, 50, 4)).astype(np.float32)
    hazy = np.clip(ground * .6 + .15, 0, 1)
    seen = np.ones((40, 50), bool)
    a, b = AD.levelled([ground, hazy], [seen, seen])
    assert np.abs(a - b).max() < 1e-5 and np.allclose(np.median(a, (0, 1)), (np.median(ground, (0, 1)) + np.median(hazy, (0, 1))) / 2, atol=1e-4)
    assert np.allclose(AD.levelled([ground], [seen])[0], ground, atol=1e-6)  # one date has nothing to be brought to


def test_a_way_is_written_as_it_is_read():
    assert [AD.parsed(w) for w in AD.WAYS] == [(False, 0), (False, .1), (False, .25), (False, .5), (False, 1), (True, 0), (True, .25)]


def test_the_test_sites_cannot_be_asked_for():
    with pytest.raises(SystemExit):
        AD.main(["score", "--split", "test"])
