"""One entry point to reproduce the CRCD-Net research program from the exported data (Stage F).

    python -I run_all.py --dry-run                 # every job + estimated CPU hours; runs nothing, writes nothing
    python -I run_all.py --dry-run --stage B,C     # only those stages (--brief: per-stage totals only, --json)
    python -I run_all.py --status                  # summary of logs/program/status.tsv, and whether a runner is alive
    python -I run_all.py                           # checks -> planners -> runner (stops at the next barrier job)
    python -I run_all.py --keep-going              # after each barrier: replan, rerun, until the queue is empty
    python -I run_all.py --steps checks            # only the data + label checks (read-only, train/val AOIs only)
    python -I run_all.py --stage P5 --phase5-confirmed   # Phase 5 test evaluation, only after the user's sign-off

It orchestrates the existing tools and re-implements none of them:
  checks  validate_export.validate_geotiff_pair on every train/val S1+S2 pair, and the Dynamic World label files
          (semantics/dw_labels.py format: 9 uint8 bands, nodata 255) against the S2 grid, from headers only.
          Test AOIs are only counted by file name, never opened, unless Phase 5 is confirmed.
  plan    program/plan_initial.py (always first: every later stage depends on its P2 / B0 jobs), then
          program/stage_a.py plan, program/stage_b.py plan, program/stage_c.py plan, and program/stage_d.py plan
          (--from-stage-a once logs/stageA/promote2.json exists). All are idempotent by job id.
  run     python -I -u program/run_jobs.py: one job at a time, in program/jobs.jsonl order, until the next barrier.
          Deciders (A_promote*, C_queue, ...) append the next rung while it runs; the runner picks them up.
  report  python -I make_figures.py: figures + CSV tables from logs/ (no compute), once the queue is empty.

Phase 5 guard: a job is a Phase 5 test job if its stage is P5, or its command has --phase5-confirmed,
--allow-test, or --split/--calib-split test. Before starting the runner, run_all computes the segment the runner
will execute (pending jobs up to the first barrier, by the runner's own rules) and refuses (exit 3) if any
of them is a Phase 5 job and --phase5-confirmed was not passed. `--stage P5` without the flag is refused at once.
With the flag, the Phase 5 jobs are read from a ```phase5-jobs block in docs/final_protocol.md (one JSON job per
line, jobs.jsonl format), each of which must itself carry --phase5-confirmed.

Dry-run estimates (column "source"):
  measured  this job's own wall time in logs/program/status.tsv (already done)
  planner   the planners' own projections: program/stage_c.py (model passes x seconds), program/stage_d.py
            (est_hours), program/stage_a.py projected_hours (from finished rung-0 runs)
  similar   median wall time of finished jobs of the same kind on this machine (script, + iters for train_flex)
  default   DEFAULT_HOURS below (from docs/program_status.md and the planners' fallback tables)
  guess     none of the above: min(1 h, max_hours)
Planned rows are what the planners would append now: they are run against a scratch copy of jobs.jsonl and the
real file's md5 is checked unchanged afterwards. Projected rows are what a decider will append later; their
ids and counts are a forecast, because they depend on results that do not exist yet.
Exit codes: 0 ok, 1 a check / planner / job failed, 2 usage error, 3 refused (Phase 5, runner active, stage filter).
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import glob
import hashlib
import io
import json
import math
import os
import re
import runpy
import shutil
import statistics
import subprocess
import sys
import tempfile
from typing import Dict, List, Optional, Sequence, Tuple
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

JOBS = os.path.join(ROOT, "program", "jobs.jsonl")
STATUS = os.path.join(ROOT, "logs", "program", "status.tsv")
LOCK = os.path.join(ROOT, "program", ".runner.lock")
DATA = os.path.join(ROOT, "data")
SPLITS = os.path.join(ROOT, "evaluation", "splits.json")
PROTOCOL = os.path.join(ROOT, "docs", "final_protocol.md")
PY = [sys.executable, "-I", "-u"]
STAGES = ["P2", "A", "B", "C", "D", "P5"]
STEPS = ["checks", "plan", "run", "report"]

DEFAULT_HOURS = {  # CPU hours per job on this laptop, used only when nothing measured or planned exists
    "fusion/eval_fusion.py": 0.12,  # P2 post-hoc evals: 4-8 min
    "fusion/train_unet.py": 0.5,  # P2 U-Net ablations: 20-50 min
    "fusion/train_fusion.py": 0.5,  # e01 CRCDNet 2000 it: 1769 s
    "fusion/train_flex.py:150it": 0.14,  # program_status.md: rung 0, 63 configs ~9 h
    "fusion/train_flex.py:600it": 0.9,  # 600/1500 of a rung-2 run
    "fusion/train_flex.py:1500it": 2.3,  # program_status.md: rung 2, 12 runs ~27 h (= stage_d EST fus_train)
    "semantics/train_classifier.py": 0.75,  # stage_d EST clf_train (3000 it + selection evals)
    "semantics/train_classifier.py:finetune": 0.3,  # stage_b FT arms: 1000 it
    "semantics/story_check.py": 0.05,
    "semantics/train_change.py": 4.0,  # stage_c TRAIN_CHANGE_H
    "evaluation/landcover_benchmark.py": 1.0,
    "evaluation/diagnose_bare_land.py": 0.5,
    "evaluation/classifier_benchmark.py": 2.0,  # program_status.md: Stage B 30 jobs ~15 h
    "evaluation/change_benchmark.py": 1.0,
    "evaluation/change_stories.py": 0.3,
    "evaluation/stress_test.py": 0.7,
    "evaluation/uncertainty.py": 0.3,
    "evaluation/loro.py": 0.1,
    "decider": 0.01,
    "barrier": 0.0,
}
STAGE_A_GRID = 63  # program/stage_a.grid(): 3 depths x 3 widths x 7 fusion variants
STAGE_A_R1_FRAC = 0.25
STAGE_A_TOP = 3
MULTI_DATE_FAMILIES = {"c04_p2_temporal", "c07_p2_stack2"}  # stage_b: --temporal / --stack-dates (approach b)


class Refused(SystemExit):
    """Raised for a deliberate refusal (exit code 3)."""

    def __init__(self, msg: str):
        print(f"REFUSED: {msg}", file=sys.stderr)
        super().__init__(3)


# ---------------------------------------------------------------- queue + status (same rules as run_jobs.py)
def read_jobs(path: str = JOBS) -> List[Dict]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def read_status_rows(path: str = STATUS) -> List[Dict]:
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                p = line.rstrip("\n").split("\t")
                if len(p) >= 6:
                    try:
                        sec = float(p[4])
                    except ValueError:
                        sec = 0.0
                    rows.append({"id": p[0], "stage": p[1], "start": p[2], "end": p[3], "seconds": sec, "result": p[5]})
    return rows


def last_status(rows: Sequence[Dict]) -> Dict[str, str]:
    return {r["id"]: r["result"] for r in rows}  # last row wins, as in run_jobs.read_status


def is_done(job: Dict) -> bool:
    d = job.get("done")
    return bool(d) and os.path.exists(os.path.join(ROOT, d))


def job_state(job: Dict, status: Dict[str, str]) -> str:
    st = status.get(job["id"], "")
    if is_done(job) or st == "ok":
        return "done"
    if st.startswith("fail"):
        return "failed"
    if st.startswith("timeout"):
        return "timeout"
    return "pending"


def runner_segment(jobs: Sequence[Dict], status: Dict[str, str], retry_failed: bool = False) -> List[Dict]:
    """The jobs program/run_jobs.py would run next, in order, up to and including the first pending barrier.
    (Jobs that deciders append while the runner works are not known here.)"""
    seg = []
    for job in jobs:
        st = job_state(job, status)
        if st == "done" or (st in ("failed", "timeout") and not retry_failed):
            continue
        seg.append(job)
        if job.get("barrier"):
            break
    return seg


def is_phase5(job: Dict) -> bool:
    if str(job.get("stage", "")).lower() in ("p5", "phase5"):
        return True
    cmd = [str(c) for c in job.get("cmd") or []]
    if "--phase5-confirmed" in cmd or "--allow-test" in cmd:
        return True
    for i, c in enumerate(cmd):
        if c in ("--split", "--calib-split") and i + 1 < len(cmd) and cmd[i + 1] == "test":
            return True
        if c in ("--split=test", "--calib-split=test"):
            return True
    return False


def segment_refusal(segment: Sequence[Dict], stages: Optional[set], phase5_confirmed: bool) -> Optional[str]:
    """Why the runner must not start on this segment, or None."""
    p5 = [j["id"] for j in segment if is_phase5(j)]
    if p5 and not phase5_confirmed:
        return (f"the runner's next segment contains Phase 5 test job(s) {p5}; the test split is frozen until the "
                "user signs off docs/final_protocol.md. Pass --phase5-confirmed only after that sign-off.")
    if stages:
        other = sorted({j.get("stage", "") for j in segment} - stages)
        if other:
            return (f"the runner executes program/jobs.jsonl in file order and its next segment also has stage(s) "
                    f"{other}; rerun with --stage including them, or without --stage.")
    return None


def runner_pid() -> Optional[int]:
    """pid of a live program/run_jobs.py (from its lock file), else None."""
    if not os.path.exists(LOCK):
        return None
    try:
        with open(LOCK) as f:
            old = f.read().strip()
    except OSError:
        return None
    if not old.isdigit():
        return None
    from program.run_jobs import pid_alive

    return int(old) if pid_alive(int(old)) else None


# ---------------------------------------------------------------- estimates
def _arg(cmd: Sequence[str], flag: str) -> Optional[str]:
    cmd = [str(c) for c in cmd]
    return cmd[cmd.index(flag) + 1] if flag in cmd and cmd.index(flag) + 1 < len(cmd) else None


def job_kind(job: Dict) -> str:
    if job.get("barrier"):
        return "barrier"
    cmd = [str(c) for c in job.get("cmd") or []]
    script = next((c.replace("\\", "/") for c in cmd if c.endswith(".py")), "")
    if script.startswith("program/"):
        return "decider"
    if script == "fusion/train_flex.py":
        return f"{script}:{_arg(cmd, '--iters') or '?'}it"
    if script == "semantics/train_classifier.py" and "--init" in cmd:
        return f"{script}:finetune"
    return script


def measured_hours(rows: Sequence[Dict]) -> Dict[str, float]:
    return {r["id"]: r["seconds"] / 3600 for r in rows if r["result"] == "ok" and r["seconds"] > 0}


def inflated(jobs: Sequence[Dict], measured: Dict[str, float]) -> set:
    """Jobs whose logged wall time exceeds their own timeout. The runner's timeout clock does not advance while the
    laptop sleeps, so such a time includes sleep (or heavy contention) and is not a CPU-hour estimate."""
    return {j["id"] for j in jobs if j["id"] in measured and j.get("max_hours") and measured[j["id"]] > float(j["max_hours"])}


def similar_hours(jobs: Sequence[Dict], measured: Dict[str, float]) -> Dict[str, float]:
    bad = inflated(jobs, measured)
    by_kind: Dict[str, List[float]] = {}
    for j in jobs:
        if j["id"] in measured and j["id"] not in bad and not j.get("barrier"):
            by_kind.setdefault(job_kind(j), []).append(measured[j["id"]])
    return {k: statistics.median(v) for k, v in by_kind.items()}


def estimate(job: Dict, measured: Dict[str, float], planner: Dict[str, float], similar: Dict[str, float]) -> Tuple[float, str]:
    if job.get("barrier"):
        return 0.0, "barrier"
    if job["id"] in measured:
        return measured[job["id"]], "measured"
    if job["id"] in planner:
        return planner[job["id"]], "planner"
    kind = job_kind(job)
    if kind in similar:
        return similar[kind], "similar"
    if kind in DEFAULT_HOURS:
        return DEFAULT_HOURS[kind], "default"
    return min(1.0, float(job.get("max_hours") or 1.0)), "guess"


def _n_loss_presets() -> int:
    """len(fusion.train_flex.LOSS_PRESETS) without importing torch (parsed from the source)."""
    try:
        with open(os.path.join(ROOT, "fusion", "train_flex.py"), encoding="utf-8") as f:
            tree = ast.parse(f.read())
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "LOSS_PRESETS" for t in node.targets):
                return len(node.value.keys)
    except (OSError, SyntaxError, AttributeError):
        pass
    return 6


def _stage_c_projection():
    """program/stage_c.build_jobs with the inputs Stage B is planned to produce (every FAMILIES group, 3 seeds, the
    shipped reference, the 3 fusion seeds), so the estimate does not depend on which checkpoints exist yet.
    Pure: nothing is written, no checkpoint is loaded (multi-date = c04 temporal / c07 stack2, as in stage_b)."""
    from program import stage_c as SC

    groups = {fam: [f"semantics/weights/exp/{fam}_s{s}.pt" for s in SC.SEEDS] for fam in SC.FAMILIES}
    groups["shipped"] = [SC.SHIPPED]
    with mock.patch.object(SC, "classifier_groups", lambda: {k: list(v) for k, v in groups.items()}), \
            mock.patch.object(SC, "fusion_set", lambda: list(SC.FUSION)), \
            mock.patch.object(SC, "is_multi_date", lambda ck: SC.stem(ck) in MULTI_DATE_FAMILIES), \
            contextlib.redirect_stdout(io.StringIO()):
        jobs, skipped, _ = SC.build_jobs()
    return jobs, skipped


def _stage_d_spec():
    from program import stage_d as SD

    args = SD.best_stage_a_args()
    with contextlib.redirect_stdout(io.StringIO()):
        return SD.jobs_spec(fusion_args=args), args is not None


def _stage_a_rung_hours() -> Tuple[float, float, str]:
    """Projected hours of one rung-1 (600 it) and one rung-2 (1500 it) run: median over finished rung-0 runs via
    program.stage_a.projected_hours, else DEFAULT_HOURS."""
    from program import stage_a as SA

    h1, h2 = [], []
    for p in glob.glob(os.path.join(ROOT, SA.J, "r0_*.json")):
        try:
            with open(p, encoding="utf-8") as f:
                ref = json.load(f)
            h1.append(SA.projected_hours(ref, SA.R1))
            h2.append(SA.projected_hours(ref, SA.R2))
        except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError):
            continue
    if h1:
        return statistics.median(h1), statistics.median(h2), "planner"
    return DEFAULT_HOURS["fusion/train_flex.py:600it"], DEFAULT_HOURS["fusion/train_flex.py:1500it"], "default"


def planner_estimates(notes: List[str]) -> Dict[str, float]:
    """{job id: planner-projected hours} for Stage C and Stage D jobs (queued or not)."""
    out: Dict[str, float] = {}
    try:
        jobs, skipped = _stage_c_projection()
        out.update({jid: h for jid, _, _, _, h in jobs})
        for jid, h in skipped.items():
            notes.append(f"Stage C planner would NOT queue {jid} (projected {h} h > cap; needs approval)")
    except Exception as exc:  # estimates must never break the dry run
        notes.append(f"Stage C estimate unavailable: {exc}")
    try:
        spec, _ = _stage_d_spec()
        out.update({j["id"]: j["est_hours"] for j in spec})
    except (Exception, SystemExit) as exc:
        notes.append(f"Stage D estimate unavailable: {exc}")
    return out


# ---------------------------------------------------------------- planner simulation (dry run)
def _md5(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


@contextlib.contextmanager
def scratch_queue(src: str):
    """Point program.jobs (used by every planner's add()) at a scratch copy of `src`. Restored on exit."""
    import program.jobs as PJ

    tmpdir = tempfile.mkdtemp(prefix="crcd_run_all_")
    tmp = os.path.join(tmpdir, "jobs.jsonl")
    if os.path.exists(src):
        shutil.copyfile(src, tmp)
    else:
        open(tmp, "w", encoding="utf-8").close()
    old = PJ.JOBS
    if os.path.abspath(tmp) == os.path.abspath(old):
        raise RuntimeError("scratch queue would overwrite program/jobs.jsonl")
    PJ.JOBS = tmp
    try:
        yield tmp
    finally:
        PJ.JOBS = old
        shutil.rmtree(tmpdir, ignore_errors=True)


def simulate_planners(jobs_path: str, notes: List[str]) -> List[Tuple[Dict, str]]:
    """[(job, planner)] that the plan step would append now, in order, found by running the real planners against
    a scratch copy of the queue. Stage D is shown even before Stage A ends (with its default LORO fusion args)."""
    real_md5 = _md5(JOBS)
    added: List[Tuple[Dict, str]] = []
    with scratch_queue(jobs_path) as tmp:
        from program import stage_a as SA
        from program import stage_b as SB
        from program import stage_c as SC
        from program import stage_d as SD

        d_args = SD.best_stage_a_args()
        steps = [("plan_initial.py", lambda: runpy.run_path(os.path.join(ROOT, "program", "plan_initial.py"),
                                                            run_name="__run_all_sim__")),
                 ("stage_a.py plan", SA.plan), ("stage_b.py plan", SB.plan), ("stage_c.py plan", SC.plan),
                 ("stage_d.py plan" + (" --from-stage-a" if d_args else " (after Stage A)"),
                  lambda: SD.plan(fusion_args=d_args))]
        for name, fn in steps:
            before = {j["id"] for j in read_jobs(tmp)}
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    fn()
            except (Exception, SystemExit) as exc:
                notes.append(f"planner {name} failed in the dry run: {exc}")
                continue
            added += [(j, name) for j in read_jobs(tmp) if j["id"] not in before]
    if _md5(JOBS) != real_md5:  # paranoia: the dry run must never touch the real queue
        raise RuntimeError("program/jobs.jsonl changed during the dry run")
    return added


def _decider_done(path: str) -> bool:
    """True once a decider's own done file exists under logs/ (then its jobs are in the queue, not forecast)."""
    return os.path.exists(os.path.join(ROOT, path))


def project_deciders(known_ids: set, notes: List[str]) -> List[Dict]:
    """Aggregate rows for what the Stage A deciders and the Stage C decider will append later."""
    from program import stage_a as SA

    rows = []
    done = _decider_done

    h1, h2, src = _stage_a_rung_hours()
    ev = DEFAULT_HOURS["fusion/eval_fusion.py"]
    n_r1 = math.ceil(STAGE_A_R1_FRAC * STAGE_A_GRID)
    n_rl = STAGE_A_TOP * (_n_loss_presets() - 1)
    n_r2 = STAGE_A_TOP * len(SA.SEEDS) + len(SA.SEEDS)  # top 3 x 3 seeds + refinement head on the winner x 3
    if not done(f"{SA.J}/promote1.json"):
        rows.append(dict(id=f"r1_<top {n_r1} of rung 0>", stage="A", count=n_r1, hours=n_r1 * h1, src=src,
                         origin="decider A_promote1 (projected)", max_hours=6))
        rows.append(dict(id="A_promote_loss", stage="A", count=1, hours=0.01, src="default",
                         origin="decider A_promote1 (projected)", max_hours=0.2))
    if not done(f"{SA.J}/promote_loss.json"):
        rows.append(dict(id=f"rl_<top 3 archs x {n_rl // STAGE_A_TOP} losses>", stage="A", count=n_rl, hours=n_rl * h1,
                         src=src, origin="decider A_promote_loss (projected)", max_hours=6))
        rows.append(dict(id="A_promote2", stage="A", count=1, hours=0.01, src="default",
                         origin="decider A_promote_loss (projected)", max_hours=0.2))
    if not done(f"{SA.J}/promote2.json"):
        rows.append(dict(id=f"r2_<top 3 x 3 seeds + refine x 3> (+ evals)", stage="A", count=2 * n_r2,
                         hours=n_r2 * (h2 * (1 + 0.15 / STAGE_A_TOP) + ev), src=src,
                         origin="decider A_promote2 (projected)", max_hours=6))
        rows += [dict(id="A_summary", stage="A", count=1, hours=0.01, src="default",
                      origin="decider A_promote2 (projected)", max_hours=0.2),
                 dict(id="A_barrier", stage="A", count=1, hours=0.0, src="barrier",
                      origin="decider A_promote2 (projected)", max_hours=0, barrier=True)]
    if not done("logs/stageC/queue.json"):
        try:
            jobs, _ = _stage_c_projection()
            for jid, cmd, _, max_h, h in jobs:
                if jid not in known_ids:
                    rows.append(dict(id=jid, stage="C", count=1, hours=h, src="planner", max_hours=round(max_h, 2),
                                     origin="decider C_queue (projected)", cmd=cmd))
            rows += [dict(id="C_summary", stage="C", count=1, hours=0.01, src="default",
                          origin="decider C_queue (projected)", max_hours=0.2),
                     dict(id="C_barrier", stage="C", count=1, hours=0.0, src="barrier",
                          origin="decider C_queue (projected)", max_hours=0, barrier=True)]
        except Exception as exc:
            notes.append(f"Stage C projection unavailable: {exc}")
    return [r for r in rows if r["id"] not in known_ids]


# ---------------------------------------------------------------- Phase 5 jobs (docs/final_protocol.md)
def phase5_jobs(path: str = PROTOCOL) -> Tuple[List[Dict], str]:
    """Jobs from the ```phase5-jobs block of docs/final_protocol.md, or ([], why not)."""
    if not os.path.exists(path):
        return [], f"{os.path.relpath(path, ROOT)} does not exist yet (the main session writes it in Stage F)"
    with open(path, encoding="utf-8") as f:
        m = re.search(r"```phase5-jobs[^\n]*\n(.*?)```", f.read(), re.S)
    if not m:
        return [], f"{os.path.relpath(path, ROOT)} has no ```phase5-jobs block"
    jobs = []
    for i, line in enumerate(l for l in m.group(1).splitlines() if l.strip()):
        try:
            j = json.loads(line)
        except ValueError as exc:
            return [], f"phase5-jobs line {i + 1} is not JSON: {exc}"
        if not j.get("id") or not j.get("cmd"):
            return [], f"phase5-jobs line {i + 1} needs id and cmd"
        if "--phase5-confirmed" not in [str(c) for c in j["cmd"]]:
            return [], f"phase5-jobs {j['id']}: its command must carry --phase5-confirmed itself"
        j["stage"] = "P5"
        jobs.append(j)
    return jobs, ""


# ---------------------------------------------------------------- data inventory + checks
SCENE_RE = re.compile(r"^(?P<aoi>.+)_(?P<date>\d{4}-\d{2}-\d{2})_(?P<kind>S1|S2|DW)\.tif$")


def load_splits() -> Dict[str, List[str]]:
    with open(SPLITS, encoding="utf-8") as f:
        s = json.load(f)
    return {k: list(s[k]) for k in ("train", "val", "test")}


def inventory(data_dir: str = DATA) -> Dict[str, Dict[str, set]]:
    """{aoi: {date: {"S1", "S2", "DW"}}} from file NAMES only (no file is opened)."""
    inv: Dict[str, Dict[str, set]] = {}
    if os.path.isdir(data_dir):
        for name in os.listdir(data_dir):
            m = SCENE_RE.match(name)
            if m:
                inv.setdefault(m["aoi"], {}).setdefault(m["date"], set()).add(m["kind"])
    return inv


def data_summary(data_dir: str = DATA) -> Dict:
    splits, inv = load_splits(), inventory(data_dir)
    out = {"splits": {}, "unassigned_aois": sorted(set(inv) - {a for v in splits.values() for a in v})}
    for sp, aois in splits.items():
        scenes = [(a, d, k) for a in aois for d, k in sorted(inv.get(a, {}).items())]
        out["splits"][sp] = {
            "aois": len(aois), "scenes": len(scenes),
            "complete": sum(1 for _, _, k in scenes if k >= {"S1", "S2", "DW"}),
            "aois_without_data": [a for a in aois if a not in inv],
            "incomplete": [f"{a} {d} missing {sorted({'S1', 'S2', 'DW'} - k)}" for a, d, k in scenes
                           if not k >= {"S1", "S2", "DW"}],
        }
    overlap = set(splits["train"]) & set(splits["val"]) | set(splits["train"]) & set(splits["test"]) | \
        set(splits["val"]) & set(splits["test"])
    out["split_overlap_by_name"] = sorted(overlap)
    return out


def _load_by_path(name: str, rel: str):
    import importlib.util

    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def run_checks(include_test: bool = False, data_dir: str = DATA, strict_nodata: bool = False) -> bool:
    """validate_export on every S1+S2 pair and a header-only DW grid check, for train + val (+ test only when
    Phase 5 is confirmed). Reads train/val pixels; never opens a test file otherwise.
    A scene over validate_export's nodata threshold is a WARNING (re-validated with that one gate off, so the grid,
    NaN and constant-band checks still apply), because the program trained on the data as exported; with
    strict_nodata it is an error."""
    import rasterio

    from validate_export import DataValidationError, validate_geotiff_pair

    dw = _load_by_path("_run_all_dw_labels", "semantics/dw_labels.py")  # by path: skips semantics/__init__
    summ = data_summary(data_dir)
    problems = [f"AOIs in two splits: {summ['split_overlap_by_name']}"] if summ["split_overlap_by_name"] else []
    splits, inv = load_splits(), inventory(data_dir)
    names = ["train", "val"] + (["test"] if include_test else [])
    n_ok, warnings = 0, []
    for sp in names:
        problems += [f"{sp}: {x}" for x in summ["splits"][sp]["incomplete"]]
        problems += [f"{sp}: no files for AOI {a}" for a in summ["splits"][sp]["aois_without_data"]]
        for aoi in splits[sp]:
            for date, kinds in sorted(inv.get(aoi, {}).items()):
                p = {k: os.path.join(data_dir, f"{aoi}_{date}_{k}.tif") for k in ("S1", "S2", "DW")}
                if not kinds >= {"S1", "S2"}:
                    continue
                try:
                    try:
                        validate_geotiff_pair(p["S1"], p["S2"])
                    except DataValidationError as exc:
                        if strict_nodata or "nodata exceeds" not in str(exc):
                            raise
                        frac = re.search(r"([\d.]+%) nodata", str(exc))
                        warnings.append(f"{sp}: {aoi} {date}: {frac.group(1) if frac else '?'} nodata in S1 or S2 "
                                        "(over validate_export's 60 % gate; the program used it as exported)")
                        validate_geotiff_pair(p["S1"], p["S2"], max_nodata_frac=1.0)
                    if "DW" in kinds:
                        with rasterio.open(p["DW"]) as d, rasterio.open(p["S2"]) as s:  # headers only
                            if d.count != len(dw.DW_CLASS_BANDS) or d.dtypes[0] != "uint8" or d.nodata != dw.DW_NODATA:
                                raise DataValidationError(f"{p['DW']}: expected {len(dw.DW_CLASS_BANDS)} uint8 bands, "
                                                          f"nodata {dw.DW_NODATA}")
                            if d.crs != s.crs or (d.width, d.height) != (s.width, s.height) or \
                                    not d.transform.almost_equals(s.transform, precision=1e-6):
                                raise DataValidationError(f"{p['DW']}: not on the S2 grid")
                    n_ok += 1
                except (DataValidationError, rasterio.errors.RasterioError) as exc:
                    problems.append(f"{sp}: {aoi} {date}: {exc}")
    print(f"checks: {n_ok} scenes OK ({', '.join(names)}); {len(problems)} problem(s), {len(warnings)} warning(s)")
    for p in problems:
        print(f"  - {p}")
    for w in warnings:
        print(f"  warning: {w}")
    if not include_test:
        t = summ["splits"]["test"]
        print(f"  test: {t['aois']} AOIs / {t['scenes']} scenes counted by file name only (frozen until Phase 5)")
    if any("missing ['DW']" in p for p in problems):
        print("  DW labels are exported from GEE by: python -I -m semantics.dw_labels  (needs an authenticated GEE session)")
    return not problems


# ---------------------------------------------------------------- dry run
def _row(job: Dict, origin: str, state: str, h: float, src: str) -> Dict:
    return {"id": job["id"], "stage": job.get("stage", ""), "origin": origin, "state": state, "count": 1,
            "est_hours": round(h, 3), "source": src,
            "remaining_hours": 0.0 if state in ("done", "failed", "timeout") else round(h, 3),
            "max_hours": job.get("max_hours", 0), "barrier": bool(job.get("barrier")), "phase5": is_phase5(job),
            "cmd": " ".join(str(c) for c in job.get("cmd") or [])}


def build_plan(jobs_path: str = JOBS, status_path: str = STATUS, stages: Optional[set] = None,
               retry_failed: bool = False, simulate: bool = True, stage_d_default: bool = False) -> Dict:
    """Everything --dry-run reports, as a dict. Reads files; writes nothing."""
    notes: List[str] = []
    jobs = read_jobs(jobs_path)
    srows = read_status_rows(status_path)
    status = last_status(srows)
    measured = measured_hours(srows)
    similar = similar_hours(jobs, measured)
    planner = planner_estimates(notes)
    slow = inflated(jobs, measured)
    for jid in sorted(slow):
        notes.append(f"{jid}: logged {measured[jid]:.1f} h exceeds its timeout (laptop sleep or contention); "
                     "shown as measured*, not used for other estimates")
    rows = []
    for j in jobs:
        st = job_state(j, status)
        if st == "done" and j["id"] not in measured:
            h, src = 0.0, "done (no runner timing)"
        else:
            h, src = estimate(j, measured, planner, similar)
            src += "*" if j["id"] in slow else ""
        rows.append(_row(j, "queued", st, h, src))
    known = {j["id"] for j in jobs}
    if simulate:
        for j, who in simulate_planners(jobs_path, notes):
            h, src = estimate(j, {}, planner, similar)
            rows.append(_row(j, f"planner {who}", "planned", h, src))
            known.add(j["id"])
        for p in project_deciders(known, notes):
            job = {"id": p["id"], "stage": p["stage"], "cmd": p.get("cmd", []), "max_hours": p["max_hours"],
                   "barrier": p.get("barrier", False)}
            r = _row(job, p["origin"], "projected", p["hours"], p["src"])
            r["count"] = p["count"]
            rows.append(r)
            known.add(p["id"])
    p5, why = phase5_jobs()
    for j in p5:
        if j["id"] not in known:
            h, src = estimate(j, {}, planner, similar)
            rows.append(_row(j, "docs/final_protocol.md", "planned", h, src))
    if not p5:
        notes.append(f"Phase 5 jobs: none defined ({why})")
    seg = runner_segment(jobs, status, retry_failed)
    shown = [r for r in rows if not stages or r["stage"] in stages]
    totals: Dict[str, Dict] = {}
    for r in shown:
        t = totals.setdefault(r["stage"], {"jobs": 0, "done": 0, "failed": 0, "pending": 0, "planned": 0,
                                           "projected": 0, "hours_done": 0.0, "hours_left": 0.0})
        t["jobs"] += r["count"]
        key = "failed" if r["state"] in ("failed", "timeout") else r["state"]
        t[key] += r["count"]
        t["hours_done"] += r["est_hours"] if r["state"] == "done" else 0.0
        t["hours_left"] += r["remaining_hours"]
    return {
        "dry_run": True, "jobs_file": os.path.relpath(jobs_path, ROOT), "status_file": os.path.relpath(status_path, ROOT),
        "stages": sorted(stages) if stages else "all", "runner_pid": runner_pid(),
        "data": data_summary(), "rows": shown,
        "totals": {k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                   for k, v in totals.items()},
        "hours_left_total": round(sum(t["hours_left"] for t in totals.values()), 1),
        "runner_segment": [j["id"] for j in seg],
        "runner_segment_hours": round(sum(r["remaining_hours"] for r in rows if r["id"] in {j["id"] for j in seg}), 2),
        "runner_segment_refusal": segment_refusal(seg, None, False),
        "phase5_jobs": [r["id"] for r in rows if r["phase5"]],
        "steps": plan_commands(stages, stage_d_default),
        "notes": notes,
    }


def planner_calls(stages: Optional[set], stage_d_default: bool = False) -> List[Tuple[str, Optional[List[str]], str]]:
    """[(stage, planner argv or None if gated, note)] in queue order. plan_initial.py always runs first: every
    later stage depends on its P2 / B0 jobs, and it is idempotent."""
    sel = (lambda s: not stages or s in stages)
    calls: List[Tuple[str, Optional[List[str]], str]] = [("P2", ["program/plan_initial.py"], "P2 + B0 + Stage A rung 0")]
    for stage, args in (("A", ["program/stage_a.py", "plan"]), ("B", ["program/stage_b.py", "plan"]),
                        ("C", ["program/stage_c.py", "plan"])):
        if sel(stage):
            calls.append((stage, args, "queues the C_queue decider" if stage == "C" else ""))
    if sel("D"):
        if os.path.exists(os.path.join(ROOT, "logs", "stageA", "promote2.json")):
            calls.append(("D", ["program/stage_d.py", "plan", "--from-stage-a"], "LORO fusion = Stage A winner"))
        elif stage_d_default:
            calls.append(("D", ["program/stage_d.py", "plan"], "default LORO fusion args"))
        else:
            calls.append(("D", None, "waits for Stage A (logs/stageA/promote2.json), or pass --stage-d-default"))
    return calls


def plan_commands(stages: Optional[set], stage_d_default: bool = False) -> List[Dict]:
    out = [{"step": "checks", "cmd": "validate_export.validate_geotiff_pair + DW header check (train/val only)"}]
    for _, args, note in planner_calls(stages, stage_d_default):
        cmd = " ".join(["python", "-I"] + args) if args else "python -I program/stage_d.py plan"
        out.append({"step": "plan", "cmd": cmd + (f"  ({note})" if note else "")})
    out.append({"step": "run", "cmd": "python -I -u program/run_jobs.py  (stops at the next barrier)"})
    out.append({"step": "report", "cmd": "python -I make_figures.py  (after QUEUE EMPTY)"})
    return out


def print_plan(p: Dict, brief: bool = False) -> None:
    print("CRCD-Net reproduction plan: DRY RUN (nothing is executed, nothing is written)")
    pid = p["runner_pid"]
    print(f"queue: {p['jobs_file']} | status: {p['status_file']} | runner: "
          f"{'ACTIVE (pid %d)' % pid if pid else 'not running'} | stages: {p['stages']}")
    d = p["data"]["splits"]
    print(f"data: train {d['train']['aois']} AOIs / {d['train']['scenes']} scenes, val {d['val']['aois']} / "
          f"{d['val']['scenes']}, test {d['test']['aois']} / {d['test']['scenes']} (test counted by name, never opened)")
    for sp in ("train", "val", "test"):
        for x in d[sp]["incomplete"] + [f"no files for {a}" for a in d[sp]["aois_without_data"]]:
            print(f"  ! {sp}: {x}")
    print("\nsteps a real run takes:")
    for s in p["steps"]:
        print(f"  {s['step']:7s} {s['cmd']}")
    if not brief:
        print(f"\n{'stage':5s} {'id':48s} {'state':9s} {'n':>3s} {'est h':>7s} {'source':10s} {'max h':>5s}  origin")
        for r in p["rows"]:
            flag = "  PHASE5" if r["phase5"] else ""
            print(f"{r['stage']:5s} {r['id'][:48]:48s} {r['state']:9s} {r['count']:3d} {r['est_hours']:7.2f} "
                  f"{r['source'][:10]:10s} {float(r['max_hours'] or 0):5.1f}  {r['origin']}{flag}")
    print(f"\n{'stage':5s} {'jobs':>5s} {'done':>5s} {'failed':>6s} {'pending':>7s} {'planned':>7s} {'projctd':>7s} "
          f"{'h done':>7s} {'h left':>7s}")
    order = {s: i for i, s in enumerate(STAGES)}
    for st in sorted(p["totals"], key=lambda s: order.get(s, 99)):
        t = p["totals"][st]
        print(f"{st:5s} {t['jobs']:5d} {t['done']:5d} {t['failed']:6d} {t['pending']:7d} {t['planned']:7d} "
              f"{t['projected']:7d} {t['hours_done']:7.1f} {t['hours_left']:7.1f}")
    print(f"total CPU hours left (estimate, one job at a time): {p['hours_left_total']:.1f} h "
          f"(~{p['hours_left_total'] / 24:.1f} days)")
    seg = p["runner_segment"]
    print(f"next runner segment: {len(seg)} job(s), ~{p['runner_segment_hours']:.1f} h"
          + (f", ending at {seg[-1]}" if seg else ""))
    if p["runner_segment_refusal"]:
        print(f"  would be REFUSED: {p['runner_segment_refusal']}")
    if p["phase5_jobs"]:
        print(f"Phase 5 test jobs: {p['phase5_jobs']}: refused unless --phase5-confirmed")
    for n in p["notes"]:
        print(f"note: {n}")


# ---------------------------------------------------------------- status
def status_summary(jobs_path: str = JOBS, status_path: str = STATUS, stages: Optional[set] = None) -> Dict:
    jobs = read_jobs(jobs_path)
    srows = read_status_rows(status_path)
    status = last_status(srows)
    measured, notes = measured_hours(srows), []
    similar, planner = similar_hours(jobs, measured), planner_estimates(notes)
    per: Dict[str, Dict] = {}
    for j in jobs:
        st = job_state(j, status)
        t = per.setdefault(j.get("stage", ""), {"jobs": 0, "done": 0, "failed": 0, "pending": 0, "hours_left": 0.0})
        t["jobs"] += 1
        t["failed" if st in ("failed", "timeout") else st] += 1
        if st == "pending":
            t["hours_left"] += estimate(j, measured, planner, similar)[0]
    spent: Dict[str, float] = {}
    for r in srows:
        spent[r["stage"]] = spent.get(r["stage"], 0.0) + r["seconds"] / 3600
    seg = runner_segment(jobs, status)
    failed = [(j["id"], status[j["id"]]) for j in jobs if job_state(j, status) in ("failed", "timeout")]
    keep = (lambda s: not stages or s in stages)
    return {
        "runner_pid": runner_pid(), "jobs": len(jobs), "status_rows": len(srows),
        "per_stage": {s: {**v, "hours_spent": round(spent.get(s, 0.0), 2), "hours_left": round(v["hours_left"], 2)}
                      for s, v in per.items() if keep(s)},
        "last": [r for r in srows if keep(r["stage"])][-5:],
        "next": seg[0]["id"] if seg else None, "next_barrier": seg[-1]["id"] if seg and seg[-1].get("barrier") else None,
        "failed": [(i, s, f"logs/program/{i}.log") for i, s in failed if keep(next(j.get("stage", "") for j in jobs if j["id"] == i))],
    }


def print_status(s: Dict) -> None:
    pid = s["runner_pid"]
    print(f"runner: {'ACTIVE (pid %d)' % pid if pid else 'not running'} | {s['jobs']} jobs queued | "
          f"{s['status_rows']} status rows")
    print(f"{'stage':5s} {'jobs':>5s} {'done':>5s} {'failed':>6s} {'pending':>7s} {'h spent':>8s} {'h left':>7s}")
    order = {x: i for i, x in enumerate(STAGES)}
    for st in sorted(s["per_stage"], key=lambda x: order.get(x, 99)):
        t = s["per_stage"][st]
        print(f"{st:5s} {t['jobs']:5d} {t['done']:5d} {t['failed']:6d} {t['pending']:7d} {t['hours_spent']:8.1f} "
              f"{t['hours_left']:7.1f}")
    for r in s["last"]:
        print(f"last: {r['id']} {r['result']} at {r['end']} ({r['seconds'] / 60:.1f} min)")
    print(f"next: {s['next']}" + (f" | next barrier: {s['next_barrier']}" if s["next_barrier"] else ""))
    for i, st, log in s["failed"]:
        print(f"FAILED {i}: {st} (log {log}; rerun with --retry-failed)")


# ---------------------------------------------------------------- real run
def _execute(cmd: List[str]) -> int:
    """Run one orchestrated command from the project root (planners, make_figures)."""
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT).returncode


