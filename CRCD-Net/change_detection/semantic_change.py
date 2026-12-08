"""Semantic change between two 5-class land-cover maps (Stage C). Pure numpy: no torch, no data access.

Change types (class ids come from semantics.land_cover_classifier.CLASS_NAMES, never hard-coded):
    urban_gain    non-Urban at t1 -> Urban at t2
    forest_loss   Forest at t1    -> non-Forest at t2
    water_change  Water <-> non-Water, either direction
Truth = the same transitions between the Dynamic World labels of the two dates. DW is a model, so a score is
agreement with DW change (which includes DW's own date-to-date flicker), never accuracy.

Two ways to turn a classifier's two outputs into a change map:
    argmax      transition between the argmax labels (what the shipped pipeline does)
    calibrated  per-type score from probability differences, flagged when score >= a threshold that is fit on
                the P2 selection slice (train AOIs, never val):
                    urban_gain    P2(Urban)  - P1(Urban)
                    forest_loss   P1(Forest) - P2(Forest)
                    water_change  |P2(Water) - P1(Water)|
A change head (semantics/train_change.py) gives a score per type directly; its default decision is score >= 0.5.

Scores are binned on a fixed 0.01 grid (``score_bins``) and both fitting and applying a threshold work on the
bins, so a threshold fit on one run is applied bit-exactly in another.
"""
from __future__ import annotations

from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from semantics.land_cover_classifier import CLASS_NAMES

NUM_CLASSES = len(CLASS_NAMES)
FOREST, URBAN, WATER = (CLASS_NAMES.index(n) for n in ("Forest", "Urban", "Water"))
IGNORE = 255
CHANGE_TYPES = ("urban_gain", "forest_loss", "water_change")
TYPE_CLASS = {"urban_gain": URBAN, "forest_loss": FOREST, "water_change": WATER}
N_BINS = 100  # threshold grid 0.01 .. 0.99; bin 0 holds every score < 0.01 (never flagged)
DEFAULT_BIN = N_BINS // 2  # 0.5, the default decision for change-head probabilities


# ---------------------------------------------------------------- change maps
def label_change(la: np.ndarray, lb: np.ndarray) -> Dict[str, np.ndarray]:
    """Transitions between two class maps (DW labels or argmax predictions). 255 entries must be masked by the
    caller (see ``labelled_both``); here they count as 'not that class'."""
    return {"urban_gain": (la != URBAN) & (lb == URBAN),
            "forest_loss": (la == FOREST) & (lb != FOREST),
            "water_change": (la == WATER) != (lb == WATER)}


def labelled_both(la: np.ndarray, lb: np.ndarray) -> np.ndarray:
    return (la != IGNORE) & (lb != IGNORE)


def prob_scores(pa: np.ndarray, pb: np.ndarray, channels: Optional[Dict[int, int]] = None) -> Dict[str, np.ndarray]:
    """Probabilities at t1 and t2 -> per-type change score in [-1, 1] (water: [0, 1]). The last axis holds all 5
    classes, or only some of them with `channels` = {class id: index on the last axis}."""
    ch = channels or {c: c for c in range(NUM_CLASSES)}
    u, f, w = ch[URBAN], ch[FOREST], ch[WATER]
    return {"urban_gain": pb[..., u] - pa[..., u],
            "forest_loss": pa[..., f] - pb[..., f],
            "water_change": np.abs(pb[..., w] - pa[..., w])}


def score_bins(s: np.ndarray) -> np.ndarray:
    """Scores -> int16 bins on the 0.01 grid (s < 0.01 -> 0, s >= 0.99 -> 99). Flag(threshold bin j) = bin >= j."""
    b = np.floor(np.clip(np.nan_to_num(s, nan=0.0), 0.0, 1.0) * N_BINS + 1e-6)
    return np.clip(b, 0, N_BINS - 1).astype(np.int16)


def flag(bins: np.ndarray, thr_bin: int) -> np.ndarray:
    return bins >= int(thr_bin)


# ---------------------------------------------------------------- counts and scores
def counts(pred: np.ndarray, truth: np.ndarray, mask: np.ndarray) -> List[int]:
    """[tp, fp, fn, tn] over mask."""
    p, t = pred[mask], truth[mask]
    tp = int(np.count_nonzero(p & t))
    fp = int(np.count_nonzero(p & ~t))
    fn = int(np.count_nonzero(~p & t))
    return [tp, fp, fn, int(p.size - tp - fp - fn)]


def prf(c) -> Dict[str, float]:
    """Precision, recall, F1 and area ratio (predicted / true change area) from [tp, fp, fn, tn] (any leading
    dims, last axis = 4). NaN where undefined (no predicted / no true / no change at all)."""
    c = np.asarray(c, dtype=np.float64)
    tp, fp, fn = c[..., 0], c[..., 1], c[..., 2]
    with np.errstate(invalid="ignore", divide="ignore"):
        p = np.where(tp + fp > 0, tp / (tp + fp), np.nan)
        r = np.where(tp + fn > 0, tp / (tp + fn), np.nan)
        f1 = np.where(2 * tp + fp + fn > 0, 2 * tp / (2 * tp + fp + fn), np.nan)
        ratio = np.where(tp + fn > 0, (tp + fp) / (tp + fn), np.nan)
    if c.ndim == 1:
        return {"precision": float(p), "recall": float(r), "f1": float(f1), "area_ratio": float(ratio)}
    return {"precision": p, "recall": r, "f1": f1, "area_ratio": ratio}


