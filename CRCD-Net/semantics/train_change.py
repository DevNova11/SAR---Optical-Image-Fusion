"""Stage C (c): a bi-temporal change head on a frozen land-cover classifier, trained on Dynamic World change labels.

    python -I -u semantics/train_change.py --init semantics/weights/exp/c01_p2_saropt_s0.pt \
        --name cc01_p2_saropt_s0 --select-file evaluation/fusion_selection.json --seed 0

Why: the classifiers see one date at a time and change = argmax(t2) vs argmax(t1). On Dubai the shipped classifier
gets the sign of urban gain right but ~10x too small. The head gets both dates' classifier logits AND both dates' raw
inputs (a SAR backscatter jump is the classic cue for new structures) and is trained directly on change, with a
change-weighted loss: per-type BCE, pos_weight = sqrt(neg / pos) capped at --pos-weight-cap, half the patches centred
on a change pixel.
    input  (24, H, W): base logits t1, t2 (5 + 5) | S1 z t1, t2 (2 + 2) | S2 z x validity t1, t2 (4 + 4) | validity (1 + 1)
    output (3, H, W) logits: urban_gain, forest_loss, water_change (change_detection.semantic_change.CHANGE_TYPES)
    target DW label transitions between the two dates; ignored where either date is unlabelled or invalid
The base classifier is frozen and embedded in the head checkpoint (any classifier, incl. stacked-date ones: their
context comes from semantics.train_classifier.context_for). Cloud augmentation: with --p-cloud, random optical
regions are hidden on one or both dates (base and head both see the validity), so the head is cloud-aware, no fill.

Protocol P2, as semantics/train_classifier.py:
    train  = train AOIs minus the selection slice (--select-file), minus --exclude-aois and the base's excluded_aois
             (so a story-holdout base keeps its stories held out); every forward-in-time pair of dates of an AOI
    select = the slice: first->last + consecutive pairs; checkpoint AND per-type thresholds chosen there
             (score = mean over types of the slice-max F1, --select-metric clean or cloudy)
    val    = scored ONCE at the end with the slice thresholds (and the base's argmax change on the same pairs)
Weights -> semantics/weights/exp/<name>.pt, summary -> logs/<name>.json. The test split is never loaded.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import Dict, List

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from change_detection import semantic_change as SC  # noqa: E402
from semantics.change_models import HEAD_IN, build_head, date_inputs, head_input  # noqa: E402

TYPES = SC.CHANGE_TYPES
EXP_DIR = os.path.join(PROJECT_ROOT, "semantics", "weights", "exp")


# ---------------------------------------------------------------- pairs and labels
def forward_pairs(keys) -> List:
    """Every (t1, t2) pair of dates of the same AOI with t1 < t2."""
    by: Dict[str, List] = {}
    for k in sorted(keys):
        by.setdefault(k[0], []).append(k)
    return [(ks[i], ks[j]) for ks in by.values() for i in range(len(ks)) for j in range(i + 1, len(ks))]


def bench_pairs(keys) -> List:
    """The benchmark's pairs: first->last and consecutive (unique)."""
    by: Dict[str, Dict[str, tuple]] = {}
    for k in sorted(keys):
        by.setdefault(k[0], {})[k[1]] = k
    return [(d[a], d[b]) for d in by.values() for a, b, _ in SC.date_pairs(list(d))]


def change_target(la, lb, va, vb):
    """-> (3, H, W) float32 targets, (H, W) bool mask of scored pixels."""
    ch = SC.label_change(la, lb)
    return np.stack([ch[t] for t in TYPES]).astype(np.float32), va & vb & SC.labelled_both(la, lb)


def pos_weights(store, pairs, cap: float = 30.0, step: int = 4) -> np.ndarray:
    pos, tot = np.zeros(len(TYPES)), 0
    for ka, kb in pairs:
        y, m = change_target(store[ka][3][::step, ::step], store[kb][3][::step, ::step],
                             store[ka][2][::step, ::step], store[kb][2][::step, ::step])
        pos += y[:, m].sum(1)
        tot += m.sum()
    w = np.sqrt(np.maximum(tot - pos, 1) / np.maximum(pos, 1))
    return np.clip(w, 1.0, cap).astype(np.float32), (pos / max(tot, 1)).tolist()


