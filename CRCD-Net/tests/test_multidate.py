"""The multi-date gap filling (fusion/multidate.py, multidate_net.py, train_multidate.py, evaluation/multidate_eval.py)
on small made-up scenes."""
import json

import numpy as np
import pytest

from fusion import multidate as MD


def make_site(h=72, w=80, dates=("2018-02-01", "2020-02-01", "2022-02-01"), seed=0, change=False):
    """A place whose ground stays the same while every date has its own brightness: {date: (s1, s2, valid)}."""
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng(seed)
    ground = np.stack([gaussian_filter(rng.standard_normal((h, w)), 2.0) for _ in range(4)], -1)
    ground = 0.15 + 0.05 * ground / ground.std()
    out = {}
    for n, d in enumerate(dates):
        s2 = np.clip(ground * (1 + 0.15 * n) + 0.01 * n + rng.normal(0, 0.002, ground.shape), 0.001, 0.49).astype(np.float32)
        s1 = np.stack([-12 + 20 * ground[..., 0], -19 + 20 * ground[..., 3]], -1) + rng.normal(0, 0.5, (h, w, 2))
        if change and n == len(dates) - 1:  # a new, radar-bright patch on the last date
            s2[20:36, 20:36], s1[20:36, 20:36] = 0.35, -2
        out[d] = (s1.astype(np.float32), s2, np.ones((h, w), bool))
    return out


def box(shape, y0=20, y1=50, x0=25, x1=60):
    m = np.zeros(shape, bool)
    m[y0:y1, x0:x1] = True
    return m


def rmse(a, b, m):
    return float(np.sqrt(((a - b) ** 2).mean(-1)[m].mean()))


# ---------------------------------------------------------------- which dates
def test_other_dates_nearest_first():
    d = ["2016-02-01", "2018-02-01", "2020-02-01", "2022-02-01", "2022-03-20"]
    assert MD.other_dates(d, "2020-02-01") == ["2018-02-01", "2022-02-01", "2022-03-20", "2016-02-01"]
    assert MD.other_dates(d, "2020-02-01", past_only=True) == ["2018-02-01", "2016-02-01"]
    assert MD.other_dates(d, "2020-02-01", exclude=["2018-02-01"])[0] == "2022-02-01"
    assert "2022-03-20" not in MD.other_dates(d, "2022-02-01", min_gap=MD.SHARED_DAYS)
    assert MD.other_dates(["2020-02-01"], "2020-02-01") == []


def test_no_validation_date_shares_photos_with_another():
    """The scores would be inflated if it did: a clear date is a composite over 45 days either side."""
    import glob
    import os
    import re

    from fusion import train_fusion as TF

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    val, dates = set(TF.load_splits()["val"]), {}
    for p in glob.glob(os.path.join(root, "data", "*_S2.tif")):
        m = re.match(r"(.+)_(\d{4}-\d{2}-\d{2})_S2\.tif$", os.path.basename(p))
        if m and m[1] in val:
            dates.setdefault(m[1], []).append(m[2])
    if not dates:
        pytest.skip("the scenes are not here")
    for aoi, ds in dates.items():
        for d in ds:
            assert MD.other_dates(ds, d, min_gap=MD.SHARED_DAYS) == MD.other_dates(ds, d), aoi


# ---------------------------------------------------------------- the curved fit
def seasons_apart(h=180, w=190, seed=0):
    """Two dates of one place in different seasons: what was dark is bright now and what was bright is dark, except in the
    middle, so no straight line leads from one date to the other. -> (today, [the other date])"""
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng(seed)
    z = gaussian_filter(rng.standard_normal((h, w)), 3.0)
    z = np.clip(z / z.std(), -2.5, 2.5)
    s1 = lambda: rng.normal(-14, 0.5, (h, w, 2)).astype(np.float32)  # noqa: E731
    then = np.stack([0.15 + 0.04 * z * k for k in (1, 0.9, 1.1, 1.2)], -1) + rng.normal(0, 0.002, (h, w, 4))
    now = np.stack([0.10 + 0.05 * np.abs(z) * k for k in (1, 0.8, 1.2, 1.5)], -1) + rng.normal(0, 0.002, (h, w, 4))
    ok = np.ones((h, w), bool)
    return (s1(), now.astype(np.float32), ok), [(s1(), then.astype(np.float32), ok)]


def test_the_curved_fit_follows_a_change_of_season_that_a_straight_one_cannot():
    today, others = seasons_apart()
    hide = box(today[2].shape, 40, 80, 45, 95)
    assert (~hide).sum() >= MD.MIN_CURVED
    straight, _ = MD.multidate_fill(today, others, hide, robust=True)
    info: dict = {}
    fill, done = MD.multidate_fill(today, others, hide, robust=True, curved=True, info=info)
    assert done[hide].all() and np.isfinite(fill).all() and fill.min() >= 0
    assert rmse(fill, today[1], hide) < 0.6 * rmse(straight, today[1], hide)
    assert info["curved"] and MD.expected_psnr(**info) > 25
    assert MD.expected_psnr(**info) == pytest.approx(MD.expected_psnr(info["misfit"]) - (MD.OPTIMISM_CURVED_DB - MD.OPTIMISM_DB))
    again, _ = MD.multidate_fill(today, others, hide, robust=True, curved=True)
    np.testing.assert_array_equal(fill, again)  # the sample of pixels and the curves are drawn with a fixed seed
    poisoned = np.where(hide[..., None], 9.0, today[1]).astype(np.float32)
    blind, _ = MD.multidate_fill((today[0], poisoned, today[2]), others, hide, robust=True, curved=True)
    np.testing.assert_array_equal(fill, blind)  # it never reads what the cloud hides


def test_the_curved_fit_is_the_same_on_any_number_of_threads():
    from threadpoolctl import threadpool_limits

    (s1, s2, valid), others = seasons_apart(260, 280)
    hide, fills = box(valid.shape, 40, 80, 45, 95), []
    seen = hazy(s2, hide, 0.12, 9, 0.5)  # under a veil the pixels count differently, and the threads show in the last digits
    for n in (1, 4):
        with threadpool_limits(n):
            fills.append(MD.multidate_fill((s1, seen, valid), others, hide, robust=True, curved=True)[0])
    np.testing.assert_allclose(fills[0], fills[1], atol=1e-5)


def test_a_draw_follows_the_weights_but_not_their_last_digits():
    rng = np.random.default_rng(3)
    w = np.where(rng.random(20_000) < 0.3, 0, rng.random(20_000))
    at = MD.draw(w, 5000, np.random.default_rng(0))
    assert len(at) == 5000 and (np.diff(at) > 0).all() and (w[at] > 0).all()
    np.testing.assert_array_equal(at, MD.draw(w * (1 + 1e-7 * rng.normal(size=len(w))), 5000, np.random.default_rng(0)))
    odd = np.arange(40_000) % 2
    assert 0.72 < odd[MD.draw(np.where(odd, 3.0, 1.0), 4000, rng)].mean() < 0.77  # three times the weight, three times as often
    assert MD.draw(np.array([0, 2.0, 0, 1.0]), 10, rng).tolist() == [1, 3]


