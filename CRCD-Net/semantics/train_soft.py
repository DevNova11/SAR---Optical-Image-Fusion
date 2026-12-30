"""The land-cover classifier's second recipe: learn Dynamic World's probabilities, average the weights, pick nothing.

    python -I -u semantics/train_soft.py --name x1_gulf_s0 --region gulf     # leave one region out, to develop the recipe
    python -I -u semantics/train_soft.py --name x1_s0 --seed 0               # all 25 training sites

The study's recipe (semantics/train_classifier.py, pinned by the frozen protocol) learns Dynamic World's most likely class
where it is sure, and keeps the checkpoint that scores best on four sites it sets aside. This one trains the same small U-Net,
so its files load wherever the old ones do, and changes what surrounds it. Each step has its own switch:

    --targets soft   the probabilities of the five classes, on every pixel that has any; "hard" is the study's answer
    --sharpen 2      soft answers raised to this power and shared out again: the likeliest class counts for more
    --ema 0.998      a running average of the weights is what is kept, at the last iteration: no checkpoint is picked, so
                     no site has to be set aside and all training sites are trained on
    --jitter 1       brightness, haze and radar level of each patch vary at random, as they do between dates and regions
    --dice 0.5       adds the overlap of each class to the loss, which is what mIoU counts
    --pairs 1        every batch shows the same ground on two dates, half of the places where Dynamic World's class changed
                     between them, and adds this much of a second question: do the two answers differ exactly there?
    --more           learns from the sites drawn by lot as well (data_tools/more_sites.py), but not from their fresh ones

WEAK SUPERVISION as before: Dynamic World is a pretrained model, not ground truth. Only sites of the training split, and with
--more those drawn to learn from, are ever read here; the validation and the test sites cannot be named.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import Dict, List, Tuple

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion.train_fusion import compute_norm_stats, load_splits, load_store, normalize, random_hide_mask  # noqa: E402
from semantics.dw_labels import DEFAULT_MIN_PROB, IGNORE_INDEX, NUM_CLASSES, load_dw_probs, merge_probs  # noqa: E402
from semantics.train_classifier import IN_CH, ClassBalancedSampler, build_model, make_inputs  # noqa: E402

DATA = os.path.join(PROJECT_ROOT, "data")
WEIGHTS = os.path.join(PROJECT_ROOT, "semantics", "weights", "soft")
LOGS = os.path.join(PROJECT_ROOT, "logs", "soft")
HAZE = np.array([1.0, 0.85, 0.7, 0.35], np.float32)  # blue, green, red, near infrared


# ---------------------------------------------------------------- data
def region_map(region: str) -> Dict[str, str]:
    from evaluation.change_story_eval import regions

    of = regions()
    if region not in set(of.values()):
        raise SystemExit(f"no region called {region!r}: {sorted(set(of.values()))}")
    return of


def sites_for(region: str = "") -> List[str]:
    """The training split's sites, without those of one region."""
    train = sorted(load_splits()["train"])
    if not region:
        return train
    of = region_map(region)
    return [s for s in train if of[s] != region]


def more_for(region: str = "") -> List[str]:
    """The sites drawn to learn from, without those near a site of the region that is left out."""
    from data_tools import more_sites as MS

    if not region:
        return MS.names("learn")
    with open(os.path.join(PROJECT_ROOT, "evaluation", "folds", "aoi_meta.json"), encoding="utf-8") as f:
        at = json.load(f)["aois"]
    return MS.names("learn", without=[(at[s]["lat"], at[s]["lon"]) for s, r in region_map(region).items() if r == region])


def answers(aoi: str, date: str, seen: np.ndarray, data_dir: str = DATA):
    """(most likely class or 255, five probabilities or zeros) of Dynamic World at a date; None if it was not exported."""
    p = load_dw_probs(aoi, date, data_dir)
    if p is None or p.shape[:2] != seen.shape:
        return None
    m = merge_probs(np.nan_to_num(p))
    total = m.sum(-1)
    known = seen & (total >= 0.5)
    soft = np.where(known[..., None], m / np.maximum(total, 1e-6)[..., None], 0).astype(np.float32)
    hard = np.where(known & (m.max(-1) >= DEFAULT_MIN_PROB), m.argmax(-1), IGNORE_INDEX).astype(np.uint8)
    return hard, soft


