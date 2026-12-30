"""The land-cover map that starts from the old maps (semantics/updated_map.py)."""
import numpy as np
import pytest

from semantics import updated_map as UM


def probs(*top, p=0.8):
    """(1, n, 5): class `top[i]` with probability p at pixel i, NaN where it is None."""
    out = np.full((1, len(top), 5), (1 - p) / 4, np.float32)
    for i, c in enumerate(top):
        out[0, i] = np.nan if c is None else out[0, i]
        if c is not None:
            out[0, i, c] = p
    return out


def test_old_map_trusts_the_nearer_date_more():
    m = UM.old_map([probs(0, 0, None, None), probs(1, None, 1, None)], [2.0, -4.0])
    assert m[0, 0].argmax() == 0 and m[0, 0, 1] > 0.2  # both dates count, the nearer one more; before or after is the same
    assert m[0, 1].argmax() == 0 and m[0, 2].argmax() == 1  # a hole in one date is closed by the other
    assert np.isnan(m[0, 3]).all()  # nobody knows
    np.testing.assert_allclose(m[0, :3].sum(-1), 1, atol=1e-6)
    np.testing.assert_allclose(UM.old_map([probs(3)], [7.0]), probs(3), atol=1e-6)
    with pytest.raises(ValueError):
        UM.old_map([], [])


def test_readings_correct_the_old_map_only_when_they_are_sure():
    old = UM.old_map([probs(0, 0, None)], [2.0])
    sure, unsure = np.log(probs(2, 2, 2, p=0.9999999)), np.log(probs(2, 2, 2, p=0.6))
    assert (UM.updated_map(old).argmax(-1)[0, :2] == 0).all()
    np.testing.assert_array_equal(UM.updated_map(old, unsure, unsure).argmax(-1), [[0, 0, 2]])  # the third pixel has no old map
    np.testing.assert_array_equal(UM.updated_map(old, sure, sure).argmax(-1), [[2, 2, 2]])
    np.testing.assert_allclose(UM.updated_map(old, sure).sum(-1), 1, atol=1e-6)


def test_shifting_the_logits_changes_nothing():
    old, z = UM.old_map([probs(0, 1)], [1.0]), np.random.default_rng(0).normal(size=(1, 2, 5))
    np.testing.assert_allclose(UM.updated_map(old, z), UM.updated_map(old, z + 40), atol=1e-6)


def test_known_probs_merges_nine_classes_and_leaves_holes(monkeypatch):
    from semantics import dw_labels

    nine = np.zeros((1, 3, 9), np.float32)
    nine[0, 0, [1, 5]] = 0.5  # trees and shrub are both Forest
    nine[0, 1, 6] = 1.0  # built
    monkeypatch.setattr(dw_labels, "load_dw_probs", lambda *a: nine)
    p = UM.known_probs("x", "2020-02-01", np.array([[True, False, True]]))
    assert p[0, 0].tolist() == [1, 0, 0, 0, 0] and np.isnan(p[0, 1:]).all()  # not valid; no data
    assert UM.known_probs("x", "2020-02-01", np.ones((2, 2), bool)) is None  # another grid
    monkeypatch.setattr(dw_labels, "load_dw_probs", lambda *a: None)
    assert UM.known_probs("x", "2020-02-01", np.ones((1, 3), bool)) is None
