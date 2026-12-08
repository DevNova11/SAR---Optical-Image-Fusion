"""Image helpers shared by the dashboard and make_figures.py: numpy in, numpy / matplotlib out.

Comparisons between gap-filling methods are only honest if every panel uses the SAME display stretch.
A per-image stretch would brighten a fill that is too dark (the Bare Land failure on Dubai sand) and hide
exactly the error we want to show. So: compute limits once from the reference (cloud-free) image with
``stretch_limits`` and pass them to ``s2_to_rgb`` for every method.

Band order follows the data contract: S2 = [B2, B3, B4, B8] reflectance (0..~0.5), S1 = [VV, VH] in dB.
matplotlib is imported lazily so array helpers work without it.
"""
from __future__ import annotations

import io
from typing import Dict, Mapping, Optional, Sequence, Tuple

import numpy as np

# Same as semantics.land_cover_classifier.LAND_COVER_CLASSES (a test keeps them in sync).
CLASS_NAMES = ["Forest", "Agriculture", "Urban", "Bare Land", "Water"]
CLASS_COLORS = ["#2ca02c", "#98df8a", "#d62728", "#ff7f0e", "#1f77b4"]
CLASS_RGB = np.array([(44, 160, 44), (152, 223, 138), (214, 39, 40), (255, 127, 14), (31, 119, 180)], np.uint8)
IGNORE_RGB = (40, 40, 40)
NODATA = -9999.0
RGB_BANDS = (2, 1, 0)  # B4, B3, B2 out of [B2, B3, B4, B8]


def _valid(img: np.ndarray, valid: Optional[np.ndarray]) -> np.ndarray:
    v = np.isfinite(img).all(-1) & (img != NODATA).all(-1)
    return v if valid is None else (v & valid)


def stretch_limits(s2: np.ndarray, valid: Optional[np.ndarray] = None, bands: Sequence[int] = RGB_BANDS,
                   pct: Tuple[float, float] = (2.0, 98.0)) -> Tuple[np.ndarray, np.ndarray]:
    """Per-band (low, high) percentiles of a reference S2 image over its valid pixels. Reuse for every panel."""
    s2 = np.asarray(s2, np.float64)
    v = _valid(s2, valid)
    sel = s2[..., list(bands)][v] if v.any() else np.zeros((1, len(bands)))
    lo, hi = np.percentile(sel, pct, axis=0)
    hi = np.where(hi - lo < 1e-6, lo + 1e-6, hi)
    return lo, hi


def s2_to_rgb(s2: np.ndarray, limits: Optional[Tuple[np.ndarray, np.ndarray]] = None, valid: Optional[np.ndarray] = None,
              bands: Sequence[int] = RGB_BANDS, gamma: float = 1.0) -> np.ndarray:
    """(H, W, 4) reflectance -> (H, W, 3) float RGB in [0, 1]. Invalid pixels are black."""
    s2 = np.asarray(s2, np.float64)
    lo, hi = limits if limits is not None else stretch_limits(s2, valid, bands)
    rgb = (s2[..., list(bands)] - lo) / (hi - lo)
    rgb = np.clip(np.nan_to_num(rgb, nan=0.0), 0.0, 1.0)
    if gamma != 1.0:
        rgb = rgb ** (1.0 / gamma)
    rgb[~_valid(s2, valid)] = 0.0
    return rgb


def sar_to_gray(s1: np.ndarray, band: int = 0, db_range: Tuple[float, float] = (-25.0, 0.0)) -> np.ndarray:
    """(H, W, 2) dB -> (H, W, 3) grey RGB in [0, 1] with a FIXED dB range (comparable across scenes)."""
    s1 = np.asarray(s1, np.float64)
    x = s1[..., band]
    g = np.clip((x - db_range[0]) / (db_range[1] - db_range[0]), 0.0, 1.0)
    g[~np.isfinite(x) | (x == NODATA)] = 0.0
    return np.repeat(g[..., None], 3, axis=-1)


def class_map_to_rgb(class_map: np.ndarray, ignore_value: int = 255, mask: Optional[np.ndarray] = None) -> np.ndarray:
    """(H, W) ints in 0..4 (255 = ignore) -> (H, W, 3) uint8. Pixels outside `mask` get the ignore colour."""
    cm = np.asarray(class_map)
    out = np.empty(cm.shape + (3,), np.uint8)
    out[:] = IGNORE_RGB
    ok = (cm >= 0) & (cm < len(CLASS_RGB)) & (cm != ignore_value)
    if mask is not None:
        ok &= mask
    out[ok] = CLASS_RGB[cm[ok].astype(np.int64)]
    return out


