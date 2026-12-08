"""Stage B classifier benchmark: every classifier family x every input pipeline, per cloud level.

    python -I -u evaluation/classifier_benchmark.py --name stageB \
        --clf semantics/weights/exp/c01_p2_saropt_s0.pt ... \
        --fusion fusion/weights/exp/p2_crcdnet_s0.pt ... --ref c01_p2_saropt

Scores are agreement with Dynamic World (weak labels, NOT ground truth), on the synthetic-cloud (hidden) pixels
and on the whole scene. Masks are identical to fusion/eval_fusion.py and landcover_benchmark.py (level_mask).

Pipelines (each classifier sees its own inputs; multi-date models also get their context channels):
    true            true optical (upper bound for the hidden region)
    nofill          cloudy optical + SAR + cloud mask (the cloud-aware classifier, no reconstruction)
    gaussian        Gaussian fill, then classify (filled pixels treated as observed)
    fusion:<stem>   fusion fill, then classify; fusion seed members are pooled into one row

Families: checkpoints differing only by _s<seed> form one family. Rows = (pipeline, family). mIoU is reported as
mean +/- std over members (seeds x fusion seeds); IoU CIs pool the members' confusion matrices per scene and
bootstrap scenes and whole AOIs (evaluation/stats.py). Contrasts (paired, hidden pixels):
    family vs --ref on the same pipeline     (mIoU family + a per-class family, Holm-corrected separately)
    (contrast names: "A vs B @ pipeline" or "P1 vs P2 @ family"; per-class ones end with " : <class>")
    pipeline vs pipeline for the same family (nofill/fusion vs gaussian, nofill vs fusion)
Verdicts follow the documented "real vs noise" rule in evaluation/stats.py.

Calibration: one temperature per checkpoint, fitted on the selection slice (train AOIs, never val) at the headline
level, pooling that checkpoint's pipelines (NLL on a pixel subsample); then applied on the evaluation split. Per row:
ECE (15 bins) and NLL before/after, and reliability-diagram bins (for make_figures.py).

The test split needs --phase5-confirmed (Phase 5 only) and writes to results/.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
import time
from collections import defaultdict

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion import train_fusion as TF  # noqa: E402
from utils.atomic_io import replace_with_retry  # noqa: E402
from fusion.eval_fusion import confusion, level_mask, load_eval_store, load_fusion_model, miou  # noqa: E402

DEFAULT_LEVELS = ["low_10", "headline_25", "medium_30", "high_60"]
CALIB_LEVEL = "headline_25"
MIN_AOIS = 3  # fewer AOIs -> every contrast is "insufficient"
N_BINS = 15
K = 5


def _load_stats():
    """evaluation/stats.py by path (skips evaluation/__init__, which imports the heavy legacy benchmark suite)."""
    spec = importlib.util.spec_from_file_location("crcd_stats", os.path.join(PROJECT_ROOT, "evaluation", "stats.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stem(path_or_name: str) -> str:
    return re.sub(r"_s\d+$", "", os.path.splitext(os.path.basename(path_or_name))[0])


def name_of(path: str) -> str:
    return os.path.splitext(os.path.basename(path))[0]


# ---------------------------------------------------------------- models
def load_classifier(path: str, device: str = "cpu"):
    import torch

    from semantics.train_classifier import build_model

    ck = torch.load(path, map_location=device)
    cfg = ck["config"]
    model = build_model(cfg["base"], cfg.get("in_ch", 7)).to(device)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return {"model": model, "norm": ck["norm"], "cfg": cfg, "use_sar": cfg.get("use_sar", True), "path": path}


def load_store_for(split, data_dir, phase5_confirmed=False):
    if split == "test":
        if not phase5_confirmed:
            raise SystemExit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
        return TF.load_store(data_dir, TF.load_splits()["test"])
    return load_eval_store(split, data_dir)


def labels_for(key, valid, data_dir):
    from semantics.dw_labels import load_dw_labels

    lab = load_dw_labels(key[0], key[1], data_dir, valid=valid)
    return lab[0] if lab is not None else np.full(valid.shape, 255, np.uint8)


def scene_fills(fusions, s1, s2, valid, hide):
    """{pipeline: s2 with hidden pixels replaced} for gaussian + every fusion member (benchmark convention)."""
    hm = hide & valid
    vis = ~hide & valid
    out = {"gaussian": np.clip(TF._gaussian_fill(s2, vis), 0, TF.S2_SCALE)}
    for name, (model, ck) in fusions.items():
        out[f"fusion:{name}"] = np.clip(TF._predict_scene(model, ck["norm"], s1, s2, valid, hide, "cpu"), 0, TF.S2_SCALE)
    return {k: np.where(hm[..., None], f, s2).astype(np.float32) for k, f in out.items()}


def pipeline_logits(c, ctx, key, s1, s2, valid, hide, fills):
    """{pipeline: (H, W, 5) logits} for one classifier on one scene."""
    from semantics.train_classifier import predict_logits

    ex = ctx[key] if ctx is not None else None
    L = lambda s2x, vis=None: predict_logits(c["model"], c["norm"], s1, s2x, valid, vis_opt=vis,  # noqa: E731
                                              zero_sar=not c["use_sar"], extra=ex)
    out = {"true": L(s2), "nofill": L(s2, ~hide)}
    for p, s2x in fills.items():
        out[p] = L(s2x)
    return out


# ---------------------------------------------------------------- calibration
def log_softmax(z, t=1.0):
    z = z / t
    z = z - z.max(-1, keepdims=True)
    return z - np.log(np.exp(z).sum(-1, keepdims=True))


def nll(z, y, t=1.0):
    return float(-log_softmax(z, t)[np.arange(len(y)), y].mean())


def fit_temperature(z, y, lo=0.2, hi=8.0, n=240):
    """Temperature minimising NLL on (N, K) logits / (N,) labels: log-spaced grid, then a local refinement."""
    z, y = np.asarray(z, np.float64), np.asarray(y, np.int64)
    if len(y) == 0:
        return 1.0
    grid = np.exp(np.linspace(np.log(lo), np.log(hi), n))
    vals = np.array([nll(z, y, t) for t in grid])
    i = int(np.argmin(vals))
    fine = np.exp(np.linspace(np.log(grid[max(i - 1, 0)]), np.log(grid[min(i + 1, n - 1)]), 41))
    return float(fine[int(np.argmin([nll(z, y, t) for t in fine]))])


class Reliability:
    """Streaming reliability-diagram / ECE / NLL accumulator (equal-width confidence bins)."""

    def __init__(self, bins=N_BINS):
        self.count = np.zeros(bins)
        self.conf = np.zeros(bins)
        self.acc = np.zeros(bins)
        self.nll = 0.0
        self.n = 0
        self.bins = bins

    def add(self, z, y, t=1.0):
        if len(y) == 0:
            return
        lp = log_softmax(np.asarray(z, np.float64), t)
        p = np.exp(lp)
        conf, pred = p.max(-1), p.argmax(-1)
        b = np.clip((conf * self.bins).astype(int), 0, self.bins - 1)
        b = np.where(conf * self.bins == b, np.maximum(b - 1, 0), b)  # right-closed bins, as semantics.ece
        np.add.at(self.count, b, 1)
        np.add.at(self.conf, b, conf)
        np.add.at(self.acc, b, (pred == y).astype(float))
        self.nll += float(-lp[np.arange(len(y)), y].sum())
        self.n += len(y)

    def merge(self, other):
        self.count += other.count
        self.conf += other.conf
        self.acc += other.acc
        self.nll += other.nll
        self.n += other.n
        return self

    def ece(self):
        if self.n == 0:
            return float("nan")
        m = self.count > 0
        return float((np.abs(self.acc[m] - self.conf[m])).sum() / self.n)

    def to_dict(self):
        m = self.count > 0
        return {"ece": self.ece(), "nll": self.nll / self.n if self.n else float("nan"), "n": int(self.n),
                "bin_count": self.count.astype(int).tolist(),
                "bin_conf": np.where(m, self.conf / np.maximum(self.count, 1), np.nan).tolist(),
                "bin_acc": np.where(m, self.acc / np.maximum(self.count, 1), np.nan).tolist()}

    @classmethod
    def from_dict(cls, d):
        r = cls(len(d["bin_count"]))
        r.count = np.array(d["bin_count"], float)
        r.conf = np.nan_to_num(np.array(d["bin_conf"], float)) * r.count
        r.acc = np.nan_to_num(np.array(d["bin_acc"], float)) * r.count
        r.n = int(d["n"])
        r.nll = float(d["nll"]) * r.n if r.n else 0.0
        return r


def subsample(z, y, m, stride=3, cap=20000, seed=0):
    zz, yy = z[m], y[m]
    ok = yy != 255
    zz, yy = zz[ok][::stride], yy[ok][::stride].astype(np.int64)
    if len(yy) > cap:
        idx = np.random.default_rng(seed).choice(len(yy), cap, replace=False)
        zz, yy = zz[idx], yy[idx]
    return zz, yy


def temp_group(p: str) -> str:
    """Temperature group of a pipeline key: 'fusion:p2_crcdnet_s1' -> 'fusion' (every fusion fill shares one T)."""
    return p.split(":", 1)[0]


def temperature_for(temps: dict, cname: str, pipeline: str) -> float:
    """The temperature applied to (checkpoint, pipeline): the per-pipeline one when it was fitted, else the
    checkpoint's pooled one, else 1."""
    t = temps.get(cname, {})
    by = t.get("by_pipeline") or {}
    g = by.get(temp_group(pipeline))
    return g["T"] if g else t.get("T", 1.0)


