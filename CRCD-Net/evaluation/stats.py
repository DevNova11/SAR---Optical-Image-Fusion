"""Paired statistics for CRCD-Net claims (Stage E). Pure numpy, fixed seeds, no model or data access.

    python -I evaluation/stats.py logs/eval_e02_unet_d4_val.json            # fusion eval: PSNR/SSIM/... + downstream
    python -I evaluation/stats.py logs/landcover_benchmark_dev_p1_val.json  # land-cover benchmark contrasts
    python -I evaluation/stats.py A.json --vs B.json                        # two fusion evals, same scenes/masks

What is here
------------
* Paired bootstrap of A - B, resampling either scenes or whole AOIs (cluster bootstrap):
    - per-scene metric differences (PSNR, SSIM, RMSE, SAM, any scalar)  -> ``bootstrap_mean_diff``
    - confusion-matrix metrics (mIoU, per-class IoU) recomputed from the resampled, pooled matrices
                                                                        -> ``bootstrap_cm_diff``
  A and B are always resampled with the SAME indices (that is what "paired" means here).
* Two-sided bootstrap p-values (``p_two_sided``), Holm-Bonferroni and Benjamini-Hochberg (``adjust``).
* Effect sizes: mean difference with CI, paired d_z, median, fraction of scenes / AOIs improved.
* An exact AOI-level sign-flip permutation test (``sign_flip_test``) as the conservative companion:
  with only ~6 AOI clusters the cluster bootstrap is known to be anti-conservative.
* The "real vs noise" rule (``verdict`` / ``RULE``), and adapters that pull paired arrays out of the
  result files already written to ``logs/`` (``eval_*``, ``landcover_benchmark_*``; Stage B
  ``classifier_benchmark_*`` -> ``analyze_classifier_benchmark``; Stage D ``stageD/loro_*_summary`` ->
  ``analyze_loro``, ``stageD/stress_*`` -> ``analyze_stress``, ``stageD/uncertainty_*`` -> ``analyze_uncertainty``).

Nothing in this module loads data/, weights or the test split. Inputs are arrays or saved JSON.

Conventions
-----------
* ``groups`` is one label per item (scene), normally its AOI name. The cluster bootstrap draws G AOIs
  with replacement and takes every scene of each drawn AOI.
* mIoU follows ``fusion.eval_fusion.miou`` exactly: IoU_c = TP / (TP + FP + FN); the mean runs over the
  classes PRESENT IN THE LABELS (row sum > 0) of the pooled matrix. Rows = label (Dynamic World), cols = prediction.
* Percentile CIs. The default two-sided p is the percentile-inversion p,
  ``min(1, 2 * min(#(d* <= 0) + 1, #(d* >= 0) + 1) / (B + 1))``, which is < alpha exactly when the
  (1 - alpha) percentile CI excludes 0 (up to the +1 correction). ``method="shift"`` gives the
  null-recentred alternative ``(#(|d* - d| >= |d|) + 1) / (B + 1)``.

The "real vs noise" rule (also in ``RULE``; MIDs are proposals awaiting the user's sign-off)
---------------------------------------------------------------------------------------------
A difference A - B on one metric, tested inside a family of claims reported together, is
  REAL         if all of:
                 1. the AOI-cluster bootstrap two-sided p, Holm-adjusted over the family, is < alpha (0.05);
                 2. |mean difference| >= the metric's minimum meaningful difference (MID, ``DEFAULT_MID``);
                 3. the sign agrees in >= 2/3 of AOIs (4 of 6 on val), so one AOI (e.g. Dubai) cannot carry it;
                 4. per-class IoU only: the class is present in >= 3 AOIs with >= 500 labelled pixels each.
  NEGLIGIBLE   if 1 and 3 hold but 2 fails (a reliable but too-small difference);
  INSUFFICIENT if 4 fails (e.g. Bare Land on val is essentially one AOI): no claim either way;
  SUGGESTIVE   if not the above but the unadjusted AOI-cluster p or the scene-level p is < alpha;
  NOISE        otherwise.
  Every REAL verdict is reported together with the exact AOI sign-flip p. With 6 AOIs the smallest
  attainable two-sided sign-flip p is 2/64 = 0.031, so a family of >= 2 claims can never pass Holm on that
  test alone; that is a property of 6 clusters, and the write-up should say so rather than hide it.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import warnings
from collections import defaultdict
from itertools import product
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple, Union

import numpy as np

CLASS_NAMES = ["Forest", "Agriculture", "Urban", "Bare Land", "Water"]
DEFAULT_N_BOOT = 10_000
DEFAULT_SEED = 0
ALPHA = 0.05
# Minimum meaningful differences, fixed before looking at Stage E results. PROPOSED, needs sign-off.
DEFAULT_MID = {"psnr": 0.10, "ssim": 0.005, "rmse": 0.001, "sam_deg": 0.25, "mIoU": 0.01, "iou": 0.01,
               "ssim_composite": 0.005}  # composite SSIM (review finding 1) is on the SSIM scale: same MID
# Reconstruction metrics claimed for a fusion eval; a metric missing from older files (ssim_composite) is skipped.
FUSION_METRICS = ("psnr", "ssim", "ssim_composite")
# Metrics where a LOWER value is better (sign of "improved" flips).
LOWER_IS_BETTER = {"rmse", "sam_deg", "mae", "ece"}
MIN_AOI_FRACTION = 2 / 3
MIN_AOIS_WITH_CLASS = 3
MIN_CLASS_PX = 500

_DOC = __doc__ or ""  # __doc__ is None under python -OO
RULE = _DOC[_DOC.find('The "real vs noise" rule'):] if 'The "real vs noise" rule' in _DOC else "see evaluation/stats.py"

ArrayLike = Union[np.ndarray, Sequence[float]]


# ================================================================ confusion-matrix metrics
def miou_batch(cms: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Vectorised ``fusion.eval_fusion.miou``. cms: (..., K, K) rows = label. -> (mIoU (...), IoU (..., K))."""
    cms = np.asarray(cms, dtype=np.float64)
    tp = np.diagonal(cms, axis1=-2, axis2=-1)
    union = cms.sum(-2) + cms.sum(-1) - tp
    present = cms.sum(-1) > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
    masked = np.where(present, iou, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        m = np.nanmean(masked, axis=-1)
    return m, iou


def miou(cm) -> Tuple[float, np.ndarray]:
    """Single matrix version: (mIoU, per-class IoU with NaN where the class has no union)."""
    m, iou = miou_batch(np.asarray(cm)[None])
    return float(m[0]), iou[0]


def cm_metric(cms: np.ndarray, metric: Union[str, int] = "mIoU") -> np.ndarray:
    """metric = 'mIoU', 'oa' (overall agreement), or a class index / class name for that class's IoU."""
    cms = np.asarray(cms, dtype=np.float64)
    if metric in ("mIoU", "miou"):
        return miou_batch(cms)[0]
    if metric in ("oa", "accuracy"):
        tot = cms.sum((-2, -1))
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(tot > 0, np.trace(cms, axis1=-2, axis2=-1) / np.maximum(tot, 1), np.nan)
    c = CLASS_NAMES.index(metric) if isinstance(metric, str) else int(metric)
    return miou_batch(cms)[1][..., c]


# ================================================================ resampling weights
def _counts(picks: np.ndarray, size: int) -> np.ndarray:
    """picks (B, m) integer draws in [0, size) -> multiplicities (B, size)."""
    b = picks.shape[0]
    flat = (np.arange(b)[:, None] * size + picks).ravel()
    return np.bincount(flat, minlength=b * size).reshape(b, size).astype(np.float64)


def scene_weights(n: int, n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED) -> np.ndarray:
    """(n_boot, n) multiplicity of each item in an ordinary (scene-level) bootstrap resample."""
    rng = np.random.default_rng(seed)
    return _counts(rng.integers(0, n, (n_boot, n)), n)


def group_index(groups: Sequence) -> Tuple[np.ndarray, List]:
    labels = sorted(set(groups), key=str)
    lut = {g: i for i, g in enumerate(labels)}
    return np.array([lut[g] for g in groups], dtype=np.int64), labels


def cluster_weights(groups: Sequence, n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED) -> np.ndarray:
    """(n_boot, n) item multiplicities when whole clusters (AOIs) are resampled with replacement."""
    gi, labels = group_index(groups)
    g = len(labels)
    rng = np.random.default_rng(seed)
    m = _counts(rng.integers(0, g, (n_boot, g)), g)  # (B, G) cluster multiplicities
    return m[:, gi]


def _weights(n: int, groups: Optional[Sequence], level: str, n_boot: int, seed: int) -> np.ndarray:
    if level == "scene":
        return scene_weights(n, n_boot, seed)
    if level == "aoi":
        if groups is None:
            raise ValueError("AOI-cluster bootstrap needs groups")
        if len(groups) != n:
            raise ValueError(f"{len(groups)} group labels for {n} items")
        return cluster_weights(groups, n_boot, seed)
    raise ValueError(f"level must be 'scene' or 'aoi', got {level!r}")


# ================================================================ p-values and CIs
def percentile_ci(boot: np.ndarray, ci: float = 0.95) -> List[float]:
    boot = np.asarray(boot, float)
    boot = boot[np.isfinite(boot)]
    if boot.size == 0:
        return [float("nan"), float("nan")]
    lo, hi = np.percentile(boot, [100 * (1 - ci) / 2, 100 * (1 + ci) / 2])
    return [float(lo), float(hi)]


def p_two_sided(boot: np.ndarray, observed: Optional[float] = None, method: str = "percentile") -> float:
    """Two-sided bootstrap p-value of H0: difference = 0. See the module docstring for both methods."""
    boot = np.asarray(boot, float)
    boot = boot[np.isfinite(boot)]
    b = boot.size
    if b == 0:
        return float("nan")
    if method == "percentile":
        le = int((boot <= 0).sum())
        ge = int((boot >= 0).sum())
        return float(min(1.0, 2 * (min(le, ge) + 1) / (b + 1)))
    if method == "shift":
        if observed is None:
            raise ValueError("method='shift' needs the observed statistic")
        extreme = int((np.abs(boot - observed) >= abs(observed) - 1e-15).sum())
        return float(min(1.0, (extreme + 1) / (b + 1)))
    raise ValueError(f"unknown p-value method {method!r}")


def adjust(pvals: Union[Sequence[float], Mapping[str, float]], method: str = "holm"):
    """Holm-Bonferroni ('holm', FWER) or Benjamini-Hochberg ('bh', FDR) adjusted p-values.

    Accepts a list (returns a list in the same order) or a dict (returns a dict with the same keys).
    NaN p-values are left as NaN and do not count towards the family size.
    """
    if isinstance(pvals, Mapping):
        keys = list(pvals)
        return dict(zip(keys, adjust([pvals[k] for k in keys], method)))
    p = np.asarray(pvals, dtype=float)
    out = np.full(p.shape, np.nan)
    ok = np.isfinite(p)
    q = p[ok]
    m = q.size
    if m == 0:
        return out.tolist()
    order = np.argsort(q, kind="mergesort")
    s = q[order]
    if method == "holm":
        adj = np.maximum.accumulate(np.minimum(1.0, (m - np.arange(m)) * s))
    elif method in ("bh", "fdr_bh"):
        adj = np.minimum.accumulate(np.minimum(1.0, s * m / np.arange(1, m + 1))[::-1])[::-1]
    elif method == "bonferroni":
        adj = np.minimum(1.0, s * m)
    else:
        raise ValueError(f"unknown adjustment {method!r}")
    res = np.empty(m)
    res[order] = adj
    out[ok] = res
    return out.tolist()


holm = lambda pvals: adjust(pvals, "holm")  # noqa: E731
benjamini_hochberg = lambda pvals: adjust(pvals, "bh")  # noqa: E731


def sign_flip_test(aoi_diffs: ArrayLike, n_perm: Optional[int] = None, seed: int = DEFAULT_SEED) -> Dict[str, float]:
    """Exact (G <= 16) or Monte-Carlo paired sign-flip test on per-AOI mean differences. Two-sided.

    Under H0 (no difference) each AOI's difference is equally likely to have either sign. Statistic: |mean|.
    The smallest attainable p is 2 / 2**G (G = number of AOIs).
    """
    d = np.asarray(aoi_diffs, float)
    d = d[np.isfinite(d)]
    g = d.size
    if g == 0:
        return {"p": float("nan"), "n_aois": 0, "exact": True, "min_attainable_p": float("nan")}
    obs = abs(d.mean())
    if n_perm is None and g <= 16:
        signs = np.array(list(product([1.0, -1.0], repeat=g)))
        stats = np.abs((signs * d).mean(1))
        p = float((stats >= obs - 1e-12).mean())
        exact = True
    else:
        rng = np.random.default_rng(seed)
        n_perm = n_perm or 100_000
        signs = rng.choice([1.0, -1.0], size=(n_perm, g))
        stats = np.abs((signs * d).mean(1))
        p = float(((stats >= obs - 1e-12).sum() + 1) / (n_perm + 1))
        exact = False
    return {"p": p, "n_aois": int(g), "exact": exact, "min_attainable_p": float(2.0 / 2**g) if g <= 60 else 0.0}


# ================================================================ paired bootstrap
def bootstrap_mean_diff(a: ArrayLike, b: Optional[ArrayLike] = None, groups: Optional[Sequence] = None,
                        n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED, ci: float = 0.95,
                        p_method: str = "percentile") -> Dict:
    """Paired bootstrap of mean(a - b) over items (scenes). If b is None, a already holds the differences.

    Returns {"mean_diff", "n", "scene": {"ci", "p"}, and, when groups are given, "aoi": {"ci", "p", "n_aois"}}.
    The AOI-level mean is the scene-weighted mean of the resampled scenes (same as fusion.eval_fusion).
    """
    d = np.asarray(a, float) - (0.0 if b is None else np.asarray(b, float))
    if d.ndim != 1:
        raise ValueError("expected 1-D per-item values")
    keep = np.isfinite(d)
    if not keep.all():
        d = d[keep]
        groups = None if groups is None else [g for g, k in zip(groups, keep) if k]
    n = d.size
    out = {"mean_diff": float(d.mean()) if n else float("nan"), "n": int(n), "n_boot": int(n_boot), "seed": int(seed)}
    if n == 0:
        return out
    levels = ["scene"] + (["aoi"] if groups is not None else [])
    for lv in levels:
        w = _weights(n, groups, lv, n_boot, seed)
        boot = (w @ d) / w.sum(1)
        out[lv] = {"ci": percentile_ci(boot, ci), "p": p_two_sided(boot, out["mean_diff"], p_method)}
        if lv == "aoi":
            out[lv]["n_aois"] = len(set(groups))
    return out


def bootstrap_cm_diff(cms_a: np.ndarray, cms_b: np.ndarray, groups: Optional[Sequence] = None,
                      metric: Union[str, int] = "mIoU", n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED,
                      ci: float = 0.95, p_method: str = "percentile", per_class: bool = True) -> Dict:
    """Paired bootstrap of metric(sum of resampled A matrices) - metric(sum of resampled B matrices).

    cms_a, cms_b: (n_items, K, K) per-scene confusion matrices on the SAME scenes (pool seed members first).
    The point estimate is the difference on the fully pooled matrices, as in evaluation/landcover_benchmark.py.
    """
    A = np.asarray(cms_a, dtype=np.float64)
    B = np.asarray(cms_b, dtype=np.float64)
    if A.shape != B.shape or A.ndim != 3:
        raise ValueError(f"need two (n, K, K) stacks of the same shape, got {A.shape} and {B.shape}")
    n = A.shape[0]
    est_a, est_b = cm_metric(A.sum(0), metric), cm_metric(B.sum(0), metric)
    out = {"metric": metric if isinstance(metric, str) else CLASS_NAMES[int(metric)],
           "a": float(est_a), "b": float(est_b), "mean_diff": float(est_a - est_b),
           "n": int(n), "n_boot": int(n_boot), "seed": int(seed)}
    levels = ["scene"] + (["aoi"] if groups is not None else [])
    for lv in levels:
        w = _weights(n, groups, lv, n_boot, seed)
        ra = np.tensordot(w, A, axes=(1, 0))  # (B, K, K) resampled pooled matrices
        rb = np.tensordot(w, B, axes=(1, 0))
        boot = cm_metric(ra, metric) - cm_metric(rb, metric)
        out[lv] = {"ci": percentile_ci(boot, ci), "p": p_two_sided(boot, out["mean_diff"], p_method),
                   "n_valid_boot": int(np.isfinite(boot).sum())}
        if lv == "aoi":
            out[lv]["n_aois"] = len(set(groups))
        if per_class and metric in ("mIoU", "miou"):
            ia, ib = miou_batch(ra)[1], miou_batch(rb)[1]
            fa, fb = miou(A.sum(0))[1], miou(B.sum(0))[1]
            pc = {}
            for c, name in enumerate(CLASS_NAMES[: A.shape[-1]]):
                bc = ia[:, c] - ib[:, c]
                obs = float(fa[c] - fb[c]) if np.isfinite(fa[c] - fb[c]) else float("nan")
                pc[name] = {"diff": obs, "ci": percentile_ci(bc, ci),
                            "p": p_two_sided(bc, obs, p_method) if np.isfinite(obs) else float("nan")}
            out[lv]["per_class"] = pc
    return out


# ================================================================ effect sizes
def _aoi_means(d: np.ndarray, groups: Sequence) -> Dict:
    by = defaultdict(list)
    for v, g in zip(d, groups):
        by[g].append(v)
    return {g: float(np.mean(v)) for g, v in sorted(by.items(), key=lambda kv: str(kv[0]))}


def effect_sizes(a: ArrayLike, b: Optional[ArrayLike] = None, groups: Optional[Sequence] = None,
                 lower_is_better: bool = False) -> Dict:
    """Mean / median difference, paired d_z = mean(d) / sd(d) (ddof=1), fraction of scenes and AOIs improved.

    "Improved" means d > 0, or d < 0 when lower_is_better. AOI-level numbers use each AOI's mean difference.
    """
    d = np.asarray(a, float) - (0.0 if b is None else np.asarray(b, float))
    keep = np.isfinite(d)
    d = d[keep]
    if groups is not None:
        groups = [g for g, k in zip(groups, keep) if k]
    better = (lambda x: x < 0) if lower_is_better else (lambda x: x > 0)
    sd = float(d.std(ddof=1)) if d.size > 1 else float("nan")
    out = {"mean_diff": float(d.mean()) if d.size else float("nan"), "median_diff": float(np.median(d)) if d.size else float("nan"),
           "sd_diff": sd, "d_z": float(d.mean() / sd) if d.size > 1 and sd > 0 else float("nan"),
           "n": int(d.size), "frac_scenes_improved": float(better(d).mean()) if d.size else float("nan")}
    if groups is not None:
        am = _aoi_means(d, groups)
        vals = np.array(list(am.values()))
        sda = float(vals.std(ddof=1)) if vals.size > 1 else float("nan")
        out.update({"aoi_mean_diff": am, "n_aois": int(vals.size),
                    "frac_aois_improved": float(better(vals).mean()) if vals.size else float("nan"),
                    "d_z_aoi": float(vals.mean() / sda) if vals.size > 1 and sda > 0 else float("nan")})
    return out


def cm_effect_sizes(cms_a: np.ndarray, cms_b: np.ndarray, groups: Sequence, metric: Union[str, int] = "mIoU") -> Dict:
    """Effect sizes for a confusion-matrix metric, computed on AOI-pooled matrices (per-scene mIoU is too noisy:
    many scenes lack some classes). Also counts, per class, the AOIs where that class has >= MIN_CLASS_PX labels."""
    A = np.asarray(cms_a, dtype=np.float64)
    B = np.asarray(cms_b, dtype=np.float64)
    gi, labels = group_index(groups)
    pa = np.stack([A[gi == k].sum(0) for k in range(len(labels))])
    pb = np.stack([B[gi == k].sum(0) for k in range(len(labels))])
    da = cm_metric(pa, metric) - cm_metric(pb, metric)
    am = {str(g): float(v) for g, v in zip(labels, da)}
    fin = da[np.isfinite(da)]
    sd = float(fin.std(ddof=1)) if fin.size > 1 else float("nan")
    label_px = pa.sum(-1)  # (G, K) labelled pixels per class per AOI (identical for A and B: same labels)
    return {"aoi_diff": am, "n_aois": int(fin.size), "mean_aoi_diff": float(fin.mean()) if fin.size else float("nan"),
            "frac_aois_improved": float((fin > 0).mean()) if fin.size else float("nan"),
            "d_z_aoi": float(fin.mean() / sd) if fin.size > 1 and sd > 0 else float("nan"),
            "aois_with_class": {CLASS_NAMES[c]: int((label_px[:, c] >= MIN_CLASS_PX).sum()) for c in range(pa.shape[-1])}}


# ================================================================ full comparisons + verdicts
def compare_metric(a: ArrayLike, b: ArrayLike, groups: Sequence, name: str, metric: str,
                   n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED, ci: float = 0.95) -> Dict:
    """Everything needed for one scalar-metric claim 'A vs B': bootstrap (scene + AOI), effect sizes, sign-flip."""
    lib = metric in LOWER_IS_BETTER
    bs = bootstrap_mean_diff(a, b, groups, n_boot, seed, ci)
    es = effect_sizes(a, b, groups, lower_is_better=lib)
    sf = sign_flip_test(list(es.get("aoi_mean_diff", {}).values()))
    return {"name": name, "metric": metric, "kind": "scalar", "lower_is_better": lib, **bs, "effect": es, "sign_flip": sf}


def compare_cm(cms_a: np.ndarray, cms_b: np.ndarray, groups: Sequence, name: str, metric: Union[str, int] = "mIoU",
               n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED, ci: float = 0.95) -> Dict:
    """Everything needed for one confusion-matrix claim: bootstrap of the pooled metric, AOI effect sizes, sign-flip."""
    bs = bootstrap_cm_diff(cms_a, cms_b, groups, metric, n_boot, seed, ci, per_class=(metric in ("mIoU", "miou")))
    es = cm_effect_sizes(cms_a, cms_b, groups, metric)
    sf = sign_flip_test(list(es["aoi_diff"].values()))
    return {"name": name, "metric": bs["metric"], "kind": "cm", "lower_is_better": False, **bs, "effect": es, "sign_flip": sf}


def _mid_for(metric: str, mid: Optional[Mapping[str, float]]) -> float:
    table = dict(DEFAULT_MID, **(mid or {}))
    if metric in table:
        return table[metric]
    return table["iou"] if metric in CLASS_NAMES else 0.0


def verdict(rec: Dict, p_adj_aoi: Optional[float] = None, alpha: float = ALPHA,
            mid: Optional[Mapping[str, float]] = None) -> Tuple[str, List[str]]:
    """Apply the documented rule (module docstring / RULE) to one comparison record. -> (label, reasons)."""
    reasons = []
    aoi = rec.get("aoi", {})
    p_raw_aoi = aoi.get("p", float("nan"))
    p_aoi = p_raw_aoi if p_adj_aoi is None else p_adj_aoi
    p_scene = rec.get("scene", {}).get("p", float("nan"))
    diff = rec["mean_diff"]
    lib = rec.get("lower_is_better", False)
    eff = rec.get("effect", {})
    if rec["kind"] == "cm" and rec["metric"] in CLASS_NAMES:
        n_cls = eff.get("aois_with_class", {}).get(rec["metric"], 0)
        if n_cls < MIN_AOIS_WITH_CLASS:
            return "insufficient", [f"{rec['metric']} has >= {MIN_CLASS_PX} labelled px in only {n_cls} AOI(s) "
                                    f"(< {MIN_AOIS_WITH_CLASS})"]
    if not np.isfinite(diff):
        return "insufficient", ["difference is undefined"]
    # direction consistency in the direction of the observed effect
    if rec["kind"] == "cm":
        vals = np.array([v for v in eff.get("aoi_diff", {}).values() if np.isfinite(v)])
    else:
        vals = np.array(list(eff.get("aoi_mean_diff", {}).values()))
    same_sign = float((np.sign(vals) == np.sign(diff)).mean()) if vals.size and diff != 0 else 0.0
    sig = np.isfinite(p_aoi) and p_aoi < alpha
    consistent = same_sign >= MIN_AOI_FRACTION - 1e-9
    big = abs(diff) >= _mid_for(rec["metric"], mid)
    reasons.append(f"AOI p{'(Holm)' if p_adj_aoi is not None else ''}={p_aoi:.3g}")
    reasons.append(f"{same_sign:.0%} of AOIs share the sign")
    reasons.append(f"|diff|={abs(diff):.4g} vs MID {_mid_for(rec['metric'], mid):.4g}")
    if sig and consistent and big:
        label = "real"
    elif sig and consistent:
        label = "negligible"
    elif (np.isfinite(p_raw_aoi) and p_raw_aoi < alpha) or (np.isfinite(p_scene) and p_scene < alpha):
        label = "suggestive"
    else:
        label = "noise"
    direction = ("A better" if (diff < 0) == lib else "B better") if diff != 0 else "no difference"
    reasons.append(direction)
    return label, reasons


def family_verdicts(records: List[Dict], alpha: float = ALPHA, method: str = "holm",
                    mid: Optional[Mapping[str, float]] = None) -> List[Dict]:
    """Adjust the AOI-level p-values over the family (all records given) and attach verdicts in place.

    Per-class IoU records marked 'insufficient' are excluded from the family size (no test is made for them).
    """
    testable = []
    for r in records:
        lab, _ = verdict(r, None, alpha, mid)
        if lab != "insufficient":
            testable.append(r)
    adj = adjust([r.get("aoi", {}).get("p", float("nan")) for r in testable], method)
    adj_by_id = {id(r): a for r, a in zip(testable, adj)}
    for r in records:
        pa = adj_by_id.get(id(r))
        lab, why = verdict(r, pa, alpha, mid)
        r["p_aoi_adj"] = pa
        r["p_adjust_method"] = method
        r["family_size"] = len(testable)
        r["verdict"] = lab
        r["verdict_reasons"] = why
    return records


# ================================================================ adapters for saved results in logs/
def _seed_stem(name: str) -> str:
    return re.sub(r"_s\d+$", "", os.path.splitext(os.path.basename(name))[0])


def load_json(path: str) -> Dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def eval_levels(res: Dict) -> List[str]:
    return list(res.get("levels", {})) or sorted({s["level"] for s in res.get("scenes", [])})


def eval_scenes(res: Dict, level: str) -> List[Dict]:
    """Per-scene rows of a fusion post-hoc eval (logs/eval_<name>_val.json) at one cloud level, sorted by (aoi, date)."""
    return sorted((s for s in res["scenes"] if s["level"] == level), key=lambda s: (s["aoi"], s["date"]))


def eval_metric_pairs(res: Dict, level: str, metric: str = "psnr", a: str = "model", b: str = "gaussian_fill"):
    """-> (a_values, b_values, groups) per scene, from one fusion eval file."""
    rs = eval_scenes(res, level)
    return (np.array([r[a][metric] for r in rs], float), np.array([r[b][metric] for r in rs], float), [r["aoi"] for r in rs])


def has_metric(rows: Sequence[Dict], metric: str, *methods: str) -> bool:
    """True when every row carries `metric` for every method (older eval files have no ssim_composite)."""
    return bool(rows) and all(metric in r.get(m, {}) for r in rows for m in methods)


def eval_downstream_cms(res: Dict, level: str, method: str) -> Tuple[np.ndarray, List[str]]:
    """-> ((n, 5, 5) per-scene downstream confusion matrices on hidden px, groups)."""
    rs = [r for r in eval_scenes(res, level) if "downstream_cm" in r]
    return np.array([r["downstream_cm"][method] for r in rs], float), [r["aoi"] for r in rs]


def align_evals(res_a: Dict, res_b: Dict, level: str, metric: str = "psnr", method: str = "model"):
    """Pair two fusion evals (e.g. two checkpoints) on their common (aoi, date) scenes. Masks are identical by design
    (same seeds), which is what makes this a paired comparison. -> (a, b, groups, keys)."""
    ka = {(r["aoi"], r["date"]): r for r in eval_scenes(res_a, level)}
    kb = {(r["aoi"], r["date"]): r for r in eval_scenes(res_b, level)}
    keys = sorted(set(ka) & set(kb))
    return (np.array([ka[k][method][metric] for k in keys], float), np.array([kb[k][method][metric] for k in keys], float),
            [k[0] for k in keys], keys)


def bench_raw(res: Dict) -> Dict:
    """Accept either the full {'raw', 'aggregate'} file or the raw dict itself."""
    return res["raw"] if "raw" in res else res


def bench_rows(raw: Dict, level: Optional[str] = None) -> Dict[Tuple[str, str], List[str]]:
    """Group pipeline keys ('fusion:p2_crcdnet_s1|trained:c01_p2_saropt_s0') into rows (fill_group, clf_group) whose
    members differ only by the _s<seed> suffix. Mirrors evaluation/landcover_benchmark.pipeline_rows."""
    sc = [s for s in raw["scenes"] if level is None or s["level"] == level]
    rows = defaultdict(list)
    for k in sc[0]["hidden"]:
        fill, clf = k.split("|")
        fg = fill if ":" not in fill else "fusion:" + _seed_stem(fill.split(":", 1)[1])
        cg = clf if ":" not in clf else "trained:" + _seed_stem(clf.split(":", 1)[1])
        rows[(fg, cg)].append(k)
    return dict(rows)


def row_name(row: Tuple[str, str]) -> str:
    return f"{row[0]} | {row[1]}"


def bench_cms(raw: Dict, level: str, members: Sequence[str], region: str = "hidden") -> Tuple[np.ndarray, List[str]]:
    """(n_scenes, 5, 5) confusion matrices of one pipeline row, pooled (summed) over its seed members; groups = AOI."""
    sc = sorted((s for s in raw["scenes"] if s["level"] == level), key=lambda s: (s["aoi"], s["date"]))
    cms = np.array([np.sum([s[region][k] for k in members], 0) for s in sc], float)
    return cms, [s["aoi"] for s in sc]


def default_bench_contrasts(raw: Dict, level: str) -> List[Tuple[Tuple[str, str], Tuple[str, str]]]:
    """The same contrast family evaluation/landcover_benchmark.aggregate reports, as (row_a, row_b) pairs."""
    rows = bench_rows(raw, level)
    trained = sorted({cg for _, cg in rows if cg.startswith("trained")})
    fusions = sorted({fg for fg, _ in rows if fg.startswith("fusion")})
    out = []
    for cg in trained:
        if ("nofill", cg) in rows and ("gaussian", cg) in rows:
            out.append((("nofill", cg), ("gaussian", cg)))
        for fg in fusions:
            if ("nofill", cg) in rows:
                out.append((("nofill", cg), (fg, cg)))
            out.append(((fg, cg), ("gaussian", cg)))
    for fg in fusions:
        if (fg, "rule") in rows:
            out.append(((fg, "rule"), ("gaussian", "rule")))
    return out


def analyze_eval(res: Dict, level: str = "headline_25", metrics=FUSION_METRICS, downstream=True,
                 n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED) -> List[Dict]:
    """Claim family for one fusion eval file: model vs Gaussian on each metric (+ downstream mIoU and per-class).
    Metrics the file does not carry are skipped, so old files give exactly the claims they always gave."""
    recs = []
    rows = eval_scenes(res, level)
    for m in (m for m in metrics if has_metric(rows, m, "model", "gaussian_fill")):
        a, b, g = eval_metric_pairs(res, level, m)
        recs.append(compare_metric(a, b, g, f"model vs gaussian_fill [{m}]", m, n_boot, seed))
    if downstream and any("downstream_cm" in s for s in res["scenes"]):
        A, g = eval_downstream_cms(res, level, "model")
        B, _ = eval_downstream_cms(res, level, "gaussian_fill")
        recs.append(compare_cm(A, B, g, "downstream model vs gaussian_fill [mIoU]", "mIoU", n_boot, seed))
        for c in CLASS_NAMES:
            recs.append(compare_cm(A, B, g, f"downstream model vs gaussian_fill [IoU {c}]", c, n_boot, seed))
    return family_verdicts(recs)


def analyze_benchmark(res: Dict, level: str = "headline_25", region: str = "hidden", per_class: bool = False,
                      n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED) -> List[Dict]:
    """Claim family for a land-cover benchmark file: the standard contrasts on mIoU (optionally per class)."""
    raw = bench_raw(res)
    rows = bench_rows(raw, level)
    recs = []
    for ra, rb in default_bench_contrasts(raw, level):
        A, g = bench_cms(raw, level, rows[ra], region)
        B, _ = bench_cms(raw, level, rows[rb], region)
        name = f"{ra[0]} vs {rb[0]} | {ra[1]}" if ra[1] == rb[1] else f"{row_name(ra)} vs {row_name(rb)}"
        recs.append(compare_cm(A, B, g, name + " [mIoU]", "mIoU", n_boot, seed))
        if per_class:
            for c in CLASS_NAMES:
                recs.append(compare_cm(A, B, g, name + f" [IoU {c}]", c, n_boot, seed))
    return family_verdicts(recs)


# ---------------------------------------------------------------- Stage B: classifier benchmark files
# logs/classifier_benchmark_<name>_<split>.json = {"raw": evaluation.classifier_benchmark.run(...), "aggregate": ...}.
# Raw keys are 'pipeline|checkpoint' (no 'trained:' prefix); rows = (pipeline group, classifier family).
CLF_BENCH_MIN_AOIS = 3  # evaluation/classifier_benchmark.MIN_AOIS: fewer AOIs -> every contrast is "insufficient"


def clf_pipeline_group(p: str) -> str:
    return p if not p.startswith("fusion:") else "fusion:" + _seed_stem(p.split(":", 1)[1])


def clf_pipeline_order(pipes: Iterable[str]) -> List[str]:
    """true, nofill, gaussian, then fusion groups by name (evaluation/classifier_benchmark.aggregate order)."""
    return sorted(set(pipes), key=lambda p: (0 if p == "true" else 1 if p == "nofill" else 2 if p == "gaussian" else 3, p))


def clf_bench_scenes(raw: Dict, level: str) -> List[Dict]:
    """Scenes of one level in FILE order (the order the benchmark bootstrapped them in, so scene CIs match)."""
    return [s for s in raw["scenes"] if s["level"] == level]


def clf_bench_rows(raw: Dict, level: Optional[str] = None) -> Dict[Tuple[str, str], List[str]]:
    """{(pipeline_group, family): [raw keys]}: seeds of a classifier and fusion seed members pool into one row.
    Mirrors evaluation/classifier_benchmark.rows_of."""
    sc = [s for s in raw["scenes"] if level is None or s["level"] == level]
    rows = defaultdict(list)
    for k in sc[0]["hidden"]:
        p, c = k.split("|")
        rows[(clf_pipeline_group(p), _seed_stem(c))].append(k)
    return dict(rows)


def clf_bench_cms(raw: Dict, level: str, members: Sequence[str], region: str = "hidden") -> Tuple[np.ndarray, List[str]]:
    sc = clf_bench_scenes(raw, level)
    return np.array([np.sum([s[region][k] for k in members], 0) for s in sc], float), [s["aoi"] for s in sc]


def default_clf_bench_contrasts(raw: Dict, level: str, ref: Optional[str] = None) -> List[Tuple[str, Tuple, Tuple, str]]:
    """The contrast family evaluation/classifier_benchmark.aggregate reports, in its order:
    [(name, row_a, row_b, kind)] with kind 'family' (family vs ref on one pipeline) or 'pipeline' (pipelines compared
    for one family). Names match the benchmark's ('A vs B @ pipeline' / 'P1 vs P2 @ family')."""
    rows = clf_bench_rows(raw, level)
    fams = sorted({f for _, f in rows})
    pipes = clf_pipeline_order(p for p, _ in rows)
    refam = ref if ref in fams else (fams[0] if fams else None)
    out = []
    for p in pipes:
        for f in fams:
            if f != refam and (p, f) in rows and (p, refam) in rows:
                out.append((f"{f} vs {refam} @ {p}", (p, f), (p, refam), "family"))
    fus = [p for p in pipes if p.startswith("fusion:")]
    for f in fams:
        cand = [("nofill vs gaussian", ("nofill", f), ("gaussian", f))]
        for fp in fus:
            cand += [(f"{fp} vs gaussian", (fp, f), ("gaussian", f)), (f"nofill vs {fp}", ("nofill", f), (fp, f))]
        out += [(f"{nm} @ {f}", a, b, "pipeline") for nm, a, b in cand if a in rows and b in rows]
    return out


def analyze_classifier_benchmark(res: Dict, level: str = "headline_25", ref: Optional[str] = None,
                                 per_class: bool = False, region: str = "hidden", n_boot: int = DEFAULT_N_BOOT,
                                 seed: int = DEFAULT_SEED) -> List[Dict]:
    """Claim family of a Stage B classifier-benchmark file, recomputed from the per-scene confusion matrices.

    mIoU contrasts (family vs reference per pipeline, then pipeline vs pipeline per family) are Holm-corrected as one
    family; with per_class=True the per-class IoU contrasts of 'family vs reference' follow as a SEPARATE Holm family
    (record["claim_family"] = "mIoU" / "per_class"), exactly as evaluation/classifier_benchmark.aggregate does. With
    fewer than CLF_BENCH_MIN_AOIS AOIs every verdict is 'insufficient'. ref defaults to the file's reference family.
    """
    raw = bench_raw(res)
    if ref is None:
        ref = (res.get("aggregate", {}).get(level) or {}).get("ref")
    rows = clf_bench_rows(raw, level)
    recs, cls = [], []
    for name, ra, rb, kind in default_clf_bench_contrasts(raw, level, ref):
        A, g = clf_bench_cms(raw, level, rows[ra], region)
        B, _ = clf_bench_cms(raw, level, rows[rb], region)
        rec = compare_cm(A, B, g, name, "mIoU", n_boot, seed)
        rec["contrast_kind"], rec["claim_family"] = kind, "mIoU"
        recs.append(rec)
        if per_class and kind == "family":
            for ci, cname in enumerate(CLASS_NAMES):
                r = compare_cm(A, B, g, f"{name} : {cname}", ci, n_boot, seed)
                r["contrast_kind"], r["claim_family"] = kind, "per_class"
                cls.append(r)
    family_verdicts(recs)
    family_verdicts(cls)
    n_aois = len({s["aoi"] for s in clf_bench_scenes(raw, level)})
    if n_aois < CLF_BENCH_MIN_AOIS:
        for r in recs + cls:
            r["verdict"], r["verdict_reasons"] = "insufficient", [f"only {n_aois} AOI(s) (< {CLF_BENCH_MIN_AOIS})"]
    return recs + cls


# ---------------------------------------------------------------- Stage D: LORO, stress tests, ensemble uncertainty
# Files under logs/stageD/ written by evaluation/loro.py, stress_test.py and uncertainty.py. Their per-scene records
# keep the eval_fusion keys (model / gaussian_fill metric dicts, downstream_cm), so the scalar and confusion-matrix
# machinery above applies unchanged; these adapters only choose the pairs and the clusters.
LORO_FUSION_PAIRS = (("model", "gaussian_fill"),)
LORO_DOWNSTREAM_PAIRS = (("model", "gaussian_fill"), ("cloud_masked_sar_fallback", "gaussian_fill"))


def _scene_key(s: Dict) -> Tuple[str, str]:
    return (s["aoi"], str(s["date"]))


def loro_scenes(res: Dict, level: str) -> List[Dict]:
    """Held-out scenes of a LORO summary (loro_<name>_summary.json) or one fold file at one level, sorted by AOI/date."""
    return sorted((s for s in res["scenes"] if s["level"] == level), key=_scene_key)


def _cluster_labels(scenes: Sequence[Dict], cluster: str, res: Optional[Dict] = None) -> List[str]:
    if cluster == "aoi":
        return [s["aoi"] for s in scenes]
    if cluster == "region":
        fallback = (res or {}).get("region")
        return [s.get("region") or fallback or s["aoi"] for s in scenes]
    raise ValueError(f"cluster must be 'aoi' or 'region', got {cluster!r}")


def analyze_loro(res: Dict, level: str = "headline_25", cluster: str = "region", per_class: bool = False,
                 n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED) -> List[Dict]:
    """Claim family for a LORO result pooled over all held-out regions.

    cluster='region' resamples whole held-out regions (6 clusters: the honest unit for "does it transfer to an unseen
    region"); 'aoi' resamples AOIs (31 clusters; what loro.aggregate's stats preview does, anti-conservative when AOIs
    of one region are correlated).
      fusion:     model vs gaussian_fill on PSNR / SSIM; with downstream CMs also mIoU of model fill vs Gaussian fill
                  and no fill (cloud_masked_sar_fallback) vs Gaussian fill (+ per-class IoU with per_class=True).
      classifier: no_fill vs true_optical mIoU on hidden pixels (how much the cloud costs on an unseen region).
    """
    sc = loro_scenes(res, level)
    if not sc:
        return []
    g = _cluster_labels(sc, cluster, res)
    recs = []
    if res.get("kind", "fusion") == "fusion":
        for a, b in LORO_FUSION_PAIRS:
            for m in FUSION_METRICS:
                if a in sc[0] and b in sc[0] and has_metric(sc, m, a, b):
                    recs.append(compare_metric([s[a][m] for s in sc], [s[b][m] for s in sc], g, f"{a} vs {b} [{m}]",
                                               m, n_boot, seed))
        ds = [s for s in sc if "downstream_cm" in s]
        if len(ds) == len(sc):
            for a, b in LORO_DOWNSTREAM_PAIRS:
                if a in sc[0]["downstream_cm"] and b in sc[0]["downstream_cm"]:
                    A = np.array([s["downstream_cm"][a] for s in sc], float)
                    B = np.array([s["downstream_cm"][b] for s in sc], float)
                    recs.append(compare_cm(A, B, g, f"downstream {a} vs {b} [mIoU]", "mIoU", n_boot, seed))
                    if per_class:
                        recs += [compare_cm(A, B, g, f"downstream {a} vs {b} [IoU {c}]", c, n_boot, seed) for c in CLASS_NAMES]
    else:
        A = np.array([s["cm"]["no_fill"] for s in sc], float)
        B = np.array([s["cm"]["true_optical"] for s in sc], float)
        recs.append(compare_cm(A, B, g, "no_fill vs true_optical [mIoU]", "mIoU", n_boot, seed))
        if per_class:
            recs += [compare_cm(A, B, g, f"no_fill vs true_optical [IoU {c}]", c, n_boot, seed) for c in CLASS_NAMES]
    for r in recs:
        r["cluster"] = cluster
    return family_verdicts(recs)


STRESS_PIPELINES = ("cloud_masked_sar_fallback", "model")


def stress_paired_conditions(res: Dict, baseline: str = "baseline") -> List[str]:
    """Conditions that hide the SAME pixels as the baseline (headline mask): SAR noise / missing SAR / date shift /
    context. Cloud-cover conditions hide different pixels, so a paired delta vs the baseline is not defined for them."""
    out = []
    for c in res.get("conditions", []):
        mask = c.get("mask") or ["?"]
        if c["id"] != baseline and mask[0] == "headline":
            out.append(c["id"])
    return out


def analyze_stress(res: Dict, conditions: Optional[Sequence[str]] = None, pipelines: Sequence[str] = STRESS_PIPELINES,
                   fusion_metric: Optional[str] = "psnr", baseline: str = "baseline", n_boot: int = DEFAULT_N_BOOT,
                   seed: int = DEFAULT_SEED) -> List[Dict]:
    """Claim family 'condition vs baseline' for a stress file (logs/stageD/stress_<name>.json), paired by scene.

    For each condition (default: stress_paired_conditions) and pipeline: mIoU of the stressed run minus the baseline
    on the same hidden pixels (AOI-cluster bootstrap); and, where the fusion model ran, its PSNR minus the baseline.
    Negative = the stress hurts. Holm over every record returned."""
    base = {_scene_key(s): s for s in res["scenes"] if s["level"] == baseline}
    conds = list(conditions) if conditions is not None else stress_paired_conditions(res, baseline)
    recs = []
    for cid in conds:
        sc = sorted((s for s in res["scenes"] if s["level"] == cid and _scene_key(s) in base), key=_scene_key)
        if not sc:
            continue
        b = [base[_scene_key(s)] for s in sc]
        g = [s["aoi"] for s in sc]
        for p in pipelines:
            if all("downstream_cm" in x and p in x["downstream_cm"] for x in sc + b):
                A = np.array([s["downstream_cm"][p] for s in sc], float)
                B = np.array([x["downstream_cm"][p] for x in b], float)
                r = compare_cm(A, B, g, f"{cid} vs {baseline} @ {p} [mIoU]", "mIoU", n_boot, seed)
                r.update(condition=cid, pipeline=p)
                recs.append(r)
        if fusion_metric and all("model" in x for x in sc + b):
            r = compare_metric([s["model"][fusion_metric] for s in sc], [x["model"][fusion_metric] for x in b], g,
                               f"{cid} vs {baseline} @ fusion fill [{fusion_metric}]", fusion_metric, n_boot, seed)
            r.update(condition=cid, pipeline="model")
            recs.append(r)
    return family_verdicts(recs)


def analyze_uncertainty(res: Dict, n_boot: int = DEFAULT_N_BOOT, seed: int = DEFAULT_SEED) -> List[Dict]:
    """Does the seed ensemble beat one member? (logs/stageD/uncertainty_<name>.json)
      classifier: ensemble vs member-0 mIoU per condition, from the per-scene confusion matrices;
      fusion:     PSNR of the ensemble mean vs the mean member PSNR per level (paired per scene)."""
    recs = []
    levels = list(res.get("levels", {})) or sorted({s["level"] for s in res["scenes"]})
    for lv in levels:
        sc = sorted((s for s in res["scenes"] if s["level"] == lv), key=_scene_key)
        if not sc:
            continue
        g = [s["aoi"] for s in sc]
        if res.get("kind") == "classifier":
            A = np.array([s["cm"]["ensemble"] for s in sc], float)
            B = np.array([s["cm"]["single"] for s in sc], float)
            r = compare_cm(A, B, g, f"ensemble vs single @ {lv} [mIoU]", "mIoU", n_boot, seed)
        else:
            r = compare_metric([s["psnr_ensemble_mean"] for s in sc], [float(np.mean(s["psnr_members"])) for s in sc], g,
                               f"ensemble mean vs mean member @ {lv} [psnr]", "psnr", n_boot, seed)
        r["level"] = lv
        recs.append(r)
    return family_verdicts(recs)


# ---------------------------------------------------------------- Stage C: change-detection benchmark files
# logs/change_benchmark_<name>_<split>.json = {"raw", "aggregate": {"blocks": {"<level>|<scenario>|<pairs>": {...}}}}.
# Its contrasts are already stats-style comparison records (F1(A) - F1(B) from pooled [tp, fp, fn, tn] counts with the
# scene/AOI bootstrap weights above); they carry no verdict, so Stage E applies the rule here.
# Minimum meaningful F1 difference per change type: PROPOSED (same status as DEFAULT_MID), needs the user's sign-off.
CHANGE_F1_MID = 0.02
CHANGE_TYPES = ("urban_gain", "forest_loss", "water_change")


def change_default_block(res: Dict) -> Optional[str]:
    """'headline_25|t2|all' when present, else the first '<level>|<scenario>|all' block."""
    blocks = res.get("aggregate", {}).get("blocks", {})
    if "headline_25|t2|all" in blocks:
        return "headline_25|t2|all"
    return next((k for k in blocks if k.endswith("|all")), next(iter(blocks), None))


def analyze_change_benchmark(res: Dict, block: Optional[str] = None, mid: Optional[float] = None) -> List[Dict]:
    """Verdicts for one block's contrasts: pipeline contrasts on hidden pixels and calibrated-vs-argmax on the whole
    region (the regions the benchmark's markdown reports); NaN differences are dropped. One Holm family per call.
    Returns copies (the file is not modified); each record gets 'block' and 'mode'."""
    import copy

    block = block or change_default_block(res)
    B = res.get("aggregate", {}).get("blocks", {}).get(block) or {}
    recs = []
    for c in B.get("contrasts", []):
        shown = "whole" if c["name"].startswith("calibrated") else "hidden"
        if c.get("region") != shown or c.get("mean_diff") is None or not np.isfinite(c["mean_diff"]):
            continue
        r = copy.deepcopy(c)
        r["block"] = block
        r["mode"] = "calibrated vs argmax" if c["name"].startswith("calibrated") else c["name"].rsplit(" | ", 1)[-1]
        recs.append(r)
    m = CHANGE_F1_MID if mid is None else mid
    return family_verdicts(recs, mid={f"f1_{t}": m for t in CHANGE_TYPES})


# ================================================================ reporting
def _fmt_ci(ci):
    return f"[{ci[0]:+.4f}, {ci[1]:+.4f}]" if ci and all(np.isfinite(ci)) else "-"


def claim_label(r: Dict) -> str:
    """The claim name, safe inside a markdown table cell (no '|'). Change-benchmark claims, whose name alone does not
    say which change type and region they score, also get '<type> (<region>)'."""
    label = r["name"].replace(" | ", ", ").replace("|", "/")
    if r.get("type") in CHANGE_TYPES:
        label += f", {r['type']} ({r.get('region', '?')})"
    return label


def to_markdown(records: List[Dict], title: str = "") -> str:
    lines = [f"### {title}"] if title else []
    lines.append("| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | "
                 "AOIs improved | d_z | verdict |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in records:
        e = r.get("effect", {})
        dz = e.get("d_z_aoi") if r["kind"] == "cm" else e.get("d_z")
        fa = e.get("frac_aois_improved", float("nan"))  # already direction-aware for lower-is-better metrics
        pa = r.get("p_aoi_adj")
        lines.append(
            f"| {claim_label(r)} | {r['mean_diff']:+.4f} | {_fmt_ci(r.get('scene', {}).get('ci'))} | "
            f"{_fmt_ci(r.get('aoi', {}).get('ci'))} | {r.get('aoi', {}).get('p', float('nan')):.3g} | "
            f"{'-' if pa is None else f'{pa:.3g}'} | {r['sign_flip']['p']:.3g} | {fa:.0%} | "
            f"{'-' if dz is None or not np.isfinite(dz) else f'{dz:+.2f}'} | **{r.get('verdict', '?')}** |")
    lines.append("\nRule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels "
                 "or reconstruction of synthetic-cloud pixels, not ground truth.")
    return "\n".join(lines)


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


def result_kind(res: Dict) -> str:
    """Which saved result file this is, from its structure (file names are not trusted):
    classifier_benchmark (Stage B), change_benchmark (Stage C), loro / stress / uncertainty (Stage D),
    benchmark (landcover_benchmark), or eval (a fusion post-hoc eval)."""
    raw = res.get("raw") if isinstance(res.get("raw"), dict) else None
    if raw is not None and "calib_split" in raw and "clf" in raw:
        return "classifier_benchmark"
    if "blocks" in (res.get("aggregate") or {}):
        return "change_benchmark"
    if "regions_found" in res and "per_region" in res:
        return "loro"
    if "members" in res and "kind" in res:
        return "uncertainty"
    if "clf_ckpt" in res or "fusion_ckpt" in res or "conditions" in res:
        return "stress"
    if raw is not None or ("scenes" in res and res["scenes"] and "hidden" in res["scenes"][0]):
        return "benchmark"
    return "eval"


# Result types whose claims are recomputed from per-scene rows, so dropping scenes really changes the claims.
# Change benchmarks carry precomputed contrasts (aggregate.blocks); drop_aois rebuilds those from the saved raw pairs.
FILTERABLE_KINDS = ("eval", "benchmark", "classifier_benchmark", "loro", "stress", "uncertainty")


def _drop_change_aois(res: Dict, aois: set) -> Dict:
    """Change benchmark without `aois`: drop their pairs and AP histograms from `raw`, then rebuild every block's rows
    and contrasts with change_benchmark.aggregate (the benchmark's own bootstrap size 2000 and seed 0). No model runs;
    the input is never mutated."""
    import sys

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if root not in sys.path:
        sys.path.insert(0, root)
    from evaluation import change_benchmark as CB  # lazy: it imports torch

    raw = res["raw"]
    if "pairs" not in raw or "hist" not in raw:
        raise ValueError("cannot drop AOIs from this change_benchmark file: it has no raw pairs to rebuild from")
    new_raw = dict(raw, pairs=[p for p in raw["pairs"] if p["aoi"] not in aois],
                   hist={k: {t: {a: v for a, v in by.items() if a not in aois} for t, by in H.items()}
                         for k, H in raw["hist"].items()},
                   aois=[a for a in raw.get("aois", []) if a not in aois])
    if not new_raw["pairs"]:
        raise ValueError(f"no pairs left after dropping {sorted(aois)}")
    return dict(res, raw=new_raw, aggregate=CB.aggregate(new_raw))


def drop_aois(res: Dict, aois: Iterable[str]) -> Dict:
    """Shallow copy of a saved result without the scenes of `aois`; the input is never mutated. Used for the
    pre-registered sensitivity analysis (every headline val claim also without dubai_islands_v2, see
    docs/program_status.md decisions of 25 Nov)."""
    aois = set(aois)
    if not aois:
        return res
    kind = result_kind(res)
    if kind == "change_benchmark":
        return _drop_change_aois(res, aois)
    if kind not in FILTERABLE_KINDS:
        raise ValueError(f"cannot drop AOIs from a {kind} file: its claims are not recomputed from scene rows")
    out = dict(res)
    if isinstance(res.get("raw"), dict) and "scenes" in res["raw"]:
        out["raw"] = dict(res["raw"], scenes=[s for s in res["raw"]["scenes"] if s["aoi"] not in aois])
    else:
        out["scenes"] = [s for s in res["scenes"] if s["aoi"] not in aois]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Paired bootstrap claims from saved CRCD-Net result files (no compute).")
    ap.add_argument("files", nargs="+", help="any saved result file: fusion eval, land-cover / classifier / change benchmark, LORO, stress, uncertainty")
    ap.add_argument("--vs", default="", help="second fusion eval file: compare checkpoints A (files[0]) vs B")
    ap.add_argument("--downstream", action="store_true",
                    help="with --vs: also compare land cover (the classifier's mIoU on each fill's hidden pixels), "
                         "as its own Holm family; needs both files scored with the same classifier")
    ap.add_argument("--level", default="headline_25")
    ap.add_argument("--n-boot", type=int, default=DEFAULT_N_BOOT)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--per-class", action="store_true", help="benchmark files: add per-class IoU claims")
    ap.add_argument("--cluster", default="region", choices=("region", "aoi"),
                    help="LORO files: bootstrap unit (held-out regions, the default, or AOIs)")
    ap.add_argument("--json-out", default="")
    ap.add_argument("--exclude-aoi", action="append", default=[], metavar="AOI",
                    help="drop this AOI's scenes before every claim (sensitivity analysis); repeatable")
    a = ap.parse_args(argv)
    allrecs = {}
    tag = f" without {', '.join(a.exclude_aoi)}" if a.exclude_aoi else ""
    if a.vs:
        ra, rb = drop_aois(load_json(a.files[0]), a.exclude_aoi), drop_aois(load_json(a.vs), a.exclude_aoi)
        recs = []
        both = eval_scenes(ra, a.level) + eval_scenes(rb, a.level)
        for m in (m for m in FUSION_METRICS if has_metric(both, m, "model")):
            x, y, g, _ = align_evals(ra, rb, a.level, m)
            recs.append(compare_metric(x, y, g, f"{_seed_stem(a.files[0])} vs {_seed_stem(a.vs)} [{m}]", m, a.n_boot, a.seed))
        family_verdicts(recs)
        print(to_markdown(recs, f"{a.files[0]} vs {a.vs} ({a.level}){tag}"))
        allrecs["pair"] = recs
        if a.downstream:  # land cover on each checkpoint's fill: its own Holm family, so "pair" is unchanged
            if ra.get("downstream_clf") != rb.get("downstream_clf"):
                raise SystemExit(f"--downstream: the files used different classifiers ({ra.get('downstream_clf')} vs "
                                 f"{rb.get('downstream_clf')}), so the difference would not be the fill's")
            ka = {(r["aoi"], r["date"]): r for r in eval_scenes(ra, a.level) if "model" in r.get("downstream_cm", {})}
            kb = {(r["aoi"], r["date"]): r for r in eval_scenes(rb, a.level) if "model" in r.get("downstream_cm", {})}
            keys = sorted(set(ka) & set(kb))
            if not keys:
                raise SystemExit("--downstream: no common scene has a downstream confusion matrix in both files")
            A = np.array([ka[k]["downstream_cm"]["model"] for k in keys], float)
            B = np.array([kb[k]["downstream_cm"]["model"] for k in keys], float)
            g = [k[0] for k in keys]
            sa, sb = _seed_stem(a.files[0]), _seed_stem(a.vs)
            drecs = [compare_cm(A, B, g, f"downstream {sa} vs {sb} [mIoU]", "mIoU", a.n_boot, a.seed)]
            if a.per_class:
                drecs += [compare_cm(A, B, g, f"downstream {sa} vs {sb} [IoU {c}]", c, a.n_boot, a.seed) for c in CLASS_NAMES]
            family_verdicts(drecs)
            print()
            print(to_markdown(drecs, f"land cover on each fill, classifier {ra.get('downstream_clf')} ({a.level}){tag}; "
                                     "agreement with Dynamic World, not ground truth"))
            allrecs["downstream"] = drecs
    else:
        for path in a.files:
            res = drop_aois(load_json(path), a.exclude_aoi)
            kind = result_kind(res)
            if kind == "classifier_benchmark":
                recs = analyze_classifier_benchmark(res, a.level, per_class=a.per_class, n_boot=a.n_boot, seed=a.seed)
            elif kind == "change_benchmark":
                recs = analyze_change_benchmark(res)
            elif kind == "loro":
                recs = analyze_loro(res, a.level, cluster=a.cluster, per_class=a.per_class, n_boot=a.n_boot, seed=a.seed)
            elif kind == "uncertainty":
                recs = analyze_uncertainty(res, n_boot=a.n_boot, seed=a.seed)
            elif kind == "stress":
                recs = analyze_stress(res, n_boot=a.n_boot, seed=a.seed)
            elif kind == "benchmark":
                recs = analyze_benchmark(res, a.level, per_class=a.per_class, n_boot=a.n_boot, seed=a.seed)
            else:
                recs = analyze_eval(res, a.level, n_boot=a.n_boot, seed=a.seed)
            print(to_markdown(recs, f"{os.path.basename(path)} ({a.level}){tag}").encode("ascii", "replace").decode())
            print()
            allrecs[path] = recs
    if a.json_out:
        with open(a.json_out, "w", encoding="utf-8") as f:
            json.dump(_jsonable(allrecs), f, indent=1)


if __name__ == "__main__":
    main()
