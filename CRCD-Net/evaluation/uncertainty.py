"""Stage D: seed-ensemble uncertainty vs error (the models have no dropout, so the ensemble is over training seeds).

    python -I -u evaluation/uncertainty.py fusion --name p2_crcdnet --family p2_crcdnet --seeds 0,1,2,3
        (= --ckpts fusion/weights/exp/p2_crcdnet_s0.pt ... s3.pt)
    python -I -u evaluation/uncertainty.py classifier --name c01_p2_saropt --family c01_p2_saropt --seeds 0,1,2
        (= --ckpts semantics/weights/exp/c01_p2_saropt_s0.pt ... s2.pt)
    -> logs/stageD/uncertainty_<name>.json (+ .md); other splits: uncertainty_<name>_<split>.json

Data: val (default) or select. --split test refuses unless --phase5-confirmed. At least 2 members must exist;
missing members are reported and skipped.

Fusion (hidden pixels of eval_fusion.level_mask, default headline_25 and high_60):
    uncertainty u = per-pixel std over members of the predicted reflectance, averaged over the 4 bands;
    error e = |ensemble mean - true reflectance|, averaged over bands. Reported: binned curves (10 equal-count bins
    of u: mean u, mean e), Spearman(u, e), AUROC of u for flagging large-error pixels (top 10% of e; per scene
    within-scene top 10%, pooled = top 10% of the pooled subsample). Controls with the same metrics, because an
    uncertainty that only tracks cloud geometry adds nothing: distance to the nearest visible pixel, and
    |ensemble mean - Gaussian fill|. Also the ensemble-mean PSNR vs each member's PSNR.
Classifier (no-fill cloud-aware input on hidden pixels at each level, plus clean scenes on all labelled pixels):
    predictive entropy H[mean p], mutual information H[mean p] - mean_m H[p_m], 1 - max mean p, and single-model
    (member 0) entropy / 1 - max p as baselines. Error = argmax != Dynamic World label (weak labels). AUROC for
    flagging misclassified pixels, risk-coverage curves (risk = error rate among the most confident c fraction),
    AURC and E-AURC (AURC minus the oracle's). Per-scene confusion matrices of the ensemble, member 0 and every
    member are kept so Stage E can pair ensemble vs single model with evaluation/stats.py.
Pooled metrics use a fixed-seed subsample of <= --max-px hidden pixels per scene; per-scene metrics use all pixels.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
import warnings
from typing import Dict, List, Sequence, Tuple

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

DEFAULT_LEVELS = ["headline_25", "high_60"]
COVERAGE = [round(x, 2) for x in np.linspace(0.05, 1.0, 20)]
LARGE_ERR_Q = 0.90
MAX_PX = 20_000
WEIGHT_DIRS = {"fusion": "fusion/weights/exp", "classifier": "semantics/weights/exp"}


# ---------------------------------------------------------------- metrics (pure numpy, unit-tested)
def entropy(p: np.ndarray, axis: int = -1) -> np.ndarray:
    p = np.clip(np.asarray(p, np.float64), 1e-12, 1.0)
    return -(p * np.log(p)).sum(axis)


def mutual_information(P: np.ndarray) -> np.ndarray:
    """P: (M, ..., K) member probabilities -> (...) BALD mutual information H[mean p] - mean H[p_m] (>= 0)."""
    return np.maximum(entropy(P.mean(0)) - entropy(P).mean(0), 0.0)


def auroc(score, positive) -> float:
    """P(score of a random positive > score of a random negative), ties count 1/2 (Mann-Whitney U)."""
    from scipy.stats import rankdata

    s = np.asarray(score, np.float64).ravel()
    y = np.asarray(positive, bool).ravel()
    n1 = int(y.sum())
    n0 = y.size - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = rankdata(s)
    return float((r[y].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def spearman(x, y) -> float:
    from scipy.stats import rankdata

    x, y = np.asarray(x, np.float64).ravel(), np.asarray(y, np.float64).ravel()
    if x.size < 3 or np.all(x == x[0]) or np.all(y == y[0]):
        return float("nan")
    rx, ry = rankdata(x), rankdata(y)
    return float(np.corrcoef(rx, ry)[0, 1])


def risk_coverage(score, err, coverage: Sequence[float] = COVERAGE, seed: int = 0) -> Dict:
    """Keep the most confident (lowest-score) fraction c of pixels; risk = error rate among the kept.
    Ties in score are broken by a fixed random permutation. AURC = mean risk over all n cut-offs."""
    s = np.asarray(score, np.float64).ravel()
    e = np.asarray(err, np.float64).ravel()
    n = s.size
    if n == 0:
        return {"coverage": list(coverage), "risk": [None] * len(coverage), "aurc": None, "aurc_oracle": None, "eaurc": None}
    order = np.lexsort((np.random.default_rng(seed).permutation(n), s))
    k = np.arange(1, n + 1)
    risk_all = np.cumsum(e[order]) / k
    oracle = np.cumsum(np.sort(e)) / k
    idx = [max(1, int(np.ceil(c * n))) - 1 for c in coverage]
    aurc, aurc_o = float(risk_all.mean()), float(oracle.mean())
    return {"coverage": list(coverage), "risk": [float(risk_all[i]) for i in idx], "aurc": aurc, "aurc_oracle": aurc_o,
            "eaurc": aurc - aurc_o, "error_rate": float(e.mean())}


def binned_curve(score, err, n_bins: int = 10) -> List[Dict]:
    """Equal-count bins of score -> mean score, mean error, n (duplicate quantile edges merged)."""
    s = np.asarray(score, np.float64).ravel()
    e = np.asarray(err, np.float64).ravel()
    if s.size == 0:
        return []
    edges = np.unique(np.quantile(s, np.linspace(0, 1, n_bins + 1)))
    if edges.size < 2:
        return [{"lo": float(s.min()), "hi": float(s.max()), "score_mean": float(s.mean()), "err_mean": float(e.mean()),
                 "n": int(s.size)}]
    b = np.clip(np.searchsorted(edges, s, side="right") - 1, 0, edges.size - 2)
    out = []
    for j in range(edges.size - 1):
        m = b == j
        if m.any():
            out.append({"lo": float(edges[j]), "hi": float(edges[j + 1]), "score_mean": float(s[m].mean()),
                        "err_mean": float(e[m].mean()), "n": int(m.sum())})
    return out


def subsample_idx(n: int, cap: int, seed: int) -> np.ndarray:
    if n <= cap:
        return np.arange(n)
    return np.sort(np.random.default_rng(seed).choice(n, cap, replace=False))


def fusion_pixel_stats(preds: np.ndarray, tgt: np.ndarray, hm: np.ndarray):
    """preds (M, H, W, B) -> (u, e, mean) with u = band-mean of member std, e = band-mean |mean - tgt|, on hm."""
    mean = preds.mean(0)
    u = preds.std(0).mean(-1)[hm]
    e = np.abs(mean - tgt).mean(-1)[hm]
    return u, e, mean


def flag_scores(scores: Dict[str, np.ndarray], err: np.ndarray, q: float = LARGE_ERR_Q) -> Dict:
    thr = float(np.quantile(err, q)) if err.size else float("nan")
    big = err > thr
    return {"threshold": thr, "frac_flagged": float(big.mean()) if err.size else None,
            "auroc": {k: auroc(v, big) for k, v in scores.items()},
            "spearman": {k: spearman(v, err) for k, v in scores.items()}}


# ---------------------------------------------------------------- fusion
def run_fusion_uncertainty(members, store, levels=None, max_px: int = MAX_PX, device="cpu") -> Dict:
    """members: [(model, norm), ...]."""
    from scipy.ndimage import distance_transform_edt

    from fusion import train_fusion as TF
    from fusion.eval_fusion import level_mask, psnr_from_mse

    levels = levels or DEFAULT_LEVELS
    scenes, pool = [], {lv: {"u": [], "e": [], "dist_to_visible": [], "gauss_disagreement": []} for lv in levels}
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        tgt = np.clip(s2, 0, TF.S2_SCALE)
        for lv in levels:
            hide = level_mask(valid.shape, i, lv)
            hm = hide & valid
            if hm.sum() < 100:
                continue
            vis = ~hide & valid
            preds = np.stack([C.fusion_predict(m, n, s1, s2, valid, hide, device=device) for m, n in members])
            u, e, mean = fusion_pixel_stats(preds, tgt, hm)
            dist = distance_transform_edt(~vis)[hm]
            gdis = np.abs(mean - C.gaussian_fill(s2, vis)).mean(-1)[hm]
            sc = {"ensemble_std": u, "dist_to_visible": dist, "gauss_disagreement": gdis}
            fl = flag_scores(sc, e)
            mse = lambda p: float(((p - tgt) ** 2).mean(-1)[hm].mean())  # noqa: E731
            scenes.append({"aoi": key[0], "date": key[1], "level": lv, "n_hidden": int(hm.sum()),
                           "mean_std": float(u.mean()), "mean_abs_err": float(e.mean()),
                           "psnr_ensemble_mean": psnr_from_mse(mse(mean)),
                           "psnr_members": [psnr_from_mse(mse(p)) for p in preds],
                           "large_err_threshold": fl["threshold"], "auroc_large_err": fl["auroc"],
                           "spearman_vs_abs_err": fl["spearman"]})
            idx = subsample_idx(u.size, max_px, 1000 + i)
            for k, v in (("u", u), ("e", e), ("dist_to_visible", dist), ("gauss_disagreement", gdis)):
                pool[lv][k].append(v[idx])
    pooled = {}
    for lv in levels:
        if not pool[lv]["u"]:
            continue
        P = {k: np.concatenate(v) for k, v in pool[lv].items()}
        sc = {"ensemble_std": P["u"], "dist_to_visible": P["dist_to_visible"], "gauss_disagreement": P["gauss_disagreement"]}
        fl = flag_scores(sc, P["e"])
        rs = [r for r in scenes if r["level"] == lv]
        pooled[lv] = {"n_px": int(P["u"].size), "n_scenes": len(rs), "large_err_threshold": fl["threshold"],
                      "auroc_large_err": fl["auroc"], "spearman_vs_abs_err": fl["spearman"],
                      "binned": {k: binned_curve(v, P["e"]) for k, v in sc.items()},
                      "per_scene_mean": {"auroc_ensemble_std": C.mean_std([r["auroc_large_err"]["ensemble_std"] for r in rs]),
                                         "spearman_ensemble_std": C.mean_std([r["spearman_vs_abs_err"]["ensemble_std"] for r in rs])},
                      "psnr_ensemble_mean": float(np.mean([r["psnr_ensemble_mean"] for r in rs])),
                      "psnr_members_mean": float(np.mean([np.mean(r["psnr_members"]) for r in rs]))}
    return {"scenes": scenes, "levels": pooled}


# ---------------------------------------------------------------- classifier
CLF_SCORES = ["entropy", "mutual_info", "one_minus_maxp"]
SINGLE_SCORES = ["single_entropy", "single_one_minus_maxp"]


def classifier_scores(P: np.ndarray) -> Dict[str, np.ndarray]:
    """P (M, N, K) member probabilities on N pixels -> uncertainty scores (N,) + predictions."""
    pbar = P.mean(0)
    return {"entropy": entropy(pbar), "mutual_info": mutual_information(P), "one_minus_maxp": 1.0 - pbar.max(-1),
            "single_entropy": entropy(P[0]), "single_one_minus_maxp": 1.0 - P[0].max(-1),
            "_pred": pbar.argmax(-1), "_pred_single": P[0].argmax(-1)}


def run_classifier_uncertainty(members, store, labels, levels=None, max_px: int = MAX_PX, device="cpu") -> Dict:
    """members: [(model, norm, cfg, ctx), ...]."""
    from fusion.eval_fusion import level_mask

    levels = levels or DEFAULT_LEVELS
    conds = ["clean"] + list(levels)
    scenes = []
    pool = {c: {k: [] for k in CLF_SCORES + SINGLE_SCORES + ["err", "err_single"]} for c in conds}
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        lab = labels[key]
        for cond in conds:
            if cond == "clean":
                hide, mask, vis_opt = None, valid, None
            else:
                hide = level_mask(valid.shape, i, cond)
                mask, vis_opt = hide & valid, ~hide
            sel = mask & (lab != C.IGNORE)
            if sel.sum() < 100:
                continue
            P = np.stack([C.clf_probs(m, n, cfg, s1, s2, valid, vis_opt=vis_opt,
                                      extra=(ctx[key] if ctx is not None else None), device=device)[sel]
                          for m, n, cfg, ctx in members])  # (M, N, 5)
            y = lab[sel].astype(np.int64)
            sc = classifier_scores(P)
            err, err1 = sc["_pred"] != y, sc["_pred_single"] != y
            cmk = lambda pred: np.bincount(y * C.NUM_CLASSES + pred, minlength=C.NUM_CLASSES**2).reshape(  # noqa: E731
                C.NUM_CLASSES, C.NUM_CLASSES).tolist()
            rec = {"aoi": key[0], "date": key[1], "level": cond, "n_px": int(sel.sum()),
                   "error_rate": float(err.mean()), "error_rate_single": float(err1.mean()),
                   "auroc_misclass": {**{k: auroc(sc[k], err) for k in CLF_SCORES},
                                      **{k: auroc(sc[k], err1) for k in SINGLE_SCORES}},
                   "aurc": {**{k: risk_coverage(sc[k], err)["aurc"] for k in CLF_SCORES},
                            **{k: risk_coverage(sc[k], err1)["aurc"] for k in SINGLE_SCORES}},
                   "cm": {"ensemble": cmk(sc["_pred"]), "single": cmk(sc["_pred_single"])},
                   "cm_members": [cmk(P[m].argmax(-1)) for m in range(P.shape[0])]}
            scenes.append(rec)
            idx = subsample_idx(y.size, max_px, 2000 + i)
            for k in CLF_SCORES + SINGLE_SCORES:
                pool[cond][k].append(sc[k][idx])
            pool[cond]["err"].append(err[idx])
            pool[cond]["err_single"].append(err1[idx])
    pooled = {}
    for cond in conds:
        if not pool[cond]["err"]:
            continue
        Pp = {k: np.concatenate(v) for k, v in pool[cond].items()}
        rs = [r for r in scenes if r["level"] == cond]
        tgt = lambda k: Pp["err_single"] if k.startswith("single") else Pp["err"]  # noqa: E731
        ens_cm = np.sum([r["cm"]["ensemble"] for r in rs], 0)
        one_cm = np.sum([r["cm"]["single"] for r in rs], 0)
        pooled[cond] = {"n_px": int(Pp["err"].size), "n_scenes": len(rs),
                        "error_rate": float(Pp["err"].mean()), "error_rate_single": float(Pp["err_single"].mean()),
                        "auroc_misclass": {k: auroc(Pp[k], tgt(k)) for k in CLF_SCORES + SINGLE_SCORES},
                        "risk_coverage": {k: risk_coverage(Pp[k], tgt(k)) for k in CLF_SCORES + SINGLE_SCORES},
                        "binned_entropy": binned_curve(Pp["entropy"], Pp["err"]),
                        "mIoU_ensemble": C.miou(ens_cm)[0], "mIoU_single": C.miou(one_cm)[0],
                        "mIoU_members": [C.miou(np.sum([r["cm_members"][m] for r in rs], 0))[0]
                                         for m in range(len(rs[0]["cm_members"]))]}
    return {"scenes": scenes, "levels": pooled}


# ---------------------------------------------------------------- reporting / CLI
def to_markdown(res) -> str:
    f = C.fmt
    lines = [f"# Ensemble uncertainty vs error: {res['name']} ({res['kind']}, {len(res['members'])} members, {res['split']})",
             "Seed ensemble (no dropout). Synthetic-cloud hidden pixels; classifier errors are disagreement with "
             "Dynamic World weak labels, not ground truth.", ""]
    if res["kind"] == "fusion":
        lines += ["| level | px | Spearman(std, err) | AUROC std | AUROC dist-to-visible | AUROC Gauss-disagreement | "
                  "PSNR ens. mean | PSNR members |", "|---|---|---|---|---|---|---|---|"]
        for lv, L in res["levels"].items():
            a, s = L["auroc_large_err"], L["spearman_vs_abs_err"]
            lines.append(f"| {lv} | {L['n_px']} | {f(s['ensemble_std'])} | {f(a['ensemble_std'])} | "
                         f"{f(a['dist_to_visible'])} | {f(a['gauss_disagreement'])} | {f(L['psnr_ensemble_mean'], 2)} | "
                         f"{f(L['psnr_members_mean'], 2)} |")
        lines.append(f"\nLarge error = top {int(round((1 - LARGE_ERR_Q) * 100))}% of |ensemble mean - truth| (pooled).")
    else:
        lines += ["| condition | px | error | AUROC entropy | AUROC MI | AUROC 1-maxp | AUROC single entropy | "
                  "E-AURC entropy | E-AURC single | mIoU ens. | mIoU single |", "|" + "---|" * 11]
        for c, L in res["levels"].items():
            a, rc = L["auroc_misclass"], L["risk_coverage"]
            lines.append(f"| {c} | {L['n_px']} | {f(L['error_rate'])} | {f(a['entropy'])} | {f(a['mutual_info'])} | "
                         f"{f(a['one_minus_maxp'])} | {f(a['single_entropy'])} | {f(rc['entropy']['eaurc'], 4)} | "
                         f"{f(rc['single_entropy']['eaurc'], 4)} | {f(L['mIoU_ensemble'])} | {f(L['mIoU_single'])} |")
    return "\n".join(lines)


def resolve_members(kind: str, ckpts: List[str], family: str, seeds: str) -> Tuple[List[str], List[str]]:
    paths = list(ckpts)
    if family:
        paths += [os.path.join(PROJECT_ROOT, WEIGHT_DIRS[kind], f"{family}_s{s}.pt") for s in seeds.split(",") if s != ""]
    found = [p for p in paths if os.path.exists(p)]
    missing = [p for p in paths if not os.path.exists(p)]
    if len(found) < 2:
        raise SystemExit(f"need >= 2 ensemble members; found {[C.rel(p) for p in found]}, missing {[C.rel(p) for p in missing]}")
    if missing:
        print(f"WARNING: missing members skipped: {[C.rel(p) for p in missing]}", flush=True)
    return found, missing


def run(kind, name, paths, split="val", levels=None, max_px=MAX_PX, data_dir=None, out_dir=C.OUT_DIR,
        phase5_confirmed=False, missing=(), device="cpu") -> str:
    from semantics.train_classifier import context_for

    t0 = time.time()
    store = C.load_split_store(split, data_dir, phase5_confirmed)
    out = {"kind": kind, "name": name, "split": split, "members": [C.rel(p) for p in paths],
           "members_missing": [C.rel(p) for p in missing], "levels_order": levels or DEFAULT_LEVELS}
    if kind == "fusion":
        members = []
        for p in paths:
            m, n, cfg = C.load_fusion(p, device)
            members.append((m, n))
        out["config"] = cfg
        out.update(run_fusion_uncertainty(members, store, levels, max_px, device))
    else:
        members = []
        for p in paths:
            m, n, cfg = C.load_classifier(p, device)
            members.append((m, n, cfg, context_for(store, n, cfg)))
        if len({mm[2].get("in_ch", 7) for mm in members}) != 1:
            raise SystemExit("ensemble members have different input layouts (in_ch)")
        out["config"] = members[0][2]
        labels = C.labels_for(store, data_dir, members[0][2].get("min_prob", 0.5))
        out.update(run_classifier_uncertainty(members, store, labels, levels, max_px, device))
    out["seconds"] = round(time.time() - t0)
    stem = f"uncertainty_{name}" if split == "val" else f"uncertainty_{name}_{split}"
    path = C.write_json(os.path.join(out_dir, stem + ".json"), out)
    C.write_text(os.path.join(out_dir, stem + ".md"), to_markdown(out))
    print(f"saved {path} ({out['seconds']} s)", flush=True)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage D seed-ensemble uncertainty vs error")
    ap.add_argument("kind", choices=["fusion", "classifier"])
    ap.add_argument("--name", required=True)
    ap.add_argument("--ckpts", nargs="*", default=[])
    ap.add_argument("--family", default="", help="<family>_s<seed>.pt under fusion/weights/exp or semantics/weights/exp")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--split", default="val", choices=["val", "select", "test"])
    ap.add_argument("--phase5-confirmed", action="store_true", help="required for --split test (Phase 5 only)")
    ap.add_argument("--levels", default=",".join(DEFAULT_LEVELS))
    ap.add_argument("--max-px", type=int, default=MAX_PX)
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--out-dir", default=C.OUT_DIR)
    a = ap.parse_args(argv)
    if a.split == "test" and not a.phase5_confirmed:
        raise SystemExit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
    paths, missing = resolve_members(a.kind, a.ckpts, a.family, a.seeds)
    C.set_threads(a.threads)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        run(a.kind, a.name, paths, a.split, [x for x in a.levels.split(",") if x], a.max_px, out_dir=a.out_dir,
            phase5_confirmed=a.phase5_confirmed, missing=missing)


if __name__ == "__main__":
    main()