def test_the_curved_fit_stays_straight_where_too_little_is_visible(monkeypatch):
    today, others = seasons_apart(120, 130)
    hide = box(today[2].shape, 40, 80, 45, 95)
    assert (~hide).sum() < MD.MIN_CURVED
    monkeypatch.setattr(MD, "_curved", lambda *a: pytest.fail("too few pixels to learn a curve from"))
    info: dict = {}
    a, _ = MD.multidate_fill(today, others, hide, curved=True, info=info)
    assert info["misfit"] and not info["curved"]  # so it foretells its error like any other straight fit
    b, _ = MD.multidate_fill(today, others, hide)
    np.testing.assert_array_equal(a, b)
    monkeypatch.setattr(MD, "MIN_CURVED", 1)
    monkeypatch.setattr(MD, "CURVED_SHARE", 1.1)  # and where it would fill only a small part of the gap
    c, _ = MD.multidate_fill(today, others, hide, curved=True)
    np.testing.assert_array_equal(c, b)


@pytest.mark.parametrize("strength, reach, colour", [(0.12, 9, 0.5), (0.30, 6, 0.0)], ids=["thin cloud", "edge of a shadow"])
def test_the_curved_fit_takes_off_the_veil_around_a_gap(strength, reach, colour):
    today, others = seasons_apart()
    s1, s2, valid = today
    hide = box(valid.shape, 40, 80, 45, 95)
    seen = hazy(s2, hide, strength, reach, colour)
    error = lambda image, **kw: rmse(MD.multidate_fill((s1, image, valid), others, hide, curved=True, **kw)[0], s2, hide)  # noqa: E731
    wary = error(seen, robust=True)
    assert wary < error(seen) / 3  # without the haze step the veil ends up in the gap ...
    assert wary < 1.15 * error(s2, robust=True)  # ... and with it the fill is as good as on a day without a veil


# ---------------------------------------------------------------- the regression
def test_fill_uses_the_other_dates_and_beats_the_gaussian():
    site = make_site()
    s1, s2, valid = site["2022-02-01"]
    hide = box(valid.shape)
    fill, done = MD.multidate_fill((s1, s2, valid), [site["2020-02-01"], site["2018-02-01"]], hide)
    assert done[hide].all() and np.isfinite(fill).all() and fill.min() >= 0
    alone, none = MD.multidate_fill((s1, s2, valid), [], hide)
    assert not none.any()
    assert rmse(fill, s2, hide) < 0.25 * rmse(alone, s2, hide)


def test_hidden_pixels_are_never_read():
    site = make_site()
    s1, s2, valid = site["2022-02-01"]
    hide = box(valid.shape)
    others = [site["2020-02-01"], site["2018-02-01"]]
    poisoned = np.where(hide[..., None], 9.0, s2).astype(np.float32)
    a, _ = MD.multidate_fill((s1, s2, valid), others, hide)
    b, _ = MD.multidate_fill((s1, poisoned, valid), others, hide)
    np.testing.assert_array_equal(a, b)


def test_the_fill_foretells_its_own_psnr():
    """The misfit on the ground that is still visible says how well the gap is filled, before anyone sees under the cloud."""
    noisy, info = make_site(h=120, w=130), {}
    rng = np.random.default_rng(1)
    for d, spread in (("2022-02-01", 0.004), ("2020-02-01", 0.03)):  # an easy scene and a hard one
        s1, s2, valid = noisy[d]
        hide = box(valid.shape, 40, 80, 45, 95)
        s2 = np.clip(s2 + rng.normal(0, spread, s2.shape), 0, 0.5).astype(np.float32)
        others = [noisy[q] for q in noisy if q != d]
        fill, _ = MD.multidate_fill((s1, s2, valid), others, hide, robust=True, info=info)
        psnr = 20 * np.log10(MD.SCALE / rmse(fill, s2, hide))
        assert abs(MD.expected_psnr(info["misfit"]) - psnr) < 1.5, d
        poisoned = np.where(hide[..., None], 9.0, s2).astype(np.float32)
        said = {}
        MD.multidate_fill((s1, poisoned, valid), others, hide, robust=True, info=said)
        assert said == info  # it is told without looking under the cloud
    MD.multidate_fill((s1, s2, valid), [], hide, info=info)
    assert info["misfit"] is None and MD.expected_psnr(None) is None  # no other date: nothing to say


def test_holes_in_other_dates_are_covered_by_the_rest():
    site = make_site()
    s1, s2, valid = site["2022-02-01"]
    hide = box(valid.shape)
    o1, o2 = [list(site[d]) for d in ("2020-02-01", "2018-02-01")]
    hole1, hole2 = box(valid.shape, 20, 35, 25, 60), box(valid.shape, 40, 50, 25, 60)
    for o, hole in ((o1, hole1), (o2, hole2)):
        o[1], o[2] = np.where(hole[..., None], -9999, o[1]).astype(np.float32), o[2] & ~hole
        o[0] = np.where(hole[..., None], -9999, o[0]).astype(np.float32)
    fill, done = MD.multidate_fill((s1, s2, valid), [tuple(o1), tuple(o2)], hide)
    assert done[hide].all()  # every hidden pixel has at least one date
    assert fill.max() < 1 and rmse(fill, s2, hide) < 0.02
    both = box(valid.shape, 30, 34, 30, 40)  # a hole in both dates falls back to the Gaussian fill
    for o in (o1, o2):
        o[2] = o[2] & ~both
    fill, done = MD.multidate_fill((s1, s2, valid), [tuple(o1), tuple(o2)], hide)
    assert not done[both].any() and np.isfinite(fill).all()


# ---------------------------------------------------------------- images from the same days
def neighbour_site():
    """Water rose over a strip of the ground: today's image and those of the same days show it, the old dates do not."""
    site = make_site(h=120, w=130)
    s1, s2, valid = site["2022-02-01"]
    wet = box(valid.shape, 30, 60, 20, 110)
    s2 = np.where(wet[..., None], 0.35 * s2, s2).astype(np.float32)
    hide = box(valid.shape, 40, 80, 40, 90)
    olds = [site["2020-02-01"], site["2018-02-01"]]
    return s1, s2, valid, wet, hide, olds, np.clip(0.9 * s2 + 0.02, 0, 0.5).astype(np.float32)  # the last: the same ground in another light


def test_an_image_of_the_same_days_shows_what_the_old_dates_cannot():
    s1, s2, valid, wet, hide, olds, near = neighbour_site()
    shown = ~box(valid.shape, 0, 120, 0, 60)  # its own cloud covers the left part
    without, _ = MD.multidate_fill((s1, s2, valid), olds, hide)
    fill, done = MD.multidate_fill((s1, s2, valid), olds, hide, near=[(near, shown)])
    seen, unseen = hide & wet & shown, hide & ~shown
    assert rmse(fill, s2, seen) < 0.3 * rmse(without, s2, seen)
    np.testing.assert_array_equal(fill[unseen], without[unseen])  # where it is cloudy itself, nothing changes
    assert done[hide].all()
    alone, done = MD.multidate_fill((s1, s2, valid), [], hide, near=[(near, shown)])  # and it helps where no old date exists
    assert done[hide & shown].all() and not done[unseen].any() and rmse(alone, s2, seen) < 0.02


