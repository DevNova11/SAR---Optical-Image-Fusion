"""tools/job_queue.sh: every job runs once, dependencies are respected, failures propagate."""
import os
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "tools", "job_queue.sh")
BASH = shutil.which("bash")

pytestmark = pytest.mark.skipif(BASH is None, reason="bash not available")


def _run_workers(tmp_path, jobs, n_workers=2):
    q = tmp_path / "q"
    q.mkdir()
    (q / "jobs.tsv").write_text("\n".join(jobs) + "\n", encoding="utf-8", newline="\n")
    env = dict(os.environ, QUEUE_ROOT=str(tmp_path), QUEUE_DIR="q", QUEUE_POLL="1", QUEUE_EXIT_WHEN_EMPTY="1")
    procs = [subprocess.Popen([BASH, SCRIPT, str(i), "1", str(tmp_path / "locks")], env=env, cwd=str(tmp_path))
             for i in range(1, n_workers + 1)]
    for p in procs:
        assert p.wait(timeout=120) == 0
    return q


def test_each_job_runs_once_and_in_dependency_order(tmp_path):
    jobs = ["# comment line",
            "a\t-\techo a >> runs.txt",
            "b\ta\techo b >> runs.txt",
            "c\ta,b\techo c >> runs.txt",
            "d\t-\techo d >> runs.txt"]
    q = _run_workers(tmp_path, jobs)
    runs = (tmp_path / "runs.txt").read_text().split()
    assert sorted(runs) == ["a", "b", "c", "d"]          # each exactly once
    assert runs.index("a") < runs.index("b") < runs.index("c")
    for n in "abcd":
        assert (q / f"{n}.done").exists() and not (q / f"{n}.failed").exists()


def test_failure_marks_job_and_skips_dependents(tmp_path):
    jobs = ["bad\t-\texit 3",
            "child\tbad\techo child >> runs.txt",
            "free\t-\techo free >> runs.txt"]
    q = _run_workers(tmp_path, jobs, n_workers=1)
    assert (q / "bad.failed").read_text().strip() == "exit 3"
    assert "dependency failed" in (q / "child.failed").read_text()
    assert (tmp_path / "runs.txt").read_text().split() == ["free"]


def test_threads_exported_and_stdin_closed(tmp_path):
    jobs = ["t\t-\techo $OMP_NUM_THREADS > threads.txt; cat > stdin.txt"]
    _run_workers(tmp_path, jobs, n_workers=1)
    assert (tmp_path / "threads.txt").read_text().strip() == "1"
    assert (tmp_path / "stdin.txt").read_text() == ""