def _run_runner(retry_failed: bool) -> str:
    """Start program/run_jobs.py, echo its output, and return 'barrier', 'empty' or 'error'."""
    cmd = PY + ["program/run_jobs.py"] + (["--retry-failed"] if retry_failed else [])
    print("$ " + " ".join(cmd), flush=True)
    outcome = "error"
    with subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                          encoding="utf-8", errors="replace") as proc:
        for line in proc.stdout:
            print(line, end="", flush=True)
            if line.startswith("BARRIER "):
                outcome = "barrier"
            elif line.startswith("QUEUE EMPTY"):
                outcome = "empty"
        rc = proc.wait()
    return outcome if rc == 0 else "error"


def plan_step(stages: Optional[set], stage_d_default: bool, phase5_confirmed: bool) -> int:
    for stage, args, note in planner_calls(stages, stage_d_default):
        if args is None:
            print(f"plan: Stage {stage} skipped: {note}")
            continue
        rc = _execute(PY + args)
        if rc:
            print(f"planner {' '.join(args)} failed (exit {rc})")
            return 1
    if stages and "P5" in stages and phase5_confirmed:
        jobs, why = phase5_jobs()
        if not jobs:
            print(f"Phase 5: {why}")
            return 1
        from program.jobs import add

        n = sum(add(j["id"], "P5", j["cmd"], done=j.get("done", ""), max_hours=j.get("max_hours", 6)) for j in jobs)
        n += add("P5_barrier", "P5", barrier=True, note="end of Phase 5: the agent writes the final tables")
        print(f"Phase 5: {n} job(s) added from docs/final_protocol.md")
    return 0


