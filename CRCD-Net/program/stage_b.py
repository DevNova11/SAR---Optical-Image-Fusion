"""Stage B plan: the classifier program, 3 seeds per arm, then one benchmark over every family and pipeline.

    python -I program/stage_b.py plan        # append the jobs to program/jobs.jsonl (idempotent by id)

Arms (all protocol P2: train minus the selection slice, checkpoints picked on the slice, val scored once):
    c01 saropt      SAR + optical, original recipe. Also the "no-fill, cloud-aware" pipeline: the same checkpoint
                    fed cloudy optical + the cloud mask (its recipe already trains with masked optical).
    c02 optonly     optical only, trained from scratch (--no-sar)
    c03 focal       Agriculture fix: class-weighted focal loss
    c04 temporal    Agriculture fix: multi-date context features (NDVI mean/std, SAR std over other dates)
    c05 storyhold   original recipe without bengaluru_sarjapur + chimakurthy_quarry (held-out known stories)
    c06 balanced    Agriculture fix: class-balanced patch sampling (class weights off: one balancing mechanism)
    c07 stack2      temporal model: stacked-date input, the 2 nearest other dates of the AOI
    c08 ftgauss     c01 seed k fine-tuned on Gaussian-filled optical (pipeline 6, Gaussian fill)
    c09 ftfusion    c01 seed k fine-tuned on fills from fusion p2_crcdnet seed k (pipeline 6, fusion fill)
Seed 0 of c01-c05 is queued by program/plan_initial.py; this adds the rest.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from program.jobs import PY, add  # noqa: E402

SEL = "evaluation/fusion_selection.json"
SEEDS = (0, 1, 2)
W = "semantics/weights/exp"
STORY_HOLDOUT = "bengaluru_sarjapur,chimakurthy_quarry"
FT = ["--iters", "1000", "--lr", "5e-4", "--p-cloud", "0.8", "--select-metric", "filled"]
ARMS = {  # family -> (flags, seeds to queue here)
    "c01_p2_saropt": ([], (1, 2)),
    "c02_p2_optonly": (["--no-sar"], (1, 2)),
    "c03_p2_focal": (["--loss", "focal"], (1, 2)),
    "c04_p2_temporal": (["--temporal"], (1, 2)),
    "c05_p2_storyholdout": (["--exclude-aois", STORY_HOLDOUT], (1, 2)),
    "c06_p2_balanced": (["--sampling", "balanced", "--class-weight", "none"], SEEDS),
    "c07_p2_stack2": (["--stack-dates", "2"], SEEDS),
}
FT_ARMS = {
    "c08_p2_ftgauss": lambda s: ["--fill", "gaussian"],
    "c09_p2_ftfusion": lambda s: ["--fill", f"fusion/weights/exp/p2_crcdnet_s{s}.pt"],
}
BENCH_FAMILIES = ["c01_p2_saropt", "c02_p2_optonly", "c03_p2_focal", "c04_p2_temporal", "c06_p2_balanced",
                  "c07_p2_stack2", "c08_p2_ftgauss", "c09_p2_ftfusion"]
FUSION = [f"fusion/weights/exp/p2_crcdnet_s{s}.pt" for s in range(4)]


def clf_cmd(name, seed, flags):
    return PY + ["semantics/train_classifier.py", "--name", name, "--select-file", SEL, "--seed", str(seed), *flags]


def jobs():
    """Every Stage B job as (id, cmd, done, max_hours, barrier, note); ordered so dependencies come first."""
    out = []
    for fam, (flags, seeds) in ARMS.items():
        for s in seeds:
            n = f"{fam}_s{s}"
            out.append((n, clf_cmd(n, s, flags), f"logs/{n}.json", 6, False, ""))
    for fam, extra in FT_ARMS.items():
        for s in SEEDS:
            n = f"{fam}_s{s}"
            out.append((n, clf_cmd(n, s, ["--init", f"{W}/c01_p2_saropt_s{s}.pt", *extra(s), *FT]),
                        f"logs/{n}.json", 6, False, ""))
    for fam in ("c01_p2_saropt", "c02_p2_optonly", "c05_p2_storyholdout"):
        for s in (1, 2):
            n = f"{fam}_s{s}"
            out.append((f"story_{n}", PY + ["semantics/story_check.py", "--ckpt", f"{W}/{n}.pt", "--name", n],
                        f"logs/story_{n}.json", 1, False, ""))
    clfs = [f"{W}/{fam}_s{s}.pt" for fam in BENCH_FAMILIES for s in SEEDS]
    out.append(("bench_stageB", PY + ["evaluation/classifier_benchmark.py", "--name", "stageB", "--clf", *clfs,
                                      "--fusion", *FUSION, "--ref", "c01_p2_saropt"],
                "logs/classifier_benchmark_stageB_val.json", 6, False, ""))
    out.append(("B_barrier", [], "", 0, True, "end of Stage B: agent writes the stage summary"))
    return out


def plan():
    added = 0
    for jid, cmd, done, hours, barrier, note in jobs():
        added += add(jid, "B", cmd, done=done, max_hours=hours, barrier=barrier, note=note)
    print(f"stage B: {added} jobs added")


if __name__ == "__main__":
    if sys.argv[1:] == ["plan"]:
        plan()
    else:
        sys.exit("usage: python -I program/stage_b.py plan")
