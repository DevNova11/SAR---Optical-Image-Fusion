"""The land-cover classifier's second recipe (semantics/train_soft.py) and the comparison it is judged by (evaluation/recipe_eval.py)."""
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

torch = pytest.importorskip("torch")

from evaluation import recipe_eval as RE  # noqa: E402
from semantics import train_soft as T  # noqa: E402

SIDE = 40


def _scene(seed=0):
    """Two halves, water and trees, that any network can tell apart."""
    rng = np.random.default_rng(seed)
    left = np.zeros((SIDE, SIDE), bool)
    left[:, : SIDE // 2] = True
    s2 = np.where(left[..., None], [.06, .05, .04, .02], [.03, .05, .03, .35]) + rng.normal(0, .004, (SIDE, SIDE, 4))
    s1 = np.where(left[..., None], [-20., -27.], [-8., -14.]) + rng.normal(0, .5, (SIDE, SIDE, 2))
    seen = np.ones((SIDE, SIDE), bool)
    seen[:3] = False
    soft = np.where(left[..., None], [.05, .1, .05, .1, .7], [.7, .1, .05, .1, .05]).astype(np.float32) * seen[..., None]
    hard = np.where(seen, soft.argmax(-1), 255).astype(np.uint8)
    return s1.astype(np.float32), np.clip(s2, 0, 1).astype(np.float32), seen, hard, soft


# ================================================================ what is learned from
def test_the_answers_are_dynamic_worlds_shares_and_leave_out_what_it_did_not_see(monkeypatch):
    dw = np.zeros((4, 4, 9), np.float32)
    dw[..., 1] = .6  # trees
    dw[..., 0] = .2  # water
    dw[0, 0] = 0  # nothing said here
    dw[1, 1] = [.21, .2, .2, .0, .2, .0, .19, .0, .0]  # said, but sure of nothing
    dw[2, 2] = np.nan
    monkeypatch.setattr(T, "load_dw_probs", lambda *a: dw)
    seen = np.ones((4, 4), bool)
    seen[3] = False
    hard, soft = T.answers("somewhere", "2024-01-01", seen)
    assert soft.dtype == np.float32 and hard.dtype == np.uint8
    assert soft[0, 1].sum() == pytest.approx(1) and soft[0, 1].max() == pytest.approx(.75) and hard[0, 1] == soft[0, 1].argmax()
    for r, c in ((0, 0), (2, 2), (3, 1)):
        assert hard[r, c] == T.IGNORE_INDEX and not soft[r, c].any()
    # an unsure pixel teaches its shares, though it has no class
    assert hard[1, 1] == T.IGNORE_INDEX and soft[1, 1].sum() == pytest.approx(1)
    monkeypatch.setattr(T, "load_dw_probs", lambda *a: None)
    assert T.answers("somewhere", "2024-01-01", seen) is None


def test_another_days_light_keeps_shape_type_and_range_and_repeats_with_its_seed():
    s1, s2, *_ = _scene()
    same = T.jittered(s1, s2, np.random.default_rng(1), 0)
    assert same[0] is s1 and same[1] is s2
    a, b = (T.jittered(s1, s2, np.random.default_rng(5), 1.0) for _ in range(2))
    for x, y, raw in zip(a, b, (s1, s2)):
        np.testing.assert_array_equal(x, y)
        assert x.shape == raw.shape and x.dtype == np.float32 and not np.array_equal(x, raw)
    many = [T.jittered(s1, s2, np.random.default_rng(i), 1.0) for i in range(200)]
    assert all(m[1].min() >= 0 and m[1].max() <= 1 for m in many)
    light = np.array([m[1][20, 30, 3] for m in many]) / s2[20, 30, 3]
    assert abs(np.median(light) - 1) < .05 and .05 < light.std() < .25
    radar = np.array([m[0].mean() for m in many]) - s1.mean()
    assert abs(radar.mean()) < .3 and .5 < radar.std() < 2


def test_a_batch_carries_the_three_things_the_loss_needs():
    store = {("a", "2024-01-01"): _scene(0), ("a", "2024-02-01"): _scene(1)}
    norm = T.compute_norm_stats({k: v[:3] for k, v in store.items()})
    sampler = T.ClassBalancedSampler(store, sorted(store), 16, seed=0)
    x, soft, hard = T.make_batch(store, sampler, norm, np.random.default_rng(0), 16, 6, 1.0, 1.0)
    assert x.shape == (6, T.IN_CH, 16, 16) and soft.shape == (6, 5, 16, 16) and hard.shape == (6, 16, 16)
    known = hard != T.IGNORE_INDEX
    assert torch.equal(soft.argmax(1)[known], hard[known])  # turned the same way
    assert not soft.sum(1)[~known].any()


def _felled(scene):
    """The same place later: the lower half of its trees is under water."""
    s1, s2, seen, hard, soft = (a.copy() for a in scene)
    part = np.s_[SIDE // 2 :, SIDE // 2 :]
    for a in (s1, s2, hard, soft):
        a[part] = a[SIDE // 2 :, : SIDE // 2]
    return s1, s2, seen, hard, soft


def test_places_of_change_come_from_every_site_that_has_some():
    a = _scene(0)
    store = {("few", "2020-01-01"): _scene(3), ("few", "2021-01-01"): _scene(4), ("one", "2020-01-01"): _scene(5),
             ("some", "2020-01-01"): a, ("some", "2021-01-01"): _felled(a), ("some", "2022-01-01"): _felled(a)}
    store["few", "2021-01-01"][3][20, 25:30] = 4  # five pixels: noise
    c = T.ChangeSampler(store, 16, per_pair=50)
    assert c.sites == ["some"] and T.ChangeSampler(store, 16, least=5).sites == ["few", "some"]
    rng, seen = np.random.default_rng(0), set()
    for _ in range(200):
        d1, d2, y, x = c.draw(rng, store, 16)
        seen.add((d1[1], d2[1]))
        assert d1[0] == d2[0] == "some" and 0 <= y <= SIDE - 16 and 0 <= x <= SIDE - 16
        assert (store[d1][3][y : y + 16, x : x + 16] != store[d2][3][y : y + 16, x : x + 16]).any()
    # the two later dates look the same, so no pair of theirs; the others in both orders
    assert seen == {(p, q) for p in ("2020-01-01", "2021-01-01", "2022-01-01") for q in ("2020-01-01", "2021-01-01", "2022-01-01") if (p == "2020-01-01") != (q == "2020-01-01")}
    assert c.partner(("one", "2020-01-01"), rng) == ("one", "2020-01-01") and c.partner(("few", "2020-01-01"), rng) == ("few", "2021-01-01")
    assert T.ChangeSampler({k: v for k, v in store.items() if k[0] == "one"}, 16).draw(rng, store, 16) is None


def test_the_second_half_of_a_batch_shows_the_same_ground():
    a = _scene(0)
    store = {("some", "2020-01-01"): a, ("some", "2021-01-01"): _felled(a)}
    norm = T.compute_norm_stats({k: v[:3] for k, v in store.items()})
    sampler, changes = T.ClassBalancedSampler(store, sorted(store), 16, seed=0), T.ChangeSampler(store, 16)
    x, soft, hard, shown = T.make_pairs(store, sampler, changes, norm, np.random.default_rng(0), 16, 12, 0.0, 0.0)
    assert x.shape == (12, T.IN_CH, 16, 16) and soft.shape == (12, 5, 16, 16) and hard.shape == shown.shape == (12, 16, 16) and shown.dtype == torch.bool
    same = hard[:6] == hard[6:]
    stays = same[:, None].expand(-1, T.IN_CH, -1, -1)
    assert torch.equal(x[:6][stays], x[6:][stays]) and (~same).any(-1).any(-1)[1::2].all()  # every other place is one of change
    assert torch.equal(shown, x[:, -1] > 0) and torch.equal(shown[:6], shown[6:])
    # clouds and light are each date's own
    x, _, _, shown = T.make_pairs(store, sampler, changes, norm, np.random.default_rng(0), 16, 12, 1.0, 1.0)
    assert not torch.equal(shown[:6], shown[6:]) and torch.equal(shown, x[:, -1] > 0)


# ================================================================ how
def test_two_dates_should_differ_where_dynamic_world_does_and_nowhere_else():
    hard = torch.tensor([[[0, 0, 4, T.IGNORE_INDEX]], [[0, 4, 4, 0]]])  # one place, two dates: same, changed, same, unknown
    shown = torch.ones(2, 1, 4, dtype=torch.bool)
    say = lambda *c: 6 * torch.nn.functional.one_hot(torch.tensor(c), 5).T[None, :, None].float()  # noqa: E731
    loss = lambda first, last, seen=shown: T.pair_loss(torch.cat([say(*first), say(*last)]), hard, seen).item()  # noqa: E731
    right = loss((0, 0, 4, 0), (0, 4, 4, 0))
    assert 0 < right < .1
    assert loss((0, 0, 4, 0), (0, 4, 4, 3)) == pytest.approx(right)  # nobody knows about the last pixel
    assert loss((2, 1, 3, 0), (2, 3, 3, 0)) == pytest.approx(right, abs=1e-5)  # which classes they are is the other term's question
    assert loss((0, 0, 4, 0), (0, 0, 4, 0)) > 1 and loss((0, 0, 4, 0), (1, 4, 4, 0)) > 1  # missed; made up
    under = shown.clone()
    under[1, 0, 1] = False
    assert loss((0, 0, 4, 0), (0, 0, 4, 0), under) < .1  # what a cloud hides on one date is not asked for
    assert loss((0, 0, 4, 0), (0, 4, 4, 0), ~shown) == 0
    wild = (60 * torch.randn(2, 5, 1, 4, generator=torch.Generator().manual_seed(0))).requires_grad_()
    T.pair_loss(wild, hard, shown).backward()
    assert torch.isfinite(wild.grad).all() and wild.grad.abs().max() < 10


def test_the_soft_loss_is_least_at_the_shares_themselves_and_ignores_the_unknown():
    soft = torch.tensor([.5, .3, .1, .05, .05]).view(1, 5, 1, 1).repeat(1, 1, 2, 2)
    soft[..., 1, 1] = 0
    hard = torch.zeros(1, 2, 2, dtype=torch.long)
    hard[0, 1, 1] = T.IGNORE_INDEX
    right = torch.log(torch.tensor([.5, .3, .1, .05, .05])).view(1, 5, 1, 1).repeat(1, 1, 2, 2)
    best = T.loss_of(right, soft, hard, "soft", 0)
    assert best.item() == pytest.approx(-(np.array([.5, .3, .1, .05, .05]) * np.log([.5, .3, .1, .05, .05])).sum(), abs=1e-5)
    sure = right.clone()
    sure[:, 0] += 3
    assert T.loss_of(sure, soft, hard, "soft", 0) > best
    wild = right.clone()
    wild[..., 1, 1] = torch.tensor([9., -9, 4, 0, 1]).view(1, 5)
    for kind, dice in (("soft", 0), ("hard", 0), ("soft", .5), ("hard", .5)):
        assert T.loss_of(wild, soft, hard, kind, dice).item() == pytest.approx(T.loss_of(right, soft, hard, kind, dice).item())


def test_sharper_answers_lean_towards_the_likeliest_class():
    soft = torch.tensor([.5, .3, .2, 0, 0]).view(1, 5, 1, 1)
    hard = torch.zeros(1, 1, 1, dtype=torch.long)
    best = lambda power: (lambda q: q / q.sum())(soft[0, :, 0, 0] ** power)  # noqa: E731
    for power in (1.0, 2.0):
        at = lambda p: float(T.loss_of((p + 1e-9).log().view(1, 5, 1, 1), soft, hard, "soft", 0, power))  # noqa: E731, B023
        assert at(best(power)) < at(best(3 - power))  # least at its own shares, not at the other's
    assert best(2.0)[0] > .6
    assert float(T.loss_of(torch.zeros(1, 5, 1, 1), torch.zeros(1, 5, 1, 1), hard, "soft", 0, 2.0)) == 0  # nothing known, nothing learnt


def test_the_overlap_term_rewards_the_right_classes():
    hard = torch.tensor([[[0, 0, 4, 4]]])
    soft = torch.nn.functional.one_hot(hard, 5).permute(0, 3, 1, 2).float()
    good, bad = 8 * soft, 8 * soft.flip(3)
    plus = lambda z: (T.loss_of(z, soft, hard, "hard", 1.0) - T.loss_of(z, soft, hard, "hard", 0)).item()  # noqa: E731
    assert 0 <= plus(good) < .05 and plus(bad) > .5
    nothing = torch.full_like(hard, T.IGNORE_INDEX)
    assert torch.isfinite(T.loss_of(good, soft * 0, nothing, "soft", 1.0))


def test_the_average_follows_the_weights_and_can_be_switched_off():
    net = torch.nn.Sequential(torch.nn.Conv2d(1, 1, 1), torch.nn.BatchNorm2d(1))
    kept, last = T.Average(net, .9), T.Average(net, 0)
    start = net[0].weight.item()
    with torch.no_grad():
        net[0].weight += 1
        net[1].num_batches_tracked += 7
    kept.update(net), last.update(net)
    d = 2 / 11  # it follows quickly at first: min(0.9, (1 + n) / (10 + n))
    assert kept.state["0.weight"].item() == pytest.approx(d * start + (1 - d) * (start + 1))
    assert last.state["0.weight"].item() == pytest.approx(start + 1) and kept.state["1.num_batches_tracked"].item() == 7
    for _ in range(400):
        kept.update(net)
    assert kept.state["0.weight"].item() == pytest.approx(start + 1, abs=1e-4)


def test_the_learning_rate_rises_then_falls_to_nothing():
    v = [T.rate(i, 1000, 100) for i in range(1000)]
    assert v[0] == pytest.approx(.01) and max(v) == pytest.approx(1) and v[-1] < 1e-4
    assert all(a <= b for a, b in zip(v[:100], v[1:100])) and all(a >= b for a, b in zip(v[101:], v[102:]))


# ================================================================ on what
def test_only_training_sites_are_ever_read():
    from evaluation.change_story_eval import regions

    splits = json.load(open(os.path.join(ROOT, "evaluation", "splits.json"), encoding="utf-8"))
    assert T.sites_for() == sorted(splits["train"])
    of = regions()
    for r in sorted({of[s] for s in splits["train"]}):
        rest = T.sites_for(r)
        assert rest and set(rest) < set(splits["train"]) and all(of[s] != r for s in rest)
        assert len(rest) + sum(of[s] == r for s in splits["train"]) == len(splits["train"])
    with pytest.raises(SystemExit):
        T.sites_for("atlantis")


def test_the_drawn_sites_keep_away_from_the_region_left_out_and_the_fresh_ones_stay_fresh():
    from data_tools import more_sites as MS
    from evaluation.change_story_eval import regions

    if not os.path.exists(MS.LIST):
        pytest.skip("not drawn yet")
    sites, at = MS.read_list(), json.load(open(os.path.join(ROOT, "evaluation", "folds", "aoi_meta.json"), encoding="utf-8"))["aois"]
    learn = {n for n, s in sites.items() if s["role"] == "learn"}
    assert set(T.more_for()) == learn and len(learn) == 75
    of = regions()
    for r in sorted(set(of.values())):
        got = T.more_for(r)
        assert set(got) <= learn and len(got) >= 70
        assert all(MS.km((sites[n]["lat"], sites[n]["lon"]), (at[s]["lat"], at[s]["lon"])) >= 150 for n in got for s in at if of[s] == r)
    with pytest.raises(SystemExit):
        T.more_for("atlantis")


@pytest.fixture
def trained(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "WEIGHTS", str(tmp_path / "w"))
    monkeypatch.setattr(T, "LOGS", str(tmp_path / "l"))
    monkeypatch.setattr(T, "load_scenes", lambda aois, *a, **k: {(a, "2024-01-01"): _scene(i) for i, a in enumerate(aois[:2])})
    before = torch.get_num_threads()
    T.main(["--name", "tiny_s0", "--region", "gulf", "--iters", "80", "--batch", "4", "--patch", "24", "--base", "4", "--lr", "0.02", "--threads", "2"])
    torch.set_num_threads(before)
    return tmp_path


def test_a_trained_file_loads_where_the_old_ones_do_and_says_what_it_saw(trained):
    from evaluation.classifier_benchmark import load_classifier
    from semantics.train_classifier import predict_probs

    c = load_classifier(str(trained / "w" / "tiny_s0.pt"))
    log = json.load(open(trained / "l" / "tiny_s0.json", encoding="utf-8"))
    assert c["use_sar"] is True and c["cfg"]["left_out"] == "gulf" and c["cfg"]["sites"] == T.sites_for("gulf") == log["config"]["sites"]
    s1, s2, seen, hard, _ = _scene(9)
    p = predict_probs(c["model"], c["norm"], s1, s2, seen)
    assert p.shape == (SIDE, SIDE, 5) and np.allclose(p.sum(-1), 1, atol=1e-4)
    assert (p.argmax(-1) == hard)[seen].mean() > .9
    assert not [f for f in os.listdir(trained / "w") if f.endswith(".tmp")]
    with pytest.raises(SystemExit):  # a site it was trained on is no test of it
        RE.refuse_known_sites(c, c["cfg"]["sites"][0])
    RE.refuse_known_sites(c, "madikeri_forest_town")


def test_training_on_pairs_writes_the_same_kind_of_file_and_says_so(tmp_path, monkeypatch):
    from evaluation.classifier_benchmark import load_classifier

    monkeypatch.setattr(T, "WEIGHTS", str(tmp_path / "w"))
    monkeypatch.setattr(T, "LOGS", str(tmp_path / "l"))
    a = _scene(0)
    monkeypatch.setattr(T, "load_scenes", lambda aois, *_, **k: {(aois[0], "2020-01-01"): a, (aois[0], "2022-01-01"): _felled(a), (aois[1], "2020-01-01"): _scene(1)})
    before = torch.get_num_threads()
    small = ["--region", "gulf", "--iters", "60", "--patch", "24", "--base", "4", "--lr", "0.02", "--threads", "2", "--targets", "hard", "--ema", "0", "--jitter", "0"]
    T.main(["--name", "two_s0", "--batch", "4", "--pairs", "1", *small])
    with pytest.raises(SystemExit):
        T.main(["--name", "odd", "--batch", "5", "--pairs", "1", *small])
    torch.set_num_threads(before)
    log = json.load(open(tmp_path / "l" / "two_s0.json", encoding="utf-8"))
    c = load_classifier(str(tmp_path / "w" / "two_s0.pt"))
    assert c["cfg"]["pairs"] == log["config"]["pairs"] == 1.0 and len(log["loss_pairs"]) == len(log["loss"]) == 1 and 0 < log["loss_pairs"][0] < log["loss"][0]
    assert os.listdir(tmp_path / "w") == ["two_s0.pt"]


def test_learning_from_the_drawn_sites_as_well_is_written_down(tmp_path, monkeypatch):
    from data_tools import more_sites as MS

    monkeypatch.setattr(T, "WEIGHTS", str(tmp_path / "w"))
    monkeypatch.setattr(T, "LOGS", str(tmp_path / "l"))
    asked = []

    def scenes(aois, data_dir=T.DATA, shares=True):
        asked.append((data_dir, shares, list(aois)))
        return {(aois[0], "2024-01-01"): _scene(len(asked))}

    monkeypatch.setattr(T, "load_scenes", scenes)
    monkeypatch.setattr(T, "more_for", lambda region: ["more_x", "more_y"])
    exact = []
    monkeypatch.setattr(T, "norm_stats", lambda store, _f=T.norm_stats: exact.append(len(store)) or _f(store))
    before = torch.get_num_threads()
    small = ["--region", "gulf", "--iters", "4", "--batch", "2", "--patch", "24", "--base", "4", "--threads", "2", "--targets", "hard", "--ema", "0", "--jitter", "0"]
    T.main(["--name", "more_s0", "--more", *small])
    T.main(["--name", "plain_s0", *small])
    torch.set_num_threads(before)
    assert asked == [(T.DATA, False, T.sites_for("gulf")), (MS.OUT, False, ["more_x", "more_y"]), (T.DATA, False, T.sites_for("gulf"))]
    more, plain = (json.load(open(tmp_path / "l" / f"{n}_s0.json", encoding="utf-8"))["config"] for n in ("more", "plain"))
    assert exact == [2]  # with --more only: the runs before it keep the numbers they were trained with
    assert more["more"] and more["sites"] == T.sites_for("gulf") + ["more_x", "more_y"] and not plain["more"] and plain["sites"] == T.sites_for("gulf")


def test_the_statistics_hold_on_far_more_pixels_than_single_precision_can_count():
    from fusion.train_fusion import compute_norm_stats

    s1, s2, seen, hard, soft = _scene()
    store = {("a", str(i)): (s1 + i, s2, seen, hard, soft) for i in range(3)}
    got, old = T.norm_stats(store), compute_norm_stats({k: v[:3] for k, v in store.items()})
    assert set(got) == set(old) and all(np.allclose(got[k], old[k], rtol=1e-4) for k in old)  # the same on a few pixels
    big = np.full((3000, 3000, 2), -18.7, np.float32), np.full((3000, 3000, 4), 0.24, np.float32), np.ones((3000, 3000), bool), None, None
    many = T.norm_stats({("b", str(i)): big for i in range(5)})  # 45 million pixels
    assert np.allclose(many["s1_mean"], -18.7, atol=1e-5) and np.allclose(many["s2_mean"], .24, atol=1e-6) and max(many["s1_std"]) < 1e-2


def test_hard_targets_do_without_the_shares(monkeypatch):
    s1, s2, seen, hard, soft = _scene()
    monkeypatch.setattr(T, "load_store", lambda folder, aois: {("a", "2024-01-01"): (s1, s2, seen)})
    monkeypatch.setattr(T, "answers", lambda *a: (hard, soft))
    full, slim = T.load_scenes(["a"])["a", "2024-01-01"], T.load_scenes(["a"], shares=False)["a", "2024-01-01"]
    assert full[4] is soft and slim[4].shape == soft.shape and not slim[4].any() and slim[4].strides == (0, 0, 0)
    norm = {"s1_mean": [0, 0], "s1_std": [1, 1], "s2_mean": [0] * 4, "s2_std": [1] * 4}
    a, b = (T.cut(v, 2, 3, 24, norm, np.random.default_rng(5), .5, 0) for v in (full, slim))
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[2], b[2])  # the same patch to learn from


# ================================================================ against what
def test_a_recipe_stands_for_the_files_that_exist(tmp_path):
    for n in ("r_gulf_s0.pt", "r_gulf_s1.pt", "r_tn_coast_s0.pt"):
        (tmp_path / n).write_bytes(b"")
    both = str(tmp_path / "r_{region}_s{run}.pt")
    assert [os.path.basename(p) for p in RE.files_of(both, "gulf")] == ["r_gulf_s0.pt", "r_gulf_s1.pt"]
    assert [os.path.basename(p) for p in RE.files_of(both, "tn_coast")] == ["r_tn_coast_s0.pt"]
    assert RE.files_of(both, "northwest") == []
    one = str(tmp_path / "r_{region}_s0.pt")
    assert len(RE.files_of(one, "gulf")) == 1


def test_two_networks_read_together_only_when_both_exist(tmp_path):
    for n in ("a_gulf_s0.pt", "b_gulf_s0.pt", "a_gulf_s1.pt"):
        (tmp_path / n).write_bytes(b"")
    both = f"{tmp_path}/a_{{region}}_s{{run}}.pt&{tmp_path}/b_{{region}}_s{{run}}.pt"
    got = RE.files_of(both, "gulf")
    assert len(got) == 1 and [os.path.basename(p) for p in got[0].split("&")] == ["a_gulf_s0.pt", "b_gulf_s0.pt"]


def test_the_comparison_never_reads_a_site_its_network_knows():
    with pytest.raises(SystemExit):
        RE.main(["score", "--split", "test", "--recipes", "a=x_{region}.pt"])
    with pytest.raises(SystemExit, match="region by region"):
        RE.main(["score", "--split", "train", "--recipes", "a=semantics/weights/exp/c06_p2_balanced_s{run}.pt"])
    with pytest.raises(SystemExit, match="no weights"):
        RE.main(["score", "--split", "train", "--recipes", "a=nothing_{region}.pt"])


def test_every_recipe_is_judged_against_the_first_on_everything(tmp_path, monkeypatch):
    import json

    g = np.random.default_rng(0)
    rows = []
    for name, right in (("old", .7), ("new", .8)):
        for run in range(2):
            for i, aoi in enumerate("abcdef"):
                for on, _ in RE.ON:
                    if on == "change":
                        rows.append({"aoi": aoi, "on": on, "looks": name, "run": run, "changed": 300, "ap": right / 2 + .01 * i, "p_at_25": .5})
                        continue
                    for d in ("2020-01-01", "2022-01-01"):
                        cm = np.full((5, 5), (1 - right) * 250) + np.eye(5) * right * 1000 + g.integers(0, 9, (5, 5))
                        rows.append({"aoi": aoi, "date": d, "on": on, "looks": name, "run": run, "cm": cm.astype(int).tolist()})
    monkeypatch.setattr(RE, "OUT", str(tmp_path))
    (tmp_path / "compare_t_val.json").write_text(json.dumps({"recipes": {"old": "", "new": ""}, "rows": rows}), encoding="utf-8")
    RE.main(["claims", "--split", "val", "--name", "t"])
    got = json.load(open(tmp_path / "claims_t_val.json", encoding="utf-8"))["claims"]
    assert [c["id"] for c in got] == [f"new_{on}" for on, _ in RE.ON] and all(c["family_size"] == 6 for c in got)
    assert all(c["verdict"] == "real" and c["mean_diff"] > 0 and c["sites_ahead"] == c["n_sites"] == 6 for c in got)
    assert "new vs old, clear images" in (tmp_path / "claims_t_val.md").read_text(encoding="utf-8")


def test_the_change_table_averages_runs_then_sites():
    rows = [{"aoi": "a", "looks": "x", "ap": .2, "p_at_25": .4}, {"aoi": "a", "looks": "x", "ap": .4, "p_at_25": .6},
            {"aoi": "b", "looks": "x", "ap": .5, "p_at_25": .1}, {"aoi": "b", "looks": "y", "ap": None, "p_at_25": None}, {"aoi": "a", "looks": "y", "ap": .1, "p_at_25": .2}]
    text = RE.change_table(rows)
    x, y = text.splitlines()[2:]
    assert x.split() == ["x", "0.4000", "0.300", "2"] and y.split() == ["y", "0.1000", "0.200", "1"]
