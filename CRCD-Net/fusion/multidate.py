"""Fill a cloud gap from the radar image and the same place's OTHER dates. No training: everything is fitted inside the scene.

The study's fusion networks see one date only: the radar image and what is still visible around the cloud. Almost every
place also has older or newer clear images, and most of the ground in them has not changed. This fill uses them:

1. On the pixels that are still visible, a ridge regression learns how today's four bands follow from the other dates'
   optical bands (raw and slightly blurred, plus products of the nearest date's bands) and from the radar images of all dates.
2. The same regression predicts the hidden pixels.
3. What it gets wrong on the visible pixels is spread into the gap with a wide Gaussian and added, so the fill meets its
   surroundings without a step.

`robust=True` adds one thing for real clouds. Around them the "visible" ground lies under thin haze or in the edge of a
shadow, and a plain fit carries that veil into the gap. So the fit is repeated: visible pixels whose neighbourhood is much
brighter or darker than the regression expects count less, down to not at all (`clear_weights`). A drawn cloud on a clear
image has no veil, and there the two fits score the same to within 0.1 dB on average. The web app always uses it.

`near` takes images from the same days as today's, cloudy ones too. They show the ground in today's light, season and
water level, which dates years away cannot: where one of them is open, the fill comes about 3 dB closer. That holds for
images up to NEAR_DAYS away and is gone after two months. A hidden pixel uses the old dates and all of these images that
show it.

Because the fit uses only the scene itself, there is nothing that could fail to carry over to a new region. What it
cannot know is a change that radar does not show: ground that changed under the cloud tends to look like the other dates.

It can also say beforehand how good it probably is (`expected_psnr`): as far as the regression misses the ground it can
see, about so far it misses the ground it cannot. That needs no true image, so it works on a cloud nobody can look under.

Post hoc (December 2026): not part of the pre-registered study and never scored on its test sites. Numbers:
docs/experiments.md section T; scoring: evaluation/multidate_eval.py.
"""
from __future__ import annotations

from datetime import date as _date
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import gaussian_filter

SAR_SMOOTH = 1.5  # px, takes the speckle down before the regression
OPT_LOW = 2.5  # px, the blurred copy of each other date
SAR_LOW = 4.0  # px, the wide copy of today's radar image
RESIDUAL_SIGMA = 12.0  # px, as in the study's Gaussian fill
RIDGE = 1e-3
MIN_VISIBLE = 200  # pixels; with fewer the regression is not fitted
NEAR_DAYS = 10  # how far from today an image may be to count as a neighbour (docs/experiments.md T.17)
MIN_SHARED = 2000  # pixels that neighbours must share with today's visible ground; with fewer one of them is left out
OWN_SHARE = 0.01  # of the gap: ground that shows on a rarer set of dates than this is filled from fewer of them
HAZE_SIGMA = 2.0  # px: haze is wide, a new roof is not, so the misfit is averaged over a neighbourhood before it is judged
HAZE_CUT = 2.5  # robust standard deviations of that misfit from which on a visible pixel does not count ...
HAZE_FLOOR = 0.015  # ... but never less than this much reflectance, so that a clean scene keeps all of its ground
HAZE_ROUNDS = 3
SCALE = 0.5  # reflectance at which errors are clipped and PSNR has its peak, as in the study's scores
OPTIMISM_DB = 0.4  # the fill is a little better on the ground it was fitted to: median over 414 drawn clouds on 25 training sites
MARGIN_DB = 2.5  # and there nine in ten of the expected values lay this close to the true ones
SHARED_DAYS = 90  # a clear date is a composite over 45 days either side: nearer dates can share the same photos

Scene = Tuple[np.ndarray, np.ndarray, np.ndarray]  # s1 (H, W, 2) dB, s2 (H, W, 4) reflectance, valid (H, W) bool


def day_number(d: str) -> int:
    return _date.fromisoformat(d).toordinal()