class ChangeSampler:
    """Patch centres: with p_pos, a random change pixel of a random type (per-pair capped subsample); else uniform."""

    def __init__(self, store, pairs, patch, per_pair: int = 300, seed: int = 0):
        rng = np.random.default_rng(seed)
        self.pairs = [p for p in pairs if min(store[p[0]][2].shape) >= patch]
        self.idx = {t: [] for t in range(len(TYPES))}
        for pi, (ka, kb) in enumerate(self.pairs):
            y, m = change_target(store[ka][3], store[kb][3], store[ka][2], store[kb][2])
            for t in range(len(TYPES)):
                ys, xs = np.nonzero((y[t] > 0) & m)
                if len(ys):
                    pick = rng.choice(len(ys), min(per_pair, len(ys)), replace=False)
                    self.idx[t].append(np.stack([np.full(len(pick), pi), ys[pick], xs[pick]], 1))
        self.idx = {t: np.concatenate(v) for t, v in self.idx.items() if v}

    def draw(self, rng, store, patch, p_pos=0.5):
        if self.idx and rng.random() < p_pos:
            t = sorted(self.idx)[int(rng.integers(len(self.idx)))]
            pi, py, px = self.idx[t][int(rng.integers(len(self.idx[t])))]
            pair = self.pairs[int(pi)]
            h, w = store[pair[0]][2].shape
            j = patch // 4
            y = int(np.clip(py - patch // 2 + rng.integers(-j, j + 1), 0, h - patch))
            x = int(np.clip(px - patch // 2 + rng.integers(-j, j + 1), 0, w - patch))
            return pair, y, x
        pair = self.pairs[int(rng.integers(len(self.pairs)))]
        h, w = store[pair[0]][2].shape
        return pair, int(rng.integers(0, h - patch + 1)), int(rng.integers(0, w - patch + 1))


# ---------------------------------------------------------------- batches
def make_batch(store, sampler, base, ctx, rng, patch, batch, p_cloud=0.5, p_pos=0.5, margin=32):
    """Head inputs (B, 24, p, p), targets (B, 3, p, p), masks (B, p, p). Base logits are computed on a crop with
    `margin` px of context around the patch (closer to the full-scene logits the benchmark uses)."""
    import torch

    from fusion.train_fusion import random_hide_mask

    xs, ys, ms = [], [], []
    for _ in range(batch):
        (ka, kb), y, x = sampler.draw(rng, store, patch, p_pos)
        h, w = store[ka][2].shape
        y0, x0, y1, x1 = max(0, y - margin), max(0, x - margin), min(h, y + patch + margin), min(w, x + patch + margin)
        cs = (slice(y0, y1), slice(x0, x1))
        ps = (slice(y - y0, y - y0 + patch), slice(x - x0, x - x0 + patch))
        which = int(rng.integers(3)) if rng.random() < p_cloud else -1  # 0: t1 cloudy, 1: t2, 2: both
        zs, ds = [], []
        for j, k in enumerate((ka, kb)):
            s1, s2, valid = store[k][0][cs], store[k][1][cs], store[k][2][cs]
            vis = valid.copy()
            if which == j or which == 2:
                vis &= ~random_hide_mask(y1 - y0, x1 - x0, rng, 0.2, 0.7)
            extra = None if ctx is None else np.asarray(ctx[k][cs], dtype=np.float32)
            zs.append(base.logits(s1, s2, valid, vis_opt=vis, extra=extra)[ps])
            ds.append(tuple(a[ps] for a in date_inputs(s1, s2, valid, vis, base.norm, base.use_sar)))
        tgt, m = change_target(store[ka][3][y:y + patch, x:x + patch], store[kb][3][y:y + patch, x:x + patch],
                               store[ka][2][y:y + patch, x:x + patch], store[kb][2][y:y + patch, x:x + patch])
        xi = head_input(zs[0], zs[1], ds[0], ds[1])
        r, flip = int(rng.integers(4)), bool(rng.integers(2))
        xi, tgt, m = (np.rot90(a, r, axes=(-2, -1)) for a in (xi, tgt, m))
        if flip:
            xi, tgt, m = xi[..., ::-1], tgt[..., ::-1], m[..., ::-1]
        xs.append(np.ascontiguousarray(xi)), ys.append(np.ascontiguousarray(tgt)), ms.append(np.ascontiguousarray(m))
    return torch.from_numpy(np.stack(xs)), torch.from_numpy(np.stack(ys)), torch.from_numpy(np.stack(ms))


def change_loss(logits, y, m, pos_weight):
    """Per-type BCE with pos_weight, averaged over scored pixels."""
    import torch.nn.functional as F

    l = F.binary_cross_entropy_with_logits(logits, y, pos_weight=pos_weight.view(1, -1, 1, 1), reduction="none")
    m3 = m[:, None].expand_as(l).float()
    return (l * m3).sum() / m3.sum().clamp(min=1)


# ---------------------------------------------------------------- evaluation (full scenes, frozen base cached)
def base_cache(base, store, ctx, hides):
    """(aoi,date) -> {'clean': (logits, date inputs), 'cloudy': (...)} for the frozen base.

    Simplification for selection only: a stacked-date base sees its context dates clean here even when the partner
    date is cloudy. evaluation/change_benchmark.py does it properly (the cloudy partner enters the context as the
    pipeline delivers it); use that for reported numbers."""
    out = {}
    for k in sorted(store):
        s1, s2, valid = store[k][:3]
        extra = None if ctx is None else np.asarray(ctx[k], dtype=np.float32)
        vis = valid & ~hides[k]
        out[k] = {"clean": (base.logits(s1, s2, valid, None, extra), date_inputs(s1, s2, valid, None, base.norm, base.use_sar)),
                  "cloudy": (base.logits(s1, s2, valid, ~hides[k], extra), date_inputs(s1, s2, valid, vis, base.norm, base.use_sar))}
    return out


def head_probs(head, za, zb, da, db, device="cpu"):
    import torch

    with torch.no_grad():
        p = torch.sigmoid(head(torch.from_numpy(head_input(za, zb, da, db))[None].to(device)))[0].cpu().numpy()
    return np.transpose(p, (1, 2, 0))


def evaluate(head, store, pairs, cache, device="cpu", thresholds=None):
    """Per condition (clean / cloudy = both dates cloudy) and type: histograms of the head's probability, F1 at 0.5,
    F1 at `thresholds` (bins), and the base's argmax-vs-argmax counts on the same pixels."""
    head.eval()
    res = {}
    for cond in ("clean", "cloudy"):
        hist = {t: [np.zeros(SC.N_BINS, np.int64), np.zeros(SC.N_BINS, np.int64)] for t in TYPES}
        c05, cthr, cbase = ({t: np.zeros(4, np.int64) for t in TYPES} for _ in range(3))
        for ka, kb in pairs:
            (za, da), (zb, db) = cache[ka][cond], cache[kb][cond]
            tgt, m = change_target(store[ka][3], store[kb][3], store[ka][2], store[kb][2])
            p = head_probs(head, za, zb, da, db, device)
            base_ch = SC.label_change(za.argmax(-1), zb.argmax(-1))
            for i, t in enumerate(TYPES):
                tr = tgt[i] > 0
                b = SC.score_bins(p[..., i])
                pos, neg = SC.histogram(b, tr, m)
                hist[t][0] += pos
                hist[t][1] += neg
                c05[t] += SC.counts(SC.flag(b, SC.DEFAULT_BIN), tr, m)
                cbase[t] += SC.counts(base_ch[t], tr, m)
                if thresholds and thresholds.get(t) is not None:
                    cthr[t] += SC.counts(SC.flag(b, thresholds[t]), tr, m)
        R = {}
        for t in TYPES:
            fit = SC.fit_threshold(*hist[t])
            R[t] = {"max_f1": fit["f1"], "max_f1_bin": fit["bin"], "ap": SC.average_precision(*hist[t]),
                    "f1_at_0.5": SC.prf(c05[t])["f1"], "base_argmax": SC.prf(cbase[t]), "n_pos": fit["n_pos"],
                    "hist": [hist[t][0].tolist(), hist[t][1].tolist()]}
            if thresholds and thresholds.get(t) is not None:
                R[t]["at_slice_threshold"] = {**SC.prf(cthr[t]), "bin": int(thresholds[t])}
        res[cond] = R
    return res


def fit_slice_thresholds(res) -> Dict[str, int]:
    """Per type: the bin maximising F1 on clean + cloudy slice pairs pooled."""
    out = {}
    for t in TYPES:
        pos = np.sum([res[c][t]["hist"][0] for c in ("clean", "cloudy")], 0)
        neg = np.sum([res[c][t]["hist"][1] for c in ("clean", "cloudy")], 0)
        out[t] = SC.fit_threshold(pos, neg)["bin"]
    return out


def select_score(res, metric="clean"):
    v = [res[metric][t]["max_f1"] for t in TYPES]
    v = [x for x in v if x is not None and np.isfinite(x)]
    return float(np.mean(v)) if v else float("nan")


def _strip_hist(res):
    return {c: {t: {k: v for k, v in r.items() if k != "hist"} for t, r in R.items()} for c, R in res.items()}


# ---------------------------------------------------------------- main
def main(argv=None):
    import torch

    from fusion.eval_fusion import level_mask
    from fusion.train_fusion import load_splits
    from semantics.change_models import ClassifierModel
    from semantics.dw_labels import DEFAULT_MIN_PROB
    from semantics.train_classifier import context_for, load_labeled_store

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--init", required=True, help="base classifier checkpoint (frozen; embedded in the output)")
    ap.add_argument("--name", required=True, help="weights -> semantics/weights/exp/<name>.pt, json -> logs/<name>.json")
    ap.add_argument("--out", default="")
    ap.add_argument("--select-file", default="", help="P2: select on this train slice; val scored once at the end")
    ap.add_argument("--exclude-aois", default="", help="comma list of train AOIs to hold out (adds to the base's)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--iters", type=int, default=2000)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--patch", type=int, default=96)
    ap.add_argument("--margin", type=int, default=32)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--width", type=int, default=32)
    ap.add_argument("--p-cloud", type=float, default=0.5)
    ap.add_argument("--p-pos", type=float, default=0.5, help="fraction of patches centred on a change pixel")
    ap.add_argument("--pos-weight-cap", type=float, default=30.0)
    ap.add_argument("--eval-every", type=int, default=250)
    ap.add_argument("--patience", type=int, default=4)
    ap.add_argument("--select-metric", default="clean", choices=["clean", "cloudy"])
    ap.add_argument("--eval-level", default="headline_25", help="fusion.eval_fusion level for the cloudy condition")
    ap.add_argument("--min-prob", type=float, default=DEFAULT_MIN_PROB)
    ap.add_argument("--data-dir", default=os.path.join(PROJECT_ROOT, "data"))
    ap.add_argument("--json-dir", default=os.path.join(PROJECT_ROOT, "logs"))
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args(argv)
    if a.threads:
        torch.set_num_threads(a.threads)
    out = a.out or os.path.join(EXP_DIR, f"{a.name}.pt")
    torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    splits = load_splits()
    base = ClassifierModel(a.init, a.device, output="logits")
    for p in base.model.parameters():
        p.requires_grad_(False)
    excluded = sorted(set(base.excluded_aois()) | {x for x in a.exclude_aois.split(",") if x})
    if a.select_file:
        from fusion.protocol import p2_splits

        sp = p2_splits(splits, a.select_file)
        train_aois, sel_aois, sel_name, protocol = sp["train"], sp["select"], "select", "P2"
    else:
        train_aois, sel_aois, sel_name, protocol = splits["train"], splits["val"], "val", "P1"
    train_aois = [x for x in train_aois if x not in excluded]
    if set(train_aois + sel_aois) & set(splits["test"]):
        sys.exit("refusing: test AOIs in the training or selection set")
    base_protocol = base.cfg.get("protocol", "P1")
    warn = []
    if protocol == "P2" and base_protocol != "P2":
        warn.append(f"base classifier protocol {base_protocol}: it trained on the selection slice, so selection there is optimistic")
    train = load_labeled_store(a.data_dir, train_aois, a.min_prob)
    sel = load_labeled_store(a.data_dir, sel_aois, a.min_prob)
    tr_pairs, sel_pairs = forward_pairs(train), bench_pairs(sel)
    if not tr_pairs or not sel_pairs:
        sys.exit("no date pairs with DW labels (run `python -m semantics.dw_labels` first)")
    ctx_tr = context_for(train, base.norm, base.cfg, train_rng=np.random.default_rng(a.seed + 7919)) if base.multi_date else None
    ctx_sel = context_for(sel, base.norm, base.cfg) if base.multi_date else None
    pw, pos_frac = pos_weights(train, tr_pairs, a.pos_weight_cap)
    print(f"protocol={protocol} base={a.init} ({base_protocol}, stack_dates={base.stack}, temporal={base.temporal}) "
          f"train pairs={len(tr_pairs)} {sel_name} pairs={len(sel_pairs)} excluded={excluded}")
    print("train change fraction:", dict(zip(TYPES, np.round(pos_frac, 4))), "pos_weight:", pw.round(2))
    for w_ in warn:
        print("WARNING:", w_)
    sel_keys = sorted(sel)
    sel_hides = {k: level_mask(sel[k][2].shape, i, a.eval_level) for i, k in enumerate(sel_keys)}
    t0 = time.time()
    sel_cache = base_cache(base, sel, ctx_sel, sel_hides)
    print(f"cached base logits on {len(sel)} {sel_name} scenes ({time.time() - t0:.0f}s)", flush=True)
    sampler = ChangeSampler(train, tr_pairs, a.patch, seed=a.seed)
    head = build_head(a.width, HEAD_IN).to(a.device)
    opt = torch.optim.Adam(head.parameters(), lr=a.lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=a.iters)
    pwt = torch.from_numpy(pw).to(a.device)
    rel = lambda p: os.path.relpath(p, PROJECT_ROOT).replace("\\", "/") if p and os.path.exists(p) else p  # noqa: E731
    cfg = {"kind": "change_head", "types": list(TYPES), "width": a.width, "in_ch": HEAD_IN, "init": rel(a.init),
           "base_protocol": base_protocol, "base_stack_dates": base.stack, "base_temporal": base.temporal,
           "protocol": protocol, "excluded_aois": excluded, "seed": a.seed, "iters": a.iters, "lr": a.lr,
           "batch": a.batch, "patch": a.patch, "margin": a.margin, "p_cloud": a.p_cloud, "p_pos": a.p_pos,
           "pos_weight": [float(x) for x in pw], "select_metric": a.select_metric, "eval_level": a.eval_level,
           "min_prob": a.min_prob, "split": "v2", "loss": "bce_pos_weight"}
    best, bad, history = -1.0, 0, []
    for it in range(1, a.iters + 1):
        head.train()
        x, y, m = (t.to(a.device) for t in make_batch(train, sampler, base, ctx_tr, rng, a.patch, a.batch,
                                                      a.p_cloud, a.p_pos, a.margin))
        loss = change_loss(head(x), y, m, pwt)
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
        if it % 25 == 0:
            print(f"it {it:5d} loss={loss.item():.4f} ({time.time() - t0:.0f}s)", flush=True)
        if it % a.eval_every == 0 or it == a.iters:
            res = evaluate(head, sel, sel_pairs, sel_cache, a.device)
            score = select_score(res, a.select_metric)
            history.append({"iter": it, "loss": float(loss.item()), "select_score": score,
                            **{f"{c}_{t}_max_f1": res[c][t]["max_f1"] for c in res for t in TYPES}})
            print(f"--- {sel_name} it {it}: mean max-F1 {a.select_metric} = {score:.4f} | " + " ".join(
                f"{t} {res['clean'][t]['max_f1']:.3f}/{res['cloudy'][t]['max_f1']:.3f} (base {res['clean'][t]['base_argmax']['f1']:.3f})"
                for t in TYPES), flush=True)
            if np.isfinite(score) and score > best:
                best, bad = score, 0
                thr = fit_slice_thresholds(res)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                torch.save({"state_dict": head.state_dict(), "norm": base.norm, "config": cfg,
                            "base": {"state_dict": base.model.state_dict(), "config": base.cfg, "norm": base.norm},
                            "meta": {"iter": it, f"{sel_name}_score": score, "seed": a.seed, "thresholds": thr,
                                     "selection": _strip_hist(res), "warnings": warn}}, out)
                print(f"saved best ({sel_name} score {score:.4f}, thresholds {thr}) -> {out}", flush=True)
            else:
                bad += 1
                if bad >= a.patience:
                    print("early stop")
                    break
    print(f"done in {time.time() - t0:.0f}s, best {sel_name} score {best:.4f}")

    if protocol == "P2":  # val ONCE, on the checkpoint and thresholds picked on the slice
        ck = torch.load(out, map_location=a.device)
        head.load_state_dict(ck["state_dict"])
        thr = ck["meta"]["thresholds"]
        val = load_labeled_store(a.data_dir, splits["val"], a.min_prob)
        ctx_val = context_for(val, base.norm, base.cfg) if base.multi_date else None
        vkeys = sorted(val)
        vh = {k: level_mask(val[k][2].shape, i, a.eval_level) for i, k in enumerate(vkeys)}
        vres = evaluate(head, val, bench_pairs(val), base_cache(base, val, ctx_val, vh), a.device, thresholds=thr)
        print("--- val (post hoc, once) ---")
        for c in vres:
            print(c, " ".join(f"{t}: F1@slice {vres[c][t].get('at_slice_threshold', {}).get('f1', float('nan')):.3f} "
                              f"base {vres[c][t]['base_argmax']['f1']:.3f} AP {vres[c][t]['ap']:.3f}" for t in TYPES))
        summary = {"name": a.name, "config": cfg, "best_iter": ck["meta"]["iter"], "seconds": round(time.time() - t0),
                   "history": history, "thresholds": thr, "warnings": warn, "val": _strip_hist(vres)}
        os.makedirs(a.json_dir, exist_ok=True)
        with open(os.path.join(a.json_dir, f"{a.name}.json"), "w") as f:
            json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
