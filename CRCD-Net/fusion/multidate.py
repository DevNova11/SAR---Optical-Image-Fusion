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

`curved=True` lets the relation bend. From one season to another the bands do not follow a straight line: fields turn green
while forest and roofs stay as they are. So the regression also gets a few hundred smooth curves of its inputs, and its
answer is averaged with that of small decision trees fitted to the same pixels. Where too little ground is visible to learn
a curve from, the fit stays straight. The web app fills this way: +0.36 dB at 24 places it had never seen (section AD).
   Curves would also bend around haze if they could. So they are not told where a pixel lies; with `robust` the haze gets
inputs of its own instead, two curves that fade with the distance to the gap. What the visible ground has too much of near
the gap goes there and is left out of the fill. What still stands out counts less, as above, but judged by the blue band
alone: haze brightens it most and a change of season least.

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

import os
from datetime import date as _date
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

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
CURVES = 384  # of the curved fit: cosines of random mixtures of the inputs (random Fourier features) ...
CURVE_WIDTH = 0.5  # ... of about this frequency over the spread of the inputs
CURVE_CLIP = 4  # standard deviations; an input beyond that is held there, so that no curve is followed into the unknown
CURVE_ROWS = 30_000  # visible pixels it is fitted on; where there are more, a random sample
MIN_CURVED = 25_000  # with fewer visible pixels the fit stays straight: there the curves gained nothing and sometimes went astray ...
CURVED_SHARE = 0.05  # ... and for ground that is less than this share of the gap: each set of dates is a fit of its own
VEIL_REACH = (8, 25)  # px: haze around a cloud is fitted as two curves that fade with the distance to the gap, over about this far
EDGE_SHARE = 1 / 3  # of the visible pixels are enough to see by how much the curved fit misses them
TREES = {"max_iter": 30, "learning_rate": 0.25, "max_leaf_nodes": 15, "min_samples_leaf": 60, "l2_regularization": 1.0,
         "early_stopping": False, "random_state": 0}  # of scikit-learn's HistGradientBoostingRegressor, one per band
BLOCK = 32_768  # pixels whose curves are worked out at a time, to stay small in memory
VISIBLE_BANDS, BLUE = slice(0, 3), slice(0, 1)  # what haze is judged by, without and with `curved`
SCALE = 0.5  # reflectance at which errors are clipped and PSNR has its peak, as in the study's scores
OPTIMISM_DB = 0.4  # the fill is a little better on the ground it was fitted to: median over 414 drawn clouds on 25 training sites
OPTIMISM_CURVED_DB = 0.7  # the same for the curved fit: median over 237 drawn clouds at 98 places it was developed on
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


def _inputs(now: Dict[str, np.ndarray], refs: List[Dict[str, np.ndarray]], fit: np.ndarray, use_sar: bool, clip: float) -> np.ndarray:
    """(H * W, inputs): the other dates and the radar images, standardised on the pixels of the fit; the first four are the
    nearest date's bands."""
    parts = [r["s2"] for r in refs] + [r["s2_low"] for r in refs]
    if use_sar:
        parts += [now["s1"], now["s1_low"]] + [r["s1"] for r in refs]
    x = np.concatenate(parts, -1).reshape(fit.size, -1)
    f = fit.ravel()
    mu, sd = x[f].mean(0), x[f].std(0) + 1e-6
    return np.clip((x - mu) / sd, -clip, clip)


def _design(now: Dict[str, np.ndarray], refs: List[Dict[str, np.ndarray]], fit: np.ndarray, use_sar: bool) -> np.ndarray:
    """(H * W, features + 1) of the straight fit, with a constant as the last column."""
    x = _inputs(now, refs, fit, use_sar, 8)
    near = x[:, :4]  # the nearest date's bands: their squares and products let the relation bend a little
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


