"""Regression tests for the fixes made by the correctness review (docs/notes/review_findings.md). Synthetic, no data/ reads.

F1  `--eval-only --split test` in semantics/train_classifier.py and fusion/train_fusion.py loaded the frozen test AOIs
    with no Phase 5 gate (every other tool requires --phase5-confirmed). Both now refuse before anything is loaded.
F2  fusion/train_flex.py timing is robust to a laptop sleep, so program/stage_a.py cannot skip a config "over the cap".
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

torch = pytest.importorskip("torch")
torch.set_num_threads(2)

import fusion.train_fusion as TF  # noqa: E402
import semantics.train_classifier as TC  # noqa: E402


def _no_data(*a, **k):
    raise AssertionError("a data loader was called: the test split must be refused before any scene is read")


@pytest.fixture
def no_loaders(monkeypatch):
    for mod, names in ((TC, ("load_labeled_store", "load_store")), (TF, ("load_store",))):
        for n in names:
            monkeypatch.setattr(mod, n, _no_data)


@pytest.mark.parametrize("module", [TC, TF], ids=["train_classifier", "train_fusion"])
def test_eval_only_test_split_needs_phase5_flag(module, monkeypatch, tmp_path, no_loaders):
    ck = str(tmp_path / "missing.pt")
    monkeypatch.setattr(sys, "argv", ["x", "--eval-only", "--split", "test", "--out", ck, "--device", "cpu"])
    with pytest.raises(SystemExit) as e:
        module.main()
    assert "Phase 5" in str(e.value)


@pytest.mark.parametrize("module", [TC, TF], ids=["train_classifier", "train_fusion"])
def test_phase5_flag_lets_the_guard_pass(module, monkeypatch, tmp_path, no_loaders):
    # with the flag the guard is passed; the run then stops at the (missing) checkpoint, still before any data load
    ck = str(tmp_path / "missing.pt")
    monkeypatch.setattr(sys, "argv", ["x", "--eval-only", "--split", "test", "--phase5-confirmed", "--out", ck,
                                      "--device", "cpu"])
    with pytest.raises(FileNotFoundError):
        module.main()


def test_val_eval_only_is_not_affected(monkeypatch, tmp_path, no_loaders):
    ck = str(tmp_path / "missing.pt")
    monkeypatch.setattr(sys, "argv", ["x", "--eval-only", "--split", "val", "--out", ck, "--device", "cpu"])
    with pytest.raises(FileNotFoundError):  # unchanged path: straight to torch.load
        TF.main()


# F2  A laptop sleep inside one iteration (p2_crcdnet_s0, 2026-11-24: one 25-iteration interval took 54078 s) inflated
#     train_flex's wall-clock sec_per_it, and program/stage_a.projected_hours would then skip that config as "over the
#     cap" -> a promoted architecture silently dropped from the search. train_flex now writes medians.
def test_robust_timing_ignores_one_sleep_spike():
    from fusion.train_flex import robust_timing

    it_times = [1.0] * 149 + [54_000.0]  # 150 rung-0 iterations, one of them spans a sleep
    t = robust_timing(it_times, [30.0], 150)
    assert t["sec_per_it"] == pytest.approx(1.0)
    assert t["sec_per_it_mean"] > 300  # the raw mean is still recorded
    assert t["eval_sec"] == pytest.approx(30.0)


def _ref(sec_per_it, seconds, eval_sec=None):
    r = {"sec_per_it": sec_per_it, "config": {"patch": 96}, "history": [{"iter": 150}], "iters_done": 150,
         "seconds": seconds}
    if eval_sec is not None:
        r["eval_sec"] = eval_sec
    return r


def test_projection_with_robust_timing_stays_under_the_cap():
    from fusion.train_flex import robust_timing
    from program.stage_a import MAX_H, R1, projected_hours

    t = robust_timing([1.0] * 149 + [54_000.0], [30.0], 150)
    clean = projected_hours(_ref(1.0, 180, 30.0), R1)
    slept = projected_hours(_ref(t["sec_per_it"], 54_179 + 30, t["eval_sec"]), R1)
    assert slept == pytest.approx(clean) and slept < MAX_H
    # what the old wall-clock fields gave for the same run: far over the cap -> the config would have been skipped
    assert projected_hours(_ref(t["sec_per_it_mean"], 54_179 + 30), R1) > MAX_H


def test_projection_of_old_summaries_is_unchanged():
    from program.stage_a import R1, projected_hours

    ref = _ref(1.0, 180)  # no eval_sec key: the original formula
    sp = 1.0 * (128 / 96) ** 2
    assert projected_hours(ref, R1) == pytest.approx((sp * 600 + (180 - 150) * 3) / 3600)