def fit_temps(coll: dict) -> dict:
    """{key: (list of logit blocks, list of label blocks)} -> {key: {T, n_px, nll_T1, nll_T}}."""
    out = {}
    for key, (zs, ys) in coll.items():
        z = np.concatenate(zs) if zs else np.zeros((0, K))
        y = np.concatenate(ys) if ys else np.zeros(0, np.int64)
        T = fit_temperature(z, y)
        out[key] = {"T": T, "n_px": int(len(y)), "nll_T1": nll(z, y) if len(y) else float("nan"),
                    "nll_T": nll(z, y, T) if len(y) else float("nan")}
    return out


def calibrate(clfs, contexts, fusions, store, data_dir, level=CALIB_LEVEL, log=print, per_pipeline=False):
    """One temperature per checkpoint, fit on `store` (the selection slice) over all its pipelines. With
    per_pipeline=True each checkpoint also gets one temperature per pipeline group (true / nofill / gaussian /
    fusion) under 'by_pipeline'. Stage B showed the pooled T is dominated by the filled pipelines and over-softens
    clear-sky and no-fill predictions; the pipeline is always known at inference time, so this is legitimate."""
    coll = defaultdict(lambda: ([], []))
    coll_p = defaultdict(lambda: ([], []))
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        lab = labels_for(key, valid, data_dir)
        hide = level_mask(valid.shape, i, level)
        hm = hide & valid
        if hm.sum() < 100:
            continue
        fills = scene_fills(fusions, s1, s2, valid, hide)
        for cname, c in clfs.items():
            for p, z in pipeline_logits(c, contexts[cname], key, s1, s2, valid, hide, fills).items():
                zz, yy = subsample(z, lab, hm, seed=i)
                coll[cname][0].append(zz)
                coll[cname][1].append(yy)
                if per_pipeline:
                    coll_p[(cname, temp_group(p))][0].append(zz)
                    coll_p[(cname, temp_group(p))][1].append(yy)
        log(f"  calib {i + 1}/{len(store)} {key[0]} {key[1]}")
    temps = {cname: fit_temps({cname: coll[cname]})[cname] for cname in clfs}
    if per_pipeline:
        for (cname, g), v in fit_temps(dict(coll_p)).items():
            temps[cname].setdefault("by_pipeline", {})[g] = v
    return temps


