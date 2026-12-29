"""Stage C known-story table: classifier change vs Dynamic World change on HELD-OUT AOIs only.

    python -I -u evaluation/change_stories.py --name c05 \
        --clf semantics/weights/exp/c05_p2_storyholdout_s0.pt ... --fusion fusion/weights/exp/p2_crcdnet_s0.pt \
        --thresholds logs/change_thresholds_c05_p2_storyholdout.json

Stories (semantics/story_check.STORIES), first -> last cached date:
    dubai_islands_v2    Urban +   val AOI: held out from every classifier -> scored with any model
    bengaluru_sarjapur  Urban +   train AOI -> only checkpoints whose config excluded_aois contains it
    chimakurthy_quarry  Forest -  train AOI -> same (the c05_p2_storyholdout_s* family)
Test AOIs are never loaded. Ineligible (model, story) combinations are listed under "skipped".

Per story x model x pipeline (true optical; nofill / gaussian / fusion fills under synthetic clouds):
  * net change of the story class's fraction (t2 - t1), all on the SAME pixels (valid at both dates and labelled by
    DW at both dates): DW vs argmax vs soft (mean probability);
  * gross change area of the story's change type (urban_gain / forest_loss): DW vs argmax vs calibrated (the
    selection-slice thresholds) vs change heads;
  * sign agreement and magnitude ratio (classifier / DW) for each;
  * story_check's own convention for the true row (classifier over all valid pixels, DW over its labelled pixels:
    different denominators), so the +0.021 vs +0.205 Dubai numbers can be reproduced and compared;
  * where DW's change pixels go: the classifier's (t1 -> t2) argmax classes on them (top 3);
  * DW coverage per date (labelled / no-data share), and the pixels DW labels at t2 but not at t1 (story_check counts
    them in the t2 fraction only): DW's t2 classes and the classifier's t1 -> t2 story-class share there, plus a
    per-date timeline of DW vs the classifier on the same pixels (true optical; one clean pass per date);
  * for val AOIs, every number again outside the footprints of train AOIs (a train AOI lies inside Dubai's).
Cloud masks: fusion.eval_fusion.level_mask with indices 10000 + 100 * story + date (stable, documented; not the val
benchmark's masks). DW is a model: this is agreement with DW, not accuracy.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from change_detection import semantic_change as SC  # noqa: E402
from evaluation.change_benchmark import (  # noqa: E402
    DEFAULT_LEVELS, DEFAULT_SCENARIOS, SCENARIOS, AOIData, cloudy_dates, dw_label_fn, load_fills, load_models,
    load_thresholds, model_info, pipelines, rel,
)
from fusion import train_fusion as TF  # noqa: E402
from fusion.eval_fusion import LEVELS, level_mask  # noqa: E402
from semantics.change_models import COMPACT_CH  # noqa: E402
from semantics.land_cover_classifier import CLASS_NAMES  # noqa: E402

STORY_TYPE = {("Urban", 1): "urban_gain", ("Forest", -1): "forest_loss"}
MASK_OFFSET = 10_000


def stories():
    from semantics.story_check import STORIES

    return dict(STORIES)


def eligibility(aoi, model, splits):
    """(eligible, reason). Never a test AOI; val AOIs with anything; train AOIs only if the checkpoint excluded them."""
    if aoi in splits["test"]:
        return False, "test AOI (never loaded)"
    if aoi in splits["val"]:
        return True, "val AOI (held out from every classifier)"
    if model.kind == "rule":
        return True, "rule classifier (not trained)"
    if aoi in model.excluded_aois():
        return True, "in this checkpoint's excluded_aois"
    return False, "train AOI seen by this checkpoint"


def fusion_saw(aoi, info, splits):
    """True when a fusion checkpoint trained on this AOI's optical (P1: all of train; P2: train minus the slice)."""
    if aoi not in splits["train"]:
        return False
    if str(info.get("protocol", "")).startswith("P2"):
        from fusion.protocol import load_selection

        return aoi not in load_selection()
    return True


