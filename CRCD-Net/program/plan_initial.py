"""Queue the jobs that were approved before the long program started (P2 fusion runs, Phase 2 classifier runs),
then the Stage A search. Idempotent: re-running only adds missing job ids.

    python -I program/plan_initial.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from program.jobs import PY, add, add_eval  # noqa: E402

SEL = "evaluation/fusion_selection.json"

# --- P2: post-hoc evals of the exploratory P1 runs (val-selected; optimistic by construction)
for n in ["e02_unet_d4", "e03_unet_d4_nosar", "e04_unet_d3", "e05_unet_d2", "e06_unet_d4_plain"]:
    add_eval(n, "P2")

# --- P2: one-factor U-Net ablations (base 24, depth 4 reference), seed 0, 1500 it
ABL = {"p2_unet_full_s0": [], "p2_unet_nosar_s0": ["--no-sar"], "p2_unet_saronly_s0": ["--sar-only"],
       "p2_unet_d2_s0": ["--depth", "2"], "p2_unet_nomask_s0": ["--no-mask-aware"], "p2_unet_nossim_s0": ["--w-ssim", "0"]}
for n, flags in ABL.items():
    add(n, "P2", PY + ["fusion/train_unet.py", "--name", n, "--iters", "1500", "--select-file", SEL, *flags],
        done=f"logs/{n}.json", max_hours=6)
    add_eval(n, "P2")

# --- P2: CRCDNet, exact e01 recipe, seeds 0-3
for s in range(4):
    n = f"p2_crcdnet_s{s}"
    add(n, "P2", PY + ["fusion/train_fusion.py", "--iters", "2000", "--seed", str(s), "--select-file", SEL,
                       "--out", f"fusion/weights/exp/{n}.pt"], done=f"logs/train_{n}.json", max_hours=6)
    add_eval(n, "P2")

# --- B0: Phase 2 classifier runs (seed 0) + held-out known-story checks
CLF = {"c01_p2_saropt_s0": [], "c02_p2_optonly_s0": ["--no-sar"], "c03_p2_focal_s0": ["--loss", "focal"],
       "c04_p2_temporal_s0": ["--temporal"],
       "c05_p2_storyholdout_s0": ["--exclude-aois", "bengaluru_sarjapur,chimakurthy_quarry"]}
for n, flags in CLF.items():
    add(n, "B", PY + ["semantics/train_classifier.py", "--name", n, "--select-file", SEL, "--seed", "0", *flags],
        done=f"logs/{n}.json", max_hours=6)
for n in ["c01_p2_saropt_s0", "c02_p2_optonly_s0", "c05_p2_storyholdout_s0"]:
    add(f"story_{n}", "B", PY + ["semantics/story_check.py", "--ckpt", f"semantics/weights/exp/{n}.pt", "--name", n],
        done=f"logs/story_{n}.json", max_hours=1)

# --- B0: 5-pipeline land-cover benchmark + bare-land diagnosis on the P2 checkpoints (val)
P2F = [f"fusion/weights/exp/p2_crcdnet_s{s}.pt" for s in range(4)] + ["fusion/weights/exp/p2_unet_full_s0.pt"]
add("bench_p2", "B", PY + ["evaluation/landcover_benchmark.py", "--name", "p2", "--fusion", *P2F,
                           "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"],
    done="logs/landcover_benchmark_p2_val.json", max_hours=3)
add("bare_p2", "B", PY + ["evaluation/diagnose_bare_land.py", "--name", "p2", "--fusion",
                          "fusion/weights/exp/p2_crcdnet_s0.pt", "fusion/weights/exp/p2_unet_full_s0.pt",
                          "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"],
    done="logs/bare_land_p2_val.json", max_hours=2)
add("P2_barrier", "P2", barrier=True, note="P2 + Phase 2 seed-0 done: agent writes the Phase 1 summary")

# --- Stage A search (rung 0 + deciders)
from program.stage_a import plan  # noqa: E402

plan()
print("queued")