# ---------------------------------------------------------------- main pass
def run(clf_paths, fusion_paths, split="val", levels=None, data_dir=None, calib_split="select",
        phase5_confirmed=False, max_scenes=0, log=print, temp_per_pipeline=False):
    from semantics.train_classifier import context_for

    data_dir = data_dir or os.path.join(PROJECT_ROOT, "data")
    levels = levels or DEFAULT_LEVELS
    clfs = {name_of(p): load_classifier(p) for p in clf_paths}
    fusions = {name_of(p): load_fusion_model(p) for p in fusion_paths}

    temps = {}
    if calib_split:
        cstore = load_eval_store(calib_split, data_dir)
        if max_scenes:
            cstore = dict(sorted(cstore.items())[:max_scenes])
        cctx = {n: context_for(cstore, c["norm"], c["cfg"]) for n, c in clfs.items()}
        temps = calibrate(clfs, cctx, fusions, cstore, data_dir, log=log, per_pipeline=temp_per_pipeline)
        log("temperatures: " + ", ".join(f"{n}={t['T']:.2f}" for n, t in temps.items()))

    store = load_store_for(split, data_dir, phase5_confirmed)
    if max_scenes:
        store = dict(sorted(store.items())[:max_scenes])
    ctx = {n: context_for(store, c["norm"], c["cfg"]) for n, c in clfs.items()}
    scenes = []
    rel = {lv: defaultdict(lambda: {"raw": Reliability(), "cal": Reliability()}) for lv in levels}
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        lab = labels_for(key, valid, data_dir)
        for lv in levels:
            hide = level_mask(valid.shape, i, lv)
            hm = hide & valid
            if hm.sum() < 100:
                continue
            fills = scene_fills(fusions, s1, s2, valid, hide)
            hid, whole = {}, {}
            for cname, c in clfs.items():
                for p, z in pipeline_logits(c, ctx[cname], key, s1, s2, valid, hide, fills).items():
                    t = temperature_for(temps, cname, p)
                    k = f"{p}|{cname}"
                    pred = z.argmax(-1)
                    hid[k] = confusion(pred, lab, hm).tolist()
                    whole[k] = confusion(pred, lab, valid).tolist()
                    idx = np.flatnonzero(hm & (lab != 255))[::2]  # every 2nd scored pixel is plenty for ECE
                    zf, yf = z.reshape(-1, K)[idx], lab.reshape(-1)[idx].astype(np.int64)
                    rel[lv][k]["raw"].add(zf, yf)
                    rel[lv][k]["cal"].add(zf, yf, t)
            scenes.append({"aoi": key[0], "date": key[1], "level": lv, "hidden": hid, "whole": whole})
        log(f"  {i + 1}/{len(store)} {key[0]} {key[1]}")
    rel_out = {lv: {k: {"raw": v["raw"].to_dict(), "cal": v["cal"].to_dict()} for k, v in d.items()} for lv, d in rel.items()}
    relp = lambda p: os.path.relpath(p, PROJECT_ROOT).replace("\\", "/")  # noqa: E731
    return {"split": split, "calib_split": calib_split, "levels": levels, "temp_per_pipeline": bool(temp_per_pipeline),
            "clf": [relp(p) for p in clf_paths], "fusion": [relp(p) for p in fusion_paths],
            "clf_config": {n: {k: c["cfg"].get(k) for k in ("use_sar", "temporal", "stack_dates", "loss", "class_weight",
                                                            "sampling", "init", "fill", "seed", "protocol")}
                           for n, c in clfs.items()},
            "temperature": temps, "reliability": rel_out, "scenes": scenes}