def overlay_mask(rgb: np.ndarray, mask: np.ndarray, color=(1.0, 1.0, 1.0), alpha: float = 0.45,
                 outline: bool = True) -> np.ndarray:
    """Tint `mask` pixels (e.g. the synthetic cloud) and optionally draw its 1-px outline. Float RGB in [0, 1]."""
    img = np.asarray(rgb, np.float64)
    if img.dtype == np.uint8 or img.max() > 1.0:
        img = img / 255.0
    img = img.copy()
    m = np.asarray(mask, bool)
    col = np.asarray(color, np.float64)
    img[m] = (1 - alpha) * img[m] + alpha * col
    if outline:
        edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
        img[edge] = col
    return np.clip(img, 0.0, 1.0)


def error_map(pred: np.ndarray, target: np.ndarray, mask: Optional[np.ndarray] = None) -> np.ndarray:
    """Per-pixel RMSE across bands; NaN outside `mask`."""
    e = np.sqrt(((np.asarray(pred, np.float64) - np.asarray(target, np.float64)) ** 2).mean(-1))
    if mask is not None:
        e = np.where(mask, e, np.nan)
    return e


def disagreement_map(class_map: np.ndarray, labels: np.ndarray, mask: Optional[np.ndarray] = None,
                     ignore_value: int = 255) -> np.ndarray:
    """(H, W, 3) float: green = agrees with the label, red = disagrees, dark = not scored."""
    ok = labels != ignore_value
    if mask is not None:
        ok &= mask
    out = np.full(class_map.shape + (3,), 0.12)
    out[ok & (class_map == labels)] = (0.20, 0.75, 0.35)
    out[ok & (class_map != labels)] = (0.85, 0.20, 0.20)
    return out


def class_fractions(class_map: np.ndarray, mask: Optional[np.ndarray] = None) -> Dict[str, float]:
    cm = np.asarray(class_map)
    sel = cm[mask] if mask is not None else cm.ravel()
    sel = sel[(sel >= 0) & (sel < len(CLASS_NAMES))]
    n = max(sel.size, 1)
    return {name: float((sel == i).sum() / n) for i, name in enumerate(CLASS_NAMES)}


def legend_handles():
    from matplotlib.patches import Patch

    return [Patch(facecolor=c, edgecolor="none", label=n) for n, c in zip(CLASS_NAMES, CLASS_COLORS)]


SEQ_BLUE = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]  # one hue, light -> dark


def seq_cmap():
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list("crcd_seq_blue", SEQ_BLUE)


def plot_result(panels: Mapping[str, np.ndarray], ncols: Optional[int] = None, panel_size: float = 3.2,
                suptitle: str = "", class_legend: bool = False, cmap=None, vmax: Optional[float] = None):
    """Side-by-side panels -> matplotlib Figure. 2-D arrays (e.g. error maps) use a one-hue sequential map (and a
    colour bar), 3-channel arrays are drawn as RGB. Order follows the mapping's order."""
    import matplotlib

    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt

    cmap = cmap or seq_cmap()
    items = list(panels.items())
    n = max(len(items), 1)
    ncols = ncols or min(n, 4)
    nrows = int(np.ceil(n / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(panel_size * ncols, panel_size * nrows + (0.5 if suptitle else 0)),
                             squeeze=False)
    for ax in axes.ravel():
        ax.axis("off")
    for ax, (title, img) in zip(axes.ravel(), items):
        arr = np.asarray(img)
        if arr.ndim == 2:
            im = ax.imshow(arr, cmap=cmap, vmin=0, vmax=vmax if vmax is not None else np.nanmax(arr) if np.isfinite(arr).any() else 1)
            fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
        else:
            ax.imshow(np.clip(arr, 0, 255 if arr.dtype == np.uint8 else 1))
        ax.set_title(title, fontsize=9)
    if class_legend:
        fig.legend(handles=legend_handles(), loc="lower center", ncol=5, fontsize=8, frameon=False)
    if suptitle:
        fig.suptitle(suptitle, fontsize=11)
    fig.tight_layout(rect=(0, 0.05 if class_legend else 0, 1, 1))
    return fig


def figure_to_png_bytes(fig, dpi: int = 150) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight")
    return buf.getvalue()


def to_uint8(rgb: np.ndarray) -> np.ndarray:
    arr = np.asarray(rgb)
    if arr.dtype == np.uint8:
        return arr
    return (np.clip(np.nan_to_num(arr, nan=0.0), 0, 1) * 255).round().astype(np.uint8)
