"""Stage E compute: rescore the finished P2 fusion evals with the two review fixes, under new names.

    python -I program/stage_e.py plan        # append the jobs to program/jobs.jsonl (idempotent by id)

Review finding 1: the plain 'ssim' key also scores what a method outputs on visible pixels, so every eval now adds
'ssim_composite' (visible region set to the truth). Review finding 2: the downstream classifier was the shipped P1
model, selected on val; these reruns use the P2 classifier c01_p2_saropt_s0. Results go to
logs/eval_E_<name>_val.json; the original logs/eval_<name>_val.json files are left exactly as they are.

Stage B calibration follow-up: bench_stageB fitted ONE temperature per classifier pooled over its pipelines, which
the filled pipelines dominate; it over-softened clear-sky and no-fill predictions (e.g. c01 true ECE 0.068 -> 0.148).
bench_stageB_pp refits one temperature per (classifier, pipeline group) on the selection slice and rescores the
headline level only (mIoU is unchanged by a temperature; only ECE/NLL move) -> logs/classifier_benchmark_stageB_pp_val.json.
Everything else in Stage E (bootstrap, Holm, effect sizes) is evaluation/stats.py on saved files: no compute.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from program.jobs import PY, add, add_eval  # noqa: E402
from program.stage_b import BENCH_FAMILIES, FUSION, SEEDS, W  # noqa: E402

P2_CLF = "semantics/weights/exp/c01_p2_saropt_s0.pt"
RESCORE = [f"p2_crcdnet_s{s}" for s in range(4)] + [f"p2_unet_{v}_s0" for v in
                                                    ("full", "nosar", "saronly", "d2", "nomask", "nossim")]


def jobs():
    """(name, ckpt) of every rescoring eval; names are E_<original> so no finished file is overwritten."""
    return [(f"E_{n}", f"fusion/weights/exp/{n}.pt") for n in RESCORE]


def bench_pp_job():
    clfs = [f"{W}/{fam}_s{s}.pt" for fam in BENCH_FAMILIES for s in SEEDS]
    cmd = PY + ["evaluation/classifier_benchmark.py", "--name", "stageB_pp", "--clf", *clfs, "--fusion", *FUSION,
                "--ref", "c01_p2_saropt", "--levels", "headline_25", "--temp-per-pipeline"]
    return "bench_stageB_pp", cmd, "logs/classifier_benchmark_stageB_pp_val.json"


def plan():
    added = sum(add_eval(name, "E", ckpt=ckpt, clf=P2_CLF) for name, ckpt in jobs())
    jid, cmd, done = bench_pp_job()
    added += add(jid, "E", cmd, done=done, max_hours=3)
    print(f"stage E: {added} jobs added")


if __name__ == "__main__":
    if sys.argv[1:] == ["plan"]:
        plan()
    else:
        sys.exit("usage: python -I program/stage_e.py plan")
