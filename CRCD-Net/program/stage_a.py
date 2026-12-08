"""Stage A: fusion architecture search by successive halving (protocol P2: ranking on the selection slice only).

    python -I program/stage_a.py plan            # queue rung 0 (all configs) + the first decider
Deciders (queued automatically, run by program/run_jobs.py):
    promote1      rung 0 -> top 25% get rung 1
    promote_loss  rung 1 -> top 3 architectures x 6 loss presets
    promote2      top 3 (architecture, loss) -> full runs x 3 seeds, + refinement head on the winner x 3 seeds
    summary       docs/stageA_results.md
Search space (63 architectures): depth {3,4,5} x base width {32,48,64} x
    {early, mid/separate, mid/shared, late/separate, late/shared, xattn/separate, xattn/shared}.
Factorisation (stated honestly): the 6 loss presets are swept on the top-3 architectures only, i.e. we
assume no strong architecture x loss interaction outside the top 3. A 432-run full factorial does not fit on
this CPU. Short rungs favour fast learners; that bias is a known property of successive halving.
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from program.jobs import PY, add, add_eval  # noqa: E402

J = "logs/stageA"
W = "fusion/weights/stageA"
R0 = dict(iters=150, patch=96, eval_every=0)
R1 = dict(iters=600, patch=128, eval_every=200)
R2 = dict(iters=1500, patch=128, eval_every=250)
P2_CLF = "semantics/weights/exp/c01_p2_saropt_s0.pt"  # downstream classifier for rung-2 evals (review finding 2)
SEEDS = (0, 1, 2)
MAX_H = 5.5  # projected-hours cap; the program rule is "ask before any run over 6 h"


def grid():
    out = []
    for depth in (3, 4, 5):
        for base in (32, 48, 64):
            for fusion, branch in [("early", "separate"), ("mid", "separate"), ("mid", "shared"), ("late", "separate"),
                                   ("late", "shared"), ("xattn", "separate"), ("xattn", "shared")]:
                tag = "early" if fusion == "early" else f"{fusion}_{branch}"
                out.append({"arch": f"d{depth}_w{base}_{tag}", "depth": depth, "base": base, "fusion": fusion, "sar_branch": branch})
    return out


def arch_args(a):
    return ["--depth", str(a["depth"]), "--base", str(a["base"]), "--fusion", a["fusion"], "--sar-branch", a["sar_branch"]]


def train_cmd(name, a, rung, loss="l1_ssim", seed=0, head="plain", save=False):
    cmd = PY + ["fusion/train_flex.py", "--name", name, *arch_args(a), "--loss", loss, "--head", head, "--seed", str(seed),
                "--iters", str(rung["iters"]), "--patch", str(rung["patch"]), "--eval-every", str(rung["eval_every"])]
    return cmd if save else cmd + ["--no-save"]


def load(name):
    p = os.path.join(ROOT, J, f"{name}.json")
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)


def projected_hours(ref, rung):
    """From a finished run's measured speed: train time scales with iters x patch area; evals add a constant each."""
    sp = ref["sec_per_it"] * (rung["patch"] / ref["config"]["patch"]) ** 2
    n_eval_ref = max(len(ref["history"]), 1)
    if ref.get("eval_sec") is not None:  # review fix: median eval time (robust to a laptop sleep), see train_flex
        eval_s = ref["eval_sec"]
    else:
        eval_s = max(ref["seconds"] - ref["sec_per_it"] * ref["iters_done"], 0) / n_eval_ref
    n_eval = rung["iters"] // rung["eval_every"] if rung["eval_every"] else 1
    return (sp * rung["iters"] + eval_s * n_eval) / 3600


def note_skip(name, hours):
    p = os.path.join(ROOT, J, "skipped_over_cap.json")
    d = json.load(open(p)) if os.path.exists(p) else {}
    d[name] = round(hours, 2)
    json.dump(d, open(p, "w"), indent=1)
    print(f"SKIP {name}: projected {hours:.1f} h > {MAX_H} h cap (needs the user's approval)")


def ranked(prefix):
    rows = []
    for p in glob.glob(os.path.join(ROOT, J, f"{prefix}*.json")):
        r = json.load(open(p))
        if r.get("final") and r.get("select"):
            rows.append(r)
    return sorted(rows, key=lambda r: (r["select"]["psnr"], r["select"]["ssim"]), reverse=True)


def decider(step, done):
    add(f"A_{step}", "A", PY + ["program/stage_a.py", step], done=f"{J}/{done}", max_hours=0.2)


def mark(name, payload):
    os.makedirs(os.path.join(ROOT, J), exist_ok=True)
    json.dump(payload, open(os.path.join(ROOT, J, name), "w"), indent=1)


# ---------------------------------------------------------------- steps
def plan():
    for a in grid():
        n = f"r0_{a['arch']}"
        add(n, "A", train_cmd(n, a, R0), done=f"{J}/{n}.done", max_hours=2)
    decider("promote1", "promote1.json")


