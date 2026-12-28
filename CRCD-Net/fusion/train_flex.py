"""Stage A trainer: FlexFusionNet configs under protocol P2 (selection slice only; val is never loaded here).

    python -I -u fusion/train_flex.py --name r0_d4_w32_mid_separate --depth 4 --base 32 --fusion mid \
        --sar-branch separate --iters 150 --patch 96 --eval-every 0 --no-save

Loss presets (all on the mask-and-reconstruct task; "_nomask" = uniform over all valid pixels):
    l1            hidden L1 + 0.2 visible L1 + 0.1 gradient
    l1_ssim       l1 + 0.2 (1 - SSIM)                               <- default for the architecture rungs
    l1_ssim_sam   l1_ssim + 0.1 spectral-angle term (1 - cos between predicted and true band vectors)
The JSON summary (logs/stageA/<name>.json) is rewritten after every evaluation, so a run stopped by the
6-hour job timeout still leaves its best result and timing behind.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion import metrics as M  # noqa: E402
from fusion import train_fusion as TF  # noqa: E402
from fusion.protocol import SELECTION_PATH, load_fold_splits, p2_splits  # noqa: E402
from fusion.train_unet import loss_fn as base_loss  # noqa: E402
from fusion.train_unet import make_batch  # noqa: E402
from utils.atomic_io import replace_with_retry  # noqa: E402  (OneDrive can lock result files briefly)

LOSS_PRESETS = {
    "l1": dict(w_ssim=0.0, w_sam=0.0, mask_aware=True),
    "l1_ssim": dict(w_ssim=0.2, w_sam=0.0, mask_aware=True),
    "l1_ssim_sam": dict(w_ssim=0.2, w_sam=0.1, mask_aware=True),
    "l1_nomask": dict(w_ssim=0.0, w_sam=0.0, mask_aware=False),
    "l1_ssim_nomask": dict(w_ssim=0.2, w_sam=0.0, mask_aware=False),
    "l1_ssim_sam_nomask": dict(w_ssim=0.2, w_sam=0.1, mask_aware=False),
}


def flex_loss(out, tgt, hm, vm, preset="l1_ssim"):
    p = LOSS_PRESETS[preset]
    total, parts = base_loss(out, tgt, hm, vm, w_ssim=p["w_ssim"], mask_aware=p["mask_aware"])
    if p["w_sam"] > 0:
        m = hm if p["mask_aware"] else (hm + vm).clamp(max=1.0)
        cos = (out * tgt).sum(1) / (out.norm(dim=1) * tgt.norm(dim=1) + 1e-6)
        l_sam = ((1 - cos) * m).sum() / (m.sum() + 1e-8)
        total = total + p["w_sam"] * l_sam
        parts["sam"] = float(l_sam.detach())
    return total, parts


def build_model(cfg, norm):
    from fusion.flex_model import FlexFusionNet

    return FlexFusionNet(depth=cfg["depth"], base=cfg["base"], fusion=cfg["fusion"], sar_branch=cfg["sar_branch"],
                         head=cfg.get("head", "plain"), use_sar=cfg.get("use_sar", True),
                         use_optical=cfg.get("use_optical", True), norm=norm, s2_scale=TF.S2_SCALE)


def load_checkpoint(path, device="cpu"):
    import torch

    ck = torch.load(path, map_location=device)
    model = build_model(ck["config"], ck["norm"]).to(device)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, ck


def lean_evaluate(model, store, norm, device="cpu"):
    """Model-only version of train_fusion.evaluate: identical masks (seed 1234+i, 25%), no extra baselines."""
    model.eval()
    rows = []
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        hide = TF.random_hide_mask(*valid.shape, np.random.default_rng(1234 + i), 0.25, 0.25)
        hm = hide & valid
        if hm.sum() < 100:
            continue
        p = TF._predict_scene(model, norm, s1, s2, valid, hide, device)
        rows.append(M.all_metrics(np.clip(p, 0, TF.S2_SCALE), np.clip(s2, 0, TF.S2_SCALE), hm, data_range=TF.S2_SCALE))
    return {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}


def robust_timing(it_times, eval_times, it_done: int) -> dict:
    """Review fix: medians, not wall-clock totals, so a laptop sleep inside one iteration or evaluation (seen on
    2026-11-24: one 25-iteration interval took 15 h) cannot inflate sec_per_it and make program/stage_a.py skip a
    promoted config as "over the cap". sec_per_it_mean / seconds keep the raw wall-clock numbers."""
    return {"sec_per_it": float(np.median(it_times)) if it_times else 0.0,
            "sec_per_it_mean": float(np.sum(it_times)) / max(it_done, 1),
            "eval_sec": float(np.median(eval_times)) if eval_times else None}


def main():
    import torch

    from fusion.flex_model import count_params

    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--depth", type=int, default=4)
    ap.add_argument("--base", type=int, default=32)
    ap.add_argument("--fusion", default="mid")
    ap.add_argument("--sar-branch", default="separate")
    ap.add_argument("--head", default="plain")
    ap.add_argument("--loss", default="l1_ssim", choices=list(LOSS_PRESETS))
    ap.add_argument("--iters", type=int, default=1500)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--patch", type=int, default=128)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--eval-every", type=int, default=250, help="0 = evaluate once, at the end")
    ap.add_argument("--patience", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--no-save", action="store_true", help="do not write weights (short search rungs)")
    ap.add_argument("--select-file", default=SELECTION_PATH)
    ap.add_argument("--splits", default="", help="CV fold split file (train/val only; test AOIs refused)")
    ap.add_argument("--data-dir", default=os.path.join(PROJECT_ROOT, "data"))
    ap.add_argument("--json-dir", default=os.path.join(PROJECT_ROOT, "logs", "stageA"))
    ap.add_argument("--weights-dir", default=os.path.join(PROJECT_ROOT, "fusion", "weights", "stageA"))
    ap.add_argument("--max-train-scenes", type=int, default=0, help="debug only")
    ap.add_argument("--sar-dropout", type=float, default=0.0,
                    help="post hoc: probability that a training sample's SAR is set to the train mean (0 = off, as before)")
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    sp = p2_splits(load_fold_splits(a.splits) if a.splits else TF.load_splits(), a.select_file)
    train = TF.load_store(a.data_dir, sp["train"])
    if a.max_train_scenes:
        train = dict(sorted(train.items())[: a.max_train_scenes])
    sel = TF.load_store(a.data_dir, sp["select"])
    norm = TF.compute_norm_stats(train)
    keys = sorted(train)
    cfg = {"arch": "flex", "depth": a.depth, "base": a.base, "fusion": a.fusion, "sar_branch": a.sar_branch,
           "head": a.head, "loss": a.loss, "use_sar": True, "use_optical": True, "opt_in_ch": TF.OPT_IN_CH,
           "s2_scale": TF.S2_SCALE, "iters": a.iters, "batch": a.batch, "patch": a.patch, "lr": a.lr,
           "seed": a.seed, "split": "v2", "protocol": "P2", "select_aois": sp["select"]}
    if a.sar_dropout > 0:  # recorded only when used, so earlier configs stay identical
        cfg["sar_dropout"] = a.sar_dropout
    model = build_model(cfg, norm)
    n_params = count_params(model)
    print(f"[{a.name}] params={n_params:,} train_scenes={len(train)} select_scenes={len(sel)} cfg={cfg}", flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=a.iters, pct_start=0.1)
    os.makedirs(a.json_dir, exist_ok=True)
    out_path = os.path.join(a.weights_dir, f"{a.name}.pt")
    best, bad, history, train_time = None, 0, [], 0.0
    it_times, eval_times = [], []
    t0 = time.time()

    def write_summary(final=False):
        s = {"name": a.name, "config": cfg, "params": n_params, **robust_timing(it_times, eval_times, it_done),
             "iters_done": it_done, "seconds": round(time.time() - t0), "select": best, "history": history,
             "final": final, "weights": os.path.relpath(out_path, PROJECT_ROOT) if not a.no_save else None}
        with open(os.path.join(a.json_dir, f"{a.name}.json.tmp"), "w") as f:
            json.dump(s, f, indent=1)
        replace_with_retry(os.path.join(a.json_dir, f"{a.name}.json.tmp"), os.path.join(a.json_dir, f"{a.name}.json"))
        if final:  # completion marker for program/run_jobs.py (the json itself is rewritten during training)
            open(os.path.join(a.json_dir, f"{a.name}.done"), "w").close()

    it_done = 0
    for it in range(1, a.iters + 1):
        ts = time.time()
        model.train()
        model.return_all = a.head == "refine"
        xs, xo, tg, hm, vm = make_batch(train, keys, norm, rng, a.patch, a.batch, "mix", True, a.sar_dropout)
        out = model(xs, xo)
        if a.head == "refine":  # deep supervision: final output + 0.3 x first-stage output
            loss, parts = flex_loss(out[-1], tg, hm, vm, a.loss)
            loss = loss + 0.3 * flex_loss(out[0], tg, hm, vm, a.loss)[0]
        else:
            loss, parts = flex_loss(out, tg, hm, vm, a.loss)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        model.return_all = False
        it_times.append(time.time() - ts)
        train_time += it_times[-1]
        it_done = it
        if not np.isfinite(loss.item()):
            print("non-finite loss, stopping", flush=True)
            break
        if it % 50 == 0:
            print(f"it {it:5d} loss={loss.item():.4f} hidden_l1={parts['hidden']:.4f} ({train_time / it:.2f}s/it)", flush=True)
        if (a.eval_every and it % a.eval_every == 0) or it == a.iters:
            te = time.time()
            res = lean_evaluate(model, sel, norm)
            eval_times.append(time.time() - te)
            history.append({"iter": it, **res})
            print(f"--- select @ {it}: PSNR {res['psnr']:.3f} SSIM {res['ssim']:.4f} RMSE {res['rmse']:.4f} SAM {res['sam_deg']:.2f}", flush=True)
            if best is None or res["psnr"] > best["psnr"]:
                best, bad = {"iter": it, **res}, 0
                if not a.no_save:
                    os.makedirs(a.weights_dir, exist_ok=True)
                    torch.save({"state_dict": model.state_dict(), "norm": norm, "config": cfg,
                                "meta": {"iter": it, "select": res, "seed": a.seed}}, out_path)
            else:
                bad += 1
            write_summary()
            if a.eval_every and bad >= a.patience:
                print("early stop", flush=True)
                break
    write_summary(final=True)
    print(f"done in {time.time() - t0:.0f}s, best select PSNR {best['psnr']:.3f} @ it {best['iter']}", flush=True)


if __name__ == "__main__":
    main()
