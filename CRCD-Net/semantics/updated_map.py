"""The land-cover map of ground under a cloud: the last known maps, corrected by what can be seen today.

Dynamic World has already mapped the same place on its other clear dates, and most ground keeps its class for years. A map
that starts from nothing, as our classifier's does, throws that away: on validation it agrees with today's Dynamic World
less well than last time's Dynamic World does. So the map of a hidden pixel starts here from the old maps, and the
classifier only corrects them:

    score(class) = log(mean of the old maps' probabilities, nearer dates counting more)
                   + 0.1 x log P(class | the filled image)  + 0.1 x log P(class | radar, the gap left open)

The classifier's two readings make different mistakes, so both are used: the filled image looks like the other dates, the
radar image is today's. The constants were chosen on the four selection sites, never on validation.

What to keep in mind: the scores are agreement with Dynamic World, and copying its old maps also copies its habits, right or
wrong. Where the old maps include later dates, today's evidence adds almost nothing to them; with earlier dates only it adds
0.07 mIoU. And it is no change detector: of the ground that changed it finds about a quarter with all dates, a tenth with
earlier ones only. Post hoc (December 2026), never scored on the study's test sites. Numbers: docs/experiments.md T.10 and
T.11; scoring: evaluation/multidate_eval.py map.
"""
from __future__ import annotations

import warnings
from typing import Optional, Sequence

import numpy as np

FADE_YEARS = 2.0  # a map that is two years further away counts 1/e as much
FLOOR = 0.02  # added to the old probabilities, so that no class is ever ruled out
WEIGHT = 0.1  # of each reading by the classifier
NUM_CLASSES = 5


def known_probs(aoi: str, date: str, valid: np.ndarray, data_dir: str = "data") -> Optional[np.ndarray]:
    """(H, W, 5) Dynamic World probabilities of the five classes at a date, NaN where it has none; None without a file."""
    from semantics.dw_labels import load_dw_probs, merge_probs

    p = load_dw_probs(aoi, date, data_dir)
    if p is None or p.shape[:2] != valid.shape:
        return None
    m = merge_probs(np.nan_to_num(p))
    return np.where((valid & (m.sum(-1) >= 0.5))[..., None], m, np.nan).astype(np.float32)


def old_map(probs: Sequence[np.ndarray], years: Sequence[float]) -> np.ndarray:
    """(H, W, 5) mean of the old maps' probabilities, each weighted by exp(-years apart / 2); NaN where none has any."""
    if not len(probs):
        raise ValueError("no old map to start from")
    w = np.exp(-np.abs(np.asarray(years, np.float64)) / FADE_YEARS)
    p = np.stack(probs).astype(np.float64)
    known = ~np.isnan(p[..., 0]) * w[:, None, None]
    total = known.sum(0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        out = (np.nan_to_num(p) * known[..., None]).sum(0) / total[..., None]
    return np.where(total[..., None] > 0, out, np.nan).astype(np.float32)


def _log_softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(-1, keepdims=True)
    return z - np.log(np.exp(z).sum(-1, keepdims=True))


def updated_map(old: np.ndarray, *readings: np.ndarray, weight: float = WEIGHT) -> np.ndarray:
    """(H, W, 5) probabilities from the old map and the classifier's readings (logits, (H, W, 5) each).

    Where no old map knows the ground, the readings decide alone."""
    s = np.log(np.where(np.isnan(old), 1 / NUM_CLASSES, old) + FLOOR)
    for z in readings:
        s = s + weight * _log_softmax(np.asarray(z, np.float64))
    return np.exp(_log_softmax(s)).astype(np.float32)
