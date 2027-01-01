"""How sure the land-cover map is (semantics/sureness.py) and the check of it (evaluation/sure_eval.py). Invented numbers only;
no scene and no trained model is touched.

    python -I -m pytest -q tests/test_sureness.py
"""
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from evaluation import sure_eval as SE  # noqa: E402
from semantics import sureness as SU  # noqa: E402

LOGS = os.path.join(ROOT, "logs", "sure")
C06 = f"semantics/weights/exp/{SU.RECIPE}_s0.pt"


def scene(true, g, n=20_000):
    """(probabilities, labels) of n pixels whose largest probability p is right with a chance of true(p)"""
    p = g.uniform(.35, .995, n)
    probs = np.repeat(((1 - p) / 4)[:, None], 5, 1)
    probs[:, 2] = p
    return probs[None], np.where(g.random(n) < true(p), 2, 0)[None].astype(np.uint8)


def row(aoi, true, seed=0, **more):
    probs, labels = scene(true, np.random.default_rng(seed))
    return {"aoi": aoi, "way": "multidate", "level": "headline_25", "run": 0, **SE.counted(probs, labels, np.ones(labels.shape, bool)), **more}


def test_the_likelihood_follows_the_probability_and_can_leave_it_as_it_is():
    p = np.linspace(.2, .999, 50)
    assert np.allclose(SU.translate(p, (0, 1)), p, atol=1e-6)
    said = SU.translate(p, (-.4, .8))
    assert (np.diff(said) > 0).all() and (said > 0).all() and (said < 1).all() and np.isfinite(SU.translate([0, 1], (0, 1))).all()


def test_the_numbers_belong_to_one_classifier_and_one_way(monkeypatch):
    from dashboard.methods import METHODS

    assert {*SE.WAYS, *SU.SAME} == set(METHODS) and set(SU.WEIGHTS) <= set(SE.WAYS)
    monkeypatch.setattr(SU, "WEIGHTS", {"multidate": (0, 1), "baseline": (-1, 1), "updated": (0, 1)})
    monkeypatch.setattr(SU, "HOLDS", {"drawn": ("multidate", "baseline", "fusion"), "real": ("baseline",)})
    probs = np.array([[[.1, .6, .1, .1, .1]]])
    assert SU.likelihood(probs, "multidate", C06, "drawn")[0, 0] == pytest.approx(.6)
    assert SU.likelihood(probs, "fusion", C06, "drawn")[0, 0] == SU.likelihood(probs, "baseline", C06, "drawn")[0, 0] < .6  # both fill from one day
    assert SU.likelihood(None, "multidate", C06, "drawn") is None and SU.likelihood(probs, "updated", C06, "drawn") is None  # it did not hold
    assert SU.likelihood(probs, "multidate", C06, "real") is None and SU.likelihood(probs, "baseline", C06, "real") is not None
    for other in ("semantics/weights/exp/c01_p2_saropt_s0.pt", None):
        assert SU.likelihood(probs, "multidate", other, "drawn") is None


def test_ways_with_the_same_numbers_stand_or_fall_together():
    held = {f"{w}_drawn": {"holds": True} for w in (*SE.WAYS, "fusion")}
    assert SE.kept(held, "drawn") == [*SE.WAYS, "fusion"]
    for fails in ("baseline", "fusion"):
        assert SE.kept({**held, f"{fails}_drawn": {"holds": False}}, "drawn") == ["multidate", "cloud_aware", "updated"]
    assert SE.kept({**held, "updated_drawn": {"holds": False}}, "drawn") == ["multidate", "baseline", "cloud_aware", "fusion"]


def test_a_run_says_how_often_the_sure_part_agreed():
    sure = np.full((20, 20), .95); sure[:, 10:] = .5
    classes = np.zeros((20, 20), int)
    labels = np.zeros((20, 20), np.uint8); labels[:10, 10:] = 1; labels[0] = 255
    hidden = np.ones((20, 20), bool)
    got = SU.summary(sure, hidden, classes, labels)
    assert got == {"from": SU.SURE, "share": .5, "agrees": 1.0, "rest_agrees": pytest.approx(100 / 190)}
    assert SU.summary(sure, hidden, classes) == {"from": SU.SURE, "share": .5, "agrees": None, "rest_agrees": None}
    hidden[:, :9] = False  # 19 labelled pixels are too few for a share
    assert SU.summary(sure, hidden, classes, labels)["agrees"] is None


