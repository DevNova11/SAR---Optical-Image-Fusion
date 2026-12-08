"""Stage D stress tests: fusion fills and land-cover pipelines under cloud cover, SAR noise, missing SAR and date shifts.

    python -I -u evaluation/stress_test.py --name p2crcdnet_c01 \
        --fusion-ckpt fusion/weights/exp/p2_crcdnet_s0.pt --clf-ckpt semantics/weights/exp/c01_p2_saropt_s0.pt
    -> logs/stageD/stress_<name>.json (+ .md); other splits: stress_<name>_<split>.json

Data: val (default) or the P2 select slice. --split test refuses unless --phase5-confirmed (Phase 5 only).
Either checkpoint may be omitted (fusion-only or classifier-only run; without a fusion model there is no fusion-fill
pipeline). Classifier configs with `temporal` or `stack_dates` get their context channels from
semantics.train_classifier.context_for, so multi-date models are stressed with the inputs they were trained on.

Conditions (one row per scene per condition; `level` = condition id so evaluation/stats.py can pair them):
    baseline              eval_fusion headline_25 mask (seed 1234+i), clean SAR
    cloud_{rect,blob}_P   P% hidden, P in 10..90. rect = train_fusion.random_hide_mask (union of rectangles,
                          seed 70000+1000j+i); blob = thresholded Gaussian-smoothed noise, exactly P% of the scene
                          (seed 80000+1000j+i). Clean SAR.
    sar_noise_S           headline mask; additive Gaussian noise of S dB (S in 0.5,1,2,3) on VV and VH at valid pixels
                          of the current date (seed 90000+1000j+i)
    sar_missing_current   current-date SAR missing (zeroed after normalisation = train mean; zero_sar)
    sar_missing_context   multi-date classifiers only: the OTHER dates' SAR missing (stacked dates: use_sar=False
                          blocks; temporal: VV/VH-std channels set to the train mean), current SAR present
    sar_missing_all       multi-date classifiers only: both
    sar_shift_rR          date mismatch: current SAR taken from the R-th nearest other date of the same AOI
                          (R = 1, 2, 3; scenes whose AOI has fewer other dates are skipped); valid = both dates valid
    ctx_far               stacked-date classifiers only: context = the K FARTHEST other dates instead of the K nearest
                          (mean |dt| of the context is recorded)
Pipelines (classifier, scored on hidden pixels vs Dynamic World; key names as in fusion/eval_fusion.py):
    true_optical (upper bound), cloud_masked_sar_fallback (= no fill: optical marked missing),
    gaussian_fill, model (= fusion fill). The fusion model and the classifier both see the stressed SAR.
Fusion: PSNR/SSIM/RMSE/SAM on hidden pixels for the model and the Gaussian fill (the Gaussian fill uses no SAR,
so SAR stresses move only the model). Context-only conditions (ctx_far, sar_missing_context) have no fusion rows.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import date
from typing import Dict, List, Optional

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def _common():
    import importlib.util

    if "_crcd_eval_stage_d_common" not in sys.modules:
        spec = importlib.util.spec_from_file_location("_crcd_eval_stage_d_common", os.path.join(HERE, "stage_d_common.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
    return sys.modules["_crcd_eval_stage_d_common"]


C = _common()

NODATA = -9999.0
CLOUD_FRACS = [0.1, 0.3, 0.5, 0.7, 0.9]
SAR_SIGMAS = [0.5, 1.0, 2.0, 3.0]
SHIFT_RANKS = [1, 2, 3]
AXES = ["cloud", "sar_noise", "sar_missing", "date_shift"]
PIPELINES = ["true_optical", "cloud_masked_sar_fallback", "gaussian_fill", "model"]
PIPE_LABEL = {"true_optical": "true", "cloud_masked_sar_fallback": "no fill", "gaussian_fill": "Gauss fill",
              "model": "fusion fill"}
SEED_RECT, SEED_BLOB, SEED_NOISE = 70_000, 80_000, 90_000


# ---------------------------------------------------------------- transforms (pure numpy, unit-tested)
def rect_mask(shape, frac: float, seed: int) -> np.ndarray:
    """Union of random rectangles covering >= frac of the scene (fusion.train_fusion.random_hide_mask)."""
    from fusion.train_fusion import random_hide_mask

    return random_hide_mask(shape[0], shape[1], np.random.default_rng(seed), frac, frac)


def blob_mask(shape, frac: float, seed: int, scale: float = 12.0) -> np.ndarray:
    """Cloud-like blobs: Gaussian-smoothed white noise, the top `frac` of pixels hidden (exact count)."""
    from scipy.ndimage import gaussian_filter

    h, w = shape
    rng = np.random.default_rng(seed)
    sm = gaussian_filter(rng.standard_normal((h, w)), sigma=max(2.0, min(h, w) / scale), mode="reflect")
    k = int(round(frac * h * w))
    hide = np.zeros(h * w, bool)
    if k > 0:
        hide[np.argsort(-sm.ravel(), kind="stable")[:k]] = True
    return hide.reshape(h, w)


def s1_valid(s1: np.ndarray) -> np.ndarray:
    return (s1 != NODATA).all(-1) & np.isfinite(s1).all(-1)


def add_sar_noise(s1: np.ndarray, sigma: float, seed: int) -> np.ndarray:
    """Additive Gaussian noise in dB on VV and VH at valid pixels; NODATA / non-finite pixels untouched."""
    out = s1.astype(np.float32).copy()
    v = s1_valid(s1)
    out[v] += np.random.default_rng(seed).normal(0.0, sigma, (int(v.sum()), s1.shape[-1])).astype(np.float32)
    return out


def _d(s) -> date:
    return date.fromisoformat(str(s)[:10])


def ranked_others(keys) -> Dict:
    """(aoi, date) -> every other date of the same AOI, nearest in time first (ties: earlier date), as in
    semantics.train_classifier.date_neighbours."""
    from semantics.train_classifier import date_neighbours

    return date_neighbours(sorted(keys), 10_000)


def far_neighbours(keys, k: int) -> Dict:
    """(aoi, date) -> the k other dates of the same AOI FARTHEST in time (farthest first; ties: earlier date)."""
    by: Dict[str, list] = {}
    for key in sorted(keys):
        by.setdefault(key[0], []).append(key)
    out = {}
    for ks in by.values():
        for key in ks:
            others = sorted((o for o in ks if o != key), key=lambda o: (-abs((_d(o[1]) - _d(key[1])).days), str(o[1])))
            out[key] = others[:k]
    return out


def mean_abs_days(key, others) -> Optional[float]:
    return float(np.mean([abs((_d(o[1]) - _d(key[1])).days) for o in others])) if others else None


def shifted_sar(store, key, rank: int, ranked: Dict):
    """SAR of the rank-th nearest other date of the same AOI -> (s1_other, valid_both, other_key) or None."""
    others = ranked.get(key, [])
    if len(others) < rank:
        return None
    other = others[rank - 1]
    s1o = store[other][0]
    if s1o.shape != store[key][0].shape:
        return None
    return s1o, store[key][2] & s1_valid(s1o), other


# ---------------------------------------------------------------- conditions
def build_conditions(axes=None, multi_date: str = "") -> List[Dict]:
    """multi_date: '' (single-date classifier or none), 'temporal' or 'stack'."""
    axes = axes or AXES
    conds = [{"id": "baseline", "axis": "baseline", "mask": ("headline", 0.25, 0), "sar": ("clean",), "ctx": "normal"}]
    if "cloud" in axes:
        for shape in ("rect", "blob"):
            for j, f in enumerate(CLOUD_FRACS):
                conds.append({"id": f"cloud_{shape}_{int(round(f * 100))}", "axis": "cloud", "mask": (shape, f, j),
                              "sar": ("clean",), "ctx": "normal", "shape": shape, "frac": f})
    if "sar_noise" in axes:
        for j, s in enumerate(SAR_SIGMAS):
            conds.append({"id": f"sar_noise_{s:g}", "axis": "sar_noise", "mask": ("headline", 0.25, 0),
                          "sar": ("noise", s, j), "ctx": "normal", "sigma_db": s})
    if "sar_missing" in axes:
        conds.append({"id": "sar_missing_current", "axis": "sar_missing", "mask": ("headline", 0.25, 0), "sar": ("zero",),
                      "ctx": "normal"})
        if multi_date:
            conds.append({"id": "sar_missing_context", "axis": "sar_missing", "mask": ("headline", 0.25, 0),
                          "sar": ("clean",), "ctx": "no_sar", "context_only": True})
            conds.append({"id": "sar_missing_all", "axis": "sar_missing", "mask": ("headline", 0.25, 0), "sar": ("zero",),
                          "ctx": "no_sar"})
    if "date_shift" in axes:
        for r in SHIFT_RANKS:
            conds.append({"id": f"sar_shift_r{r}", "axis": "date_shift", "mask": ("headline", 0.25, 0),
                          "sar": ("shift", r), "ctx": "normal", "rank": r})
        if multi_date == "stack":
            conds.append({"id": "ctx_far", "axis": "date_shift", "mask": ("headline", 0.25, 0), "sar": ("clean",),
                          "ctx": "far", "context_only": True})
    return conds


def make_mask(cond, shape, i: int) -> np.ndarray:
    from fusion.eval_fusion import level_mask

    kind, frac, j = cond["mask"]
    if kind == "headline":
        return level_mask(shape, i, "headline_25")
    if kind == "rect":
        return rect_mask(shape, frac, SEED_RECT + 1000 * j + i)
    return blob_mask(shape, frac, SEED_BLOB + 1000 * j + i)


def context_variants(store, norm, cfg) -> Dict:
    """{'normal', 'no_sar', 'far'} -> context object (None for single-date classifiers)."""
    from semantics.train_classifier import StackedDates, context_for

    s3 = {k: v[:3] for k, v in store.items()}
    normal = context_for(s3, norm, cfg)
    out = {"normal": normal, "no_sar": normal, "far": normal}
    if cfg.get("stack_dates"):
        k = int(cfg["stack_dates"])
        out["no_sar"] = StackedDates(s3, norm, k, use_sar=False)
        far = StackedDates(s3, norm, k, use_sar=cfg.get("use_sar", True))
        far.nb = far_neighbours(sorted(s3), k)
        out["far"] = far
    elif cfg.get("temporal"):
        ns = {}
        for key, f in normal.items():
            g = f.copy()
            g[..., 2:4] = 0.0  # VV/VH temporal std -> train mean (what normalize_temporal does for all-NaN SAR)
            ns[key] = g
        out["no_sar"] = ns
    return out


def multi_date_kind(cfg) -> str:
    if not cfg:
        return ""
    return "stack" if cfg.get("stack_dates") else ("temporal" if cfg.get("temporal") else "")


# ---------------------------------------------------------------- core
def run_stress(store, labels=None, fusion=None, clf=None, axes=None, max_scenes: int = 0, device="cpu",
               log_every: int = 1) -> Dict:
    """fusion = (model, norm) or None; clf = (model, norm, cfg) or None; labels: (aoi, date) -> DW labels."""
    from fusion import train_fusion as TF

    if fusion is None and clf is None:
        raise SystemExit("need --fusion-ckpt and/or --clf-ckpt")
    cfg = clf[2] if clf is not None else {}
    md = multi_date_kind(cfg)
    conds = build_conditions(axes, md)
    ctxs = context_variants(store, clf[1], cfg) if clf is not None else {}
    ranked = ranked_others(store)
    keys = sorted(store)
    if max_scenes:
        keys = keys[:max_scenes]
    t0 = time.time()
    scenes = []
    for i, key in enumerate(keys):
        s1, s2, valid = store[key]
        tgt = np.clip(s2, 0, TF.S2_SCALE)
        lab = labels[key] if (labels is not None and clf is not None) else None
        cache_fus, cache_gau, cache_true = {}, {}, {}
        for cond in conds:
            sar = cond["sar"]
            info = {}
            zero_sar = False
            if sar[0] == "clean":
                s1x, validx = s1, valid
            elif sar[0] == "noise":
                s1x, validx = add_sar_noise(s1, sar[1], SEED_NOISE + 1000 * sar[2] + i), valid
            elif sar[0] == "zero":
                s1x, validx, zero_sar = s1, valid, True
            else:
                sh = shifted_sar(store, key, sar[1], ranked)
                if sh is None:
                    continue
                s1x, validx, other = sh
                info = {"sar_date": other[1], "sar_shift_days": abs((_d(other[1]) - _d(key[1])).days)}
            hide = make_mask(cond, valid.shape, i)
            hm = hide & validx
            if hm.sum() < 100:
                continue
            vis = ~hide & validx
            mk, sk = cond["mask"], sar
            rec = {"aoi": key[0], "date": key[1], "level": cond["id"], "axis": cond["axis"],
                   "hidden_frac": float(hm.sum() / max(validx.sum(), 1)), **info}
            fp = None
            if fusion is not None:
                if (mk, sk) not in cache_fus:
                    cache_fus[(mk, sk)] = C.fusion_predict(fusion[0], fusion[1], s1x, s2, validx, hide, zero_sar, device)
                fp = cache_fus[(mk, sk)]
            if (mk, sk) not in cache_gau:
                cache_gau[(mk, sk)] = C.gaussian_fill(s2, vis)
            gp = cache_gau[(mk, sk)]
            if fusion is not None and not cond.get("context_only"):
                rec["model"] = C.fusion_metrics(fp, tgt, hm)
                rec["gaussian_fill"] = C.fusion_metrics(gp, tgt, hm)
            if clf is not None and lab is not None:
                cm_, cn, ccfg = clf
                ctx = ctxs.get(cond["ctx"])
                ex = ctx[key] if ctx is not None else None
                if cond["ctx"] == "far" and md == "stack":
                    rec["context_mean_abs_days"] = mean_abs_days(key, ctx.nb[key])
                    rec["context_mean_abs_days_normal"] = mean_abs_days(key, ctxs["normal"].nb[key])
                P = lambda s2x, vis_opt=None: C.clf_probs(cm_, cn, ccfg, s1x, s2x, validx, vis_opt=vis_opt,  # noqa: E731
                                                          zero_sar=zero_sar, extra=ex, device=device).argmax(-1)
                tk = (sk, cond["ctx"])
                if tk not in cache_true:
                    cache_true[tk] = P(s2)
                preds = {"true_optical": cache_true[tk], "cloud_masked_sar_fallback": P(s2, ~hide),
                         "gaussian_fill": P(np.where(hm[..., None], gp, s2).astype(np.float32))}
                if fp is not None:
                    preds["model"] = P(np.where(hm[..., None], fp, s2).astype(np.float32))
                rec["downstream_cm"] = {m: C.confusion(p, lab, hm).tolist() for m, p in preds.items()}
            scenes.append(rec)
        if log_every and (i + 1) % log_every == 0:
            print(f"  scene {i + 1}/{len(keys)} {key[0]} {key[1]} ({time.time() - t0:.0f} s)", flush=True)
    return {"conditions": conds, "scenes": scenes, "levels": summarize(scenes, conds)}


def summarize(scenes, conds) -> Dict:
    out = {}
    base = {(r["aoi"], r["date"]): r for r in scenes if r["level"] == "baseline"}
    for cond in conds:
        rs = [r for r in scenes if r["level"] == cond["id"]]
        if not rs:
            out[cond["id"]] = {"n_scenes": 0}
            continue
        L = {"axis": cond["axis"], "n_scenes": len(rs), "n_aois": len({r["aoi"] for r in rs}),
             "hidden_frac": float(np.mean([r["hidden_frac"] for r in rs]))}
        if "sar_shift_days" in rs[0]:
            L["sar_shift_days"] = float(np.mean([r["sar_shift_days"] for r in rs]))
        if "context_mean_abs_days" in rs[0]:
            L["context_mean_abs_days"] = float(np.mean([r["context_mean_abs_days"] or 0 for r in rs]))
            L["context_mean_abs_days_normal"] = float(np.mean([r["context_mean_abs_days_normal"] or 0 for r in rs]))
        common = [r for r in rs if (r["aoi"], r["date"]) in base]
        if "model" in rs[0]:
            ks = list(rs[0]["model"])
            L["fusion"] = {m: {k: float(np.mean([r[m][k] for r in rs])) for k in ks} for m in ("model", "gaussian_fill")}
            L["fusion_gain_model_vs_gaussian"] = {k: float(np.mean([r["model"][k] - r["gaussian_fill"][k] for r in rs])) for k in ks}
            cb = [r for r in common if "model" in base[(r["aoi"], r["date"])]]
            if cb and cond["id"] != "baseline":
                L["fusion_model_delta_vs_baseline"] = {
                    k: float(np.mean([r["model"][k] - base[(r["aoi"], r["date"])]["model"][k] for r in cb])) for k in ks}
        if "downstream_cm" in rs[0]:
            pipes = list(rs[0]["downstream_cm"])
            L["landcover"] = {p: C.cm_summary(np.sum([r["downstream_cm"][p] for r in rs], 0)) for p in pipes}
            cb = [r for r in common if "downstream_cm" in base[(r["aoi"], r["date"])]]
            if cb and cond["id"] != "baseline":
                L["mIoU_delta_vs_baseline"] = {
                    p: C.miou(np.sum([r["downstream_cm"][p] for r in cb], 0))[0]
                    - C.miou(np.sum([base[(r["aoi"], r["date"])]["downstream_cm"][p] for r in cb], 0))[0] for p in pipes}
        out[cond["id"]] = L
    return out


def to_markdown(res) -> str:
    f = C.fmt
    lv = res["levels"]
    has_f = any("fusion" in v for v in lv.values())
    has_c = any("landcover" in v for v in lv.values())
    pipes = [p for p in PIPELINES if any(p in v.get("landcover", {}) for v in lv.values())]
    lines = [f"# Stress tests: {res['name']} on {res['split']} ({res['n_scenes']} scenes)",
             f"fusion: `{res.get('fusion_ckpt') or '-'}`; classifier: `{res.get('clf_ckpt') or '-'}`"
             + (f" ({res['clf_multi_date']} context)" if res.get("clf_multi_date") else ""),
             "Hidden pixels of synthetic clouds; land cover vs Dynamic World weak labels (not ground truth).", ""]
    hdr = "| condition | scenes | hidden |"
    if has_f:
        hdr += " model PSNR | Gauss PSNR | gain | model SSIM | Δ model PSNR vs baseline |"
    if has_c:
        hdr += "".join(f" mIoU {PIPE_LABEL[p]} |" for p in pipes) + " Δ mIoU no fill | Δ mIoU fusion fill |"
    lines += [hdr, "|" + "---|" * (hdr.count("|") - 1)]
    for c in res["conditions"]:
        v = lv.get(c["id"], {})
        if not v.get("n_scenes"):
            continue
        extra = ""
        if "sar_shift_days" in v:
            extra = f" ({v['sar_shift_days']:.0f} d)"
        if "context_mean_abs_days" in v:
            extra = f" (ctx {v['context_mean_abs_days_normal']:.0f}→{v['context_mean_abs_days']:.0f} d)"
        s = f"| {c['id']}{extra} | {v['n_scenes']} | {v['hidden_frac']:.2f} |"
        if has_f:
            if "fusion" in v:
                g = v["fusion_gain_model_vs_gaussian"]
                s += (f" {f(v['fusion']['model']['psnr'], 2)} | {f(v['fusion']['gaussian_fill']['psnr'], 2)} | "
                      f"{f(g['psnr'], 2, True)} | {f(v['fusion']['model']['ssim'])} | "
                      f"{f(v.get('fusion_model_delta_vs_baseline', {}).get('psnr'), 2, True)} |")
            else:
                s += " - | - | - | - | - |"
        if has_c:
            lc = v.get("landcover", {})
            d = v.get("mIoU_delta_vs_baseline", {})
            s += "".join(f" {f(lc.get(p, {}).get('mIoU'))} |" for p in pipes)
            s += f" {f(d.get('cloud_masked_sar_fallback'), 3, True)} | {f(d.get('model'), 3, True)} |"
        lines.append(s)
    return "\n".join(lines)


def run(name, fusion_ckpt="", clf_ckpt="", split="val", axes=None, max_scenes=0, data_dir=None, out_dir=C.OUT_DIR,
        phase5_confirmed=False, device="cpu") -> str:
    t0 = time.time()
    store = C.load_split_store(split, data_dir, phase5_confirmed)
    fusion = clf = labels = None
    out = {"name": name, "split": split, "fusion_ckpt": C.rel(fusion_ckpt) if fusion_ckpt else None,
           "clf_ckpt": C.rel(clf_ckpt) if clf_ckpt else None}
    if fusion_ckpt:
        fm, fn, fcfg = C.load_fusion(fusion_ckpt, device)
        fusion = (fm, fn)
        out["fusion_config"] = fcfg
    if clf_ckpt:
        cm_, cn, ccfg = C.load_classifier(clf_ckpt, device)
        clf = (cm_, cn, ccfg)
        labels = C.labels_for(store, data_dir, ccfg.get("min_prob", 0.5))
        out["clf_config"] = ccfg
        out["clf_multi_date"] = multi_date_kind(ccfg)
    res = run_stress(store, labels, fusion, clf, axes, max_scenes, device)
    out.update(res)
    out["n_scenes"] = len({(r["aoi"], r["date"]) for r in res["scenes"]})
    out["seeds"] = {"rect": SEED_RECT, "blob": SEED_BLOB, "noise": SEED_NOISE, "headline": "1234+i (eval_fusion)"}
    out["seconds"] = round(time.time() - t0)
    stem = f"stress_{name}" if split == "val" else f"stress_{name}_{split}"
    path = C.write_json(os.path.join(out_dir, stem + ".json"), out)
    C.write_text(os.path.join(out_dir, stem + ".md"), to_markdown(out))
    print(f"saved {path} ({out['seconds']} s)", flush=True)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage D stress tests (fusion fills + land-cover pipelines)")
    ap.add_argument("--name", required=True)
    ap.add_argument("--fusion-ckpt", default="")
    ap.add_argument("--clf-ckpt", default="")
    ap.add_argument("--split", default="val", choices=["val", "select", "test"])
    ap.add_argument("--phase5-confirmed", action="store_true", help="required for --split test (Phase 5 only)")
    ap.add_argument("--axes", default=",".join(AXES))
    ap.add_argument("--max-scenes", type=int, default=0, help="debug only")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--out-dir", default=C.OUT_DIR)
    a = ap.parse_args(argv)
    if a.split == "test" and not a.phase5_confirmed:
        raise SystemExit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
    if not a.fusion_ckpt and not a.clf_ckpt:
        raise SystemExit("need --fusion-ckpt and/or --clf-ckpt")
    axes = [x for x in a.axes.split(",") if x]
    bad = [x for x in axes if x not in AXES]
    if bad:
        raise SystemExit(f"unknown axes {bad}; choices {AXES}")
    C.set_threads(a.threads)
    run(a.name, a.fusion_ckpt, a.clf_ckpt, a.split, axes, a.max_scenes, out_dir=a.out_dir,
        phase5_confirmed=a.phase5_confirmed)


if __name__ == "__main__":
    main()
