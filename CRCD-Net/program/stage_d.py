"""Stage D: robustness (leave-one-region-out CV, stress tests, seed-ensemble uncertainty). Job plan only.

    python -I program/stage_d.py estimate                 # print every job + CPU-hour estimate; queues NOTHING
    python -I program/stage_d.py plan                     # append the jobs to program/jobs.jsonl (idempotent by id)
    python -I program/stage_d.py plan --from-stage-a      # LORO fusion = Stage A's rung-2 winner, see stage_a_winner
    python -I program/stage_d.py plan --fusion-args "--depth 5 --base 48 --fusion xattn --sar-branch shared --loss l1_ssim_sam"

Jobs, in queue order (all stage "D", protocol P2 inside every fold, val/test never used for selection):
    D_stress_<name>        evaluation/stress_test.py on val: cloud 10-90 % (rect + blob), SAR noise 0.5-3 dB, missing
                           SAR (+ other dates' SAR for multi-date classifiers), SAR date mismatch / farther context
    D_unc_fus_<name>       evaluation/uncertainty.py fusion: 4-seed P2 CRCDNet ensemble (std vs |error|)
    D_loro_clf_<region>    semantics/train_classifier.py, default recipe, seed 0, on fold <region> (6 folds)
    D_loro_eval_clf_<r>    evaluation/loro.py eval on the held-out region; D_loro_agg_clf: per-region table, mean ± std
    D_loro_<tag>_<region>  fusion/train_flex.py with the Stage A winner's arguments (parameter), rung-2 budget, seed 0
    D_loro_eval_<tag>_<r>  fold eval, downstream with that fold's LORO classifier; D_loro_agg_<tag>
    D_unc_clf_<family>     evaluation/uncertainty.py classifier on <family>_s0..s2 (Stage B seeds; skipped by the
                           runner as failed if fewer than 2 seeds exist at that point; rerun with --retry-failed)
    D_barrier              stage end: the agent writes the Stage D summary
CPU-hour estimates: measured where a reference run exists (c01_p2_saropt_s0 for the classifier recipe; a Stage A
logs/stageA/<ref>.json for the fusion config via program.stage_a.projected_hours), otherwise the figures in EST.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import sys
from typing import Dict, List, Optional, Sequence

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from program.jobs import PY, add  # noqa: E402

J = "logs/stageD"
JT = "logs/stageD/train"
FOLDS = "evaluation/folds"
WF = "fusion/weights/stageD"
WC = "semantics/weights/stageD"
DEFAULT_FUSION_ARGS = ["--depth", "4", "--base", "32", "--fusion", "mid", "--sar-branch", "separate", "--loss", "l1_ssim"]
R2 = {"--iters": "1500", "--patch": "128", "--eval-every": "250"}  # Stage A rung-2 budget (program/stage_a.R2)
RESERVED = {"--name", "--splits", "--select-file", "--json-dir", "--weights-dir", "--no-save", "--data-dir"}
FUSION_REF = "fusion/weights/exp/p2_crcdnet_s0.pt"  # the P2 reference fusion model (4 seeds)
STAGE_A_BEST = "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine"  # Stage A winner, <stem>_s0..s2.pt
CLF_REF = "semantics/weights/exp/c01_p2_saropt_s0.pt"  # = the no-fill cloud-aware classifier (same checkpoint)
STRESS = [
    {"name": "stagea_c01", "fusion": f"{STAGE_A_BEST}_s0.pt", "clf": CLF_REF},
    {"name": "stagea_c04temporal", "fusion": f"{STAGE_A_BEST}_s0.pt", "clf": "semantics/weights/exp/c04_p2_temporal_s0.pt"},
    {"name": "p2crcdnet_c01", "fusion": FUSION_REF, "clf": CLF_REF},
    {"name": "p2crcdnet_c04temporal", "fusion": FUSION_REF, "clf": "semantics/weights/exp/c04_p2_temporal_s0.pt"},
]
# name -> (family under fusion/weights/exp, seeds), or name -> [checkpoint paths] for members stored elsewhere
FUSION_ENSEMBLES = {"stagea_refine": [f"{STAGE_A_BEST}_s{s}.pt" for s in (0, 1, 2)],
                    "p2_crcdnet": ("p2_crcdnet", "0,1,2,3")}
CLF_FAMILIES = {"c01_p2_saropt": "0,1,2"}  # family under semantics/weights/exp -> seeds
# Fallback CPU hours (this laptop, one job at a time) when no measured reference exists. Bases:
#   classifier 3000 it x ~0.2 s + 12 selection evals (~14 scenes x 5 passes) + one post-hoc fold eval;
#   fusion rung 2 = program_status.md (12 runs ~27 h -> ~2.3 h each);
#   fold eval ~ eval_fusion without downstream on 12-28 scenes (val with downstream: 4-8 min for 24 scenes);
#   stress: ~24 val scenes x ~25 conditions x (fusion + 4 classifier passes + SSIM);
#   uncertainty: members x levels forward passes on 24 scenes.
EST = {"clf_train": 0.75, "fus_train": 2.3, "eval_clf": 0.05, "eval_fus": 0.2, "agg": 0.02, "stress": 0.7,
       "unc_fus": 0.4, "unc_clf": 0.15}


def regions() -> List[str]:
    """Region names from evaluation/folds/regions.json (written by `python -I evaluation/loro.py build`)."""
    p = os.path.join(ROOT, FOLDS, "regions.json")
    if not os.path.exists(p):
        raise SystemExit(f"{p} missing: run `python -I evaluation/loro.py build` first")
    with open(p, encoding="utf-8") as f:
        regs = list(json.load(f)["regions"])
    for r in regs:
        for suffix in ("", "_select"):
            if not os.path.exists(os.path.join(ROOT, FOLDS, f"loro_{r}{suffix}.json")):
                raise SystemExit(f"fold file loro_{r}{suffix}.json missing: run `python -I evaluation/loro.py build`")
    return regs


def fusion_train_args(fusion_args=None) -> List[str]:
    """train_flex.py architecture/loss arguments + the rung-2 budget unless given. Fold/output flags are reserved."""
    args = shlex.split(fusion_args) if isinstance(fusion_args, str) else list(fusion_args or DEFAULT_FUSION_ARGS)
    bad = sorted({a.split("=")[0] for a in args if a.split("=")[0] in RESERVED})
    if bad:
        raise ValueError(f"fusion args must not set {bad}: Stage D sets the fold, selection slice and output paths")
    have = {a.split("=")[0] for a in args if a.startswith("--")}
    for k, v in R2.items():
        if k not in have:
            args += [k, v]
    if "--seed" not in have:
        args += ["--seed", "0"]
    return args


def best_stage_a_args(path: str = os.path.join(ROOT, "logs", "stageA", "promote2.json")) -> Optional[List[str]]:
    """Stage A's top (architecture, loss) from promote2.json as train_flex arguments (plain head). None if not there yet.
    If the refinement head won in docs/stageA_results.md, append ["--head", "refine"] yourself."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        top = json.load(f).get("top3") or []
    if not top:
        return None
    arch, loss = top[0][0], top[0][1]
    m = re.match(r"d(\d+)_w(\d+)_(early|mid|late|xattn)(?:_(separate|shared))?$", arch)
    if not m:
        return None
    return ["--depth", m.group(1), "--base", m.group(2), "--fusion", m.group(3), "--sar-branch", m.group(4) or "separate",
            "--loss", loss]