def boosted_trees():
    """scikit-learn's class for them. Loading it takes two seconds, so it waits until it is needed; the web app calls this
    ahead of the first fill."""
    # else scikit-learn looks for the number of cores with a program that newer Windows does not have, and complains
    os.environ.setdefault("LOKY_MAX_CPU_COUNT", str(max((os.cpu_count() or 2) // 2, 1)))
    from sklearn.ensemble import HistGradientBoostingRegressor

    return HistGradientBoostingRegressor


def draw(weight: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    """-> n different places of `weight`, in order, the heavier the likelier, never one of weight 0 (fewer than n if there
    are no more). Every place has a random number of its own (Efraimidis and Spirakis, 2006), so weights that differ in
    their last digit, as they do on another number of threads, give the same draw. With rng.choice they do not."""
    weight = weight.astype(np.float64)
    n = min(n, int((weight > 0).sum()))
    key = np.where(weight > 0, np.log(1 - rng.random(len(weight))) / np.maximum(weight, 1e-300), -np.inf)
    return np.sort(np.argsort(-key, kind="stable")[:n])


def _curved(now: Dict[str, np.ndarray], refs: List[Dict[str, np.ndarray]], fit: np.ndarray, here: np.ndarray, y: np.ndarray,
            gap: np.ndarray, use_sar: bool, lam: float, robust: bool) -> Tuple[np.ndarray, np.ndarray, Optional[np.ndarray], np.ndarray]:
    """The curved fit -> (prediction (H, W, 4) for the pixels `here` and for some of the visible ones, which of these (H, W),
    what each visible pixel counts (H, W), None without `robust`, and today's image with the veil taken off).

    With `robust` the veil gets inputs of its own (VEIL_REACH): what the visible ground has too much or too little of close to
    the `gap` (H, W, True where a cloud hides it) is laid to haze and shadow and taken off."""
    trees = boosted_trees()
    x = _inputs(now, refs, fit, use_sar, CURVE_CLIP).astype(np.float32)
    d, rng = x.shape[1], np.random.default_rng(0)
    mix = (rng.standard_normal((d, CURVES)) * np.sqrt(2 * CURVE_WIDTH / d)).astype(np.float32)
    shift = rng.uniform(0, 2 * np.pi, CURVES).astype(np.float32)
    height = np.float32(np.sqrt(2 * d / CURVES))

    def curves(z):
        return np.concatenate([z, height * np.cos(z @ mix + shift), np.ones((len(z), 1), np.float32)], 1)

    def predict(coef, where):
        out = np.zeros((fit.size, y.shape[-1]), np.float32)
        for i in range(0, len(where), BLOCK):
            out[where[i:i + BLOCK]] = curves(x[where[i:i + BLOCK]]) @ coef
        return out.reshape(y.shape)

    veil = np.zeros((fit.size, 0), np.float32)
    if robust and gap.any():
        far = distance_transform_edt(~gap).ravel()
        veil = np.stack([np.exp(-far / r) for r in VEIL_REACH], 1).astype(np.float32)
    n_veil = veil.shape[1]
    seen = np.flatnonzero(fit)
    at = seen if len(seen) <= CURVE_ROWS else np.sort(rng.choice(seen, CURVE_ROWS, replace=False))
    a, b = np.concatenate([veil[at], curves(x[at])], 1).astype(np.float64), y.reshape(-1, y.shape[-1])[at].astype(np.float64)

    def solve(w):
        u = np.ones(len(at)) if w is None else w.ravel()[at].astype(np.float64)
        reg = lam * u.sum() * np.eye(a.shape[1])
        reg[-1, -1] = 0
        half = a * np.sqrt(u)[:, None]
        return np.linalg.solve(half.T @ half + reg, a.T @ (b * u[:, None])).astype(np.float32)

    def clear(coef):  # today's image without its veil
        return y - (veil @ coef[:n_veil]).reshape(y.shape) if n_veil else y

    w = None
    for _ in range(HAZE_ROUNDS if robust else 0):
        coef = solve(w)
        w = clear_weights(np.where(fit[..., None], clear(coef) - predict(coef[n_veil:], seen), 0), fit, w, bands=BLUE)
    some = np.zeros(fit.size, bool)
    some[seen[rng.random(len(seen)) < EDGE_SHARE]] = True
    where = np.flatnonzero(some | here.ravel())
    coef = solve(w)
    y, p = clear(coef), predict(coef[n_veil:], where)
    if w is not None:  # the trees take a pixel as often as it counts: weights would make scikit-learn many times slower
        at = seen[draw(w.ravel()[seen], CURVE_ROWS, rng)]
    b = y.reshape(-1, y.shape[-1])[at]
    for c in range(y.shape[-1]):
        p[..., c].flat[where] = (p[..., c].flat[where] + trees(**TREES).fit(x[at], b[:, c]).predict(x[where])) / 2
    return p, some.reshape(fit.shape), w, y


def _median(v: np.ndarray, w: np.ndarray) -> float:
    order = np.argsort(v)
    c = np.cumsum(w[order])
    return float(v[order][np.searchsorted(c, c[-1] / 2)])


def clear_weights(misfit: np.ndarray, fit: np.ndarray, weight: Optional[np.ndarray] = None, sigma: float = HAZE_SIGMA,
                  cut: float = HAZE_CUT, floor: float = HAZE_FLOOR, bands: slice = VISIBLE_BANDS) -> np.ndarray:
    """(H, W) in 0..1: how far each pixel of the fit looks like clear ground. `misfit` is today's image minus the fit.

    Haze and shadow move the three visible bands together and over many pixels, so what is judged is the mean of `bands` over
    a small neighbourhood of fit pixels: Tukey's weight around its median, zero from `cut` robust standard deviations on
    (at least `floor`)."""
    known = fit.astype(np.float32)
    near = gaussian_filter(np.where(fit, misfit[..., bands].mean(-1), 0).astype(np.float32), sigma) / np.maximum(gaussian_filter(known, sigma), 1e-3)
    v, w = near[fit], np.ones(int(fit.sum())) if weight is None else weight[fit]
    mid = _median(v, w)
    sd = 1.4826 * _median(np.abs(v - mid), w)
    out = np.zeros(fit.shape, np.float32)
    out[fit] = np.maximum(1 - ((v - mid) / max(cut * sd, floor)) ** 2, 0) ** 2
    return out


def expected_psnr(misfit: Optional[float], curved: bool = False) -> Optional[float]:
    """The PSNR a fill probably reaches on the hidden pixels, told from its `misfit` on the visible ones and whether it was
    `curved` (both from regression_fill's `info`). How often it is right: docs/experiments.md T.15 and AD.1."""
    return None if not misfit else float(10 * np.log10(SCALE ** 2 / misfit) - (OPTIMISM_CURVED_DB if curved else OPTIMISM_DB))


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
                    near: Sequence[Dict[str, np.ndarray]] = (), need: Optional[np.ndarray] = None,
                    curved: bool = False) -> Tuple[np.ndarray, np.ndarray]:
    """-> (fill (H, W, 4) in reflectance, filled (H, W) bool: where at least one other date had data).

    s2       today's optical image; only the pixels in `visible` are read
    now      date_layers of today (only its radar layers are read)
    refs     date_layers of the other dates, nearest first
    fallback value for pixels that no other date covers (default: the study's Gaussian fill)
    robust   let visible pixels that look like haze or shadow count less (see the top of this file)
    info     a dict that receives `misfit`: the regression's mean squared error on the visible pixels, all counted alike
             (None if nothing could be fitted), and `curved`: whether most of the gap was filled by a curved fit;
             expected_psnr reads both
    near     date_layers of images taken within NEAR_DAYS of today, the clearest first; `valid` leaves out their clouds
    need     True where the fill is wanted (default: everywhere); the rest keeps the fallback and saves its regressions
    curved   let the relation bend, where at least MIN_CURVED visible pixels can show how, and judge haze by the blue band
             (see the top of this file)

    Dates may have holes. Pixels are grouped by which dates cover them, and each group gets its own regression from
    exactly those dates."""
    visible = np.asarray(visible, bool)
    y = np.where(visible[..., None], s2, 0).astype(np.float32)
    out = spread(y, visible) if fallback is None else np.asarray(fallback, np.float32).copy()
    done = np.zeros(visible.shape, bool)
    misses = []  # (hidden pixels that a group fills, its squared error on the visible ones, whether its fit is curved)
    if info is not None:
        info.update(misfit=None, curved=False)
    if visible.sum() < MIN_VISIBLE:
        return np.clip(out, 0, None), done
    need = np.ones(visible.shape, bool) if need is None else need
    for here, use, fit in _groups(refs, near, visible, need):
        known, now_clear, bends = fit, y, curved and fit.sum() >= MIN_CURVED and here.sum() >= CURVED_SHARE * need.sum()
        if bends:
            p, known, w, now_clear = _curved(now, use, fit, here, y, need & ~visible, use_sar, lam, robust)
        else:
            x, w = _design(now, use, fit, use_sar), None
            for _ in range(HAZE_ROUNDS if robust else 0):
                w = clear_weights(y - _ridge(x, y, fit, lam, w), fit, w, bands=BLUE if curved else VISIBLE_BANDS)
            p = _ridge(x, y, fit, lam, w)
        if info is not None:
            misses.append((int((here & ~visible).sum()), float(((np.clip(p[known], 0, SCALE) - np.clip(now_clear[known], 0, SCALE)) ** 2).mean()), bends))
        p = p + spread(now_clear - p, known, sigma, w)
        out[here], done[here] = p[here], True
    if sum(n for n, *_ in misses):
        size = [n for n, *_ in misses]
        info["misfit"] = float(np.average([m for _, m, _ in misses], weights=size))
        info["curved"] = bool(np.average([b for *_, b in misses], weights=size) > 0.5)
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
