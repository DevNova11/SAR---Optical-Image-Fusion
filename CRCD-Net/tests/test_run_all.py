"""Tests for run_all.py: dry run and status on TEMPORARY queue/status files, the Phase 5 guard, the runner-segment
rules. Nothing is executed: every path that could start a process or read pixels is patched to fail the test.
The real program/jobs.jsonl must be byte-identical afterwards. No torch import, no data/ pixels.

    python -I -m pytest -q tests/test_run_all.py
"""
import contextlib
import hashlib
import io
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import run_all as RA  # noqa: E402

REAL_JOBS = os.path.join(ROOT, "program", "jobs.jsonl")
PY = ["python", "-I", "-u"]
MISSING = "logs/__run_all_test_never_exists__.json"


def _md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest() if os.path.exists(p) else ""


@pytest.fixture(autouse=True)
def no_execution(monkeypatch):
    """Fail loudly if anything would run, and check the real queue is untouched."""
    before = _md5(REAL_JOBS)

    def boom(*a, **k):
        raise AssertionError("run_all tried to execute something in a test")

    monkeypatch.setattr(RA, "_execute", boom)
    monkeypatch.setattr(RA, "_run_runner", boom)
    monkeypatch.setattr(RA, "run_checks", boom)
    monkeypatch.setattr(RA, "runner_pid", lambda: None)  # no tasklist call
    yield
    assert _md5(REAL_JOBS) == before, "program/jobs.jsonl changed"
    import program.jobs as PJ

    assert os.path.abspath(PJ.JOBS) == os.path.abspath(REAL_JOBS)


def _write(tmp_path, jobs, status_rows=()):
    jp, sp = tmp_path / "jobs.jsonl", tmp_path / "status.tsv"
    jp.write_text("".join(json.dumps(j) + "\n" for j in jobs), encoding="utf-8")
    sp.write_text("".join("\t".join(map(str, r)) + "\n" for r in status_rows), encoding="utf-8")
    return str(jp), str(sp)


def _job(jid, stage, cmd, done=MISSING, max_hours=2, **kw):
    return {"id": jid, "stage": stage, "cmd": PY + cmd, "done": done, "max_hours": max_hours, **kw}


QUEUE = [
    _job("eval_a", "P2", ["fusion/eval_fusion.py", "--ckpt", "x.pt", "--name", "a"], done="README.md"),
    _job("eval_b", "P2", ["fusion/eval_fusion.py", "--ckpt", "y.pt", "--name", "b"]),
    _job("train_bad", "P2", ["fusion/train_unet.py", "--name", "bad"], max_hours=6),
    _job("sneaky_test", "B", ["evaluation/classifier_benchmark.py", "--split", "test"]),
    {"id": "P2_barrier", "stage": "P2", "cmd": [], "done": "", "max_hours": 0, "barrier": True},
    _job("after_barrier", "A", ["fusion/train_flex.py", "--iters", "150"]),
]
STATUS = [
    ("eval_a", "P2", "2026-11-24 00:00:00", "2026-11-24 00:06:00", 360, "ok"),
    ("train_bad", "P2", "2026-11-24 00:06:00", "2026-11-24 00:07:00", 60, "fail:1"),
]


