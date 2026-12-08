"""Resumable sequential job runner for the CRCD-Net research program.

    python -I -u program/run_jobs.py [--wait-for FILE TEXT]

Jobs live in program/jobs.jsonl (one JSON object per line, appended by program/jobs.py helpers or by
"decider" jobs that plan the next rung of a search). Fields:
    id        unique name (log: logs/program/<id>.log)
    stage     label, e.g. "P2", "A", "B"
    cmd       argv list, run from the CRCD-Net root
    done      path (relative to CRCD-Net) that exists once the job has succeeded -> job is skipped
    max_hours hard timeout (default 6; the program rule is: no single run over 6 h without asking)
    barrier   true -> the runner records it and EXITS, so the orchestrating agent is notified at a stage end
Jobs run strictly in file order, one at a time (CPU-only machine). A failed or timed-out job is recorded in
logs/program/status.tsv and skipped on later passes (use --retry-failed to rerun). The file is re-read after
every job, so jobs appended while the runner works are picked up. Safe to kill and restart at any time:
completed jobs are detected by their `done` file, and the job in flight is simply rerun.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = os.path.join(ROOT, "program", "jobs.jsonl")
LOGDIR = os.path.join(ROOT, "logs", "program")
STATUS = os.path.join(LOGDIR, "status.tsv")
LOCK = os.path.join(ROOT, "program", ".runner.lock")


def read_jobs():
    if not os.path.exists(JOBS):
        return []
    with open(JOBS, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def read_status():
    st = {}
    if os.path.exists(STATUS):
        with open(STATUS, encoding="utf-8") as f:
            for line in f:
                p = line.rstrip("\n").split("\t")
                if len(p) >= 6:
                    st[p[0]] = p[5]  # last status wins
    return st


def write_status(job, t0, t1, result):
    os.makedirs(LOGDIR, exist_ok=True)
    with open(STATUS, "a", encoding="utf-8") as f:
        f.write("\t".join([job["id"], job.get("stage", ""), time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
                           time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t1)), f"{t1 - t0:.0f}", result]) + "\n")


def is_done(job):
    d = job.get("done")
    return bool(d) and os.path.exists(os.path.join(ROOT, d))


def job_state(job, status):
    """'done', 'failed' or 'pending'. The last status.tsv line wins over the done file (review finding 5): a job that
    ended in fail/timeout may have left a truncated done file, so it is 'failed' (rerun with --retry-failed), not
    'done'. A done file with no status line at all (results produced before the runner existed) counts as done.
    'ok:<note>' (e.g. 'ok:recovered', a result salvaged by hand and checked) counts as done."""
    st = status.get(job["id"], "")
    if st == "ok" or st.startswith("ok:"):
        return "done"
    if st.startswith(("fail", "timeout")):
        return "failed"
    return "done" if is_done(job) else "pending"


def keep_awake(on=True):
    """Ask Windows not to idle-sleep while the runner works (SetThreadExecutionState, the call media players use).
    It changes no power settings and is released when `on=False` or the process exits; a closed lid, choosing
    Sleep, or a flat battery still sleeps the machine. Returns True if the request was accepted."""
    if os.name != "nt":
        return False
    try:
        import ctypes

        es_continuous, es_system_required = 0x80000000, 0x00000001
        flags = es_continuous | (es_system_required if on else 0)
        return bool(ctypes.windll.kernel32.SetThreadExecutionState(flags))
    except Exception:
        return False


def pid_alive(pid):
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
        return str(pid) in out
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wait-for", nargs=2, metavar=("FILE", "TEXT"), help="block until FILE contains TEXT")
    ap.add_argument("--retry-failed", action="store_true")
    a = ap.parse_args()

    if os.path.exists(LOCK):
        with open(LOCK) as f:
            old = f.read().strip()
        if old.isdigit() and pid_alive(int(old)):
            sys.exit(f"another runner is active (pid {old})")
    with open(LOCK, "w") as f:
        f.write(str(os.getpid()))
    awake = keep_awake(True)
    print(f"keep-awake request: {'on' if awake else 'unavailable'}", flush=True)
    try:
        if a.wait_for:
            path, text = a.wait_for
            print(f"waiting for '{text}' in {path}", flush=True)
            while not (os.path.exists(path) and text in open(path, encoding="utf-8", errors="ignore").read()):
                time.sleep(30)
        while True:
            status = read_status()
            pending = None
            for job in read_jobs():
                state = job_state(job, status)
                if state == "done" or (state == "failed" and not a.retry_failed):
                    continue
                pending = job
                break
            if pending is None:
                print("QUEUE EMPTY", flush=True)
                return
            t0 = time.time()
            if pending.get("barrier"):
                write_status(pending, t0, t0, "ok")
                print(f"BARRIER {pending['id']} ({pending.get('stage', '')}) {time.strftime('%H:%M:%S')}", flush=True)
                return
            os.makedirs(LOGDIR, exist_ok=True)
            print(f"START {pending['id']} {time.strftime('%H:%M:%S')}", flush=True)
            with open(os.path.join(LOGDIR, f"{pending['id']}.log"), "w", encoding="utf-8") as log:
                try:
                    rc = subprocess.run(pending["cmd"], cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                        timeout=float(pending.get("max_hours", 6)) * 3600).returncode
                    result = "ok" if rc == 0 else f"fail:{rc}"
                except subprocess.TimeoutExpired:
                    result = "timeout"
            if result == "ok" and pending.get("done") and not is_done(pending):
                result = "fail:no-output"
            t1 = time.time()
            write_status(pending, t0, t1, result)
            print(f"END {pending['id']} {result} {(t1 - t0) / 60:.1f} min", flush=True)
    finally:
        keep_awake(False)
        if os.path.exists(LOCK):
            os.remove(LOCK)


if __name__ == "__main__":
    main()