def test_only_hidden_pixels_with_a_label_are_counted():
    probs = np.zeros((2, 3, 5)); probs[..., 1] = .9; probs[..., 0] = .1
    labels = np.array([[1, 1, 0], [255, 1, 1]], np.uint8)
    got = SE.counted(probs, labels, np.array([[1, 1, 1], [1, 0, 0]], bool))
    assert sum(got["n"]) == 3 and sum(got["right"]) == 2 and got["unlabelled"] == 1
    assert SE.EDGES[np.argmax(got["n"])] <= .9 < SE.EDGES[np.argmax(got["n"]) + 1]


def test_the_fit_finds_the_numbers_the_pixels_were_made_with():
    a, b = SE.fit([row("a", lambda p: SU.translate(p, (-.7, .6)))])
    assert a == pytest.approx(-.7, abs=.08) and b == pytest.approx(.6, abs=.06)


def test_the_fit_settles_where_the_network_knows_nothing_about_itself():
    n = np.where((SE.MIDDLE > .4) & (SE.MIDDLE < .9999), 1000, 0)  # plain Newton steps from (0, 1) ran off to -5.9e8 here
    for share in (.3, .5, .6):
        a, b = SE.fit([{"aoi": "a", "way": "baseline", "n": n.tolist(), "right": (n * share).astype(int).tolist()}])
        assert a == pytest.approx(np.log(share / (1 - share)), abs=1e-3) and b == pytest.approx(0, abs=1e-3)


def test_a_large_site_counts_no_more_than_a_small_one():
    few, many = row("a", lambda p: 0 * p + .9, 1), row("b", lambda p: 0 * p + .5, 2)
    big = {**many, "n": [50 * x for x in many["n"]], "right": [50 * x for x in many["right"]]}
    assert np.allclose(SE.fit([few, many]), SE.fit([few, big]), atol=1e-3)


def test_what_is_said_is_held_against_what_is_true():
    honest = SE.reliability([row("a", lambda p: p)], (0, 1))
    assert honest["holds"] and sum(b["share"] for b in honest["bins"]) == pytest.approx(1) and .6 < honest["auc"] < .9
    assert honest["sure"]["agrees"] > .9 > honest["agrees"] > honest["unsure"]["agrees"]
    boast = SE.reliability([row("a", lambda p: p - .2)], (0, 1))
    assert not boast["holds"] and all(b["agrees"] < b["said"] for b in boast["bins"])
    assert SE.reliability([row("a", lambda p: p - .2)], SE.fit([row("b", lambda p: p - .2, 5)]))["holds"]  # and the numbers repair it


def test_a_tenth_with_hardly_any_pixels_does_not_decide():
    r = row("a", lambda p: p)
    n, k = np.array(r["n"]), np.array(r["right"])
    low = SE.MIDDLE < .5
    n[low], k[low] = n[low] // 60, 0  # wrong every time, but only a few
    got = SE.reliability([{**r, "n": n.tolist(), "right": k.tolist()}], (0, 1))
    assert got["holds"] and any(abs(b["said"] - b["agrees"]) > SE.MAX_OFF and b["share"] < SE.MIN_SHARE for b in got["bins"])


def test_the_order_is_perfect_when_every_wrong_pixel_is_less_sure():
    assert SE.reliability([row("a", lambda p: (p > .7).astype(float))], (0, 1))["auc"] == pytest.approx(1, abs=.01)


def test_every_site_can_have_numbers_of_its_own():
    numbers = {"a": (0, 1), "b": (-1.5, .5)}
    rows = [row("a", lambda p: p, 1), row("b", lambda p: SU.translate(p, numbers["b"]), 2)]
    own, one = SE.reliability(rows, lambda r: numbers[r["aoi"]]), SE.reliability(rows, (0, 1))
    assert own["pixels"] == one["pixels"] and own["agrees"] == pytest.approx(one["agrees"])
    assert own["holds"] and not one["holds"]
    apart = [SE.reliability(rows[:1], numbers["a"]), SE.reliability(rows[1:], numbers["b"])]
    for part in ("sure", "unsure"):
        assert own[part]["share"] == pytest.approx(sum(p[part]["share"] * p["pixels"] for p in apart) / own["pixels"])


