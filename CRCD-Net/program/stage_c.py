"""Stage C: change detection (planner; the main session calls plan(), nothing here runs a model).

    python -I program/stage_c.py estimate  # dry run: the jobs queue() would add now, with projected hours
    python -I program/stage_c.py plan      # queue the C_queue decider (Stage C can be queued before Stage B ends)
    python -I program/stage_c.py queue     # discover the checkpoints now and queue every Stage C job
    python -I program/stage_c.py summary   # docs/stageC_results.md from the logs (queued as the last Stage C job)
    (estimate / queue accept --all-groups)

plan() queues one decider, C_queue. program/run_jobs.py reaches it after every job above it in jobs.jsonl (Stage B),
and only then globs the classifier checkpoints and appends, in this order:
  1. approach (c), change heads: semantics/train_change.py x seeds 0-2 on each base in CHANGE_BASES (seed-matched
     base checkpoint when it exists, else its _s0)
  2. per classifier group G (seed members together: the FAMILIES that matter for change + the shipped P1 classifier
     as the reference that also carries the rule rows; --all-groups takes every c0*_p2_*_s* group Stage B made),
     then per change-head group:
        C_sel_<G>    change_benchmark --split select   fits the calibrated thresholds on the slice (approach a)
        C_val_<G>    change_benchmark --split val      argmax + calibrated (stacked-date groups = approach b)
        C_story_<G>  change_stories                    held-out stories only (train-AOI stories need excluded_aois)
  3. C_summary decider, then C_barrier (stage end: the agent writes up).
Projected hours: model passes x SEC_PER_PASS (measured in the Stage C smoke test, docs/notes/stageC_notes.md). A val job
projected over MAX_H is split into one job per cloud level; anything still over the cap is listed, not queued.
"""
from __future__ import annotations

import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from program.jobs import PY, add  # noqa: E402

J = "logs/stageC"
SELECT = "evaluation/fusion_selection.json"
CLF_GLOB = "semantics/weights/exp/c0*_p2_*_s*.pt"
SHIPPED = "semantics/weights/classifier_dw.pt"
# One fusion family, 3 seeds -> mean +- std rows. Stage A's winner (best mean selection-slice PSNR over 3 seeds at
# rung 2; docs/stageA_results.md), which replaced the P2 CRCDNet placeholder (fusion/weights/exp/p2_crcdnet_s*) once
# Stage A ended on 2026-11-26.
FUSION = [f"fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s{s}.pt" for s in (0, 1, 2)]
# Stage B families benchmarked by default (program/stage_b.py names): the main recipe, the two multi-date models
# (approach b), the story holdout and the two fill-fine-tuned ones. c02 / c03 / c06 only with --all-groups.
FAMILIES = ["c01_p2_saropt", "c04_p2_temporal", "c05_p2_storyholdout", "c07_p2_stack2", "c08_p2_ftgauss",
            "c09_p2_ftfusion"]
CHANGE_BASES = {"cc01_p2_saropt": "c01_p2_saropt", "cc05_p2_storyholdout": "c05_p2_storyholdout"}
SEEDS = (0, 1, 2)
SEL_LEVELS = ["headline_25"]
VAL_LEVELS = ["headline_25", "high_60"]
SCENARIOS = ["t2", "both"]
N_SCENES = {"select": 14, "val": 24}  # scenes per split (4 + 6 AOIs x ~3.5 dates)
SEC_PER_PASS = 2.5  # one full-scene model pass. Smoke test: ~2 s on the largest val scene (Dubai) with 2 threads
#                     under a concurrent training job, so conservative for the runner (all cores)
OVERHEAD = 1.5  # scoring, histograms, bootstrap, I/O
MAX_H = 5.5
TRAIN_CHANGE_H = 4.0


def _rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


def stem(path):
    import re

    return re.sub(r"_s\d+$", "", os.path.splitext(os.path.basename(path))[0])


