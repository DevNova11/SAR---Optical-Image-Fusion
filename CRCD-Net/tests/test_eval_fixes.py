"""Review findings 1 and 2 (docs/notes/review_findings.md): composite SSIM, and a P2 downstream classifier for fusion evals."""
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from fusion import eval_fusion as EF  # noqa: E402
from fusion import train_fusion as TF  # noqa: E402


def _scene(seed=0, n=120):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n] / n
    base = np.stack([0.1 + 0.05 * np.sin(6 * xx + k) * np.cos(4 * yy) for k in range(4)], -1)
    s2 = np.clip(base + rng.normal(0, 0.01, base.shape), 0, TF.S2_SCALE).astype(np.float32)
    hide = np.zeros((n, n), bool)
    hide[30:80, 40:100] = True
    return s2, hide


def test_composite_ssim_depends_only_on_the_hidden_prediction():
    """The reviewer's evidence: same hidden values, different visible values -> plain SSIM differs, composite does not."""
    s2, hm = _scene()
    g = np.clip(TF._gaussian_fill(s2, ~hm), 0, TF.S2_SCALE)
    g_comp = np.where(hm[..., None], g, s2)
    plain = [float(EF.ssim_map(p, s2)[hm].mean()) for p in (g, g_comp)]
    comp = [EF.ssim_composite(p, s2, hm) for p in (g, g_comp)]
    assert plain[1] - plain[0] > 1e-3  # the bias the review found
    assert comp[0] == pytest.approx(comp[1], abs=1e-12)
    assert comp[0] == pytest.approx(plain[1], abs=1e-12)  # composite = plain SSIM of the composited image


def test_composite_ssim_is_one_for_a_perfect_fill():
    s2, hm = _scene(1)
    assert EF.ssim_composite(s2, s2, hm) == pytest.approx(1.0)


def test_stage_d_fusion_metrics_report_the_composite_too():
    from evaluation.stage_d_common import fusion_metrics

    s2, hm = _scene(2)
    p = np.clip(TF._gaussian_fill(s2, ~hm), 0, TF.S2_SCALE)
    m = fusion_metrics(p, s2, hm)
    assert m["ssim_composite"] == pytest.approx(EF.ssim_composite(p, s2, hm))


def test_add_eval_passes_the_classifier_only_when_given(tmp_path, monkeypatch):
    import program.jobs as J

    seen = []
    monkeypatch.setattr(J, "add", lambda jid, stage, cmd, **k: seen.append(cmd) or True)
    J.add_eval("x", "A")
    J.add_eval("y", "A", clf="semantics/weights/exp/c01_p2_saropt_s0.pt")
    assert "--clf" not in seen[0]
    assert seen[1][-2:] == ["--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"]


def test_rung2_evals_use_the_p2_classifier():
    import program.stage_a as A

    assert A.P2_CLF.endswith("c01_p2_saropt_s0.pt")


@pytest.mark.skipif(not os.path.exists(os.path.join(ROOT, "semantics/weights/exp/c01_p2_saropt_s0.pt")),
                    reason="P2 classifier not trained yet")
def test_p2_classifier_loads_through_the_single_scene_interface():
    from semantics.trained_classifier import TrainedLandCoverClassifier

    clf = TrainedLandCoverClassifier(os.path.join(ROOT, "semantics/weights/exp/c01_p2_saropt_s0.pt"))
    assert clf.use_sar and clf.model is not None


def test_stage_e_rescoring_never_overwrites_a_finished_eval(monkeypatch):
    import program.stage_e as E

    seen = []
    other = []
    monkeypatch.setattr(E, "add_eval", lambda name, stage, ckpt=None, clf=None: seen.append((name, ckpt, clf)) or True)
    monkeypatch.setattr(E, "add", lambda jid, stage, cmd, **k: other.append((jid, cmd, k["done"])) or True)
    E.plan()
    assert len(seen) == 10 and all(n.startswith("E_") and c == E.P2_CLF for n, _, c in seen)
    assert all(os.path.basename(k) == n[2:] + ".pt" for n, k, _ in seen)
    (jid, cmd, done), = other
    assert jid == "bench_stageB_pp" and "--temp-per-pipeline" in cmd and done.endswith("stageB_pp_val.json")
    assert sum(c.endswith(".pt") and "semantics" in c for c in cmd) == 24


def test_eval_fusion_refuses_the_test_split_without_phase5_and_loads_nothing(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("nothing may be loaded before the Phase 5 check")

    monkeypatch.setattr(EF, "load_fusion_model", boom)
    monkeypatch.setattr(TF, "load_splits", boom)
    monkeypatch.setattr(TF, "load_store", boom)
    with pytest.raises(SystemExit, match="Phase 5"):
        EF.main(["--ckpt", "x.pt", "--name", "n", "--split", "test"])
    with pytest.raises(SystemExit, match="Phase 5"):
        EF.evaluate_checkpoint("x.pt", split="test")
    with pytest.raises(SystemExit, match="Phase 5"):
        EF.load_eval_store("test", "data")
    with pytest.raises(ValueError):
        EF.check_split("train")


def test_eval_fusion_test_split_with_phase5_loads_only_test_aois(monkeypatch):
    seen = {}
    monkeypatch.setattr(TF, "load_splits", lambda *a, **k: {"train": ["tr"], "val": ["va"], "test": ["te1", "te2"]})
    monkeypatch.setattr(TF, "load_store", lambda d, aois: seen.setdefault("aois", list(aois)))
    EF.load_eval_store("test", "data", phase5_confirmed=True)
    assert seen["aois"] == ["te1", "te2"]
    EF.check_split("val")
    EF.check_split("select")