def real_run(a, stages: Optional[set], steps: List[str]) -> int:
    if stages and "P5" in stages and not a.phase5_confirmed:
        raise Refused("--stage P5 runs the frozen test split; pass --phase5-confirmed only after the user's sign-off "
                      "of docs/final_protocol.md")
    if os.path.abspath(a.jobs) != JOBS or os.path.abspath(a.status_file) != STATUS:
        print("--jobs / --status-file are for --dry-run and --status only: the planners and program/run_jobs.py "
              "always use program/jobs.jsonl", file=sys.stderr)
        return 2
    if "checks" in steps and not run_checks(include_test=bool(stages and "P5" in stages and a.phase5_confirmed),
                                            strict_nodata=a.strict_nodata):
        print("data checks failed: fix the export (or rerun with --steps plan,run,report to skip them knowingly)")
        return 1
    if {"plan", "run"} & set(steps):
        pid = runner_pid()
        if pid:
            raise Refused(f"program/run_jobs.py is already running (pid {pid}); use --status or --dry-run")
    for _ in range(100):  # one pass per barrier with --keep-going
        if "plan" in steps and plan_step(stages, a.stage_d_default, a.phase5_confirmed):
            return 1
        if "run" not in steps:
            break
        seg = runner_segment(read_jobs(), last_status(read_status_rows()), a.retry_failed)
        why = segment_refusal(seg, stages, a.phase5_confirmed)
        if why:
            raise Refused(why)
        if not seg:
            outcome = "empty"
            print("QUEUE EMPTY (nothing pending)")
        else:
            outcome = _run_runner(a.retry_failed)
        if outcome == "error":
            print("runner failed or was refused (see above); rerun to resume, completed jobs are skipped")
            return 1
        if outcome == "barrier":
            if a.keep_going:
                continue
            print("stopped at a barrier: the stage summary is written now; rerun run_all.py to continue")
            return 0
        break
    if "report" in steps:
        return 1 if _execute(PY + ["make_figures.py"] + (["--allow-test"] if a.phase5_confirmed and stages and
                                                         "P5" in stages else [])) else 0
    return 0


