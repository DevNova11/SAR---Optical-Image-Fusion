"""Reading a scene more than once (evaluation/looks_eval.py): turning there and back, averaging, the support of other dates."""
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from evaluation import looks_eval as L  # noqa: E402

RNG = np.random.default_rng(0)


def _probs(h=6, w=9, seed=0):
    p = np.random.default_rng(seed).random((h, w, 5)).astype(np.float32) + 0.05
    return p / p.sum(-1, keepdims=True)


def test_the_eight_views_are_eight_and_every_one_finds_its_way_back():
    a = RNG.random((5, 7, 3))
    seen = [L.turned(a, k, f) for k, f in L.views(8)]
    assert len(L.views(8)) == 8 and L.views(2) == [(0, False), (0, True)]
    assert len({(x.shape, x.tobytes()) for x in seen}) == 8
    for (k, f), x in zip(L.views(8), seen):
        np.testing.assert_array_equal(L.back(x, k, f), a)
    v = RNG.random((5, 7)) > 0.5  # a mask turns the same way
    for k, f in L.views(8):
        np.testing.assert_array_equal(L.back(L.turned(v, k, f), k, f), v)


@pytest.fixture()
def pixelwise(monkeypatch):
    """A stand-in for the network that looks at one pixel at a time: turning the scene cannot change its answer."""
    pytest.importorskip("torch")
    from semantics import train_classifier as TC

    calls = []

    def probs(model, norm, s1, s2, valid, zero_sar=False):
        calls.append((s2.shape, zero_sar))
        assert s2.flags["C_CONTIGUOUS"]
        p = np.stack([s2[..., 0] + model, s2[..., 1], s1[..., 0], s2[..., 2], valid.astype(float)], -1) + 0.1
        return p / p.sum(-1, keepdims=True)

    monkeypatch.setattr(TC, "predict_probs", probs)
    return calls


def test_a_reading_lies_on_the_ground_whichever_way_the_scene_was_turned(pixelwise):
    s1, s2, valid = RNG.random((6, 9, 2)), RNG.random((6, 9, 4)), RNG.random((6, 9)) > 0.2
    c = {"model": 0.0, "norm": None, "use_sar": True}
    plain = L.look(c, s1, s2, valid)
    for k, f in L.views(8):
        np.testing.assert_allclose(L.look(c, s1, s2, valid, k, f), plain, rtol=1e-6)
    assert {s for s, _ in pixelwise} == {(6, 9, 4), (9, 6, 4)} and not any(z for _, z in pixelwise)


def test_what_is_averaged_over_views_and_runs(pixelwise):
    s1, s2, valid = RNG.random((6, 9, 2)), RNG.random((6, 9, 4)), np.ones((6, 9), bool)
    clfs = [{"model": m, "norm": None, "use_sar": True} for m in (0.0, 0.5, 1.0)]
    got = L.readings(clfs, s1, s2, valid)
    assert set(got) == {f"{n}.{r}" for n in ("one", "flip", "views") for r in range(3)} | {"runs.0", "both.0", "all.0"}
    assert len(pixelwise) == 24
    np.testing.assert_allclose(got["runs.0"], np.mean([got[f"one.{r}"] for r in range(3)], 0), rtol=1e-6)
    np.testing.assert_allclose(got["all.0"], got["runs.0"], rtol=1e-5)  # views of a pixelwise answer add nothing
    for p in got.values():
        np.testing.assert_allclose(p.sum(-1), 1, rtol=1e-5)
    # under a cloud only the scene and its mirror image, and one run has nothing to average over
    assert set(L.readings(clfs[:1], s1, s2, valid, full=False)) == {"one.0", "flip.0"}


def test_other_dates_support_but_do_not_replace():
    now, far, near = _probs(seed=1), _probs(seed=2), _probs(seed=3)
    np.testing.assert_array_equal(L.supported(now, [far], [1.0], 0.0).argmax(-1), now.argmax(-1))
    got = L.supported(now, [far, near], [6.0, 0.5], 1.0)
    np.testing.assert_allclose(got.sum(-1), 1, rtol=1e-5)
    # the nearer date counts more: swapping the distances changes the answer towards the other one
    w = np.exp(-np.array([6.0, 0.5]) / L.FADE_YEARS)
    rest = (w[0] * far + w[1] * near) / w.sum()
    want = (now + L.FLOOR) * (rest + L.FLOOR)
    np.testing.assert_allclose(got, want / want.sum(-1, keepdims=True), rtol=1e-5)
    # a date that is sure keeps its answer against others that waver
    sure = np.full((2, 2, 5), 0.01, np.float32)
    sure[..., 3] = 0.96
    even = np.full((2, 2, 5), 0.2, np.float32)
    assert (L.supported(sure, [even], [0.1], 1.0).argmax(-1) == 3).all()