def test_each_pixel_takes_every_neighbour_that_shows_it():
    s1, s2, valid, _, hide, olds, near = neighbour_site()
    a, b = ~box(valid.shape, 0, 120, 0, 60), ~box(valid.shape, 60, 120, 0, 130)
    rng = np.random.default_rng(3)
    grainy = lambda: np.clip(near + rng.normal(0, 0.03, near.shape), 0, 0.5).astype(np.float32)  # noqa: E731
    first, second = grainy(), grainy()
    fill = lambda *n: MD.multidate_fill((s1, s2, valid), olds, hide, near=n)[0]  # noqa: E731
    only_a, only_b, both = fill((first, a)), fill((second, b)), fill((first, a), (second, b))
    np.testing.assert_array_equal(both[hide & a & ~b], only_a[hide & a & ~b])
    np.testing.assert_array_equal(both[hide & ~a & b], only_b[hide & ~a & b])
    assert rmse(both, s2, hide & a & b) < 0.95 * min(rmse(only_a, s2, hide & a & b), rmse(only_b, s2, hide & a & b))
    under_its_cloud = np.where(a[..., None], first, 9.0).astype(np.float32)
    np.testing.assert_array_equal(fill((under_its_cloud, a), (second, b)), both)  # what lies under a neighbour's own cloud is never read


def test_a_neighbour_that_shares_too_little_ground_is_left_out():
    s1, s2, valid, _, hide, olds, near = neighbour_site()
    sliver, wide = box(valid.shape, 40, 80, 40, 95), ~box(valid.shape, 0, 120, 0, 60)  # the first: the gap and a thin edge of what is visible today
    assert (sliver & ~hide).sum() < MD.MIN_SHARED
    fill = lambda *n: MD.multidate_fill((s1, s2, valid), olds, hide, near=n)[0]  # noqa: E731
    np.testing.assert_array_equal(fill((near, sliver)), fill())
    np.testing.assert_array_equal(fill((near, wide), (near, sliver)), fill((near, wide)))  # the other one stays


def test_almost_everything_hidden_falls_back():
    site = make_site()
    s1, s2, valid = site["2022-02-01"]
    hide = np.ones_like(valid)
    hide[:5, :5] = False
    fill, done = MD.multidate_fill((s1, s2, valid), [site["2020-02-01"]], hide)
    assert not done.any() and np.isfinite(fill).all()


def test_radar_carries_a_change_the_other_dates_do_not_show():
    site = make_site(change=True)
    s1, s2, valid = site["2022-02-01"]
    new = box(valid.shape, 20, 36, 20, 36)
    hide = box(valid.shape, 24, 36, 16, 44)  # hides most of the new patch, leaves some of it to learn from
    others = [site["2020-02-01"], site["2018-02-01"]]
    with_sar, _ = MD.multidate_fill((s1, s2, valid), others, hide)
    without, _ = MD.multidate_fill((s1, s2, valid), others, hide, use_sar=False)
    m = hide & new
    assert rmse(with_sar, s2, m) < rmse(without, s2, m)


# ---------------------------------------------------------------- haze around a real cloud
def hazy(s2, hide, strength=0.12, reach=9.0, colour=0.5):
    """Today's image as a camera sees it under a real cloud: a veil that is thickest at the cloud's edge, white or dark."""
    from scipy.ndimage import distance_transform_edt

    veil = (strength * np.exp(-distance_transform_edt(~hide) / reach))[..., None]
    return (s2 * (1 - veil) + colour * veil).astype(np.float32)


def test_robust_fit_keeps_the_haze_out_of_the_gap():
    site = make_site(h=120, w=130)
    s1, s2, valid = site["2022-02-01"]
    hide = box(valid.shape, 40, 80, 45, 95)
    others = [site["2020-02-01"], site["2018-02-01"]]
    seen = hazy(s2, hide)
    plain, _ = MD.multidate_fill((s1, seen, valid), others, hide)
    robust, _ = MD.multidate_fill((s1, seen, valid), others, hide, robust=True)
    assert rmse(robust, s2, hide) < 0.5 * rmse(plain, s2, hide)
    # nothing to keep out: the two fits agree
    plain, _ = MD.multidate_fill((s1, s2, valid), others, hide)
    robust, _ = MD.multidate_fill((s1, s2, valid), others, hide, robust=True)
    assert rmse(robust, s2, hide) < 1.05 * rmse(plain, s2, hide)


def test_robust_fit_never_reads_hidden_pixels():
    site = make_site()
    s1, s2, valid = site["2022-02-01"]
    hide = box(valid.shape)
    junk = np.where(hide[..., None], 9.0, s2).astype(np.float32)
    others = [site["2020-02-01"], site["2018-02-01"]]
    a, _ = MD.multidate_fill((s1, s2, valid), others, hide, robust=True)
    b, _ = MD.multidate_fill((s1, junk, valid), others, hide, robust=True)
    assert np.array_equal(a, b)


def test_clear_weights_drop_what_stands_out_and_nothing_else():
    rng = np.random.default_rng(0)
    fit = np.ones((60, 60), bool)
    fit[:10] = False
    misfit = rng.normal(0, 0.004, (60, 60, 4))
    misfit[30:45, 30:45] += 0.05
    w = MD.clear_weights(misfit, fit)
    assert (w[:10] == 0).all() and w[33:42, 33:42].max() == 0
    rest = fit.copy()
    rest[24:51, 24:51] = False
    assert np.median(w[rest]) > 0.7 and w.max() <= 1


def test_spread_with_equal_weights_is_the_plain_spread():
    rng = np.random.default_rng(1)
    known = rng.random((50, 61)) > 0.4
    f = rng.normal(0, 1, (50, 61, 4)).astype(np.float32)
    assert np.allclose(MD.spread(f, known), MD.spread(f, known, weight=np.ones(known.shape)), atol=1e-5)
    only = np.zeros(known.shape)
    only[:, :20] = 1  # what has no weight is not read
    g = f.copy()
    g[:, 20:] = 99
    assert np.allclose(MD.spread(f, known, weight=only), MD.spread(g, known, weight=only), atol=1e-5)


def test_spread_matches_the_full_size_gaussian():
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng(1)
    f = np.stack([gaussian_filter(rng.standard_normal((90, 110)), 9) for _ in range(2)], -1).astype(np.float32)
    known = ~box((90, 110), 30, 60, 40, 80)
    w = gaussian_filter(known.astype(np.float32), 12)
    full = np.stack([gaussian_filter(np.where(known, f[..., b], 0), 12) for b in range(2)], -1) / w[..., None]
    got = MD.spread(f, known, 12)
    assert np.abs(got - full).max() < 0.06 * np.abs(full).max()
    assert MD.spread(f, np.zeros_like(known), 12).shape == f.shape  # nothing known: zeros, no crash


# ---------------------------------------------------------------- the network
NORM = {"s1_mean": [-12.0, -19.0], "s1_std": [4.0, 4.0], "s2_mean": [0.15] * 4, "s2_std": [0.05] * 4}


