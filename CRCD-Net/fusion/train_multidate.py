"""Train the network that corrects the multi-date fill (fusion/multidate_net.py). Protocol P2: trained on the training
sites without the selection slice, the best step picked on that slice, val never opened here.

    python -I -u fusion/train_multidate.py --name t1_b32d4_s0

Every example draws a cloud on a whole training scene, fits the regression fill to what is left visible, and asks the
network for the rest. The scene's other dates are all shown in 6 of 10 examples and a random subset in the others, so
the network also works where only one other date exists. In 1 of 10 the radar image of the day is missing.
Worker processes make the examples; with the same seed and the same number of workers a run repeats exactly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time

import numpy as np
from torch.utils.data import DataLoader, IterableDataset, get_worker_info

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion import multidate as MD  # noqa: E402
from fusion import train_fusion as TF  # noqa: E402
from utils.atomic_io import replace_with_retry  # noqa: E402

LAYERS = ("raw1", "raw2", "s2", "s2_low", "s1", "s1_low")


# ---------------------------------------------------------------- data
def write_cache(store, folder: str) -> dict:
    """One .npy per scene and layer, so that worker processes (and runs side by side) share one copy through the file
    cache. The file names carry a hash of the scene and the blur widths: what is already there is right and is kept."""
    os.makedirs(folder, exist_ok=True)
    index = {}
    for key in sorted(store):
        s1, s2, valid = store[key]
        h = hashlib.blake2b(repr((MD.SAR_SMOOTH, MD.OPT_LOW, MD.SAR_LOW)).encode(), digest_size=6)
        for a in (s1, s2, valid):
            h.update(np.ascontiguousarray(a).tobytes())
        stem = index[key] = f"{key[0]}_{key[1]}_{h.hexdigest()}"
        if all(os.path.exists(os.path.join(folder, f"{stem}_{k}.npy")) for k in LAYERS + ("valid",)):
            continue
        for name, a in {**MD.date_layers(s1, s2, valid), "raw1": s1, "raw2": s2}.items():
            path = os.path.join(folder, f"{stem}_{name}.npy")
            with open(f"{path}.{os.getpid()}", "wb") as f:
                np.save(f, a if name == "valid" else a.astype(np.float32))
            replace_with_retry(f"{path}.{os.getpid()}", path)
    return index


def cloud_mask(h: int, w: int, rng: np.random.Generator) -> np.ndarray:
    """True = hidden. Half the study's rectangles, half smooth blobs of a random size; 10 to 70 % of the scene."""
    frac = rng.uniform(0.10, 0.70)
    if rng.random() < 0.5:
        return TF.random_hide_mask(h, w, rng, frac, frac)
    b = 4  # drawn at a quarter of the size and enlarged: the blobs are smooth anyway
    from scipy.ndimage import gaussian_filter, zoom

    f = gaussian_filter(rng.standard_normal((h // b + 2, w // b + 2)), rng.uniform(1.5, 10))
    f = zoom(f, b, order=1)[:h, :w]
    return f > np.quantile(f, 1 - frac)


class Examples:
    """Endless stream of training batches for one worker process."""

    def __init__(self, folder, index, norm, patch, batch, crops, seed, sar_dropout):
        self.folder, self.index, self.norm = folder, index, norm
        self.patch, self.batch, self.crops, self.seed, self.sar_dropout = patch, batch, crops, seed, sar_dropout
        self.keys = sorted(k for k in index if self.dates(k))

    def dates(self, key):
        """The other dates that share no photos with this one, nearest first."""
        return MD.other_dates([d for a, d in self.index if a == key[0]], key[1], min_gap=MD.SHARED_DAYS)

    def _load(self, key):
        stem = self.index[key]
        read = lambda name: np.load(os.path.join(self.folder, f"{stem}_{name}.npy"), mmap_mode="r")  # noqa: E731
        return {**{k: read(k) for k in LAYERS}, "valid": np.asarray(read("valid"))}

    def scene(self, rng):
        from fusion.multidate_net import S2_SCALE, net_input

        key = self.keys[int(rng.integers(len(self.keys)))]
        dates = self.dates(key)
        if rng.random() >= 0.6:  # a random subset, still nearest first
            keep = rng.permutation(len(dates))[: int(rng.integers(1, len(dates) + 1))]
            dates = [d for i, d in enumerate(dates) if i in keep]
        now, refs = self._load(key), [self._load((key[0], d)) for d in dates]
        valid, s2 = now["valid"], np.asarray(now["raw2"])
        h, w = valid.shape
        hide = cloud_mask(h, w, rng)
        visible = ~hide & valid
        no_sar = rng.random() < self.sar_dropout
        prior, _ = MD.regression_fill(s2, visible, now, refs, use_sar=not no_sar)
        out, p = [], self.patch
        for _ in range(self.crops * 6):
            y, x = int(rng.integers(0, max(h - p, 0) + 1)), int(rng.integers(0, max(w - p, 0) + 1))
            sl = (slice(y, y + p), slice(x, x + p))
            hm = hide[sl] & valid[sl]
            if hm.shape != (p, p) or valid[sl].mean() < 0.9 or not 0.05 <= hm.mean() <= 0.95:
                continue
            s1c = np.asarray(now["raw1"][sl])
            if no_sar:
                s1c = np.broadcast_to(np.float32(self.norm["s1_mean"]), s1c.shape)
            r = [{"s2": np.asarray(q["s2"][sl]), "valid": q["valid"][sl]} for q in refs]
            a = net_input(s1c, s2[sl], valid[sl], visible[sl], prior[sl], r, [np.asarray(q["raw1"][sl]) for q in refs], self.norm)
            t = np.clip(s2[sl] / S2_SCALE, 0, 1).astype(np.float32)
            k, flip = int(rng.integers(4)), bool(rng.integers(2))
            arrs = [np.rot90(z, k) for z in (a, prior[sl] / S2_SCALE, t, hm, visible[sl])]
            arrs = [z[:, ::-1] if flip else z for z in arrs]
            out.append([np.ascontiguousarray(z.transpose(2, 0, 1) if z.ndim == 3 else z, np.float32) for z in arrs])
            if len(out) == self.crops:
                break
        return out

    def __call__(self, worker: int):
        import torch
        from threadpoolctl import threadpool_limits

        rng = np.random.default_rng([self.seed, worker])
        with threadpool_limits(1):
            while True:
                rows = []
                while len(rows) < self.batch:
                    rows += self.scene(rng)
                yield [torch.from_numpy(np.stack(c)) for c in zip(*rows[: self.batch])]


class Stream(IterableDataset):
    """At module level because Windows starts worker processes fresh and has to find the class again."""

    def __init__(self, ex: Examples):
        self.ex = ex

    def __iter__(self):
        info = get_worker_info()
        return self.ex(info.id if info else 0)


# ---------------------------------------------------------------- selection slice
def selection_set(store, norm):
    """Scene inputs under fixed clouds (25 %, the study's own masks, and 60 %): only the network runs at each check."""
    from fusion.multidate_net import S2_SCALE, net_input

    rows, keys = [], sorted(store)
    lay = {k: MD.date_layers(*store[k]) for k in keys}
    for i, key in enumerate(keys):
        dates = MD.other_dates([d for a, d in keys if a == key[0]], key[1], min_gap=MD.SHARED_DAYS)
        if not dates:
            continue
        s1, s2, valid = store[key]
        refs = [lay[(key[0], d)] for d in dates]
        for level, seed, f in (("25", 1234 + i, 0.25), ("60", 53_000 + i, 0.60)):
            hide = TF.random_hide_mask(*valid.shape, np.random.default_rng(seed), f, f)
            visible = ~hide & valid
            prior, _ = MD.regression_fill(s2, visible, lay[key], refs)
            x = net_input(s1, s2, valid, visible, prior, refs, [store[(key[0], d)][0] for d in dates], norm)
            rows.append({"key": key, "level": level, "x": x.transpose(2, 0, 1), "prior": (prior / S2_SCALE).astype(np.float32).transpose(2, 0, 1),
                         "tgt": np.clip(s2 / S2_SCALE, 0, 1).astype(np.float32).transpose(2, 0, 1), "hm": hide & valid})
    return rows


def score(rows, model=None):
    """Mean PSNR over scenes on the hidden pixels, per level; without a model: of the regression fill itself."""
    import torch

    out = {}
    for r in rows:
        y = r["prior"]
        if model is not None:
            with torch.no_grad():
                y = model(torch.from_numpy(r["x"])[None], torch.from_numpy(r["prior"])[None])[0].numpy()
        e = ((np.clip(y, 0, 1) - r["tgt"]) ** 2).mean(0)[r["hm"]].mean()
        out.setdefault(r["level"], []).append(-10 * np.log10(e))
    res = {f"psnr_{k}": float(np.mean(v)) for k, v in out.items()}
    return {**res, "psnr": float(np.mean(list(res.values())))}


# ---------------------------------------------------------------- training
def main(argv=None):
    import torch

    from fusion.multidate_net import IN_CH, MultiDateNet
    from fusion.protocol import SELECTION_PATH, load_fold_splits, p2_splits
    from fusion.train_flex import LOSS_PRESETS, flex_loss

    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--base", type=int, default=32)
    ap.add_argument("--depth", type=int, default=4)
    ap.add_argument("--iters", type=int, default=4000)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--patch", type=int, default=160)
    ap.add_argument("--crops", type=int, default=2, help="patches cut from each cloudy scene")
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--loss", default="l1_ssim", choices=list(LOSS_PRESETS))
    ap.add_argument("--mse", type=float, default=0.0, help="weight of an extra squared-error term on the hidden pixels")
    ap.add_argument("--ema", type=float, default=0.998, help="running mean of the weights, which is what is scored and saved")
    ap.add_argument("--sar-dropout", type=float, default=0.1)
    ap.add_argument("--eval-every", type=int, default=250)
    ap.add_argument("--patience", type=int, default=8)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--threads", type=int, default=12)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--splits", default="", help="fold file for cross-validation (test sites refused)")
    ap.add_argument("--select-file", default=SELECTION_PATH)
    ap.add_argument("--cache-dir", default="", help="keep the prepared layers here; runs side by side can share it")
    ap.add_argument("--data-dir", default=os.path.join(PROJECT_ROOT, "data"))
    ap.add_argument("--json-dir", default=os.path.join(PROJECT_ROOT, "logs", "multidate"))
    ap.add_argument("--weights-dir", default=os.path.join(PROJECT_ROOT, "fusion", "weights", "multidate"))
    a = ap.parse_args(argv)

    torch.manual_seed(a.seed)
    torch.set_num_threads(a.threads)
    sp = p2_splits(load_fold_splits(a.splits) if a.splits else TF.load_splits(), a.select_file)
    train, sel = TF.load_store(a.data_dir, sp["train"]), TF.load_store(a.data_dir, sp["select"])
    norm = TF.compute_norm_stats(train)
    cfg = {"arch": "multidate", "base": a.base, "depth": a.depth, "in_ch": IN_CH, "loss": a.loss, "mse": a.mse, "ema": a.ema,
           "iters": a.iters, "batch": a.batch, "patch": a.patch, "crops": a.crops, "lr": a.lr, "sar_dropout": a.sar_dropout,
           "seed": a.seed, "workers": a.workers, "split": os.path.basename(a.splits) or "v2", "protocol": "P2", "select_aois": sp["select"]}
    model = MultiDateNet(a.base, a.depth, IN_CH, norm)
    mean = MultiDateNet(a.base, a.depth, IN_CH, norm)
    mean.load_state_dict(model.state_dict())
    mean.eval()
    n_params = sum(p.numel() for p in model.parameters())
    rows = selection_set(sel, norm)
    start = score(rows)
    print(f"[{a.name}] params={n_params:,} train scenes={len(train)} selection scenes={len(rows) // 2}; "
          f"regression fill {start} cfg={cfg}", flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=a.iters, pct_start=0.1)
    os.makedirs(a.json_dir, exist_ok=True)
    os.makedirs(a.weights_dir, exist_ok=True)
    out_pt, out_js = os.path.join(a.weights_dir, f"{a.name}.pt"), os.path.join(a.json_dir, f"{a.name}.json")
    best, bad, history, t0, steps = None, 0, [{"iter": 0, **start}], time.time(), []
    folder = a.cache_dir or tempfile.mkdtemp(prefix="crcd_multidate_")

    def save_json(final):
        s = {"name": a.name, "config": cfg, "params": n_params, "sec_per_it": float(np.median(steps)) if steps else None,
             "seconds": round(time.time() - t0), "regression_fill": start, "select": best, "history": history, "final": final,
             "weights": os.path.relpath(out_pt, PROJECT_ROOT).replace(os.sep, "/")}
        with open(out_js + ".tmp", "w", encoding="utf-8") as f:
            json.dump(s, f, indent=1)
        replace_with_retry(out_js + ".tmp", out_js)

    try:
        ex = Examples(folder, write_cache(train, folder), norm, a.patch, a.batch, a.crops, a.seed, a.sar_dropout)
        del train, sel
        stream = iter(DataLoader(Stream(ex), batch_size=None, num_workers=a.workers, prefetch_factor=3)) if a.workers else ex(0)
        for it in range(1, a.iters + 1):
            ts = time.time()
            x, p, t, hm, vm = next(stream)
            model.train()
            y = model(x, p)
            loss, parts = flex_loss(y, t, hm, vm, a.loss)
            if a.mse:
                loss = loss + a.mse * (((y - t) ** 2).mean(1) * hm).sum() / (hm.sum() + 1e-8)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            with torch.no_grad():
                d = min(a.ema, (1 + it) / (10 + it))
                for q, r in zip(mean.parameters(), model.parameters()):
                    q.lerp_(r, 1 - d)
            steps.append(time.time() - ts)
            if not np.isfinite(loss.item()):
                raise SystemExit("the loss is not finite")
            if it % 50 == 0:
                print(f"it {it:5d} loss={loss.item():.4f} hidden={parts['hidden']:.4f} ({np.median(steps):.2f} s/it)", flush=True)
            if it % a.eval_every == 0 or it == a.iters:
                res = score(rows, mean)
                history.append({"iter": it, **res})
                gain = {k: round(res[k] - start[k], 3) for k in res}
                print(f"--- select @ {it}: {res} gain over the regression {gain}", flush=True)
                if best is None or res["psnr"] > best["psnr"]:
                    best, bad = {"iter": it, **res}, 0
                    torch.save({"state_dict": mean.state_dict(), "norm": norm, "config": cfg,
                                "meta": {"iter": it, "select": res, "regression_fill": start, "seed": a.seed}}, out_pt + ".tmp")
                    replace_with_retry(out_pt + ".tmp", out_pt)
                else:
                    bad += 1
                save_json(False)
                if bad >= a.patience:
                    print("no better step for a while, stopping", flush=True)
                    break
        save_json(True)
        print(f"done in {time.time() - t0:.0f} s, best {best}", flush=True)
    finally:
        stream = None  # lets the workers go before their files do
        if not a.cache_dir:
            shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    main()
