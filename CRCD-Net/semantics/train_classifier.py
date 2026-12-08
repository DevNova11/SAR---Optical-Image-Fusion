"""Train the 5-class land-cover classifier on Dynamic World weak labels.

WEAK SUPERVISION: labels are Dynamic World's (a pretrained model), merged to our
5 classes in semantics/dw_labels.py. The model can at best match DW plus add SAR
robustness; report it that way, never as accuracy vs ground truth.

Input  (B, 7, H, W): S1 [VV,VH] z-scored, S2 [B2,B3,B4,B8] z-scored, optical-validity channel.
        Fixed train-set statistics (saved in the checkpoint), invalid/hidden pixels -> 0.
Target (B, H, W) int64 in 0..4, 255 = ignore (low-confidence DW, nodata).
Augmentation: flips/rot90, plus random optical "cloud" masking on ~half the patches so the
model must learn a SAR fallback (the claim we want to test: SAR+optical beats optical-only under cloud).

Run from CRCD-Net/ :
    python -m semantics.train_classifier --iters 3000
    python -m semantics.train_classifier --eval-only --split test --phase5-confirmed   # test split ONCE, Phase 5 only

Stage B options (all opt-in; the defaults reproduce the original recipe exactly):
    --sampling balanced     class-balanced patch sampling (pick a class uniformly, centre a patch on one of its pixels)
    --stack-dates K         stacked-date temporal model: + the K nearest other dates of the AOI (7 channels each)
    --init CKPT --fill F    fine-tune CKPT on fill outputs: hidden optical replaced by F ('gaussian' or a fusion
                            checkpoint) and then treated as observed, exactly as the land-cover benchmark feeds fills
    --select-metric M       checkpoint selection on clean (default), cloudy (no fill) or filled mIoU
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from typing import Dict, List

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion.train_fusion import (  # noqa: E402
    compute_norm_stats, list_scenes, load_splits, load_store, normalize, random_hide_mask,
)
from semantics.dw_labels import DEFAULT_MIN_PROB, IGNORE_INDEX, NUM_CLASSES, load_dw_labels  # noqa: E402
from semantics.land_cover_classifier import CLASS_NAMES  # noqa: E402

IN_CH = 7
WEIGHTS = os.path.join(PROJECT_ROOT, "semantics", "weights", "classifier_dw.pt")


# ---------------------------------------------------------------- data
def load_labeled_store(data_dir: str, aois: List[str], min_prob: float):
    """(aoi,date) -> (s1, s2, valid, labels). Scenes without an exported DW raster are skipped (and reported)."""
    store = load_store(data_dir, aois)
    out = {}
    for key, (s1, s2, valid) in store.items():
        lab = load_dw_labels(key[0], key[1], data_dir, valid=valid, min_prob=min_prob)
        if lab is None:
            print(f"SKIP {key}: no DW labels exported yet")
            continue
        out[key] = (s1, s2, valid, lab[0])
    return out


def class_weights(store, mode: str = "invsqrt") -> np.ndarray:
    counts = np.zeros(NUM_CLASSES, np.float64)
    for *_, labels in store.values():
        for c in range(NUM_CLASSES):
            counts[c] += (labels == c).sum()
    freq = counts / max(counts.sum(), 1)
    if mode == "none":
        w = np.ones(NUM_CLASSES)
    elif mode == "inv":
        w = 1.0 / np.maximum(freq, 1e-4)
    else:
        w = 1.0 / np.sqrt(np.maximum(freq, 1e-4))  # inverse-sqrt (default): balances without exploding rare classes
    return (w / w[freq > 0].mean()).astype(np.float32), freq


def seg_loss(logits, y, wt, loss: str = "ce", gamma: float = 2.0):
    """Weighted cross-entropy (default) or class-weighted focal loss, ignoring IGNORE_INDEX pixels."""
    import torch
    import torch.nn.functional as F

    if loss == "ce":
        return F.cross_entropy(logits, y, weight=wt, ignore_index=IGNORE_INDEX)
    ce_w = F.cross_entropy(logits, y, weight=wt, ignore_index=IGNORE_INDEX, reduction="none")
    pt = torch.exp(-F.cross_entropy(logits, y, ignore_index=IGNORE_INDEX, reduction="none"))
    m = y != IGNORE_INDEX
    return (((1 - pt) ** gamma) * ce_w)[m].sum() / m.sum().clamp(min=1)


def make_inputs(s1n, s2n, vis_opt, extra=None):
    """(H,W,*) -> (7[+k],H,W): optical hidden where vis_opt is False; optional extra (H,W,k) context channels."""
    parts = [s1n, s2n * vis_opt[..., None], vis_opt[..., None].astype(np.float32)]
    if extra is not None:
        parts.append(extra)
    x = np.concatenate(parts, axis=-1)
    return np.ascontiguousarray(np.transpose(x, (2, 0, 1)), dtype=np.float32)


# ---------------------------------------------------------------- temporal context (Phase 2, opt-in)
TEMPORAL_CH = 4  # [NDVI mean, NDVI std, VV std (dB), VH std (dB)] over the AOI's OTHER dates


def raw_temporal_features(store) -> Dict:
    """(aoi, date) -> (H,W,4) features from the other dates of the same AOI (leave-current-date-out, so the
    features stay available when the current date's optical is cloudy). Every AOI's dates share one grid."""
    by_aoi: Dict[str, List] = {}
    for key in sorted(store):
        by_aoi.setdefault(key[0], []).append(key)
    out = {}
    for aoi, keys in by_aoi.items():
        nd, vv, vh = [], [], []
        for k in keys:
            s1, s2, valid = store[k][0], store[k][1], store[k][2]
            with np.errstate(divide="ignore", invalid="ignore"):
                n = (s2[..., 3] - s2[..., 2]) / (s2[..., 3] + s2[..., 2])
            nd.append(np.where(valid, n, np.nan))
            vv.append(np.where(valid, s1[..., 0], np.nan))
            vh.append(np.where(valid, s1[..., 1], np.nan))
        nd, vv, vh = np.stack(nd), np.stack(vv), np.stack(vh)
        for j, k in enumerate(keys):
            others = [t for t in range(len(keys)) if t != j] or [j]
            import warnings

            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                f = np.stack([np.nanmean(nd[others], 0), np.nanstd(nd[others], 0),
                              np.nanstd(vv[others], 0), np.nanstd(vh[others], 0)], -1)
            out[k] = f.astype(np.float32)
    return out


def temporal_stats(feats) -> Dict[str, List[float]]:
    allv = np.concatenate([f.reshape(-1, TEMPORAL_CH) for f in feats.values()])
    return {"t_mean": np.nanmean(allv, 0).tolist(), "t_std": (np.nanstd(allv, 0) + 1e-6).tolist()}


def normalize_temporal(feats, norm) -> Dict:
    m, s = np.array(norm["t_mean"], np.float32), np.array(norm["t_std"], np.float32)
    return {k: np.nan_to_num((f - m) / s, nan=0.0).astype(np.float32) for k, f in feats.items()}


# ---------------------------------------------------------------- stacked-date context (Stage B, opt-in)
STACK_CH = 7  # per other date: S1 z-scores (2), S2 z-scores x validity (4), validity (1)


def date_neighbours(keys, k: int) -> Dict:
    """(aoi, date) -> up to k other dates of the same AOI, nearest in time first (ties: earlier date)."""
    from datetime import date

    d = lambda s: date.fromisoformat(str(s)[:10])  # noqa: E731
    by: Dict[str, List] = {}
    for key in keys:
        by.setdefault(key[0], []).append(key)
    out = {}
    for ks in by.values():
        for key in ks:
            others = sorted((o for o in ks if o != key), key=lambda o: (abs((d(o[1]) - d(key[1])).days), str(o[1])))
            out[key] = others[:k]
    return out


class StackedDates:
    """Lazy multi-date context. `ctx[key][rows, cols]` -> (h, w, 7K) channels of the K nearest other dates of the
    same AOI (all dates of an AOI share one grid). Built per crop, so no extra memory is held. An AOI with fewer
    than K other dates gets all-zero blocks (validity 0). With `train_rng` set (training only), each other date
    independently has random regions of its optical hidden with p=0.3, so the model cannot assume clear context."""

    def __init__(self, store, norm, k: int, use_sar: bool = True, train_rng=None):
        self.store, self.norm, self.k, self.use_sar, self.train_rng = store, norm, k, use_sar, train_rng
        self.nb = date_neighbours(sorted(store), k)

    def __getitem__(self, key):
        return _StackView(self, key)

    def block(self, key, sl):
        h, w = self.store[key][2][sl].shape
        parts = []
        for o in self.nb[key]:
            s1, s2, valid = self.store[o][0][sl], self.store[o][1][sl], self.store[o][2][sl]
            s1n, s2n = normalize(s1, s2, valid, self.norm)
            if not self.use_sar:
                s1n = np.zeros_like(s1n)
            vis = valid.copy()
            if self.train_rng is not None and self.train_rng.random() < 0.3:
                vis &= ~random_hide_mask(h, w, self.train_rng, 0.2, 0.7)
            parts += [s1n, s2n * vis[..., None], vis[..., None].astype(np.float32)]
        missing = self.k - len(self.nb[key])
        if missing:
            parts.append(np.zeros((h, w, STACK_CH * missing), np.float32))
        return np.concatenate(parts, -1).astype(np.float32)


class _StackView:
    def __init__(self, parent, key):
        self.parent, self.key = parent, key

    def __getitem__(self, sl):
        return self.parent.block(self.key, sl)

    def __array__(self, dtype=None, copy=None):
        a = self.parent.block(self.key, (slice(None), slice(None)))
        return a if dtype is None else a.astype(dtype)


def context_for(store, norm, cfg, train_rng=None):
    """Extra input channels a classifier config needs: None, temporal features (dict) or StackedDates (lazy)."""
    s3 = {k: v[:3] for k, v in store.items()}
    if cfg.get("stack_dates"):
        return StackedDates(s3, norm, int(cfg["stack_dates"]), cfg.get("use_sar", True), train_rng)
    if cfg.get("temporal"):
        return normalize_temporal(raw_temporal_features(s3), norm)
    return None


def extra_channels(cfg) -> int:
    return STACK_CH * int(cfg.get("stack_dates") or 0) + (TEMPORAL_CH if cfg.get("temporal") else 0)


# ---------------------------------------------------------------- class-balanced sampling (Stage B, opt-in)
class ClassBalancedSampler:
    """Pick a class uniformly, then one of its pixels (from a per-scene capped subsample, so one huge scene cannot
    dominate), and centre the patch on it with +-patch/4 jitter. Classes absent from training are skipped."""

    def __init__(self, store, keys, patch: int, per_scene: int = 400, seed: int = 0):
        rng = np.random.default_rng(seed)
        self.keys = [k for k in keys if min(store[k][2].shape) >= patch]
        idx = {c: [] for c in range(NUM_CLASSES)}
        for ki, key in enumerate(self.keys):
            lab = store[key][3]
            for c in range(NUM_CLASSES):
                ys, xs = np.nonzero(lab == c)
                if len(ys):
                    pick = rng.choice(len(ys), min(per_scene, len(ys)), replace=False)
                    idx[c].append(np.stack([np.full(len(pick), ki), ys[pick], xs[pick]], 1))
        self.idx = {c: np.concatenate(v) for c, v in idx.items() if v}
        self.classes = sorted(self.idx)

    def draw(self, rng, store, patch: int):
        c = self.classes[int(rng.integers(len(self.classes)))]
        ki, py, px = self.idx[c][int(rng.integers(len(self.idx[c])))]
        key = self.keys[int(ki)]
        h, w = store[key][2].shape
        j = patch // 4
        y = int(np.clip(py - patch // 2 + int(rng.integers(-j, j + 1)), 0, h - patch))
        x = int(np.clip(px - patch // 2 + int(rng.integers(-j, j + 1)), 0, w - patch))
        return key, y, x


# ---------------------------------------------------------------- fills for fine-tuning (Stage B, opt-in)
def make_fill(spec: str, device: str = "cpu"):
    """'gaussian' or a fusion checkpoint path -> fill(s1, s2, valid, hide) -> (H, W, 4) reflectance, computed
    exactly as evaluation/landcover_benchmark.py does (so fine-tuning sees the fills it is scored on)."""
    from fusion import train_fusion as TF

    if spec == "gaussian":
        return lambda s1, s2, valid, hide: np.clip(TF._gaussian_fill(s2, ~hide & valid), 0, TF.S2_SCALE).astype(np.float32)
    from fusion.eval_fusion import load_fusion_model

    model, ck = load_fusion_model(spec, device)
    return lambda s1, s2, valid, hide: np.clip(
        TF._predict_scene(model, ck["norm"], s1, s2, valid, hide, device), 0, TF.S2_SCALE).astype(np.float32)


def filled_patch(fill, s1, s2, valid, y: int, x: int, patch: int, rng, margin: int = 48):
    """Hide random regions on a crop around the patch (margin gives the fill spatial context), fill them, and return
    the patch's S2 with hidden pixels replaced. The caller then treats them as observed (benchmark convention)."""
    h, w = valid.shape
    y0, x0, y1, x1 = max(0, y - margin), max(0, x - margin), min(h, y + patch + margin), min(w, x + patch + margin)
    cs = (slice(y0, y1), slice(x0, x1))
    hide = random_hide_mask(y1 - y0, x1 - x0, rng, 0.2, 0.7)
    f = fill(s1[cs], s2[cs], valid[cs], hide)
    ps = (slice(y - y0, y - y0 + patch), slice(x - x0, x - x0 + patch))
    hm = hide[ps] & valid[cs][ps]
    return np.where(hm[..., None], f[ps], s2[cs][ps]).astype(np.float32)


def make_batch(store, keys, norm, rng, patch: int, batch: int, p_cloud: float = 0.5, use_sar: bool = True, temporal=None,
               sampler=None, fill=None):
    import torch

    xs, ys = [], []
    for _ in range(batch):
        if sampler is not None:
            key, y, x = sampler.draw(rng, store, patch)
            s1, s2, valid, lab = store[key]
            sl = (slice(y, y + patch), slice(x, x + patch))
        else:
            for _try in range(30):
                key = keys[int(rng.integers(len(keys)))]
                s1, s2, valid, lab = store[key]
                h, w = valid.shape
                if h < patch or w < patch:
                    continue
                y, x = int(rng.integers(0, h - patch + 1)), int(rng.integers(0, w - patch + 1))
                sl = (slice(y, y + patch), slice(x, x + patch))
                if (lab[sl] != IGNORE_INDEX).mean() >= 0.2:
                    break
        s1p, s2p, vp, lp = s1[sl], s2[sl], valid[sl], lab[sl]
        vis = vp.copy()
        if rng.random() < p_cloud:
            if fill is None:
                vis &= ~random_hide_mask(patch, patch, rng, 0.2, 0.7)
            else:  # fine-tuning on fills: hidden optical replaced by the fill, then treated as observed
                s2p = filled_patch(fill, s1, s2, valid, y, x, patch, rng)
        s1n, s2n = normalize(s1p, s2p, vp, norm)
        if not use_sar:
            s1n = np.zeros_like(s1n)
        tp = temporal[key][sl] if temporal is not None else np.zeros(vp.shape + (0,), np.float32)
        k, flip = int(rng.integers(4)), bool(rng.integers(2))
        arrs = [np.rot90(a, k) for a in (s1n, s2n, vis, lp, tp)]
        if flip:
            arrs = [a[:, ::-1] for a in arrs]
        s1n, s2n, vis, lp, tp = [np.ascontiguousarray(a) for a in arrs]
        xs.append(make_inputs(s1n, s2n, vis, tp if temporal is not None else None))
        ys.append(lp.astype(np.int64))
    return torch.from_numpy(np.stack(xs)), torch.from_numpy(np.stack(ys))


# ---------------------------------------------------------------- model
def build_model(base: int = 24, in_ch: int = IN_CH):
    import torch.nn as nn
    import torch.nn.functional as F

    def block(i, o):
        return nn.Sequential(
            nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
            nn.Conv2d(o, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
        )

    class SmallUNet(nn.Module):
        """3-level U-Net: receptive field is far larger than CRCDNet's ~13 px (a lesson from the fusion run)."""

        def __init__(self):
            super().__init__()
            self.e1, self.e2, self.e3 = block(in_ch, base), block(base, 2 * base), block(2 * base, 4 * base)
            self.mid = block(4 * base, 8 * base)
            self.d3, self.d2, self.d1 = block(8 * base + 4 * base, 4 * base), block(4 * base + 2 * base, 2 * base), block(2 * base + base, base)
            self.head = nn.Conv2d(base, NUM_CLASSES, 1)
            self.pool = nn.MaxPool2d(2)

        def forward(self, x):
            h, w = x.shape[-2:]
            ph, pw = (-h) % 8, (-w) % 8
            if ph or pw:
                x = F.pad(x, (0, pw, 0, ph), mode="reflect")
            e1 = self.e1(x)
            e2 = self.e2(self.pool(e1))
            e3 = self.e3(self.pool(e2))
            m = self.mid(self.pool(e3))
            up = lambda t: F.interpolate(t, scale_factor=2, mode="bilinear", align_corners=False)
            d3 = self.d3(torch_cat(up(m), e3))
            d2 = self.d2(torch_cat(up(d3), e2))
            d1 = self.d1(torch_cat(up(d2), e1))
            return self.head(d1)[..., :h, :w]

    import torch

    torch_cat = lambda a, b: torch.cat([a, b], dim=1)
    return SmallUNet()


def predict_logits(model, norm, s1, s2, valid, vis_opt=None, zero_sar=False, device="cpu", extra=None):
    """Full-scene logits (H, W, 5), before softmax (temperature scaling needs these). `extra`: context channels
    (temporal features or a StackedDates view) for models trained with them."""
    import torch

    s1n, s2n = normalize(s1, s2, valid, norm)
    if zero_sar:
        s1n = np.zeros_like(s1n)
    vis = valid if vis_opt is None else (vis_opt & valid)
    ex = None if extra is None else np.asarray(extra, dtype=np.float32)
    x = torch.from_numpy(make_inputs(s1n, s2n, vis, ex))[None].to(device)
    model.eval()
    with torch.no_grad():
        z = model(x)[0].cpu().numpy()
    return np.transpose(z, (1, 2, 0))


def softmax_np(z, temperature: float = 1.0):
    z = z / temperature
    z = z - z.max(-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(-1, keepdims=True)


def predict_probs(model, norm, s1, s2, valid, vis_opt=None, zero_sar=False, device="cpu", extra=None):
    """Full-scene softmax probabilities (H, W, 5)."""
    return softmax_np(predict_logits(model, norm, s1, s2, valid, vis_opt, zero_sar, device, extra))


# ---------------------------------------------------------------- metrics
def confusion(pred, lab):
    m = lab != IGNORE_INDEX
    return np.bincount(lab[m].astype(np.int64) * NUM_CLASSES + pred[m].astype(np.int64), minlength=NUM_CLASSES**2).reshape(NUM_CLASSES, NUM_CLASSES)


def scores(cm):
    tp = np.diag(cm).astype(float)
    union = cm.sum(0) + cm.sum(1) - tp
    present = cm.sum(1) > 0
    iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
    return {"mIoU": float(np.nanmean(iou[present])) if present.any() else float("nan"),
            "acc": float(tp.sum() / max(cm.sum(), 1)), "iou": iou}


def ece(probs, lab, bins=15, max_pix=300000, seed=0):
    m = lab != IGNORE_INDEX
    p, y = probs[m], lab[m]
    if len(y) > max_pix:
        idx = np.random.default_rng(seed).choice(len(y), max_pix, replace=False)
        p, y = p[idx], y[idx]
    conf, pred = p.max(-1), p.argmax(-1)
    correct = (pred == y).astype(float)
    edges = np.linspace(0, 1, bins + 1)
    e = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        s = (conf > lo) & (conf <= hi)
        if s.any():
            e += s.mean() * abs(correct[s].mean() - conf[s].mean())
    return float(e)


def evaluate(model, store, norm, device="cpu", seed=77, rule_based=True, use_sar=True, temporal=None, fill_fn=None):
    """Held-out scenes. Conditions: clean, and 'cloudy' (random optical regions hidden; scored on the hidden pixels).

    use_sar=False (a model TRAINED without SAR): SAR is zeroed in every condition, and the zeroed-SAR rows are
    dropped because they would duplicate the main rows. temporal: (aoi,date) -> context channels (dict or
    StackedDates). fill_fn (see make_fill): adds 'trained_filled' = the cloudy masks, hidden optical replaced by
    the fill and treated as observed, scored on the hidden pixels.
    """
    import warnings

    names = ["trained_clean", "trained_noOptical_clean", "trained_cloudy"]
    if use_sar:
        names += ["trained_noSAR_clean", "trained_noSAR_cloudy"]
    if fill_fn is not None:
        names.append("trained_filled")
    cms = {k: np.zeros((NUM_CLASSES, NUM_CLASSES), np.int64) for k in names}
    cm_rule = np.zeros((NUM_CLASSES, NUM_CLASSES), np.int64)
    all_p, all_l = [], []
    if rule_based:
        from semantics.land_cover_classifier import LandCoverClassifier

        rule = LandCoverClassifier()
    for i, key in enumerate(sorted(store)):
        s1, s2, valid, lab = store[key]
        ex = temporal[key] if temporal is not None else None
        P = lambda vis_opt=None, zero_sar=False: predict_probs(  # noqa: E731
            model, norm, s1, s2, valid, vis_opt=vis_opt, zero_sar=zero_sar or not use_sar, device=device, extra=ex)
        p = P()
        cms["trained_clean"] += confusion(p.argmax(-1), lab)
        all_p.append(p[::4, ::4]), all_l.append(lab[::4, ::4])
        # no-optical: hide ALL optical
        cms["trained_noOptical_clean"] += confusion(P(vis_opt=np.zeros_like(valid)).argmax(-1), lab)
        hide = random_hide_mask(*valid.shape, np.random.default_rng(seed + i), 0.3, 0.5)
        lab_h = np.where(hide, lab, IGNORE_INDEX).astype(np.uint8)
        cms["trained_cloudy"] += confusion(P(vis_opt=~hide).argmax(-1), lab_h)
        if fill_fn is not None:
            s2x = np.where((hide & valid)[..., None], fill_fn(s1, s2, valid, hide), s2).astype(np.float32)
            pf = predict_probs(model, norm, s1, s2x, valid, zero_sar=not use_sar, device=device, extra=ex)
            cms["trained_filled"] += confusion(pf.argmax(-1), lab_h)
        if use_sar:
            cms["trained_noSAR_clean"] += confusion(P(zero_sar=True).argmax(-1), lab)
            cms["trained_noSAR_cloudy"] += confusion(P(vis_opt=~hide, zero_sar=True).argmax(-1), lab_h)
        if rule_based:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                s2c = np.where(valid[..., None], s2, 0.0)
                s1c = np.where(valid[..., None], s1, -20.0)
                cm_rule += confusion(rule.predict(s1c, s2c).class_map.astype(np.uint8), lab)
    res = {k: scores(v) for k, v in cms.items()}
    if rule_based:
        res["rule_based_clean"] = scores(cm_rule)
    res["_ece"] = ece(np.concatenate([a.reshape(-1, NUM_CLASSES) for a in all_p]), np.concatenate([a.reshape(-1) for a in all_l]))
    return res


def print_results(res):
    print(f"{'condition':26s} {'mIoU':>6s} {'acc':>6s}   per-class IoU " + " ".join(f"{n[:6]:>6s}" for n in CLASS_NAMES))
    for k, v in res.items():
        if k.startswith("_"):
            continue
        print(f"{k:26s} {v['mIoU']:6.3f} {v['acc']:6.3f}   " + " " * 14 + " ".join(f"{x:6.2f}" for x in v["iou"]))
    print(f"calibration ECE (clean, trained): {res['_ece']:.4f}")


# ---------------------------------------------------------------- train
def main():
    import torch
    import torch.nn.functional as F

    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=os.path.join(PROJECT_ROOT, "data"))
    ap.add_argument("--out", default=WEIGHTS)
    ap.add_argument("--iters", type=int, default=3000)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--patch", type=int, default=96)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--min-prob", type=float, default=DEFAULT_MIN_PROB)
    ap.add_argument("--eval-every", type=int, default=250)
    ap.add_argument("--patience", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--eval-only", action="store_true")
    ap.add_argument("--split", default="val", choices=["val", "test"])
    # Phase 2 options (all opt-in; defaults reproduce the original recipe)
    ap.add_argument("--name", default="", help="experiment id: weights -> semantics/weights/exp/<name>.pt, json -> logs/")
    ap.add_argument("--select-file", default="", help="P2: pick checkpoints on this train slice; val scored once at the end")
    ap.add_argument("--exclude-aois", default="", help="comma list of train AOIs to hold out entirely (known-story checks)")
    ap.add_argument("--no-sar", action="store_true", help="optical-only model trained from scratch (SAR input zeroed)")
    ap.add_argument("--loss", default="ce", choices=["ce", "focal"])
    ap.add_argument("--focal-gamma", type=float, default=2.0)
    ap.add_argument("--class-weight", default="invsqrt", choices=["invsqrt", "inv", "none"])
    ap.add_argument("--temporal", action="store_true", help="add NDVI mean/std + SAR std over the AOI's other dates")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--json-dir", default=os.path.join(PROJECT_ROOT, "logs"))
    # Stage B options (all opt-in)
    ap.add_argument("--sampling", default="uniform", choices=["uniform", "balanced"])
    ap.add_argument("--stack-dates", type=int, default=0, help="stacked-date model: + K nearest other dates (7 ch each)")
    ap.add_argument("--init", default="", help="fine-tune from this classifier checkpoint (keeps its inputs and norm)")
    ap.add_argument("--fill", default="", help="'gaussian' or a fusion checkpoint: train on filled optical")
    ap.add_argument("--p-cloud", type=float, default=0.5, help="fraction of patches with hidden (or filled) optical")
    ap.add_argument("--select-metric", default="clean", choices=["clean", "cloudy", "filled"])
    ap.add_argument("--splits", default="", help="CV fold split file (train/val only; test AOIs refused)")
    ap.add_argument("--phase5-confirmed", action="store_true", help="required for --eval-only --split test (Phase 5 only)")
    a = ap.parse_args()
    if a.split == "test" and not a.phase5_confirmed:  # review fix: the frozen test split needs the Phase 5 flag
        sys.exit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
    if a.threads:
        torch.set_num_threads(a.threads)
    if a.name and a.out == WEIGHTS:
        a.out = os.path.join(PROJECT_ROOT, "semantics", "weights", "exp", f"{a.name}.pt")
    if a.temporal and a.stack_dates:
        sys.exit("--temporal and --stack-dates are separate Stage B arms; use one")
    if a.select_metric == "filled" and not a.fill:
        sys.exit("--select-metric filled needs --fill")
    torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    if a.splits:
        from fusion.protocol import load_fold_splits

        splits = load_fold_splits(a.splits)
    else:
        splits = load_splits()

    if a.eval_only:
        ck = torch.load(a.out, map_location=a.device)
        c = ck["config"]
        model = build_model(c["base"], c.get("in_ch", IN_CH)).to(a.device)
        model.load_state_dict(ck["state_dict"])
        store = load_labeled_store(a.data_dir, splits[a.split], c["min_prob"])
        print(f"eval on {a.split}: {sorted({k[0] for k in store})} ({len(store)} scenes)")
        print_results(evaluate(model, store, ck["norm"], a.device, use_sar=c.get("use_sar", True),
                               temporal=context_for(store, ck["norm"], c)))
        return

    excluded = [x for x in a.exclude_aois.split(",") if x]
    if a.select_file:
        from fusion.protocol import p2_splits

        sp = p2_splits(splits, a.select_file)
        train_aois, sel_aois, sel_name, protocol = sp["train"], sp["select"], "select", "P2"
    else:
        train_aois, sel_aois, sel_name, protocol = splits["train"], splits["val"], "val", "P1"
    train_aois = [x for x in train_aois if x not in excluded]
    train = load_labeled_store(a.data_dir, train_aois, a.min_prob)
    val = load_labeled_store(a.data_dir, sel_aois, a.min_prob)  # selection store (val only under P1)
    if not train or not val:
        sys.exit("No labeled scenes: run `python -m semantics.dw_labels` first to export Dynamic World labels.")
    use_sar = not a.no_sar
    init_ck = None
    if a.init:  # fine-tuning keeps the initial model's inputs and normalisation
        init_ck = torch.load(a.init, map_location=a.device)
        ic = init_ck["config"]
        use_sar, a.temporal, a.stack_dates = ic.get("use_sar", True), bool(ic.get("temporal")), int(ic.get("stack_dates") or 0)
        norm = dict(init_ck["norm"])
    else:
        norm = compute_norm_stats({k: (v[0], v[1], v[2]) for k, v in train.items()})
    t_train = t_sel = None
    if a.temporal:
        raw = raw_temporal_features({k: v[:3] for k, v in train.items()})
        if init_ck is None:
            norm.update(temporal_stats(raw))
        t_train = normalize_temporal(raw, norm)
    ctx_cfg = {"temporal": a.temporal, "stack_dates": a.stack_dates, "use_sar": use_sar}
    if a.stack_dates:
        t_train = context_for(train, norm, ctx_cfg, train_rng=np.random.default_rng(a.seed + 7919))
    t_sel = context_for(val, norm, ctx_cfg)
    in_ch = IN_CH + extra_channels(ctx_cfg)
    fill = make_fill(a.fill, a.device) if a.fill else None
    w, freq = class_weights(train, a.class_weight)
    print(f"protocol={protocol} train scenes={len(train)} {sel_name} scenes={len(val)} excluded={excluded} "
          f"use_sar={use_sar} temporal={a.temporal} stack_dates={a.stack_dates} sampling={a.sampling} "
          f"loss={a.loss} cw={a.class_weight} init={a.init or '-'} fill={a.fill or '-'} p_cloud={a.p_cloud} "
          f"select={a.select_metric} device={a.device}")
    print("train label freq:", {n: round(float(f), 3) for n, f in zip(CLASS_NAMES, freq)}, "weights:", w.round(2))
    keys = sorted(train)
    sampler = ClassBalancedSampler(train, keys, a.patch, seed=a.seed) if a.sampling == "balanced" else None
    model = build_model(24, in_ch).to(a.device)
    if init_ck is not None:
        if init_ck["config"].get("in_ch", IN_CH) != in_ch:
            sys.exit(f"--init has in_ch={init_ck['config'].get('in_ch')} but this run needs {in_ch}")
        model.load_state_dict(init_ck["state_dict"])
    opt = torch.optim.Adam(model.parameters(), lr=a.lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=a.iters)
    wt = torch.from_numpy(w).to(a.device)
    rel = lambda p: os.path.relpath(p, PROJECT_ROOT).replace("\\", "/") if p and os.path.exists(p) else p  # noqa: E731
    cfg = {"base": 24, "min_prob": a.min_prob, "patch": a.patch, "in_ch": in_ch, "use_sar": use_sar,
           "temporal": a.temporal, "loss": a.loss, "focal_gamma": a.focal_gamma, "class_weight": a.class_weight,
           "protocol": protocol, "excluded_aois": excluded, "seed": a.seed, "iters": a.iters, "lr": a.lr, "split": "v2",
           "sampling": a.sampling, "stack_dates": a.stack_dates, "init": rel(a.init), "fill": rel(a.fill),
           "p_cloud": a.p_cloud, "select_metric": a.select_metric}
    sel_key = {"clean": "trained_clean", "cloudy": "trained_cloudy", "filled": "trained_filled"}[a.select_metric]
    best, bad, t0, history = -1.0, 0, time.time(), []
    for it in range(1, a.iters + 1):
        model.train()
        x, y = [t.to(a.device) for t in make_batch(train, keys, norm, rng, a.patch, a.batch, p_cloud=a.p_cloud,
                                                   use_sar=use_sar, temporal=t_train, sampler=sampler, fill=fill)]
        loss = seg_loss(model(x), y, wt, a.loss, a.focal_gamma)
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
        if it % 25 == 0:
            print(f"it {it:5d} loss={loss.item():.4f} ({time.time() - t0:.0f}s)", flush=True)
        if it % a.eval_every == 0 or it == a.iters:
            res = evaluate(model, val, norm, a.device, rule_based=(it == a.eval_every), use_sar=use_sar, temporal=t_sel,
                           fill_fn=fill)
            print(f"--- {sel_name} ---")
            print_results(res)
            score = res[sel_key]["mIoU"]
            history.append({"iter": it, "mIoU": res["trained_clean"]["mIoU"], "cloudy_mIoU": res["trained_cloudy"]["mIoU"],
                            **({"filled_mIoU": res["trained_filled"]["mIoU"]} if fill is not None else {}),
                            "select_score": score})
            if score > best:
                best, bad = score, 0
                os.makedirs(os.path.dirname(a.out), exist_ok=True)
                torch.save({"state_dict": model.state_dict(), "norm": norm, "config": cfg,
                            "meta": {"iter": it, f"{sel_name}_mIoU": score, "seed": a.seed, "label_freq": freq.tolist()}}, a.out)
                print(f"saved best ({sel_name} mIoU {score:.3f}) -> {a.out}", flush=True)
            else:
                bad += 1
                if bad >= a.patience:
                    print("early stop")
                    break
    print(f"done in {time.time() - t0:.0f}s, best {sel_name} mIoU {best:.3f}")

    if protocol == "P2":  # score val ONCE, on the checkpoint picked on the selection slice
        import json

        ck = torch.load(a.out, map_location=a.device)
        model.load_state_dict(ck["state_dict"])
        vstore = load_labeled_store(a.data_dir, splits["val"], a.min_prob)
        vres = evaluate(model, vstore, norm, a.device, use_sar=use_sar, temporal=context_for(vstore, norm, ctx_cfg),
                        fill_fn=fill)
        print("--- val (post hoc, once) ---")
        print_results(vres)
        clean = lambda r: {k: (v.tolist() if hasattr(v, "tolist") else v) for k, v in r.items()}  # noqa: E731
        summary = {"name": a.name, "config": cfg, "best_iter": ck["meta"]["iter"], "seconds": round(time.time() - t0),
                   "history": history, "val": {k: (clean(v) if isinstance(v, dict) else v) for k, v in vres.items()}}
        os.makedirs(a.json_dir, exist_ok=True)
        with open(os.path.join(a.json_dir, f"{a.name or 'classifier_p2'}.json"), "w") as f:
            json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