def test_untrained_network_returns_the_regression_fill():
    pytest.importorskip("torch")
    from fusion.multidate_net import MultiDateNet, fill_scene

    site = make_site(h=50, w=61)  # not a multiple of 8: padded inside
    hide = box((50, 61), 10, 30, 10, 40)
    others = [site["2020-02-01"], site["2018-02-01"]]
    net = MultiDateNet(base=4, depth=4, norm=NORM).eval()
    fill, prior, done = fill_scene(site["2022-02-01"], others, hide, net, NORM)
    assert done[hide].all()
    np.testing.assert_allclose(fill, prior, atol=1e-5)
    fill2, prior2, _ = fill_scene(site["2022-02-01"], [], hide, net, NORM)  # no other date: no network either
    np.testing.assert_array_equal(fill2, prior2)


def test_network_input_layout_and_flips():
    torch = pytest.importorskip("torch")
    from fusion.multidate_net import IN_CH, MultiDateNet, net_fill, net_input

    site = make_site(h=48, w=56)
    s1, s2, valid = site["2022-02-01"]
    hide = box(valid.shape, 10, 30, 10, 40)
    refs = [MD.date_layers(*site[d]) for d in ("2020-02-01", "2018-02-01")]
    raw = [site[d][0] for d in ("2020-02-01", "2018-02-01")]
    prior, _ = MD.regression_fill(s2, ~hide, MD.date_layers(s1, s2, valid), refs)
    x = net_input(s1, s2, valid, ~hide, prior, refs, raw, NORM)
    assert x.shape == (48, 56, IN_CH) and x.dtype == np.float32
    assert (x[..., :4][hide] == 0).all() and (x[..., 4][hide] == 0).all() and (x[..., 4][~hide] == 1).all()
    np.testing.assert_allclose(x[..., 9:13], (site["2020-02-01"][1] - 0.15) / 0.05, atol=1e-4)
    torch.manual_seed(0)
    net = MultiDateNet(base=4, depth=3, norm=NORM).eval()
    torch.nn.init.normal_(net.head.weight, std=0.05)
    a = net_fill(net, NORM, s1, s2, valid, ~hide, prior, refs, raw)
    b = net_fill(net, NORM, s1, s2, valid, ~hide, prior, refs, raw, flips=True)
    assert a.shape == b.shape == s2.shape and np.abs(a - b).max() < 0.1 and np.abs(a - prior).max() > 0


# ---------------------------------------------------------------- the trainer
def _store(n_sites=2):
    return {(f"site{i}", d): v for i in range(n_sites) for d, v in make_site(h=96, w=100, seed=i).items()}


def test_training_batches_repeat_and_never_show_the_target(tmp_path):
    pytest.importorskip("torch")
    from fusion import train_multidate as T
    from fusion.multidate_net import IN_CH

    store = _store()
    index = T.write_cache(store, str(tmp_path))
    assert T.write_cache(store, str(tmp_path)) == index  # a second run finds the same files
    mk = lambda: T.Examples(str(tmp_path), index, NORM, 48, 4, 2, 7, 0.5)  # noqa: E731
    a, b = next(mk()(0)), next(mk()(0))
    assert all((x == y).all() for x, y in zip(a, b))
    x, p, t, hm, vm = a
    assert x.shape == (4, IN_CH, 48, 48) and p.shape == t.shape == (4, 4, 48, 48) and hm.shape == vm.shape == (4, 48, 48)
    assert (x[:, :4] * hm[:, None]).abs().max() == 0  # the hidden optical is not in the input
    assert ((hm > 0) & (vm > 0)).sum() == 0
    assert not (next(mk()(1))[0] == x).all()  # another worker draws other examples


def test_near_dates_are_not_shown_in_training(tmp_path):
    from fusion import train_multidate as T

    near = {("a", d): v for d, v in make_site(h=96, w=100, dates=("2020-02-01", "2020-02-12", "2022-02-01")).items()}
    ex = T.Examples(str(tmp_path), {k: "x" for k in near}, NORM, 48, 4, 2, 0, 0.0)
    assert ex.dates(("a", "2020-02-01")) == ["2022-02-01"]
    alone = T.Examples(str(tmp_path), {("a", "2020-02-01"): "x", ("a", "2020-02-12"): "y"}, NORM, 48, 4, 2, 0, 0.0)
    assert alone.keys == []


def test_cloud_masks_cover_the_asked_range():
    from fusion import train_multidate as T

    rng = np.random.default_rng(0)
    f = [T.cloud_mask(96, 100, rng).mean() for _ in range(40)]
    assert min(f) > 0.05 and max(f) < 0.85 and np.std(f) > 0.05


# ---------------------------------------------------------------- the scoring
def catch_jobs(monkeypatch, part, there=()):
    """Run evaluation/multidate_eval.py without its work: {site: settings} of the jobs it would start, and the sites it opened."""
    from evaluation import multidate_eval as E
    from fusion import train_fusion as TF

    jobs, opened = {}, []

    def work(job):
        jobs[job[0]] = job[3]
        return [{"aoi": job[0]}]

    monkeypatch.setitem(E.PARTS, part, (work, lambda rows, frame: {"n": len(rows)}))
    monkeypatch.setattr(TF, "list_scenes", lambda folder: {s: ["2020-01-01"] for s in there})
    monkeypatch.setattr(TF, "load_store", lambda folder, sites: opened.extend(sites) or {(s, d): v for s in sites for d, v in make_site(dates=("2018-02-01",)).items()})
    return jobs, opened


def test_evaluation_never_opens_the_test_split(monkeypatch, tmp_path, capsys):
    from evaluation import multidate_eval as E
    from fusion import train_fusion as TF

    splits = TF.load_splits()
    for part in E.PARTS:
        with pytest.raises(SystemExit):
            E.main([part, "--name", "x", "--split", "test"])
    for split in ("val", "train"):
        jobs, opened = catch_jobs(monkeypatch, "real", there=[s for v in splits.values() for s in v])  # even if a test site had pairs
        E.main(["real", "--name", "x", "--split", split, "--jobs", "1", "--out", str(tmp_path)])
        assert sorted(opened) == sorted(jobs) == sorted(splits[split]) and not set(opened) & set(splits["test"])
        assert json.loads((tmp_path / f"real_x_{split}.json").read_text(encoding="utf-8"))["split"] == split
    capsys.readouterr()