# ---------------------------------------------------------------- aggregation
def pipeline_group(p):
    return p if not p.startswith("fusion:") else "fusion:" + stem(p.split(":", 1)[1])


def rows_of(keys):
    """raw 'pipeline|clf' keys -> {(pipeline_group, family): [keys]}"""
    rows = defaultdict(list)
    for k in keys:
        p, c = k.split("|")
        rows[(pipeline_group(p), stem(c))].append(k)
    return dict(rows)


def pooled(sc, members, region="hidden"):
    """(n_scenes, K, K): per-scene confusion matrices summed over the row's members."""
    return np.array([np.sum([s[region][k] for k in members], 0) for s in sc], dtype=np.float64)


def _ci(boot, ci=0.95):
    b = boot[np.isfinite(boot)]
    if b.size == 0:
        return [float("nan"), float("nan")]
    return [float(np.percentile(b, 50 * (1 - ci))), float(np.percentile(b, 100 - 50 * (1 - ci)))]


def row_cis(P, groups, st, n_boot=4000, seed=0):
    """Point estimates + scene / AOI-cluster bootstrap CIs of mIoU and per-class IoU for one pooled row."""
    m0, iou0 = miou(P.sum(0))
    out = {"mIoU": float(m0), "iou": [None if not np.isfinite(x) else float(x) for x in iou0]}
    for lv, w in (("scene", st.scene_weights(len(P), n_boot, seed)), ("aoi", st.cluster_weights(groups, n_boot, seed))):
        rm, ri = st.miou_batch(np.tensordot(w, P, axes=(1, 0)))
        out[f"{lv}_ci"] = {"mIoU": _ci(rm), "iou": [_ci(ri[:, c]) for c in range(P.shape[-1])]}
    return out