def footprint_mask(aoi, date, data_dir, other_aois):
    """Pixels of (aoi, date) inside the bounding box of any of `other_aois` (S2 GeoTIFF metadata only)."""
    import rasterio
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds

    with rasterio.open(os.path.join(data_dir, f"{aoi}_{date}_S2.tif")) as ref:
        crs, tr, h, w = ref.crs, ref.transform, ref.height, ref.width
    m, hits = np.zeros((h, w), bool), []
    for o in other_aois:
        fs = sorted(glob.glob(os.path.join(data_dir, f"{o}_*_S2.tif")))
        if not fs or o == aoi:
            continue
        with rasterio.open(fs[0]) as s:
            b = transform_bounds(s.crs, crs, *s.bounds)
        win = from_bounds(*b, transform=tr)
        r0, c0 = max(0, int(np.floor(win.row_off))), max(0, int(np.floor(win.col_off)))
        r1, c1 = min(h, int(np.ceil(win.row_off + win.height))), min(w, int(np.ceil(win.col_off + win.width)))
        if r1 > r0 and c1 > c0:
            m[r0:r1, c0:c1] = True
            hits.append(o)
    return m, hits


def dw_nodata_fn(data_dir):
    """(aoi, date), valid -> bool mask where Dynamic World has no data (same rule as dw_labels.probs_to_labels)."""
    from semantics.dw_labels import load_dw_probs

    def f(key, valid):
        p = load_dw_probs(key[0], key[1], data_dir)
        if p is None:
            return np.ones(valid.shape, bool)
        return ~np.isfinite(p).all(-1) | (np.nan_to_num(p, nan=0.0).sum(-1) < 0.5)

    return f


def class_fractions(cls_map, mask):
    n = int(mask.sum())
    return {name: (float(np.count_nonzero(cls_map[mask] == i) / n) if n else None) for i, name in enumerate(CLASS_NAMES)}


def timeline(data, model, ks, c, X):
    """Story-class share per date (true optical): DW on its labelled pixels and the classifier on the SAME pixels,
    inside X (pixels DW labels at t2 but not t1) and over the whole AOI. Shows whether the classifier leads or lags
    DW where the first DW raster has no data."""
    out = []
    for k in ks:
        cls = data.predict(model, k, ()).cls
        lk, vk = data.labels[k], data.store[k][2]
        lab = (lk != SC.IGNORE) & vk
        R = X & lab
        out.append({"date": k[1], "dw_labelled_share_of_X": float(R.sum() / max(X.sum(), 1)),
                    "X_dw": SC.class_fraction(lk, c, R), "X_clf_same_px": SC.class_fraction(cls, c, R),
                    "X_clf_all": SC.class_fraction(cls, c, X & vk),
                    "aoi_dw_labelled": SC.class_fraction(lk, c, lab), "aoi_clf_same_px": SC.class_fraction(cls, c, lab),
                    "aoi_clf_all_valid": SC.class_fraction(cls, c, vk)})
    return out


def _frac(x, mask):
    n = int(mask.sum())
    return float(np.count_nonzero(x[mask]) / n) if n else float("nan")


def _mean(x, mask):
    return float(x[mask].mean()) if mask.any() else float("nan")


def story_numbers(out, la, lb, truth, R, c, t, thr_bin):
    """All story quantities on region R for one model/pipeline output (see module docstring)."""
    dw_net = SC.class_fraction(lb, c, R) - SC.class_fraction(la, c, R)
    row = {"n_px": int(R.sum()), "dw": {"net": dw_net, "gross": _frac(truth[t], R)}}
    if out["cls"] is not None:
        ca, cb = out["cls"]
        pa, pb = out["p"]
        net = SC.class_fraction(cb, c, R) - SC.class_fraction(ca, c, R)
        soft = _mean(pb[..., COMPACT_CH[c]], R) - _mean(pa[..., COMPACT_CH[c]], R)
        row["argmax"] = {"net": net, **SC.magnitude(net, dw_net)}
        row["soft"] = {"net": soft, **SC.magnitude(soft, dw_net)}
        row["dw_change_goes_to"] = SC.top_transitions(SC.transition_counts(ca, cb, truth[t] & R))
    g = _frac(out["argmax"][t], R)
    row.setdefault("argmax", {})
    row["argmax"].update({"gross": g, "gross_ratio": SC.magnitude(g, row["dw"]["gross"])["ratio"]})
    if thr_bin is not None:
        gc = _frac(SC.flag(out["bins"][t], thr_bin), R)
        row["calibrated"] = {"gross": gc, "gross_ratio": SC.magnitude(gc, row["dw"]["gross"])["ratio"], "bin": int(thr_bin)}
    return row