def other_dates(dates: Sequence[str], current: str, past_only: bool = False, exclude: Sequence[str] = (),
                min_gap: int = 0) -> List[str]:
    """The other dates of a place, nearest in time first (ties: the earlier one). `past_only` keeps what was already
    known on the day; `exclude` takes out dates that must not be seen, e.g. the clear image a fill is checked against;
    `min_gap` takes out dates within that many days (SHARED_DAYS when a fill is scored against today's composite)."""
    d0 = day_number(current)
    keep = [d for d in dates if d != current and d not in exclude and (not past_only or d < current)
            and (not min_gap or abs(day_number(d) - d0) > min_gap)]
    return sorted(keep, key=lambda d: (abs(day_number(d) - d0), d))


def _blur(a: np.ndarray, sigma: float) -> np.ndarray:
    return gaussian_filter(a.astype(np.float32), (sigma, sigma, 0))


def spread(field: np.ndarray, known: np.ndarray, sigma: float = RESIDUAL_SIGMA, weight: Optional[np.ndarray] = None) -> np.ndarray:
    """(H, W, C) field known on some pixels -> everywhere, as a Gaussian-weighted mean of the known pixels, each counted
    with its `weight` (H, W) if one is given.

    The result is smooth over `sigma` pixels, so it is computed on blocks of about a third of that and interpolated:
    16 times fewer pixels at the default sigma, and the same fill to within 0.01 dB."""
    b = max(1, int(sigma // 3))
    h, w, c = field.shape
    gh, gw = -(-h // b), -(-w // b)
    z = np.concatenate([np.where(known[..., None], field, 0), known[..., None]], -1).astype(np.float32)
    if weight is not None:
        z *= weight[..., None].astype(np.float32)
    z = np.pad(z, ((0, gh * b - h), (0, gw * b - w), (0, 0))).reshape(gh, b, gw, b, c + 1).mean((1, 3))
    z = gaussian_filter(z, (sigma / b, sigma / b, 0))
    rest = np.average(field[known], axis=0, weights=None if weight is None else weight[known]) if known.any() else np.zeros(c)
    g = np.where(z[..., -1:] > 1e-3, z[..., :-1] / np.maximum(z[..., -1:], 1e-6), rest).astype(np.float32)
    for axis, n in ((0, h), (1, w)):  # linear interpolation between block centres
        at = np.clip((np.arange(n) - (b - 1) / 2) / b, 0, g.shape[axis] - 1)
        lo = np.minimum(at.astype(int), max(g.shape[axis] - 2, 0))
        t = (at - lo).astype(np.float32).reshape((-1, 1, 1) if axis == 0 else (1, -1, 1))
        g = np.take(g, lo, axis) * (1 - t) + np.take(g, np.minimum(lo + 1, g.shape[axis] - 1), axis) * t
    return g


def date_layers(s1: np.ndarray, s2: np.ndarray, valid: np.ndarray) -> Dict[str, np.ndarray]:
    """What the regression needs of one date; does not depend on the cloud, so it can be kept. Pixels without data take
    the mean of the date, so that the blurs do not smear the -9999 marker over their neighbours."""
    v = valid[..., None]
    fill = lambda a: np.where(v, a, a[valid].mean(0) if valid.any() else 0).astype(np.float32)  # noqa: E731
    s1, s2 = fill(s1), fill(s2)
    return {"s2": s2, "s2_low": _blur(s2, OPT_LOW), "s1": _blur(s1, SAR_SMOOTH), "s1_low": _blur(s1, SAR_LOW), "valid": valid}


def _design(now: Dict[str, np.ndarray], refs: List[Dict[str, np.ndarray]], fit: np.ndarray, use_sar: bool) -> np.ndarray:
    """(H * W, features + 1) standardised on the pixels of the fit, with a constant as the last column."""
    parts = [r["s2"] for r in refs] + [r["s2_low"] for r in refs]
    if use_sar:
        parts += [now["s1"], now["s1_low"]] + [r["s1"] for r in refs]
    x = np.concatenate(parts, -1).reshape(fit.size, -1)
    f = fit.ravel()
    mu, sd = x[f].mean(0), x[f].std(0) + 1e-6
    x = np.clip((x - mu) / sd, -8, 8)
    near = x[:, :4]  # the nearest date's bands: their squares and products let the relation bend
    cross = np.stack([near[:, a] * near[:, b] for a in range(4) for b in range(a, 4)], 1)
    return np.concatenate([x, np.clip(cross, -8, 8), np.ones((len(x), 1), np.float32)], 1).astype(np.float32)


def _ridge(x: np.ndarray, y: np.ndarray, fit: np.ndarray, lam: float, weight: Optional[np.ndarray] = None) -> np.ndarray:
    a, b = x[fit.ravel()].astype(np.float64), y[fit].astype(np.float64)
    u = np.ones(len(a)) if weight is None else weight[fit].astype(np.float64)
    reg = lam * u.sum() * np.eye(a.shape[1])
    reg[-1, -1] = 0
    at = (a * u[:, None]).T
    w = np.linalg.solve(at @ a + reg, at @ b)
    return (x @ w.astype(np.float32)).reshape(y.shape)


def _median(v: np.ndarray, w: np.ndarray) -> float:
    order = np.argsort(v)
    c = np.cumsum(w[order])
    return float(v[order][np.searchsorted(c, c[-1] / 2)])


def clear_weights(misfit: np.ndarray, fit: np.ndarray, weight: Optional[np.ndarray] = None, sigma: float = HAZE_SIGMA,
                  cut: float = HAZE_CUT, floor: float = HAZE_FLOOR) -> np.ndarray:
    """(H, W) in 0..1: how far each pixel of the fit looks like clear ground. `misfit` is today's image minus the fit.

    Haze and shadow move the three visible bands together and over many pixels, so what is judged is their mean over a
    small neighbourhood of fit pixels: Tukey's weight around its median, zero from `cut` robust standard deviations on
    (at least `floor`)."""
    known = fit.astype(np.float32)
    near = gaussian_filter(np.where(fit, misfit[..., :3].mean(-1), 0).astype(np.float32), sigma) / np.maximum(gaussian_filter(known, sigma), 1e-3)
    v, w = near[fit], np.ones(int(fit.sum())) if weight is None else weight[fit]
    mid = _median(v, w)
    sd = 1.4826 * _median(np.abs(v - mid), w)
    out = np.zeros(fit.shape, np.float32)
    out[fit] = np.maximum(1 - ((v - mid) / max(cut * sd, floor)) ** 2, 0) ** 2
    return out


def expected_psnr(misfit: Optional[float]) -> Optional[float]:
    """The PSNR a fill probably reaches on the hidden pixels, told from its `misfit` on the visible ones (regression_fill's
    `info`). How often it is right: docs/experiments.md T.15."""
    return None if not misfit else float(10 * np.log10(SCALE ** 2 / misfit) - OPTIMISM_DB)


def _groups(refs: List[Dict[str, np.ndarray]], near: Sequence[Dict[str, np.ndarray]], visible: np.ndarray, need: np.ndarray):
    """[(pixels of `need`, the dates they are filled from, pixels to fit on)]: all dates that show a pixel, those of `near`
    first. If these and today share too little ground to fit to, the last of `near` (the cloudiest) is left out, then the
    next. A set of dates that is rare (OWN_SHARE) takes the regression of the largest set inside it: clouds and gaps cut
    several dates into dozens of sets, most of them a few pixels large."""
    every = [*near, *refs]
    code = sum((r["valid"].astype(int) << i for i, r in enumerate(every)), np.zeros(visible.shape, int))
    codes, size = np.unique(code[need], return_counts=True)
    fit, where = {}, {}
    for n, c in sorted(zip(size, codes), reverse=True):  # the largest first
        use = tuple(i for i in range(len(every)) if c >> i & 1)
        inside = [u for u in fit if set(u) <= set(use)] if n < OWN_SHARE * need.sum() else []
        if inside:
            use = max(inside, key=len)
        while use and use not in fit:
            shared = np.logical_and.reduce([visible] + [every[i]["valid"] for i in use])
            fresh = [i for i in use if i < len(near)]
            if shared.sum() >= (MIN_SHARED if fresh else MIN_VISIBLE):
                fit[use] = shared
            else:
                use = tuple(i for i in use if i != fresh[-1]) if fresh else ()
        if use:
            where[use] = where.get(use, False) | (need & (code == c))
    return [(where[u], [every[i] for i in u], fit[u]) for u in fit]


def regression_fill(s2: np.ndarray, visible: np.ndarray, now: Dict[str, np.ndarray], refs: List[Dict[str, np.ndarray]],
                    fallback: Optional[np.ndarray] = None, use_sar: bool = True, lam: float = RIDGE,
                    sigma: float = RESIDUAL_SIGMA, robust: bool = False, info: Optional[Dict] = None,
                    near: Sequence[Dict[str, np.ndarray]] = (), need: Optional[np.ndarray] = None) -> Tuple[np.ndarray, np.ndarray]:
    """-> (fill (H, W, 4) in reflectance, filled (H, W) bool: where at least one other date had data).

    s2       today's optical image; only the pixels in `visible` are read
    now      date_layers of today (only its radar layers are read)
    refs     date_layers of the other dates, nearest first
    fallback value for pixels that no other date covers (default: the study's Gaussian fill)
    robust   let visible pixels that look like haze or shadow count less (see the top of this file)
    info     a dict that receives `misfit`: the regression's mean squared error on the visible pixels, all counted alike
             (None if nothing could be fitted); expected_psnr reads it
    near     date_layers of images taken within NEAR_DAYS of today, the clearest first; `valid` leaves out their clouds
    need     True where the fill is wanted (default: everywhere); the rest keeps the fallback and saves its regressions

    Dates may have holes. Pixels are grouped by which dates cover them, and each group gets its own regression from
    exactly those dates."""
    visible = np.asarray(visible, bool)
    y = np.where(visible[..., None], s2, 0).astype(np.float32)
    out = spread(y, visible) if fallback is None else np.asarray(fallback, np.float32).copy()
    done = np.zeros(visible.shape, bool)
    misses = []  # (hidden pixels that a group fills, its squared error on the visible ones)
    if info is not None:
        info["misfit"] = None
    if visible.sum() < MIN_VISIBLE:
        return np.clip(out, 0, None), done
    for here, use, fit in _groups(refs, near, visible, np.ones(visible.shape, bool) if need is None else need):
        x, w = _design(now, use, fit, use_sar), None
        for _ in range(HAZE_ROUNDS if robust else 0):
            w = clear_weights(y - _ridge(x, y, fit, lam, w), fit, w)
        p = _ridge(x, y, fit, lam, w)
        if info is not None:
            misses.append((int((here & ~visible).sum()), float(((np.clip(p[fit], 0, SCALE) - np.clip(y[fit], 0, SCALE)) ** 2).mean())))
        p = p + spread(y - p, fit, sigma, w)
        out[here], done[here] = p[here], True
    if sum(n for n, _ in misses):
        info["misfit"] = float(np.average([m for _, m in misses], weights=[n for n, _ in misses]))
    return np.clip(out, 0, None), done


def multidate_fill(scene: Scene, others: List[Scene], hide: np.ndarray, near: Sequence[Tuple[np.ndarray, np.ndarray]] = (),
                   **kw) -> Tuple[np.ndarray, np.ndarray]:
    """One call from raw arrays: today's scene, the other dates' scenes (nearest first), True where cloud hides today.
    near: (s2, open ground) of images from the same days, the clearest first; today's radar image stands for theirs.
    Only the hidden pixels are filled from the other dates."""
    s1, s2, valid = scene
    hide = np.asarray(hide, bool)
    return regression_fill(s2, ~hide & valid, date_layers(s1, np.zeros_like(s2), valid), [date_layers(*o) for o in others],
                           near=[date_layers(s1, x, ok & valid) for x, ok in near], need=hide, **kw)