def test_a_training_site_is_only_read_by_models_that_never_saw_its_region(monkeypatch, tmp_path, capsys):
    import os

    from evaluation import multidate_eval as E
    from evaluation.change_story_eval import regions

    sites, region = ["chilika_lagoon", "thar_dunes", "ooty_town"], regions()
    monkeypatch.setitem(E.PARTS, "networks", E.PARTS["networks"])
    for part, clfs in (("real", ["b0_s0", "b0_s1", "study_s0"]), ("map", ["b0_s0", "b0_s1"])):
        jobs, _ = catch_jobs(monkeypatch, part, there=sites)
        E.main([part, "--name", part, "--split", "train", "--levels", "--jobs", "1", "--out", str(tmp_path)])
        assert set(jobs) == set(sites) and all(sorted(a["clfs"]) == clfs and a["pairs"] == E.TRAIN_PAIRS for a in jobs.values())
        assert json.loads((tmp_path / f"{part}_{part}_train.json").read_text(encoding="utf-8"))["clf"] == clfs
        for s, a in jobs.items():
            away = {**a["clfs"], **{n: p for n, p in a["networks"].items() if "_away" in n}}
            assert len(away) == len(clfs) + 6 and all(region[s] in os.path.basename(p) for p in away.values())
            assert not any(r in os.path.basename(p) for p in away.values() for r in set(region.values()) - {region[s]})
            assert [n for n in a["networks"] if "_away" not in n] == ["study_s0", "study_s1", "study_s2"]  # trained on these sites, and named so
    (tmp_path / "trial").mkdir()
    jobs, _ = catch_jobs(monkeypatch, "real", there=sites)
    E.main(["real", "--name", "x", "--split", "train", "--sites", "ooty_town", "--jobs", "1", "--out", str(tmp_path / "trial")])
    assert set(jobs) == {"ooty_town"} and not list((tmp_path / "trial").iterdir())  # a trial writes nothing
    for wrong in (["fill"], ["landcover"], ["map", "--levels", "headline_25"], ["real", "--clf", "x.pt"], ["real", "--net", "x.pt"]):
        with pytest.raises(SystemExit):
            E.main([*wrong, "--name", "x", "--split", "train", "--jobs", "1", "--out", str(tmp_path)])
    capsys.readouterr()


def real_pair(site, d="2020-06-01", ref="2022-02-01", hide=None):
    s1, s2, valid = site["2022-02-01"]
    hide = box(valid.shape) if hide is None else hide
    return {"aoi": "a", "date": d, "level": "real", "s1": s1, "s2_in": np.where(hide[..., None], 0.45, s2).astype(np.float32), "target": s2, "valid": valid, "valid_in": valid,
            "hide": hide, "cloud": hide, "shadow": hide & False, "labels": None, "label_dir": "nowhere", "meta": {"t_ref": ref, "gap_days": 5}, "visible_floor": True}


def test_a_date_left_out_twice_is_counted_once(monkeypatch):
    """real: 2022-02-01 is both near the check image and later than the cloudy one; two earlier dates are still there to fill from."""
    from evaluation import multidate_eval as E
    from evaluation import real_cloud_eval as RC

    site = make_site()
    monkeypatch.setattr(RC, "load_pair_items", lambda *a, **k: [real_pair(site)])
    cfg = {"clfs": [], "levels": [], "threads": 1, "robust": False, "frame": "kept", "nets": [], "fills": ["gaussian", "regression", "regression_nosar"]}
    rows = {r["fill"]: r for r in E.real_site(("a", site, {}, cfg)) if r["fill"] != "cms"}
    assert set(rows) == {"regression", "regression_nosar", "regression_past"}
    assert rows["regression"]["blue_under_mask"] == pytest.approx(float((0.45 - site["2022-02-01"][1][..., 0])[box((72, 80))].mean()), abs=1e-4)
    assert rows["regression"]["refs"] == ["2020-02-01", "2018-02-01"] and rows["regression_past"]["model"]["psnr"] == pytest.approx(rows["regression"]["model"]["psnr"])


def test_the_networks_fill_the_same_pixels_as_the_other_fills(monkeypatch):
    from evaluation import multidate_eval as E
    from evaluation import real_cloud_eval as RC
    from fusion import eval_fusion as EF
    from fusion import train_fusion as TF

    site = make_site()
    items = [real_pair(site), real_pair(site, d="2020-07-01")]
    monkeypatch.setattr(RC, "load_pair_items", lambda folder, *a, **k: items if folder == "pairs of the training sites" else [])
    monkeypatch.setattr(EF, "load_fusion_model", lambda path, device: (path, {"norm": path}))
    monkeypatch.setattr(TF, "_predict_scene", lambda model, norm, s1, s2, valid, hide, device: items[0]["target"] + {"good": 0.001, "bad": 0.1}[model])
    cfg = {"threads": 1, "frame": "kept", "networks": {"study_s0": "good", "v2_away_s0": "bad"}, "pairs": "pairs of the training sites"}
    rows = E.networks_site(("a", site, {}, cfg))
    assert [(r["fill"], r["date"]) for r in rows] == [(n, d) for n in ("study_s0", "v2_away_s0") for d in ("2020-06-01", "2020-07-01")]
    assert rows[0]["model"]["psnr"] == pytest.approx(EF.psnr_from_mse(1e-6), abs=0.01) and rows[2]["model"]["psnr"] == pytest.approx(EF.psnr_from_mse(1e-2), abs=0.01)
    ours = next(r for r in E.real_site(("a", site, {}, {**cfg, "clfs": [], "robust": False, "nets": []})) if r["fill"] == "regression")
    assert ours["gaussian_fill"]["psnr"] == pytest.approx(rows[0]["gaussian_fill"]["psnr"])
    assert E.networks_site(("a", site, {}, {**cfg, "pairs": "elsewhere"})) == []


def test_fills_of_leaves_out_what_it_is_told_to():
    from evaluation import multidate_eval as E

    site = make_site()
    hide = box((72, 80))
    a = E.fills_of(site, "2022-02-01", hide, which=("regression",))["regression"]
    b = E.fills_of(site, "2022-02-01", hide, which=("regression",), exclude=("2020-02-01",), tag="_blind")
    assert list(b) == ["regression_blind"] and np.abs(a - b["regression_blind"]).max() > 0
    poisoned = {**site, "2020-02-01": (site["2020-02-01"][0] * 0, site["2020-02-01"][1] * 0 + 0.4, site["2020-02-01"][2])}
    c = E.fills_of(poisoned, "2022-02-01", hide, which=("regression",), exclude=("2020-02-01",))["regression"]
    np.testing.assert_array_equal(b["regression_blind"], c)
    first = E.fills_of(site, "2018-02-01", hide)
    assert "regression_past" not in first and "regression" in first


def test_the_other_dates_can_be_cloudy_too(monkeypatch):
    """--ref-cloud: a lower score, the same zero line, and not one pixel read from under the other dates' clouds."""
    from evaluation import multidate_eval as E

    monkeypatch.setattr(E, "_labels", lambda aoi, d, valid, *_: np.zeros(valid.shape, np.uint8))
    site = make_site()
    index = {d: i for i, d in enumerate(sorted(site))}
    cfg = {"nets": [], "fills": ["gaussian", "regression"], "levels": ["headline_25"], "threads": 1, "robust": False}

    def score(s, ref_cloud):
        return {(r["date"], r["fill"]): r["psnr"] for r in E.fill_site(("a", s, index, {**cfg, "ref_cloud": ref_cloud}))}

    clear, cloudy = score(site, None), score(site, "high_60")
    assert all(clear[d, "gaussian"] == cloudy[d, "gaussian"] for d in site)
    assert np.mean([clear[d, "regression"] - cloudy[d, "regression"] for d in site]) > 0.1
    q = "2020-02-01"
    s1, s2, valid = site[q]
    under = E.stray_cloud(valid.shape, index[q], "high_60")
    spoiled = {**site, q: (s1, np.where(under[..., None], 0.4, s2).astype(np.float32), valid)}
    again = score(spoiled, "high_60")
    assert all(again[k] == cloudy[k] for k in cloudy if k[0] != q)


