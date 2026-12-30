"""Matplotlib charts for the dashboard and make_figures.py. Every function returns a Figure.

Inputs are plain dicts / arrays, so the same code renders live dashboard results and saved logs/ results.
All land-cover scores are agreement with Dynamic World weak labels, and the axis labels say so.

Colour rules (validated with the dataviz palette checker, light and dark):
* a method keeps one colour everywhere: fusion = slot 1 blue, Gaussian fill = slot 2 orange, cloud-aware /
  no fill = slot 3 aqua, mean fill = slot 4 yellow; references (true optical, Dynamic World) are neutral grey;
  any other series takes the next free slot in fixed order (never cycled past 8);
* magnitudes use one hue (blue, light -> dark); land-cover classes keep the project's class colours;
* text is ink, never the series colour; grids are hairline and recessive. `theme="dark"` for the dashboard.
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Dict, List, Mapping, Optional, Sequence

import numpy as np

CLASS_NAMES = ["Forest", "Agriculture", "Urban", "Bare Land", "Water"]
CLASS_COLORS = ["#2ca02c", "#98df8a", "#d62728", "#ff7f0e", "#1f77b4"]

SLOTS = {
    "light": ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"],
    "dark": ["#3987e5", "#d95926", "#199e70", "#c98500", "#d55181", "#0ca30c", "#9085e9", "#e66767"],
}
THEMES = {
    "light": {"surface": "#fcfcfb", "ink": "#0b0b0b", "ink2": "#52514e", "muted": "#898781", "grid": "#e1e0d9",
              "axis": "#c3c2b7", "reference": "#898781"},
    "dark": {"surface": "#1a1a19", "ink": "#f0efec", "ink2": "#c3c2b7", "muted": "#898781", "grid": "#2c2c2a",
             "axis": "#383835", "reference": "#c3c2b7"},
}
SEQ_BLUE = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7", "#3987e5", "#2a78d6", "#256abf",
            "#1c5cab", "#184f95", "#104281", "#0d366b"]
STATUS = {"real": "#0ca30c", "negligible": "#898781", "suggestive": "#fab219", "noise": "#898781",
          "insufficient": "#c3c2b7"}

# entity -> slot index (None = neutral reference, INK = the text colour: the updated map, which is no fill and gets no
# ninth hue). Keys are matched on the leading token of a series name.
INK = "ink"
METHOD_SLOT = {
    "fusion": 0, "model": 0, "trained_crcdnet": 0,
    "multidate": 4, "updated": INK,
    "baseline": 1, "gaussian": 1, "gaussian_fill": 1, "gaussian_fill_no_sar": 1,
    "cloud_aware": 2, "nofill": 2, "cloud_masked_sar_fallback": 2,
    "mean_fill": 3, "mean": 3,
    "true": None, "true_optical": None, "Dynamic World": None, "dynamic_world": None, "DW": None,
}
LABEL_ALIASES = {  # human labels used by the dashboard
    "Baseline: Gaussian fill": "baseline", "Trained SAR-optical fusion fill": "fusion",
    "Cloud-aware classifier (no fill)": "cloud_aware",
    "Multi-date fill (other clear dates and radar)": "multidate",
    "Updated map (old maps, corrected by today's radar and fill)": "updated",
}


def _plt():
    import matplotlib

    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt

    return plt


def seq_cmap():
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list("crcd_seq_blue", SEQ_BLUE)


@contextmanager
def _style(theme: str = "light"):
    plt = _plt()
    t = THEMES[theme]
    rc = {
        "figure.facecolor": t["surface"], "axes.facecolor": t["surface"], "savefig.facecolor": t["surface"],
        "axes.edgecolor": t["axis"], "axes.labelcolor": t["ink2"], "axes.titlecolor": t["ink"],
        "xtick.color": t["muted"], "ytick.color": t["muted"], "xtick.labelcolor": t["ink2"], "ytick.labelcolor": t["ink2"],
        "text.color": t["ink"], "grid.color": t["grid"], "grid.linewidth": 0.75, "grid.linestyle": "-",
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 10, "axes.labelsize": 9,
        "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False,
        "font.family": "sans-serif",
    }
    with plt.rc_context(rc):
        yield t


def _key(name: str) -> str:
    name = LABEL_ALIASES.get(name, name)
    return name.split("|")[0].split(":")[0].split(" ")[0].strip()


# Slots a run / checkpoint may take: blue (the fusion slot) then magenta, green, violet, red. Orange, aqua and
# yellow stay reserved for the Gaussian fill, the no-fill classifier and the mean fill in EVERY figure, so a run
# is never drawn in the Gaussian colour. This order passes the validator in both modes (adjacent CVD dE >= 9.9).
RUN_SLOTS = [0, 4, 5, 6, 7]
MAX_RUN_SERIES = len(RUN_SLOTS)


def series_colors(names: Sequence[str], theme: str = "light") -> Dict[str, str]:
    """Fixed entity colours. Runs / unknown series take RUN_SLOTS in order (a second fusion run moves on to
    magenta, ...). Raises if more than MAX_RUN_SERIES runs need colours: cap or facet the chart instead."""
    slots = SLOTS[theme]
    out, used = {}, set()
    for n in names:
        s = METHOD_SLOT.get(LABEL_ALIASES.get(n, n), METHOD_SLOT.get(_key(n), -1))
        if s is None or s == INK:
            out[n] = THEMES[theme][INK if s else "reference"]
        elif s >= 0 and s not in used:
            out[n] = slots[s]
            used.add(s)
    free = [i for i in RUN_SLOTS if i not in used]
    for n in names:
        if n not in out:
            if not free:
                raise ValueError(f"more than {MAX_RUN_SERIES} runs in one chart: fold the rest into 'Other' or facet")
            out[n] = slots[free.pop(0)]
    return out


def order_series(names: Sequence[str]) -> List[str]:
    """Canonical bar order: reference, Gaussian (orange), fusion runs (blue, magenta, ...), no-fill (aqua), mean fill
    (yellow). Validated adjacency: orange never touches yellow (normal-vision dE 13.7, a hard fail)."""
    def rank(n):
        s = METHOD_SLOT.get(LABEL_ALIASES.get(n, n), METHOD_SLOT.get(_key(n), -1))
        return {None: 0, 1: 1, 0: 2, -1: 2, 2: 3, 3: 4}.get(s, 2)
    return sorted(names, key=lambda n: rank(n))  # stable: runs keep their given order


def method_color(name: str, theme: str = "light") -> str:
    return series_colors([name], theme)[name]


def _finite(v):
    return v is not None and np.isfinite(v)


def _legend_below(fig, ax, n_series: int, max_cols: int = 4):
    """Legend in a strip reserved under the axes (and under any rotated tick labels), then lay out the rest. It takes as
    many columns as fit the figure: long method names would else run over its edge, and the last entries with them."""
    if n_series < 2:
        fig.tight_layout()
        return
    handles, labels = ax.get_legend_handles_labels()
    for ncol in range(min(n_series, max_cols), 0, -1):
        legend = fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(0.01, 0.0), ncol=ncol, frameon=False,
                            handlelength=1.4, columnspacing=1.2)
        if ncol == 1 or legend.get_window_extent(fig.canvas.get_renderer()).x1 <= fig.bbox.x1:
            break
        legend.remove()
    nrows = int(np.ceil(n_series / ncol))
    strip = min(0.45, (0.28 * nrows + 0.1) / fig.get_size_inches()[1])
    fig.tight_layout(rect=(0, strip, 1, 1))


def _bars(ax, x, vals, width, color, t, err=None, label=None):
    return ax.bar(x, vals, width, yerr=err, label=label, color=color, edgecolor=t["surface"], linewidth=1.5,
                  capsize=2, error_kw={"ecolor": t["ink2"], "elinewidth": 1})


def grouped_bars(values: Mapping[str, Sequence[Optional[float]]], categories: Sequence[str], ylabel: str = "",
                 title: str = "", errors: Optional[Mapping[str, Sequence]] = None, ylim: Optional[tuple] = None,
                 figsize=(7.5, 3.4), colors: Optional[Mapping[str, str]] = None, theme: str = "light",
                 value_labels: bool = False):
    """values: {series: [value per category]} (None = missing, drawn as a gap). errors: symmetric half-widths or
    (low, high) pairs per value. A legend is always drawn for >= 2 series."""
    plt = _plt()
    with _style(theme) as t:
        fig, ax = plt.subplots(figsize=figsize)
        series = order_series(list(values))
        given = dict(colors or {})
        cols = dict(series_colors([s for s in series if s not in given], theme), **given)
        k = max(len(series), 1)
        width = 0.8 / k
        x = np.arange(len(categories))
        for i, s in enumerate(series):
            vals = np.array([v if _finite(v) else np.nan for v in values[s]], float)
            err = None
            if errors and s in errors and any(_finite(v) if np.ndim(v) == 0 else v is not None for v in errors[s]):
                e = errors[s]
                if e and np.ndim(e[0]) == 1:  # (low, high) per value
                    err = np.array([[vals[j] - lo if _finite(lo) else 0, hi - vals[j] if _finite(hi) else 0]
                                    for j, (lo, hi) in enumerate(e)]).T
                else:
                    err = np.array([v if _finite(v) else 0.0 for v in e], float)
            bars = _bars(ax, x + (i - (k - 1) / 2) * width, vals, width, cols[s], t, err, s)
            if value_labels:
                ax.bar_label(bars, labels=["" if not np.isfinite(v) else f"{v:.2f}" for v in vals], fontsize=6,
                             color=t["ink2"], padding=1)
        ax.set_xticks(x)
        rot = len(categories) > 6 or max((len(str(c)) for c in categories), default=0) > 14
        ax.set_xticklabels(categories, rotation=30 if rot else 0, ha="right" if rot else "center")
        ax.set_ylabel(ylabel)
        if title:
            ax.set_title(title, loc="left")
        if ylim:
            ax.set_ylim(*ylim)
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        _legend_below(fig, ax, k)
    return fig


def metric_bars(metrics: Mapping[str, Optional[float]], ylabel: str, title: str = "",
                ci: Optional[Mapping[str, Sequence[float]]] = None, reference: Optional[float] = None,
                reference_label: str = "", figsize=(5.5, 3.2), theme: str = "light"):
    """One bar per method (direct value labels, so no legend needed); optional (low, high) CIs and a reference line."""
    plt = _plt()
    with _style(theme) as t:
        fig, ax = plt.subplots(figsize=figsize)
        names = list(metrics)
        vals = np.array([metrics[n] if _finite(metrics[n]) else np.nan for n in names], float)
        cols = series_colors(names, theme)
        yerr = None
        if ci:
            yerr = np.array([[vals[i] - ci[n][0] if n in ci and np.isfinite(vals[i]) else 0 for i, n in enumerate(names)],
                             [ci[n][1] - vals[i] if n in ci and np.isfinite(vals[i]) else 0 for i, n in enumerate(names)]])
        bars = _bars(ax, np.arange(len(names)), vals, 0.6, [cols[n] for n in names], t, yerr)
        ax.bar_label(bars, labels=["" if not np.isfinite(v) else f"{v:.3g}" for v in vals], fontsize=7, color=t["ink2"],
                     padding=2)
        ax.set_xticks(range(len(names)))
        ax.set_xticklabels(names, rotation=20, ha="right")
        if reference is not None:
            ax.axhline(reference, color=t["muted"], lw=1)
            if reference_label:
                ax.annotate(reference_label, (len(names) - 0.5, reference), fontsize=7, color=t["ink2"], ha="right",
                            va="bottom")
        ax.set_ylabel(ylabel)
        if title:
            ax.set_title(title, loc="left")
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        fig.tight_layout()
    return fig


def class_fraction_chart(fractions: Mapping[str, Mapping[str, float]], title: str = "Class fractions (hidden pixels)",
                         theme: str = "light"):
    """fractions: {series: {class: fraction}} -> grouped bars by class."""
    vals = {m: [f.get(c) for c in CLASS_NAMES] for m, f in fractions.items() if f}
    return grouped_bars(vals, CLASS_NAMES, ylabel="fraction of pixels", title=title, ylim=(0, 1), theme=theme)


def per_class_iou_chart(iou: Mapping[str, Sequence[Optional[float]]], title: str = "Per-class IoU vs Dynamic World",
                        theme: str = "light", errors=None):
    return grouped_bars(dict(iou), CLASS_NAMES, ylabel="IoU vs DW (weak labels)", title=title, ylim=(0, 1),
                        theme=theme, errors=errors)


def confusion_heatmap(cm, title: str = "", normalize: bool = True, figsize=(4.4, 3.8), theme: str = "light"):
    """Rows = Dynamic World label, columns = prediction. normalize=True shows row fractions (recall per class)."""
    plt = _plt()
    with _style(theme) as t:
        cm = np.asarray(cm, float)
        show = cm / np.maximum(cm.sum(1, keepdims=True), 1) if normalize else cm
        fig, ax = plt.subplots(figsize=figsize)
        vmax = 1 if normalize else max(float(show.max()), 1)
        im = ax.imshow(show, cmap=seq_cmap(), vmin=0, vmax=vmax)
        k = cm.shape[0]
        for i in range(k):
            for j in range(k):
                txt = f"{show[i, j]:.2f}" if normalize else f"{int(cm[i, j])}"
                ax.text(j, i, txt, ha="center", va="center", fontsize=7,
                        color="#ffffff" if show[i, j] > 0.55 * vmax else "#0b0b0b")
        ax.set_xticks(range(k))
        ax.set_yticks(range(k))
        ax.set_xticklabels(CLASS_NAMES[:k], rotation=35, ha="right")
        ax.set_yticklabels(CLASS_NAMES[:k])
        ax.set_xlabel("prediction")
        ax.set_ylabel("Dynamic World label")
        for s in ax.spines.values():
            s.set_visible(False)
        if title:
            ax.set_title(title, loc="left", fontsize=9)
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04).outline.set_visible(False)
        fig.tight_layout()
    return fig


def forest_plot(rows: Sequence[Mapping], title: str = "", xlabel: str = "difference A - B", figsize=None,
                theme: str = "light"):
    """rows: [{'name', 'diff', 'ci': [lo, hi], optional 'verdict'}] -> horizontal CIs with a zero line.
    The verdict is printed next to each row, so colour never carries it alone."""
    plt = _plt()
    rows = list(rows)
    with _style(theme) as t:
        fig, ax = plt.subplots(figsize=figsize or (7.2, 0.42 * len(rows) + 1.3))
        for i, r in enumerate(rows):
            y = len(rows) - 1 - i
            lo, hi = r["ci"]
            c = STATUS.get(r.get("verdict"), SLOTS[theme][0])
            ax.plot([lo, hi], [y, y], color=c, lw=2, solid_capstyle="round")
            ax.plot(r["diff"], y, "o", color=c, ms=6, mec=t["surface"], mew=2)
        ax.axvline(0, color=t["axis"], lw=1)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r["name"] + (f"  [{r['verdict']}]" if r.get("verdict") else "") for r in rows][::-1])
        ax.set_xlabel(xlabel)
        if title:
            ax.set_title(title, loc="left")
        ax.grid(axis="x")
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(False)
        fig.tight_layout()
    return fig


def line_chart(series: Mapping[str, Sequence[Sequence[float]]], xlabel: str, ylabel: str, title: str = "",
               figsize=(6.5, 3.4), theme: str = "light", reference: Optional[float] = None, reference_label: str = ""):
    """series: {name: [(x, y), ...]} -> 2 px lines with end markers, legend for >= 2 series."""
    plt = _plt()
    with _style(theme) as t:
        fig, ax = plt.subplots(figsize=figsize)
        names = list(series)
        cols = series_colors(names, theme)
        for n in names:
            pts = np.asarray(series[n], float)
            if pts.size == 0:
                continue
            ax.plot(pts[:, 0], pts[:, 1], color=cols[n], lw=2, label=n, marker="o", ms=4, mec=t["surface"], mew=1.5)
        if reference is not None:
            ax.axhline(reference, color=t["muted"], lw=1)
            if reference_label:
                ax.annotate(reference_label, (ax.get_xlim()[1], reference), fontsize=7, color=t["ink2"], ha="right",
                            va="bottom")
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        if title:
            ax.set_title(title, loc="left")
        ax.grid(axis="y")
        _legend_below(fig, ax, len(names), max_cols=3)
    return fig


def small_multiples(panels: Mapping[str, Sequence], kind: str = "line", xlabel: str = "", ylabel: str = "",
                    title: str = "", categories: Optional[Sequence[str]] = None, ncols: int = 4,
                    reference: Optional[float] = None, panel_size=(2.7, 2.2), theme: str = "light", sharey: bool = True):
    """One panel per entry (e.g. per run), one series per panel, shared y axis. Scales to many runs without
    needing a colour per run. kind='line': panels[name] = [(x, y), ...]; kind='bar': values per `categories`."""
    plt = _plt()
    names = list(panels)
    n = max(len(names), 1)
    ncols = min(ncols, n)
    nrows = int(np.ceil(n / ncols))
    with _style(theme) as t:
        fig, axes = plt.subplots(nrows, ncols, figsize=(panel_size[0] * ncols, panel_size[1] * nrows + 0.5),
                                 squeeze=False, sharey=sharey)
        col = SLOTS[theme][0]
        for ax in axes.ravel()[n:]:
            ax.axis("off")
        for i, (ax, name) in enumerate(zip(axes.ravel(), names)):
            data = panels[name]
            if kind == "line":
                pts = np.asarray(data, float).reshape(-1, 2)
                ax.plot(pts[:, 0], pts[:, 1], color=col, lw=2, marker="o", ms=4, mec=t["surface"], mew=1.5)
            else:
                vals = np.array([v if _finite(v) else np.nan for v in data], float)
                _bars(ax, np.arange(len(vals)), vals, 0.7, col, t)
                ax.set_xticks(range(len(vals)))
                show_lbl = i // ncols == nrows - 1 or i + ncols >= n
                ax.set_xticklabels(categories if show_lbl else [""] * len(vals), rotation=35, ha="right", fontsize=7)
            if reference is not None:
                ax.axhline(reference, color=t["muted"], lw=1)
            ax.set_title(name, loc="left", fontsize=8)
            ax.grid(axis="y")
            ax.set_axisbelow(True)
            if i % ncols == 0:
                ax.set_ylabel(ylabel)
            if kind == "line" and (i // ncols == nrows - 1 or i + ncols >= n):
                ax.set_xlabel(xlabel)
        if title:
            fig.suptitle(title, x=0.01, ha="left", fontsize=10)
        fig.tight_layout()
    return fig


def build_chart(kind: str, data, **kw):
    """Dispatcher kept for the original stub's name: kind in CHARTS."""
    if kind not in CHARTS:
        raise ValueError(f"unknown chart kind {kind!r}; choose from {sorted(CHARTS)}")
    return CHARTS[kind](data, **kw)


CHARTS: Dict[str, callable] = {
    "class_fractions": class_fraction_chart,
    "per_class_iou": per_class_iou_chart,
    "confusion": confusion_heatmap,
    "forest": forest_plot,
    "metric": lambda data, **kw: metric_bars(data, kw.pop("ylabel", ""), **kw),
}