def promote1():
    rows = ranked("r0_")
    k = math.ceil(0.25 * len(rows))
    top = rows[:k]
    for r in top:
        a = {x: r["config"][x] for x in ("depth", "base", "fusion", "sar_branch")}
        a["arch"] = r["name"][3:]
        n = f"r1_{a['arch']}"
        h = projected_hours(r, R1)
        if h > MAX_H:
            note_skip(n, h)
            continue
        add(n, "A", train_cmd(n, a, R1), done=f"{J}/{n}.done", max_hours=6)
    decider("promote_loss", "promote_loss.json")  # queue the next step BEFORE marking this one done (review #9)
    mark("promote1.json", {"n_rung0": len(rows), "promoted": [r["name"] for r in top]})


def promote_loss():
    from fusion.train_flex import LOSS_PRESETS

    top = ranked("r1_")[:3]
    for r in top:
        a = {x: r["config"][x] for x in ("depth", "base", "fusion", "sar_branch")}
        a["arch"] = r["name"][3:]
        for loss in LOSS_PRESETS:
            if loss == "l1_ssim":
                continue  # = the rung-1 run itself
            n = f"rl_{a['arch']}__{loss}"
            h = projected_hours(r, R1)
            if h > MAX_H:
                note_skip(n, h)
                continue
            add(n, "A", train_cmd(n, a, R1, loss=loss), done=f"{J}/{n}.done", max_hours=6)
    decider("promote2", "promote2.json")  # review #9: next step first, own done file last
    mark("promote_loss.json", {"top_archs": [r["name"] for r in top]})


def promote2():
    cands = []
    for r in ranked("r1_") + ranked("rl_"):
        arch = r["name"][3:].split("__")[0]
        cands.append((r["select"]["psnr"], r["select"]["ssim"], arch, r["config"]["loss"], r))
    cands.sort(key=lambda c: (c[0], c[1]), reverse=True)
    top, seen = [], set()
    for c in cands:
        if (c[2], c[3]) not in seen:
            seen.add((c[2], c[3]))
            top.append(c)
        if len(top) == 3:
            break
    chosen = []
    for rank, (_, _, arch, loss, ref) in enumerate(top):
        a = {x: ref["config"][x] for x in ("depth", "base", "fusion", "sar_branch")}
        heads = ["plain", "refine"] if rank == 0 else ["plain"]
        for head in heads:
            for s in SEEDS:
                n = f"r2_{arch}__{loss}{'__refine' if head == 'refine' else ''}_s{s}"
                h = projected_hours(ref, R2) * (1.15 if head == "refine" else 1.0)
                if h > MAX_H:
                    note_skip(n, h)
                    continue
                add(n, "A", train_cmd(n, a, R2, loss=loss, seed=s, head=head, save=True), done=f"{J}/{n}.done", max_hours=6)
                add_eval(n, "A", ckpt=f"{W}/{n}.pt", clf=P2_CLF)
                chosen.append(n)
    decider("summary", "summary.json")  # review #9: next step and barrier first, own done file last
    add("A_barrier", "A", barrier=True, note="end of Stage A: agent writes the stage summary")
    mark("promote2.json", {"top3": [(c[2], c[3], c[0]) for c in top], "runs": chosen})


def summary():
    lines = ["# Stage A results (fusion architecture search, protocol P2)",
             "Ranking metric: selection-slice PSNR (14 scenes from 4 held-out TRAIN AOIs), never val.", ""]
    for prefix, title in (("r0_", "Rung 0 (150 it, patch 96)"), ("r1_", "Rung 1 (600 it, patch 128)"),
                          ("rl_", "Loss sweep on the top-3 architectures (600 it)"), ("r2_", "Rung 2 (1500 it, 3 seeds)")):
        rows = ranked(prefix)
        lines += [f"## {title}: {len(rows)} runs", "| run | params | s/it | select PSNR | SSIM | best it |", "|---|---|---|---|---|---|"]
        lines += [f"| {r['name']} | {r['params']:,} | {r['sec_per_it']:.2f} | {r['select']['psnr']:.3f} | "
                  f"{r['select']['ssim']:.4f} | {r['select']['iter']} |" for r in rows]
        lines.append("")
    try:
        from fusion.summarize_fusion import table

        names = sorted(os.path.basename(p)[5:-9] for p in glob.glob(os.path.join(ROOT, "logs", "eval_r2_*_val.json")))
        if names:
            lines += ["## Rung 2 on val (post hoc, once per checkpoint; mean ± std over seeds)", table(names)]
    except Exception as exc:  # summary must not fail the stage
        lines.append(f"(val table failed: {exc})")
    skipped = os.path.join(ROOT, J, "skipped_over_cap.json")
    if os.path.exists(skipped):
        lines += ["", "## Runs NOT executed (projected over the 6 h cap; need approval)", json.dumps(json.load(open(skipped)))]
    with open(os.path.join(ROOT, "docs", "stageA_results.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    mark("summary.json", {"ok": True})


if __name__ == "__main__":
    {"plan": plan, "promote1": promote1, "promote_loss": promote_loss, "promote2": promote2, "summary": summary}[sys.argv[1]]()
