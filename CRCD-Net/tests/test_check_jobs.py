"""tools/check_jobs.py, and the finish-marker guard it asks for, run through tools/job_queue.sh."""
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools import check_jobs as CJ  # noqa: E402

SCRIPT = os.path.join(ROOT, "tools", "job_queue.sh")
BASH = shutil.which("bash")

TRAIN = ("train_a\t-\ttimeout 12h python -I -u fusion/train_flex.py --name a_s1 --seed 1 --json-dir logs/postP5/train"
         " > logs/postP5/train/a_s1.out 2>&1 && test -f logs/postP5/train/a_s1.done")
EVAL = ("eval_a\ttrain_a\ttest -f logs/postP5/train/a_s1.done || exit 3; timeout 6h python -I -u evaluation/loro.py eval"
        " --ckpt fusion/weights/postP5/a_s1.pt --out-dir logs/postP5")
AGG = "agg\teval_a\tpython -I evaluation/loro.py aggregate --name a_s1"


def _check(lines, done=()):
    jobs, bad = CJ.parse("\n".join(lines))
    return CJ.problems(jobs, set(done), bad)


def test_guarded_list_passes_and_comments_are_skipped():
    assert _check(["# a comment", "", TRAIN, EVAL, AGG]) == []
    assert CJ.train_marker(TRAIN) == "logs/postP5/train/a_s1.done"
    assert CJ.train_marker(AGG) is None


def test_missing_guards_unknown_deps_duplicates_and_bad_lines_are_reported():
    unguarded_train = TRAIN.split(" && test -f")[0]
    unguarded_eval = EVAL.replace("test -f logs/postP5/train/a_s1.done || exit 3; ", "")
    found = _check([unguarded_train, unguarded_eval, "agg\teval_a,eval_b\tx", "agg\t-\ty", "no tabs here"])
    text = "\n".join(found)
    assert "train_a: training command must end with '&& test -f logs/postP5/train/a_s1.done'" in text
    assert "eval_a: reads a_s1.pt but does not start with 'test -f logs/postP5/train/a_s1.done || exit N;'" in text
    assert "agg: unknown dependency eval_b" in text
    assert "duplicate job name: agg" in text
    assert "malformed line: no tabs here" in text


def test_jobs_already_done_are_not_checked():
    unguarded_eval = EVAL.replace("test -f logs/postP5/train/a_s1.done || exit 3; ", "")
    assert _check([TRAIN, unguarded_eval, AGG], done={"eval_a"}) == []


def test_main_reads_done_markers_from_the_queue_dir(tmp_path, capsys):
    q = tmp_path / "q"
    q.mkdir()
    (q / "jobs.tsv").write_text("\n".join([TRAIN.split(" && test -f")[0], EVAL, AGG]) + "\n", encoding="utf-8")
    assert CJ.main([str(q / "jobs.tsv")]) == 1
    (q / "train_a.done").write_text("")
    assert CJ.main([str(q / "jobs.tsv")]) == 0
    assert "3 jobs, 2 not done, 0 problem(s)" in capsys.readouterr().out


@pytest.mark.skipif(BASH is None, reason="bash not available")
def test_a_training_that_exits_0_without_its_marker_fails_and_its_eval_never_runs(tmp_path):
    """The 22 Dec case: the killed run returned 0. With the guard the queue marks it failed, not done."""
    q = tmp_path / "q"
    q.mkdir()
    (tmp_path / "logs" / "postP5" / "train").mkdir(parents=True)
    jobs = [
        "train_a\t-\ttrue && test -f logs/postP5/train/a_s1.done",
        "eval_a\ttrain_a\ttest -f logs/postP5/train/a_s1.done || exit 3; echo scored > scored.txt",
        "train_b\t-\ttouch logs/postP5/train/b_s1.done && test -f logs/postP5/train/b_s1.done",
        "eval_b\ttrain_b\ttest -f logs/postP5/train/b_s1.done || exit 3; echo scored > scored_b.txt",
    ]
    (q / "jobs.tsv").write_text("\n".join(jobs) + "\n", encoding="utf-8", newline="\n")
    env = dict(os.environ, QUEUE_ROOT=str(tmp_path), QUEUE_DIR="q", QUEUE_POLL="1", QUEUE_EXIT_WHEN_EMPTY="1")
    p = subprocess.Popen([BASH, SCRIPT, "1", "1", str(tmp_path / "locks")], env=env, cwd=str(tmp_path))
    assert p.wait(timeout=120) == 0
    assert (q / "train_a.failed").exists() and not (q / "train_a.done").exists()
    assert "dependency failed" in (q / "eval_a.failed").read_text()
    assert not (tmp_path / "scored.txt").exists()
    assert (q / "train_b.done").exists() and (q / "eval_b.done").exists()
    assert (tmp_path / "scored_b.txt").exists()


def test_a_job_depending_on_a_failed_job_is_reported_until_it_points_at_the_rerun(tmp_path, capsys):
    q = tmp_path / "q"
    q.mkdir()
    rerun = TRAIN.replace("train_a\t", "train_a_rerun\t")
    (q / "jobs.tsv").write_text("\n".join([TRAIN, EVAL, AGG]) + "\n", encoding="utf-8")
    (q / "train_a.failed").write_text("exit 1")
    assert CJ.main([str(q / "jobs.tsv")]) == 1
    assert "eval_a: depends on failed job train_a (it would be skipped)" in capsys.readouterr().out
    (q / "jobs.tsv").write_text("\n".join([TRAIN, rerun, EVAL.replace("eval_a\ttrain_a\t", "eval_a\ttrain_a_rerun\t"), AGG]) + "\n",
                                encoding="utf-8")
    assert CJ.main([str(q / "jobs.tsv")]) == 0
    assert "4 jobs, 3 not done, 0 problem(s)" in capsys.readouterr().out
