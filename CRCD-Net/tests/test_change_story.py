"""The change reading (provenance/change_story.py), its scoring (evaluation/change_story_eval.py) and the Provenance page's
API on it, on an invented site whose changes are known. No data/ scene and no trained model is touched.

    python -I -m pytest -q tests/test_change_story.py
"""
import io
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from evaluation import change_story_eval as EV  # noqa: E402
from provenance import change_story as CS  # noqa: E402

LOGS = os.path.join(ROOT, "logs", "change_story")
FOREST, FARM, URBAN, BARE, WATER = range(5)
H = W = 64
DATES = ["2018-02-01", "2020-02-01", "2022-02-01", "2024-02-01"]
BUILT = (slice(10, 28), slice(6, 26))  # forest until 2020, urban from 2022 on
FLICKER = (slice(44, 56), slice(40, 56))  # water, but bare on 2020 only
OPTICAL = np.array([(.03, .05, .03, .34), (.05, .09, .07, .28), (.20, .21, .21, .24), (.24, .28, .33, .38), (.06, .05, .03, .02)], np.float32)
RADAR = np.array([(-9, -15), (-12, -19), (-5, -12), (-14, -22), (-22, -28)], np.float32)


def classes():
    """(4, H, W): what is on the ground of the invented site on each date"""
    c = np.full((4, H, W), FOREST)
    c[:, :, W // 2:] = WATER
    c[2:][(slice(None), *BUILT)] = URBAN
    c[1][FLICKER] = BARE
    return c


def scene(c, seed):
    g = np.random.default_rng(seed)
    return (RADAR[c] + g.normal(0, .6, (H, W, 2)).astype(np.float32), np.clip(OPTICAL[c] + g.normal(0, .006, (H, W, 4)).astype(np.float32), 0, 1))


def probabilities(c, right=0.8):
    return np.where(np.arange(5) == c[..., None], right, (1 - right) / 4).astype(np.float32)


# ================================================================ one pixel's dates
def test_a_switch_that_lasts_beats_a_label_that_flips_and_flips_back():
    c = np.array([[FOREST] * 4, [FOREST, FOREST, URBAN, URBAN], [FOREST, URBAN, FOREST, FOREST], [FOREST, FOREST, FOREST, URBAN]]).T[:, None]
    score, step, before, after = CS.read_story(probabilities(c))
    same, lasting, flicker, latest = score[0]
    assert same == 0 and step[0, 0] == 0 and before[0, 0] == after[0, 0] == FOREST
    assert lasting > latest > 0 and lasting > flicker
    assert (step[0, 1], before[0, 1], after[0, 1]) == (2, FOREST, URBAN)
    assert (step[0, 3], before[0, 3], after[0, 3]) == (3, FOREST, URBAN)


def test_the_evidence_grows_with_how_sure_the_maps_are_and_needs_two_dates():
    c = np.array([FOREST, FOREST, WATER, WATER])[:, None, None]
    s = [CS.read_story(probabilities(c, p))[0].item() for p in (.3, .5, .8, .97)]
    assert s == sorted(s) and s[0] > 0
    assert CS.read_story(probabilities(c[[0, -1]]))[1].item() == 1
    with pytest.raises(ValueError):
        CS.read_story(probabilities(c[:1]))


def test_a_story_is_never_better_without_its_switch():
    p = np.random.default_rng(0).dirichlet(np.ones(5), (5, 20, 20)).astype(np.float32)
    lp = np.log(p + CS.FLOOR)
    score, step, before, after = CS.read_story(p)
    assert (score >= 0).all() and ((before == after) == (step == 0)).all()
    rows, cols = np.nonzero(step)
    for r, k in list(zip(rows, cols))[:60]:  # by hand: the best split of this pixel
        s = lp[:, r, k]
        best = max(s[:t].sum(0).max() + s[t:].sum(0).max() for t in range(1, 5))
        assert score[r, k] == pytest.approx(best - s.sum(0).max(), abs=1e-4)


# ================================================================ the two images
def test_a_new_season_is_no_change_and_a_new_building_is():
    from fusion import multidate as MD

    c = classes()
    valid = np.ones((H, W), bool)
    valid[:3] = False
    (r1, o1), (r2, o2) = scene(c[0], 1), scene(c[3], 2)
    first, last = MD.date_layers(r1, o1, valid), MD.date_layers(r2 + 2.5, o2 * 1.25 + .02, valid)  # another light, wetter ground
    built = np.zeros((H, W), bool)
    built[13:25, 9:23] = True
    calm = valid & (c[0] == c[3])
    calm[7:31, 3:29] = False  # the blur carries the building a little further
    for sign in (CS.optical_change(first, last, valid), CS.radar_change(first, last, valid)):
        assert np.median(sign[valid]) == pytest.approx(1, abs=1e-3)
        assert sign[built].min() > 2 * np.quantile(sign[calm], .99)


def test_the_likelihood_rises_with_every_sign():
    x = CS.signs(np.array([0., 1, 3]), np.ones(3), np.ones(3))
    p = CS.likelihood(x)
    assert (np.diff(p) > 0).all() and 0 < p[0] < CS.BARS["more"] and p[2] > .7
    assert CS.likelihood(CS.signs(1., 4., 1.)) > CS.likelihood(CS.signs(1., 1., 1.)) < CS.likelihood(CS.signs(1., 1., 4.))


def test_the_site_is_read_right():
    c = classes()
    valid = np.ones((H, W), bool)
    valid[:2] = False
    read = CS.read_changes([scene(m, i) for i, m in enumerate(c)], probabilities(c), valid)
    changed = c[0] != c[3]
    assert not read.likelihood[~valid].any()
    assert read.likelihood[12:26, 8:24].min() > .5 and (read.step[BUILT] == 2).all() and (read.after[BUILT] == URBAN).all()
    far = valid & ~changed
    far[4:34, :32] = False
    assert read.likelihood[far].max() < CS.BARS["more"]  # also where the label flickered
    spots, rank = CS.patches(read, CS.BARS["balanced"], CS.MIN_PIXELS)
    assert len(spots) == 1 and (spots[0].before, spots[0].after, spots[0].step, spots[0].rank) == (FOREST, URBAN, 2, 1)
    s = spots[0]
    assert s.pixels == (rank == 1).sum() and s.expected == pytest.approx(read.likelihood[rank == 1].sum(), rel=1e-4)
    assert s.box[0] <= 10 and s.box[1] <= 6 and s.box[2] >= 27 and s.box[3] >= 25 and s.optical > 2 and s.radar > 2


def orchard():
    """the same site, but a field beside the building is read as trees from 2020 on"""
    c = classes()
    c[:, 34:60, 4:28], c[1:, 38:56, 8:24] = FARM, FOREST
    return c


def test_a_swap_between_crops_and_trees_can_be_left_out():
    c = orchard()
    valid = np.ones((H, W), bool)
    valid[:2] = False
    images, field = [scene(m, i) for i, m in enumerate(c)], (slice(41, 53), slice(11, 21))
    every, apart = CS.read_changes(images, probabilities(c), valid), CS.read_changes(images, probabilities(c), valid, swaps=False)
    assert (every.step[field] == 1).all() and (every.before[field] == FARM).all() and (every.after[field] == FOREST).all()
    assert apart.aside[field].all() and not apart.own[field].any() and (apart.before[field] == apart.after[field]).all()  # told as one class throughout,
    assert np.isin(apart.before[field], (FARM, FOREST)).all() and all((getattr(apart, k) == getattr(every, k))[~apart.aside].all() for k in ("before", "after", "step"))  # and only there
    assert apart.likelihood[field].max() < CS.BARS["more"] < CS.BARS["surer"] < every.likelihood[field].min()
    assert np.array_equal(apart.every, every.likelihood) and np.array_equal(every.every, every.likelihood) and not every.aside.any()  # what is left out, and how likely it was
    assert (apart.likelihood <= every.likelihood + 1e-6).all()  # nothing is added
    assert apart.likelihood[12:26, 8:24].min() > .5  # the building is still there
    kinds = lambda r: {(s.before, s.after) for s in CS.patches(r, CS.BARS["balanced"], CS.MIN_PIXELS)[0]}  # noqa: E731
    assert kinds(apart) == {(FOREST, URBAN)} and kinds(every) == {(FOREST, URBAN), (FARM, FOREST)}
    assert CS.is_swap(np.array([FARM, FOREST, FARM, FOREST]), np.array([FOREST, FARM, URBAN, FOREST])).tolist() == [True, True, False, False]


def test_a_pixel_shown_for_its_neighbours_sake_takes_their_name():
    p = np.zeros((20, 20))
    p[5:15, 5:15] = .8
    c = _story(p, np.where(np.arange(20) < 8, 0, 3)[None].repeat(20, 0))
    c.aside[14, 5:15], c.before[14, 5:15], c.after[14, 5:15], c.step[14, 5:15] = True, FARM, FARM, 0  # a swap among them that was left out
    spots, rank = CS.patches(c, .3, 15)
    before, after, step = CS.named(c, spots, rank)
    inside = rank == 1
    assert (step[inside] == 3).all() and (after[inside] == URBAN).all() and (before[inside] == FOREST).all()
    assert (step[:4, 8:] == 3).all() and not step[:4, :8].any()  # elsewhere: its own switch, or none


# ================================================================ hotspots
def _story(p, step=1, before=FOREST, after=URBAN, valid=None):
    full = lambda v: np.broadcast_to(np.asarray(v), p.shape).astype(np.int16)  # noqa: E731
    one = np.ones(p.shape, np.float32)
    none = np.zeros(p.shape, bool)
    return CS.ChangeStory(p.astype(np.float32), full(step), full(before), full(after), one, one, one, np.ones(p.shape, bool) if valid is None else valid, none, none.astype(np.float32))


def test_hotspots_are_ordered_by_expected_change_and_small_ones_are_left_out():
    p = np.zeros((40, 60))
    p[2:8, 2:8] = .9  # 36 px, 32.4 expected
    p[20:30, 10:20] = .4  # 100 px, 40 expected
    p[35:37, 40:45] = .95  # 10 px: too small
    p[8, 8] = .9  # touches the first one by a corner
    spots, rank = CS.patches(_story(p), .3, 15)
    assert [(s.rank, s.pixels) for s in spots] == [(1, 100), (2, 37)]
    assert rank[25, 15] == 1 and rank[8, 8] == 2 and rank[36, 42] == 0 and rank.max() == 2
    assert [s.pixels for s in CS.patches(_story(p), .5, 15)[0]] == [37]
    assert CS.patches(_story(p), .97, 15) == ([], pytest.approx(np.zeros(p.shape)))


def test_a_hotspot_is_named_after_what_most_of_it_did():
    p = np.zeros((20, 20))
    p[5:15, 5:15] = .8
    step, after = np.ones((20, 20), int), np.full((20, 20), URBAN)
    after[5:8], step[8:12] = BARE, 3  # 30 px became bare; of the 70 urban ones 40 are first seen on date 3
    step[14, 5:15] = 0  # shown because of its neighbours
    c = _story(p, step, after=after)
    c.after[14] = c.before[14]
    (s,), _ = CS.patches(c, .3, 15)
    assert (s.before, s.after, s.step) == (FOREST, URBAN, 3) and s.share == pytest.approx(60 / 90)
    assert CS.patches(_story(p, 0, after=FOREST), .3, 15)[0] == []  # nothing switched: nothing to tell


# ================================================================ the scores
def test_average_precision_is_the_usual_one_also_with_ties():
    from sklearn.metrics import average_precision_score

    g = np.random.default_rng(3)
    truth = g.random(4000) < .1
    for score in (truth + g.normal(0, 1, 4000), np.round(truth + g.normal(0, 1, 4000)), np.zeros(4000)):
        assert EV.average_precision(score, truth) == pytest.approx(average_precision_score(truth, score), abs=1e-9)
    assert EV.average_precision(score, np.zeros(4000, bool)) is None and EV.precision_at(score, np.zeros(4000, bool)) is None
    s, t = np.array([9, 8, 7, 6, 5, 4.]), np.array([1, 0, 1, 0, 1, 1], bool)
    assert EV.precision_at(s, t, .25) == 1 and EV.precision_at(s, t, .5) == pytest.approx(2 / 3)


def test_a_hotspot_holds_up_when_half_of_what_can_be_judged_changed():
    rank = np.repeat(np.arange(5), 10).reshape(5, 10)
    sure, truth = np.ones_like(rank, bool), np.zeros_like(rank, bool)
    truth[1, :5] = truth[2, :4] = True
    sure[3, 2:] = False  # a fifth of it is labelled: not judged
    sure[4, 4:], truth[4, :3] = False, True
    assert EV.judge_patches(rank, 4, truth, sure) == [{"pixels": 10, "judged": True, "held": True}, {"pixels": 10, "judged": True, "held": False},
                                                      {"pixels": 10, "judged": False, "held": False}, {"pixels": 10, "judged": True, "held": True}]
    assert EV.held([{"judged": True, "held": True}] * 2) is None
    assert EV.held([{"judged": True, "held": True}, {"judged": False, "held": False}] + [{"judged": True, "held": False}] * 3) == .25


def test_every_change_is_counted_under_its_kind():
    k = lambda a, b: EV.KINDS[EV.kind_of(a, b)] if EV.kind_of(a, b) >= 0 else None  # noqa: E731
    assert [k(FARM, FOREST), k(FOREST, FARM), k(FOREST, FOREST)] == ["crops to trees", "trees to crops", None]
    assert {k(x, URBAN) for x in (FOREST, FARM, BARE, WATER)} == {"to built-up land"}
    assert {k(WATER, BARE), k(FARM, WATER), k(URBAN, WATER)} == {"to or from water"} and {k(BARE, FOREST), k(FARM, BARE), k(URBAN, BARE)} == {"anything else"}
    before, after = np.array([[FARM, FARM, FARM, 255]]), np.array([[FOREST, FOREST, URBAN, 255]])
    seen, sure, true = np.array([[1, 1, 1, 0]], bool), np.array([[1, 0, 1, 0]], bool), np.array([[1, 0, 0, 0]], bool)
    assert EV.by_pair(before, after, seen, sure, true) == [[FARM, FOREST, 2, 1, 1], [FARM, URBAN, 1, 1, 0]]
    assert EV.by_pair(before, after, seen & False, sure) == []


def test_what_can_be_believed_is_a_mean_over_sites_with_enough_of_the_kind():
    row = lambda aoi, clf, named, there: {"aoi": aoi, "clf": clf, "named": dict.fromkeys(CS.BARS, named), "on_dynamic_world": there}  # noqa: E731
    rows = [row("a", "x_s0", [[FOREST, URBAN, 300, 200, 150], [BARE, URBAN, 100, 100, 0]], [[FOREST, URBAN, 400, 300, 200, 100]]),
            row("b", "x_s0", [[FOREST, URBAN, 150, 100, 100], [FARM, FOREST, 90, 90, 9]], [[FARM, URBAN, 100, 30, 20, 0], [FARM, FOREST, 99, 0, 0, 0]])]
    got = EV.by_kind(rows)
    built = got["named"]["balanced"]["to built-up land"]
    assert (built["mean"], built["sites"], built["pixels"]) == (pytest.approx(.75), 2, 550) and built["all"] == pytest.approx(250 / 400)
    swap = got["named"]["surer"]["crops to trees"]
    assert (swap["mean"], swap["sites"]) == (None, 0) and swap["all"] == pytest.approx(.1)  # 90 pixels say nothing about a site
    assert [got["there"][b]["to built-up land"]["mean"] for b in CS.BARS] == [pytest.approx(x) for x in ((.75 + .3) / 2, (.5 + .2) / 2, .25 / 2)]
    assert got["named"]["more"]["to or from water"] == {"mean": None, "sites": 0, "all": None, "pixels": 0.0}
    assert EV.by_kind([{"aoi": "a", "clf": "x_s0"}]) is None  # scored before kinds were counted


def test_the_fit_finds_the_numbers_it_was_made_with():
    g = np.random.default_rng(0)
    w = {"base": -2.0, "story": 1.2, "optical": 0.4, "radar": 0.2}
    sites = []
    for n in (4000, 30_000):
        x = np.stack([g.exponential(1, n), g.normal(0, 1, n), g.normal(0, 1, n)], -1)
        sites.append((x, g.random(n) < CS.likelihood(x, w)))
    got = EV.fit_weights(sites)
    assert list(got) == list(w) and all(got[k] == pytest.approx(w[k], abs=.12) for k in w), got


# ================================================================ what was logged
def test_another_classifier_gets_numbers_of_its_own(tmp_path, monkeypatch):
    for f in ("x1_gulf_s0.pt", "x1_gulf_s1.pt", "x1_tn_coast_s0.pt", "b0_gulf_s0.pt"):
        (tmp_path / f).write_bytes(b"")
    monkeypatch.setattr(EV, "PROJECT_ROOT", str(tmp_path))
    assert [os.path.basename(f) for f in EV.unseen("x1_{region}_s*.pt", "gulf")] == ["x1_gulf_s0.pt", "x1_gulf_s1.pt"]  # averaged
    assert os.path.basename(EV.unseen("x1_{region}_s*.pt", "tn_coast")) == "x1_tn_coast_s0.pt"
    with pytest.raises(SystemExit):
        EV.unseen("x1_{region}_s*.pt", "northwest")
    with pytest.raises(SystemExit):
        EV.unseen("x1_gulf_s0.pt", "gulf")  # would read a site with a classifier that knows its region


def test_the_runs_of_a_recipe_are_averaged_first_then_the_recipes():
    assert EV.recipes_of("a_s0.pt") == [["a_s0.pt"]] and EV.recipes_of(["a_s0.pt", "a_s1.pt"]) == [["a_s0.pt", "a_s1.pt"]]
    assert EV.recipes_of([["a_s0.pt", "a_s1.pt"], ["b_s0.pt"]]) == [["a_s0.pt", "a_s1.pt"], ["b_s0.pt"]]


def test_every_file_of_a_tagged_classifier_carries_the_tag(tmp_path, monkeypatch):
    """fit, then score, then claims for a second classifier: the first one's files are never touched."""
    sites = {"a": "gulf", "b": "tn_coast"}
    rng = np.random.default_rng(0)
    asked, counted = [], []

    def rows(jobs, workers):
        out = []
        for aoi, clfs, weights, _, _, swaps in jobs:
            for c in clfs:
                asked.append((aoi, c, weights))
                counted.append(swaps)
                flag = {"hit": 30, "judged": 50, "pixels": 60}
                r = {"aoi": aoi, "clf": "x1_s0" if isinstance(c, list) else EV.stem(c), "dates": ["2018-01-01", "2020-01-01", "2022-01-01"], "valid": 900, "labelled": 800, "changed": 300,
                     "ap": dict.fromkeys(EV.STEPS, .4), "p_at_25": dict.fromkeys(EV.STEPS, .5), "flagged": dict.fromkeys(("rules", "maps", *CS.BARS), flag),
                     "any_label": {"changed": 300, "labelled": 800, **dict.fromkeys(("rules", *CS.BARS), flag)}, "hotspots": dict.fromkeys(("rules", *CS.BARS), [{"pixels": 20, "judged": True, "held": True}] * 3),
                     "date": dict.fromkeys(("rules", *CS.BARS), {"judged": 10, "same": 9}), "class": dict.fromkeys(CS.BARS, {"hit": 10, "after": 8}), "said_and_true": [[9] * 11, [1] * 11]}
                if weights is None:
                    x = rng.normal(size=(400, 3))
                    r["sample"] = (x, x[:, 0] + rng.normal(size=400) > 0)
                out.append(r)
        return out

    from fusion import protocol, train_fusion as TF
    monkeypatch.setattr(EV, "OUT", str(tmp_path / "logs"))
    monkeypatch.setattr(EV, "PROJECT_ROOT", str(tmp_path))
    monkeypatch.setattr(EV, "run", rows)
    monkeypatch.setattr(EV, "regions", lambda: sites)
    monkeypatch.setattr(TF, "load_splits", lambda: {"train": list(sites), "val": ["c", "d"]})
    monkeypatch.setattr(protocol, "load_selection", lambda: ["b"])
    for g in sites.values():
        for s in (0, 1):
            (tmp_path / f"x1_{g}_s{s}.pt").write_bytes(b"")
    EV.main(["fit", "--loro", "x1_{region}_s*.pt", "--tag", "x1"])
    fit = json.load(open(tmp_path / "logs" / "training_x1.json", encoding="utf-8"))
    assert fit["runs_averaged"] == 2 and all(sites[a] in os.path.basename(f) for a, c, _ in asked for f in c)
    assert {a: w for a, _, w in asked if w}["a"] == fit["fold_weights"]["gulf"] != fit["weights"]["all"]  # scored without its region
    EV.main(["score", "--split", "val", "--together", "--clf", "x1_s0.pt", "x1_s1.pt", "--tag", "x1"])
    assert all(w == fit["weights"]["all"] for a, _, w in asked if a in "cd")
    assert sorted(p.name for p in (tmp_path / "logs").iterdir()) == ["training_x1.json", "val_averaged_x1.json"]
    assert all(counted) and fit["swaps"] is True
    EV.main(["fit", "--loro", "x1_{region}_s*.pt", "--tag", "x1", "--apart"])  # without the swaps: files of their own
    own = json.load(open(tmp_path / "logs" / "training_x1_apart.json", encoding="utf-8"))
    assert not any(counted[-2:]) and own["swaps"] is False and own["numbers"] == "training_x1_apart"
    asked.clear()
    EV.main(["fit", "--loro", "x1_{region}_s*.pt", "--tag", "x1", "--apart", "--numbers", "training_x1"])  # nothing is fitted: one pass with the other file's numbers
    same = json.load(open(tmp_path / "logs" / "training_x1_apart.json", encoding="utf-8"))
    assert [w for _, _, w in asked] == [fit["fold_weights"][sites[a]] for a, _, _ in asked] and same["weights"] == fit["weights"] and same["numbers"] == "training_x1"
    EV.main(["score", "--split", "val", "--together", "--clf", "x1_s0.pt", "x1_s1.pt", "--tag", "x1", "--apart", "--numbers", "training_x1"])
    assert asked[-1][2] == fit["weights"]["all"] and json.load(open(tmp_path / "logs" / "val_averaged_x1_apart.json", encoding="utf-8"))["numbers"] == "training_x1"
    # two recipes read together: each site by the networks of both that never saw its region
    for g in sites.values():
        (tmp_path / f"y_{g}_s0.pt").write_bytes(b"")
    asked.clear()
    EV.main(["fit", "--loro", "x1_{region}_s*.pt", "--second", "y_{region}_s0.pt", "--tag", "x1_y"])
    assert [[os.path.basename(f) for f in files] for files in asked[0][1]] == [["x1_gulf_s0.pt", "x1_gulf_s1.pt"], ["y_gulf_s0.pt"]]
    both = json.load(open(tmp_path / "logs" / "training_x1_y.json", encoding="utf-8"))
    assert both["runs_averaged"] == 3 and both["second"] == ["y_{region}_s0.pt"]
    asked.clear()
    EV.main(["score", "--split", "val", "--together", "--clf", "x1_s0.pt", "x1_s1.pt", "--second", "y_s0.pt", "--tag", "x1_y"])
    assert asked[0][1:] == ([["x1_s0.pt", "x1_s1.pt"], ["y_s0.pt"]], both["weights"]["all"])
    for wrong in (["score", "--clf", "x1_s0.pt", "--second", "y_s0.pt", "--tag", "x1_y"], ["score", "--together", "--clf", "x1_s0.pt", "--second", "y_s0.pt"]):
        with pytest.raises(SystemExit):
            EV.main(wrong)  # a pair has files of its own, never those of the first recipe


def _log(name):
    path = os.path.join(LOGS, name + ".json")
    if not os.path.exists(path):
        pytest.skip(f"{name} has not been scored here")
    return json.load(open(path, encoding="utf-8"))


def test_the_season_of_two_dates_counts_without_their_years_and_pairs_are_compared_site_by_site():
    assert EV.season_gap("2018-02-01", "2024-02-01") == 0 and EV.season_gap("2020-12-20", "2023-01-15") == 26
    assert EV.season_gap("2018-06-02", "2020-10-02") == 122 and EV.season_gap("2020-01-01", "2021-07-02") == 182
    assert EV.season_gap("2024-02-29", "2025-03-01") == 0
    pair = lambda aoi, gap, changed, years=2.0: {"aoi": aoi, "season_gap": gap, "changed": changed, "years": years}
    s = EV.seasons([pair("a", 0, .1), pair("a", 45, .3), pair("a", 46, .5, 1.0), pair("b", 0, .2), pair("b", 100, .1), pair("only_one_season", 0, .9)])
    assert set(s["sites_with_both"]) == {"a", "b"} and s["pairs"] == 6 and s["more_between_seasons"] == 1
    assert s["one"]["changed"] == pytest.approx(.2) and s["two"]["changed"] == pytest.approx(.3) and s["two"]["years"] == pytest.approx(1.5)


def test_the_log_of_the_seasons_holds_no_test_site_and_says_what_the_documents_say():
    s = json.load(open(os.path.join(LOGS, "season_pairs.json"), encoding="utf-8"))
    splits = json.load(open(os.path.join(ROOT, "evaluation", "splits.json"), encoding="utf-8"))
    assert not {r["aoi"] for r in s["rows"]} & set(splits["test"])
    assert EV.seasons(s["rows"])["two"] == s["two"] and s["two"]["changed"] > s["one"]["changed"]
    with open(os.path.join(ROOT, "docs", "experiments.md"), encoding="utf-8") as f:
        text = f.read().split("### AA. ")[1]
    assert f"{100 * s['two']['changed']:.1f}%" in text and f"{100 * s['one']['changed']:.1f}%" in text and f"{s['more_between_seasons']} of the {len(s['sites_with_both'])} sites" in text


def test_the_module_uses_the_numbers_of_the_log():
    from backend.web import ablation as AB

    assert AB.APART == EV.APART
    for pair, numbers in (("", CS.WEIGHTS), (AB.PAIR, CS.PAIR)):  # the classifier alone, and two recipes together
        for apart in ("", AB.APART):  # with the swaps and without
            tail = pair + apart
            fit = _log("training" + tail)
            assert fit["split"] == "train" and fit.get("swaps", True) is (apart == "") and numbers == fit["weights"]["all"] == EV.fitted("training" + tail)["weights"]["all"]
            for name in ("val_averaged", "val_two_dates_averaged", *(() if tail else ("val",))):
                val = _log(name + tail)
                assert val["weights"] == numbers and val.get("swaps", True) is (apart == "") and val["bars"] == CS.BARS and val["post_hoc"] is True


def test_the_logs_of_the_pair_were_made_with_the_networks_the_page_loads():
    from backend.web import ablation as AB
    from backend.web import compare as CMP
    from backend.web import provenance as PV

    assert CMP.WEB_DEFAULT_CLASSIFIER.endswith(AB.FAMILY + "_s0.pt")
    for name in ("val_averaged", "val_two_dates_averaged"):
        for tail in (AB.PAIR, AB.PAIR + AB.APART):
            log = _log(name + tail)
            assert log["second"] == [PV.SECOND] and log["runs_averaged"] == 4 and {r["clf"] for r in log["rows"]} == {f"{AB.FAMILY}_s0+1+2&{EV.stem(PV.SECOND)}"}
    sites = json.load(open(os.path.join(ROOT, "logs", "soft", EV.stem(PV.SECOND) + ".json"), encoding="utf-8"))["config"]["sites"]
    assert set(sites) == set(json.load(open(os.path.join(ROOT, "evaluation", "splits.json"), encoding="utf-8"))["train"])


def test_no_test_site_was_read_and_every_split_is_the_studys_own():
    splits = json.load(open(os.path.join(ROOT, "evaluation", "splits.json"), encoding="utf-8"))
    chosen = json.load(open(os.path.join(ROOT, "evaluation", "fusion_selection.json"), encoding="utf-8"))
    chosen = set(chosen["selection"] if isinstance(chosen, dict) and "selection" in chosen else chosen)
    sites = {n: {r["aoi"] for r in _log(n)["rows"]} for n in (f[:-5] for f in sorted(os.listdir(LOGS)) if f.endswith(".json") and not f.startswith("claims"))}
    assert {"training", "selection", "val"} < set(sites) and sites["selection"] == chosen <= set(splits["train"])
    for name, read in sites.items():
        assert read == set(splits["train"] if name.startswith("training") else splits["val"]) or name in ("selection", "season_pairs"), name
    assert not set.union(*sites.values()) & set(splits["test"])
    with pytest.raises(SystemExit):
        EV.main(["score", "--split", "test"])


def test_the_verdicts_follow_from_the_logged_rows():
    val, said = _log("val"), _log("claims_val")
    got = {r["id"]: r for r in EV.claims(val["rows"])}
    for r in said["claims"]["c06_p2_balanced"]:
        assert got[r["id"]]["mean_diff"] == pytest.approx(r["mean_diff"]) and got[r["id"]]["verdict"] == r["verdict"]
    assert {k for k, r in got.items() if r["verdict"] == "real"} == {"ap_rules", "held_rules", "ap_near"}


# ================================================================ the page's API
def _write(path, bands, dtype, nodata):
    import rasterio
    from rasterio.transform import from_origin

    with rasterio.open(path, "w", driver="GTiff", width=W, height=H, count=len(bands), dtype=dtype, nodata=nodata, crs="EPSG:32643",
                       transform=from_origin(780000, 1430000, 10, 10)) as f:
        f.write(np.asarray(bands).astype(dtype))


@pytest.fixture
def site(tmp_path):
    """The invented site as files, a classifier that knows the reflectance of each class, and Dynamic World's labels, which are
    right here."""
    pytest.importorskip("rasterio")
    flask = pytest.importorskip("flask")
    from backend.api.web_routes import web_api
    from backend.web.config import WebConfig
    from dashboard import methods as MT

    root, data = tmp_path / "root", tmp_path / "root" / "data"
    data.mkdir(parents=True)
    for name in ("village", "unlabelled", "secret"):
        for i, (d, c) in enumerate(zip(DATES, classes())):
            s1, s2 = scene(c, i)
            s1[:2], s2[:2] = 0, 0  # the empty frame of an export
            _write(data / f"{name}_{d}_S1.tif", np.moveaxis(s1, -1, 0), "float32", -9999.0)
            _write(data / f"{name}_{d}_S2.tif", np.moveaxis(s2, -1, 0), "float32", -9999.0)
            if name != "unlabelled":
                dw = np.zeros((9, H, W), np.uint8)
                for k, b in {FOREST: 1, FARM: 4, URBAN: 6, BARE: 7, WATER: 0}.items():
                    dw[b][c == k] = 200
                _write(data / f"{name}_{d}_DW.tif", dw, "uint8", 255)
    (root / "evaluation").mkdir()
    (root / "evaluation" / "splits.json").write_text(json.dumps({"train": ["unlabelled"], "val": ["village"], "test": ["secret"]}))
    (root / "semantics" / "weights").mkdir(parents=True)
    (root / "semantics" / "weights" / "classifier_dw.pt").write_bytes(b"x")
    calls = []

    def classify(h, s1, s2, valid, vis):
        calls.append(vis)
        z = -((s2[..., None, :] - OPTICAL) ** 2).sum(-1) / .004
        e = np.exp(z - z.max(-1, keepdims=True))
        return .85 * e / e.sum(-1, keepdims=True) + .03

    def load(path):
        calls.append("load " + os.path.basename(path))
        return "model"

    be = MT.Backends(lambda s2, vis: s2, load, lambda *a: a[2], load, classify, lambda s1, s2, v: np.zeros(s2.shape[:2], int))
    cfg = WebConfig(root=str(root), data_dir=str(data), cache_dir=str(root / "web_cache"), logs_dir=os.path.join(ROOT, "logs"),
                    splits_path=str(root / "evaluation" / "splits.json"), threads=2)
    app = flask.Flask(__name__)
    app.config.update(CRCD_WEB=cfg, CRCD_WEB_BACKENDS=be, TESTING=True)
    app.register_blueprint(web_api)
    return {"get": app.test_client().get, "app": app, "cfg": cfg, "calls": calls, "dw": data}


def _pixels(site, url):
    from PIL import Image

    r = site["get"](url)
    assert r.status_code == 200 and r.mimetype == "image/png"
    return np.asarray(Image.open(io.BytesIO(r.data)))


def _rgb(entry):
    return tuple(int(entry["color"][i:i + 2], 16) for i in (1, 3, 5))


def test_a_reading_names_the_change_its_date_and_what_dynamic_world_says(site):
    r = site["get"]("/api/web/provenance?aoi=village")
    assert r.status_code == 200, r.get_data(as_text=True)
    b = r.get_json()
    assert b["settings"] == {"aoi": "village", "split": "val", "dates": DATES, "swaps": True, "classifier_ckpt": "semantics/weights/classifier_dw.pt"}
    assert b["cached"] is False and b["shape"] == [H, W] and b["classifier"] == "classifier_dw" and "not ground truth" in b["note"]
    assert [f["date"] for f in b["frames"]] == DATES and all(sum(f["class_fractions"]) == pytest.approx(1) for f in b["frames"])
    assert {k: x["from"] for k, x in b["bars"].items()} == {"more": .15, "balanced": .3, "surer": .5}
    shown = [b["bars"][k]["shown_fraction"] for k in ("more", "balanced", "surer")]
    assert shown[0] >= shown[1] >= shown[2] > 0
    bal = b["bars"]["balanced"]
    assert bal["agreement"]["right"] > .75 and bal["agreement"]["found"] > .9
    assert bal["hotspots_total"] == len(bal["hotspots"]) == 1
    h = bal["hotspots"][0]
    assert (h["rank"], h["previous_class"], h["current_class"], h["kind"]) == (1, "Forest", "Urban", "urban")
    assert (h["last_before"], h["first_seen"]) == (DATES[1], DATES[2]) and [t["class"] for t in h["trajectory"]] == ["Forest", "Forest", "Urban", "Urban"]
    assert h["area_hectares"] == pytest.approx(h["area_pixels"] / 100) and h["expected_hectares"] < h["area_hectares"] and h["optical"] > 2
    assert h["dw"]["sure"] == 1 and h["dw"]["changed"] > .75
    # each map's shares add up to what is shown, and the legend's colours are the ones drawn
    for name in ("likelihood", "kind", "since"):
        rows = bal["map_shares"][name]
        assert [x["id"] for x in rows] == [e["id"] for e in b["legends"][name]]
        assert sum(x["fraction"] for x in rows) == pytest.approx(bal["shown_fraction"], abs=1e-9)
        img = _pixels(site, bal["maps"][name])
        assert img.shape == (H, W, 4) and (img[..., 3] > 0).sum() == sum(x["pixels"] for x in rows) and not img[:2, :, 3].any()
        want = {"likelihood": 3, "kind": 0, "since": 1}[name]
        assert tuple(img[18, 15, :3]) == _rgb(b["legends"][name][want]), name
    for f in b["frames"]:
        assert set(f["images"]) == {"optical", "sar", "landcover"} and _pixels(site, f["images"]["landcover"]).shape == (H, W, 4)


def test_a_site_says_how_much_of_the_other_change_is_shown():
    from backend.web import provenance as PV

    first, last = np.full((40, 40), FARM), np.full((40, 40), FARM)
    first[:, 20:] = FOREST  # the right half becomes fields, a swap; but the top 10 rows are built up, and of the last row nothing is known
    last[:10], last[39] = URBAN, 255
    sure, moved, rest = masks = PV.second_opinion([first, last], np.ones((40, 40), bool))
    assert [int(m.sum()) for m in masks] == [39 * 40, 400 + 29 * 20, 400]
    shown = np.zeros((40, 40), bool)
    shown[:5] = True  # half of the new buildings
    assert PV.agreement(shown, sure, moved, rest) == {"right": 1, "found": pytest.approx(200 / 980), "found_rest": .5}
    assert PV.agreement(shown, sure, moved, rest & False)["found_rest"] is None and PV.second_opinion([None, last], shown) is None


def test_a_visitor_can_leave_out_the_swaps_and_is_told_how_much_that_is(site, monkeypatch):
    be = site["app"].config["CRCD_WEB_BACKENDS"]
    seen = iter(range(4))
    monkeypatch.setattr(be, "classify", lambda h, s1, s2, valid, vis: probabilities(orchard())[next(seen)], raising=False)  # its maps swap a field for trees
    every = site["get"]("/api/web/provenance?aoi=village").get_json()
    plain = site["get"]("/api/web/provenance?aoi=village&swaps=0").get_json()
    assert plain["settings"]["swaps"] is False and every["settings"]["swaps"] is True and plain["key"] != every["key"]
    kinds = lambda b: sorted(h["kind"] for h in b["bars"]["balanced"]["hotspots"])  # noqa: E731
    assert kinds(plain) == ["urban"] and kinds(every) == ["swap", "urban"]
    aside, shares = plain["bars"]["balanced"]["aside_fraction"], {x["id"]: x["fraction"] for x in every["bars"]["balanced"]["map_shares"]["kind"]}
    assert aside == pytest.approx(shares["swap"], abs=.02) and aside > .05 and every["bars"]["balanced"]["aside_fraction"] is None
    for k in CS.BARS:  # what is left out and what is still shown add up to what was shown
        assert plain["bars"][k]["shown_fraction"] + plain["bars"][k]["aside_fraction"] == pytest.approx(every["bars"][k]["shown_fraction"])
    assert not {x["id"]: x["pixels"] for x in plain["bars"]["more"]["map_shares"]["kind"]}["swap"]
    name = lambda b: site["get"](f"/api/web/provenance/{b['key']}/change.tif").headers["Content-Disposition"]  # noqa: E731
    assert "crcd_change_without_swaps_village" in name(plain) and "crcd_change_village" in name(every)
    note = lambda b: json.loads(site["get"](f"/api/web/provenance/{b['key']}/hotspots_balanced.geojson").data)["note"]  # noqa: E731
    assert "without swaps between farmland and forest" in note(plain) and "without swaps" not in note(every)
    import rasterio

    def named_swaps(b):  # in the GeoTIFF, and what it says about them
        with rasterio.MemoryFile(site["get"](f"/api/web/provenance/{b['key']}/change.tif").data) as m, m.open() as src:
            _, before, after, step = src.read()
            assert ((before != after) == ((step > 0) & (step < 255))).all()
            return int(CS.is_swap(before, after).sum()), src.tags()["swaps_between_farmland_and_forest"]
    assert named_swaps(plain) == (0, "left out") and named_swaps(every)[0] > 200 and named_swaps(every)[1] == "counted"


def test_an_area_outside_the_study_starts_without_the_swaps(site):
    import shutil

    aoi = "live_45p0000_10p0000_45p0200_10p0300"
    (site["dw"] / "live").mkdir()
    for d in DATES:
        for kind in ("S1", "S2"):
            shutil.copy(site["dw"] / f"village_{d}_{kind}.tif", site["dw"] / "live" / f"{aoi}_{d}_{kind}.tif")
    read = lambda q: site["get"](f"/api/web/provenance?aoi={q}").get_json()["settings"]["swaps"]  # noqa: E731
    assert [read(aoi), read(aoi + "&swaps=1"), read(aoi + "&swaps=0")] == [False, True, False]
    assert [read("village"), read("village&swaps=0"), read("village&swaps=1")] == [True, False, True]


def test_other_dates_need_no_new_classification_and_a_saved_reading_none_at_all(site):
    first = site["get"]("/api/web/provenance?aoi=village").get_json()
    assert site["calls"] == ["load classifier_dw.pt", None, None, None, None]
    again = site["get"](f"/api/web/provenance?aoi=village&dates={DATES[3]},{DATES[1]},{DATES[0]},{DATES[2]}").get_json()
    assert again["cached"] is True and again["key"] == first["key"] and again["bars"] == first["bars"]
    two = site["get"](f"/api/web/provenance?aoi=village&dates={DATES[0]},{DATES[1]}").get_json()
    assert two["cached"] is False and len(site["calls"]) == 5 and [e["id"] for e in two["legends"]["since"]] == [DATES[1]]
    assert two["bars"]["balanced"]["hotspots"][0]["current_class"] == "Bare Land"  # with two dates only, the flicker looks like a change
    assert site["get"](f"/api/web/change?aoi=village&d1={DATES[0]}&d2={DATES[3]}&source=classifier").status_code == 200
    assert len(site["calls"]) == 5  # the Change page uses the same maps


def test_the_files_for_a_gis(site, tmp_path):
    import rasterio
    from rasterio.warp import transform_bounds

    b = site["get"]("/api/web/provenance?aoi=village").get_json()
    assert b["files"] == {"geotiff": True, "geojson": True}
    r = site["get"](f"/api/web/provenance/{b['key']}/hotspots_balanced.geojson")
    assert r.status_code == 200 and "geo+json" in r.mimetype
    assert f"crcd_hotspots_balanced_village_{DATES[0]}_{DATES[3]}.geojson" in r.headers["Content-Disposition"]
    g = json.loads(r.data)
    (f,) = g["features"]
    assert f["properties"]["previous_class"] == "Forest" and f["properties"]["first_seen"] == DATES[2] and "not ground truth" in g["note"]
    west, south, east, north = transform_bounds("EPSG:32643", "EPSG:4326", 780000, 1430000 - 10 * H, 780000 + 10 * W, 1430000)
    ring = np.array(f["geometry"]["coordinates"][0])
    assert f["geometry"]["type"] == "Polygon" and (ring[0] == ring[-1]).all()
    assert (ring[:, 0] > west).all() and (ring[:, 0] < east).all() and (ring[:, 1] > south).all() and (ring[:, 1] < north).all()
    lon, lat = b["bars"]["balanced"]["hotspots"][0]["lonlat"]
    assert ring[:, 0].min() < lon < ring[:, 0].max() and ring[:, 1].min() < lat < ring[:, 1].max()
    t = site["get"](f"/api/web/provenance/{b['key']}/change.tif")
    assert t.status_code == 200 and f"crcd_change_village_{DATES[0]}_{DATES[3]}.tif" in t.headers["Content-Disposition"]
    (tmp_path / "x.tif").write_bytes(t.data)
    with rasterio.open(tmp_path / "x.tif") as src:
        like, before, after, step = src.read()
        assert src.crs.to_epsg() == 32643 and src.nodata == 255 and src.count == 4 and src.tags()["dates"].startswith(f"0={DATES[0]}")
    assert (like[:2] == 255).all() and like[18, 15] > 70 and (before[18, 15], after[18, 15], step[18, 15]) == (FOREST, URBAN, 2)
    for bad in ("manifest.json", "hotspots_x.csv", "hotspots_nothing.geojson"):
        assert site["get"](f"/api/web/provenance/{b['key']}/{bad}").status_code == 404


def test_without_labels_there_is_no_second_opinion(site):
    b = site["get"]("/api/web/provenance?aoi=unlabelled").get_json()
    assert all(x["agreement"] is None for x in b["bars"].values()) and b["bars"]["balanced"]["hotspots"][0]["dw"] is None


def test_shares_from_too_few_pixels_are_left_out():
    from backend.web import provenance as PRV

    shown, sure, moved = (np.zeros((50, 50), bool) for _ in range(3))
    sure[:] = True
    shown[:4, :10], moved[:4, :5] = True, True
    assert PRV.agreement(shown, sure, moved, moved) == {"right": .5, "found": None, "found_rest": None}  # 20 changed pixels say nothing about the share found
    moved[10:30, :20] = True
    assert PRV.agreement(shown, sure, moved, moved & False) == {"right": .5, "found": pytest.approx(20 / 420), "found_rest": None}
    assert PRV.agreement(shown & False, sure, moved, moved) == {"right": None, "found": 0, "found_rest": 0}
    lab = np.zeros((50, 50), int)
    assert PRV.second_opinion([None, lab], sure) is None and PRV.second_opinion([lab, lab + 255], sure) is None


def test_every_change_has_a_kind_and_the_last_date_stands_out():
    from backend.web import provenance as PRV

    k = PRV.kind_table()
    ids = np.array([e[0] for e in PRV.KINDS])
    assert (np.diag(k) == -1).all() and (k[~np.eye(5, dtype=bool)] >= 0).all()
    assert ids[k[FOREST, URBAN]] == ids[k[FARM, URBAN]] == ids[k[BARE, URBAN]] == "urban" and ids[k[WATER, BARE]] == ids[k[FOREST, WATER]] == "water"
    assert ids[k[FOREST, BARE]] == "veg_loss" and ids[k[BARE, FOREST]] == "regrowth" and ids[k[URBAN, BARE]] == "other"
    assert ids[k[FOREST, FARM]] == ids[k[FARM, FOREST]] == "swap" and (k == list(ids).index("swap")).sum() == 2
    for n in (2, 3, 8):
        p = PRV.since_palette([str(i) for i in range(n)])
        light = [sum(e[2]) for e in p]
        assert [e[0] for e in p] == [str(i) for i in range(1, n)] and light == sorted(light) and light[-1] == 244 + 250 + 170


def test_a_reading_averages_the_training_runs_and_a_pair_of_maps_takes_one(site, monkeypatch):
    """Files that differ only in their seed are one recipe: the change reading asks all of them, Change only the first."""
    from backend.web import compare as CMP
    from dashboard import methods as MT

    exp = os.path.join(site["cfg"].root, "semantics", "weights", "exp")
    os.makedirs(exp)
    for n in ("rec_s0.pt", "rec_s1.pt", "rec_s2.pt", "rec_more_s0.pt", "other_s1.pt"):
        with open(os.path.join(exp, n), "wb") as f:
            f.write(n.encode())
    first = "semantics/weights/exp/rec_s0.pt"
    assert CMP.run_files(first, site["cfg"]) == [first, "semantics/weights/exp/rec_s1.pt", "semantics/weights/exp/rec_s2.pt"]
    assert CMP.run_files("semantics/weights/classifier_dw.pt", site["cfg"]) == ["semantics/weights/classifier_dw.pt"] and CMP.run_files(None, site["cfg"]) == []
    monkeypatch.setenv(MT.ENV_CLASSIFIER, first)
    asked = lambda: ([c for c in site["calls"] if isinstance(c, str)], sum(not isinstance(c, str) for c in site["calls"]))  # noqa: E731
    b = site["get"]("/api/web/provenance?aoi=village").get_json()
    assert b["runs"] == 3 and b["classifier"] == "rec_s0"
    assert asked() == (["load rec_s0.pt", "load rec_s1.pt", "load rec_s2.pt"], 3 * len(DATES))
    site["calls"].clear()
    assert site["get"](f"/api/web/change?aoi=village&d1={DATES[0]}&d2={DATES[-1]}&source=classifier").status_code == 200
    assert asked() == ([], 2)  # loaded already, one reading per date


def test_the_average_of_the_runs_is_their_mean_and_is_kept(site):
    from backend.web import compare as CMP
    from backend.web.catalog import SceneCache

    be, asked = site["app"].config["CRCD_WEB_BACKENDS"], []
    be.classify = lambda h, s1, s2, valid, vis: asked.append(h) or np.full((*valid.shape, 5), h, np.float32)
    scene_ = SceneCache().load(site["cfg"], "village", DATES[0])
    p = CMP.classified(site["cfg"], "village", DATES[0], scene_, [("a_s0.pt", .1), ("a_s1.pt", .4)], be)
    assert p.dtype == np.float32 and np.allclose(p, .25) and asked == [.1, .4]
    assert CMP.classified(site["cfg"], "village", DATES[0], scene_, [("a_s0.pt", .1), ("a_s1.pt", .4)], be) is p and len(asked) == 2
    both = CMP.classified(site["cfg"], "village", DATES[0], scene_, [("a_s0.pt", .1), ("a_s1.pt", .4), ("b_s0.pt", .75)], be)
    assert np.allclose(both, .5)  # the two runs of one recipe count no more than the single run of the other
    assert np.allclose(CMP.classified(site["cfg"], "village", DATES[0], scene_, [("a_s0.pt", .1)], be), .1)  # one run is another answer


def _both_recipes(site):
    """The web app's classifier, three runs, and the second recipe, as files the invented loader takes."""
    from backend.web import ablation as AB
    from backend.web import provenance as PV

    for p in (*(f"semantics/weights/exp/{AB.FAMILY}_s{i}.pt" for i in range(3)), PV.SECOND):
        path = os.path.join(site["cfg"].root, p)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(p.encode())
    return path  # of the second


def test_two_recipes_read_a_site_with_numbers_of_their_own_and_one_does_where_the_other_is_missing(site, monkeypatch):
    from backend.web import ablation as AB
    from backend.web import compare as CMP
    from backend.web import provenance as PV
    from dashboard import methods as MT

    second, used, read = _both_recipes(site), [], CS.read_changes
    monkeypatch.setattr(CS, "read_changes", lambda *a, **k: used.append(a[3]) or read(*a, **k))
    ask = lambda: (site["get"]("/api/web/provenance?aoi=village").get_json(), site["get"]("/api/web/ablation").get_json())  # noqa: E731
    b, m = ask()
    assert (b["classifier"], b["second"], b["runs"]) == (f"{AB.FAMILY}_s0", "s1", 4) == (m["classifier"] + "_s0", m["second"], m["runs"])
    assert used == [CS.PAIR] and [c for c in site["calls"] if isinstance(c, str)][-1] == "load s1_s0.pt"
    assert m["bars"]["balanced"]["right"] == pytest.approx(AB._ours(_log("val_averaged" + AB.PAIR)["summary"])["flagged"]["balanced"]["precision"])
    os.remove(second)
    b, m = ask()
    assert (b["cached"], b["second"], b["runs"]) == (False, None, 3) == (False, m["second"], m["runs"]) and used == [CS.PAIR, CS.WEIGHTS]
    # it belongs to the web app's own classifier, not to any other
    _both_recipes(site)
    assert PV.second_recipe(site["cfg"], CMP.WEB_DEFAULT_CLASSIFIER) == PV.SECOND
    assert PV.second_recipe(site["cfg"], "semantics/weights/classifier_dw.pt") is None and PV.second_recipe(site["cfg"], None) is None
    monkeypatch.setenv(MT.ENV_CLASSIFIER, "semantics/weights/classifier_dw.pt")
    assert ask()[0]["second"] is None and used[-1] == CS.WEIGHTS


def test_test_sites_and_nonsense_are_refused(site):
    for name in ("secret", "SECRET"):
        r = site["get"](f"/api/web/provenance?aoi={name}")
        assert r.status_code == 403 and "test split" in r.get_json()["error"]
    assert not site["calls"] and not os.path.exists(os.path.join(site["cfg"].cache_dir, "provenance"))
    for q in ("", f"aoi=village&dates={DATES[0]}", f"aoi=village&dates={DATES[0]},1999-01-01", f"aoi=village&dates=2020-13-1x,{DATES[0]}"):
        assert site["get"]("/api/web/provenance?" + q).status_code == 400, q


@pytest.mark.parametrize("both", [True, False])
def test_the_page_quotes_the_logs(site, both):
    from backend.web import ablation as AB
    from backend.web import provenance as PV

    if both:
        _both_recipes(site)
    pair, summary = AB.PAIR if both else "", lambda name: AB._ours(_log(name)["summary"])
    val = _log("val_averaged" + pair)  # the page averages the runs
    s = summary("val_averaged" + pair)
    m = site["get"]("/api/web/ablation").get_json()
    assert m["sites"] == s["sites"] == 6 and m["runs"] == (4 if both else 3) and "never scored on its test sites" in m["note"]
    assert [x["id"] for x in m["steps"]] == list(EV.STEPS) and [x["ap"] for x in m["steps"]] == [pytest.approx(s["steps"][k]["ap"]) for k in EV.STEPS]
    for k, bar in CS.BARS.items():
        assert m["bars"][k]["from"] == bar and m["bars"][k]["right"] == pytest.approx(s["flagged"][k]["precision"])
        assert m["bars"][k]["held"] == pytest.approx(s["hotspots"][k]["held"]) and m["bars"][k]["same_date"] == pytest.approx(s["date"][k]["same"])
    assert m["bars"]["surer"]["right"] > m["bars"]["balanced"]["right"] > m["bars"]["more"]["right"] > m["rules"]["right"]
    assert m["bars"]["surer"]["found"] < m["bars"]["balanced"]["found"] < m["bars"]["more"]["found"] < m["rules"]["found"]
    # and what holds when only a site's first and last date is read: less is shown, more of it is right
    two, s2 = m["two_dates"], summary("val_two_dates_averaged" + pair)
    for k in CS.BARS:
        assert two["bars"][k]["right"] == pytest.approx(s2["flagged"][k]["precision"]) and two["bars"][k]["same_date"] is None
        assert two["bars"][k]["right"] > m["bars"][k]["right"] and two["bars"][k]["share_of_site"] < m["bars"][k]["share_of_site"]
    assert [p["aoi"] for p in two["places"]] == [p["aoi"] for p in m["places"]]
    # the places' mean is the table's row
    v = [p["balanced"]["right"] for p in m["places"] if p["balanced"]["right"] is not None]
    assert len(v) == m["sites_with_change"] and np.mean(v) == pytest.approx(m["bars"]["balanced"]["right"], abs=.02)
    assert {c["id"]: c["verdict"] for c in m["claims"]}["ap_rules"] == "real"
    # the simple comparison of two maps, the colours of the map's own ramp, and what holds in a region never seen
    assert m["maps"]["right"] == pytest.approx(s["flagged"]["maps"]["precision"]) and m["maps"]["hotspots"] is None
    assert [m["bars"][k]["color"] for k in CS.BARS] == ["#855c3e", "#c9792c", "#f7b034"]
    away, loro = m["new_region"], _log("training" + pair)["summary"]["loro_clf"]
    assert away["sites"] == 25 and away["bars"]["balanced"]["right"] == pytest.approx(loro["flagged"]["balanced"]["precision"])
    assert away["rules"]["right"] < away["bars"]["balanced"]["right"] < m["bars"]["balanced"]["right"]  # new ground is harder
    # the same without swaps between farmland and forest: less is shown and found, and in new regions far more of it is right
    apart = m["apart"]
    for k in CS.BARS:
        assert apart["bars"][k]["right"] == pytest.approx(summary("val_averaged" + pair + AB.APART)["flagged"][k]["precision"])
        assert apart["two_dates"]["bars"][k]["found"] == pytest.approx(summary("val_two_dates_averaged" + pair + AB.APART)["flagged"][k]["recall"])
        for less, all_ in ((apart["bars"][k], m["bars"][k]), (apart["new_region"]["bars"][k], away["bars"][k])):
            assert less["found"] < all_["found"] and less.get("share_of_site", 0) <= all_.get("share_of_site", 0)
    assert apart["new_region"]["bars"]["balanced"]["right"] > away["bars"]["balanced"]["right"] + .1
    # by kind: the swap is the one to doubt
    kinds = {k["id"]: k["bars"]["balanced"] for k in m["kinds"]["rows"]}
    ids = [k[0] for k in PV.KINDS]
    assert list(kinds) == ids and m["kinds"]["sites"] == 25 and kinds["swap"]["right"]["share"] < min(kinds[k]["right"]["share"] for k in ("urban", "water"))
    built = []
    for r in _log("training" + AB.BY_KIND[pair])["rows"]:
        got = np.sum([p[3:] for p in r["named"]["balanced"] if p[1] == URBAN] or [[0, 0]], 0)
        built += [got[1] / got[0]] if got[0] >= EV.MIN_NAMED else []
    assert kinds["urban"]["right"] == {"share": pytest.approx(np.mean(built)), "sites": len(built)}
    # how much of all change is a swap, and what is shown of the rest
    there = [np.array(r["on_dynamic_world"]).reshape(-1, 3 + len(CS.BARS)) for r in val["rows"]]  # at one site nothing changed
    swapped = [CS.is_swap(t[:, 0], t[:, 1]) for t in there]
    beyond = m["beyond_swaps"]
    assert beyond["swaps"] == pytest.approx(sum(t[s, 2].sum() for t, s in zip(there, swapped)) / sum(t[:, 2].sum() for t in there))
    for k, which in (("found", [~s for s in swapped]), ("found_swaps", swapped)):
        n = [t[s, 2:].sum(0) for t, s in zip(there, which)]
        n = [t[2] / t[0] for t in n if t[0] >= EV.MIN_CHANGED]
        assert beyond[k]["balanced"] == pytest.approx(np.mean(n))
    assert beyond["found"]["balanced"] > m["bars"]["balanced"]["found"] > beyond["found_swaps"]["balanced"] and beyond["sites"] == m["sites_with_change"]
    site["app"].config["CRCD_WEB"] = site["cfg"].with_(logs_dir=str(site["dw"]))
    assert site["get"]("/api/web/ablation").status_code == 404


def test_the_models_are_loaded_ahead_only_when_the_server_asks_for_it(site, monkeypatch):
    import threading

    from backend.api import web_routes as WR

    monkeypatch.setattr(WR.time, "sleep", lambda s: None)
    for on, want in ((False, []), (True, ["load classifier_dw.pt"])):
        site["app"].config["CRCD_WEB_WARM"] = on
        for _ in range(2):
            assert site["get"]("/api/web/meta").status_code == 200
        for t in threading.enumerate():
            if t.name == "warm-models":
                t.join(10)
        assert site["calls"] == want  # once, and no fusion model here to load
