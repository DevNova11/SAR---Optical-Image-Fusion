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


def test_the_other_fill_is_ranked_on_the_same_scene(tmp_path):
    p = tmp_path / "logs" / "multidate" / "real_T2_val.json"
    p.parent.mkdir(parents=True)
    row = lambda a, fill, g: {"aoi": a, "date": "2020-01-01", "fill": fill, "model": {"psnr": 20 + g}, "gaussian_fill": {"psnr": 20}}  # noqa: E731
    obj = {"split": "val", "rows": [row("a", "regression", 3), row("b", "regression", 5), row("c", "regression", 1), row("a", "regression_past", 9)]}
    p.write_text(json.dumps(obj), encoding="utf-8")
    assert [ex.rank_dates(a, "2020-01-01", str(tmp_path)) for a in "bac"] == [1, 2, 3]
    p.write_text(json.dumps({**obj, "split": "test"}), encoding="utf-8")
    with pytest.raises(SystemExit):
        ex.rank_dates("a", "2020-01-01", str(tmp_path))


def test_a_crop_stays_on_the_image():
    assert ex.crop_around((100, 100, 109, 109), (400, 400)) == (69, 69)  # 72 pixels around the middle of the box
    assert ex.crop_around((0, 390, 5, 399), (400, 400)) == (0, 328)


def test_an_outline_runs_along_the_pixel_edges_and_keeps_holes():
    assert ex.outline([[1]]) == "M0 0L1 0L1 1L0 1Z"
    assert ex.outline([[0, 1, 1], [0, 1, 1]]) == "M1 0L3 0L3 2L1 2Z"  # corners only, no points along a straight edge
    ring = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]
    loops = ex.outline(ring).split("Z")[:-1]
    assert len(loops) == 2 and loops[0].startswith("M0 0") and "1 1" in loops[1]
    assert ex.outline([[1, 0], [0, 1]]).count("Z") in (1, 2)  # two pixels that touch at a corner: closed either way
    assert ex.outline([[0, 0]]) == ""


def test_the_outline_holds_exactly_the_marked_pixels():
    import re

    import numpy as np
    from skimage.draw import polygon2mask

    rng = np.random.default_rng(3)
    from skimage import measure
    blob = measure.label(rng.random((30, 30)) < 0.62, connectivity=2)
    mask = blob == 1 + np.bincount(blob[blob > 0])[1:].argmax()
    inside = np.zeros((300, 300), bool)
    for loop in ex.outline(mask).split("Z")[:-1]:  # even-odd, as a browser fills nested loops
        xy = np.array(re.findall(r"(\d+) (\d+)", loop), float)
        inside ^= polygon2mask((300, 300), xy[:, ::-1] * 10 - 0.5)
    assert (inside[5::10, 5::10] == mask).all()


def test_the_saved_change_is_a_validation_site_and_the_first_of_its_list():
    with open(os.path.join(ex.OUT, "change.json"), encoding="utf-8") as f:
        saved = json.load(f)
    with open(os.path.join(ex.OUT, "example.json"), encoding="utf-8") as f:
        assert saved["aoi"] == json.load(f)["aoi"]  # the site on the first screen
    with open(os.path.join(ROOT, "evaluation", "splits.json"), encoding="utf-8") as f:
        assert saved["aoi"] in json.load(f)["val"]
    assert saved["spots"][0]["rank"] == 1 and saved["dates"] == sorted(saved["dates"])
    for s in saved["spots"]:
        assert 0 < s["step"] < len(saved["dates"]) and s["likelihood"] >= saved["at_least"]
        assert s["classes"][s["step"]] == s["to"] and s["path"].startswith("M")
    assert all(os.path.exists(os.path.join(ex.OUT, f"change_{d}.webp")) for d in saved["dates"])


def test_the_saved_example_is_the_one_the_rule_picks():
    """The numbers printed on Home belong to the picked scene, and that scene is a validation one."""
    with open(os.path.join(ex.OUT, "example.json"), encoding="utf-8") as f:
        saved = json.load(f)
    got = ex.pick(ex.load_pairs())
    assert (saved["aoi"], saved["t"], saved["rank"], saved["pairs"]) == (got["aoi"], got["t"], got["rank"], got["n"])
    assert saved["refs"] == sorted(saved["refs"]) and saved["t"] not in saved["refs"]
    assert saved["rank_dates"] == ex.rank_dates(saved["aoi"], saved["t"])