def test_real_clouds_at_the_training_sites_are_judged_with_numbers_from_elsewhere(monkeypatch, tmp_path, capsys):
    from evaluation.change_story_eval import regions
    from evaluation.multidate_eval import TRAIN_PAIRS
    from fusion import train_fusion as TF

    region, sites = regions(), ["chilika_lagoon", "ooty_town"]
    right = {s: (-.5 * i, 1 - .3 * i) for i, s in enumerate(sites)}
    saved = {"fold_weights": {region[s]: {w: right[s] for w in SE.WAYS} for s in sites}}
    (tmp_path / "training.json").write_text(json.dumps(saved), encoding="utf-8")
    asked = {}

    def read_sites(split, files, a, **more):
        asked.update(split=split, files={s: files(s) for s in a.sites}, **more)
        return [{**row(s, lambda p, s=s: SU.translate(p, right[s]), i), "way": w} for i, s in enumerate(a.sites) for w in SE.WAYS]

    monkeypatch.setattr(SE, "OUT", str(tmp_path))
    monkeypatch.setattr(SE, "read_sites", read_sites)
    monkeypatch.setattr(TF, "list_scenes", lambda folder: {s: ["2020-01-01"] for s in sites} if folder == os.path.join(TRAIN_PAIRS, "pairs") else {})
    SE.main(["real", "--loro", "semantics/weights/soft/b0_{region}_s*.pt"])
    assert asked["split"] == "train" and asked["real"] and asked["levels"] == () and asked["pairs"] == TRAIN_PAIRS
    assert all(os.path.basename(p) == f"b0_{region[s]}_s{i}.pt" for s, ps in asked["files"].items() for i, p in enumerate(ps))
    log = json.loads((tmp_path / "training_real.json").read_text(encoding="utf-8"))
    assert log["split"] == "train" and set(log["summary"]) == {f"{w}_real" for w in SE.WAYS} and all(r["holds"] for r in log["summary"].values())
    assert not log["with_the_apps_numbers"]["updated_real"]["holds"]  # those were made for other maps than the ones made up here
    capsys.readouterr()


def test_there_is_no_way_to_ask_for_the_test_sites(capsys):
    for wrong in (["score"], ["fit"], ["real"], ["score", "--split", "test", "--clf", "x"], ["real", "--split", "test", "--loro", "x"]):
        with pytest.raises(SystemExit):
            SE.main(wrong)
    capsys.readouterr()


@pytest.mark.skipif(not os.path.exists(os.path.join(LOGS, "training.json")), reason="the fit has not been run")
def test_the_module_uses_the_numbers_of_the_log():
    from fusion import train_fusion as TF

    with open(os.path.join(LOGS, "training.json"), encoding="utf-8") as f:
        log = json.load(f)
    assert {r["aoi"] for r in log["rows"]} == set(TF.load_splits()["train"])
    for way, numbers in SU.WEIGHTS.items():
        assert list(numbers) == log["weights"][way] == SE.fit([r for r in log["rows"] if r["way"] == way])


@pytest.mark.skipif(not os.path.exists(os.path.join(LOGS, "val.json")), reason="the check has not been run")
def test_the_web_app_shows_the_doubt_where_the_check_allows_it():
    from fusion import train_fusion as TF

    with open(os.path.join(LOGS, "val.json"), encoding="utf-8") as f:
        log = json.load(f)
    assert {r["aoi"] for r in log["rows"]} == set(TF.load_splits()["val"]) and log["weights"] == {w: list(n) for w, n in SU.WEIGHTS.items()}
    assert {clouds: SE.kept(log["summary"], clouds) for clouds in SU.HOLDS} == {clouds: list(ways) for clouds, ways in SU.HOLDS.items()}
