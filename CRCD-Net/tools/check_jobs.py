"""Check a tools/job_queue.sh job list before workers read it (post hoc, 2026-12-27).

    python -I tools/check_jobs.py [jobs.tsv] [--queue-dir logs/postP5/queue]

Reports, for jobs that are not done yet (no <queue-dir>/<name>.done):
  - a line that is not three TAB-separated fields, a duplicate name, or a dependency that is not a job in the list;
  - a dependency that has failed (<queue-dir>/<name>.failed): the queue would skip the job as "dependency failed",
    so after a cut-off run the rerun gets a new name and its dependents must point at it before workers start;
  - a training job (`fusion/train_flex.py --name N ... --json-dir D`) whose command does not end with
    `&& test -f D/N.done`: on 22 Dec a run killed by a shutdown exited 0 and the queue marked it done, so a training
    job only counts as done if the trainer wrote its own finish marker;
  - any other job that reads a post-P5 checkpoint (`fusion/weights/postP5/X.pt`) and does not start with
    `test -f logs/postP5/train/X.done || exit`: an eval must never score a checkpoint whose training did not finish.
Exit 1 if anything is reported. Reads only; changes nothing.
"""
import argparse
import os
import re
import sys
from typing import Dict, List, Optional, Sequence, Set, Tuple

TRAIN = re.compile(r"fusion/train_flex\.py\s+--name\s+(\S+)\b.*?--json-dir\s+(\S+)")
POSTP5_CKPT = re.compile(r"fusion/weights/postP5/([A-Za-z0-9_.-]+)\.pt")
MARKER_DIR = "logs/postP5/train"


def parse(text: str) -> Tuple[List[Tuple[str, str, str]], List[str]]:
    """Job lines as (name, deps, command), and the malformed lines. Blank and '#' lines are skipped."""
    jobs, bad = [], []
    for raw in text.splitlines():
        line = raw.rstrip("\r")
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t", 2)
        if len(parts) != 3 or not all(p.strip() for p in parts):
            bad.append(line)
            continue
        jobs.append((parts[0], parts[1], parts[2]))
    return jobs, bad


def train_marker(cmd: str) -> Optional[str]:
    """The finish marker a train_flex command writes, or None if the command does not train."""
    m = TRAIN.search(cmd)
    return f"{m.group(2).rstrip('/')}/{m.group(1)}.done" if m else None


def problems(jobs: Sequence[Tuple[str, str, str]], done: Set[str] = frozenset(), bad: Sequence[str] = (),
             failed: Set[str] = frozenset()) -> List[str]:
    out = [f"malformed line: {b[:80]}" for b in bad]
    names: Dict[str, int] = {}
    for name, _, _ in jobs:
        names[name] = names.get(name, 0) + 1
    out += [f"duplicate job name: {n}" for n, k in names.items() if k > 1]
    for name, deps, cmd in jobs:
        if name in done:
            continue
        if name in failed:
            continue
        if deps != "-":
            out += [f"{name}: unknown dependency {d}" for d in deps.split(",") if d and d not in names]
            out += [f"{name}: depends on failed job {d} (it would be skipped)" for d in deps.split(",") if d in failed]
        marker = train_marker(cmd)
        if marker:
            if not cmd.rstrip().endswith(f"&& test -f {marker}"):
                out.append(f"{name}: training command must end with '&& test -f {marker}'")
            continue
        for stem in sorted(set(POSTP5_CKPT.findall(cmd))):
            guard = f"test -f {MARKER_DIR}/{stem}.done || exit"
            if not cmd.startswith(guard):
                out.append(f"{name}: reads {stem}.pt but does not start with '{guard} N;'")
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("jobs", nargs="?", default="logs/postP5/queue/jobs.tsv")
    ap.add_argument("--queue-dir", default=None, help="where <name>.done markers are (default: the list's folder)")
    a = ap.parse_args(argv)
    with open(a.jobs, encoding="utf-8") as f:
        jobs, bad = parse(f.read())
    qdir = a.queue_dir or os.path.dirname(a.jobs) or "."
    files = os.listdir(qdir) if os.path.isdir(qdir) else []
    done = {f[:-5] for f in files if f.endswith(".done")}
    failed = {f[:-7] for f in files if f.endswith(".failed")}
    found = problems(jobs, done, bad, failed)
    pending = sum(1 for n, _, _ in jobs if n not in done and n not in failed)
    for p in found:
        print(p)
    print(f"{len(jobs)} jobs, {pending} not done, {len(found)} problem(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
