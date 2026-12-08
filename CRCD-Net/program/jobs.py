"""Helpers to append jobs to program/jobs.jsonl (idempotent by id). Used by stage planners and decider jobs."""
from __future__ import annotations

import json
import os
from typing import List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = os.path.join(ROOT, "program", "jobs.jsonl")
PY = ["python", "-I", "-u"]


def existing_ids() -> set:
    if not os.path.exists(JOBS):
        return set()
    with open(JOBS, encoding="utf-8") as f:
        return {json.loads(line)["id"] for line in f if line.strip()}


def add(job_id: str, stage: str, cmd: Optional[List[str]] = None, done: str = "", max_hours: float = 6.0,
        barrier: bool = False, note: str = "") -> bool:
    """Append a job unless one with this id already exists. Returns True if added."""
    if job_id in existing_ids():
        return False
    job = {"id": job_id, "stage": stage, "cmd": cmd or [], "done": done, "max_hours": max_hours}
    if barrier:
        job["barrier"] = True
    if note:
        job["note"] = note
    os.makedirs(os.path.dirname(JOBS), exist_ok=True)
    with open(JOBS, "a", encoding="utf-8") as f:
        f.write(json.dumps(job) + "\n")
    return True


def add_eval(name: str, stage: str, ckpt: Optional[str] = None, clf: Optional[str] = None) -> bool:
    """clf: downstream classifier checkpoint. Pass a P2 one (review finding 2); None keeps the shipped P1 model."""
    ckpt = ckpt or f"fusion/weights/exp/{name}.pt"
    return add(f"eval_{name}", stage, PY + ["fusion/eval_fusion.py", "--ckpt", ckpt, "--name", name,
                                            *(["--clf", clf] if clf else [])],
               done=f"logs/eval_{name}_val.json", max_hours=2)