def classifier_groups():
    """{group stem: [checkpoint paths]} for every Stage B P2 classifier group, plus 'shipped' (P1 reference)."""
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, CLF_GLOB))):
        out.setdefault(stem(p), []).append(_rel(p))
    if os.path.exists(os.path.join(ROOT, SHIPPED)):
        out["shipped"] = [SHIPPED]
    return out


def fusion_set():
    return [p for p in FUSION if os.path.exists(os.path.join(ROOT, p))]


def is_multi_date(ckpt):
    try:
        import torch

        cfg = torch.load(os.path.join(ROOT, ckpt), map_location="cpu")["config"]
        return bool(cfg.get("stack_dates") or cfg.get("temporal"))
    except Exception:
        return False


def projected_hours(split, n_levels, n_models, n_fusion, rule=False, multi_date=False):
    """Model passes per job: per scene and level, every fusion fill (n_fusion) plus every model on every cloudy
    view (nofill, gaussian, fusion fills); plus one clean pass per scene and model. Multi-date models also rerun
    when a cloudy partner enters their context (x2 on the cloudy passes). Rule passes count half."""
    cloudy = n_models * (2 + n_fusion) * (2 if multi_date else 1) + (0.5 * (1 + n_fusion) if rule else 0)
    passes = N_SCENES[split] * (n_levels * (n_fusion + cloudy) + n_models + (0.5 if rule else 0))
    return passes * SEC_PER_PASS * OVERHEAD / 3600


def _common(cmd, clf, heads, fusion, thresholds, rule):
    if clf:
        cmd += ["--clf", *clf]
    if heads:
        cmd += ["--head", *heads]
    if fusion:
        cmd += ["--fusion", *fusion]
    if thresholds:
        cmd += ["--thresholds", thresholds]
    if not rule:
        cmd.append("--no-rule")
    return cmd


def bench_cmd(name, split, levels, clf=(), heads=(), fusion=(), thresholds="", rule=False):
    cmd = PY + ["evaluation/change_benchmark.py", "--name", name, "--split", split, "--levels", *levels,
                "--scenarios", *SCENARIOS]
    return _common(cmd, clf, heads, fusion, thresholds, rule)


def story_cmd(name, clf=(), heads=(), fusion=(), thresholds="", rule=False):
    cmd = PY + ["evaluation/change_stories.py", "--name", name, "--levels", "headline_25", "--scenarios", *SCENARIOS]
    return _common(cmd, clf, heads, fusion, thresholds, rule)


def build_jobs(all_groups=False):
    """Every Stage C job queue() would add now: [(id, cmd, done, max_hours, projected_hours)], skipped {id: hours},
    and the discovered inputs. Pure: writes nothing."""
    found = classifier_groups()
    groups = found if all_groups else {g: m for g, m in found.items() if g in FAMILIES or g == "shipped"}
    fusion = fusion_set()
    jobs, skipped, heads_by_group = [], {}, {}
    for prefix, base_stem in CHANGE_BASES.items():
        members = found.get(base_stem, [])
        if not members:
            print(f"no {base_stem}_s* checkpoints: change head {prefix} not queued")
            continue
        heads_by_group[prefix] = []
        for s in SEEDS:
            base = next((m for m in members if m.endswith(f"_s{s}.pt")), members[0])
            n = f"{prefix}_s{s}"
            jobs.append((f"C_train_{n}", PY + ["semantics/train_change.py", "--init", base, "--name", n,
                                               "--select-file", SELECT, "--seed", str(s)],
                         f"logs/{n}.json", TRAIN_CHANGE_H + 1, TRAIN_CHANGE_H))
            heads_by_group[prefix].append(f"semantics/weights/exp/{n}.pt")
    rule_group = "shipped" if "shipped" in groups else (sorted(groups)[0] if groups else None)
    specs = [(g, m, [], g == rule_group, any(is_multi_date(x) for x in m)) for g, m in sorted(groups.items())]
    specs += [(p, [], h, False, False) for p, h in heads_by_group.items()]
    for g, clf, heads, rule, md in specs:
        n_models = len(clf) + len(heads)
        thr = f"logs/change_thresholds_{g}.json"
        h = projected_hours("select", len(SEL_LEVELS), n_models, len(fusion), rule, md)
        if h > MAX_H:
            skipped[f"C_sel_{g}"] = round(h, 2)
            continue
        jobs.append((f"C_sel_{g}", bench_cmd(g, "select", SEL_LEVELS, clf, heads, fusion, rule=rule), thr,
                     min(6.0, max(1.0, 2 * h)), h))
        h = projected_hours("val", len(VAL_LEVELS), n_models, len(fusion), rule, md)
        chunks = [(g, VAL_LEVELS)] if h <= MAX_H else [(f"{g}_{lv}", [lv]) for lv in VAL_LEVELS]
        for name, lvs in chunks:
            hh = projected_hours("val", len(lvs), n_models, len(fusion), rule, md)
            if hh > MAX_H:
                skipped[f"C_val_{name}"] = round(hh, 2)
                continue
            jobs.append((f"C_val_{name}", bench_cmd(name, "val", lvs, clf, heads, fusion, thr, rule),
                         f"logs/change_benchmark_{name}_val.json", min(6.0, max(1.0, 2 * hh)), hh))
        hs = projected_hours("val", 1, n_models, len(fusion), rule, md) / 4  # stories: ~6 scenes, one level
        jobs.append((f"C_story_{g}", story_cmd(g, clf, heads, fusion, thr, rule), f"logs/change_stories_{g}.json",
                     2.0, hs))
    return jobs, skipped, {"groups": groups, "fusion": fusion, "heads": heads_by_group}


