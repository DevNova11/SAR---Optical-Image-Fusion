"""The diagrams in docs/ (tools/make_diagrams.py): the scene is picked by rule, and the sizes come from the checkpoint."""
import importlib.util
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
_spec = importlib.util.spec_from_file_location("make_diagrams", os.path.join(ROOT, "tools", "make_diagrams.py"))
dg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dg)


def _row(aoi, gain, mix):
    return {"aoi": aoi, "date": "2020-02-01", "gain": gain, "mix": mix}


def test_pick_takes_the_middle_scene_not_the_best_looking_one():
    assert dg.pick([_row("a", 3.0, 9.0), _row("b", 1.0, 0.1), _row("c", -1.0, 9.0)])["aoi"] == "b"


def test_pick_breaks_a_shared_middle_by_the_more_even_mix_of_classes():
    got = dg.pick([_row("a", 4.0, 9.0), _row("b", 2.0, 0.2), _row("c", 1.0, 0.7), _row("d", 0.0, 9.0)])
    assert (got["aoi"], got["n"]) == ("c", 4)


def test_the_scene_comes_from_the_saved_validation_scores():
    rows = dg.load_gains()
    with open(os.path.join(ROOT, "evaluation", "splits.json"), encoding="utf-8") as f:
        val = set(json.load(f)["val"])
    assert len(rows) == 24 and {r["aoi"] for r in rows} == val
    assert dg.pick(rows)["aoi"] in val


def test_the_sizes_in_the_network_diagram_are_the_checkpoints():
    ckpt = os.path.join(ROOT, dg.CKPT)
    if not os.path.exists(ckpt):
        pytest.skip("the study's weights are not on this computer")
    f = dg.network_facts(ckpt)
    assert f["widths"] == [64, 128, 256, 512, 1024] and f["in_ch"] == 11 and f["steps"] == 2
    assert f"{f['params'] / 1e6:.1f}" == "66.8"  # as in docs/MODEL_CARD.md
    assert dg.training_sites() == 21