def aggregate(res, ref=None, n_boot=4000):
    from semantics.land_cover_classifier import CLASS_NAMES

    st = _load_stats()
    out = {}
    for lv in res["levels"]:
        sc = [s for s in res["scenes"] if s["level"] == lv]
        if not sc:
            continue
        groups = [s["aoi"] for s in sc]
        rows = rows_of(sc[0]["hidden"].keys())
        fams = sorted({f for _, f in rows})
        pipes = sorted({p for p, _ in rows}, key=lambda p: (0 if p == "true" else 1 if p == "nofill" else 2 if p == "gaussian" else 3, p))
        refam = ref if ref in fams else (fams[0] if fams else None)
        L = {"rows": {}, "contrasts": [], "class_contrasts": [], "ref": refam}
        rel = res.get("reliability", {}).get(lv, {})
        for (p, f), members in sorted(rows.items()):
            r = {"pipeline": p, "family": f, "n_members": len(members)}
            for region in ("hidden", "whole"):
                per = [miou(np.sum([s[region][k] for s in sc], 0))[0] for k in members]
                r[region] = {"mIoU_mean": float(np.mean(per)),
                             "mIoU_std": float(np.std(per, ddof=1)) if len(per) > 1 else None}
            r["hidden"].update(row_cis(pooled(sc, members), groups, st, n_boot))
            if rel:
                raw = Reliability()
                cal = Reliability()
                eces_raw, eces_cal = [], []
                for k in members:
                    if k in rel:
                        a, b = Reliability.from_dict(rel[k]["raw"]), Reliability.from_dict(rel[k]["cal"])
                        eces_raw.append(a.ece())
                        eces_cal.append(b.ece())
                        raw.merge(a)
                        cal.merge(b)
                r["calibration"] = {"raw": raw.to_dict(), "cal": cal.to_dict(),
                                    "ece_raw_mean": float(np.mean(eces_raw)) if eces_raw else None,
                                    "ece_cal_mean": float(np.mean(eces_cal)) if eces_cal else None}
            L["rows"][f"{p} | {f}"] = r

        def add(name, ka, kb, family_list):
            if ka in rows and kb in rows:
                rec = st.compare_cm(pooled(sc, rows[ka]), pooled(sc, rows[kb]), groups, name, "mIoU", n_boot=n_boot)
                family_list.append(rec)

        for p in pipes:  # classifier family vs reference, same pipeline
            for f in fams:
                if f != refam:
                    add(f"{f} vs {refam} @ {p}", (p, f), (p, refam), L["contrasts"])
                    for ci_, cname in enumerate(CLASS_NAMES):
                        if (p, f) in rows and (p, refam) in rows:
                            rec = st.compare_cm(pooled(sc, rows[(p, f)]), pooled(sc, rows[(p, refam)]), groups,
                                                f"{f} vs {refam} @ {p} : {cname}", ci_, n_boot=n_boot)
                            L["class_contrasts"].append(rec)
        fus = [p for p in pipes if p.startswith("fusion:")]
        for f in fams:  # pipelines against each other, same classifier family
            add(f"nofill vs gaussian @ {f}", ("nofill", f), ("gaussian", f), L["contrasts"])
            for fp in fus:
                add(f"{fp} vs gaussian @ {f}", (fp, f), ("gaussian", f), L["contrasts"])
                add(f"nofill vs {fp} @ {f}", ("nofill", f), (fp, f), L["contrasts"])
        st.family_verdicts(L["contrasts"])
        st.family_verdicts(L["class_contrasts"])
        if len(set(groups)) < MIN_AOIS:  # a cluster bootstrap over 1-2 AOIs is degenerate: no claim either way
            for c in L["contrasts"] + L["class_contrasts"]:
                c["verdict"], c["verdict_reasons"] = "insufficient", [f"only {len(set(groups))} AOI(s) (< {MIN_AOIS})"]
        out[lv] = json.loads(json.dumps(L, default=_jsonable))
    return out