def decider(step, done):
    add(f"C_{step}", "C", PY + ["program/stage_c.py", step], done=f"{J}/{done}", max_hours=0.2)


def mark(name, payload):
    os.makedirs(os.path.join(ROOT, J), exist_ok=True)
    json.dump(payload, open(os.path.join(ROOT, J, name), "w"), indent=1)


# ---------------------------------------------------------------- steps
def plan(defer=True):
    """Queue Stage C. defer=True: one decider that discovers the checkpoints when the runner reaches it;
    defer=False: discover and queue now (only once the Stage B classifiers exist)."""
    if defer:
        decider("queue", "queue.json")
    else:
        queue()


def queue(all_groups=False):
    jobs, skipped, inputs = build_jobs(all_groups)
    for jid, cmd, done, max_h, _ in jobs:
        add(jid, "C", cmd, done=done, max_hours=round(max_h, 2))
    if skipped:
        mark("skipped_over_cap.json", skipped)
        for jid, h in skipped.items():
            print(f"SKIP {jid}: projected {h:.1f} h > {MAX_H} h cap (needs the user's approval)")
    decider("summary", "summary.json")  # review #9: next step and barrier first, own done file last
    add("C_barrier", "C", barrier=True, note="end of Stage C: agent writes the stage summary")
    mark("queue.json", {**inputs, "jobs": [j[0] for j in jobs], "projected_hours": round(sum(j[4] for j in jobs), 1)})


def estimate(all_groups=False):
    """Dry run: print the jobs queue() would add now. Writes nothing."""
    jobs, skipped, inputs = build_jobs(all_groups)
    for jid, _, done, max_h, h in jobs:
        print(f"{jid:44s} ~{h:4.1f} h (timeout {max_h:.1f} h) -> {done}")
    for jid, h in skipped.items():
        print(f"{jid:44s} SKIPPED: projected {h:.1f} h > {MAX_H} h")
    print(f"{len(jobs)} jobs, ~{sum(j[4] for j in jobs):.1f} CPU h projected; groups: {sorted(inputs['groups'])}; "
          f"fusion: {inputs['fusion']}")
    return jobs