def test_map_part_scores_old_and_updated_maps(monkeypatch):
    """evaluation part `map`: the old map alone, the classifier alone and both, on a site where one field changed."""
    from evaluation import classifier_benchmark as CB
    from evaluation import multidate_eval as E
    from evaluation import real_cloud_eval as RC
    from fusion import eval_fusion as EF
    from semantics import train_classifier as TC
    from semantics import updated_map as UM

    site = make_site()
    days = sorted(site)
    shape = site[days[0]][2].shape
    truth = {d: np.zeros(shape, np.uint8) for d in days}
    truth[days[-1]][20:50, 20:50] = 2  # new built-up ground on the last date
    soft = lambda lab, p: np.eye(5, dtype=np.float32)[lab] * (p - (1 - p) / 4) + (1 - p) / 4  # noqa: E731
    monkeypatch.setattr(E, "_labels", lambda aoi, d, valid, *_: truth[d])
    monkeypatch.setattr(UM, "known_probs", lambda aoi, d, valid, *_: soft(truth[d], 0.8))
    monkeypatch.setattr(RC, "load_pair_items", lambda *a, **k: [])
    monkeypatch.setattr(CB, "load_classifier", lambda p: {"model": None, "norm": None, "use_sar": True})
    sure = {"p": 0.999999}  # a classifier that is right everywhere, and says so
    monkeypatch.setattr(TC, "predict_logits", lambda *a, **k: np.log(soft(truth[days[-1]], sure["p"])))
    cfg = {"clfs": ["x/c06_s0.pt"], "levels": ["headline_25"], "threads": 1, "robust": False}
    monkeypatch.setattr(E.MD, "other_dates", lambda dates, d, past_only=False, **k: [q for q in sorted(dates, reverse=True) if q < d])
    rows = [r for r in E.map_site(("a", site, {d: i for i, d in enumerate(days)}, cfg)) if r["date"] == days[-1]]
    hm = EF.level_mask(shape, len(days) - 1, "headline_25")
    new = int((hm & (truth[days[-1]] == 2)).sum())
    by = {(r["scope"], r["map"]): r for r in rows}
    assert new > 50 and by["all", "copied"]["changes"] == by["all", "old"]["changes"] == [new, 0, 0, 0]
    assert by["all", "updated"]["changes"] == [new, new, new, new]  # two sure readings outweigh the old map
    s = E.summary_map(rows)["headline_25"]["all"]["maps"]
    assert s["updated"]["miou"] == 1 and s["updated"]["found"] == 1 and s["old"]["right"] is None and s["old"]["found"] == 0
    assert s["old"]["updated_minus"]["mean_diff"] > 0


def test_summary_of_the_expected_psnr_counts_the_misses():
    from evaluation import multidate_eval as E

    rows = [{"aoi": a, "date": d, "level": "headline_25", "scope": "all", "expected": p + miss, "psnr": p}
            for a, p in (("a", 20.0), ("b", 25.0), ("c", 30.0)) for d, miss in (("2018-02-01", 1.0), ("2020-02-01", -3.0))]
    rows.append({**rows[0], "expected": None})  # no other date there: not counted
    s = E.summary_expect(rows)["headline_25"]["all"]
    assert s["n"] == 6 and s["bias"]["mean"] == pytest.approx(-1) and s["miss"]["mean"] == pytest.approx(2)
    assert s["within"] == pytest.approx(0.5) and s["margin"] == MD.MARGIN_DB  # 1 dB off counts, 3 dB off does not
    assert s["guess"] == pytest.approx((7.5 + 0 + 7.5) / 3) and s["r"] > 0.8


def test_neighbour_part_scores_a_day_that_is_known(monkeypatch):
    """near: today is a clear image under a drawn cloud, and the cloudy image of the same days helps as far as it is open."""
    from evaluation import multidate_eval as E
    from evaluation import real_cloud_eval as RC

    s1, s2, valid, _, _, _, near = neighbour_site()
    site = {d: v for d, v in make_site(h=120, w=130).items() if d != "2022-02-01"}
    cloudy = box(valid.shape, 0, 120, 0, 60)

    def pair(t, ref, img):
        return {"aoi": "a", "date": t, "s1": s1, "s2_in": np.where(cloudy[..., None], 0.45, img).astype(np.float32), "target": s2, "valid": valid,
                "valid_in": valid, "hide": cloudy, "cloud": cloudy, "shadow": cloudy & False, "labels": None, "meta": {"t_ref": ref, "gap_days": -5}}

    items = [pair("2022-02-06", "2022-02-01", near), pair("2022-05-02", "2022-04-27", near)]
    monkeypatch.setattr(RC, "load_pair_items", lambda *a, **k: items)
    cfg = {"levels": ["high_60"], "threads": 1, "robust": False, "frame": "kept", "across": True}
    rows = E.near_site(("a", site, {"2018-02-01": 0, "2020-02-01": 1}, cfg))
    first = {r["fill"]: r for r in rows if r["date"] == "2022-02-06"}
    assert set(first) == {"gaussian", "far", "far_near", "near", "copied", "across"} and first["far"]["days"] == 5
    assert first["far"]["dates"] == ["2020-02-01", "2018-02-01"] and 0 < first["far"]["shown"] < 1
    assert first["far_near"]["psnr_shown"] > first["far"]["psnr_shown"] + 3 and first["far_near"]["psnr_not"] == first["far"]["psnr_not"]
    assert first["copied"]["psnr_shown"] < first["far_near"]["psnr_shown"] and first["across"]["days"] == 90
    t = E.summary_near(rows)["high_60"]
    f = t["fills"]["far_near"]
    assert f["lead_shown"]["mean"] > 3 and f["lead_not"]["mean"] == 0 and f["lead"]["better"] == f["lead"]["n"] == 2
    assert [(b["from"], b["to"], b["n"]) for b in t["by_days"]] == [(0, 10, 2), (61, 200, 2)]
    items[0]["s2_in"] = np.where(cloudy[..., None], 0.02, items[0]["s2_in"]).astype(np.float32)  # under its own cloud: never read
    again = {r["fill"]: r for r in E.near_site(("a", site, {"2018-02-01": 0, "2020-02-01": 1}, cfg)) if r["date"] == "2022-02-06"}
    assert again["far_near"]["psnr"] == first["far_near"]["psnr"]