def _rows():
    """Two ways of looking on 3 sites x 2 dates: the second one is right on 10 pixels more in every scene."""
    out = []
    for s in "abc":
        for d in ("2020-01-01", "2021-01-01"):
            for run in range(2):
                cm = np.diag([50.0, 40, 30, 20, 10])
                cm[0, 1] += 20
                out.append({"aoi": s, "date": d, "on": "clear", "looks": "one", "run": run, "cm": cm.tolist()})
            better = cm.copy()
            better[0, 0] += 10
            better[0, 1] -= 10
            out.append({"aoi": s, "date": d, "on": "clear", "looks": "runs", "run": 0, "cm": better.tolist()})
        for name, ap in (("one", 0.2), ("runs", 0.3)):
            out.append({"aoi": s, "on": "change", "looks": name, "run": 0, "changed": 100, "ap": ap, "p_at_25": ap,
                        "flagged": {b: {"flagged": 60, "judged": 50, "hit": 25} for b in ("more", "balanced", "surer")}, "said_and_true": [[10, 5], [1, 4]]})
    return out


def test_the_summary_counts_pixels_sites_and_runs():
    s = L.summary(_rows())
    one, runs = s["clear"]["one"], s["clear"]["runs"]
    assert one["agree"] == pytest.approx(150 / 170) and runs["agree"] == pytest.approx(160 / 170)
    assert runs["sites_ahead"] == runs["sites"] == 3 and one["sites_ahead"] == 0
    assert runs["minus_one"]["mean_diff"] == pytest.approx(runs["miou"] - one["miou"])
    assert s["change"]["runs"]["ap"] == pytest.approx(0.3) and s["change"]["one"]["balanced"] == {"right": 0.5, "found": 0.25}
    assert s["change"]["one"]["said_and_true"] == [0.1, 0.8]
    text = L.table(s)
    assert "clear | mIoU" in text and "change reading | AP" in text and "3/3" in text


def test_the_way_that_the_others_are_set_against_can_be_chosen():
    s = L.summary(_rows(), ref="runs")["clear"]
    assert "minus_one" not in s["runs"] and s["one"]["minus_one"]["mean_diff"] == pytest.approx(s["one"]["miou"] - s["runs"]["miou"])
    assert s["one"]["minus_one"]["mean_diff"] < 0 and s["one"]["sites_ahead"] == 0


def test_the_claims_are_the_ones_written_down_before_the_run():
    assert [p[0] for p in L.PAIRS] == [f"W{i}" for i in range(1, 8)] and {p[1] for p in L.PAIRS} == {"clear", "change", *L.LEVELS}
    pairs = [("A", "clear", "runs", "one", "land cover"), ("B", "change", "runs", "one", "change")]
    a, b = L.claims(_rows(), pairs)
    # a way with one reading and one with two are compared at the same number of pixels, all pixels pooled
    s = L.summary(_rows())["clear"]
    assert a["mean_diff"] == pytest.approx(s["runs"]["miou"] - s["one"]["miou"]) and b["mean_diff"] == pytest.approx(0.1)
    assert (a["metric"], b["metric"]) == ("mIoU", "ap") and a["family_size"] == b["family_size"] == 2 and a["aoi"]["n_aois"] == 3
    assert a["p_aoi_adj"] >= a["aoi"]["p"]  # Holm
    slim, text = L.slim_and_table([a, b])
    assert [x["sites_ahead"] for x in slim] == [3, 3] and "| A | land cover | +0.0552 [" in text and text.count("\n") == 3


def test_a_difference_too_small_to_matter_is_not_real():
    rows = _rows()
    for r in rows:
        if r["on"] == "change" and r["looks"] == "runs":
            r["ap"] = 0.2 + L.MID["ap"] / 2  # ahead at every site, by half of what counts
    (b,) = L.claims(rows, [("B", "change", "runs", "one", "change")])
    assert b["mean_diff"] == pytest.approx(L.MID["ap"] / 2) and b["verdict"] != "real"


def test_the_test_split_is_not_an_option(capsys):
    with pytest.raises(SystemExit):
        L.main(["score", "--split", "test"])
    assert "invalid choice: 'test'" in capsys.readouterr().err