def load_scenes(aois: List[str], data_dir: str = DATA, shares: bool = True) -> Dict[Tuple[str, str], Tuple]:
    """{(site, date): (s1, s2, seen, hard, soft)}; the empty frame of an export is not ground. Without `shares` the five
    probabilities are zeros that take no memory: they are half of a scene, and hard targets do not use them."""
    from utils.frame import empty_frame

    out = {}
    for key, (s1, s2, valid) in load_store(data_dir, aois).items():
        seen = valid & ~empty_frame(s1, s2, valid)
        got = answers(*key, seen, data_dir)
        if got is None or not (got[0] != IGNORE_INDEX).any():
            print(f"left out {key}: no Dynamic World labels")
            continue
        out[key] = (s1, s2, seen, got[0], got[1] if shares else np.broadcast_to(np.float32(0), got[1].shape))
    return out


def norm_stats(store) -> Dict[str, List[float]]:
    """Mean and standard deviation of every band over the visible ground, added up in double precision, scene by scene. The
    study's compute_norm_stats adds all pixels up in single precision. On its 15 million that is off by up to 0.07 standard
    deviations, on the 42 million of --more by a whole one, because a sum that large no longer notices one more pixel."""
    n, total, squares = 0, 0.0, 0.0
    for s1, s2, seen, *_ in store.values():
        x = np.concatenate([s1[seen], s2[seen]], -1).astype(np.float64)
        n, total, squares = n + len(x), total + x.sum(0), squares + (x * x).sum(0)
    mean = total / n
    std = np.sqrt(np.maximum(squares / n - mean * mean, 0)) + 1e-6
    return {"s1_mean": mean[:2].tolist(), "s1_std": std[:2].tolist(), "s2_mean": mean[2:].tolist(), "s2_std": std[2:].tolist()}


def jittered(s1: np.ndarray, s2: np.ndarray, rng: np.random.Generator, strength: float):
    """Another day's light, haze and radar level over the same ground."""
    if strength <= 0:
        return s1, s2
    s2 = s2 * np.exp(rng.normal(0, 0.10 * strength) + rng.normal(0, 0.04 * strength, 4)).astype(np.float32)
    if rng.random() < 0.3:
        s2 = s2 + np.float32(rng.uniform(0, 0.04 * strength)) * HAZE
    s1 = s1 + (rng.normal(0, 1.0 * strength) + rng.normal(0, 0.5 * strength, 2)).astype(np.float32)
    if rng.random() < 0.5:
        s1 = s1 + rng.normal(0, 0.8 * strength, s1.shape).astype(np.float32)
    return s1, np.clip(s2, 0, 1)


def cut(scene, y: int, x: int, patch: int, norm, rng, p_cloud: float, jitter: float, turn=None):
    """(input, soft answers, hard answers, what was shown) of one patch of a scene, turned and mirrored at random or as
    `turn` says, half of the time under a drawn cloud."""
    s1, s2, seen, hard, soft = (a[y : y + patch, x : x + patch] for a in scene)
    s1, s2 = jittered(s1, s2, rng, jitter)
    vis = seen & ~random_hide_mask(patch, patch, rng, 0.2, 0.7) if rng.random() < p_cloud else seen
    s1n, s2n = normalize(s1, s2, seen, norm)
    k, flip = turn or (int(rng.integers(4)), bool(rng.integers(2)))
    arrs = [np.rot90(a, k) for a in (s1n, s2n, vis, hard, soft)]
    s1n, s2n, vis, hard, soft = [np.ascontiguousarray(a[:, ::-1] if flip else a) for a in arrs]
    return make_inputs(s1n, s2n, vis), np.moveaxis(soft, -1, 0), hard.astype(np.int64), vis


