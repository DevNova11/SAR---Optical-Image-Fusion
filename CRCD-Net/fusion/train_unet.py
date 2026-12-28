"""Train the dual-encoder U-Net fusion model by mask-and-reconstruct.

Reuses the data loader, input layout, normalization and the validation
protocol of fusion/train_fusion.py, so its numbers are directly comparable with
CRCDNet and with the no-SAR Gaussian-fill baseline.

Differences from train_fusion.py:
- model: fusion.unet_model.DualEncoderUNet (larger receptive field, skip connections)
- clouds: random rectangles and smooth "blob" clouds (closer to real cloud shapes)
- loss: hidden-region L1 + visible L1 + gradient + (1 - SSIM) on the hidden region
- augmentation: rot90/flip, plus optional SAR noise and optical gain jitter
- only train/val splits can be loaded; there is no test option here on purpose

Protocols (see fusion/protocol.py):
- default (P1): checkpoint picked on val. Kept so the exploratory e02-e06 runs stay reproducible.
- --select-file (P2): train on train minus the selection slice, pick the checkpoint on the
  slice, and do NOT evaluate val here at all (val is scored once, post hoc, by fusion/eval_fusion.py).

Run from CRCD-Net/ :
    python -I -u fusion/train_unet.py --name p2_unet_full_s0 --select-file evaluation/fusion_selection.json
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

from fusion import train_fusion as TF  # noqa: E402

WEIGHTS_DIR = os.path.join(PROJECT_ROOT, "fusion", "weights", "exp")
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")


# ---------------------------------------------------------------- masks / batches
def blob_hide_mask(h, w, rng, frac_lo=0.10, frac_hi=0.40):
    """Smooth random-noise clouds thresholded to a target coverage."""
    from scipy.ndimage import gaussian_filter

    sigma = rng.uniform(4, 12)
    field = gaussian_filter(rng.standard_normal((h, w)), sigma)
    frac = rng.uniform(frac_lo, frac_hi)
    return field > np.quantile(field, 1.0 - frac)


def hide_mask(h, w, rng, kind):
    if kind == "rect" or (kind == "mix" and rng.random() < 0.5):
        return TF.random_hide_mask(h, w, rng)
    return blob_hide_mask(h, w, rng)


def make_batch(store, keys, norm, rng, patch, batch, clouds="mix", aug=True, sar_dropout=0.0):
    """sar_dropout (post hoc, 2026-12-20): with this probability a sample's SAR is set to 0 after normalisation,
    i.e. the train mean, exactly as the Stage D "sar_missing_current" stress does, so the model learns to fall back
    on the optical prior when SAR is missing. At 0 (the default) no extra random number is drawn, so every earlier
    run reproduces bit for bit."""
    import torch

    xs, xo, ts, hms, vms = [], [], [], [], []
    for _ in range(batch):
        for _try in range(10):
            s1, s2, valid = store[keys[int(rng.integers(len(keys)))]]
            h, w = valid.shape
            if h < patch or w < patch:
                continue
            y, x = int(rng.integers(0, h - patch + 1)), int(rng.integers(0, w - patch + 1))
            if valid[y : y + patch, x : x + patch].mean() >= 0.9:
                break
        sl = (slice(y, y + patch), slice(x, x + patch))
        s1p, s2p, vp = s1[sl].copy(), s2[sl].copy(), valid[sl]
        if aug:
            s2p = np.where(vp[..., None], s2p * rng.uniform(0.9, 1.1), s2p)  # illumination gain, input and target alike
        s1n, s2n = TF.normalize(s1p, s2p, vp, norm)
        if aug:
            s1n = (s1n + rng.normal(0, 0.1, s1n.shape) * vp[..., None]).astype(np.float32)
        if sar_dropout > 0 and rng.random() < sar_dropout:
            s1n = np.zeros_like(s1n)
        hide = hide_mask(patch, patch, rng, clouds)
        k, flip = int(rng.integers(4)), bool(rng.integers(2))
        arrs = [np.rot90(a, k) for a in (s1n, s2n, s2p, vp, hide)]
        if flip:
            arrs = [a[:, ::-1] for a in arrs]
        s1n, s2n, s2p, vp, hide = [np.ascontiguousarray(a) for a in arrs]
        a, b, t, hm, vm = TF.build_example(s1n, s2n, s2p, vp, hide, norm)
        xs.append(a), xo.append(b), ts.append(t), hms.append(hm), vms.append(vm)
    T = lambda v: torch.from_numpy(np.stack(v))
    return T(xs), T(xo), T(ts), T(hms).float(), T(vms).float()


# ---------------------------------------------------------------- loss
def _ssim_map(x, y, c1=0.01**2, c2=0.03**2, win=7):
    import torch.nn.functional as F

    pad = win // 2
    mu_x, mu_y = F.avg_pool2d(x, win, 1, pad), F.avg_pool2d(y, win, 1, pad)
    sxx = F.avg_pool2d(x * x, win, 1, pad) - mu_x**2
    syy = F.avg_pool2d(y * y, win, 1, pad) - mu_y**2
    sxy = F.avg_pool2d(x * y, win, 1, pad) - mu_x * mu_y
    return ((2 * mu_x * mu_y + c1) * (2 * sxy + c2)) / ((mu_x**2 + mu_y**2 + c1) * (sxx + syy + c2))


def loss_fn(out, tgt, hm, vm, w_vis=0.2, w_grad=0.1, w_ssim=0.2, mask_aware=True):
    """mask_aware=True: the hidden (cloud) region is the primary target and visible pixels are down-weighted.
    mask_aware=False (ablation): every valid pixel counts equally, i.e. the loss ignores where the cloud was."""
    if not mask_aware:
        hm, vm, w_vis = (hm + vm).clamp(max=1.0), vm * 0.0, 0.0
    l_hidden = TF._masked_l1(out, tgt, hm)
    l_vis = TF._masked_l1(out, tgt, vm) if w_vis > 0 else out.new_zeros(())
    (ox, oy), (tx, ty) = TF._grad(out), TF._grad(tgt)
    l_grad = TF._masked_l1(ox, tx, hm[..., :, 1:]) + TF._masked_l1(oy, ty, hm[..., 1:, :])
    total = l_hidden + w_vis * l_vis + w_grad * l_grad
    l_ssim = out.new_zeros(())
    if w_ssim > 0:
        smap = _ssim_map(out, tgt).mean(1)
        l_ssim = 1.0 - (smap * hm).sum() / (hm.sum() + 1e-8)
        total = total + w_ssim * l_ssim
    return total, {"hidden": float(l_hidden.detach()), "ssim": float(l_ssim.detach())}


# ---------------------------------------------------------------- checkpoint I/O
def build_model(cfg, norm):
    from fusion.unet_model import DualEncoderUNet

    return DualEncoderUNet(base=cfg["base"], depth=cfg["depth"], use_sar=cfg["use_sar"], norm=norm,
                           s2_scale=TF.S2_SCALE, use_optical=cfg.get("use_optical", True))


def load_checkpoint(path, device="cpu"):
    import torch

    ck = torch.load(path, map_location=device)
    model = build_model(ck["config"], ck["norm"]).to(device)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, ck


# ---------------------------------------------------------------- main
def main():
    import torch

    from fusion.unet_model import count_params

    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="experiment id, used for weights/log file names")
    ap.add_argument("--data-dir", default=os.path.join(PROJECT_ROOT, "data"))
    ap.add_argument("--iters", type=int, default=1500)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--patch", type=int, default=128)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--base", type=int, default=24)
    ap.add_argument("--depth", type=int, default=4)
    ap.add_argument("--no-sar", action="store_true", help="optical-only ablation (no SAR encoder at all)")
    ap.add_argument("--sar-only", action="store_true", help="SAR-only ablation (all optical input zeroed)")
    ap.add_argument("--no-mask-aware", action="store_true", help="ablation: uniform loss over all valid pixels")
    ap.add_argument("--clouds", default="mix", choices=["rect", "blob", "mix"])
    ap.add_argument("--no-aug", action="store_true")
    ap.add_argument("--w-ssim", type=float, default=0.2)
    ap.add_argument("--w-grad", type=float, default=0.1)
    ap.add_argument("--eval-every", type=int, default=250)
    ap.add_argument("--patience", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--select-file", default="", help="P2 protocol: select checkpoints on this train slice, never on val")
    ap.add_argument("--max-train-scenes", type=int, default=0, help="debug only")
    ap.add_argument("--out-dir", default="", help="debug only: write weights + json here instead of the project")
    a = ap.parse_args()
    if a.no_sar and a.sar_only:
        ap.error("--no-sar and --sar-only are mutually exclusive")
    weights_dir = a.out_dir or WEIGHTS_DIR
    log_dir = a.out_dir or LOG_DIR

    if a.threads:
        torch.set_num_threads(a.threads)
    torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    splits = TF.load_splits()  # only train and val are used below
    if a.select_file:
        from fusion.protocol import p2_splits

        sp = p2_splits(splits, a.select_file)
        train_aois, select_aois, select_name, protocol = sp["train"], sp["select"], "select", "P2"
    else:
        train_aois, select_aois, select_name, protocol = splits["train"], splits["val"], "val", "P1"
    train_store = TF.load_store(a.data_dir, train_aois)
    if a.max_train_scenes:
        train_store = dict(sorted(train_store.items())[: a.max_train_scenes])
    select_store = TF.load_store(a.data_dir, select_aois)
    norm = TF.compute_norm_stats(train_store)
    keys = sorted(train_store)

    cfg = {
        "arch": "dual_unet", "base": a.base, "depth": a.depth, "use_sar": not a.no_sar, "use_optical": not a.sar_only,
        "mask_aware": not a.no_mask_aware, "opt_in_ch": TF.OPT_IN_CH,
        "s2_scale": TF.S2_SCALE, "patch": a.patch, "batch": a.batch, "lr": a.lr, "iters": a.iters,
        "clouds": a.clouds, "aug": not a.no_aug, "w_ssim": a.w_ssim, "w_grad": a.w_grad, "split": "v2", "seed": a.seed,
        "protocol": protocol, "select_aois": select_aois if protocol == "P2" else None,
    }
    model = build_model(cfg, norm)
    print(f"[{a.name}] protocol={protocol} params={count_params(model):,} train_scenes={len(train_store)} "
          f"{select_name}_scenes={len(select_store)} cfg={cfg}")

    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=a.iters, pct_start=0.1)
    out_path = os.path.join(weights_dir, f"{a.name}.pt")
    os.makedirs(weights_dir, exist_ok=True)
    os.makedirs(log_dir, exist_ok=True)
    best, bad, t0, history = -1e9, 0, time.time(), []

    for it in range(1, a.iters + 1):
        model.train()
        xs, xo, tg, hm, vm = make_batch(train_store, keys, norm, rng, a.patch, a.batch, a.clouds, not a.no_aug)
        loss, parts = loss_fn(model(xs, xo), tg, hm, vm, w_grad=a.w_grad, w_ssim=a.w_ssim, mask_aware=not a.no_mask_aware)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        if it % 50 == 0:
            print(f"it {it:5d} loss={loss.item():.4f} hidden_l1={parts['hidden']:.4f} ({time.time() - t0:.0f}s)")
        if it % a.eval_every == 0 or it == a.iters:
            res = TF.evaluate(model, select_store, norm)
            history.append({"iter": it, **res["trained_crcdnet"]})
            print(f"--- {select_name} @ {it} ---")
            TF.print_table(res)
            score = res["trained_crcdnet"]["psnr"]
            if score > best:
                best, bad = score, 0
                torch.save({"state_dict": model.state_dict(), "norm": norm, "config": cfg,
                            "meta": {"iter": it, select_name: res, "seed": a.seed}}, out_path)
                print(f"saved best ({select_name} PSNR {score:.3f}) -> {out_path}")
            else:
                bad += 1
                if bad >= a.patience:
                    print("early stop")
                    break

    ck = torch.load(out_path, map_location="cpu")
    summary = {"name": a.name, "config": cfg, "params": count_params(model), "best_iter": ck["meta"]["iter"],
               "seconds": round(time.time() - t0), select_name: ck["meta"][select_name], "history": history}
    with open(os.path.join(log_dir, f"{a.name}.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(f"done in {summary['seconds']}s, best {select_name} PSNR {best:.3f} @ it {summary['best_iter']}")
    print("RESULT " + json.dumps({"name": a.name, select_name: ck["meta"][select_name]}))


if __name__ == "__main__":
    main()