def test_several_part_compares_the_clearest_with_all_of_them(monkeypatch):
    from evaluation import multidate_eval as E
    from evaluation import real_cloud_eval as RC

    s1, s2, valid, _, _, _, near = neighbour_site()
    rng = np.random.default_rng(5)
    grainy = lambda x: np.clip(x + rng.normal(0, 0.03, x.shape), 0, 0.5).astype(np.float32)  # noqa: E731
    site = {d: v for d, v in make_site(h=120, w=130).items() if d != "2022-02-01"}
    cloudy = box(valid.shape, 0, 120, 0, 30)
    pair = lambda t, ref: {"aoi": "a", "date": t, "s1": s1, "s2_in": np.where(cloudy[..., None], 0.45, grainy(near)).astype(np.float32),  # noqa: E731
                           "target": grainy(near), "valid": valid, "valid_in": valid, "hide": cloudy, "meta": {"t_ref": ref}}
    monkeypatch.setattr(RC, "load_pair_items", lambda *a, **k: [pair("2022-02-06", "2022-02-01"), pair("2022-02-11", "2022-02-16"), pair("2023-02-06", "2023-02-01")])
    cfg = {"levels": ["high_60"], "threads": 1, "robust": False, "frame": "kept"}
    rows = [r for i in range(2) for r in E.several_site(("a", site, {}, {**cfg, "shard": (i, 2)}))]
    assert {r["today"] for r in rows} == {"2022-02-01", "2022-02-06", "2022-02-11", "2022-02-16"}  # those of 2023 have one neighbour each
    assert len(rows) == 4 * 3 * 3 and len({(r["today"], r["cloud"], r["fill"]) for r in rows}) == len(rows)
    first = next(r for r in rows if r["today"] == "2022-02-06")
    assert first["near"] == {"2022-02-01": 5, "2022-02-16": 10, "2022-02-11": 5}  # the clearest first, then the nearest
    t = E.summary_several(rows)["high_60"]
    assert len(t["images"]) == 4 and all(i["lead"] > 0 and i["better"] == i["clouds"] == 3 for i in t["images"])
    assert t["fills"]["far"] < t["fills"]["one"] < t["fills"]["all"] and set(t["told_off_by"]) == {"far", "one", "all"}


def test_claims_get_the_verdicts_of_the_studys_rule(monkeypatch, tmp_path):
    from evaluation import multidate_claims as MC
    from evaluation import multidate_eval as E

    keys = [(f"s{i}", d) for i in range(6) for d in ("2020-02-01", "2022-02-01")]
    rng = np.random.default_rng(0)
    base = {k: 20 + rng.normal() for k in keys}
    row = lambda k, fill, lead, **more: {"aoi": k[0], "date": k[1], "level": "headline_25", "fill": fill, "psnr": base[k] + lead + 0.05 * rng.normal(), **more}  # noqa: E731
    fills = [r for k in keys for r in (row(k, "gaussian", 0), row(k, "regression", 6), row(k, "regression_nosar", 5.99))]
    grid = lambda good: [[good, 100 - good], [100 - good, good]]  # noqa: E731
    five = lambda good: np.pad(np.array(grid(good)), (0, 3)).tolist()  # noqa: E731
    land = [{"aoi": a, "date": d, "level": "headline_25", "fill": f, "clf": f"c06_p2_balanced_s{s}", "cm": five(g)} for a, d in keys for s in (0, 1) for f, g in (("regression", 90), ("nofill", 60))]
    for name, rows in (("fill_T5", fills), ("landcover_T5", land)):
        (tmp_path / f"{name}_val.json").write_text(json.dumps({"rows": rows}), encoding="utf-8")
    monkeypatch.setattr(E, "study_rows", lambda *a: {(*k, "headline_25"): (base[k] + 1, None, base[k]) for k in keys})
    monkeypatch.setattr(E, "saved_real", dict)
    got = MC.claims(str(tmp_path))
    assert set(got) == {"drawn clouds, 25%", "land cover (mIoU against Dynamic World)"}  # nothing is claimed without its file
    drawn = {r["name"]: (r["verdict"], round(r["mean_diff"], 1)) for r in got["drawn clouds, 25%"]}
    assert drawn["multi-date fill vs Gaussian fill"] == ("real", 6.0) and drawn["multi-date fill vs the study's fill (mean of its 3 seeds)"] == ("real", 5.0)
    assert drawn["multi-date fill with radar vs without"][0] != "real" and len(drawn) == 3
    (after,) = got["land cover (mIoU against Dynamic World)"]
    assert after["verdict"] == "real" and after["n"] == 12
    MC.main(["--logs", str(tmp_path)])
    saved = json.loads((tmp_path / "claims_val.json").read_text(encoding="utf-8"))
    assert saved["split"] == "val" and saved["families"]["drawn clouds, 25%"][0]["verdict"] == "real"
    assert "**real**" in (tmp_path / "claims_val.md").read_text(encoding="utf-8")


def test_real_clouds_at_the_training_sites_decide_what_was_fixed_beforehand(monkeypatch, tmp_path, capsys):
    from evaluation import change_story_eval as SE
    from evaluation import multidate_claims as MC

    rng = np.random.default_rng(0)
    keys = [(f"s{i:02d}", d) for i in range(12) for d in ("2020-02-01", "2022-02-01")]
    base = {k: 20 + rng.normal() for k in keys}
    row = lambda k, fill, lead: {"aoi": k[0], "date": k[1], "fill": fill, "model": {"psnr": base[k] + lead + 0.02 * rng.normal()}, "gaussian_fill": {"psnr": base[k]},  # noqa: E731
                                 "visible_floor": {"psnr": base[k] + 4}, "scene_hide_frac": 0.5, "gap_days": -5, "refs": ["2018-02-01", "2016-02-01"],
                                 "blue_under_mask": 0.2 if k[0] < "s09" else 0.01}
    five = lambda good: np.pad(np.array([[good, 100 - good], [100 - good, good]]), (0, 3)).tolist()  # noqa: E731
    monkeypatch.setattr(SE, "regions", lambda: {a: "east" if a < "s06" else "west" for a, _ in keys})

    def write(curved, after):
        cms = [{"aoi": a, "date": d, "fill": "cms", "hidden": {f"{w}|trained:{c}": five(g) if (a, d) != keys[0] else np.zeros((5, 5)).tolist() for c in ("b0_s0", "b0_s1", "study_s0") for w, g in (("fusion:regression", after), ("fusion:regression_nosar", 10), ("nofill", 70))}} for a, d in keys]
        files = {"real_T5": [r for k in keys for r in (row(k, "regression", 5 + curved), row(k, "regression_nosar", 5 + curved))] + cms, "real_T2": [row(k, "regression", 5) for k in keys],
                 "networks_T5": [row(k, f"{n}_s{s}", v + s) for k in keys for n, v in (("study", 1), ("study_away", -1), ("v2_away", 0)) for s in range(3)],
                 "expect_T5": [{"aoi": a, "date": d, "scope": s, "expected": base[a, d] + 8, "psnr": base[a, d] + 5} for a, d in keys for s in ("all", "past")]}
        for name, rows in files.items():
            (tmp_path / f"{name}_train.json").write_text(json.dumps({"rows": rows}), encoding="utf-8")

    write(curved=0.3, after=90)
    MC.main(["--logs", str(tmp_path), "--split", "train"])
    saved = json.loads((tmp_path / "claims_train.json").read_text(encoding="utf-8"))
    fills = {r["id"]: r for r in saved["families"]["fills"]}
    assert saved["split"] == "train" and list(saved["families"]) == ["fills", "land cover (mIoU against Dynamic World)"]  # nothing is claimed without its file
    assert fills["gaussian"]["mean_diff"] == pytest.approx(5.3, abs=0.05) and fills["study"]["mean_diff"] == pytest.approx(3.3, abs=0.05)  # 1, 2 and 3 dB: the mean of the runs
    assert fills["gaussian"]["a"] - fills["gaussian"]["b"] == pytest.approx(fills["gaussian"]["mean_diff"]) and fills["gaussian"]["scenes_ahead"] == fills["gaussian"]["n"] == 24
    assert fills["study_away"]["mean_diff"] == pytest.approx(0, abs=0.05) and fills["curved"]["verdict"] == "real" and fills["radar"]["verdict"] in ("noise", "suggestive")
    after, _ = saved["families"]["land cover (mIoU against Dynamic World)"]
    assert [(r["id"], r["n"]) for r in saved["families"]["land cover (mIoU against Dynamic World)"]] == [("map", 23), ("map_study", 23)]  # one scene has no labels
    assert after["site_mean"] == pytest.approx(after["mean_diff"]) and "site_mean" not in fills["gaussian"]  # every site has the same matrices here
    assert saved["decisions"] == {"the web app goes back to the straight fit for real clouds": False, "the map after the fill beats the open gap": True}
    assert "training sites" in (tmp_path / "claims_train.md").read_text(encoding="utf-8")
    more = saved["described"]
    lead = {k: round(v["mean"], 1) for k, v in more["differences"].items()}
    assert lead["the fill's own estimate vs what is measured"] == 3 and lead["the same vs the study's network without it"] == 1
    assert lead["multi-date fill vs the visible ground itself, one day against the other"] == pytest.approx(1.3) and "earlier dates only vs Gaussian fill" not in lead  # no such rows
    assert {k: v["n"] for k, v in more["gain over the Gaussian fill"]["under the mask"].items()} == {"a cloud one can see": 18, "thin haze or nothing": 6}
    assert more["sites behind the Gaussian fill"] == []
    assert more["gain over the Gaussian fill"]["region"].keys() == {"east", "west"} and more["gain over the Gaussian fill"]["other dates"]["2"]["n"] == 24
    write(curved=-0.3, after=60)
    assert MC.decisions(MC.claims_train(str(tmp_path))) == {"the web app goes back to the straight fit for real clouds": True, "the map after the fill beats the open gap": False}
    write(curved=-0.05, after=70)  # behind, but by less than what counts; and no better than the open gap
    assert not any(MC.decisions(MC.claims_train(str(tmp_path))).values())
    lost = [r if r["fill"] == "cms" or r["aoi"] != "s03" else row((r["aoi"], r["date"]), r["fill"], -2) for r in json.loads((tmp_path / "real_T5_train.json").read_text(encoding="utf-8"))["rows"]]
    (tmp_path / "real_T5_train.json").write_text(json.dumps({"rows": [{**r, "aoi": "thar_dunes"} if r["aoi"] == "s03" else r for r in lost]}), encoding="utf-8")
    monkeypatch.setattr(SE, "regions", lambda: {**{a: "east" for a, _ in keys}, "thar_dunes": "west"})
    (behind,) = MC.described_train(str(tmp_path))["sites behind the Gaussian fill"]
    assert (behind["aoi"], behind["cover"]) == ("thar_dunes", "Bare Land") and behind["mean"] == pytest.approx(-2, abs=0.05) and behind["share"] > 0.9
    capsys.readouterr()