def stage_a_winner(stage_a_dir: str = os.path.join(ROOT, "logs", "stageA")) -> Optional[Dict]:
    """Stage A's winner: the rung-2 config (architecture, loss, head) with the best mean selection-slice PSNR over its
    seeds (ties broken by mean SSIM). -> {"stem", "args" (train_flex arguments), "psnr", "ssim", "seeds"}, or None
    before rung 2 has results. Selection-slice numbers only: val is never read here."""
    import glob

    groups: Dict[str, List[Dict]] = {}
    for p in sorted(glob.glob(os.path.join(stage_a_dir, "r2_*.json"))):
        try:
            with open(p, encoding="utf-8") as f:
                r = json.load(f)
        except (ValueError, OSError):
            continue
        if not r.get("final") or not r.get("select") or not r.get("config"):
            continue
        groups.setdefault(re.sub(r"_s\d+$", "", r["name"]), []).append(r)
    if not groups:
        return None

    def mean(rs, k):
        return sum(r["select"][k] for r in rs) / len(rs)

    stem, rs = max(groups.items(), key=lambda kv: (mean(kv[1], "psnr"), mean(kv[1], "ssim")))
    c = rs[0]["config"]
    args = ["--depth", str(c["depth"]), "--base", str(c["base"]), "--fusion", c["fusion"],
            "--sar-branch", c.get("sar_branch", "separate"), "--loss", c["loss"]]
    if c.get("head", "plain") != "plain":
        args += ["--head", c["head"]]
    return {"stem": stem, "args": args, "psnr": mean(rs, "psnr"), "ssim": mean(rs, "ssim"),
            "seeds": sorted(int(r["config"]["seed"]) for r in rs)}