def _jsonable(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def _f(x, nd=3):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{nd}f}"


def to_markdown(agg, res):
    from semantics.land_cover_classifier import CLASS_NAMES

    lines = [f"# Classifier benchmark on {res['split']} (mIoU vs Dynamic World, weak labels, NOT ground truth)",
             f"classifiers: {', '.join(res['clf'])}", f"fusion: {', '.join(res['fusion'])}",
             f"temperatures fitted on: {res.get('calib_split') or '-'}",
             "Rows = pipeline | family. mIoU mean ± std over members; CIs pool members and bootstrap AOIs."]
    if res.get("temperature"):
        lines.append("\n| checkpoint | T | NLL T=1 | NLL T (fit split) | px |\n|---|---|---|---|---|")
        for n, t in res["temperature"].items():
            lines.append(f"| {n} | {t['T']:.2f} | {_f(t['nll_T1'])} | {_f(t['nll_T'])} | {t['n_px']} |")
        if any(t.get("by_pipeline") for t in res["temperature"].values()):
            groups = sorted({g for t in res["temperature"].values() for g in t.get("by_pipeline", {})})
            lines.append("\nPer-pipeline temperatures (these are the ones applied):\n\n| checkpoint | "
                         + " | ".join(f"T {g}" for g in groups) + " |\n|---|" + "---|" * len(groups))
            for n, t in res["temperature"].items():
                by = t.get("by_pipeline", {})
                lines.append(f"| {n} | " + " | ".join(f"{by[g]['T']:.2f}" if g in by else "-" for g in groups) + " |")
    for lv, L in agg.items():
        lines.append(f"\n## {lv} (hidden pixels; reference family: {L['ref']})")
        lines.append("| pipeline | family | mIoU (mean ± std, n) | AOI 95% CI | " + " | ".join(CLASS_NAMES)
                     + " | whole-scene mIoU | ECE raw → cal |")
        lines.append("|---|---|---|---|" + "---|" * len(CLASS_NAMES) + "---|---|")
        for name, r in L["rows"].items():
            h = r["hidden"]
            sd = f" ± {h['mIoU_std']:.3f}" if h.get("mIoU_std") is not None else ""
            ci = h["aoi_ci"]["mIoU"]
            cal = r.get("calibration")
            ece = f"{_f(cal['raw']['ece'])} → {_f(cal['cal']['ece'])}" if cal else "-"
            lines.append(f"| {r['pipeline']} | {r['family']} | {h['mIoU_mean']:.3f}{sd} (n={r['n_members']}) | "
                         f"[{_f(ci[0])}, {_f(ci[1])}] | " + " | ".join(_f(x, 2) for x in h["iou"])
                         + f" | {r['whole']['mIoU_mean']:.3f} | {ece} |")
        lines.append("\n| contrast (mIoU, hidden) | diff | scene 95% CI | AOI 95% CI | AOI p (Holm) | verdict |")
        lines.append("|---|---|---|---|---|---|")
        for c in L["contrasts"]:
            lines.append(f"| {c['name']} | {c['mean_diff']:+.4f} | [{c['scene']['ci'][0]:+.4f}, {c['scene']['ci'][1]:+.4f}] | "
                         f"[{c['aoi']['ci'][0]:+.4f}, {c['aoi']['ci'][1]:+.4f}] | {_f(c.get('p_aoi_adj'))} | {c['verdict']} |")
        real = [c for c in L["class_contrasts"] if c["verdict"] in ("real", "suggestive")]
        if real:
            lines.append("\nPer-class contrasts that are real or suggestive (Holm over the per-class family):")
            lines.append("| contrast | IoU diff | AOI 95% CI | AOI p (Holm) | verdict |\n|---|---|---|---|---|")
            for c in real:
                lines.append(f"| {c['name']} | {c['mean_diff']:+.4f} | [{c['aoi']['ci'][0]:+.4f}, {c['aoi']['ci'][1]:+.4f}] | "
                             f"{_f(c.get('p_aoi_adj'))} | {c['verdict']} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--clf", nargs="+", required=True)
    ap.add_argument("--fusion", nargs="*", default=[])
    ap.add_argument("--ref", default="c01_p2_saropt", help="reference classifier family for the contrasts")
    ap.add_argument("--split", default="val", choices=["val", "select", "test"])
    ap.add_argument("--calib-split", default="select", help="split the temperatures are fitted on ('' = none)")
    ap.add_argument("--phase5-confirmed", action="store_true")
    ap.add_argument("--levels", nargs="*", default=DEFAULT_LEVELS)
    ap.add_argument("--max-scenes", type=int, default=0, help="smoke tests only")
    ap.add_argument("--n-boot", type=int, default=4000)
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--temp-per-pipeline", action="store_true",
                    help="fit one temperature per (checkpoint, pipeline group) instead of one per checkpoint")
    a = ap.parse_args()
    if a.calib_split == a.split:
        sys.exit("temperatures must be fitted on a different split than the one scored")
    if a.calib_split == "test" or (a.split == "test" and not a.phase5_confirmed):
        sys.exit("test split is reserved for Phase 5")
    if a.threads:
        import torch

        torch.set_num_threads(a.threads)
    out_dir = a.out_dir or os.path.join(PROJECT_ROOT, "results" if a.split == "test" else "logs")
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    res = run(a.clf, a.fusion, a.split, a.levels, calib_split=a.calib_split, phase5_confirmed=a.phase5_confirmed,
              max_scenes=a.max_scenes, log=lambda s: print(s, flush=True), temp_per_pipeline=a.temp_per_pipeline)
    agg = aggregate(res, a.ref, a.n_boot)
    md = to_markdown(agg, res)
    base = os.path.join(out_dir, f"classifier_benchmark_{a.name}_{a.split}")
    with open(base + ".json.tmp", "w") as f:  # review finding 5: the done file appears complete or not at all
        json.dump({"raw": res, "aggregate": agg}, f, default=_jsonable)
    replace_with_retry(base + ".json.tmp", base + ".json")
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(md + "\n")
    print(md.encode("ascii", "replace").decode())
    print(f"\nsaved {base}.json/.md ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