def test_the_curved_fit_is_held_against_the_straight_one_in_three_places(monkeypatch, tmp_path):
    from evaluation import multidate_claims as MC
    from evaluation import multidate_eval as E

    logs, more = tmp_path / "multidate", tmp_path / "more"
    logs.mkdir()
    more.mkdir()
    monkeypatch.setattr(E, "study_rows", dict)
    monkeypatch.setattr(E, "saved_real", dict)
    rng = np.random.default_rng(0)
    row = lambda i, fill, v: {"aoi": f"s{i}", "date": "2020-02-01", "level": "headline_25", "fill": fill, "psnr": v}  # noqa: E731
    write = lambda p, rows: p.write_text(json.dumps({"rows": rows}), encoding="utf-8")  # noqa: E731
    base = [20 + rng.normal() for _ in range(20)]
    write(logs / "fill_T2_val.json", [row(i, f, base[i] + v) for i in range(6) for f, v in (("gaussian", 0), ("regression", 6))])
    write(logs / "fill_T5_val.json", [row(i, f, base[i] + v) for i in range(6) for f, v in (("gaussian", 0), ("regression", 6.3 + 0.01 * i))])
    write(more / "fills_curved.json", [row(i, f, base[i] + v + 0.1 * rng.normal()) for i in range(20) for f, v in (("multidate", 4), ("curved", 5))])
    got = {r["id"]: r for r in MC.claims(str(logs))["the curved fit against the straight one"]}
    assert set(got) == {"curved_fresh", "curved_val"} and all(r["family_size"] == 2 for r in got.values())  # real clouds not scored yet
    assert got["curved_fresh"]["verdict"] == "real" and got["curved_fresh"]["aoi"]["n_aois"] == 20
    assert got["curved_val"]["mean_diff"] == pytest.approx(0.325)


def test_copied_map_closes_its_holes():
    from evaluation import multidate_eval as E

    a, b = np.array([[0, 255, 255, 1]], np.uint8), np.array([[3, 2, 255, 3]], np.uint8)
    np.testing.assert_array_equal(E._copied([a, b]), [[0, 2, 0, 1]])  # the next date, then the most frequent class
    assert E._changes(np.array([[2, 2, 2, 1]]), np.array([[2, 2, 0, 255]]), np.array([[0, 2, 0, 0]]), np.ones((1, 4), bool)) == [1, 1, 2, 1]


def test_clouds_of_the_other_dates_lie_anywhere():
    from evaluation import multidate_eval as E
    from fusion import eval_fusion as EF

    shape = (60, 60)
    drawn = np.mean([EF.level_mask(shape, i, "headline_25") for i in range(150)], 0)
    stray = np.mean([E.stray_cloud(shape, i, "headline_25") for i in range(150)], 0)
    assert abs(drawn.mean() - stray.mean()) < 1e-6  # the same clouds, moved
    ratio = lambda p: p[24:36, 24:36].mean() / p[:12, :12].mean()  # noqa: E731
    assert ratio(drawn) > 5 and 0.6 < ratio(stray) < 1.6
    np.testing.assert_array_equal(E.stray_cloud(shape, 7, "high_60"), E.stray_cloud(shape, 7, "high_60"))


def test_summary_pairs_scenes_and_splits_changed_ground(monkeypatch):
    from evaluation import multidate_eval as E

    monkeypatch.setattr(E, "study_rows", lambda *_: {})
    rows = []
    for aoi in ("a", "b", "c"):
        for d in ("2018-02-01", "2020-02-01"):
            for fill, up in (("gaussian", 0.0), ("regression", 6.0)):
                rows.append({"aoi": aoi, "date": d, "level": "headline_25", "fill": fill, "psnr": 20.0 + up, "ssim_composite": 0.5 + up / 20,
                             "sam_deg": 5.0, "mse_changed": 0.01 / (2 if up else 1), "n_changed": 100, "mse_same": 0.01 / (4 if up else 1), "n_same": 900})
    s = E.summary_fill(rows)["headline_25"]
    r = s["fills"]["regression"]
    assert s["n"] == 6 and abs(r["gain"]["mean"] - 6) < 1e-9 and set(r["gain"]["sites"]) == {"a", "b", "c"}
    assert abs(r["gain_changed"] - 3.01) < 0.01 and abs(r["gain_same"] - 6.02) < 0.01