def make_batch(store, sampler, norm, rng, patch: int, batch: int, p_cloud: float, jitter: float):
    """(inputs, soft answers, hard answers) of `batch` patches, class-balanced, half of them with drawn clouds."""
    import torch

    got = [cut(store[key], y, x, patch, norm, rng, p_cloud, jitter)[:3] for key, y, x in (sampler.draw(rng, store, patch) for _ in range(batch))]
    return tuple(torch.from_numpy(np.stack(a)) for a in zip(*got))


class ChangeSampler:
    """Two dates of a site and a place where Dynamic World's class differs between them. Every site where something changed
    is drawn equally often, whatever the size of its change; pairs with fewer than `least` changed pixels are taken for
    noise, as in the scoring (evaluation/change_story_eval.py)."""

    def __init__(self, store, patch: int, per_pair: int = 400, seed: int = 0, least: int = 200):
        rng = np.random.default_rng(seed)
        self.dates: Dict[str, List[Tuple[str, str]]] = {}
        for key in sorted(k for k in store if min(store[k][2].shape) >= patch):
            self.dates.setdefault(key[0], []).append(key)
        self.at: Dict[str, List] = {}
        for aoi, keys in self.dates.items():
            for i, a in enumerate(keys):
                for b in keys[i + 1 :]:
                    ha, hb = store[a][3], store[b][3]
                    ys, xs = np.nonzero((ha != IGNORE_INDEX) & (hb != IGNORE_INDEX) & (ha != hb))
                    pick = rng.choice(len(ys), min(per_pair, len(ys)), replace=False) if len(ys) >= max(least, 1) else []
                    self.at.setdefault(aoi, []).extend((a, b, int(ys[p]), int(xs[p])) for p in pick)
        self.sites = sorted(s for s, v in self.at.items() if v)

    def draw(self, rng, store, patch: int):
        """(one date, another date, first row, first column), or None where nothing ever changed"""
        if not self.sites:
            return None
        spots = self.at[self.sites[int(rng.integers(len(self.sites)))]]
        a, b, py, px = spots[int(rng.integers(len(spots)))]
        h, w = store[a][2].shape
        j = patch // 4
        y, x = (int(np.clip(p - patch // 2 + int(rng.integers(-j, j + 1)), 0, n - patch)) for p, n in ((py, h), (px, w)))
        return (a, b, y, x) if rng.random() < 0.5 else (b, a, y, x)

    def partner(self, key, rng):
        """Another date of the same site; the same date where there is no other."""
        rest = [k for k in self.dates.get(key[0], ()) if k != key]
        return rest[int(rng.integers(len(rest)))] if rest else key


def make_pairs(store, sampler, changes: ChangeSampler, norm, rng, patch: int, batch: int, p_cloud: float, jitter: float):
    """(inputs, soft answers, hard answers, what was shown) of `batch` patches: the second half shows the ground of the
    first half on another date, turned the same way. Every other place is one where the class changed."""
    import torch

    one, other = [], []
    for i in range(batch // 2):
        got = changes.draw(rng, store, patch) if i % 2 else None
        if got is None:
            a, y, x = sampler.draw(rng, store, patch)
            got = (a, changes.partner(a, rng), y, x)
        a, b, y, x = got
        turn = (int(rng.integers(4)), bool(rng.integers(2)))
        one.append(cut(store[a], y, x, patch, norm, rng, p_cloud, jitter, turn))
        other.append(cut(store[b], y, x, patch, norm, rng, p_cloud, jitter, turn))
    return tuple(torch.from_numpy(np.stack(a)) for a in zip(*one, *other))


# ---------------------------------------------------------------- learning
def loss_of(logits, soft, hard, targets: str, dice: float, sharpen: float = 1.0):
    import torch
    import torch.nn.functional as F

    if targets == "soft":
        known = soft.sum(1) > 0
        if sharpen != 1:
            soft = soft**sharpen
            soft = soft / soft.sum(1, keepdim=True).clamp(min=1e-12)
        ce = -(soft * F.log_softmax(logits, 1)).sum(1)
        loss = ce[known].sum() / known.sum().clamp(min=1)
    else:
        loss = F.cross_entropy(logits, hard, ignore_index=IGNORE_INDEX)
    if dice > 0:  # soft overlap of each class that occurs in the batch, on the pixels Dynamic World is sure of
        sure = hard != IGNORE_INDEX
        p = logits.softmax(1).permute(0, 2, 3, 1)[sure]
        t = F.one_hot(hard[sure], NUM_CLASSES).to(p.dtype)
        both, there = (p * t).sum(0), t.sum(0)
        overlap = (2 * both + 1) / (p.sum(0) + there + 1)
        if (there > 0).any():
            loss = loss + dice * (1 - overlap[there > 0].mean())
    return loss


def pair_loss(logits, hard, shown):
    """Do two readings of the same ground differ where Dynamic World's classes do? The probability of a change is that of
    drawing two different classes from the two answers. Only ground that was shown, and that has a sure class, on both dates."""
    import torch

    n = len(logits) // 2
    same = torch.logsumexp(logits[:n].log_softmax(1) + logits[n:].log_softmax(1), 1).clamp(max=-1e-6)  # log probability of one class
    use = (hard[:n] != IGNORE_INDEX) & (hard[n:] != IGNORE_INDEX) & shown[:n] & shown[n:]
    changed = hard[:n] != hard[n:]
    loss = -torch.where(changed, torch.log(-torch.expm1(same)), same)
    return loss[use].sum() / use.sum().clamp(min=1)


class Average:
    """The running average of a network's weights and of its batch statistics."""

    def __init__(self, model, decay: float):
        self.decay, self.n = decay, 0
        self.state = {k: v.detach().clone() for k, v in model.state_dict().items()}

    def update(self, model) -> None:
        import torch

        self.n += 1
        d = min(self.decay, (1 + self.n) / (10 + self.n)) if self.decay > 0 else 0.0
        with torch.no_grad():
            for k, v in model.state_dict().items():
                if v.dtype.is_floating_point:
                    self.state[k].mul_(d).add_(v, alpha=1 - d)
                else:
                    self.state[k].copy_(v)


def rate(it: int, iters: int, warm: int = 200) -> float:
    """The learning rate's share at iteration `it`: up in `warm` steps, then down along a cosine to zero."""
    if it < warm:
        return (it + 1) / warm
    return 0.5 * (1 + float(np.cos(np.pi * (it - warm) / max(iters - warm, 1))))


def train(store, a) -> Dict:
    import torch

    torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    norm = norm_stats(store) if a.more else compute_norm_stats({k: v[:3] for k, v in store.items()})
    sampler = ClassBalancedSampler(store, sorted(store), a.patch, per_scene=a.per_scene, seed=a.seed)
    changes = ChangeSampler(store, a.patch, per_pair=a.per_scene, seed=a.seed) if a.pairs > 0 else None
    model = build_model(a.base, IN_CH).to(memory_format=torch.channels_last)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=a.decay)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: rate(i, a.iters, min(200, a.iters // 10 + 1)))
    kept, history, apart, t0 = Average(model, a.ema), [], [], time.time()
    model.train()
    for it in range(1, a.iters + 1):
        if changes:
            x, soft, hard, shown = make_pairs(store, sampler, changes, norm, rng, a.patch, a.batch, a.p_cloud, a.jitter)
        else:
            x, soft, hard = make_batch(store, sampler, norm, rng, a.patch, a.batch, a.p_cloud, a.jitter)
        logits = model(x.to(memory_format=torch.channels_last))
        loss = loss_of(logits, soft, hard, a.targets, a.dice, a.sharpen)
        if changes:
            second = pair_loss(logits, hard, shown)
            apart.append(float(second.item()))
            loss = loss + a.pairs * second
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        sched.step()
        kept.update(model)
        history.append(float(loss.item()))
        if it % 250 == 0 or it == a.iters:
            print(f"it {it:5d} loss {np.mean(history[-250:]):.4f}" + (f" of which pairs {np.mean(apart[-250:]):.4f}" if apart else "") + f" ({time.time() - t0:.0f} s)", flush=True)
    by_250 = lambda v: [round(float(np.mean(v[i : i + 250])), 4) for i in range(0, len(v), 250)]  # noqa: E731
    return {"state_dict": kept.state, "norm": norm, "seconds": round(time.time() - t0), "loss": by_250(history), "loss_pairs": by_250(apart)}


def main(argv=None):
    import torch

    from utils.atomic_io import replace_with_retry

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, help="weights go to semantics/weights/soft/<name>.pt, the log to logs/soft/<name>.json")
    ap.add_argument("--region", default="", help="leave this region's sites out (evaluation/folds)")
    ap.add_argument("--targets", choices=["soft", "hard"], default="soft")
    ap.add_argument("--sharpen", type=float, default=1.0)
    ap.add_argument("--ema", type=float, default=0.998, help="0: the last weights as they are")
    ap.add_argument("--jitter", type=float, default=1.0)
    ap.add_argument("--dice", type=float, default=0.0)
    ap.add_argument("--pairs", type=float, default=0.0, help="weight of the question whether two dates differ where they should; 0: single dates")
    ap.add_argument("--more", action="store_true", help="also learn from the sites of evaluation/more_sites.json")
    ap.add_argument("--iters", type=int, default=6000)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--patch", type=int, default=96)
    ap.add_argument("--base", type=int, default=24)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--decay", type=float, default=1e-4)
    ap.add_argument("--p-cloud", type=float, default=0.5)
    ap.add_argument("--per-scene", type=int, default=400, help="pixels of a class a scene offers as patch centres")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--polite", action="store_true", help="let everything else on this computer go first")
    a = ap.parse_args(argv)
    if a.pairs > 0 and a.batch % 2:
        ap.error("--pairs needs an even --batch")
    torch.set_num_threads(a.threads)
    if a.polite:
        import psutil

        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS if os.name == "nt" else 5)
    aois = sites_for(a.region)
    store = load_scenes(aois, shares=a.targets == "soft")
    if a.more:
        from data_tools.more_sites import OUT as MORE

        more = more_for(a.region)
        store.update(load_scenes(more, MORE, shares=a.targets == "soft"))
        aois = aois + more
    print(f"{a.name}: {len(store)} scenes of {len(aois)} training sites, without {a.region or 'none'}; {vars(a)}", flush=True)
    got = train(store, a)
    cfg = {"recipe": "soft", "base": a.base, "in_ch": IN_CH, "use_sar": True, "temporal": False, "stack_dates": 0, "min_prob": DEFAULT_MIN_PROB,
           "patch": a.patch, "batch": a.batch, "iters": a.iters, "lr": a.lr, "weight_decay": a.decay, "targets": a.targets, "sharpen": a.sharpen, "ema": a.ema,
           "jitter": a.jitter, "dice": a.dice, "pairs": a.pairs, "p_cloud": a.p_cloud, "sampling": "balanced", "per_scene": a.per_scene, "seed": a.seed,
           "left_out": a.region, "more": a.more, "sites": aois, "protocol": "training sites only, no checkpoint picked"}
    os.makedirs(WEIGHTS, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    path = os.path.join(WEIGHTS, a.name + ".pt")
    torch.save({"state_dict": got["state_dict"], "norm": got["norm"], "config": cfg, "meta": {"iter": a.iters, "seed": a.seed}}, path + ".tmp")
    replace_with_retry(path + ".tmp", path)
    with open(os.path.join(LOGS, a.name + ".json"), "w", encoding="utf-8") as f:
        json.dump({"name": a.name, "config": cfg, "seconds": got["seconds"], "loss": got["loss"], "loss_pairs": got["loss_pairs"]}, f, indent=1)
    print(f"done in {got['seconds']} s -> {os.path.relpath(path, PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