def run(clf_paths=(), fusion_paths=(), head_paths=(), thresholds=None, levels=None, scenarios=None, data_dir=None,
        use_rule=True, device="cpu", only=None, models=None, fills=None, info=None, store_fn=None, label_fn=None,
        splits=None, footprint_fn=None, nodata_fn=None):
    data_dir = data_dir or os.path.join(PROJECT_ROOT, "data")
    levels, scenarios = list(levels or DEFAULT_LEVELS), list(scenarios or DEFAULT_SCENARIOS)
    splits = splits or TF.load_splits()
    models = models if models is not None else load_models(clf_paths, head_paths, use_rule, device)
    fills = fills if fills is not None else load_fills(fusion_paths, device)
    info = info if info is not None else model_info(models, fusion_paths)
    label_fn = label_fn or dw_label_fn(data_dir)
    store_fn = store_fn or (lambda aoi: TF.load_store(data_dir, [aoi]))
    footprint_fn = footprint_fn or (lambda aoi, date: footprint_mask(aoi, date, data_dir, splits["train"]))
    nodata_fn = nodata_fn or dw_nodata_fn(data_dir)
    thr = (thresholds or {}).get("keys", {})
    st = stories()
    out = {"thresholds": (thresholds or {}).get("_path"), "models": [m.key for m in models], "fills": list(fills),
           "levels": levels, "scenarios": scenarios, "stories": {}, "skipped": []}
    for si, aoi in enumerate(sorted(st)):
        if only and aoi not in only:
            continue
        cls_name, sign = st[aoi]
        t, c = STORY_TYPE[(cls_name, sign)], CLASS_NAMES.index(cls_name)
        if aoi in splits["test"]:
            out["skipped"].append({"aoi": aoi, "reason": "test AOI (never loaded)"})
            continue
        elig = []
        for m in models:
            ok, why = eligibility(aoi, m, splits)
            if ok:
                elig.append((m, why))
            else:
                out["skipped"].append({"aoi": aoi, "model": m.key, "reason": why})
        if not elig:
            continue
        store = store_fn(aoi)
        ks = sorted(store)
        if len(ks) < 2:
            out["skipped"].append({"aoi": aoi, "reason": "fewer than 2 dates"})
            continue
        ka, kb = ks[0], ks[-1]
        data = AOIData(store, {k: label_fn(k, store[k][2]) for k in ks}, fills)
        la, lb = data.labels[ka], data.labels[kb]
        M = store[ka][2] & store[kb][2] & SC.labelled_both(la, lb)
        truth = SC.label_change(la, lb)
        # DW coverage: story_check compares fractions over each date's OWN labelled pixels, so a DW raster with a
        # no-data gap at one date changes the denominator; quantify it, and look at the pixels DW labels only at t2
        coverage = {}
        for k in ks:
            v = store[k][2]
            nod = nodata_fn(k, v) & v
            coverage[k[1]] = {"labelled": float(((data.labels[k] != SC.IGNORE) & v).sum() / max(v.sum(), 1)),
                              "no_data": float(nod.sum() / max(v.sum(), 1))}
        X = store[ka][2] & store[kb][2] & (la == SC.IGNORE) & (lb != SC.IGNORE)  # labelled at t2 only
        regions = {"all": M}
        foot_hits = []
        if aoi in splits["val"]:
            fm, foot_hits = footprint_fn(aoi, ka[1])
            if fm.any():
                regions["outside_train"] = M & ~fm
        S = {"class": cls_name, "expected_sign": sign, "type": t, "t1": ka[1], "t2": kb[1], "n_dates": len(ks),
             "split": "val" if aoi in splits["val"] else "train", "train_footprints_inside": foot_hits,
             "train_footprint_px_frac": float((M & ~regions.get("outside_train", M)).sum() / max(M.sum(), 1)),
             "dw_coverage": coverage,
             "t2_only_labelled": {"px_frac": float(X.sum() / max((store[ka][2] & store[kb][2]).sum(), 1)),
                                  "dw_t2": class_fractions(lb, X)},
             "rows": []}
        for lv in levels:
            data.set_level({k: level_mask(store[k][2].shape, MASK_OFFSET + 100 * si + j, lv) for j, k in enumerate(ks)})
            for pipe in pipelines(fills):
                data.set_pipe(pipe)
                if pipe == "true" and lv != levels[0]:
                    continue
                for m, why in elig:
                    if pipe == "nofill" and m.full_optical_only:
                        continue
                    rk = f"{pipe}|{m.key}"
                    tb = thr.get(rk, {}).get(t, {}).get("bin")
                    for sc in (["none"] if pipe == "true" else scenarios):
                        cl = () if sc == "none" else cloudy_dates(sc, ka, kb)
                        o = data.pair(m, ka, kb, cl)
                        row = {"model": m.key, "pipeline": pipe, "raw_key": rk, "level": None if pipe == "true" else lv,
                               "scenario": sc, "held_out": why,
                               "fusion_trained_on_aoi": fusion_saw(aoi, info.get(pipe, {}), splits) if pipe.startswith("fusion:") else None,
                               "regions": {rn: story_numbers(o, la, lb, truth, R, c, t, tb) for rn, R in regions.items()}}
                        if pipe == "true" and o["cls"] is not None:
                            ca, cb = o["cls"]
                            va, vb = store[ka][2], store[kb][2]
                            row["story_check_convention"] = {
                                "clf_delta": SC.class_fraction(cb, c, vb) - SC.class_fraction(ca, c, va),
                                "dw_delta": SC.class_fraction(lb, c, lb != SC.IGNORE) - SC.class_fraction(la, c, la != SC.IGNORE)}
                            row["t2_only_labelled_clf"] = {"t1": class_fractions(ca, X), "t2": class_fractions(cb, X)}
                            row["timeline"] = timeline(data, m, ks, c, X)
                        S["rows"].append(row)
                    data.clear_model()
        out["stories"][aoi] = S
        print(f"  {aoi}: {len(S['rows'])} rows", flush=True)
    return out