# ---------------------------------------------------------------- CLI
def parse_stages(text: str) -> Optional[set]:
    if not text:
        return None
    out = set()
    for s in text.split(","):
        s = s.strip()
        if not s:
            continue
        match = next((x for x in STAGES if x.lower() == s.lower()), None)
        if match is None:
            raise SystemExit(f"unknown stage {s!r}: choose from {','.join(STAGES)}")
        out.add(match)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="list every job with estimated CPU hours; run nothing")
    mode.add_argument("--status", action="store_true", help="summary of logs/program/status.tsv")
    ap.add_argument("--stage", default="", help=f"comma list of {','.join(STAGES)}")
    ap.add_argument("--steps", default=",".join(STEPS), help=f"real run: comma list of {','.join(STEPS)}")
    ap.add_argument("--keep-going", action="store_true", help="after a barrier, replan and continue until the queue is empty")
    ap.add_argument("--retry-failed", action="store_true", help="passed to program/run_jobs.py")
    ap.add_argument("--stage-d-default", action="store_true", help="plan Stage D before Stage A ends (default LORO fusion)")
    ap.add_argument("--strict-nodata", action="store_true", help="checks: a scene over the 60 %% nodata gate is an error")
    ap.add_argument("--phase5-confirmed", action="store_true", help="Phase 5 test evaluation: only after the user's sign-off")
    ap.add_argument("--jobs", default=JOBS, help="queue file to read (dry run / status only)")
    ap.add_argument("--status-file", default=STATUS, help="status file to read (dry run / status only)")
    ap.add_argument("--json", action="store_true", help="dry run / status: print JSON")
    ap.add_argument("--brief", action="store_true", help="dry run: per-stage totals only")
    ap.add_argument("--no-simulate", action="store_true", help="dry run: skip the planner simulation and projections")
    a = ap.parse_args(argv)
    stages = parse_stages(a.stage)
    steps = [s.strip() for s in a.steps.split(",") if s.strip()]
    bad = [s for s in steps if s not in STEPS]
    if bad:
        ap.error(f"unknown step(s) {bad}: choose from {STEPS}")
    if a.dry_run:
        p = build_plan(os.path.abspath(a.jobs), os.path.abspath(a.status_file), stages, a.retry_failed,
                       simulate=not a.no_simulate, stage_d_default=a.stage_d_default)
        print(json.dumps(p, indent=1)) if a.json else print_plan(p, a.brief)
        return 0
    if a.status:
        s = status_summary(os.path.abspath(a.jobs), os.path.abspath(a.status_file), stages)
        print(json.dumps(s, indent=1)) if a.json else print_status(s)
        return 0
    return real_run(a, stages, steps)


if __name__ == "__main__":
    sys.exit(main())
