"""Where a place changed between its first and its last date, how likely that is, and since when.

The hand-set rules in this folder compare one land-cover map with another and call every pixel whose class differs
"changed". Most of those pixels only changed their label: each map is right about four times in five, so two of them
disagree far more often than the ground does. This module reads all dates together instead:

1. A trained classifier gives every pixel five class probabilities on each date. The web app averages those of two that were
   trained differently (section X.3).
2. Two stories are compared for the pixel: "one class on all dates" and "one class up to some date, another one from then
   on". `story` is how much better the second explains the dates (a difference of log-likelihoods). A label that flips once
   and flips back explains little, so it scores low. What counts is the mean over the neighbourhood, 20 m wide.
3. Two more signs are read from the images, not from the maps. `optical`: how far the last image is from what the first one
   leads to expect, by a regression fitted inside the scene. `radar`: how far the radar signal moved. Both are counted in
   units of the scene's own usual difference, so another season or another light does not count as a change.
4. Four fixed numbers turn the three signs into a likelihood. They were fitted on the 25 training sites, each read by a
   classifier that had never seen the site's region, to the question "does Dynamic World's class differ too?". Two
   classifiers read together have four numbers of their own (`PAIR`).

A swap between crops and trees is the kind to doubt. Orchards, plantations and scrub lie between the two classes, and of the
ground that seemed to swap in a region new to the classifier only about a quarter had on Dynamic World's maps, however strong
the evidence. `swaps=False` leaves them out: where the better story is such a swap its evidence does not count and the pixel is
told as one class throughout, so less is shown and nothing is added. Where the classifier knows the region most swaps were right, so the web app counts them on the
study's sites and leaves them out at first anywhere else (section AB).

So the likelihood means: of pixels like this one, that share also changed class on Dynamic World's maps. It is agreement
with Dynamic World, not ground truth, and Dynamic World's own labels flicker as well. What was measured, and on which sites:
docs/experiments.md sections V, X.3 and AB; scoring: evaluation/change_story_eval.py. Post hoc (December 2026), never scored on
the study's test sites.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import gaussian_filter

from fusion import multidate as MD
from semantics.land_cover_classifier import CLASS_NAMES

FOREST, FARMLAND = CLASS_NAMES.index("Forest"), CLASS_NAMES.index("Agriculture")
FLOOR = 0.01  # added to every class probability, so that one confident mistake cannot decide a story alone
CEILING = 3.0  # one pixel's evidence counts up to here
WIDTH = 2.0  # px: the Gaussian neighbourhood over which the evidence is averaged
SIGNAL_WIDTH = 1.5  # px: the same for the two image differences
OFFSET = 0.05  # added to the image differences before their logarithm
WEIGHTS = {"base": -3.181, "story": 1.366, "optical": 0.184, "radar": 0.145}  # one recipe: logs/change_story/training.json
PAIR = {"base": -3.287, "story": 1.817, "optical": 0.182, "radar": 0.133}  # two recipes, half each: training_b0_s1.json
BARS = {"more": 0.15, "balanced": 0.30, "surer": 0.50}  # how likely a pixel must be to be shown; the page offers all three
MIN_PIXELS = 15  # a hotspot is at least this large (0.15 ha), as with the rules


def _blur(a: np.ndarray, sigma: float) -> np.ndarray:
    return gaussian_filter(a.astype(np.float32), (sigma, sigma) + (0,) * (a.ndim - 2))


def _near(a: np.ndarray, valid: np.ndarray, sigma: float) -> np.ndarray:
    """Gaussian mean of the valid pixels around each pixel."""
    return _blur(np.where(valid, a, 0), sigma) / np.maximum(_blur(valid, sigma), 1e-3)


def read_story(probs: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(T, H, W, K) class probabilities, oldest first -> (score, step, before, after), each (H, W).

    score         log-likelihood of the best story with one switch minus that of the best story without; 0 or more
    step          the first date of the new class (1..T-1); 0 where no switch explains the dates better
    before, after the classes of the better story; the same class where nothing switched"""
    lp = np.log(np.asarray(probs, np.float32) + FLOOR)
    t = len(lp)
    if t < 2:
        raise ValueError("a change needs at least two dates")
    total = np.cumsum(lp, 0)
    stay = total[-1].max(-1)
    best, step = stay.copy(), np.zeros(stay.shape, np.int16)
    before = total[-1].argmax(-1).astype(np.int16)
    after = before.copy()
    for k in range(1, t):
        a, b = total[k - 1], total[-1] - total[k - 1]
        s = a.max(-1) + b.max(-1)
        better = s > best + 1e-4
        best = np.where(better, s, best)
        step[better] = k
        before[better], after[better] = a.argmax(-1)[better], b.argmax(-1)[better]
    return best - stay, step, before, after


def is_swap(before: np.ndarray, after: np.ndarray) -> np.ndarray:
    """Where the two classes are crops and trees, in either order."""
    return ((before == FOREST) & (after == FARMLAND)) | ((before == FARMLAND) & (after == FOREST))


def _in_units_of_the_scene(a: np.ndarray, valid: np.ndarray) -> np.ndarray:
    return a / (float(np.median(a[valid])) + 1e-6)


def optical_change(first: Dict[str, np.ndarray], last: Dict[str, np.ndarray], valid: np.ndarray) -> np.ndarray:
    """(H, W): how far the last optical image is from what the first one leads to expect; 1 is usual for this scene.

    The regression is the multi-date fill's (fusion/multidate.py), without radar: it learns how the first image's bands
    turn into the last one's, and pixels that do not follow count less in the fit."""
    expected, _ = MD.regression_fill(last["s2"], valid, last, [first], use_sar=False, robust=True)
    return _in_units_of_the_scene(np.abs(_blur(last["s2"] - expected, SIGNAL_WIDTH)).mean(-1), valid)