def _measured_hours(path: str, key: str = "seconds") -> Optional[float]:
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        return None
    try:
        with open(p, encoding="utf-8") as f:
            s = json.load(f).get(key)
        return float(s) / 3600 if s else None
    except (ValueError, OSError):
        return None


def est_clf_train() -> float:
    h = _measured_hours("logs/c01_p2_saropt_s0.json")  # same recipe; P2 selection + post-hoc eval included
    return round(1.1 * h, 2) if h else EST["clf_train"]


def est_fus_train(stage_a_ref: str = "") -> float:
    if stage_a_ref:
        p = os.path.join(ROOT, "logs", "stageA", f"{stage_a_ref}.json")
        if os.path.exists(p):
            from program.stage_a import projected_hours

            with open(p, encoding="utf-8") as f:
                ref = json.load(f)
            return round(projected_hours(ref, {"iters": 1500, "patch": 128, "eval_every": 250}), 2)
    return EST["fus_train"]


def _max_h(est: float, floor: float = 1.0, cap: float = 6.0) -> float:
    return round(min(cap, max(floor, 3 * est)), 1)


def jobs_spec(fusion_args=None, fusion_tag: str = "fus", stage_a_ref: str = "", stress: Sequence[Dict] = STRESS,
              stress_splits: Sequence[str] = ("val",), fusion_ensembles: Dict = FUSION_ENSEMBLES,
              clf_families: Dict = CLF_FAMILIES, loro_classifier: bool = True, loro_fusion: bool = True) -> List[Dict]:
    """Every Stage D job as a dict (id, stage, cmd, done, max_hours, est_hours, note). Pure: writes nothing."""
    if fusion_tag == "clf" or not re.match(r"^[a-z0-9_]+$", fusion_tag):
        raise ValueError(f"bad fusion tag {fusion_tag!r}")
    regs = regions()
    jobs: List[Dict] = []

    def job(jid, cmd, done, est, note="", max_hours=None):
        jobs.append({"id": jid, "stage": "D", "cmd": PY + cmd, "done": done, "est_hours": round(est, 2),
                     "max_hours": max_hours or _max_h(est), "note": note})

    for s in stress:
        for split in stress_splits:
            if split == "test":
                raise ValueError("Stage D never queues the test split")
            stem = f"stress_{s['name']}" if split == "val" else f"stress_{s['name']}_{split}"
            cmd = ["evaluation/stress_test.py", "--name", s["name"], "--split", split]
            if s.get("fusion"):
                cmd += ["--fusion-ckpt", s["fusion"]]
            if s.get("clf"):
                cmd += ["--clf-ckpt", s["clf"]]
            job(f"D_{stem}", cmd, f"{J}/{stem}.json", EST["stress"] * (0.6 if split == "select" else 1.0),
                "stress tests (cloud cover, SAR noise, missing SAR, date mismatch)")
    for name, spec in fusion_ensembles.items():
        if isinstance(spec, tuple):
            family, seeds = spec
            members = ["--family", family, "--seeds", seeds]
            n_members = len([x for x in seeds.split(",") if x])
        else:
            members, n_members = ["--ckpts", *spec], len(spec)
        job(f"D_unc_fus_{name}", ["evaluation/uncertainty.py", "fusion", "--name", name, *members],
            f"{J}/uncertainty_{name}.json", EST["unc_fus"] * n_members / 4, "fusion seed-ensemble std vs |error|")
    if loro_classifier:
        h = est_clf_train()
        for r in regs:
            n = f"loro_clf_{r}"
            job(f"D_{n}", ["semantics/train_classifier.py", "--name", n, "--splits", f"{FOLDS}/loro_{r}.json",
                           "--select-file", f"{FOLDS}/loro_{r}_select.json", "--seed", "0", "--out", f"{WC}/{n}.pt",
                           "--json-dir", JT],
                f"{JT}/{n}.json", h, f"LORO classifier, fold {r}, default recipe", max_hours=_max_h(h, 2.0))
            job(f"D_loro_eval_clf_{r}", ["evaluation/loro.py", "eval", "--kind", "classifier", "--ckpt", f"{WC}/{n}.pt",
                                         "--region", r, "--name", "clf"],
                f"{J}/loro_clf_{r}.json", EST["eval_clf"], f"LORO classifier eval on held-out {r}")
        job("D_loro_agg_clf", ["evaluation/loro.py", "aggregate", "--name", "clf"], f"{J}/loro_clf_summary.json",
            EST["agg"], "LORO classifier: per-region table, mean ± std over folds")
    if loro_fusion:
        args = fusion_train_args(fusion_args)
        h = est_fus_train(stage_a_ref)
        for r in regs:
            n = f"loro_{fusion_tag}_{r}"
            job(f"D_{n}", ["fusion/train_flex.py", "--name", n, *args, "--splits", f"{FOLDS}/loro_{r}.json",
                           "--select-file", f"{FOLDS}/loro_{r}_select.json", "--json-dir", JT, "--weights-dir", WF],
                f"{JT}/{n}.done", h, f"LORO fusion ({' '.join(args)}), fold {r}", max_hours=6.0)
            cmd = ["evaluation/loro.py", "eval", "--kind", "fusion", "--ckpt", f"{WF}/{n}.pt", "--region", r,
                   "--name", fusion_tag]
            if loro_classifier:
                cmd += ["--clf-ckpt", f"{WC}/loro_clf_{r}.pt"]
            job(f"D_loro_eval_{fusion_tag}_{r}", cmd, f"{J}/loro_{fusion_tag}_{r}.json", EST["eval_fus"],
                f"LORO fusion eval on held-out {r} (+ downstream with that fold's classifier)")
        job(f"D_loro_agg_{fusion_tag}", ["evaluation/loro.py", "aggregate", "--name", fusion_tag],
            f"{J}/loro_{fusion_tag}_summary.json", EST["agg"], "LORO fusion: per-region table, mean ± std, stats preview")
    for family, seeds in clf_families.items():
        n_members = len([x for x in seeds.split(",") if x])
        job(f"D_unc_clf_{family}", ["evaluation/uncertainty.py", "classifier", "--name", family, "--family", family,
                                    "--seeds", seeds],
            f"{J}/uncertainty_{family}.json", EST["unc_clf"] * n_members / 3, "classifier seed-ensemble entropy/MI vs errors")
    ids = [j["id"] for j in jobs]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate Stage D job ids")
    return jobs