def _dry_json(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert RA.main(argv) == 0
    return json.loads(buf.getvalue())


def test_dry_run_temp_queue(tmp_path, monkeypatch):
    # hermetic: the real docs/final_protocol.md now has a phase5-jobs block (tests/test_final_protocol.py covers it)
    monkeypatch.setattr(RA, "phase5_jobs", lambda *a, **k: ([], "none in this test"))
    jp, sp = _write(tmp_path, QUEUE, STATUS)
    p = _dry_json(["--dry-run", "--json", "--no-simulate", "--jobs", jp, "--status-file", sp])
    rows = {r["id"]: r for r in p["rows"]}
    assert rows["eval_a"]["state"] == "done" and rows["eval_a"]["source"] == "measured"
    assert rows["eval_a"]["est_hours"] == pytest.approx(0.1) and rows["eval_a"]["remaining_hours"] == 0
    assert rows["eval_b"]["state"] == "pending" and rows["eval_b"]["source"] == "similar"  # median of eval_a
    assert rows["train_bad"]["state"] == "failed" and rows["train_bad"]["remaining_hours"] == 0
    assert rows["after_barrier"]["source"] == "default"
    assert rows["after_barrier"]["est_hours"] == RA.DEFAULT_HOURS["fusion/train_flex.py:150it"]
    assert rows["P2_barrier"]["est_hours"] == 0 and rows["P2_barrier"]["barrier"]
    # runner rules: done + failed skipped, stops at the first barrier
    assert p["runner_segment"] == ["eval_b", "sneaky_test", "P2_barrier"]
    assert p["phase5_jobs"] == ["sneaky_test"]
    assert "Phase 5" in p["runner_segment_refusal"]
    assert p["totals"]["P2"]["done"] == 1 and p["totals"]["P2"]["failed"] == 1
    assert p["data"]["splits"]["test"]["aois"] == 7  # counted by name only


def test_dry_run_stage_filter_and_text(tmp_path):
    jp, sp = _write(tmp_path, QUEUE, STATUS)
    p = _dry_json(["--dry-run", "--json", "--no-simulate", "--stage", "a", "--jobs", jp, "--status-file", sp])
    assert {r["stage"] for r in p["rows"]} == {"A"} and p["stages"] == ["A"]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        RA.main(["--dry-run", "--no-simulate", "--jobs", jp, "--status-file", sp])
    out = buf.getvalue()
    assert "DRY RUN" in out and "sneaky_test" in out and "PHASE5" in out and "total CPU hours left" in out
    with pytest.raises(SystemExit):
        RA.main(["--dry-run", "--stage", "Z", "--jobs", jp])


def test_dry_run_simulates_planners_on_a_scratch_copy(tmp_path, monkeypatch):
    jp, sp = _write(tmp_path, [], [])
    # as at the start of the program: no decider has run yet (the real logs/ may already hold their done files)
    monkeypatch.setattr(RA, "_decider_done", lambda path: False)
    p = RA.build_plan(jp, sp, stages=None, simulate=True)
    rows = {r["id"]: r for r in p["rows"]}
    # plan_initial.py (P2 + B0 + Stage A rung 0), stage_b.py, stage_c.py plan (decider), stage_d.py
    assert rows["p2_crcdnet_s0"]["origin"] == "planner plan_initial.py" and rows["p2_crcdnet_s0"]["state"] == "planned"
    assert rows["r0_d3_w32_early"]["stage"] == "A"
    assert rows["bench_stageB"]["origin"] == "planner stage_b.py plan"
    assert rows["C_queue"]["origin"] == "planner stage_c.py plan"
    assert any(r["stage"] == "D" and r["source"] == "planner" for r in p["rows"])
    # decider forecasts: Stage A rungs and the Stage C jobs, with the Stage C planner's own projection
    assert any(r["state"] == "projected" and r["id"].startswith("r2_") for r in p["rows"])
    assert rows["C_train_cc01_p2_saropt_s0"]["source"] == "planner"
    assert rows["C_train_cc01_p2_saropt_s0"]["est_hours"] == pytest.approx(4.0)
    assert p["hours_left_total"] > 0
    assert open(jp, encoding="utf-8").read() == ""  # the temp queue itself is untouched too


def test_deciders_that_already_ran_are_not_forecast_again(monkeypatch):
    monkeypatch.setattr(RA, "_decider_done", lambda path: True)  # Stage A finished, Stage C queued
    rows = RA.project_deciders(set(), [])
    assert rows == []
    monkeypatch.setattr(RA, "_decider_done", lambda path: path.endswith(("promote1.json", "promote_loss.json")))
    ids = [r["id"] for r in RA.project_deciders(set(), [])]
    assert any(i.startswith("r2_") for i in ids) and not any(i.startswith(("r1_", "rl_")) for i in ids)
    assert "A_barrier" in ids and "C_barrier" in ids


def test_phase5_detection():
    assert RA.is_phase5({"stage": "P5", "cmd": []})
    assert RA.is_phase5({"stage": "B", "cmd": ["x.py", "--split", "test"]})
    assert RA.is_phase5({"stage": "B", "cmd": ["x.py", "--split=test"]})
    assert RA.is_phase5({"stage": "B", "cmd": ["x.py", "--calib-split", "test"]})
    assert RA.is_phase5({"stage": "F", "cmd": ["make_figures.py", "--allow-test"]})
    assert RA.is_phase5({"stage": "C", "cmd": ["x.py", "--phase5-confirmed"]})
    assert not RA.is_phase5({"stage": "B", "cmd": ["x.py", "--split", "val", "--name", "test"]})


def test_segment_refusal_rules():
    seg = [{"id": "a", "stage": "B", "cmd": ["x.py"]}, {"id": "t", "stage": "B", "cmd": ["x.py", "--split", "test"]}]
    assert "Phase 5" in RA.segment_refusal(seg, None, phase5_confirmed=False)
    assert RA.segment_refusal(seg, None, phase5_confirmed=True) is None
    assert "file order" in RA.segment_refusal(seg, {"A"}, phase5_confirmed=True)
    assert RA.segment_refusal(seg[:1], {"B"}, phase5_confirmed=False) is None


def test_stage_p5_is_refused_without_the_flag():
    with pytest.raises(SystemExit) as e:
        RA.main(["--stage", "P5"])
    assert e.value.code == 3
    with pytest.raises(SystemExit) as e:
        RA.main(["--stage", "P2,P5", "--steps", "plan"])
    assert e.value.code == 3


def test_real_run_rejects_a_custom_queue_file(tmp_path):
    jp, sp = _write(tmp_path, QUEUE, STATUS)
    assert RA.main(["--jobs", jp, "--status-file", sp, "--steps", "plan"]) == 2


def test_phase5_jobs_block(tmp_path):
    p = tmp_path / "final_protocol.md"
    assert RA.phase5_jobs(str(p))[0] == []
    good = {"id": "P5_clf", "cmd": PY + ["evaluation/classifier_benchmark.py", "--split", "test", "--phase5-confirmed"],
            "done": "results/x.json", "max_hours": 3}
    p.write_text("# protocol\n```phase5-jobs\n" + json.dumps(good) + "\n```\n", encoding="utf-8")
    jobs, why = RA.phase5_jobs(str(p))
    assert why == "" and jobs[0]["stage"] == "P5" and RA.is_phase5(jobs[0])
    bad = dict(good, cmd=PY + ["evaluation/classifier_benchmark.py", "--split", "test"])
    p.write_text("```phase5-jobs\n" + json.dumps(bad) + "\n```\n", encoding="utf-8")
    jobs, why = RA.phase5_jobs(str(p))
    assert jobs == [] and "--phase5-confirmed" in why


def test_inflated_wall_time_is_not_reused():
    jobs = [_job("slow", "P2", ["fusion/train_fusion.py"], max_hours=6),
            _job("next", "P2", ["fusion/train_fusion.py"], max_hours=6)]
    measured = {"slow": 15.4}
    assert RA.inflated(jobs, measured) == {"slow"}
    assert RA.similar_hours(jobs, measured) == {}
    h, src = RA.estimate(jobs[1], measured, {}, RA.similar_hours(jobs, measured))
    assert (h, src) == (RA.DEFAULT_HOURS["fusion/train_fusion.py"], "default")


def test_status_summary(tmp_path):
    jp, sp = _write(tmp_path, QUEUE, STATUS)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert RA.main(["--status", "--json", "--jobs", jp, "--status-file", sp]) == 0
    s = json.loads(buf.getvalue())
    assert s["per_stage"]["P2"]["done"] == 1 and s["per_stage"]["P2"]["failed"] == 1
    assert s["next"] == "eval_b" and s["next_barrier"] == "P2_barrier"
    assert s["failed"][0][0] == "train_bad" and s["failed"][0][2].endswith("train_bad.log")


def test_inventory_reads_names_only(tmp_path):
    for n in ("aoi_x_2020-02-01_S1.tif", "aoi_x_2020-02-01_S2.tif", "aoi_x_2020-02-01_DW.tif",
              "aoi_y_2021-01-01_S2.tif", "notes.json"):
        (tmp_path / n).write_bytes(b"not a tiff")  # would fail if anything opened them as rasters
    inv = RA.inventory(str(tmp_path))
    assert inv == {"aoi_x": {"2020-02-01": {"S1", "S2", "DW"}}, "aoi_y": {"2021-01-01": {"S2"}}}