def radar_change(first: Dict[str, np.ndarray], last: Dict[str, np.ndarray], valid: np.ndarray) -> np.ndarray:
    """(H, W): how far the radar signal (VV and VH, in dB) moved, apart from what the whole scene did; 1 is usual."""
    d = _blur(last["s1"], SIGNAL_WIDTH) - _blur(first["s1"], SIGNAL_WIDTH)
    return _in_units_of_the_scene(np.abs(d - np.median(d[valid], 0)).mean(-1), valid)


def signs(story: np.ndarray, optical: np.ndarray, radar: np.ndarray) -> np.ndarray:
    """The three numbers per pixel that the likelihood is made of, (..., 3)."""
    return np.stack([story, np.log(optical + OFFSET), np.log(radar + OFFSET)], -1)


def likelihood(x: np.ndarray, weights: Optional[Dict[str, float]] = None) -> np.ndarray:
    w = weights or WEIGHTS
    z = w["base"] + x @ np.array([w["story"], w["optical"], w["radar"]], np.float32)
    return (1 / (1 + np.exp(-z))).astype(np.float32)


@dataclass
class ChangeStory:
    """What is known about each pixel; every map is (H, W), and only `valid` pixels mean something."""

    likelihood: np.ndarray  # 0..1
    step: np.ndarray  # index of the first date with the new class, 0: no switch
    before: np.ndarray
    after: np.ndarray
    story: np.ndarray  # the neighbourhood's mean evidence for a switch
    optical: np.ndarray  # 1 is usual for this scene
    radar: np.ndarray
    valid: np.ndarray
    aside: np.ndarray  # a swap between crops and trees that was left out; told as one class throughout
    every: np.ndarray  # how likely a change would be if those counted too

    @property
    def own(self) -> np.ndarray:
        """Where the pixel itself has a switch that counts."""
        return self.step > 0


def read_changes(images: Sequence[Tuple[np.ndarray, np.ndarray]], probs: np.ndarray, valid: np.ndarray,
                 weights: Optional[Dict[str, float]] = None, swaps: bool = True) -> ChangeStory:
    """images: (s1 (H, W, 2) dB, s2 (H, W, 4) reflectance) per date, oldest first; probs: (T, H, W, 5); valid: seen on
    every date; swaps: False leaves out those between crops and trees."""
    score, step, before, after = read_story(probs)
    score, aside = np.minimum(score, CEILING), valid & is_swap(before, after) & (not swaps)
    first, last = (MD.date_layers(s1, s2, valid) for s1, s2 in (images[0], images[-1]))
    optical, radar = optical_change(first, last, valid), radar_change(first, last, valid)

    def read(evidence):
        near = _near(evidence, valid, WIDTH)
        return near, np.where(valid, likelihood(signs(near, optical, radar), weights), 0).astype(np.float32)

    story, every = read(score)
    p = every
    if aside.any():
        story, p = read(np.where(aside, 0, score))
        once = np.log(np.asarray(probs, np.float32) + FLOOR).sum(0).argmax(-1)
        before, after, step = (np.where(aside, x, y).astype(np.int16) for x, y in ((once, before), (once, after), (0, step)))
    return ChangeStory(p, step, before, after, story, optical, radar, valid, aside, every)


@dataclass
class Patch:
    """Neighbouring pixels that probably changed."""

    rank: int
    box: Tuple[int, int, int, int]  # first row, first column, last row, last column
    centre: Tuple[int, int]
    pixels: int
    likelihood: float  # mean over its pixels
    expected: float  # the sum: how many of its pixels probably changed
    before: int
    after: int
    share: float  # of its pixels with a switch of their own, the share with exactly these two classes
    step: int  # the first date with the new class
    optical: float
    radar: float


def patches(c: ChangeStory, least: float, min_pixels: int) -> Tuple[List[Patch], np.ndarray]:
    """Regions of touching pixels with a likelihood of `least` or more, the largest expected change first, and their
    label map (0: none, else the rank)."""
    from skimage import measure

    label = measure.label(c.valid & (c.likelihood >= least), connectivity=2)
    found = []
    for r in measure.regionprops(label):
        if r.area < min_pixels:
            continue
        at = tuple(r.coords.T)
        moved = c.own[at]
        if not moved.any():
            continue
        pair = c.before[at][moved].astype(int) * 16 + c.after[at][moved]
        kinds, n = np.unique(pair, return_counts=True)
        top = kinds[n.argmax()]
        step = np.bincount(c.step[at][moved][pair == top]).argmax()
        p = c.likelihood[at]
        found.append((r.label, Patch(0, (r.bbox[0], r.bbox[1], r.bbox[2] - 1, r.bbox[3] - 1), (int(r.centroid[0]), int(r.centroid[1])),
                                     int(r.area), float(p.mean()), float(p.sum()), int(top // 16), int(top % 16),
                                     float(n.max() / n.sum()), int(step), float(c.optical[at].mean()), float(c.radar[at].mean()))))
    found.sort(key=lambda x: -x[1].expected)
    ranks = np.zeros(label.max() + 1, np.int32)
    for i, (k, patch) in enumerate(found, 1):
        patch.rank = i
        ranks[k] = i
    return [p for _, p in found], ranks[label]


def named(c: ChangeStory, spots: Sequence[Patch], rank: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(before, after, step) of every pixel as it is told: its own switch, or its hotspot's where it is shown for its
    neighbours' sake; step 0 where there is neither. `spots` and `rank` are what `patches` gives."""
    of = lambda f: np.array([0, *(getattr(s, f) for s in spots)], np.int16)[rank]  # noqa: E731
    return tuple(np.where(c.own, getattr(c, f), of(f)) for f in ("before", "after", "step"))