def plan(**kw) -> List[str]:
    """Append every Stage D job (+ D_barrier) to program/jobs.jsonl. Idempotent by id. Called by the main session."""
    added = []
    for j in jobs_spec(**kw):
        if add(j["id"], j["stage"], j["cmd"], done=j["done"], max_hours=j["max_hours"], note=j["note"]):
            added.append(j["id"])
    if add("D_barrier", "D", barrier=True, note="end of Stage D: agent writes the Stage D summary (docs/stageD_results.md)"):
        added.append("D_barrier")
    print(f"Stage D: {len(added)} jobs added")
    return added


def estimate(**kw) -> float:
    jobs = jobs_spec(**kw)
    print(f"{'job':34s} {'est h':>6s} {'max h':>6s}  done file")
    for j in jobs:
        print(f"{j['id']:34s} {j['est_hours']:6.2f} {j['max_hours']:6.1f}  {j['done']}")
    total = sum(j["est_hours"] for j in jobs)
    print(f"{len(jobs)} jobs (+ D_barrier), about {total:.1f} CPU hours if run back to back")
    return total


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage D job plan")
    ap.add_argument("step", choices=["estimate", "plan"])
    ap.add_argument("--fusion-args", default="", help="train_flex.py architecture/loss args for the LORO fusion runs")
    ap.add_argument("--from-stage-a", action="store_true", help="use Stage A's best (arch, loss) from logs/stageA/promote2.json")
    ap.add_argument("--fusion-tag", default="fus")
    ap.add_argument("--stage-a-ref", default="", help="logs/stageA/<ref>.json whose timing projects the fusion hours")
    ap.add_argument("--no-loro-fusion", action="store_true")
    a = ap.parse_args(argv)
    fargs = a.fusion_args or None
    if a.from_stage_a:
        w = stage_a_winner()
        fargs = w["args"] if w else best_stage_a_args()
        if fargs is None:
            raise SystemExit("no Stage A rung-2 results or promote2.json yet; pass --fusion-args explicitly")
        if w:
            print(f"Stage A winner {w['stem']} (selection PSNR {w['psnr']:.3f}, seeds {w['seeds']}): {' '.join(fargs)}")
    kw = dict(fusion_args=fargs, fusion_tag=a.fusion_tag, stage_a_ref=a.stage_a_ref, loro_fusion=not a.no_loro_fusion)
    (estimate if a.step == "estimate" else plan)(**kw)


if __name__ == "__main__":
    main()