def _benchmark_table(path, block="headline_25|both|all"):
    d = json.load(open(path))
    B = d["aggregate"]["blocks"].get(block)
    if not B:
        return [f"(no {block} block in {os.path.basename(path)})"]
    types = ["urban_gain", "forest_loss", "water_change"]
    L = [f"### {os.path.basename(path)} ({block}; {B['n_pairs']} pairs, {B['n_aois']} AOIs)",
         "| pipeline | mode | " + " | ".join(f"{t} F1 whole / hidden (area ratio)" for t in types) + " |",
         "|---|---|" + "---|" * len(types)]
    f = lambda e, k: "-" if not e or e.get(k) is None else f"{e[k]:.3f}"  # noqa: E731
    for name, R in sorted(B["rows"].items()):
        for mode, X in R.items():
            cells = [f"{f(X['whole'][t], 'f1')} / {f(X['hidden'][t], 'f1')} (×{f(X['whole'][t], 'area_ratio')})" for t in types]
            L.append(f"| {name} | {mode} | " + " | ".join(cells) + " |")
    return L


def summary():
    lines = ["# Stage C results (change detection vs Dynamic World change; weak labels, not ground truth)",
             "Protocol P2: calibrated thresholds and change heads chosen on the selection slice; val scored once.", ""]
    for p in sorted(glob.glob(os.path.join(ROOT, "logs", "change_benchmark_*_val.json"))):
        try:
            lines += _benchmark_table(p) + [""]
        except Exception as exc:  # the summary must not fail the stage
            lines.append(f"({os.path.basename(p)} failed: {exc})")
    lines.append("## Known stories (true optical rows; full tables in logs/change_stories_*.md)")
    lines.append("| file | story | model | DW Δ | argmax Δ (ratio) | soft Δ (ratio) | DW gross | argmax gross | calibrated gross |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    fmt = lambda x, fm="+.3f": "-" if x is None else format(x, fm)  # noqa: E731
    for p in sorted(glob.glob(os.path.join(ROOT, "logs", "change_stories_*.json"))):
        try:
            d = json.load(open(p))
            for aoi, S in d["stories"].items():
                for r in S["rows"]:
                    if r["pipeline"] != "true":
                        continue
                    g = r["regions"]["all"]
                    am, so, ca = g.get("argmax", {}), g.get("soft") or {}, g.get("calibrated") or {}
                    lines.append(f"| {os.path.basename(p)} | {aoi} | {r['model']} | {fmt(g['dw']['net'])} | "
                                 f"{fmt(am.get('net'))} ({fmt(am.get('ratio'), '.2f')}) | {fmt(so.get('net'))} "
                                 f"({fmt(so.get('ratio'), '.2f')}) | {fmt(g['dw']['gross'], '.3f')} | "
                                 f"{fmt(am.get('gross'), '.3f')} | {fmt(ca.get('gross'), '.3f')} |")
        except Exception as exc:
            lines.append(f"({os.path.basename(p)} failed: {exc})")
    heads = [p for prefix in CHANGE_BASES for p in sorted(glob.glob(os.path.join(ROOT, "logs", f"{prefix}_s*.json")))]
    if heads:
        lines += ["", "## Change heads on val (post hoc, once; F1 at the slice thresholds vs the base's argmax change)",
                  "| head | condition | urban_gain | forest_loss | water_change |", "|---|---|---|---|---|"]
        for p in heads:
            try:
                v = json.load(open(p))["val"]
                for cond, R in v.items():
                    cells = [f"{R[t].get('at_slice_threshold', {}).get('f1', float('nan')):.3f} (base {R[t]['base_argmax']['f1']:.3f})"
                             for t in ("urban_gain", "forest_loss", "water_change")]
                    lines.append(f"| {os.path.basename(p)[:-5]} | {cond} | " + " | ".join(cells) + " |")
            except Exception as exc:
                lines.append(f"({os.path.basename(p)} failed: {exc})")
    skipped = os.path.join(ROOT, J, "skipped_over_cap.json")
    if os.path.exists(skipped):
        lines += ["", "## Jobs NOT queued (projected over the cap; need approval)", json.dumps(json.load(open(skipped)))]
    with open(os.path.join(ROOT, "docs", "stageC_results.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    mark("summary.json", {"ok": True})


if __name__ == "__main__":
    step = sys.argv[1]
    kw = {"all_groups": True} if "--all-groups" in sys.argv[2:] else {}
    {"plan": lambda: plan(), "queue": lambda: queue(**kw), "estimate": lambda: estimate(**kw), "summary": summary}[step]()