def _f(x, fmt="+.3f"):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else format(x, fmt)


def to_markdown(res):
    L = ["# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)",
         f"models: {', '.join(res['models'])}; fills: {', '.join(res['fills'])}; thresholds: {res['thresholds'] or 'none'}",
         "Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change "
         "type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW."]
    for aoi, S in res["stories"].items():
        L.append(f"\n## {aoi}: {S['class']} {'+' if S['expected_sign'] > 0 else '-'} ({S['split']} AOI), "
                 f"{S['t1']} -> {S['t2']}, change type {S['type']}")
        if S["train_footprints_inside"]:
            L.append(f"- train AOIs overlapping this AOI: {S['train_footprints_inside']} "
                     f"({S['train_footprint_px_frac']:.1%} of scored pixels); 'outside_train' rows exclude them")
        cov = S.get("dw_coverage") or {}
        if cov:
            L.append("- DW coverage per date (labelled / no data, share of valid px): "
                     + ", ".join(f"{d} {v['labelled']:.0%} / {v['no_data']:.0%}" for d, v in cov.items()))
        t2o = S.get("t2_only_labelled") or {}
        if t2o.get("px_frac"):
            top = sorted(((k, v) for k, v in t2o["dw_t2"].items() if v), key=lambda kv: -kv[1])[:3]
            L.append(f"- {t2o['px_frac']:.0%} of pixels are DW-labelled at {S['t2']} but not at {S['t1']}: story_check counts "
                     "them in the t2 fraction only. DW at t2 there: " + ", ".join(f"{k} {v:.0%}" for k, v in top))
        for r in S["rows"]:
            if "story_check_convention" in r:
                s = r["story_check_convention"]
                L.append(f"- {r['model']} story_check convention (clf over valid px, DW over its labelled px): "
                         f"clf {_f(s['clf_delta'])} vs DW {_f(s['dw_delta'])}")
            if r.get("t2_only_labelled_clf") and t2o.get("px_frac"):
                o = r["t2_only_labelled_clf"]
                L.append(f"  - {r['model']} on those t2-only pixels: {S['class']} {_f(o['t1'][S['class']], '.0%')} at t1 -> "
                         f"{_f(o['t2'][S['class']], '.0%')} at t2")
        for r in S["rows"]:
            if r.get("timeline"):
                L.append(f"\n{S['class']} share per date, {r['model']} (true optical). X = pixels DW labels at t2 but not t1; "
                         "'same px' = only the pixels DW labels at that date")
                L.append("| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |")
                L.append("|---|---|---|---|---|---|---|---|")
                for d in r["timeline"]:
                    L.append(f"| {d['date']} | {_f(d['dw_labelled_share_of_X'], '.0%')} | {_f(d['X_dw'], '.0%')} | "
                             f"{_f(d['X_clf_same_px'], '.0%')} | {_f(d['X_clf_all'], '.0%')} | {_f(d['aoi_dw_labelled'], '.0%')} | "
                             f"{_f(d['aoi_clf_same_px'], '.0%')} | {_f(d['aoi_clf_all_valid'], '.0%')} |")
        for rn in ("all", "outside_train"):
            rows = [r for r in S["rows"] if rn in r["regions"]]
            if not rows:
                continue
            L.append(f"\n### region: {rn}")
            L.append("| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | "
                     "argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |")
            L.append("|---|---|---|---|---|---|---|---|---|---|")
            for r in rows:
                g = r["regions"][rn]
                am, so, ca = g.get("argmax", {}), g.get("soft"), g.get("calibrated")
                a_net = "-" if "net" not in am else f"{_f(am['net'])} ({_f(am['ratio'], '.2f')}, {'✓' if am['sign_agrees'] else '✗'})"
                s_net = "-" if not so else f"{_f(so['net'])} ({_f(so['ratio'], '.2f')}, {'✓' if so['sign_agrees'] else '✗'})"
                cal = "-" if not ca else f"{_f(ca['gross'], '.3f')} ({_f(ca['gross_ratio'], '.2f')})"
                goes = ", ".join(f"{k} {v:.0%}" for k, v in g.get("dw_change_goes_to", [])) or "-"
                clouds = r["scenario"] if r["pipeline"] == "true" else f"{r['level']}/{r['scenario']}"
                fus = " (fusion trained on this AOI)" if r.get("fusion_trained_on_aoi") else ""
                L.append(f"| {r['model']} | {r['pipeline']}{fus} | {clouds} | {_f(g['dw']['net'])} | {a_net} | {s_net} | "
                         f"{_f(g['dw']['gross'], '.3f')} | {_f(am.get('gross'), '.3f')} ({_f(am.get('gross_ratio'), '.2f')}) | {cal} | {goes} |")
    if res["skipped"]:
        L.append("\n## Not scored (not held out for that model, or test)")
        for s in res["skipped"]:
            L.append(f"- {s['aoi']} {s.get('model', '')}: {s['reason']}")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--name", required=True)
    ap.add_argument("--clf", nargs="*", default=[])
    ap.add_argument("--head", nargs="*", default=[])
    ap.add_argument("--fusion", nargs="*", default=[])
    ap.add_argument("--no-rule", action="store_true")
    ap.add_argument("--thresholds", default="", help="change_thresholds_*.json from a --split select benchmark run")
    ap.add_argument("--levels", nargs="+", default=DEFAULT_LEVELS, choices=list(LEVELS))
    ap.add_argument("--scenarios", nargs="+", default=DEFAULT_SCENARIOS, choices=SCENARIOS)
    ap.add_argument("--stories", nargs="*", default=[], help="subset of story AOIs")
    ap.add_argument("--data-dir", default=os.path.join(PROJECT_ROOT, "data"))
    ap.add_argument("--out-dir", default=os.path.join(PROJECT_ROOT, "logs"))
    ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args(argv)
    if a.threads:
        import torch

        torch.set_num_threads(a.threads)
    t0 = time.time()
    th = load_thresholds(a.thresholds) if a.thresholds else None
    res = run(a.clf, a.fusion, a.head, th, a.levels, a.scenarios, a.data_dir, not a.no_rule, only=a.stories or None)
    res["clf"], res["head"], res["fusion"] = [rel(p) for p in a.clf], [rel(p) for p in a.head], [rel(p) for p in a.fusion]
    md = to_markdown(res)
    os.makedirs(a.out_dir, exist_ok=True)
    base = os.path.join(a.out_dir, f"change_stories_{a.name}")
    with open(base + ".json", "w") as f:
        json.dump(res, f, indent=1)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(md + "\n")
    print(md.encode("ascii", "replace").decode())
    print(f"\nsaved {base}.json/.md ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
