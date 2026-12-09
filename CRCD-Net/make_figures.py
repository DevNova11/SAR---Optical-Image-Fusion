"""Make every report figure from result files already saved in logs/ (no training, no inference, no data/ reads).

    python -I make_figures.py                       # all sources found in logs/ -> figures/
    python -I make_figures.py --only fusion_eval landcover_benchmark --n-boot 4000   # the other sources stay in
                                                    # manifest.json and README.md as they were
    python -I make_figures.py --list                # show which sources exist and what each one makes
    python -I make_figures.py --logs results --out figures/test --split test --allow-test   # Phase 5 test figures

Inputs are discovered by glob; a source with no files (e.g. logs/stageA/ before Stage A finishes) is skipped and
recorded in figures/manifest.json. Every PNG gets a CSV next to it with the plotted numbers (the table view);
some outputs are CSV-only tables. Files whose split is "test", and LORO / story files that contain a test AOI, are
refused unless --allow-test is given (Phase 5 only, after the user signs off).

Sources (add new result formats by appending to SOURCES):
    fusion_eval           logs/eval_<name>_val.json            fusion post-hoc evals (gain vs Gaussian, strata)
    landcover_benchmark   logs/landcover_benchmark_<name>_val.json   5-pipeline land-cover benchmark
    classifier_benchmark  logs/classifier_benchmark_<name>_val.json  Stage B: mIoU vs cloud level, per-class IoU
                          forest, reliability before/after temperature scaling, ECE, temperatures, verdict matrices
    bare_land             logs/bare_land_<name>_val.json       Bare Land diagnosis (Dubai)
    story                 logs/story_<name>.json               known-story checks (class fraction over dates)
    change_benchmark      logs/change_benchmark_<name>_val.json (+ change_thresholds_<name>.json)  Stage C: F1 with
                          AOI CIs, precision / recall, area ratio, contrast verdicts, AP, full table, thresholds
    change_stories        logs/change_stories_<name>.json      Stage C known-story table: net / gross change vs DW
    training              logs/<run>.json, logs/train_<run>.json   training summaries with a history
    stageA                logs/stageA/*.json                   Stage A: rungs, successive halving, factor leaderboard,
                          loss sweep, rung-2 seeds + refinement head (ranking mirrors program/stage_a.py)
    stageD_loro           logs/stageD/loro_<name>_summary.json  Stage D LORO: per-region gains / mIoU, claims
    stageD_stress         logs/stageD/stress_<name>.json       Stage D stress curves + paired deltas vs baseline
    stageD_uncertainty    logs/stageD/uncertainty_<name>.json  Stage D binned std vs error, risk-coverage, AUROC
    loro_gap              logs/postP5/loro_gap_<full>.json     post-Phase 5: full model vs LORO models, same pixels
    loro_seed_check       logs/postP5/loro_seed_check*.json    post-Phase 5: the same against LORO models of several
                          seeds; the three-seed file also gets per-AOI gains per seed
    lolo_gap              logs/postP5/lolo_gap*.json           post-Phase 5: LORO vs leave-one-landscape-out models,
                          same pixels, and per-AOI gains of the full, LORO and LOLO models

All land-cover numbers are agreement with Dynamic World weak labels; all reconstruction numbers are on synthetic
clouds over cloud-free scenes. Captions in figures/README.md say so.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import glob
import importlib.util
import json
import math
import os
import re
import sys
import traceback
import zlib
from collections import defaultdict
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from dashboard import charts  # noqa: E402  (numpy + matplotlib only)


def _load_stats():
    """evaluation/stats.py by path: `import evaluation` would run evaluation/__init__.py (the provenance stack)."""
    spec = importlib.util.spec_from_file_location("crcd_stats", os.path.join(ROOT, "evaluation", "stats.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load_stats()
CLASS_NAMES = S.CLASS_NAMES
LEVEL_ORDER = ["low_10", "headline_25", "medium_30", "high_60"]
LEVEL_FRAC = {"low_10": 0.10, "headline_25": 0.25, "medium_30": 0.30, "high_60": 0.60}
MAX_SERIES = charts.MAX_RUN_SERIES  # colour-coded runs in one chart (orange/aqua/yellow stay reserved for methods)
MAX_PANELS = 24  # small-multiple panels in one figure


class Skip(Exception):
    """Raised by a figure function when its input is absent or in a format it does not recognise."""


SPLIT_COUNTS = {"val": (24, 6), "test": (26, 7)}  # (scenes, AOIs) at 25% cloud, as in docs/final_protocol.md


@dataclass
class Ctx:
    logs: str
    out: str
    n_boot: int
    seed: int
    formats: Sequence[str]
    allow_test: bool
    theme: str = "light"
    written: List[Dict] = None
    notes: List[str] = None
    split: str = "val"

    def __post_init__(self):
        self.written, self.notes = [], []

    @property
    def split_desc(self) -> str:
        """e.g. "val (24 scenes, 6 AOIs)" for captions; scene and AOI counts are fixed by evaluation/splits.json."""
        n = SPLIT_COUNTS.get(self.split)
        return f"{self.split} ({n[0]} scenes, {n[1]} AOIs)" if n else self.split

    def bare_note(self, val_text: str) -> str:
        """The val Bare Land caveat, or for test a note that its Bare Land make-up was not checked."""
        return val_text if self.split == "val" else ("Bare Land's make-up by AOI was not checked on test "
                                                     "(outside the 14 Phase 5 jobs).")

    # ---------------------------------------------------------------- output
    def save(self, fig, name: str, rows: Optional[List[Dict]] = None, caption: str = "", sources: Sequence[str] = ()):
        import matplotlib.pyplot as plt

        os.makedirs(self.out, exist_ok=True)
        files = []
        for ext in self.formats:
            p = os.path.join(self.out, f"{name}.{ext}")
            fig.savefig(p, dpi=170, bbox_inches="tight")
            files.append(p)
        plt.close(fig)
        if rows:
            p = os.path.join(self.out, f"{name}.csv")
            write_csv(p, rows)
            files.append(p)
        self.written.append({"name": name, "files": [os.path.relpath(f, ROOT).replace(os.sep, "/") for f in files],
                             "caption": caption, "sources": [os.path.relpath(s, ROOT).replace(os.sep, "/") for s in sources]})

    def table(self, name: str, rows: List[Dict], caption: str = "", sources: Sequence[str] = ()):
        """A CSV-only output (a table for the paper, no figure)."""
        if not rows:
            return
        os.makedirs(self.out, exist_ok=True)
        p = os.path.join(self.out, f"{name}.csv")
        write_csv(p, rows)
        self.written.append({"name": name, "files": [os.path.relpath(p, ROOT).replace(os.sep, "/")], "caption": caption,
                             "sources": [os.path.relpath(s, ROOT).replace(os.sep, "/") for s in sources]})


def write_csv(path: str, rows: List[Dict]):
    cols = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if v is None else f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


# ================================================================ helpers
def load(path: str) -> Dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def stem_of(path: str, prefix: str = "", suffix: str = "") -> str:
    b = os.path.splitext(os.path.basename(path))[0]
    if prefix and b.startswith(prefix):
        b = b[len(prefix):]
    if suffix and b.endswith(suffix):
        b = b[: -len(suffix)]
    return b


def seed_group(name: str) -> str:
    return re.sub(r"_s\d+$", "", name)


def guard_split(d: Dict, path: str, ctx: Ctx):
    split = d.get("split") or d.get("raw", {}).get("split")
    if split == "test" and not ctx.allow_test:
        raise Skip(f"{os.path.basename(path)} is a TEST-split result; pass --allow-test only after Phase 5 sign-off")


def ordered_levels(levels) -> List[str]:
    return [lv for lv in LEVEL_ORDER if lv in levels] + sorted(lv for lv in levels if lv not in LEVEL_ORDER)


def cap(names: List[str], ctx: Ctx, what: str, limit: int = MAX_SERIES) -> List[str]:
    if len(names) > limit:
        ctx.notes.append(f"{what}: {len(names)} series, showing the first {limit} by name "
                         f"(dropped: {', '.join(names[limit:])}); the CSV has all of them")
        return names[:limit]
    return names


def _fin(v) -> bool:
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool) and bool(np.isfinite(v))


def _safe(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")


_TEST_AOIS: Optional[set] = None


def test_aois() -> set:
    """The frozen test AOIs (evaluation/splits.json; names only, no data is read)."""
    global _TEST_AOIS
    if _TEST_AOIS is None:
        try:
            _TEST_AOIS = set(load(os.path.join(ROOT, "evaluation", "splits.json"))["test"])
        except (OSError, ValueError, KeyError):
            _TEST_AOIS = set()
    return _TEST_AOIS


def guard_aois(aois, path: str, ctx: Ctx):
    bad = sorted(set(aois) & test_aois())
    if bad and not ctx.allow_test:
        raise Skip(f"{os.path.basename(path)} contains TEST-split AOIs {bad}; pass --allow-test only after Phase 5 sign-off")


def load_guarded(paths: Sequence[str], ctx: Ctx, check: Optional[Callable] = None) -> List[tuple]:
    """[(path, data)] for every readable file that is not a test-split result. A refused file is skipped with a note;
    the source is skipped (with the refusal message) only if every file was refused."""
    out, refused = [], []
    for p in paths:
        try:
            d = load(p)
        except (OSError, ValueError) as exc:
            ctx.notes.append(f"{os.path.basename(p)}: unreadable ({exc})")
            continue
        try:
            guard_split(d, p, ctx)
            if check is not None:
                check(d, p)
        except Skip as exc:
            refused.append(str(exc))
            ctx.notes.append(str(exc))
            continue
        out.append((p, d))
    if not out and refused:
        raise Skip(refused[0])
    return out


# ---------------------------------------------------------------- shared plotting helpers for the stage figures
PIPE_LABELS = {"true": "true optical (upper bound)", "true_optical": "true optical (upper bound)",
               "nofill": "no fill (cloud-aware)", "cloud_masked_sar_fallback": "no fill (cloud-aware)",
               "gaussian": "Gaussian fill", "gaussian_fill": "Gaussian fill", "model": "fusion fill", "mean_fill": "mean fill"}
PIPE_SHORT = {"true": "true", "true_optical": "true", "nofill": "no fill", "cloud_masked_sar_fallback": "no fill",
              "gaussian": "Gauss", "gaussian_fill": "Gauss", "model": "fusion"}


def pipe_label(p: str) -> str:
    return f"fusion fill ({p.split(':', 1)[1]})" if p.startswith("fusion:") else PIPE_LABELS.get(p, p)


def pipe_short(p: str) -> str:
    return f"fusion {p.split(':', 1)[1]}" if p.startswith("fusion:") else PIPE_SHORT.get(p, p)


def _pipe_rank(p: str) -> int:
    return {"true": 0, "true_optical": 0, "nofill": 1, "cloud_masked_sar_fallback": 1, "gaussian": 2,
            "gaussian_fill": 2}.get(p, 3)


def colors_for(names, ctx: Ctx, override: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    override = dict(override or {})
    rest = [n for n in dict.fromkeys(names) if n not in override]
    return {**charts.series_colors(charts.order_series(rest), ctx.theme), **override}


def _suptitle(fig, title: str) -> float:
    fig.suptitle(title, x=0.01, ha="left", fontsize=10)
    return 1 - 0.32 / fig.get_size_inches()[1]


def _legend_strip(fig, handles, top: float = 1.0, max_cols: int = 4):
    """Legend in a strip under every panel (never over data), then lay out the rest."""
    if len(handles) < 2:
        fig.tight_layout(rect=(0, 0, 1, top))
        return
    ncol = min(len(handles), max_cols)
    nrows = int(np.ceil(len(handles) / ncol))
    strip = min(0.4, (0.25 * nrows + 0.15) / fig.get_size_inches()[1])
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.01, 0.0), ncol=ncol, frameon=False,
               handlelength=1.8, columnspacing=1.4)
    fig.tight_layout(rect=(0, strip, 1, top))


def line_panels(panels: Dict[str, Dict], ctx: Ctx, title: str, ylabel: str, labels: Optional[Dict] = None,
                styles: Optional[Dict] = None, colors: Optional[Dict] = None, ylim=None, reference=None, ncols: int = 4,
                panel_size=(2.9, 2.4), sharey: bool = True, extra_handles=()):
    """panels: {title: {"series": {name: [(x, y[, lo, hi]), ...]}, "xlabel", "xticks", "xticklabels", "dots", "log_x"}}.
    A series keeps one colour across panels (method colours: Gaussian orange, fusion blue, no fill aqua, references
    grey); lo/hi draw a CI band (lines) or whisker (dots). Legend strip below; none for a single series."""
    from matplotlib.lines import Line2D

    plt = charts._plt()
    styles, labels = styles or {}, labels or {}
    names = list(dict.fromkeys(s for P in panels.values() for s, pts in P["series"].items() if pts))
    cols = colors_for(names, ctx, colors)
    n = max(len(panels), 1)
    ncols = min(ncols, n)
    nrows = int(np.ceil(n / ncols))
    with charts._style(ctx.theme) as t:
        fig, axes = plt.subplots(nrows, ncols, figsize=(panel_size[0] * ncols, panel_size[1] * nrows + 1.0),
                                 squeeze=False, sharey=sharey)
        for ax in axes.ravel()[n:]:
            ax.axis("off")
        for i, (ax, (pt, P)) in enumerate(zip(axes.ravel(), panels.items())):
            ser = [(s, pts) for s, pts in P["series"].items() if pts]
            for j, (s, pts) in enumerate(ser):
                a = np.array([[np.nan if not _fin(v) else v for v in (list(q) + [None, None])[:4]] for q in pts], float)
                st = styles.get(s, {})
                if P.get("dots"):
                    x = a[:, 0] + (j - (len(ser) - 1) / 2) * 0.12
                    ok = np.isfinite(a[:, 2]) & np.isfinite(a[:, 3])
                    if ok.any():
                        ax.vlines(x[ok], a[ok, 2], a[ok, 3], color=cols[s], lw=1.5)
                    ax.plot(x, a[:, 1], ls="none", marker=st.get("marker", "o"), ms=6, color=cols[s],
                            mec=t["surface"], mew=1.5)
                else:
                    ok = np.isfinite(a[:, 2]) & np.isfinite(a[:, 3])
                    if ok.sum() > 1:
                        ax.fill_between(a[ok, 0], a[ok, 2], a[ok, 3], color=cols[s], alpha=0.12, lw=0)
                    ax.plot(a[:, 0], a[:, 1], ls=st.get("ls", "-"), lw=2, marker=st.get("marker", "o"), ms=4.5,
                            color=cols[s], mec=t["surface"], mew=1.2)
            if reference is not None:
                ax.axhline(reference, color=t["axis"], lw=1)
            if P.get("log_x"):
                ax.set_xscale("log")
            if P.get("xticks") is not None:
                ax.set_xticks(P["xticks"])
                rot = P.get("rot", 0)
                ax.set_xticklabels(P.get("xticklabels", P["xticks"]), rotation=rot, ha="right" if rot else "center",
                                   fontsize=7)
            ax.set_title(pt, loc="left", fontsize=8.5)
            ax.grid(axis="y")
            ax.set_axisbelow(True)
            if P.get("xlabel"):
                ax.set_xlabel(P["xlabel"])
            if i % ncols == 0:
                ax.set_ylabel(ylabel)
            if ylim:
                ax.set_ylim(*ylim)
        handles = [Line2D([0], [0], color=cols[s], lw=2, ls=styles.get(s, {}).get("ls", "-"),
                          marker=styles.get(s, {}).get("marker", "o"), ms=5, label=labels.get(s, pipe_label(s)))
                   for s in names] + list(extra_handles)
        _legend_strip(fig, handles, _suptitle(fig, title))
    return fig


def forest_panels(rows: List[str], keys: List[str], panels: Dict[str, object], ctx: Ctx, title: str, xlabel: str = "",
                  labels: Optional[Dict] = None, groups: Optional[List[str]] = None, colors: Optional[Dict] = None,
                  panel_w: float = 2.1, label_w: float = 2.8, extra_handles=()):
    """Dot + CI rows shared by every panel (top to bottom = `rows`), coloured by keys[i] (e.g. the pipeline).
    panels: {title: [(value, lo, hi) or None per row]} or {title: {"marks": [{"vals", "marker", "hollow"}], "ref",
    "refs": [(x, label)], "xlim", "log_x", "xlabel"}}. Hairlines separate consecutive `groups`."""
    from matplotlib.lines import Line2D

    plt = charts._plt()
    labels = labels or {}
    n, k = len(rows), max(len(panels), 1)
    cols = colors_for(keys, ctx, colors)
    y = np.arange(n)[::-1].astype(float)
    with charts._style(ctx.theme) as t:
        fig, axes = plt.subplots(1, k, figsize=(panel_w * k + label_w, 0.22 * n + 1.7), sharey=True, squeeze=False)
        for ax, (pt, P) in zip(axes[0], panels.items()):
            P = P if isinstance(P, dict) else {"marks": [{"vals": P}]}
            nm = len(P["marks"])
            for j, M in enumerate(P["marks"]):
                dy = (j - (nm - 1) / 2) * 0.24 if nm > 1 else 0.0
                for yi, v, key in zip(y, M["vals"], keys):
                    if v is None:
                        continue
                    val, lo, hi = (list(v) + [None, None])[:3]
                    if not _fin(val) or (P.get("log_x") and val <= 0):
                        continue
                    c = cols[key]
                    if _fin(lo) and _fin(hi) and not (P.get("log_x") and lo <= 0):
                        ax.plot([lo, hi], [yi + dy, yi + dy], color=c, lw=1.8, solid_capstyle="round")
                    hollow = M.get("hollow", False)
                    ax.plot(val, yi + dy, M.get("marker", "o"), ms=5, color=c, mfc=t["surface"] if hollow else c,
                            mec=c if hollow else t["surface"], mew=1.3)
            for x, lbl in ([(P["ref"], None)] if P.get("ref") is not None else []) + list(P.get("refs", [])):
                if _fin(x) and not (P.get("log_x") and x <= 0):
                    ax.axvline(x, color=t["reference"] if lbl else t["axis"], lw=1.2 if lbl else 1,
                               ls="--" if lbl else "-")
            if groups:
                for i in range(1, n):
                    if groups[i] != groups[i - 1]:
                        ax.axhline(y[i] + 0.5, color=t["grid"], lw=0.8)
            if P.get("log_x"):
                ax.set_xscale("log")
            if P.get("xlim"):
                ax.set_xlim(*P["xlim"])
            ax.set_title(pt, loc="left", fontsize=8.5)
            ax.grid(axis="x")
            ax.set_axisbelow(True)
            ax.set_xlabel(P.get("xlabel", xlabel))
            ax.tick_params(axis="y", length=0)
            ax.spines["left"].set_visible(False)
        axes[0][0].set_yticks(y)
        axes[0][0].set_yticklabels(rows, fontsize=7)
        axes[0][0].set_ylim(-0.7, n - 0.3)
        handles = [Line2D([0], [0], color=cols[s], marker="o", lw=1.8, ms=5, label=labels.get(s, pipe_label(s)))
                   for s in dict.fromkeys(keys)] + list(extra_handles)
        _legend_strip(fig, handles, _suptitle(fig, title))
    return fig


def verdict_matrix(ax, rows: List[str], cols: List[str], cells: Dict, t: Dict, fmt: str = "{:+.3f}"):
    """cells[(row, col)] = (difference, verdict): status-coloured cells with the number AND the verdict printed
    (colour never carries the verdict alone); '-' where no contrast exists."""
    from matplotlib.patches import Rectangle

    for i, r in enumerate(rows):
        yy = len(rows) - 1 - i
        for j, c in enumerate(cols):
            v = cells.get((r, c))
            if v is None:
                ax.add_patch(Rectangle((j - 0.5, yy - 0.5), 1, 1, facecolor=t["surface"], edgecolor=t["grid"], lw=1))
                ax.text(j, yy, "-", ha="center", va="center", fontsize=7, color=t["muted"])
                continue
            d, verd = v
            ax.add_patch(Rectangle((j - 0.5, yy - 0.5), 1, 1, facecolor=charts.STATUS.get(verd, t["grid"]),
                                   edgecolor=t["surface"], lw=2))
            ax.text(j, yy, f"{fmt.format(d) if _fin(d) else '-'}\n{verd}", ha="center", va="center", fontsize=6.5,
                    color="#0b0b0b")
    ax.set_xlim(-0.5, len(cols) - 0.5)
    ax.set_ylim(-0.5, len(rows) - 0.5)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=30, ha="right", fontsize=7)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(rows[::-1], fontsize=7)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)


def value_heatmap(rows: List[str], cols: List[str], vals: Dict, ctx: Ctx, title: str, vmin=0.0, vmax=1.0,
                  cbar_label: str = "", fmt: str = "{:.2f}"):
    """Sequential (one hue) annotated matrix; vals[(row, col)] = value or None."""
    plt = charts._plt()
    with charts._style(ctx.theme) as t:
        fig, ax = plt.subplots(figsize=(1.05 * len(cols) + 3.2, 0.32 * len(rows) + 1.6))
        a = np.array([[vals.get((r, c)) if _fin(vals.get((r, c))) else np.nan for c in cols] for r in rows], float)
        im = ax.imshow(np.ma.masked_invalid(a), cmap=charts.seq_cmap(), vmin=vmin, vmax=vmax, aspect="auto")
        for i in range(len(rows)):
            for j in range(len(cols)):
                v = a[i, j]
                ax.text(j, i, "-" if not np.isfinite(v) else fmt.format(v), ha="center", va="center", fontsize=7,
                        color="#ffffff" if np.isfinite(v) and (v - vmin) > 0.55 * (vmax - vmin) else "#0b0b0b")
        ax.set_xticks(range(len(cols)))
        ax.set_xticklabels(cols, rotation=30, ha="right", fontsize=7)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels(rows, fontsize=7)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
        cb.outline.set_visible(False)
        cb.set_label(cbar_label, fontsize=8)
        ax.set_title(title, loc="left", fontsize=9)
        fig.tight_layout()
    return fig


def _contrast_csv(r: Dict, **extra) -> Dict:
    e = r.get("effect", {})
    return {**extra, "contrast": r["name"], "metric": r.get("metric"), "diff": r.get("mean_diff"),
            "scene_ci_lo": r.get("scene", {}).get("ci", [None, None])[0], "scene_ci_hi": r.get("scene", {}).get("ci", [None, None])[1],
            "aoi_ci_lo": r.get("aoi", {}).get("ci", [None, None])[0], "aoi_ci_hi": r.get("aoi", {}).get("ci", [None, None])[1],
            "aoi_p": r.get("aoi", {}).get("p"), "aoi_p_holm": r.get("p_aoi_adj"), "n_clusters": r.get("aoi", {}).get("n_aois"),
            "sign_flip_p": r.get("sign_flip", {}).get("p"), "frac_clusters_improved": e.get("frac_aois_improved"),
            "verdict": r.get("verdict"), "reasons": "; ".join(r.get("verdict_reasons", []))}


def _forest_rows(recs: List[Dict], strip: str = "") -> List[Dict]:
    return [{"name": r["name"].replace(strip, "") if strip else r["name"], "diff": r["mean_diff"],
             "ci": r.get("aoi", {}).get("ci", [np.nan, np.nan]), "verdict": r.get("verdict")}
            for r in recs if _fin(r.get("mean_diff"))]


# ================================================================ fusion evals
def fig_fusion_eval(paths: List[str], ctx: Ctx):
    runs = {}
    for p in paths:
        d = load(p)
        guard_split(d, p, ctx)
        if "levels" not in d or "scenes" not in d:
            ctx.notes.append(f"{os.path.basename(p)}: not a fusion eval file, skipped")
            continue
        runs[stem_of(p, "eval_", "_val")] = (d, p)
    if not runs:
        raise Skip("no fusion eval files")
    names = sorted(runs)

    # 1) headline gain vs Gaussian with scene and AOI-cluster CIs, verdicts over the family of runs
    for metric, unit in (("psnr", "dB"), ("ssim", "")):
        recs = []
        for n in names:
            d, _ = runs[n]
            a, b, g = S.eval_metric_pairs(d, "headline_25", metric)
            recs.append(S.compare_metric(a, b, g, n, metric, ctx.n_boot, ctx.seed))
        S.family_verdicts(recs)
        rows = [{"run": r["name"], "metric": metric, "gain_vs_gaussian": r["mean_diff"],
                 "scene_ci_lo": r["scene"]["ci"][0], "scene_ci_hi": r["scene"]["ci"][1],
                 "aoi_ci_lo": r["aoi"]["ci"][0], "aoi_ci_hi": r["aoi"]["ci"][1], "aoi_p": r["aoi"]["p"],
                 "aoi_p_holm": r["p_aoi_adj"], "sign_flip_p": r["sign_flip"]["p"],
                 "frac_aois_improved": r["effect"]["frac_aois_improved"], "d_z": r["effect"]["d_z"],
                 "verdict": r["verdict"], "n_scenes": r["n"], "n_aois": r["aoi"]["n_aois"]} for r in recs]
        fig = charts.forest_plot([{"name": r["name"], "diff": r["mean_diff"], "ci": r["aoi"]["ci"], "verdict": r["verdict"]}
                                  for r in recs],
                                 title=f"Fusion fill minus Gaussian fill, {metric.upper()} on hidden pixels (25% cloud, {ctx.split})",
                                 xlabel=f"{metric.upper()} gain {unit} (AOI-cluster 95% CI)".replace("  ", " "))
        ctx.save(fig, f"fusion_gain_{metric}", rows,
                 f"{metric.upper()} gain of each fusion checkpoint over the Gaussian fill on {ctx.split_desc}, "
                 "synthetic 25% cloud. Bars: AOI-cluster bootstrap 95% CI; verdict per evaluation/stats.py "
                 "(Holm over the runs shown). "
                 + ("P1 runs (e01-e06) were checkpoint-selected on val, so their val gains are optimistic; P2 runs "
                    "are not." if ctx.split == "val" else "No checkpoint was selected or tuned on this split."),
                 [runs[n][1] for n in names])

    # 2) gain by cloud level: one panel per run (small multiples scale to the Stage A runs, no per-run colours)
    shown = cap(names, ctx, "fusion_gain_by_level", MAX_PANELS)
    series, rows = {}, []
    for n in names:
        d, _ = runs[n]
        pts = []
        for lv in ordered_levels(d["levels"]):
            bs = d["levels"][lv]["bootstrap_model_vs_gaussian"]["psnr"]
            pts.append((LEVEL_FRAC.get(lv, np.nan), bs["mean_gain"]))
            rows.append({"run": n, "level": lv, "hidden_frac": LEVEL_FRAC.get(lv), "psnr_gain": bs["mean_gain"],
                         "aoi_ci_lo": bs["aoi_ci95"][0], "aoi_ci_hi": bs["aoi_ci95"][1]})
        if n in shown:
            series[n] = sorted(pts)
    fig = charts.small_multiples(series, "line", "fraction hidden", "PSNR gain (dB)",
                                 f"Fusion gain over the Gaussian fill by synthetic cloud cover ({ctx.split})", reference=0.0)
    ctx.save(fig, "fusion_gain_by_level", rows, "Mean per-scene PSNR gain over the Gaussian fill at 10/25/30/60% "
             "synthetic cloud, one panel per checkpoint; the grey line is no gain. AOI-cluster CIs in the CSV.",
             [runs[n][1] for n in names])

    # 3) gain by AOI (heterogeneity: one AOI can carry an average)
    aois = sorted({a for n in names for a in runs[n][0]["levels"]["headline_25"]["by_aoi"]})
    vals, rows = {}, []
    for n in shown:
        by = runs[n][0]["levels"]["headline_25"]["by_aoi"]
        vals[n] = [by[a]["model"]["psnr"] - by[a]["gaussian_fill"]["psnr"] if a in by else None for a in aois]
    for n in names:
        by = runs[n][0]["levels"]["headline_25"]["by_aoi"]
        for a in aois:
            if a in by:
                rows.append({"run": n, "aoi": a, "model_psnr": by[a]["model"]["psnr"],
                             "gaussian_psnr": by[a]["gaussian_fill"]["psnr"],
                             "gain": by[a]["model"]["psnr"] - by[a]["gaussian_fill"]["psnr"]})
    fig = charts.small_multiples(vals, "bar", ylabel="PSNR gain (dB)", categories=aois, reference=0.0,
                                 title=f"Fusion gain over the Gaussian fill by {ctx.split} AOI (25% cloud)", panel_size=(2.9, 2.6))
    ctx.save(fig, "fusion_gain_by_aoi", rows, "Per-AOI mean PSNR gain over the Gaussian fill, one panel per "
             f"checkpoint. {ctx.split.capitalize()} has {SPLIT_COUNTS.get(ctx.split, ('?', '?'))[1]} AOIs, so AOI-level "
             "confidence intervals are wide.", [runs[n][1] for n in names])

    # 4) per run: PSNR by DW class of the hidden pixel, and downstream mIoU by level
    for n in names:
        d, p = runs[n]
        bc = d["levels"]["headline_25"]["by_class"]
        meths = [m for m in ("model", "gaussian_fill", "mean_fill") if m in bc]
        vals = {m: [bc[m][c]["psnr"] for c in CLASS_NAMES] for m in meths}
        rows = [{"method": m, "class": c, "psnr": bc[m][c]["psnr"], "ssim": bc[m][c]["ssim"], "n_px": bc[m][c]["n_px"]}
                for m in meths for c in CLASS_NAMES]
        fig = charts.grouped_bars(vals, CLASS_NAMES, ylabel="PSNR on hidden px (dB)",
                                  title=f"{n}: reconstruction by Dynamic World class (25% cloud, {ctx.split})")
        ctx.save(fig, f"fusion_by_class_{n}", rows, f"{n}: hidden-pixel PSNR grouped by the DW class of the pixel. "
                 + ctx.bare_note("Bare Land on val is almost entirely one AOI (Dubai)."), [p])
        lvls = [lv for lv in ordered_levels(d["levels"]) if "downstream" in d["levels"][lv]]
        if lvls:
            meths = list(d["levels"][lvls[0]]["downstream"])
            vals = {m: [d["levels"][lv]["downstream"][m]["mIoU"] for lv in lvls] for m in meths}
            rows = [{"method": m, "level": lv, "mIoU_hidden": d["levels"][lv]["downstream"][m]["mIoU"],
                     **{f"iou_{c}": d["levels"][lv]["downstream"][m]["iou"][i] for i, c in enumerate(CLASS_NAMES)}}
                    for m in meths for lv in lvls]
            fig = charts.grouped_bars(vals, lvls, ylabel="mIoU vs DW (weak labels)", ylim=(0, 1),
                                      title=f"{n}: downstream land cover on hidden pixels")
            ctx.save(fig, f"downstream_miou_{n}", rows, f"{n}: the trained classifier on each fill, scored on hidden "
                     "pixels against Dynamic World (weak labels, not ground truth). true_optical is an upper bound.", [p])


# ================================================================ land-cover benchmark (and benchmark-like files)
def _row_label(fg: str, cg: str) -> str:
    return f"{fg} | {cg}"


def fig_benchmark(paths: List[str], ctx: Ctx, prefix: str = "landcover_benchmark"):
    done = 0
    for p in paths:
        d = load(p)
        guard_split(d, p, ctx)
        if "raw" not in d or "aggregate" not in d or not d["raw"].get("scenes") or "hidden" not in d["raw"]["scenes"][0]:
            ctx.notes.append(f"{os.path.basename(p)}: no raw/aggregate scenes with confusion matrices, skipped")
            continue
        n = stem_of(p, prefix + "_", "_val")
        raw, agg = d["raw"], d["aggregate"]
        lvls = ordered_levels(agg)
        rows_all = list(agg[lvls[0]]["rows"])
        trained = [r for r in rows_all if "| trained" in r]
        trained = sorted(trained, key=lambda r: (0 if r.startswith("true") else 1 if r.startswith("gaussian") else
                                                 2 if r.startswith("fusion") else 3, r))
        fus = [r for r in trained if r.startswith("fusion")]
        keep_fus = cap(fus, ctx, f"benchmark {n} fusion rows")  # <= 5 fusion configs; methods keep their colours
        shown = [r for r in trained if not r.startswith("fusion") or r in keep_fus]
        clf_groups = {r.split(" | ")[1] for r in shown}
        # one classifier for every row -> name series by their fill only and put the classifier in the title
        short = {r: (r.split(" | ")[0] if len(clf_groups) == 1 else r) for r in shown}
        clf_note = f" (classifier: {next(iter(clf_groups))})" if len(clf_groups) == 1 else ""
        # mIoU by level (mean +/- std over seeds; no error bar for single-seed rows)
        vals = {short[r]: [agg[lv]["rows"][r]["hidden"]["mIoU_mean"] for lv in lvls] for r in shown}
        errs = {short[r]: [agg[lv]["rows"][r]["hidden"]["mIoU_std"] for lv in lvls] for r in shown
                if any(agg[lv]["rows"][r]["hidden"]["mIoU_std"] is not None for lv in lvls)}
        csv_rows = [{"pipeline": r, "level": lv, "mIoU_hidden_mean": agg[lv]["rows"][r]["hidden"]["mIoU_mean"],
                     "mIoU_hidden_std": agg[lv]["rows"][r]["hidden"]["mIoU_std"], "n_members": agg[lv]["rows"][r]["hidden"]["n"],
                     "mIoU_whole_mean": agg[lv]["rows"][r]["whole"]["mIoU_mean"]} for r in rows_all for lv in lvls]
        fig = charts.grouped_bars(vals, lvls, ylabel="mIoU vs DW on hidden px", ylim=(0, 1), errors=errs or None,
                                  title=f"Land-cover benchmark ({n}) by cloud level{clf_note}", figsize=(8.5, 3.8))
        ctx.save(fig, f"{prefix}_{n}_miou", csv_rows, "mIoU against Dynamic World weak labels on the synthetic-cloud "
                 "pixels; error bars = std over seed members where n > 1. 'true' rows are upper bounds.", [p])
        # per-class IoU at the headline level
        lv = "headline_25" if "headline_25" in agg else lvls[0]
        vals = {short[r]: agg[lv]["rows"][r]["hidden"]["iou"] for r in shown}
        csv_rows = [{"pipeline": r, "level": lv, **{c: agg[lv]["rows"][r]["hidden"]["iou"][i] for i, c in enumerate(CLASS_NAMES)}}
                    for r in rows_all]
        fig = charts.per_class_iou_chart(vals, title=f"Per-class IoU on hidden px ({n}, {lv}){clf_note}")
        ctx.save(fig, f"{prefix}_{n}_per_class", csv_rows, "Per-class IoU vs Dynamic World on hidden pixels. "
                 + ctx.bare_note("Val Bare Land is essentially one AOI (Dubai), so its bars are one scene family."), [p])
        # contrasts with AOI-cluster CIs + verdicts
        recs = S.analyze_benchmark(d, lv, n_boot=ctx.n_boot, seed=ctx.seed)
        if recs:
            fig = charts.forest_plot([{"name": r["name"].replace(" [mIoU]", ""), "diff": r["mean_diff"],
                                       "ci": r["aoi"]["ci"], "verdict": r["verdict"]} for r in recs],
                                     title=f"Contrasts, mIoU on hidden px ({n}, {lv})",
                                     xlabel="mIoU difference A - B (AOI-cluster 95% CI)")
            csv_rows = [{"contrast": r["name"], "diff": r["mean_diff"], "scene_ci_lo": r["scene"]["ci"][0],
                         "scene_ci_hi": r["scene"]["ci"][1], "aoi_ci_lo": r["aoi"]["ci"][0], "aoi_ci_hi": r["aoi"]["ci"][1],
                         "aoi_p": r["aoi"]["p"], "aoi_p_holm": r["p_aoi_adj"], "sign_flip_p": r["sign_flip"]["p"],
                         "frac_aois_improved": r["effect"]["frac_aois_improved"], "verdict": r["verdict"]} for r in recs]
            ctx.save(fig, f"{prefix}_{n}_contrasts", csv_rows, "Paired contrasts recomputed from the per-scene "
                     "confusion matrices: AOI-cluster bootstrap CI, Holm over the contrasts shown, verdict per "
                     "evaluation/stats.py.", [p])
        # confusion matrices of the main trained rows
        rows = S.bench_rows(raw, lv)
        for key in shown:
            if key.startswith("true"):
                continue
            fg, cg = key.split(" | ")
            cms, _ = S.bench_cms(raw, lv, rows[(fg, cg)], "hidden")
            safe = re.sub(r"[^A-Za-z0-9]+", "_", key).strip("_")
            fig = charts.confusion_heatmap(cms.sum(0), title=f"{key} ({lv}, hidden px, row-normalised)")
            cm = cms.sum(0)
            ctx.save(fig, f"{prefix}_{n}_cm_{safe}",
                     [{"label": CLASS_NAMES[i], **{CLASS_NAMES[j]: int(cm[i, j]) for j in range(5)}} for i in range(5)],
                     f"Confusion matrix (rows = Dynamic World label, cols = prediction), pooled over {ctx.split} scenes and "
                     "seed members.", [p])
        done += 1
    if not done:
        raise Skip("no usable benchmark files")


# ================================================================ Stage B: classifier benchmark
CLF_MAX_FAMILIES = 10  # rows of the per-class / ECE figures are families x pipelines; the CSVs keep every family
RELIABILITY_MAX_FAMILIES = 8
_CONTRAST_RE = re.compile(r"^(.+?) vs (.+?) @ (.+?)(?: : (.+))?$")


def _is_clf_bench(d) -> bool:
    """evaluation/classifier_benchmark.py output: rows carry pipeline + family, raw carries calibration fields."""
    if not isinstance(d, dict) or "raw" not in d or "aggregate" not in d:
        return False
    if any(k in d["raw"] for k in ("reliability", "temperature", "clf_config", "calib_split")):
        return True
    for L in d["aggregate"].values():
        if isinstance(L, dict) and isinstance(L.get("rows"), dict):
            return any(isinstance(r, dict) and "family" in r and "pipeline" in r for r in L["rows"].values())
    return False


def fig_classifier_benchmark(paths: List[str], ctx: Ctx):
    """Stage B files (evaluation/classifier_benchmark.py) get the Stage B figures; land-cover-benchmark-shaped files
    are drawn like the land-cover benchmark; anything else is skipped with a note."""
    cb, like = [], []
    for p, d in load_guarded(paths, ctx):
        if _is_clf_bench(d):
            cb.append((p, d))
        elif isinstance(d, dict) and "raw" in d and "aggregate" in d:
            like.append(p)
        else:
            ctx.notes.append(f"{os.path.basename(p)}: classifier benchmark format not recognised "
                             f"(top-level keys: {sorted(d)[:8] if isinstance(d, dict) else type(d).__name__}); "
                             "add a handler in make_figures.fig_classifier_benchmark")
    if not cb and not like:
        raise Skip("no classifier benchmark files in a recognised format")
    if like:
        try:
            fig_benchmark(like, ctx, prefix="classifier_benchmark")
        except Skip as exc:
            ctx.notes.append(f"classifier benchmark (land-cover-shaped files): {exc}")
    for p, d in cb:
        _clf_bench_figures(p, d, ctx)


def _clf_contrast_parts(name: str, fams: set):
    """'famB vs famA @ nofill[ : Urban]' -> ('family', famB, famA, nofill, cls); 'nofill vs gaussian @ fam' ->
    ('pipeline', 'nofill vs gaussian', None, fam, None)."""
    m = _CONTRAST_RE.match(name)
    if not m:
        return None
    a, b, at, cls = m.groups()
    if a in fams and b in fams:
        return "family", a, b, at, cls
    return "pipeline", f"{a} vs {b}", None, at, cls


def _clf_bench_figures(p: str, d: Dict, ctx: Ctx):
    plt = charts._plt()
    from matplotlib.lines import Line2D

    raw, agg = d["raw"], d["aggregate"]
    n = stem_of(p, "classifier_benchmark_", "_val")
    pre = f"classifier_benchmark_{n}"
    split = raw.get("split", "val")
    lvls = ordered_levels([lv for lv, L in agg.items() if isinstance(L, dict) and isinstance(L.get("rows"), dict)])
    if not lvls:
        ctx.notes.append(f"{os.path.basename(p)}: no aggregate levels, skipped")
        return
    lv = "headline_25" if "headline_25" in lvls else lvls[0]
    L = agg[lv]
    R = L["rows"]
    pipes_all = S.clf_pipeline_order(r["pipeline"] for r in R.values())
    fus = [q for q in pipes_all if q.startswith("fusion:")]
    keep = cap(fus, ctx, f"{pre}: fusion pipelines", charts.MAX_RUN_SERIES)
    pipes = [q for q in pipes_all if not q.startswith("fusion:") or q in keep]
    fams_all = sorted({r["family"] for r in R.values()})
    ref = L.get("ref")
    fams = cap(([ref] if ref in fams_all else []) + [f for f in fams_all if f != ref], ctx, f"{pre}: classifier families",
               CLF_MAX_FAMILIES)
    row = lambda q, f, L_=L: L_["rows"].get(f"{q} | {f}")  # noqa: E731
    fam_lbl = lambda f: f + (" (ref)" if f == ref else "")  # noqa: E731
    dw = "Agreement with Dynamic World weak labels (not ground truth) on the synthetic-cloud pixels"

    # 1) mIoU vs cloud level, one panel per family, one line per pipeline (AOI-cluster CI band)
    panels, rows_csv = {}, []
    for f in fams_all:
        ser = {}
        for q in pipes_all:
            pts = []
            for l2 in lvls:
                r = agg[l2]["rows"].get(f"{q} | {f}")
                if not r:
                    continue
                h = r["hidden"]
                ci = (h.get("aoi_ci") or {}).get("mIoU") or [None, None]
                m_ = h.get("mIoU", h.get("mIoU_mean"))
                pts.append((LEVEL_FRAC.get(l2, np.nan), m_, ci[0], ci[1]))
                rows_csv.append({"family": f, "pipeline": q, "level": l2, "hidden_frac": LEVEL_FRAC.get(l2),
                                 "mIoU_pooled": h.get("mIoU"), "aoi_ci_lo": ci[0], "aoi_ci_hi": ci[1],
                                 "mIoU_mean_members": h.get("mIoU_mean"), "mIoU_std_members": h.get("mIoU_std"),
                                 "n_members": r.get("n_members"), "mIoU_whole_mean": r.get("whole", {}).get("mIoU_mean")})
            if pts and q in pipes:
                ser[q] = sorted(pts)
        if f in fams[:MAX_PANELS]:
            panels[fam_lbl(f)] = {"series": ser, "xlabel": "fraction hidden", "xticks": [0.1, 0.25, 0.6],
                                  "xticklabels": ["10%", "25%", "60%"]}
    fig = line_panels(panels, ctx, f"Land cover by synthetic cloud cover, per classifier family ({n}, {split})",
                      "mIoU on hidden px")
    ctx.save(fig, f"{pre}_miou_by_cloud", rows_csv, f"{dw}, by cloud level (10/25/30/60% hidden). Lines: pooled "
             "mIoU of each pipeline (seed members pooled); band: AOI-cluster bootstrap 95% CI. Pipelines: true optical "
             "(upper bound), no fill (cloud-aware classifier), Gaussian fill, fusion fill.", [p])

    # 2) per-class IoU forest: rows = family x pipeline, AOI-cluster CIs
    labels_, keys, groups, rows_csv = [], [], [], []
    vals = {"mIoU": []}
    vals.update({c: [] for c in CLASS_NAMES})
    for f in fams_all:
        for q in pipes_all:
            r = row(q, f)
            if not r:
                continue
            h = r["hidden"]
            ci = h.get("aoi_ci") or {}
            iou_ci = ci.get("iou") or [[None, None]] * len(CLASS_NAMES)
            mci = ci.get("mIoU") or [None, None]
            rec = {"family": f, "pipeline": q, "n_members": r.get("n_members"), "mIoU": h.get("mIoU"),
                   "mIoU_aoi_ci_lo": mci[0], "mIoU_aoi_ci_hi": mci[1]}
            for i, c in enumerate(CLASS_NAMES):
                rec[c], rec[f"{c}_aoi_ci_lo"], rec[f"{c}_aoi_ci_hi"] = h["iou"][i], iou_ci[i][0], iou_ci[i][1]
            rows_csv.append(rec)
            if f not in fams or q not in pipes:
                continue
            labels_.append(f"{fam_lbl(f)} · {pipe_short(q)}")
            keys.append(q)
            groups.append(f)
            vals["mIoU"].append((rec["mIoU"], rec["mIoU_aoi_ci_lo"], rec["mIoU_aoi_ci_hi"]))
            for c in CLASS_NAMES:
                vals[c].append((rec[c], rec[f"{c}_aoi_ci_lo"], rec[f"{c}_aoi_ci_hi"]))
    fig = forest_panels(labels_, keys, {k: {"marks": [{"vals": v}], "xlim": (0, 1)} for k, v in vals.items()}, ctx,
                        f"Per-class IoU on hidden px with AOI-cluster 95% CIs ({n}, {split}, {lv})", "IoU vs DW",
                        groups=groups)
    ctx.save(fig, f"{pre}_per_class", rows_csv, f"{dw}, {lv}. Dot: IoU of the pooled confusion matrix (seed members "
             "pooled); line: AOI-cluster bootstrap 95% CI (whole AOIs resampled). "
             + ctx.bare_note("Val Bare Land is essentially one AOI (Dubai), so its CI is degenerate."), [p])

    # 3) calibration: reliability diagrams before/after temperature scaling, ECE bars, temperatures
    cal_rows = [(q, f) for f in fams_all for q in pipes_all if row(q, f) and row(q, f).get("calibration")]
    if cal_rows:
        fr = [f for f in fams[:RELIABILITY_MAX_FAMILIES] if any((q, f) in cal_rows for q in pipes)]
        pr = [q for q in pipes if any((q, f) in cal_rows for f in fr)]
        rows_csv = []
        with charts._style(ctx.theme) as t:
            fig, axes = plt.subplots(len(pr), len(fr), figsize=(1.95 * len(fr) + 1.0, 1.9 * len(pr) + 1.3),
                                     squeeze=False, sharex=True, sharey=True)
            for i, q in enumerate(pr):
                for j, f in enumerate(fr):
                    ax = axes[i][j]
                    ax.plot([0, 1], [0, 1], color=t["axis"], lw=1)
                    cal = (row(q, f) or {}).get("calibration")
                    if cal:
                        for key, col, ls in (("raw", t["reference"], "--"), ("cal", charts.SLOTS[ctx.theme][0], "-")):
                            b = cal[key]
                            conf = np.array([np.nan if not _fin(v) else v for v in b["bin_conf"]], float)
                            acc = np.array([np.nan if not _fin(v) else v for v in b["bin_acc"]], float)
                            cnt = np.array(b["bin_count"], float)
                            ok = (cnt > 0) & np.isfinite(conf) & np.isfinite(acc)
                            ax.plot(conf[ok], acc[ok], ls=ls, color=col, lw=1.6, marker="o", ms=3, mec=t["surface"],
                                    mew=0.8)
                            for k_ in np.flatnonzero(ok):
                                rows_csv.append({"pipeline": q, "family": f, "when": "before_T" if key == "raw" else "after_T",
                                                 "bin": int(k_), "confidence": conf[k_], "accuracy": acc[k_],
                                                 "count": int(cnt[k_])})
                        ax.text(0.04, 0.96, f"ECE {cal['raw']['ece']:.3f} → {cal['cal']['ece']:.3f}",
                                transform=ax.transAxes, fontsize=6.5, va="top", color=t["ink2"])
                    ax.set_xlim(0, 1)
                    ax.set_ylim(0, 1)
                    ax.grid(True)
                    ax.set_axisbelow(True)
                    if i == 0:
                        ax.set_title(fam_lbl(f), loc="left", fontsize=8)
                    if j == 0:
                        ax.set_ylabel(f"{pipe_short(q)}\naccuracy", fontsize=8)
                    if i == len(pr) - 1:
                        ax.set_xlabel("confidence")
            handles = [Line2D([0], [0], color=t["reference"], ls="--", lw=1.6, marker="o", ms=3,
                              label="before temperature scaling"),
                       Line2D([0], [0], color=charts.SLOTS[ctx.theme][0], lw=1.6, marker="o", ms=3,
                              label="after (T fit on the selection slice)"),
                       Line2D([0], [0], color=t["axis"], lw=1, label="perfect calibration")]
            _legend_strip(fig, handles, _suptitle(fig, f"Reliability on hidden px: rows = pipeline, columns = family "
                                                       f"({n}, {split}, {lv})"), max_cols=3)
        ctx.save(fig, f"{pre}_reliability", rows_csv, "Reliability diagrams (15 equal-width confidence bins; accuracy = "
                 "agreement with Dynamic World) before and after one temperature per checkpoint, fitted on the P2 "
                 f"selection slice (train AOIs, never val) and applied unchanged on {split}. Seed members pooled.", [p])
        cats, before, after, rows_csv = [], [], [], []
        for f in fams_all:
            for q in pipes_all:
                cal = (row(q, f) or {}).get("calibration")
                if not cal:
                    continue
                rows_csv.append({"pipeline": q, "family": f, "ece_before": cal["raw"]["ece"], "ece_after": cal["cal"]["ece"],
                                 "ece_before_member_mean": cal.get("ece_raw_mean"),
                                 "ece_after_member_mean": cal.get("ece_cal_mean"), "nll_before": cal["raw"].get("nll"),
                                 "nll_after": cal["cal"].get("nll"), "n_px": cal["raw"].get("n")})
                if f in fams and q in pipes:
                    cats.append(f"{f} · {pipe_short(q)}")
                    before.append(cal["raw"]["ece"])
                    after.append(cal["cal"]["ece"])
        t = charts.THEMES[ctx.theme]
        fig = charts.grouped_bars({"before T": before, "after T": after}, cats, ylabel="ECE (15 bins, hidden px)",
                                  title=f"Expected calibration error before / after temperature scaling ({n}, {split}, {lv})",
                                  colors={"before T": t["reference"], "after T": charts.SLOTS[ctx.theme][0]},
                                  figsize=(max(7.5, 0.36 * len(cats) + 2.2), 3.8), theme=ctx.theme)
        ctx.save(fig, f"{pre}_ece", rows_csv, "ECE of each pipeline x family row (members pooled) before and after "
                 "temperature scaling; the CSV adds the mean over members and the NLL.", [p])
    else:
        ctx.notes.append(f"{os.path.basename(p)}: no calibration blocks in the rows (run with --calib-split ''?), "
                         "so no reliability / ECE figures")
    temps = raw.get("temperature") or {}
    ctx.table(f"{pre}_temperature", [{"checkpoint": k, "family": seed_group(k), "T": v.get("T"),
                                       "nll_T1_fit_split": v.get("nll_T1"), "nll_T_fit_split": v.get("nll_T"),
                                       "n_px": v.get("n_px"), "fit_split": raw.get("calib_split")} for k, v in temps.items()],
              "One temperature per checkpoint, fitted by NLL on the selection slice (never val).", [p])

    # 4) contrasts and verdicts (as written by the benchmark; recomputed with stats.py if absent)
    con, ccon = L.get("contrasts"), L.get("class_contrasts")
    if con is None:
        recs = S.analyze_classifier_benchmark(d, lv, per_class=True, n_boot=ctx.n_boot, seed=ctx.seed)
        con = [r for r in recs if r["claim_family"] == "mIoU"]
        ccon = [r for r in recs if r["claim_family"] == "per_class"]
    fset = set(fams_all)
    parts = {c["name"]: _clf_contrast_parts(c["name"], fset) for c in (con or []) + (ccon or [])}
    kind_of = lambda c: (parts.get(c["name"]) or ("?",))[0]  # noqa: E731
    if con:
        fam_c = [c for c in con if kind_of(c) == "family"]
        pip_c = [c for c in con if kind_of(c) == "pipeline"]
        mats = []
        if fam_c:
            rws = [f for f in fams if f != ref and any(parts[c["name"]][1] == f for c in fam_c)]
            cls_ = [q for q in pipes_all if any(parts[c["name"]][3] == q for c in fam_c)]
            mats.append((f"family vs {ref} (same pipeline)", rws, cls_,
                         {(parts[c["name"]][1], parts[c["name"]][3]): (c["mean_diff"], c.get("verdict")) for c in fam_c}))
        if pip_c:
            rws = [f for f in fams if any(parts[c["name"]][3] == f for c in pip_c)]
            cls_ = list(dict.fromkeys(parts[c["name"]][1] for c in pip_c))
            mats.append(("pipeline vs pipeline (same family)", rws, cls_,
                         {(parts[c["name"]][3], parts[c["name"]][1]): (c["mean_diff"], c.get("verdict")) for c in pip_c}))
        mats = [m for m in mats if m[1] and m[2]]
        if mats:
            with charts._style(ctx.theme) as t:
                widths = [len(m[2]) for m in mats]
                h = max(len(m[1]) for m in mats)
                fig, axes = plt.subplots(1, len(mats), figsize=(1.2 * sum(widths) + 2.6 * len(mats), 0.55 * h + 2.3),
                                         squeeze=False, gridspec_kw={"width_ratios": widths})
                for ax, (tt, rws, cls_, cells) in zip(axes[0], mats):
                    verdict_matrix(ax, rws, cls_, cells, t)
                    ax.set_title(tt, loc="left", fontsize=8.5)
                top = _suptitle(fig, f"mIoU contrasts on hidden px, A - B ({n}, {split}, {lv}); Holm over all "
                                     f"{len(con)} mIoU contrasts")
                fig.tight_layout(rect=(0, 0, 1, top))
            ctx.save(fig, f"{pre}_verdicts", [_contrast_csv(c, kind=kind_of(c)) for c in con],
                     "Each cell: mIoU difference A - B on hidden pixels and its verdict under the documented rule "
                     "(evaluation/stats.py RULE: AOI-cluster bootstrap p Holm-adjusted over the mIoU family, MID 0.01, "
                     "same sign in >= 2/3 of AOIs). Colours repeat the printed verdict (green real, yellow suggestive, "
                     "grey noise / negligible, light grey insufficient).", [p])
        for kind, sub in (("family", fam_c), ("pipeline", pip_c)):
            if sub:
                fig = charts.forest_plot(_forest_rows(sub), title=f"mIoU contrasts, {kind} ({n}, {split}, {lv})",
                                         xlabel="mIoU difference A - B (AOI-cluster 95% CI)", theme=ctx.theme)
                ctx.save(fig, f"{pre}_contrasts_{kind}", [_contrast_csv(c) for c in sub],
                         "Paired contrasts from the per-scene confusion matrices (seed members pooled): AOI-cluster "
                         "bootstrap CI, Holm over the mIoU family, verdict printed per row.", [p])
    if ccon:
        rws, cells = [], {}
        for c in ccon:
            pt = parts.get(c["name"])
            if not pt or pt[0] != "family" or pt[1] not in fams or pt[3] not in pipes:
                continue
            r_ = f"{pt[1]} @ {pipe_short(pt[3])}"
            if r_ not in rws:
                rws.append(r_)
            cells[(r_, pt[4])] = (c["mean_diff"], c.get("verdict"))
        if rws:
            with charts._style(ctx.theme) as t:
                fig, ax = plt.subplots(figsize=(1.2 * len(CLASS_NAMES) + 2.8, 0.5 * len(rws) + 1.9))
                verdict_matrix(ax, rws, CLASS_NAMES, cells, t)
                ax.set_title(f"Per-class IoU contrasts vs {ref}, hidden px ({n}, {split}, {lv});\nHolm over the "
                             f"{len(ccon)} per-class contrasts", loc="left", fontsize=9)
                fig.tight_layout()
            ctx.save(fig, f"{pre}_class_verdicts", [_contrast_csv(c) for c in ccon],
                     "Per-class IoU difference (family - reference, same pipeline) and verdict; a class present in "
                     "fewer than 3 AOIs with >= 500 px is 'insufficient' (no claim either way).", [p])

    # 5) confusion matrices of the reference family's pipelines
    if ref:
        brow = S.clf_bench_rows(raw, lv)
        for q in pipes:
            if q == "true" or (q, ref) not in brow:
                continue
            cms, _ = S.clf_bench_cms(raw, lv, brow[(q, ref)])
            cm = cms.sum(0)
            fig = charts.confusion_heatmap(cm, title=f"{ref} | {q} ({lv}, hidden px, row-normalised)", theme=ctx.theme)
            ctx.save(fig, f"{pre}_cm_{_safe(q)}_{_safe(ref)}",
                     [{"label": CLASS_NAMES[i], **{CLASS_NAMES[j]: int(cm[i, j]) for j in range(cm.shape[1])}}
                      for i in range(cm.shape[0])],
                     "Confusion matrix (rows = Dynamic World label, cols = prediction) pooled over the scenes and seed "
                     "members.", [p])


# ================================================================ bare land
def fig_bare_land(paths: List[str], ctx: Ctx):
    done = 0
    for p in paths:
        d = load(p)
        guard_split(d, p, ctx)
        if "classifier_on_bare_px" not in d:
            ctx.notes.append(f"{os.path.basename(p)}: no classifier_on_bare_px, skipped")
            continue
        n = stem_of(p, "bare_land_", "_val")
        cob = d["classifier_on_bare_px"]
        meths = list(cob)
        vals = {m: [cob[m].get(c) for c in CLASS_NAMES] for m in meths}
        rows = [{"input": m, **{c: cob[m].get(c) for c in CLASS_NAMES}} for m in meths]
        fig = charts.grouped_bars(vals, CLASS_NAMES, ylabel="fraction of DW Bare Land px", ylim=(0, 1),
                                  title=f"Where hidden Bare Land pixels go ({n}): trained classifier's prediction")
        ctx.save(fig, f"bare_land_{n}_predictions", rows, "Prediction of the trained classifier on hidden pixels that "
                 f"Dynamic World calls Bare Land ({d.get('n_bare_hidden_px', '?')} px, almost all Dubai), for the true "
                 "optical, each fill, and the no-fill classifier.", [p])
        if "methods" in d:
            ms = [m for m in d["methods"] if m != "true" and "bias" in d["methods"][m]]
            bands = ["B2", "B3", "B4", "B8"]
            vals = {m: d["methods"][m]["bias"] for m in ms}
            rows = [{"fill": m, **{b: d["methods"][m]["bias"][i] for i, b in enumerate(bands)},
                     "brightness": d["methods"][m].get("brightness"), "rmse": d["methods"][m].get("rmse")} for m in ms]
            fig = charts.grouped_bars(vals, bands, ylabel="mean fill - true reflectance",
                                      title=f"Fill bias on hidden Bare Land pixels ({n}): negative = too dark")
            ctx.save(fig, f"bare_land_{n}_bias", rows, "Per-band mean bias of each fill on hidden Bare Land pixels. "
                     "Every fill is too dark on bright sand (regression towards the surrounding sea/urban mean).", [p])
        done += 1
    if not done:
        raise Skip("no usable bare-land files")


# ================================================================ stories
def fig_story(paths: List[str], ctx: Ctx):
    import matplotlib.pyplot as plt

    done = 0
    for p in paths:
        d = load(p)
        if "stories" not in d:
            ctx.notes.append(f"{os.path.basename(p)}: no stories, skipped")
            continue
        n = stem_of(p, "story_")
        stories = d["stories"]
        k = len(stories)
        if not k:
            continue
        rows = []
        with charts._style(ctx.theme) as t:
            fig, axes = plt.subplots(1, k, figsize=(3.4 * k, 3.0), squeeze=False)
            for ax, (aoi, s) in zip(axes[0], stories.items()):
                cls = s["class"]
                dates = [x["date"] for x in s["dates"]]
                xs = np.arange(len(dates))
                clf = [x["clf"][cls] for x in s["dates"]]
                dw = [x["dw"][cls] for x in s["dates"]]
                ax.plot(xs, clf, color=charts.SLOTS[ctx.theme][0], lw=2, marker="o", ms=4, label="classifier")
                ax.plot(xs, dw, color=t["reference"], lw=2, marker="o", ms=4, label="Dynamic World")
                ax.set_xticks(xs)
                ax.set_xticklabels([x[:7] for x in dates], rotation=30, ha="right")
                held = " (held out)" if s.get("held_out_for_this_model") else " (train AOI)"
                ax.set_title(f"{aoi}{held}\n{cls}: sign {'pass' if s.get('pass') else 'FAIL'}", loc="left", fontsize=8)
                ax.set_ylabel(f"{cls} fraction")
                ax.grid(axis="y")
                for x in s["dates"]:
                    rows.append({"aoi": aoi, "class": cls, "date": x["date"], "classifier": x["clf"][cls],
                                 "dynamic_world": x["dw"][cls], "held_out": s.get("held_out_for_this_model")})
            axes[0][0].legend(loc="upper left", bbox_to_anchor=(0, -0.3), ncol=2)
            fig.suptitle(f"Known-story check: {n}", x=0.01, ha="left", fontsize=10)
            fig.tight_layout()
        ctx.save(fig, f"story_{n}", rows, "Fraction of the story class over the AOI's dates, classifier vs Dynamic "
                 "World. Stories on training AOIs say little; held-out ones are the real test.", [p])
        done += 1
    if not done:
        raise Skip("no usable story files")


# ================================================================ training summaries
def _is_training_summary(d: Dict) -> bool:
    return isinstance(d, dict) and "config" in d and ("history" in d or "best_select_psnr" in d) and "levels" not in d \
        and "raw" not in d


def _history_metric(hist: List[Dict]) -> Optional[str]:
    if not hist:
        return None
    for k in ("psnr", "mIoU", "miou", "clean_mIoU", "miou_clean"):
        if k in hist[0]:
            return k
    num = [k for k, v in hist[0].items() if k != "iter" and isinstance(v, (int, float))]
    return num[0] if num else None


def fig_training(paths: List[str], ctx: Ctx):
    groups: Dict[tuple, Dict[str, List]] = {}
    summary_rows = []
    srcs = []
    for p in paths:
        try:
            d = load(p)
        except (OSError, ValueError):
            continue
        if not _is_training_summary(d):
            continue
        srcs.append(p)
        name = d.get("name") or stem_of(p, "train_")
        cfg = d.get("config", {})
        protocol = cfg.get("protocol", "P1" if "val" in d else "?")
        hist = d.get("history") or []
        metric = _history_metric(hist)
        summary_rows.append({"run": name, "protocol": protocol, "arch": cfg.get("arch"), "params": d.get("params"),
                             "best_iter": d.get("best_iter"), "seconds": d.get("seconds"),
                             "best_select_psnr": d.get("best_select_psnr"), "history_metric": metric,
                             "last_history_value": hist[-1][metric] if metric and hist else None})
        if metric:
            groups.setdefault((protocol, metric), {})[name] = [(h["iter"], h[metric]) for h in hist if metric in h]
    if not summary_rows:
        raise Skip("no training summaries")
    for (protocol, metric), series in sorted(groups.items()):
        names = cap(sorted(series), ctx, f"training {protocol}/{metric}", MAX_PANELS)
        where = "val" if protocol == "P1" else "selection slice" if protocol == "P2" else "checkpoint-selection set"
        fig = charts.small_multiples({n: series[n] for n in names}, "line", "iteration", metric,
                                     f"Training curves, protocol {protocol} ({metric} on {where})")
        rows = [{"run": n, "iter": it, metric: v} for n in sorted(series) for it, v in series[n]]
        ctx.save(fig, f"training_{protocol}_{metric}", rows, f"{metric} during training, measured on the {where}. "
                 "P1 runs were selected on val (a small leak); P2 runs never see val during training.", srcs)
    os.makedirs(ctx.out, exist_ok=True)
    table = os.path.join(ctx.out, "training_summary.csv")
    write_csv(table, summary_rows)
    ctx.written.append({"name": "training_summary", "files": [os.path.relpath(table, ROOT).replace(os.sep, "/")],
                        "caption": "One row per training run (arch, protocol, params, best iteration, wall time).",
                        "sources": [os.path.relpath(s, ROOT).replace(os.sep, "/") for s in srcs]})


# ================================================================ Stage A: architecture search
SA_RUNGS = [("r0_", "rung 0 (150 it)"), ("r1_", "rung 1 (600 it)"), ("rl_", "loss sweep (600 it)"), ("r2_", "rung 2 (1500 it)")]
SA_MARKERS = ("promote1", "promote_loss", "promote2", "skipped_over_cap", "summary")
LOSS_ORDER = ["l1", "l1_ssim", "l1_ssim_sam", "l1_nomask", "l1_ssim_nomask", "l1_ssim_sam_nomask"]  # display order only
R2_RE = re.compile(r"^r2_(?P<arch>.+?)__(?P<loss>.+?)(?P<refine>__refine)?_s(?P<seed>\d+)$")


def sa_ranked(runs: List[Dict], prefix: str) -> List[Dict]:
    """Mirror of program/stage_a.ranked: finished runs of one rung, best selection-slice (PSNR, SSIM) first."""
    rows = [r for r in runs if r.get("name", "").startswith(prefix) and r.get("final") and r.get("select")]
    return sorted(rows, key=lambda r: (r["select"]["psnr"], r["select"]["ssim"]), reverse=True)


def sa_arch(name: str) -> str:
    return name[3:].split("__")[0]


def sa_top3(runs: List[Dict]) -> List[tuple]:
    """Mirror of program/stage_a.promote2: the best 3 distinct (architecture, loss) over rung 1 + the loss sweep."""
    cands = [(r["select"]["psnr"], r["select"]["ssim"], sa_arch(r["name"]), r["config"]["loss"], r)
             for r in sa_ranked(runs, "r1_") + sa_ranked(runs, "rl_")]
    cands.sort(key=lambda c: (c[0], c[1]), reverse=True)
    top, seen = [], set()
    for c in cands:
        if (c[2], c[3]) not in seen:
            seen.add((c[2], c[3]))
            top.append((c[2], c[3], c[0]))
        if len(top) == 3:
            break
    return top


def _jitter(name: str, width: float = 0.16) -> float:
    return ((zlib.crc32(name.encode()) % 1000) / 999 - 0.5) * width


def fig_stage_a(paths: List[str], ctx: Ctx):
    plt = charts._plt()
    from matplotlib.lines import Line2D

    runs, markers = [], {}
    for p in paths:
        try:
            d = load(p)
        except (OSError, ValueError):
            continue
        b = os.path.basename(p)[:-5]
        if b in SA_MARKERS:
            markers[b] = d
        elif isinstance(d, dict) and d.get("select") and "config" in d and "name" in d:
            runs.append(d)
    if not runs:
        raise Skip("no finished Stage A runs in logs/stageA/ yet")
    by = {r["name"]: r for r in runs}
    skipped = markers.get("skipped_over_cap") or {}
    r0 = sa_ranked(runs, "r0_")
    k1 = math.ceil(0.25 * len(r0))
    computed = {r["name"] for r in r0[:k1]}
    promoted = set(markers["promote1"].get("promoted", [])) if "promote1" in markers else computed
    if "promote1" in markers and r0 and len(r0) == markers["promote1"].get("n_rung0") and promoted != computed:
        ctx.notes.append("stageA: promote1.json differs from the ranking recomputed here (ties or rewritten runs?); "
                         "figures use promote1.json")
    top3 = ([tuple(x[:3]) for x in markers["promote2"].get("top3", [])] if "promote2" in markers else sa_top3(runs))
    top_archs = [sa_arch(x) for x in (markers.get("promote_loss") or {}).get("top_archs", [])] or \
        [sa_arch(r["name"]) for r in sa_ranked(runs, "r1_")[:3]]
    srcs = list(paths)

    # 1) every rung: PSNR vs model size (promoted rung-0 runs filled)
    present = [(pre, tt) for pre, tt in SA_RUNGS if any(r["name"].startswith(pre) for r in runs)]
    rank = {}
    for pre, _ in SA_RUNGS:
        for i, r in enumerate(sa_ranked(runs, pre)):
            rank[r["name"]] = i + 1
    rows = [{"run": r["name"], "rung": r["name"].split("_")[0], "rank_in_rung": rank.get(r["name"]), "params": r.get("params"),
             "sec_per_it": r.get("sec_per_it"), "select_psnr": r["select"].get("psnr"), "select_ssim": r["select"].get("ssim"),
             "best_iter": r["select"].get("iter"), "final": r.get("final"),
             "promoted_to_r1": r["name"] in promoted if r["name"].startswith("r0_") else None,
             **{k: r["config"].get(k) for k in ("depth", "base", "fusion", "sar_branch", "loss", "head", "seed")}}
            for r in sorted(runs, key=lambda r: r["name"])]
    with charts._style(ctx.theme) as t:
        k = max(len(present), 1)
        fig, axes = plt.subplots(1, k, figsize=(3.3 * k, 3.4), squeeze=False, sharey=True)
        blue = charts.SLOTS[ctx.theme][0]
        for ax, (pre, title) in zip(axes[0], present):
            rs = [r for r in runs if r["name"].startswith(pre) and r.get("params")]
            prom = [r for r in rs if pre == "r0_" and r["name"] in promoted]
            rest = [r for r in rs if r not in prom]
            ax.scatter([r["params"] / 1e6 for r in rest], [r["select"]["psnr"] for r in rest], s=22,
                       color=blue if pre != "r0_" else t["reference"], edgecolor=t["surface"], linewidth=1.2)
            if prom:
                ax.scatter([r["params"] / 1e6 for r in prom], [r["select"]["psnr"] for r in prom], s=26, color=blue,
                           edgecolor=t["surface"], linewidth=1.2)
            ax.set_title(f"{title}: {len(rs)} runs", loc="left", fontsize=8)
            ax.set_xlabel("parameters (M)")
            ax.grid(True)
            ax.set_axisbelow(True)
        axes[0][0].set_ylabel("selection-slice PSNR (dB)")
        handles = [Line2D([0], [0], ls="none", marker="o", color=blue, label="promoted / later rung"),
                   Line2D([0], [0], ls="none", marker="o", color=t["reference"], label="stopped at rung 0")] \
            if any(pre == "r0_" for pre, _ in present) and promoted else []
        _legend_strip(fig, handles, _suptitle(fig, "Stage A architecture search (ranked on the P2 selection slice, never val)"))
    ctx.save(fig, "stageA_rungs", rows, "Each Stage A run's selection-slice PSNR against model size, one panel per "
             "rung (successive halving: top 25% of rung 0 -> rung 1; top 3 of rung 1 -> loss sweep; top 3 "
             "(architecture, loss) -> rung 2 x 3 seeds). Short rungs favour fast learners.", srcs)

    # 2) successive halving: rung 0 -> rung 1 -> rung 2 per architecture
    if any(r["name"].startswith("r1_") for r in runs):
        r2 = defaultdict(list)
        for r in runs:
            m = R2_RE.match(r["name"])
            if m and r.get("select"):
                r2[(m["arch"], m["loss"], "refine" if m["refine"] else "plain")].append(r)
        cfg_names = [f"#{i + 1} {a} / {l}" for i, (a, l, _) in enumerate(top3)]
        cols = colors_for(cfg_names, ctx)
        rows = []
        with charts._style(ctx.theme) as t:
            fig, ax = plt.subplots(figsize=(8.6, 4.6))
            for r in r0:
                arch = r["name"][3:]
                x0, y0 = _jitter(arch), r["select"]["psnr"]
                r1 = by.get(f"r1_{arch}")
                over = f"r1_{arch}" in skipped
                ax.plot(x0, y0, "o", ms=3.5, color=t["reference"] if r["name"] not in promoted else charts.SLOTS[ctx.theme][0],
                        alpha=0.9, mec="none")
                if r1:
                    ax.plot([x0, 1 + _jitter(arch, 0.1)], [y0, r1["select"]["psnr"]], color=t["reference"], lw=0.7, alpha=0.6)
                    ax.plot(1 + _jitter(arch, 0.1), r1["select"]["psnr"], "o", ms=3.5, color=charts.SLOTS[ctx.theme][0], mec="none")
                elif over:
                    ax.plot(1, y0, "x", ms=6, color=t["ink2"])
                    ax.annotate(f"{arch}: over the time cap", (1, y0), xytext=(6, 0), textcoords="offset points",
                                fontsize=6.5, color=t["ink2"], va="center")
                rows.append({"arch": arch, "r0_psnr": y0, "rank_r0": rank.get(r["name"]), "promoted_r1": r["name"] in promoted,
                             "skipped_over_cap": over, "r1_psnr": r1["select"]["psnr"] if r1 else None,
                             "rank_r1": rank.get(f"r1_{arch}")})
            for i, (arch, loss, _) in enumerate(top3):
                start = by.get(f"r1_{arch}") if loss == "l1_ssim" else by.get(f"rl_{arch}__{loss}")
                plain = r2.get((arch, loss, "plain"), [])
                if not plain:
                    continue
                ys = [r["select"]["psnr"] for r in plain]
                x2 = 2 + (i - 1) * 0.12
                c = cols[cfg_names[i]]
                if start:
                    ax.plot([1, x2], [start["select"]["psnr"], np.mean(ys)], color=c, lw=2)
                ax.errorbar([x2], [np.mean(ys)], yerr=[[np.mean(ys) - min(ys)], [max(ys) - np.mean(ys)]], fmt="o", ms=6,
                            color=c, mec=t["surface"], mew=1.5, elinewidth=1.5, capsize=2)
                rows.append({"arch": arch, "top3_rank": i + 1, "loss": loss, "r2_plain_mean": float(np.mean(ys)),
                             "r2_plain_min": min(ys), "r2_plain_max": max(ys), "r2_seeds": len(ys)})
            n1 = sum(r["name"].startswith("r1_") for r in runs)
            ax.set_xticks([0, 1, 2])
            ax.set_xticklabels([f"rung 0\n150 it, patch 96\n{len(r0)} runs", f"rung 1\n600 it, patch 128\n{n1} runs",
                                f"rung 2\n1500 it, 3 seeds\n{len(top3)} configs"], fontsize=7.5)
            ax.set_xlim(-0.35, 2.9)
            ax.set_ylabel("selection-slice PSNR (dB)")
            ax.grid(axis="y")
            ax.set_axisbelow(True)
            handles = [Line2D([0], [0], color=cols[c], lw=2, marker="o", label=c) for c in cfg_names] + [
                Line2D([0], [0], ls="none", marker="o", color=t["reference"], ms=4, label="stopped at rung 0"),
                Line2D([0], [0], ls="none", marker="o", color=charts.SLOTS[ctx.theme][0], ms=4, label="promoted")]
            _legend_strip(fig, handles, _suptitle(fig, "Stage A successive halving (rung 2: mean of 3 seeds, bar = min-max)"),
                          max_cols=3)
        ctx.save(fig, "stageA_halving", rows, "Successive halving on the selection slice: every architecture at rung 0 "
                 "(150 it), the promoted top 25% at rung 1 (600 it), and the top-3 (architecture, loss) at rung 2 "
                 "(1500 it, seeds 0-2). Rungs differ in budget, so PSNR rises across rungs by design. x = a run "
                 "projected over the per-run time cap (not executed; needs approval).", srcs)

    # 3) leaderboard by fusion point, depth, width, SAR branch (rung 0 = the full grid)
    if r0:
        t3 = {a: (i + 1, l) for i, (a, l, _) in enumerate(top3)}
        rows = []
        for i, r in enumerate(r0):
            arch, c = r["name"][3:], r["config"]
            r1 = by.get(f"r1_{arch}")
            rows.append({"rank_r0": i + 1, "run": r["name"], "arch": arch, "depth": c.get("depth"), "base": c.get("base"),
                         "fusion": c.get("fusion"), "sar_branch": c.get("sar_branch"), "params": r.get("params"),
                         "sec_per_it": r.get("sec_per_it"), "select_psnr": r["select"]["psnr"], "select_ssim": r["select"]["ssim"],
                         "promoted_r1": r["name"] in promoted, "skipped_over_cap": f"r1_{arch}" in skipped,
                         "r1_psnr": r1["select"]["psnr"] if r1 else None, "rank_r1": rank.get(f"r1_{arch}"),
                         "loss_sweep": arch in top_archs, "top3_rank": t3.get(arch, (None,))[0],
                         "top3_loss": t3.get(arch, (None, None))[1]})
        factors = [("fusion", "fusion point", ["early", "mid", "late", "xattn"]), ("depth", "depth", [3, 4, 5]),
                   ("base", "width (base channels)", [32, 48, 64]),
                   ("sar_branch", "SAR branch (early fusion excluded)", ["separate", "shared"])]
        with charts._style(ctx.theme) as t:
            fig, axes = plt.subplots(1, 4, figsize=(12.0, 3.6), sharey=True, squeeze=False)
            for ax, (key, title, order) in zip(axes[0], factors):
                vals = [r for r in r0 if not (key == "sar_branch" and r["config"].get("fusion") == "early")]
                levels = order + sorted({r["config"].get(key) for r in vals} - set(order), key=str)
                levels = [lv for lv in levels if any(r["config"].get(key) == lv for r in vals)]
                for x, lv in enumerate(levels):
                    rs = [r for r in vals if r["config"].get(key) == lv]
                    for r in rs:
                        ax.plot(x + _jitter(r["name"], 0.36), r["select"]["psnr"], "o", ms=4, mec="none",
                                color=charts.SLOTS[ctx.theme][0] if r["name"] in promoted else t["reference"])
                    med = float(np.median([r["select"]["psnr"] for r in rs]))
                    ax.plot([x - 0.25, x + 0.25], [med, med], color=t["ink"], lw=1.5)
                ax.set_xticks(range(len(levels)))
                ax.set_xticklabels([str(lv) for lv in levels])
                ax.set_title(title, loc="left", fontsize=8.5)
                ax.grid(axis="y")
                ax.set_axisbelow(True)
            axes[0][0].set_ylabel("rung-0 selection PSNR (dB)")
            handles = [Line2D([0], [0], ls="none", marker="o", color=charts.SLOTS[ctx.theme][0], label="promoted to rung 1"),
                       Line2D([0], [0], ls="none", marker="o", color=t["reference"], label="stopped at rung 0"),
                       Line2D([0], [0], color=t["ink"], lw=1.5, label="median")]
            _legend_strip(fig, handles, _suptitle(fig, f"Stage A leaderboard by design factor (rung 0, all {len(r0)} "
                                                       "architectures, 150 it)"))
        ctx.save(fig, "stageA_leaderboard", rows, "Rung-0 selection-slice PSNR of every architecture grouped by one "
                 "design factor at a time (other factors vary inside each column); bar = median. The CSV is the full "
                 "leaderboard (rank, rung-1 result, loss sweep, top-3).", srcs)

    # 4) loss sweep on the top-3 architectures (delta vs the l1_ssim rung-1 run of the same architecture)
    sweep = [a for a in top_archs if any(r["name"].startswith(f"rl_{a}__") for r in runs)]
    if sweep:
        rows, panels = [], {}
        for a in sweep:
            base = by.get(f"r1_{a}")
            entries = ([("l1_ssim", base)] if base else []) + [(r["config"]["loss"], r) for r in runs
                                                             if r["name"].startswith(f"rl_{a}__") and r.get("select")]
            for loss in [x for x in LOSS_ORDER if f"rl_{a}__{x}" in skipped]:
                rows.append({"arch": a, "loss": loss, "run": f"rl_{a}__{loss}", "skipped_over_cap": True})
            entries.sort(key=lambda e: (LOSS_ORDER.index(e[0]) if e[0] in LOSS_ORDER else 99, e[0]))
            ref = base["select"]["psnr"] if base else None
            panels[a] = [(loss, r["select"]["psnr"] - ref if ref is not None else None) for loss, r in entries]
            rows += [{"arch": a, "loss": loss, "run": r["name"], "select_psnr": r["select"]["psnr"],
                      "select_ssim": r["select"]["ssim"], "delta_vs_l1_ssim": r["select"]["psnr"] - ref if ref is not None else None,
                      "skipped_over_cap": False} for loss, r in entries]
        with charts._style(ctx.theme) as t:
            k = len(panels)
            fig, axes = plt.subplots(1, k, figsize=(3.4 * k + 1.2, 3.2), squeeze=False, sharey=True)
            for ax, (a, ent) in zip(axes[0], panels.items()):
                losses = [e[0] for e in ent]
                y = np.arange(len(losses))[::-1]
                dv = np.array([np.nan if e[1] is None else e[1] for e in ent], float)
                ax.barh(y, dv, height=0.6, color=charts.SLOTS[ctx.theme][0], edgecolor=t["surface"], linewidth=1.5)
                ax.axvline(0, color=t["axis"], lw=1)
                for yi, v in zip(y, dv):
                    if np.isfinite(v):
                        ax.annotate(f"{v:+.2f}", (v, yi), xytext=(3 if v >= 0 else -3, 0), textcoords="offset points",
                                    ha="left" if v >= 0 else "right", va="center", fontsize=6.5, color=t["ink2"])
                ax.set_yticks(y)
                ax.set_yticklabels(losses, fontsize=7.5)
                ax.set_title(a, loc="left", fontsize=8.5)
                ax.set_xlabel("PSNR - l1_ssim run (dB)")
                ax.grid(axis="x")
                ax.set_axisbelow(True)
                lo, hi = np.nanmin(np.r_[dv, 0]), np.nanmax(np.r_[dv, 0])
                pad = 0.35 * max(hi - lo, 0.05)
                ax.set_xlim(lo - pad, hi + pad)
            fig.tight_layout(rect=(0, 0, 1, _suptitle(fig, "Stage A loss sweep on the top-3 architectures (rung-1 budget, "
                                                             "selection slice)")))
        ctx.save(fig, "stageA_loss_sweep", rows, "Selection-slice PSNR of each loss preset minus the default l1_ssim "
                 "run of the same architecture (both 600 it). Swept on the top-3 architectures only: the design "
                 "assumes no strong architecture x loss interaction outside them.", srcs)

    # 5) rung 2: seed spread of the top 3, refinement head vs plain (+ post-hoc val gain if eval files exist)
    r2runs = [(R2_RE.match(r["name"]), r) for r in runs if R2_RE.match(r["name"])]
    if r2runs:
        evals = {}
        for f in sorted(glob.glob(os.path.join(ctx.logs, "eval_r2_*_val.json"))):
            try:
                e = load(f)
                if e.get("split") == "test" and not ctx.allow_test:
                    continue
                evals[stem_of(f, "eval_", "_val")] = e["levels"]["headline_25"]["bootstrap_model_vs_gaussian"]["psnr"]["mean_gain"]
                srcs.append(f)
            except (OSError, ValueError, KeyError):
                continue
        t3 = {(a, l): i + 1 for i, (a, l, _) in enumerate(top3)}
        groups = defaultdict(list)
        for m, r in r2runs:
            groups[(m["arch"], m["loss"], "refine" if m["refine"] else "plain")].append((int(m["seed"]), r))
        order = sorted(groups, key=lambda g: (t3.get(g[:2], 9), g[2] != "plain", g))
        rows = []
        for g in order:
            plain = {s: r for s, r in groups.get((g[0], g[1], "plain"), [])}
            for s, r in sorted(groups[g]):
                rows.append({"arch": g[0], "loss": g[1], "head": g[2], "seed": s, "run": r["name"],
                             "top3_rank": t3.get(g[:2]), "select_psnr": r["select"]["psnr"], "select_ssim": r["select"]["ssim"],
                             "val_psnr_gain_vs_gaussian": evals.get(r["name"]),
                             "refine_minus_plain_same_seed": (r["select"]["psnr"] - plain[s]["select"]["psnr"])
                             if g[2] == "refine" and s in plain else None})
        k = 2 if evals else 1
        with charts._style(ctx.theme) as t:
            fig, axes = plt.subplots(1, k, figsize=(4.2 * k + 2.8, 0.55 * len(order) + 1.9), squeeze=False, sharey=True)
            lbl = [f"#{t3.get(g[:2], '?')} {g[0]} / {g[1]}{' + refine head' if g[2] == 'refine' else ''}" for g in order]
            y = np.arange(len(order))[::-1]
            for pi, ax in enumerate(axes[0]):
                for yi, g in zip(y, order):
                    pts = [(s, r["select"]["psnr"] if pi == 0 else evals.get(r["name"])) for s, r in sorted(groups[g])]
                    pts = [(s, v) for s, v in pts if _fin(v)]
                    if not pts:
                        continue
                    c = charts.SLOTS[ctx.theme][4] if g[2] == "refine" else charts.SLOTS[ctx.theme][0]
                    vs = [v for _, v in pts]
                    ax.plot([min(vs), max(vs)], [yi, yi], color=c, lw=1.2, alpha=0.6)
                    ax.plot(vs, [yi] * len(vs), "o", ms=6, color=c, mec=t["surface"], mew=1.5)
                    ax.plot([np.mean(vs)] * 2, [yi - 0.25, yi + 0.25], color=t["ink"], lw=1.5)
                ax.set_xlabel("selection-slice PSNR (dB)" if pi == 0 else "val PSNR gain over Gaussian fill (dB, post hoc)")
                ax.grid(axis="x")
                ax.set_axisbelow(True)
                ax.set_title("ranking metric (selection slice)" if pi == 0 else "val, once per checkpoint (not used to rank)",
                             loc="left", fontsize=8.5)
            axes[0][0].set_yticks(y)
            axes[0][0].set_yticklabels(lbl, fontsize=7.5)
            d_ref = [r["refine_minus_plain_same_seed"] for r in rows if _fin(r["refine_minus_plain_same_seed"])]
            sub = (f"; refine - plain, same seed: {np.mean(d_ref):+.3f} dB (n={len(d_ref)})" if d_ref else "")
            handles = [Line2D([0], [0], ls="none", marker="o", color=charts.SLOTS[ctx.theme][0], label="plain head, one dot per seed"),
                       Line2D([0], [0], ls="none", marker="o", color=charts.SLOTS[ctx.theme][4], label="refinement head"),
                       Line2D([0], [0], color=t["ink"], lw=1.5, label="mean over seeds")]
            _legend_strip(fig, handles, _suptitle(fig, f"Stage A rung 2: seed spread of the top 3{sub}"), max_cols=3)
        ctx.save(fig, "stageA_seeds", rows, "Rung-2 runs (1500 it) of the top-3 (architecture, loss), seeds 0-2, and "
                 "the refinement head on the winner. Selection slice = the ranking metric; the val panel (when "
                 "logs/eval_r2_*_val.json exist) is post hoc and was never used for selection. 3 seeds give a spread, "
                 "not a test.", srcs)


# ================================================================ Stage D: LORO, stress tests, uncertainty
STRESS_PIPES = ["true_optical", "cloud_masked_sar_fallback", "gaussian_fill", "model"]
LORO_DOWNSTREAM = ["true_optical", "model", "gaussian_fill", "cloud_masked_sar_fallback"]


def _loro_aois(d: Dict) -> List[str]:
    out = [s.get("aoi") for s in d.get("scenes", [])]
    for f in (d.get("folds") or {}).values():
        out += f.get("held_out", [])
    return out + list(d.get("held_out", []))


def fig_loro(paths: List[str], ctx: Ctx):
    summaries = [p for p in paths if p.endswith("_summary.json")]
    names = {stem_of(p, "loro_", "_summary") for p in summaries}
    pending = defaultdict(int)
    for p in paths:
        b = os.path.basename(p)
        if p in summaries or any(b.startswith(f"loro_{nm}_") for nm in names):
            continue
        try:
            nm = load(p).get("name") or b
        except (OSError, ValueError, AttributeError):
            nm = b
        pending[nm] += 1
    for nm, k in sorted(pending.items()):
        ctx.notes.append(f"LORO '{nm}': {k} fold file(s) but no loro_{nm}_summary.json yet; run "
                         f"`python -I evaluation/loro.py aggregate --name {nm}`")
    loaded = load_guarded(summaries, ctx, check=lambda d, p: guard_aois(_loro_aois(d), p, ctx))
    if not loaded:
        raise Skip("no LORO summaries (logs/stageD/loro_<name>_summary.json) yet")
    for p, d in loaded:
        name = stem_of(p, "loro_", "_summary")
        pre = f"loro_{name}"
        levels = list(d["per_region"])
        lv = "headline_25" if "headline_25" in levels else levels[0]
        regions = list(d["per_region"][lv])
        acr = d["across_folds_mean_std"]
        # table: every level, region rows + mean ± std over folds
        tab = []
        for l2 in levels:
            for r, row in d["per_region"][l2].items():
                tab.append({"level": l2, "region": r, **row})
            tab.append({"level": l2, "region": "mean over folds", **{c: v.get("mean") for c, v in acr.get(l2, {}).items()}})
            tab.append({"level": l2, "region": "std over folds", **{c: v.get("std") for c, v in acr.get(l2, {}).items()}})
        ctx.table(f"{pre}_table", tab, f"LORO {name} ({d['kind']}): one row per held-out region and cloud level, plus "
                  "the mean and sample std over folds.", [p])
        scenes = [s for s in d["scenes"] if s["level"] == lv]
        if d["kind"] == "fusion":
            rows, panels = [], {}
            for metric, unit in (("psnr", "dB"), ("ssim", "")):
                vals, cis = [], []
                for r in regions:
                    sc = [s for s in scenes if s.get("region") == r]
                    bs = S.bootstrap_mean_diff([s["model"][metric] for s in sc], [s["gaussian_fill"][metric] for s in sc],
                                               [s["aoi"] for s in sc], ctx.n_boot, ctx.seed)
                    ci = bs.get("aoi", {}).get("ci", [np.nan, np.nan])
                    vals.append(bs["mean_diff"])
                    cis.append(ci)
                    rows.append({"region": r, "metric": metric, "gain": bs["mean_diff"], "aoi_ci_lo": ci[0], "aoi_ci_hi": ci[1],
                                 "n_scenes": bs["n"], "n_aois": bs.get("aoi", {}).get("n_aois"),
                                 "fold_mean": acr[lv].get(f"gain_{metric}", {}).get("mean"),
                                 "fold_std": acr[lv].get(f"gain_{metric}", {}).get("std")})
                panels[metric] = (vals, cis, acr[lv].get(f"gain_{metric}", {}), unit)
            plt = charts._plt()
            from matplotlib.lines import Line2D

            with charts._style(ctx.theme) as t:
                fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6), squeeze=False)
                for ax, (metric, (vals, cis, ms, unit)) in zip(axes[0], panels.items()):
                    x = np.arange(len(regions))
                    v = np.array([np.nan if not _fin(a) else a for a in vals])
                    err = np.array([[v[i] - c[0] if _fin(c[0]) else 0, c[1] - v[i] if _fin(c[1]) else 0]
                                    for i, c in enumerate(cis)]).T
                    charts._bars(ax, x, v, 0.6, charts.SLOTS[ctx.theme][0], t, err)
                    if _fin(ms.get("mean")):
                        ax.axhline(ms["mean"], color=t["ink2"], lw=1.2, ls="--")
                    ax.axhline(0, color=t["axis"], lw=1)
                    ax.set_xticks(x)
                    ax.set_xticklabels(regions, rotation=25, ha="right")
                    ax.set_ylabel(f"{metric.upper()} gain" + (f" ({unit})" if unit else ""))
                    ax.set_title(f"fusion fill - Gaussian fill, {metric.upper()}", loc="left", fontsize=8.5)
                    ax.grid(axis="y")
                    ax.set_axisbelow(True)
                handles = [Line2D([0], [0], color=charts.SLOTS[ctx.theme][0], lw=6, label="held-out region (AOI-cluster 95% CI)"),
                           Line2D([0], [0], color=t["ink2"], lw=1.2, ls="--", label="mean over the 6 folds")]
                _legend_strip(fig, handles, _suptitle(fig, f"LORO {name}: fusion gain on each held-out region ({lv})"))
            ctx.save(fig, f"{pre}_regions", rows, "Leave-one-region-out: each fold trains without one region and is "
                     "scored on it. Bar = mean per-scene gain over the Gaussian fill on that region's hidden pixels; "
                     "whisker = AOI-cluster bootstrap 95% CI inside the region (3-7 AOIs, so wide); dashed = mean over "
                     "folds.", [p])
            per = d["per_region"][lv]
            if any(f"mIoU_{m}" in per[r] for r in regions for m in LORO_DOWNSTREAM):
                labels = {m: pipe_label(m) for m in LORO_DOWNSTREAM}
                vals = {labels[m]: [per[r].get(f"mIoU_{m}") for r in regions] + [acr[lv].get(f"mIoU_{m}", {}).get("mean")]
                        for m in LORO_DOWNSTREAM}
                errs = {labels[m]: [0] * len(regions) + [acr[lv].get(f"mIoU_{m}", {}).get("std") or 0] for m in LORO_DOWNSTREAM}
                cols = {labels[m]: charts.method_color(m, ctx.theme) for m in LORO_DOWNSTREAM}
                order = [labels[m] for m in ("true_optical", "gaussian_fill", "model", "cloud_masked_sar_fallback")]
                fig = charts.grouped_bars({k: vals[k] for k in order}, regions + ["mean ± std"], ylabel="mIoU vs DW, hidden px",
                                          title=f"LORO {name}: land cover on each held-out region ({lv}), that fold's classifier",
                                          errors={k: errs[k] for k in order}, colors=cols, figsize=(9.0, 3.8), theme=ctx.theme)
                ctx.save(fig, f"{pre}_downstream", [{"region": r, **{f"mIoU_{m}": per[r].get(f"mIoU_{m}") for m in LORO_DOWNSTREAM}}
                                                   for r in regions], "Downstream mIoU against Dynamic World on the "
                         "held-out region's hidden pixels, with the fold's own LORO classifier: true optical (upper "
                         "bound), fusion fill, Gaussian fill, no fill. Last group: mean ± std over folds.", [p])
            series, rows = {}, []
            for r in regions:
                pts = []
                for l2 in levels:
                    row = d["per_region"][l2].get(r)
                    if row and "gain_psnr" in row:
                        pts.append((LEVEL_FRAC.get(l2, np.nan), row["gain_psnr"]))
                        rows.append({"region": r, "level": l2, "hidden_frac": LEVEL_FRAC.get(l2), "gain_psnr": row["gain_psnr"],
                                     "gain_ssim": row.get("gain_ssim")})
                series[r] = sorted(pts)
            fig = charts.small_multiples(series, "line", "fraction hidden", "PSNR gain (dB)",
                                         f"LORO {name}: fusion gain over the Gaussian fill by cloud cover, per held-out region",
                                         reference=0.0, ncols=3, theme=ctx.theme)
            ctx.save(fig, f"{pre}_by_level", rows, "Per-region PSNR gain over the Gaussian fill at each synthetic "
                     "cloud level (the grey line is no gain).", [p])
        else:
            per = d["per_region"][lv]
            ms = acr[lv]
            vals = {"true optical (upper bound)": [per[r].get("mIoU_true_optical") for r in regions] + [ms.get("mIoU_true_optical", {}).get("mean")],
                    "no fill (cloud-aware)": [per[r].get("mIoU_no_fill") for r in regions] + [ms.get("mIoU_no_fill", {}).get("mean")]}
            errs = {"true optical (upper bound)": [0] * len(regions) + [ms.get("mIoU_true_optical", {}).get("std") or 0],
                    "no fill (cloud-aware)": [0] * len(regions) + [ms.get("mIoU_no_fill", {}).get("std") or 0]}
            cols = {"true optical (upper bound)": charts.THEMES[ctx.theme]["reference"],
                    "no fill (cloud-aware)": charts.method_color("nofill", ctx.theme)}
            fig = charts.grouped_bars(vals, regions + ["mean ± std"], ylabel="mIoU vs DW, hidden px", errors=errs,
                                      colors=cols, title=f"LORO {name}: classifier on each held-out region ({lv})",
                                      figsize=(8.5, 3.6), theme=ctx.theme)
            ctx.save(fig, f"{pre}_regions", [{"region": r, **per[r]} for r in regions], "Leave-one-region-out "
                     "classifier: mIoU against Dynamic World on the held-out region's hidden pixels, cloud-aware no-fill "
                     "input vs the true-optical upper bound. Last group: mean ± std over folds.", [p])
            cells = {(r, c): per[r].get(f"iou_no_fill_{c}") for r in regions for c in CLASS_NAMES}
            fig = value_heatmap(regions, CLASS_NAMES, cells, ctx, f"LORO {name}: no-fill IoU per class and held-out region ({lv})",
                                cbar_label="IoU vs DW")
            ctx.save(fig, f"{pre}_per_class", [{"region": r, **{c: cells[(r, c)] for c in CLASS_NAMES}} for r in regions],
                     "Per-class IoU of the no-fill classifier on each held-out region ('-' = class absent).", [p])
            if "clean" in d["per_region"]:
                cl = d["per_region"]["clean"]
                vals = {"true optical (upper bound)": [cl[r].get("mIoU_true_optical") for r in cl],
                        "SAR only": [cl[r].get("mIoU_sar_only") for r in cl]}
                fig = charts.grouped_bars(vals, list(cl), ylabel="mIoU vs DW, all labelled px",
                                          colors={"true optical (upper bound)": charts.THEMES[ctx.theme]["reference"],
                                                  "SAR only": charts.SLOTS[ctx.theme][0]},
                                          title=f"LORO {name}: clean scenes, true optical vs SAR only", figsize=(8.0, 3.4),
                                          theme=ctx.theme)
                ctx.save(fig, f"{pre}_clean", [{"region": r, **cl[r]} for r in cl], "Clean scenes (no synthetic cloud), "
                         "all labelled pixels: the same classifier with optical + SAR vs SAR only.", [p])
        # claims: region clusters (honest unit for transfer) and AOI clusters (anti-conservative), same records
        rr = S.analyze_loro(d, lv, "region", n_boot=ctx.n_boot, seed=ctx.seed)
        ra = S.analyze_loro(d, lv, "aoi", n_boot=ctx.n_boot, seed=ctx.seed)
        if rr:
            fig = charts.forest_plot(_forest_rows(rr), title=f"LORO {name}: pooled held-out claims, region-cluster bootstrap ({lv})",
                                     xlabel="difference A - B (95% CI, 6 region clusters)", theme=ctx.theme)
            ctx.save(fig, f"{pre}_claims", [_contrast_csv(r, cluster="region") for r in rr] +
                     [_contrast_csv(r, cluster="aoi") for r in ra],
                     "All held-out scenes pooled (each AOI is held out exactly once). CIs resample whole held-out "
                     "regions (6 clusters); the CSV also has the AOI-cluster version (31 clusters, anti-conservative "
                     "when AOIs of a region are correlated). Verdicts per evaluation/stats.py, Holm within each.", [p])


def _claim_rows(recs: List[Dict]) -> List[Dict]:
    """CSV rows of saved stats records, as the post-Phase 5 LORO figures write them (one row per claim)."""
    return [{"claim": r["name"], "metric": r["metric"], "diff": r["mean_diff"], "aoi_ci_lo": r["aoi"]["ci"][0],
             "aoi_ci_hi": r["aoi"]["ci"][1], "aoi_p_holm": r.get("p_aoi_adj"),
             "frac_aois_improved": r.get("effect", {}).get("frac_aois_improved"), "verdict": r.get("verdict"),
             "n_aois": r["aoi"].get("n_aois")} for r in recs]


def fig_loro_gap(paths: List[str], ctx: Ctx):
    """Post-Phase 5 LORO-gap analysis (evaluation/loro_gap.py, logs/postP5/loro_gap_<full>.json): the full Stage A model
    vs the LORO fold models on identical pixels, and the mask effect. Re-plots the saved records (no new statistics)."""
    loaded = load_guarded(paths, ctx)
    if not loaded:
        raise Skip("no loro_gap files")
    series = ("full model, val masks", "full model, LORO masks", "LORO model, LORO masks")
    keys = ("full_val_masks", "full_loro_masks", "loro")
    for p, d in loaded:
        name = stem_of(p, "loro_gap_")
        recs = [r for r in d.get("records", []) if r.get("metric") in ("psnr", "mIoU", "ssim_composite")]
        if not recs:
            ctx.notes.append(f"{os.path.basename(p)}: no records, skipped")
            continue
        rows = _claim_rows(recs)
        ps = [r for r in recs if r["metric"] == "psnr"]
        fig = charts.forest_plot([{"name": r["name"].replace(" [psnr]", ""), "diff": r["mean_diff"], "ci": r["aoi"]["ci"],
                                   "verdict": r.get("verdict")} for r in ps],
                                 title=f"Why LORO gains less than val: same-pixel comparisons ({name})",
                                 xlabel="PSNR difference, dB (AOI-cluster 95% CI)", figsize=(9.5, 0.42 * len(ps) + 1.4))
        ctx.save(fig, f"loro_gap_{name}", rows,
                 "Post hoc, train + val only. The full Stage A model and each LORO fold model scored on the SAME hidden "
                 "pixels of each held-out scene; 'unseen' = AOIs neither model trained on (6 val + 4 selection-slice). "
                 "The last row compares the full model's gain on val under val-protocol vs LORO masks. Verdicts: "
                 "evaluation/stats.py, Holm over the file's claims (the CSV includes the SSIM and mIoU rows).", [p])
        pa = d.get("per_aoi", {})
        aois = sorted((a for a, r in pa.items() if r.get("group") in ("val", "selection")),
                      key=lambda a: (pa[a]["group"] != "val", a))
        if aois:
            vals = {s_: [pa[a].get(k) for a in aois] for s_, k in zip(series, keys)}
            fig = charts.grouped_bars(vals, aois, ylabel="PSNR gain over Gaussian fill (dB)",
                                      title=f"Gain over the Gaussian fill on AOIs neither model trained on ({name})",
                                      figsize=(9.5, 3.6))
            ctx.save(fig, f"loro_gap_{name}_by_aoi",
                     [{"aoi": a, "group": pa[a]["group"], "region": pa[a].get("region"),
                       **{k: pa[a].get(k) for k in keys},
                       "nearest_train_km_full": pa[a].get("nearest_train_km_full"),
                       "nearest_train_km_loro": pa[a].get("nearest_train_km_loro")} for a in aois],
                     "Per-AOI mean PSNR gain over the Gaussian fill (25% cloud). Val AOIs first, then the 4 selection-slice "
                     "AOIs (no val-protocol run, so no first bar). Missing bars are gaps, not zeros.", [p])


def fig_loro_seed_check(paths: List[str], ctx: Ctx):
    """Post-Phase 5 LORO seed checks (evaluation/loro_seed_check.py, logs/postP5/loro_seed_check*.json): the full Stage A
    model against LORO models of several seeds on identical pixels. Re-plots the saved records (no new statistics). A
    file with three LORO seeds ('loro_seeds' in the report) also gets a per-AOI chart: each LORO seed's gain and the full
    model's mean gain, with the full model's min-max over its seeds as the error bar."""
    loaded = load_guarded(paths, ctx)
    if not loaded:
        raise Skip("no loro_seed_check files")
    for p, d in loaded:
        name = stem_of(p)
        recs = [r for r in d.get("records", []) if r.get("metric") == "psnr"]
        if not recs:
            ctx.notes.append(f"{os.path.basename(p)}: no records, skipped")
            continue
        rows = _claim_rows(recs)
        fig = charts.forest_plot([{"name": r["name"].replace(", same pixels", "").replace(" [psnr]", ""),
                                   "diff": r["mean_diff"], "ci": r["aoi"]["ci"], "verdict": r.get("verdict")} for r in recs],
                                 title=f"Full model vs LORO models of several seeds, same pixels ({name})",
                                 xlabel="PSNR difference, dB (AOI-cluster 95% CI)", figsize=(10.5, 0.42 * len(recs) + 1.4))
        ctx.save(fig, name, rows,
                 "Post hoc, train + val only. The full Stage A model and the LORO fold models of each seed scored on the "
                 "SAME hidden pixels (25% cloud); 'unseen' = AOIs neither model trained on (6 val + 4 selection-slice). "
                 f"Regions: {', '.join(d.get('regions', []))}. Verdicts: evaluation/stats.py, Holm over the file's claims.",
                 [p])
        seeds, fulls, pa = d.get("loro_seeds"), d.get("full_models", []), d.get("per_aoi", {})
        aois = sorted((a for a, r in pa.items() if r.get("group") in ("val", "selection")),
                      key=lambda a: (pa[a]["group"] != "val", a))
        if not (seeds and fulls and aois):
            continue
        full_vals = {a: [pa[a][f] for f in fulls if _fin(pa[a].get(f))] for a in aois}
        full_label = f"full model, mean of {len(fulls)} seeds"
        vals = {full_label: [float(np.mean(full_vals[a])) if full_vals[a] else None for a in aois]}
        vals.update({k.replace("loro_s", "LORO seed "): [pa[a].get(k) for a in aois] for k in seeds})
        errs = {full_label: [(min(full_vals[a]), max(full_vals[a])) if full_vals[a] else (None, None) for a in aois]}
        fig = charts.grouped_bars(vals, aois, ylabel="PSNR gain over Gaussian fill (dB)", errors=errs,
                                  title=f"Gain over the Gaussian fill per LORO seed, AOIs neither model trained on ({name})",
                                  figsize=(10.5, 3.8))
        ctx.save(fig, f"{name}_by_aoi",
                 [{"aoi": a, "group": pa[a]["group"], "region": pa[a].get("region"),
                   **{k: pa[a].get(k) for k in list(seeds) + list(fulls)},
                   "loro_range": (pa[a].get("loro_spread") or {}).get("range"),
                   "full_range": (pa[a].get("full_spread") or {}).get("range")} for a in aois],
                 "Per-AOI mean PSNR gain over the Gaussian fill (25% cloud), val AOIs first, then the 4 selection-slice "
                 "AOIs. The first bar is the full model's mean over its seeds, with its min-max over those seeds; the "
                 "others are one LORO model each. Reconstruction of synthetic-cloud pixels, not ground truth.", [p])


def _lolo_label(name: str) -> str:
    """A short plot label for an evaluation/lolo.py claim name (the CSV keeps the full name)."""
    for a, b in ((" model vs ", " − "), (" model, same pixels @ ", ", "), (" [psnr]", ""),
                 ("size-matched folds (forest + water + agriculture)", "size-matched folds"),
                 ("(reference: claims Q)", "(reference, claims Q)"),
                 ("(NOT size-matched: 13 training AOIs)", "(13 training AOIs, not size-matched)")):
        name = name.replace(a, b)
    return name


def fig_lolo_gap(paths: List[str], ctx: Ctx):
    """Post-Phase 5 leave-one-landscape-out analysis (evaluation/lolo.py gap, logs/postP5/lolo_gap*.json): the LORO,
    LOLO and full models on identical pixels of each target scene. Re-plots the saved records (no new statistics): one
    forest plot of the primary (size-matched) family and the per-type family, and the per-AOI gain of each model."""
    loaded = load_guarded(paths, ctx)
    if not loaded:
        raise Skip("no lolo_gap files")
    series = (("full model", "full"), ("LORO model (never saw the region)", "loro"),
              ("LOLO model (never saw the landscape type)", "lolo"))
    for p, d in loaded:
        name = stem_of(p)
        fams = [("primary", r) for r in d.get("primary", [])] + [("by type", r) for r in d.get("by_type", [])]
        fams = [(f, r) for f, r in fams if r.get("metric") == "psnr" and _fin(r.get("mean_diff"))]
        if not fams:
            ctx.notes.append(f"{os.path.basename(p)}: no records, skipped")
            continue
        fig = charts.forest_plot([{"name": _lolo_label(r["name"]), "diff": r["mean_diff"], "ci": r.get("aoi", {}).get("ci", [np.nan, np.nan]),
                                   "verdict": r.get("verdict")} for f, r in fams],
                                 title=f"Never saw the landscape type vs never saw the region, same pixels ({name})",
                                 xlabel="PSNR difference, dB (AOI-cluster 95% CI)", figsize=(10.5, 0.42 * len(fams) + 1.4))
        ctx.save(fig, name, [{"family": f, **row} for (f, _), row in zip(fams, _claim_rows([r for _, r in fams]))],
                 "Post hoc, train + val only. Each target scene scored by the full Stage A model, the LORO model that "
                 "never saw its region and the LOLO model that never saw its landscape type, on the SAME hidden pixels "
                 "(25% cloud); each model is its seed mean. Positive LORO - LOLO = the model without the landscape type "
                 "does worse. Holm within each family: 'primary' = the size-matched folds (forest, water, agriculture) "
                 "pooled, 'per type' = LORO vs LOLO for each type (urban trains on fewer AOIs). Synthetic clouds, not "
                 "ground truth.", [p])
        pa = d.get("per_aoi", {})
        aois = sorted(pa, key=lambda a: (pa[a].get("type", ""), pa[a].get("region", ""), a))
        if not aois:
            continue
        fig = charts.grouped_bars({lab: [pa[a].get(k) for a in aois] for lab, k in series},
                                  [f"{a} ({pa[a].get('type', '?')})" for a in aois],
                                  ylabel="PSNR gain over Gaussian fill (dB)",
                                  title=f"Gain over the Gaussian fill per target AOI ({name})", figsize=(10.5, 3.8))
        ctx.save(fig, f"{name}_by_aoi",
                 [{"aoi": a, "type": pa[a].get("type"), "region": pa[a].get("region"), "scenes": pa[a].get("scenes"),
                   **{k: pa[a].get(k) for _, k in series}, "loro_minus_lolo": pa[a].get("loro_minus_lolo"),
                   **{f"n_seeds_{k}": (pa[a].get("n_seeds") or {}).get(k) for _, k in series}} for a in aois],
                 "Per target AOI, the mean PSNR gain over the Gaussian fill (25% cloud) of each model's seed mean, "
                 "grouped by landscape type. Synthetic-cloud pixels, not ground truth.", [p])


def fig_stress(paths: List[str], ctx: Ctx):
    loaded = load_guarded(paths, ctx)
    if not loaded:
        raise Skip("no stress-test files")
    for p, d in loaded:
        name = stem_of(p, "stress_")
        lvd, conds = d.get("levels", {}), d.get("conditions", [])
        by_lv = defaultdict(list)
        for s in d.get("scenes", []):
            by_lv[s["level"]].append(s)
        ids = [c["id"] for c in conds if lvd.get(c["id"], {}).get("n_scenes")]
        pipes = [q for q in STRESS_PIPES if any(q in lvd.get(c, {}).get("landcover", {}) for c in ids)]
        has_f = any("fusion" in lvd.get(c, {}) for c in ids)

        def lc_point(cid, q):
            sc = [s for s in by_lv[cid] if q in s.get("downstream_cm", {})]
            v = lvd.get(cid, {}).get("landcover", {}).get(q, {}).get("mIoU")
            if not sc or not _fin(v):
                return v, None, None
            w = S.cluster_weights([s["aoi"] for s in sc], ctx.n_boot, ctx.seed)
            m, _ = S.miou_batch(np.tensordot(w, np.array([s["downstream_cm"][q] for s in sc], float), axes=(1, 0)))
            lo, hi = S.percentile_ci(m)
            return v, lo, hi

        def fu_point(cid, q):
            sc = [s for s in by_lv[cid] if q in s]
            v = lvd.get(cid, {}).get("fusion", {}).get(q, {}).get("psnr")
            if not sc or not _fin(v):
                return v, None, None
            bs = S.bootstrap_mean_diff([s[q]["psnr"] for s in sc], None, [s["aoi"] for s in sc], ctx.n_boot, ctx.seed)
            return v, *bs["aoi"]["ci"]

        def build(series_names, point):
            panels, rows = {}, []
            for shape, title in (("rect", "cloud cover, rectangles"), ("blob", "cloud cover, blobs")):
                cs = [c for c in conds if c.get("shape") == shape and c["id"] in ids]
                if cs:
                    panels[title] = {"series": {q: [(100 * c["frac"], *point(c["id"], q)) for c in cs] for q in series_names},
                                     "xlabel": "% of the scene hidden", "xticks": [10, 30, 50, 70, 90]}
            cs = [c for c in conds if c["axis"] == "sar_noise" and c["id"] in ids]
            if cs:
                pts = lambda q: ([(0.0, *point("baseline", q))] if "baseline" in ids else []) + [  # noqa: E731
                    (c["sigma_db"], *point(c["id"], q)) for c in cs]
                panels["SAR noise (25% hidden)"] = {"series": {q: pts(q) for q in series_names}, "xlabel": "added noise (dB)",
                                                    "xticks": [0, 0.5, 1, 2, 3]}
            for axis, title, lab in (("sar_missing", "missing SAR (25% hidden)", {"sar_missing_current": "this date",
                                                                                "sar_missing_context": "other dates",
                                                                                "sar_missing_all": "all dates"}),
                                     ("date_shift", "SAR date shift (25% hidden)", {})):
                cs = [c for c in conds if c["axis"] == axis and c["id"] in ids]
                if not cs:
                    continue
                cats = (["baseline"] if "baseline" in ids else []) + [c["id"] for c in cs]

                def cat_label(cid):
                    if cid == "baseline":
                        return "none"
                    v = lvd[cid]
                    if "sar_shift_days" in v:
                        return f"{cid.split('_')[-1]}\n({v['sar_shift_days']:.0f} d)"
                    if "context_mean_abs_days" in v:
                        return f"far context\n({v['context_mean_abs_days']:.0f} d)"
                    return lab.get(cid, cid)
                panels[title] = {"series": {q: [(i, *point(cid, q)) for i, cid in enumerate(cats)] for q in series_names},
                                 "xticks": list(range(len(cats))), "xticklabels": [cat_label(c) for c in cats], "dots": True,
                                 "rot": 0}
            for title, P in panels.items():
                for q, pts in P["series"].items():
                    for pt in pts:
                        rows.append({"panel": title, "series": q, "x": pt[0], "value": pt[1], "aoi_ci_lo": pt[2], "aoi_ci_hi": pt[3]})
            return panels, rows

        if pipes:
            panels, rows = build(pipes, lc_point)
            fig = line_panels(panels, ctx, f"Stress test {name}: land cover vs Dynamic World on hidden px ({d.get('split')})",
                              "mIoU", ncols=5, panel_size=(2.7, 2.6))
            ctx.save(fig, f"stress_{name}_landcover", rows, "Pooled mIoU against Dynamic World on the hidden pixels "
                     "under each stress: cloud cover 10-90% (rectangles / blobs), additive SAR noise, missing SAR, SAR "
                     "from another date (nearest r1..r3) and, for stacked-date classifiers, the farthest context dates. "
                     "Band / whisker: AOI-cluster bootstrap 95% CI. Cloud conditions hide different pixels than the "
                     "25% baseline; the SAR conditions hide the same ones.", [p])
        if has_f:
            fs = ["gaussian_fill", "model"]
            panels, rows = build(fs, fu_point)
            fig = line_panels(panels, ctx, f"Stress test {name}: reconstruction of hidden px ({d.get('split')})",
                              "PSNR (dB)", ncols=5, panel_size=(2.7, 2.6))
            ctx.save(fig, f"stress_{name}_fusion", rows, "Mean per-scene PSNR on the hidden pixels of the fusion fill "
                     "and the Gaussian fill (which uses no SAR, so SAR stresses leave it flat). Whisker / band: "
                     "AOI-cluster bootstrap 95% CI of the mean.", [p])
        recs = S.analyze_stress(d, n_boot=ctx.n_boot, seed=ctx.seed)
        for kind, sub, suffix, xl in (("cm", [r for r in recs if r["kind"] == "cm"], "deltas", "mIoU change vs baseline"),
                                      ("scalar", [r for r in recs if r["kind"] == "scalar"], "deltas_psnr",
                                       "fusion-fill PSNR change vs baseline (dB)")):
            if not sub:
                continue
            fr = [{"name": f"{r['condition']} · {PIPE_LABELS.get(r['pipeline'], r['pipeline'])}", "diff": r["mean_diff"],
                   "ci": r["aoi"]["ci"], "verdict": r["verdict"]} for r in sub if _fin(r["mean_diff"])]
            fig = charts.forest_plot(fr, title=f"Stress test {name}: paired change vs the baseline (same hidden px)",
                                     xlabel=f"{xl} (AOI-cluster 95% CI)", theme=ctx.theme)
            ctx.save(fig, f"stress_{name}_{suffix}", [_contrast_csv(r, condition=r["condition"], pipeline=r["pipeline"])
                                                      for r in sub],
                     "Stressed minus baseline on the same scenes and hidden pixels (SAR noise / missing / date shift / "
                     "context), paired by scene; AOI-cluster bootstrap; Holm over all the records of this file "
                     "(land cover and PSNR together); verdict printed per row. Negative = the stress hurts.", [p])
        tab = []
        for c in conds:
            v = lvd.get(c["id"], {})
            if not v.get("n_scenes"):
                continue
            r = {"condition": c["id"], "axis": c["axis"], "n_scenes": v["n_scenes"], "hidden_frac": v.get("hidden_frac"),
                 "sar_shift_days": v.get("sar_shift_days"), "context_mean_abs_days": v.get("context_mean_abs_days")}
            for m in ("model", "gaussian_fill"):
                for k in ("psnr", "ssim"):
                    r[f"{m}_{k}"] = v.get("fusion", {}).get(m, {}).get(k)
            r["model_psnr_delta_vs_baseline"] = v.get("fusion_model_delta_vs_baseline", {}).get("psnr")
            for q in STRESS_PIPES:
                r[f"mIoU_{q}"] = v.get("landcover", {}).get(q, {}).get("mIoU")
                r[f"mIoU_delta_{q}"] = v.get("mIoU_delta_vs_baseline", {}).get(q)
            tab.append(r)
        ctx.table(f"stress_{name}_table", tab, f"Stress test {name}: one row per condition (pooled).", [p])


UNC_FUSION_SCORES = {"ensemble_std": "seed-ensemble std", "dist_to_visible": "distance to visible px (control)",
                     "gauss_disagreement": "|ensemble - Gaussian fill| (control)"}
UNC_CLF_SCORES = {"entropy": "ensemble entropy", "mutual_info": "mutual information", "one_minus_maxp": "ensemble 1 - max p",
                  "single_entropy": "one model: entropy", "single_one_minus_maxp": "one model: 1 - max p"}


def fig_uncertainty(paths: List[str], ctx: Ctx):
    loaded = load_guarded(paths, ctx)
    if not loaded:
        raise Skip("no uncertainty files")
    t = charts.THEMES[ctx.theme]
    auroc = {"fusion": ({}, [], []), "classifier": ({}, [], [])}
    for p, d in loaded:
        name = stem_of(p, "uncertainty_")
        kind = d.get("kind")
        levels = d.get("levels", {})
        if kind == "fusion":
            panels, ctrl, rows = {}, {}, []
            for lv, L in levels.items():
                b = L.get("binned", {})
                a, s = L.get("auroc_large_err", {}), L.get("spearman_vs_abs_err", {})
                panels[f"{lv}: Spearman {s.get('ensemble_std', np.nan):.2f}, AUROC {a.get('ensemble_std', np.nan):.2f}"] = {
                    "series": {"ensemble_std": [(x["score_mean"], x["err_mean"]) for x in b.get("ensemble_std", [])]},
                    "xlabel": "mean ensemble std (reflectance)"}
                ctrl[lv] = {"series": {k: [(j + 1, x["err_mean"]) for j, x in enumerate(b.get(k, []))] for k in UNC_FUSION_SCORES},
                            "xlabel": "score bin (equal-count, low -> high)"}
                for k in UNC_FUSION_SCORES:
                    for j, x in enumerate(b.get(k, [])):
                        rows.append({"level": lv, "score": k, "bin": j + 1, **x})
                auroc["fusion"][0].update({(f"{name} · {lv}", k): a.get(k) for k in UNC_FUSION_SCORES})
                auroc["fusion"][1].append(f"{name} · {lv}")
                auroc["fusion"][2].append({"file": name, "level": lv, "n_px": L.get("n_px"),
                                           **{f"auroc_{k}": a.get(k) for k in UNC_FUSION_SCORES},
                                           **{f"spearman_{k}": s.get(k) for k in UNC_FUSION_SCORES},
                                           "psnr_ensemble_mean": L.get("psnr_ensemble_mean"), "psnr_members_mean": L.get("psnr_members_mean")})
            fig = line_panels(panels, ctx, f"Fusion seed ensemble {name}: is the spread a warning? ({d.get('split')})",
                              "mean |error| (reflectance)", labels=UNC_FUSION_SCORES, sharey=False, ncols=2,
                              panel_size=(3.6, 2.8))
            ctx.save(fig, f"uncertainty_{name}_binned", rows, "Hidden pixels binned by the per-pixel std over the "
                     f"{len(d.get('members', []))} seed members (10 equal-count bins): mean ensemble std vs mean |ensemble "
                     "mean - truth|. Title: Spearman of std vs error, AUROC of std for flagging the 10% largest errors.", [p])
            styles = {"dist_to_visible": {"ls": "--", "marker": "s"}, "gauss_disagreement": {"ls": ":", "marker": "D"}}
            fig = line_panels(ctrl, ctx, f"Fusion seed ensemble {name}: ensemble std vs geometric controls",
                              "mean |error| (reflectance)", labels=UNC_FUSION_SCORES, styles=styles, ncols=2,
                              panel_size=(3.6, 2.8), sharey=False)
            ctx.save(fig, f"uncertainty_{name}_controls", rows, "Mean error per equal-count bin of three scores: the "
                     "ensemble std and two controls an uncertainty must beat to be useful (distance to the nearest "
                     "visible pixel; disagreement with the Gaussian fill). A steeper rise = better ranking of errors.", [p])
        elif kind == "classifier":
            panels, bins, rows = {}, {}, []
            for c, L in levels.items():
                rc = L.get("risk_coverage", {})
                ser = {k: [(cv, r) for cv, r in zip(rc[k]["coverage"], rc[k]["risk"])] for k in UNC_CLF_SCORES if k in rc}
                e = L.get("error_rate")
                any_rc = next(iter(rc.values()), None)
                if any_rc and _fin(e):
                    ser["oracle"] = [(cv, max(0.0, cv - (1 - e)) / cv) for cv in any_rc["coverage"]]
                panels[f"{c} (error {e:.2f})" if _fin(e) else c] = {"series": ser, "xlabel": "coverage (most confident kept)"}
                bins[c] = {"series": {"entropy": [(x["score_mean"], x["err_mean"]) for x in L.get("binned_entropy", [])]},
                           "xlabel": "ensemble entropy (nats)"}
                for k, v in rc.items():
                    for cv, r in zip(v["coverage"], v["risk"]):
                        rows.append({"condition": c, "score": k, "coverage": cv, "risk": r, "aurc": v.get("aurc"),
                                     "eaurc": v.get("eaurc"), "auroc_misclass": L.get("auroc_misclass", {}).get(k)})
                if "oracle" in ser:
                    rows += [{"condition": c, "score": "oracle", "coverage": cv, "risk": r} for cv, r in ser["oracle"]]
                am = L.get("auroc_misclass", {})
                auroc["classifier"][0].update({(f"{name} · {c}", k): am.get(k) for k in UNC_CLF_SCORES})
                auroc["classifier"][1].append(f"{name} · {c}")
                auroc["classifier"][2].append({"file": name, "condition": c, "n_px": L.get("n_px"), "error_rate": e,
                                               "error_rate_single": L.get("error_rate_single"),
                                               **{f"auroc_{k}": am.get(k) for k in UNC_CLF_SCORES},
                                               **{f"eaurc_{k}": rc.get(k, {}).get("eaurc") for k in UNC_CLF_SCORES},
                                               "mIoU_ensemble": L.get("mIoU_ensemble"), "mIoU_single": L.get("mIoU_single")})
            styles = {"single_entropy": {"ls": "--"}, "single_one_minus_maxp": {"ls": "--", "marker": "s"},
                      "oracle": {"ls": ":", "marker": ""}}
            fig = line_panels(panels, ctx, f"Classifier seed ensemble {name}: risk-coverage ({d.get('split')})",
                              "error rate among kept px", labels={**UNC_CLF_SCORES, "oracle": "oracle (errors last)"},
                              styles=styles, colors={"oracle": t["reference"]}, ncols=3, panel_size=(3.2, 2.7))
            ctx.save(fig, f"uncertainty_{name}_risk_coverage", rows, "Keep the most confident fraction of pixels by "
                     "each score; risk = disagreement with Dynamic World among those kept (weak labels). Dashed = one "
                     "model instead of the ensemble; dotted grey = the oracle that drops every error first. "
                     "Conditions: clean scenes (all labelled px) and the hidden px of each cloud level (no fill).", [p])
            fig = line_panels(bins, ctx, f"Classifier seed ensemble {name}: error rate by entropy bin",
                              "error rate", labels=UNC_CLF_SCORES, ncols=3, panel_size=(3.2, 2.6), ylim=(0, 1))
            ctx.save(fig, f"uncertainty_{name}_binned", [{"condition": c, "bin": j + 1, **x} for c, L in levels.items()
                                                         for j, x in enumerate(L.get("binned_entropy", []))],
                     "Pixels binned by ensemble predictive entropy (10 equal-count bins): mean entropy vs error rate.", [p])
        else:
            ctx.notes.append(f"{os.path.basename(p)}: unknown uncertainty kind {kind!r}, skipped")
            continue
        recs = S.analyze_uncertainty(d, n_boot=ctx.n_boot, seed=ctx.seed)
        ctx.table(f"uncertainty_{name}_ensemble_vs_single", [_contrast_csv(r, level=r["level"]) for r in recs],
                  "Does the seed ensemble beat one member? classifier: ensemble vs member-0 mIoU; fusion: PSNR of the "
                  "ensemble mean vs the mean member PSNR. Paired by scene, AOI-cluster bootstrap, Holm.", [p])
    for kind, (vals, rows_, csv_rows) in auroc.items():
        if not rows_:
            continue
        cols = list(UNC_FUSION_SCORES if kind == "fusion" else UNC_CLF_SCORES)
        what = "10% largest errors" if kind == "fusion" else "misclassified px"
        fig = value_heatmap(rows_, cols, vals, ctx, f"AUROC of each uncertainty score for flagging {what} ({kind})",
                            vmin=0.5, vmax=1.0, cbar_label="AUROC (0.5 = chance)")
        ctx.save(fig, f"uncertainty_auroc_{kind}", csv_rows, f"AUROC for flagging {what}, every {kind} uncertainty file "
                 "and condition (pooled subsample). 0.5 = no better than chance. Classifier errors are disagreements "
                 "with Dynamic World.", [p for p, _ in loaded])


# ================================================================ Stage C: change detection
CHANGE_TYPES = ["urban_gain", "forest_loss", "water_change"]
CHANGE_MAX_MODELS = 8


def _model_short(mg: str) -> str:
    return mg.split(":", 1)[1] if mg.startswith("trained:") else mg.replace("head:", "head ")


def _chg_order(name: str):
    fg, mg = name.split(" | ", 1)
    return (0 if mg.startswith("trained") else 1 if mg.startswith("head") else 2, mg, _pipe_rank(fg), fg)


def fig_change_benchmark(paths: List[str], ctx: Ctx):
    thr = [p for p in paths if os.path.basename(p).startswith("change_thresholds_")]
    bench = [p for p in paths if p not in thr]
    loaded = load_guarded(bench, ctx)
    for p in thr:
        try:
            th = load(p)
        except (OSError, ValueError):
            continue
        n = stem_of(p, "change_thresholds_")
        if th.get("split") != "select":
            ctx.notes.append(f"{os.path.basename(p)}: thresholds fit on {th.get('split')!r}, not the selection slice")
        warn = set(th.get("warning_models_trained_on_slice", []))
        ctx.table(f"change_thresholds_{n}", [{"raw_key": k, "type": t_, "bin": f.get("bin"), "tau": f.get("tau"),
                                              "f1_in_sample": f.get("f1"), "precision": f.get("precision"),
                                              "recall": f.get("recall"), "ap": f.get("ap"), "n_pos": f.get("n_pos"),
                                              "model_trained_on_slice": any(w in k for w in warn), "fit_split": th.get("split")}
                                             for k, by_t in sorted(th.get("keys", {}).items()) for t_, f in by_t.items()],
                  "Calibrated change thresholds: per raw key and change type, the score threshold maximising pooled F1 "
                  "on the selection slice (in-sample F1 and average precision there).", [p])
    if not loaded and not thr:
        raise Skip("no change-benchmark files")
    for p, d in loaded:
        _change_bench_figures(p, d, ctx)


def _change_bench_figures(p: str, d: Dict, ctx: Ctx):
    from matplotlib.lines import Line2D

    plt = charts._plt()
    raw, agg = d["raw"], d["aggregate"]
    split = raw.get("split", "val")
    n = stem_of(p, "change_benchmark_", "_val")
    pre = f"change_benchmark_{n}"
    blk = S.change_default_block(d)
    if blk is None:
        ctx.notes.append(f"{os.path.basename(p)}: no aggregate blocks")
        return
    lv, sc, kind = blk.split("|")
    B = agg["blocks"][blk]
    names = sorted(B["rows"], key=_chg_order)
    models = list(dict.fromkeys(nm.split(" | ", 1)[1] for nm in names))
    keep = cap(models, ctx, f"{pre}: models", CHANGE_MAX_MODELS)
    shown = [nm for nm in names if nm.split(" | ", 1)[1] in keep]
    types = [t_ for t_ in CHANGE_TYPES if any(t_ in (B["rows"][nm].get("argmax", {}).get("hidden") or {}) for nm in names)]
    fills = [nm.split(" | ", 1)[0] for nm in shown]
    labels_ = [f"{_model_short(nm.split(' | ', 1)[1])} · {pipe_short(nm.split(' | ', 1)[0])}" for nm in shown]
    groups = [nm.split(" | ", 1)[1] for nm in shown]
    modes = [m for m in ("argmax", "calibrated") if any(m in B["rows"][nm] for nm in names)]
    where = f"{split}, {lv}, clouds on {sc}, {B.get('n_pairs')} date pairs / {B.get('n_aois')} AOIs"
    ent = lambda nm, mode, region, t_: ((B["rows"][nm].get(mode) or {}).get(region) or {}).get(t_)  # noqa: E731
    mode_handles = [Line2D([0], [0], ls="none", marker="o", color=charts.THEMES[ctx.theme]["ink2"], label="argmax change"),
                    Line2D([0], [0], ls="none", marker="o", mfc="none", color=charts.THEMES[ctx.theme]["ink2"],
                           label="calibrated thresholds")] if "calibrated" in modes else []

    def marks(region, get):
        return [{"vals": [get(ent(nm, m, region, t_)) for nm in shown], "hollow": m == "calibrated"} for m in modes]

    # F1 with AOI-cluster CI (hidden px; true = both dates clear, the upper bound)
    rows = []
    for nm in names:
        for m in modes:
            for t_ in types:
                e = ent(nm, m, "hidden", t_)
                if e:
                    rows.append({"row": nm, "fill": nm.split(" | ")[0], "model": nm.split(" | ")[1], "mode": m, "region": "hidden",
                                 "type": t_, "f1_mean_members": e.get("f1"), "f1_std_members": e.get("f1_std"),
                                 "pooled_f1": e.get("pooled_f1"), "aoi_ci_lo": (e.get("aoi_ci") or [None, None])[0],
                                 "aoi_ci_hi": (e.get("aoi_ci") or [None, None])[1], "precision": e.get("precision"),
                                 "recall": e.get("recall"), "area_ratio": e.get("area_ratio"), "n_members": e.get("n_members")})
    panels = {t_: {"marks": [{"vals": [(e.get("pooled_f1"), *(e.get("aoi_ci") or [None, None])) if (e := ent(nm, m, "hidden", t_)) else None
                                       for nm in shown], "hollow": m == "calibrated"} for m in modes], "xlim": (0, 1)}
              for t_ in types}
    fig = forest_panels(labels_, fills, panels, ctx, f"Change detection F1 vs Dynamic World change, hidden px ({where})",
                        "F1 (AOI-cluster 95% CI)", groups=groups, extra_handles=mode_handles)
    ctx.save(fig, f"{pre}_f1", rows, "F1 of each pipeline's change map against Dynamic World change (weak labels), on "
             "pixels hidden on either date, per change type. Dot = F1 of the pooled counts (seed members pooled); line "
             "= AOI-cluster bootstrap 95% CI; hollow = the selection-slice calibrated thresholds. 'true' = both dates "
             "clear (upper bound).", [p])
    # precision / recall
    pr = {}
    for t_ in types:
        for metric in ("precision", "recall"):
            pr[f"{t_}: {metric}"] = {"marks": marks("hidden", lambda e, k=metric: (e.get(k),) if e else None), "xlim": (0, 1)}
    fig = forest_panels(labels_, fills, pr, ctx, f"Change detection precision / recall, hidden px ({where})", "",
                        groups=groups, extra_handles=mode_handles, panel_w=1.7)
    ctx.save(fig, f"{pre}_precision_recall", rows, "Precision and recall of the change maps (mean over seed "
             "members). Filled = argmax change, hollow = calibrated thresholds.", [p])
    ar = {t_: {"marks": marks("hidden", lambda e: (e.get("area_ratio"),) if e else None), "log_x": True,
               "ref": 1.0, "xlabel": "predicted / DW change area (log)"} for t_ in types}
    fig = forest_panels(labels_, fills, ar, ctx, f"Change area ratio, hidden px ({where}); 1 = same area as DW",
                        groups=groups, extra_handles=mode_handles)
    ctx.save(fig, f"{pre}_area_ratio", rows, "Predicted change area / Dynamic World change area (> 1 = spurious change, "
             "e.g. two independently filled dates; < 1 = under-detection).", [p])
    # verdicts on the stored contrasts
    recs = S.analyze_change_benchmark(d, blk)
    if recs:
        rws = list(dict.fromkeys(r["name"] for r in recs))
        cells = {(r["name"], r["type"]): (r["mean_diff"], r["verdict"]) for r in recs}
        with charts._style(ctx.theme) as t:
            fig, ax = plt.subplots(figsize=(1.25 * len(types) + 4.6, 0.42 * len(rws) + 1.9))
            verdict_matrix(ax, rws, types, cells, t)
            ax.set_title(f"F1 contrasts A - B ({where});\npipeline contrasts on hidden px, calibrated-vs-argmax on the "
                         f"whole region; Holm over all {len(recs)}", loc="left", fontsize=8.5)
            fig.tight_layout()
        ctx.save(fig, f"{pre}_verdicts", [_contrast_csv(r, block=blk, type=r["type"], region=r["region"]) for r in recs],
                 "Paired F1 contrasts written by evaluation/change_benchmark.py (pair- and AOI-cluster bootstrap of "
                 "pooled counts), verdicts applied by evaluation/stats.analyze_change_benchmark (Holm over the "
                 f"records shown, PROPOSED minimum meaningful F1 difference {S.CHANGE_F1_MID}).", [p])
    # average precision (threshold-free), whole region
    ap = agg.get("ap", {})
    if ap:
        rws = sorted(ap, key=_chg_order)
        fig = value_heatmap(rws, types, {(r, t_): ap[r].get(t_) for r in rws for t_ in types}, ctx,
                            f"Average precision of the change score, whole region ({n}, {split})", cbar_label="AP")
        ctx.save(fig, f"{pre}_ap", [{"row": r, **ap[r]} for r in rws], "Threshold-free average precision of each "
                 "row's change score (mean over seed members; pooled over levels and scenarios).", [p])
    tab = []
    for bk, Bx in agg["blocks"].items():
        lv2, sc2, kind2 = bk.split("|")
        for nm, R in Bx["rows"].items():
            for m, by_reg in R.items():
                for reg, by_t in by_reg.items():
                    for t_, e in by_t.items():
                        if e:
                            tab.append({"level": lv2, "scenario": sc2, "pairs": kind2, "row": nm, "mode": m, "region": reg,
                                        "type": t_, "f1": e.get("f1"), "f1_std": e.get("f1_std"), "pooled_f1": e.get("pooled_f1"),
                                        "aoi_ci_lo": (e.get("aoi_ci") or [None, None])[0],
                                        "aoi_ci_hi": (e.get("aoi_ci") or [None, None])[1], "precision": e.get("precision"),
                                        "recall": e.get("recall"), "area_ratio": e.get("area_ratio"),
                                        "n_members": e.get("n_members"), "dw_change_px": Bx["dw_change_px"][reg][t_]})
    ctx.table(f"{pre}_table", tab, "Every block (level x cloud scenario x pair kind), row, mode, region and change type "
              "of the change benchmark.", [p])


def _story_aois(d: Dict) -> List[str]:
    return list(d.get("stories", {})) + [s.get("aoi") for s in d.get("skipped", []) if "model" in s]


def fig_change_stories(paths: List[str], ctx: Ctx):
    from matplotlib.lines import Line2D

    loaded = load_guarded(paths, ctx, check=lambda d, p: guard_aois(list(d.get("stories", {})), p, ctx))
    if not loaded:
        raise Skip("no change-story files")
    for p, d in loaded:
        n = stem_of(p, "change_stories_")
        stories = d.get("stories", {})
        if not stories:
            ctx.notes.append(f"{os.path.basename(p)}: no scored stories")
            continue
        rows, tl_panels = [], {}
        allrows = []  # (label, key, group) union over stories, region 'all'
        per_story = {}
        for aoi, Sx in stories.items():
            per_story[aoi] = {}
            for r in Sx["rows"]:
                clouds = "clear" if r["pipeline"] == "true" else f"{r['level']}/{r['scenario']}"
                lbl = f"{_model_short(r['model'])} · {pipe_short(r['pipeline'])} · {clouds}"
                if lbl not in [a[0] for a in allrows]:
                    allrows.append((lbl, r["pipeline"], r["model"]))
                per_story[aoi][lbl] = r
                for rn, g in r["regions"].items():
                    am, so, ca = g.get("argmax", {}), g.get("soft") or {}, g.get("calibrated") or {}
                    rows.append({"story": aoi, "class": Sx["class"], "expected_sign": Sx["expected_sign"], "split": Sx["split"],
                                 "t1": Sx["t1"], "t2": Sx["t2"], "model": r["model"], "pipeline": r["pipeline"],
                                 "level": r["level"], "scenario": r["scenario"], "held_out": r.get("held_out"), "region": rn,
                                 "n_px": g.get("n_px"), "dw_net": g["dw"]["net"], "argmax_net": am.get("net"),
                                 "argmax_ratio": am.get("ratio"), "argmax_sign_agrees": am.get("sign_agrees"),
                                 "soft_net": so.get("net"), "soft_ratio": so.get("ratio"), "soft_sign_agrees": so.get("sign_agrees"),
                                 "dw_gross": g["dw"]["gross"], "argmax_gross": am.get("gross"),
                                 "argmax_gross_ratio": am.get("gross_ratio"), "calibrated_gross": ca.get("gross"),
                                 "calibrated_gross_ratio": ca.get("gross_ratio"),
                                 "dw_change_goes_to": "; ".join(f"{k} {v:.0%}" for k, v in g.get("dw_change_goes_to", [])),
                                 "fusion_trained_on_aoi": r.get("fusion_trained_on_aoi"),
                                 "story_check_clf_delta": (r.get("story_check_convention") or {}).get("clf_delta"),
                                 "story_check_dw_delta": (r.get("story_check_convention") or {}).get("dw_delta")})
                if r.get("timeline") and len(tl_panels) < MAX_PANELS // 2:
                    tl = r["timeline"]
                    xs = list(range(len(tl)))
                    tl_panels[f"{aoi}: {_model_short(r['model'])} ({Sx['class']})"] = {
                        "series": {"dw": [(x, e["aoi_dw_labelled"]) for x, e in zip(xs, tl)],
                                   "clf": [(x, e["aoi_clf_same_px"]) for x, e in zip(xs, tl)],
                                   "dw_x": [(x, e["X_dw"]) for x, e in zip(xs, tl)],
                                   "clf_x": [(x, e["X_clf_same_px"]) for x, e in zip(xs, tl)]},
                        "xticks": xs, "xticklabels": [e["date"][:7] for e in tl], "rot": 30}
        allrows.sort(key=lambda a: (0 if a[2].startswith("trained") else 1 if a[2].startswith("head") else 2, a[2],
                                    _pipe_rank(a[1]), a[1], a[0]))
        labels_ = [a[0] for a in allrows]
        keys = [a[1] for a in allrows]
        groups = [a[2] for a in allrows]
        net, gross = {}, {}
        for aoi, Sx in stories.items():
            g0 = next((r["regions"]["all"] for r in Sx["rows"] if "all" in r["regions"]), None)
            dwv = g0["dw"]["net"] if g0 else None
            sign = "+" if Sx["expected_sign"] > 0 else "-"
            title = f"{aoi} ({Sx['split']} AOI)\n{Sx['class']} {sign}, DW Δ {dwv:+.3f}" if _fin(dwv) else aoi

            def pick(lbl, f, aoi=aoi):
                r = per_story[aoi].get(lbl)
                return f(r["regions"]["all"]) if r and "all" in r["regions"] else None
            net[title] = {"marks": [{"vals": [pick(l_, lambda g: (g.get("argmax", {}).get("net"),)) for l_ in labels_]},
                                    {"vals": [pick(l_, lambda g: ((g.get("soft") or {}).get("net"),)) for l_ in labels_],
                                     "hollow": True, "marker": "D"}],
                          "refs": [(dwv, "DW"), (0.0, None)], "xlabel": f"Δ {Sx['class']} fraction (t2 - t1)"}
            gross[f"{aoi}\n{Sx['type']}"] = {
                "marks": [{"vals": [pick(l_, lambda g: (g.get("argmax", {}).get("gross_ratio"),)) for l_ in labels_]},
                          {"vals": [pick(l_, lambda g: ((g.get("calibrated") or {}).get("gross_ratio"),)) for l_ in labels_],
                           "hollow": True}],
                "log_x": True, "ref": 1.0, "xlabel": "classifier / DW change area (log)"}
        ink2 = charts.THEMES[ctx.theme]["ink2"]
        extra = [Line2D([0], [0], ls="none", marker="o", color=ink2, label="argmax Δ"),
                 Line2D([0], [0], ls="none", marker="D", mfc="none", color=ink2, label="soft Δ (mean probability)"),
                 Line2D([0], [0], color=charts.THEMES[ctx.theme]["reference"], ls="--", label="Dynamic World Δ")]
        fig = forest_panels(labels_, keys, net, ctx, f"Known-story check {n}: net change of the story class, held-out AOIs only",
                            groups=groups, extra_handles=extra, panel_w=2.6, label_w=3.2)
        ctx.save(fig, f"change_stories_{n}", rows, "Known-story table: on pixels valid and DW-labelled at both dates, "
                 "the change of the story class's fraction (t2 - t1) by each eligible model and pipeline (true optical, "
                 "or under synthetic clouds on one / both dates) against Dynamic World's (dashed). Only AOIs held out "
                 "from that checkpoint are scored; DW is a model, so this is agreement, not accuracy. The CSV also "
                 "has the outside-train-footprint region, gross change areas and story_check's own convention. A blank row "
                 "in a panel = that checkpoint saw the AOI in training, so it is not scored there.", [p])
        extra2 = [Line2D([0], [0], ls="none", marker="o", color=ink2, label="argmax change area"),
                  Line2D([0], [0], ls="none", marker="o", mfc="none", color=ink2, label="calibrated thresholds")]
        fig = forest_panels(labels_, keys, gross, ctx, f"Known-story check {n}: gross change area of the story's change type",
                            groups=groups, extra_handles=extra2, panel_w=2.6, label_w=3.2)
        ctx.save(fig, f"change_stories_{n}_gross", rows, "Area flagged as the story's change type (urban_gain / "
                 "forest_loss) divided by Dynamic World's, on the same pixels (1 = same area).", [p])
        if tl_panels:
            t = charts.THEMES[ctx.theme]
            fig = line_panels(tl_panels, ctx, f"Known-story check {n}: story-class share per date (true optical)",
                              "story-class share", labels={"dw": "DW, its labelled px", "clf": "classifier, same px",
                                                           "dw_x": "DW, px labelled only at the last date",
                                                           "clf_x": "classifier, those px"},
                              styles={"dw_x": {"ls": "--"}, "clf_x": {"ls": "--"}},
                              colors={"dw": t["reference"], "dw_x": t["reference"], "clf": charts.SLOTS[ctx.theme][0],
                                      "clf_x": charts.SLOTS[ctx.theme][0]}, ncols=3, panel_size=(3.2, 2.5), ylim=(0, 1))
            ctx.save(fig, f"change_stories_{n}_timeline", [{"panel": k, "series": s, "date_index": x, "share": v}
                                                          for k, P in tl_panels.items() for s, pts in P["series"].items()
                                                          for x, v in pts],
                     "Per date, the story class's share by Dynamic World on its labelled pixels and by the classifier on "
                     "the same pixels; dashed = pixels DW labels at the last date but not the first (where a DW "
                     "coverage gap can fake or hide a change).", [p])
        for s in d.get("skipped", []):
            ctx.notes.append(f"change_stories_{n}: not scored {s.get('aoi')} {s.get('model', '')}: {s.get('reason')}")


# ================================================================ registry + runner
@dataclass
class Source:
    name: str
    patterns: Sequence[str]
    func: Callable
    exclude: Sequence[str] = ()


SOURCES = [
    Source("fusion_eval", ["eval_*_val.json"], fig_fusion_eval),
    Source("landcover_benchmark", ["landcover_benchmark_*_val.json"], fig_benchmark),
    Source("classifier_benchmark", ["classifier_benchmark_*_val.json"], fig_classifier_benchmark),
    Source("bare_land", ["bare_land_*_val.json"], fig_bare_land),
    Source("story", ["story_*.json"], fig_story),
    Source("change_benchmark", ["change_benchmark_*.json", "change_thresholds_*.json"], fig_change_benchmark,
           exclude=["change_benchmark_*_select.json"]),
    Source("change_stories", ["change_stories_*.json"], fig_change_stories),
    Source("training", ["*.json"], fig_training,
           exclude=["eval_*", "landcover_benchmark_*", "classifier_benchmark_*", "bare_land_*", "story_*", "change_*"]),
    Source("stageA", ["stageA/*.json"], fig_stage_a),
    Source("stageD_loro", ["stageD/loro_*.json"], fig_loro),
    Source("stageD_stress", ["stageD/stress_*.json"], fig_stress),
    Source("stageD_uncertainty", ["stageD/uncertainty_*.json"], fig_uncertainty),
    Source("loro_gap", ["postP5/loro_gap_*.json"], fig_loro_gap, exclude=["*_without_*"]),
    Source("loro_seed_check", ["postP5/loro_seed_check*.json"], fig_loro_seed_check),
    Source("lolo_gap", ["postP5/lolo_gap*.json"], fig_lolo_gap),
]


# Sources that a test run never produces (training logs, Stage A search, LORO, held-out stories). With --split test
# they find nothing, so the catch-all "training" pattern (*.json) cannot pick up Phase 5 or stats files.
VAL_ONLY_SOURCES = ("training", "stageA", "stageD_loro", "story", "change_stories", "loro_gap", "loro_seed_check", "lolo_gap")


def patterns_for(src: Source, split: str = "val") -> List[str]:
    """Glob patterns for one split. val: as listed in SOURCES. test (Phase 5, results/): every "_val.json" becomes
    "_test.json", stress files are also found at the top level (Phase 5 writes them to results/, not stageD/), and
    VAL_ONLY_SOURCES find nothing. Test files are still refused unless --allow-test is given."""
    if split == "val":
        return list(src.patterns)
    if src.name in VAL_ONLY_SOURCES:
        return []
    pats = [p.replace("_val.json", f"_{split}.json") for p in src.patterns]
    if src.name == "stageD_stress":
        pats.append(f"stress_*_{split}.json")
    return pats


def discover(src: Source, logs: str, split: str = "val") -> List[str]:
    import fnmatch

    out = []
    for pat in patterns_for(src, split):
        for p in sorted(glob.glob(os.path.join(logs, pat))):
            b = os.path.basename(p)
            if not any(fnmatch.fnmatch(b, ex) for ex in src.exclude):
                out.append(p)
    return out


def run(logs: str, out: str, only: Optional[Sequence[str]] = None, n_boot: int = 2000, seed: int = 0,
        formats: Sequence[str] = ("png",), allow_test: bool = False, split: str = "val") -> Dict:
    ctx = Ctx(logs, out, n_boot, seed, formats, allow_test, split=split)
    created = datetime.datetime.now().isoformat(timespec="seconds")
    report = {"created": created, "logs": os.path.relpath(logs, ROOT),
              "split": split, "n_boot": n_boot, "seed": seed, "sources": {}}
    for src in SOURCES:
        if only and src.name not in only:
            continue
        paths = discover(src, logs, split)
        entry = {"inputs": [os.path.relpath(p, ROOT).replace(os.sep, "/") for p in paths],
                 "created": created, "n_boot": n_boot, "seed": seed}
        before, notes_before = len(ctx.written), len(ctx.notes)
        if not paths:
            entry["status"] = "skipped: no input files"
        else:
            try:
                src.func(paths, ctx)
                entry["status"] = "ok"
            except Skip as exc:
                entry["status"] = f"skipped: {exc}"
            except Exception as exc:  # one broken source must not stop the others
                entry["status"] = f"error: {type(exc).__name__}: {exc}"
                entry["traceback"] = traceback.format_exc(limit=4)
        entry["figures"] = [w["name"] for w in ctx.written[before:]]
        entry["notes"] = ctx.notes[notes_before:]
        report["sources"][src.name] = entry
    report["figures"] = ctx.written
    report["notes"] = ctx.notes
    if only:
        report = merge_manifest(report, os.path.join(out, "manifest.json"))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1)
    write_index(report, out)
    return report


def merge_manifest(report: Dict, path: str) -> Dict:
    """A partial run (--only) must not drop the other sources from figures/manifest.json and README.md: keep the
    previous manifest's entries, figures and notes for every source this run did not redraw. A previous manifest of
    another split or logs folder is not merged (this run's sources are then all it lists)."""
    try:
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        return report
    if old.get("split", "val") != report["split"] or old.get("logs") != report["logs"]:
        return report
    old_figs = {w["name"]: w for w in old.get("figures", [])}
    legacy = not all("notes" in e for e in old.get("sources", {}).values())
    sources, figures, notes, kept = {}, [], [], []
    for src in SOURCES:
        if src.name in report["sources"]:
            e = report["sources"][src.name]
            figures += [w for w in report["figures"] if w["name"] in e["figures"]]
        elif src.name in old.get("sources", {}):
            e = dict(old["sources"][src.name])
            e.setdefault("created", old.get("created"))
            e.setdefault("n_boot", old.get("n_boot"))
            e.setdefault("seed", old.get("seed"))
            figures += [old_figs[n] for n in e.get("figures", []) if n in old_figs]
            kept.append(src.name)
        else:
            continue
        sources[src.name] = e
        notes += e.get("notes", [])
    if legacy:  # a manifest written before notes were kept per source: its notes cannot be split by source
        notes = report["notes"] + [n for n in old.get("notes", []) if n not in report["notes"]]
    return dict(report, sources=sources, figures=figures, notes=notes,
                merged={"previous_created": old.get("created"), "kept_sources": kept,
                        "redrawn_sources": [n for n in sources if n not in kept]})


def write_index(report: Dict, out: str):
    lines = ["# Figures (generated by `make_figures.py` -- do not edit by hand)", "",
             f"Generated {report['created']} from `{report['logs']}/` (bootstrap n={report['n_boot']}, seed={report['seed']})"
             + (f"; only {', '.join(report['merged']['redrawn_sources'])} redrawn, the other sources kept from "
                f"{report['merged']['previous_created']}." if report.get("merged") else "."),
             "", ("**Test split (Phase 5):** figures from the one signed-off test run. Verdicts and CIs for the "
                  "pre-registered claims are in `docs/claims.md`, section P. "
                  if report.get("split") == "test" else
                  "**All numbers are provisional** until the main program's final runs land. ")
             + "Land-cover scores are "
             "agreement with Dynamic World weak labels, not ground truth; reconstruction scores use synthetic clouds "
             "on cloud-free scenes.", ""]
    for w in report["figures"]:
        img = next((f for f in w["files"] if f.endswith(".png")), None)
        lines.append(f"## {w['name']}")
        if w["caption"]:
            lines.append(w["caption"])
        if img:
            lines.append(f"![{w['name']}]({os.path.basename(img)})")
        lines.append("Files: " + ", ".join(f"`{os.path.basename(f)}`" for f in w["files"]))
        lines.append("")
    lines.append("## Sources")
    for name, e in report["sources"].items():
        lines.append(f"- **{name}**: {e['status']} ({len(e['inputs'])} input file(s))")
    if report["notes"]:
        lines += ["", "## Notes"] + [f"- {n}" for n in report["notes"]]
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--logs", default=os.path.join(ROOT, "logs"))
    ap.add_argument("--out", default=os.path.join(ROOT, "figures"))
    ap.add_argument("--only", nargs="*", choices=[s.name for s in SOURCES])
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--formats", default="png", help="comma list, e.g. png,pdf")
    ap.add_argument("--allow-test", action="store_true", help="Phase 5 only, after the user signs off")
    ap.add_argument("--split", choices=["val", "test"], default="val",
                    help="which result files to look for: *_val.json (default) or Phase 5's *_test.json")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    if a.list:
        for s in SOURCES:
            pats = patterns_for(s, a.split)
            print(f"{s.name:22s} {len(discover(s, a.logs, a.split)):3d} file(s)  {', '.join(pats) or '(none for this split)'}")
        return
    rep = run(a.logs, a.out, a.only, a.n_boot, a.seed, [f.strip() for f in a.formats.split(",") if f.strip()], a.allow_test,
              a.split)
    for name, e in rep["sources"].items():
        print(f"{name:22s} {e['status']}  -> {len(e['figures'])} figure(s)")
    for n in rep["notes"]:
        print("note:", n)
    print(f"wrote {len(rep['figures'])} figure(s) + manifest.json + README.md to {os.path.relpath(a.out, ROOT)}")


if __name__ == "__main__":
    main()