def f1_of(c) -> np.ndarray:
    return prf(c)["f1"]


# ---------------------------------------------------------------- threshold calibration
def histogram(bins: np.ndarray, truth: np.ndarray, mask: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """(pos, neg) counts per score bin over mask."""
    b, t = bins[mask].astype(np.int64), truth[mask]
    return (np.bincount(b[t], minlength=N_BINS).astype(np.int64),
            np.bincount(b[~t], minlength=N_BINS).astype(np.int64))


def curve(pos, neg) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """TP, FP, FN for every threshold bin j (flag = bin >= j), j = 0 .. N_BINS-1."""
    pos, neg = np.asarray(pos, np.int64), np.asarray(neg, np.int64)
    tp = np.cumsum(pos[::-1])[::-1]
    fp = np.cumsum(neg[::-1])[::-1]
    return tp, fp, pos.sum() - tp


def fit_threshold(pos, neg, min_bin: int = 1) -> Dict:
    """Threshold bin (>= min_bin) maximising pooled F1. Ties -> the lowest threshold. Returns the F1 curve too."""
    tp, fp, fn = curve(pos, neg)
    with np.errstate(invalid="ignore", divide="ignore"):
        f1 = np.where(2 * tp + fp + fn > 0, 2 * tp / np.maximum(2 * tp + fp + fn, 1), np.nan)
    cand = f1[min_bin:]
    if not np.isfinite(cand).any() or int(np.asarray(pos).sum()) == 0:
        return {"bin": None, "tau": None, "f1": float("nan"), "n_pos": int(np.asarray(pos).sum()), "f1_curve": []}
    j = int(np.nanargmax(cand)) + min_bin
    c = [int(tp[j]), int(fp[j]), int(fn[j]), 0]
    s = prf(c)
    return {"bin": j, "tau": j / N_BINS, "f1": s["f1"], "precision": s["precision"], "recall": s["recall"],
            "n_pos": int(np.asarray(pos).sum()), "f1_curve": [None if not np.isfinite(x) else round(float(x), 4) for x in f1]}


def average_precision(pos, neg) -> float:
    """Step-wise average precision over the bin thresholds (threshold-free ranking quality of a score)."""
    tp, fp, _ = curve(pos, neg)
    npos = int(np.asarray(pos).sum())
    if npos == 0:
        return float("nan")
    with np.errstate(invalid="ignore", divide="ignore"):
        prec = np.where(tp + fp > 0, tp / np.maximum(tp + fp, 1), 1.0)
    rec = tp / npos
    rec_next = np.append(rec[1:], 0.0)  # thresholds increase with j, so recall decreases
    return float(np.sum((rec - rec_next) * prec))


# ---------------------------------------------------------------- date pairs and fractions
def date_pairs(dates: Sequence[str], kinds: Iterable[str] = ("first_last", "consecutive")) -> List[Tuple[str, str, List[str]]]:
    """Unique (t1, t2, kinds) pairs, t1 < t2. With two dates the single pair is both first_last and consecutive."""
    ds = sorted(dates)
    out: Dict[Tuple[str, str], List[str]] = {}
    if len(ds) < 2:
        return []
    kinds = list(kinds)
    if "first_last" in kinds:
        out.setdefault((ds[0], ds[-1]), []).append("first_last")
    if "consecutive" in kinds:
        for a, b in zip(ds[:-1], ds[1:]):
            out.setdefault((a, b), []).append("consecutive")
    return [(a, b, k) for (a, b), k in sorted(out.items())]


def class_fraction(cls_map: np.ndarray, c: int, mask: np.ndarray) -> float:
    n = int(mask.sum())
    return float(np.count_nonzero(cls_map[mask] == c) / n) if n else float("nan")


def transition_counts(ca: np.ndarray, cb: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """(5, 5) counts of (class at t1, class at t2) over mask; rows = t1."""
    a, b = ca[mask].astype(np.int64), cb[mask].astype(np.int64)
    ok = (a < NUM_CLASSES) & (b < NUM_CLASSES)
    return np.bincount(a[ok] * NUM_CLASSES + b[ok], minlength=NUM_CLASSES**2).reshape(NUM_CLASSES, NUM_CLASSES)


def top_transitions(tc: np.ndarray, k: int = 3) -> List[Tuple[str, float]]:
    tot = tc.sum()
    if tot == 0:
        return []
    order = np.argsort(tc.ravel())[::-1][:k]
    return [(f"{CLASS_NAMES[i // NUM_CLASSES]}->{CLASS_NAMES[i % NUM_CLASSES]}", float(tc.ravel()[i] / tot)) for i in order]


def magnitude(clf_delta: float, dw_delta: float) -> Dict[str, Optional[float]]:
    """Sign agreement and magnitude ratio of a classifier change estimate against DW's."""
    ok = np.isfinite(clf_delta) and np.isfinite(dw_delta)
    return {"sign_agrees": bool(ok and np.sign(clf_delta) == np.sign(dw_delta) and dw_delta != 0),
            "ratio": float(clf_delta / dw_delta) if ok and abs(dw_delta) > 1e-9 else None}
