"""The scene on the web app's first screen is picked by rule (tools/make_home_example.py): the middle pair by mean gain
over the training seeds, never the best-looking one."""
import importlib.util
import json
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("make_home_example", os.path.join(ROOT, "tools", "make_home_example.py"))
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)


def _pair(gains, floor):
    return {s: {"model": {"psnr": 20.0 + g}, "gaussian_fill": {"psnr": 20.0}, "visible_floor": {"psnr": floor}} for s, g in zip(ex.SEEDS, gains)}


def test_pick_takes_the_middle_pair_by_the_mean_over_seeds():
    pairs = {
        ("a", "2020-01-01"): _pair((3.0, 3.0, 3.0), 30.0),  # the largest gain is not picked
        ("b", "2020-01-01"): _pair((0.0, 0.0, 3.0), 10.0),  # mean 1.0: the middle, although two seeds gain nothing
        ("c", "2020-01-01"): _pair((-1.0, -1.0, -1.0), 30.0),
    }
    got = ex.pick(pairs)
    assert (got["aoi"], got["rank"], got["n"], got["middle_ranks"]) == ("b", 2, 3, [2])
    assert got["gain"] == pytest.approx(1.0)


def test_pick_breaks_a_shared_middle_by_the_better_matched_clear_image():
    pairs = {(k, "2020-01-01"): _pair((g, g, g), f) for k, g, f in (("a", 4.0, 40.0), ("b", 2.0, 20.0), ("c", 1.0, 25.0), ("d", 0.0, 40.0))}
    got = ex.pick(pairs)
    assert got["aoi"] == "c"  # of the two in the middle, b and c, the one whose clear image matches better
    assert got["middle_ranks"] == [2, 3] and got["rank"] == 3


def test_the_saved_example_is_the_one_the_rule_picks():
    """The numbers printed on Home belong to the picked scene, and that scene is a validation one."""
    with open(os.path.join(ex.OUT, "example.json"), encoding="utf-8") as f:
        saved = json.load(f)
    got = ex.pick(ex.load_pairs())
    assert (saved["aoi"], saved["t"], saved["rank"], saved["pairs"]) == (got["aoi"], got["t"], got["rank"], got["n"])
