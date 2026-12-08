"""Tests for the Stage A search code: FlexFusionNet variants, loss presets, the search grid and the job runner."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

torch = pytest.importorskip("torch")

from fusion.flex_model import FlexFusionNet, count_params  # noqa: E402
from fusion.train_flex import LOSS_PRESETS, flex_loss  # noqa: E402

NORM = {"s2_mean": [0.08, 0.1, 0.12, 0.25], "s2_std": [0.03, 0.04, 0.05, 0.07]}
VARIANTS = [("early", "separate"), ("mid", "separate"), ("mid", "shared"), ("late", "separate"),
            ("late", "shared"), ("xattn", "separate"), ("xattn", "shared")]


@pytest.mark.parametrize("fusion,branch", VARIANTS)
@pytest.mark.parametrize("head", ["plain", "refine"])
def test_every_variant_runs_on_odd_sizes_and_starts_at_the_prior(fusion, branch, head):
    m = FlexFusionNet(depth=3, base=8, fusion=fusion, sar_branch=branch, head=head, norm=NORM).eval()
    xo = torch.randn(1, 9, 37, 45)
    with torch.no_grad():
        out = m(torch.randn(1, 2, 37, 45), xo)
    assert out.shape == (1, 4, 37, 45) and torch.isfinite(out).all()
    prior = m._prior01(xo)
    assert torch.allclose(out, prior, atol=1e-4)  # zero-initialised heads (and refinement) = Gaussian fill


def test_shared_branch_has_fewer_parameters_than_separate():
    sep = FlexFusionNet(depth=3, base=8, fusion="mid", sar_branch="separate", norm=NORM)
    sha = FlexFusionNet(depth=3, base=8, fusion="mid", sar_branch="shared", norm=NORM)
    assert count_params(sha) < count_params(sep)


def test_refine_head_returns_all_stages_when_asked():
    m = FlexFusionNet(depth=3, base=8, head="refine", norm=NORM)
    m.return_all = True
    outs = m(torch.randn(2, 2, 32, 32), torch.randn(2, 9, 32, 32))
    assert isinstance(outs, list) and len(outs) == 3


def test_cross_attention_is_bounded_on_large_inputs():
    m = FlexFusionNet(depth=3, base=8, fusion="xattn", norm=NORM).eval()
    with torch.no_grad():
        out = m(torch.randn(1, 2, 200, 240), torch.randn(1, 9, 200, 240))  # 50x60 deepest grid, kv pooled to 24x24
    assert out.shape == (1, 4, 200, 240)


def test_gradients_reach_the_sar_branch():
    m = FlexFusionNet(depth=3, base=8, fusion="xattn", norm=NORM)
    for p in m.parameters():  # move off the zero-init so gradients flow end to end
        if p.dim() > 1 and p.abs().sum() == 0:
            torch.nn.init.normal_(p, std=0.01)
    out = m(torch.randn(2, 2, 32, 32), torch.randn(2, 9, 32, 32))
    out.mean().backward()
    assert m.stem_s.body[0].weight.grad.abs().sum() > 0


@pytest.mark.parametrize("preset", list(LOSS_PRESETS))
def test_loss_presets_are_finite_and_zero_at_the_target(preset):
    t = torch.rand(2, 4, 24, 24) * 0.9 + 0.05
    hm = torch.zeros(2, 24, 24)
    hm[:, 4:16, 4:16] = 1
    loss, _ = flex_loss(t.clone(), t, hm, 1 - hm, preset)
    assert torch.isfinite(loss) and float(loss) < 1e-3
    worse, _ = flex_loss((t * 0.5).clone(), t, hm, 1 - hm, preset)
    assert float(worse) > float(loss)


def test_search_grid_is_the_documented_63_configs():
    from program.stage_a import grid

    g = grid()
    assert len(g) == 63 and len({a["arch"] for a in g}) == 63
    assert sum(a["fusion"] == "early" for a in g) == 9


def test_keep_awake_request_is_safe_to_toggle():
    import program.run_jobs as R

    assert isinstance(R.keep_awake(True), bool)
    assert isinstance(R.keep_awake(False), bool)  # always released again


def test_runner_runs_in_order_skips_done_and_stops_at_barrier(tmp_path, monkeypatch):
    import program.run_jobs as R

    monkeypatch.setattr(R, "ROOT", str(tmp_path))
    monkeypatch.setattr(R, "JOBS", str(tmp_path / "jobs.jsonl"))
    monkeypatch.setattr(R, "LOGDIR", str(tmp_path / "logs"))
    monkeypatch.setattr(R, "STATUS", str(tmp_path / "logs" / "status.tsv"))
    monkeypatch.setattr(R, "LOCK", str(tmp_path / ".lock"))
    (tmp_path / "already.txt").write_text("x")
    py = sys.executable
    jobs = [
        {"id": "skip_me", "cmd": [py, "-c", "raise SystemExit(3)"], "done": "already.txt"},
        {"id": "make", "cmd": [py, "-c", "open('made.txt','w').write('1')"], "done": "made.txt"},
        {"id": "boom", "cmd": [py, "-c", "raise SystemExit(2)"], "done": "never.txt"},
        {"id": "stop", "barrier": True, "cmd": []},
        {"id": "after", "cmd": [py, "-c", "open('after.txt','w').write('1')"], "done": "after.txt"},
    ]
    (tmp_path / "jobs.jsonl").write_text("\n".join(json.dumps(j) for j in jobs) + "\n")
    monkeypatch.setattr(sys, "argv", ["run_jobs.py"])
    R.main()
    assert (tmp_path / "made.txt").exists() and not (tmp_path / "after.txt").exists()
    status = (tmp_path / "logs" / "status.tsv").read_text()
    assert "boom" in status and "fail:2" in status and "skip_me" not in status
    R.main()  # second pass: barrier already recorded, failed job skipped, continues to 'after'
    assert (tmp_path / "after.txt").exists()


def test_job_state_trusts_the_last_status_over_a_done_file(tmp_path, monkeypatch):
    """Review finding 5: a job killed mid-write leaves a truncated done file; it must stay 'failed', not 'done'."""
    import program.run_jobs as R

    monkeypatch.setattr(R, "ROOT", str(tmp_path))
    (tmp_path / "out.json").write_text('{"levels": {')
    job = {"id": "eval_x", "done": "out.json"}
    assert R.job_state(job, {}) == "done"  # produced before the runner existed
    assert R.job_state(job, {"eval_x": "timeout"}) == "failed"
    assert R.job_state(job, {"eval_x": "fail:1"}) == "failed"
    assert R.job_state(job, {"eval_x": "ok:recovered"}) == "done"
    assert R.job_state({"id": "y", "done": "missing.json"}, {}) == "pending"
    assert R.job_state({"id": "y", "done": "missing.json"}, {"y": "ok"}) == "done"


def test_retry_failed_reruns_a_job_whose_done_file_is_truncated(tmp_path, monkeypatch):
    import program.run_jobs as R

    for k, v in (("ROOT", tmp_path), ("JOBS", tmp_path / "jobs.jsonl"), ("LOGDIR", tmp_path / "logs"),
                 ("STATUS", tmp_path / "logs" / "status.tsv"), ("LOCK", tmp_path / ".lock")):
        monkeypatch.setattr(R, k, str(v))
    py = sys.executable
    (tmp_path / "jobs.jsonl").write_text(json.dumps(
        {"id": "w", "cmd": [py, "-c", "open('w.json','w').write('{\"ok\": 1}')"], "done": "w.json"}) + "\n")
    (tmp_path / "w.json").write_text('{"tr')
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "status.tsv").write_text("w\tA\t0\t0\t0\ttimeout\n")
    monkeypatch.setattr(sys, "argv", ["run_jobs.py"])
    R.main()
    assert (tmp_path / "w.json").read_text() == '{"tr'  # failed jobs are skipped without --retry-failed
    monkeypatch.setattr(sys, "argv", ["run_jobs.py", "--retry-failed"])
    R.main()
    assert json.loads((tmp_path / "w.json").read_text()) == {"ok": 1}


def test_deciders_queue_the_next_step_before_marking_themselves_done(tmp_path, monkeypatch):
    """Review finding 9: a kill between mark() and decider() must not leave the program with no next step."""
    import program.stage_a as A

    calls = []
    monkeypatch.setattr(A, "ranked", lambda prefix: [])
    monkeypatch.setattr(A, "decider", lambda step, done: calls.append(("decider", step)))
    monkeypatch.setattr(A, "add", lambda jid, *a, **k: calls.append(("add", jid)))
    monkeypatch.setattr(A, "mark", lambda name, payload: calls.append(("mark", name)))
    A.promote1()
    A.promote_loss()
    A.promote2()
    assert calls == [("decider", "promote_loss"), ("mark", "promote1.json"),
                     ("decider", "promote2"), ("mark", "promote_loss.json"),
                     ("decider", "summary"), ("add", "A_barrier"), ("mark", "promote2.json")]
