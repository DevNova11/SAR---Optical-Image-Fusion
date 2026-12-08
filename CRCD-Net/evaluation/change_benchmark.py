"""Stage C change-detection benchmark: change maps per pipeline vs Dynamic World change.

    # 1) fit the calibrated thresholds on the P2 selection slice (train AOIs, never val)
    python -I -u evaluation/change_benchmark.py --name c01 --split select \
        --clf semantics/weights/exp/c01_p2_saropt_s0.pt ... --fusion fusion/weights/exp/p2_crcdnet_s0.pt ...
    #    -> logs/change_benchmark_c01_select.json/.md + logs/change_thresholds_c01.json
    # 2) score val once: argmax change and the slice-fit thresholds
    python -I -u evaluation/change_benchmark.py --name c01 --split val --clf ... --fusion ... \
        --thresholds logs/change_thresholds_c01.json

Rows = fill | model, as in evaluation/landcover_benchmark.py:
    true            true optical at both dates (upper bound, not a pipeline)
    nofill          cloudy optical marked missing + SAR (the classifier's own cloud handling; not for the rule model)
    gaussian        Gaussian fill of the hidden optical (fusion.train_fusion._gaussian_fill), then the model
    fusion:<ckpt>   trained fusion fill (load_fusion_model + _predict_scene), then the model
Models: trained:<ckpt> (any classifier checkpoint, single-date, temporal or stacked-date), rule (rule classifier),
head:<ckpt> (change heads from semantics/train_change.py).

Clouds: synthetic, one fusion.eval_fusion.level_mask per date (seed = the date's index in the sorted split store, as
in the land-cover benchmark), on the later date (t2), the earlier date (t1) or both. Multi-date models see a cloudy
date in their context exactly as the pipeline delivers it (hidden for nofill, filled for a fill).
Change types: urban_gain, forest_loss, water_change (change_detection/semantic_change.py). Modes: argmax (argmax-vs-
argmax transitions; heads: p >= 0.5) and calibrated (score >= a per-type threshold fit on the selection slice).
Regions: hidden (hidden on either date of the pair: where pipelines differ) and whole (every pixel valid at both
dates and labelled by DW at both dates). Pairs: first->last and consecutive dates of each AOI.
Stats: pooled P/R/F1 + area ratio (predicted / DW change area; < 1 = under-detection) per row, mean +- std over seed
members; scene(=pair)- and AOI-cluster bootstrap CIs with evaluation/stats.py weights; paired contrasts written as
stats.py comparison records (pass them to stats.family_verdicts in Stage E). Pairs of one AOI share dates, so the
pair-level CI is optimistic; the AOI-cluster CI is the one to quote.
JSON: "raw" (per pair x level x scenario [tp, fp, fn, tn] counts, score histograms) + "aggregate"; plus markdown.
The test split needs --phase5-confirmed and writes to results/.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from typing import Dict, List, Optional

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from change_detection import semantic_change as SC  # noqa: E402
from fusion import train_fusion as TF  # noqa: E402
from fusion.eval_fusion import LEVELS, level_mask  # noqa: E402
from semantics.change_models import COMPACT_CH, stem  # noqa: E402

DEFAULT_LEVELS = ["headline_25"]
SCENARIOS = ("t2", "t1", "both")
DEFAULT_SCENARIOS = ["t2", "both"]
PAIR_KINDS = ("first_last", "consecutive")
REGIONS = ("hidden", "whole")
MODES = ("argmax", "calibrated")
TYPES = SC.CHANGE_TYPES


def rel(p: str) -> str:
    try:
        return os.path.relpath(p, PROJECT_ROOT).replace("\\", "/")
    except ValueError:
        return p


# ---------------------------------------------------------------- data
def split_aois(split: str, phase5_confirmed: bool = False) -> List[str]:
    if split == "test":
        if not phase5_confirmed:
            raise SystemExit("test split is reserved for Phase 5; pass --phase5-confirmed only after sign-off")
        return list(TF.load_splits()["test"])
    if split == "val":
        return list(TF.load_splits()["val"])
    if split == "select":
        from fusion.protocol import load_selection

        return load_selection()
    raise ValueError(f"unknown split {split!r}")


def load_store_for(split, data_dir, phase5_confirmed=False, aois=None, max_dates=0):
    """(aoi, date) -> (s1, s2, valid). --aois / --max-dates are for smoke tests: they change the mask seeds."""
    allowed = split_aois(split, phase5_confirmed)
    if aois:
        bad = [a for a in aois if a not in allowed]
        if bad:
            raise SystemExit(f"AOIs {bad} are not in the {split} split")
        allowed = [a for a in allowed if a in aois]
    store = TF.load_store(data_dir, allowed)
    if max_dates:
        keep = set()
        for a in {k[0] for k in store}:
            keep |= set(sorted(k for k in store if k[0] == a)[:max_dates])
        store = {k: v for k, v in store.items() if k in keep}
    return store


def dw_label_fn(data_dir):
    from semantics.dw_labels import load_dw_labels

    def f(key, valid):
        lab = load_dw_labels(key[0], key[1], data_dir, valid=valid)
        return lab[0] if lab is not None else np.full(valid.shape, SC.IGNORE, np.uint8)

    return f


def load_models(clf_paths=(), head_paths=(), use_rule=True, device="cpu"):
    from semantics.change_models import ChangeHeadModel, ClassifierModel, RuleModel

    models = [ClassifierModel(p, device) for p in clf_paths] + [ChangeHeadModel(p, device) for p in head_paths]
    return models + ([RuleModel()] if use_rule else [])


def load_fills(fusion_paths=(), device="cpu"):
    """name -> fill(s1, s2, valid, hide) -> (H,W,4) reflectance, exactly as the land-cover benchmark computes them."""
    from semantics.train_classifier import make_fill

    fills = {"gaussian": make_fill("gaussian", device)}
    for p in fusion_paths:
        fills[f"fusion:{os.path.splitext(os.path.basename(p))[0]}"] = make_fill(p, device)
    return fills


def model_info(models, fusion_paths=()) -> Dict:
    """Training protocol of every checkpoint, so thresholds fit on the selection slice can be flagged when a model
    trained on it (P1 models trained on all of train, slice included)."""
    import torch

    info = {}
    for m in models:
        cfg = getattr(m, "cfg", {}) or {}
        info[m.key] = {"protocol": cfg.get("protocol", "P1 (no protocol field)"), "excluded_aois": m.excluded_aois(),
                       "stack_dates": int(cfg.get("stack_dates") or 0), "temporal": bool(cfg.get("temporal"))}
    for p in fusion_paths:
        cfg = torch.load(p, map_location="cpu").get("config", {})
        proto = cfg.get("protocol") or ("P2" if cfg.get("select_file") else "P1 (no protocol field)")
        info[f"fusion:{os.path.splitext(os.path.basename(p))[0]}"] = {"protocol": proto}
    return info


# ---------------------------------------------------------------- one AOI under one cloud level
class AOIData:
    """All dates of one AOI: pipeline views, fills and memoised per-date predictions.

    A date's prediction depends on (model, pipeline, is the date cloudy, which context dates are cloudy); it is
    memoised on exactly that, so single-date models reuse one cloudy prediction across pairs and scenarios, and a
    stacked-date model is recomputed when its cloudy partner enters its context."""

    def __init__(self, aoi_store, labels, fills):
        self.store, self.labels, self.fills = aoi_store, labels, fills
        self.keys = sorted(aoi_store)
        self.hides: Dict = {}
        self.pipe = "true"
        self._fill, self._pred, self._clean, self._temporal = {}, {}, {}, {}

    def set_level(self, hides):
        self.hides = hides
        self._fill.clear(), self._pred.clear(), self._temporal.clear()

    def set_pipe(self, pipe):
        self.pipe = pipe
        self._fill.clear(), self._pred.clear(), self._temporal.clear()

    def clear_model(self):
        self._pred.clear(), self._temporal.clear()

    def view(self, k):
        """Cloudy date k under the current pipeline -> (s2 given to the model, optical validity, vis_opt arg)."""
        s1, s2, valid = self.store[k]
        hide = self.hides[k]
        if self.pipe == "nofill":
            return s2, valid & ~hide, ~hide
        if k not in self._fill:
            f = self.fills[self.pipe](s1, s2, valid, hide)
            self._fill[k] = np.where((hide & valid)[..., None], f, s2).astype(np.float32)
        return self._fill[k], valid, None

    def cloudy_context(self, model, k, cloudy) -> tuple:
        if self.pipe == "true" or not cloudy:
            return ()
        return tuple(sorted((set(cloudy) - {k}) & set(model.context_dates(k, self.keys))))

    def predict(self, model, k, cloudy):
        """Prediction of date k when the dates in `cloudy` are cloudy (ignored for the true pipeline)."""
        own = self.pipe != "true" and k in cloudy
        ctx_c = self.cloudy_context(model, k, cloudy)
        if not own and not ctx_c:
            memo, mk = self._clean, (model.key, k)
        else:
            memo, mk = self._pred, (model.key, k, own, ctx_c)
        if mk in memo:
            return memo[mk]
        s1, s2, valid = self.store[k]
        s2x, vis_opt = (self.view(k)[0], self.view(k)[2]) if own else (s2, None)
        extra = None
        if model.multi_date:
            views = {o: self.view(o)[:2] for o in ctx_c}
            if getattr(model, "temporal", False):
                # leave-one-date-out features: date k's features depend only on the OTHER dates' views (ctx_c), so
                # one computation serves every date outside ctx_c
                tk = (model.key, ctx_c)
                if tk not in self._temporal:
                    self._temporal[tk] = model.temporal_all(self.store, views)
                extra = self._temporal[tk][k]
            else:
                extra = model.context(self.store, k, views)
        memo[mk] = model.predict_date(s1, s2x, valid, vis_opt, extra)
        return memo[mk]

    def date_view_inputs(self, model, k, cloudy):
        s1, s2, valid = self.store[k]
        from semantics.change_models import date_inputs

        if self.pipe != "true" and k in cloudy:
            s2x, vis, _ = self.view(k)
            return date_inputs(s1, s2x, valid, vis, model.norm, model.base.use_sar)
        return date_inputs(s1, s2, valid, None, model.norm, model.base.use_sar)

    def pair(self, model, ka, kb, cloudy):
        """-> {"argmax": {type: bool map}, "bins": {type: int16 bins}, "cls": (cls_a, cls_b) or None,
        "p": (p3_a, p3_b) or None}."""
        if model.kind == "head":
            za, zb = self.predict(model.base, ka, cloudy), self.predict(model.base, kb, cloudy)
            p = model.pair_probs(za, zb, self.date_view_inputs(model, ka, cloudy), self.date_view_inputs(model, kb, cloudy))
            bins = {t: SC.score_bins(p[..., i]) for i, t in enumerate(TYPES)}
            return {"argmax": {t: SC.flag(b, SC.DEFAULT_BIN) for t, b in bins.items()}, "bins": bins, "cls": None, "p": None}
        pa, pb = self.predict(model, ka, cloudy), self.predict(model, kb, cloudy)
        scores = SC.prob_scores(pa.p3, pb.p3, COMPACT_CH)
        return {"argmax": SC.label_change(pa.cls, pb.cls), "bins": {t: SC.score_bins(s) for t, s in scores.items()},
                "cls": (pa.cls, pb.cls), "p": (pa.p3, pb.p3)}


def cloudy_dates(scenario, ka, kb):
    return {"t2": (kb,), "t1": (ka,), "both": (ka, kb)}[scenario]


def pipelines(fills):
    return ["true", "nofill"] + list(fills)


# ---------------------------------------------------------------- main loop
def run(clf_paths=(), fusion_paths=(), head_paths=(), split="val", levels=None, scenarios=None, pair_kinds=PAIR_KINDS,
        data_dir=None, phase5_confirmed=False, thresholds=None, aois=None, max_dates=0, use_rule=True, device="cpu",
        store=None, label_fn=None, models=None, fills=None, info=None):
    """Score every pipeline x model x pair x scenario x level. store/label_fn/models/fills can be injected (tests)."""
    data_dir = data_dir or os.path.join(PROJECT_ROOT, "data")
    levels, scenarios = list(levels or DEFAULT_LEVELS), list(scenarios or DEFAULT_SCENARIOS)
    if store is None:
        store = load_store_for(split, data_dir, phase5_confirmed, aois, max_dates)
    label_fn = label_fn or dw_label_fn(data_dir)
    models = models if models is not None else load_models(clf_paths, head_paths, use_rule, device)
    fills = fills if fills is not None else load_fills(fusion_paths, device)
    info = info if info is not None else model_info(models, fusion_paths)
    thr = (thresholds or {}).get("keys", {})
    keys = sorted(store)
    index = {k: i for i, k in enumerate(keys)}
    by_aoi = defaultdict(list)
    for k in keys:
        by_aoi[k[0]].append(k)
    records, notes = [], []
    hist = defaultdict(lambda: defaultdict(dict))  # hist[raw key][type][aoi] = [pos, neg]
    missing_thr = set()
    t0 = time.time()
    for ai, aoi in enumerate(sorted(by_aoi)):
        ks = by_aoi[aoi]
        data = AOIData({k: store[k] for k in ks}, {k: label_fn(k, store[k][2]) for k in ks}, fills)
        dk = {k[1]: k for k in ks}
        pairs = []
        for d1, d2, kinds in SC.date_pairs(list(dk), pair_kinds):
            ka, kb = dk[d1], dk[d2]
            la, lb = data.labels[ka], data.labels[kb]
            ev = store[ka][2] & store[kb][2] & SC.labelled_both(la, lb)
            pairs.append((ka, kb, kinds, ev, SC.label_change(la, lb)))
        if not pairs:
            notes.append(f"{aoi}: fewer than 2 dates, no pairs")
            continue
        hist_done = set()
        for lv in levels:
            data.set_level({k: level_mask(store[k][2].shape, index[k], lv) for k in ks})
            recs = {}
            for ka, kb, kinds, ev, truth in pairs:
                for sc in scenarios:
                    hidden = np.zeros_like(ev)
                    for d in cloudy_dates(sc, ka, kb):
                        hidden |= data.hides[d]
                    hidden &= ev
                    recs[(ka, kb, sc)] = {
                        "aoi": aoi, "t1": ka[1], "t2": kb[1], "kinds": kinds, "level": lv, "scenario": sc,
                        "n_px": {"hidden": int(hidden.sum()), "whole": int(ev.sum())},
                        "dw_change_px": {r: {t: int((truth[t] & m).sum()) for t in TYPES} for r, m in (("hidden", hidden), ("whole", ev))},
                        "argmax": {"hidden": {}, "whole": {}}, "calibrated": {"hidden": {}, "whole": {}}, "_hidden": hidden}
            for pipe in pipelines(fills):
                data.set_pipe(pipe)
                for model in models:
                    if pipe == "nofill" and model.full_optical_only:
                        continue
                    rk = f"{pipe}|{model.key}"
                    kthr = thr.get(rk)
                    if thresholds is not None and kthr is None:
                        missing_thr.add(rk)
                    for ka, kb, kinds, ev, truth in pairs:
                        for sc in scenarios:
                            rec = recs[(ka, kb, sc)]
                            out = data.pair(model, ka, kb, cloudy_dates(sc, ka, kb))
                            for region, m in (("hidden", rec["_hidden"]), ("whole", ev)):
                                rec["argmax"][region][rk] = {t: SC.counts(out["argmax"][t], truth[t], m) for t in TYPES}
                                if kthr:
                                    rec["calibrated"][region][rk] = {
                                        t: SC.counts(SC.flag(out["bins"][t], kthr[t]["bin"]), truth[t], m)
                                        for t in TYPES if kthr.get(t, {}).get("bin") is not None}
                            hk = (rk, ka, kb) if pipe == "true" else (rk, ka, kb, lv, sc)
                            if hk not in hist_done:  # the true pipeline is counted once per pair
                                hist_done.add(hk)
                                for t in TYPES:
                                    pos, neg = SC.histogram(out["bins"][t], truth[t], ev)
                                    cur = hist[rk][t].get(aoi)
                                    hist[rk][t][aoi] = [pos, neg] if cur is None else [cur[0] + pos, cur[1] + neg]
                    data.clear_model()
            for rec in recs.values():
                rec.pop("_hidden")
                if not any(rec["calibrated"][r] for r in REGIONS):
                    rec.pop("calibrated")
                records.append(rec)
        print(f"  {ai + 1}/{len(by_aoi)} {aoi}: {len(pairs)} pairs ({time.time() - t0:.0f}s)", flush=True)
    if missing_thr:
        notes.append(f"no calibrated thresholds for {sorted(missing_thr)} (not in the thresholds file)")
    hist_out = {rk: {t: {a: [v[0].tolist(), v[1].tolist()] for a, v in by.items()} for t, by in d.items()} for rk, d in hist.items()}
    return {"split": split, "aois": sorted(by_aoi), "n_scenes": len(store), "levels": levels, "scenarios": scenarios,
            "pair_kinds": list(pair_kinds), "models": [m.key for m in models], "fills": list(fills),
            "clf": [rel(p) for p in clf_paths], "head": [rel(p) for p in head_paths], "fusion": [rel(p) for p in fusion_paths],
            "thresholds": (thresholds or {}).get("_path"), "info": info, "notes": notes, "n_bins": SC.N_BINS,
            "pairs": records, "hist": hist_out}


# ---------------------------------------------------------------- thresholds
def fit_thresholds(res) -> Dict:
    """Per raw key and type: the bin threshold maximising pooled F1 over every pair, level and scenario of the run
    (whole region; the true pipeline counted once per pair)."""
    keys = {}
    for rk, by_t in res["hist"].items():
        keys[rk] = {}
        for t, by_aoi in by_t.items():
            pos = np.sum([np.asarray(v[0]) for v in by_aoi.values()], 0)
            neg = np.sum([np.asarray(v[1]) for v in by_aoi.values()], 0)
            f = SC.fit_threshold(pos, neg)
            f["ap"] = SC.average_precision(pos, neg)
            keys[rk][t] = f
    warn = [k for k, v in res.get("info", {}).items() if not str(v.get("protocol", "")).startswith(("P2", "none"))]
    return {"split": res["split"], "fit_on_aois": res["aois"], "n_bins": SC.N_BINS, "region": "whole",
            "levels": res["levels"], "scenarios": res["scenarios"],
            "rule": "per raw key and change type: threshold bin maximising pooled F1 on the selection slice",
            "warning_models_trained_on_slice": warn, "keys": keys}


def load_thresholds(path) -> Dict:
    with open(path) as f:
        d = json.load(f)
    if d.get("split") != "select":
        raise SystemExit(f"{path}: thresholds must be fit on the P2 selection slice (split 'select'), got {d.get('split')!r}")
    d["_path"] = rel(path)
    return d


# ---------------------------------------------------------------- aggregation
def fill_group(pipe):
    return "fusion:" + stem(pipe.split(":", 1)[1]) if pipe.startswith("fusion:") else pipe


def model_group(mkey):
    if ":" not in mkey:
        return mkey
    kind, name = mkey.split(":", 1)
    return f"{kind}:{stem(name)}"


def row_groups(raw_keys):
    rows = defaultdict(list)
    for k in raw_keys:
        pipe, mk = k.split("|", 1)
        rows[(fill_group(pipe), model_group(mk))].append(k)
    return dict(rows)


def item_counts(recs, mode, region, members, t) -> np.ndarray:
    """(n_items, 4) counts pooled over seed members; zeros where a record lacks the mode/key."""
    out = np.zeros((len(recs), 4), np.float64)
    for i, r in enumerate(recs):
        d = r.get(mode, {}).get(region, {})
        for k in members:
            if k in d and t in d[k]:
                out[i] += d[k][t]
    return out


def _weights(groups, n_boot, seed):
    from evaluation import stats as ST

    return {"scene": ST.scene_weights(len(groups), n_boot, seed), "aoi": ST.cluster_weights(groups, n_boot, seed)}


def _aoi_f1(C, groups):
    out = {}
    for g in sorted(set(groups)):
        f = SC.f1_of(C[[i for i, x in enumerate(groups) if x == g]].sum(0))
        out[g] = None if not np.isfinite(f) else float(f)
    return out


def row_entry(recs, mode, region, members, t, W, groups):
    from evaluation import stats as ST

    present = [k for k in members if any(k in r.get(mode, {}).get(region, {}) for r in recs)]
    if not present:
        return None
    per = [SC.prf(item_counts(recs, mode, region, [k], t).sum(0)) for k in present]
    C = item_counts(recs, mode, region, present, t)
    pooled = SC.prf(C.sum(0))

    def ms(x):
        v = np.array([p[x] for p in per], float)
        v = v[np.isfinite(v)]
        return (float(v.mean()) if v.size else None), (float(v.std(ddof=1)) if v.size > 1 else None)

    e = {"n_members": len(present), "pooled_counts": C.sum(0).astype(int).tolist()}
    for x in ("f1", "precision", "recall", "area_ratio"):
        e[x], e[x + "_std"] = ms(x)
    for lv, Wm in W.items():
        e[f"{lv}_ci"] = ST.percentile_ci(SC.f1_of(Wm @ C))
    e["pooled_f1"] = None if not np.isfinite(pooled["f1"]) else pooled["f1"]
    e["by_aoi"] = _aoi_f1(C, groups)
    return e


def contrast(recs, a, b, region, t, W, groups, name):
    """stats.py-style comparison record of F1(A) - F1(B), A/B = (mode, members) pooled over seed members."""
    from evaluation import stats as ST

    CA, CB = item_counts(recs, a[0], region, a[1], t), item_counts(recs, b[0], region, b[1], t)
    fa, fb = float(SC.f1_of(CA.sum(0))), float(SC.f1_of(CB.sum(0)))
    rec = {"name": name, "metric": f"f1_{t}", "kind": "cm", "lower_is_better": False, "region": region, "type": t,
           "a": fa, "b": fb, "mean_diff": fa - fb, "n": len(recs)}
    for lv, Wm in W.items():
        boot = SC.f1_of(Wm @ CA) - SC.f1_of(Wm @ CB)
        rec[lv] = {"ci": ST.percentile_ci(boot), "p": ST.p_two_sided(boot, rec["mean_diff"]) if np.isfinite(rec["mean_diff"]) else float("nan"),
                   "n_valid_boot": int(np.isfinite(boot).sum())}
    rec["aoi"]["n_aois"] = len(set(groups))
    da, db = _aoi_f1(CA, groups), _aoi_f1(CB, groups)
    diffs = {g: da[g] - db[g] for g in da if da[g] is not None and db[g] is not None}
    vals = np.array(list(diffs.values()), float)
    rec["effect"] = {"aoi_diff": diffs, "n_aois": int(vals.size), "mean_aoi_diff": float(vals.mean()) if vals.size else float("nan"),
                     "frac_aois_improved": float((vals > 0).mean()) if vals.size else float("nan")}
    rec["sign_flip"] = ST.sign_flip_test(vals)
    return rec


def contrast_specs(rows, modes):
    """(name, (mode, row), (mode, row)) for the standard Stage C contrasts."""
    fills = sorted({fg for fg, _ in rows})
    fusions = [f for f in fills if f.startswith("fusion:")]
    out = []
    for mg in sorted({mg for _, mg in rows}):
        for mode in modes:
            if mg == "rule":
                out += [(f"{fg} vs gaussian | {mg} | {mode}", (mode, (fg, mg)), (mode, ("gaussian", mg))) for fg in fusions]
                continue
            out.append((f"nofill vs gaussian | {mg} | {mode}", (mode, ("nofill", mg)), (mode, ("gaussian", mg))))
            for fg in fusions:
                out.append((f"{fg} vs gaussian | {mg} | {mode}", (mode, (fg, mg)), (mode, ("gaussian", mg))))
                out.append((f"nofill vs {fg} | {mg} | {mode}", (mode, ("nofill", mg)), (mode, (fg, mg))))
        if "calibrated" in modes:
            for fg in fills:
                out.append((f"calibrated vs argmax | {fg} | {mg}", ("calibrated", (fg, mg)), ("argmax", (fg, mg))))
    return [(n, a, b) for n, a, b in out if a[1] in rows and b[1] in rows]


def aggregate(res, n_boot=2000, seed=0):
    out = {"blocks": {}, "ap": {}}
    for lv in res["levels"]:
        for sc in res["scenarios"]:
            for kind in ["all"] + list(res["pair_kinds"]):
                recs = [r for r in res["pairs"] if r["level"] == lv and r["scenario"] == sc and (kind == "all" or kind in r["kinds"])]
                if not recs:
                    continue
                groups = [r["aoi"] for r in recs]
                W = _weights(groups, n_boot, seed)
                modes = [m for m in MODES if any(m in r for r in recs)]
                raw_keys = sorted({k for r in recs for m in modes for reg in REGIONS for k in r.get(m, {}).get(reg, {})})
                rows = row_groups(raw_keys)
                B = {"n_pairs": len(recs), "n_aois": len(set(groups)), "dw_change_px": {
                    reg: {t: int(sum(r["dw_change_px"][reg][t] for r in recs)) for t in TYPES} for reg in REGIONS}, "rows": {}}
                for (fg, mg), members in sorted(rows.items()):
                    R = {}
                    for mode in modes:
                        R[mode] = {reg: {t: row_entry(recs, mode, reg, members, t, W, groups) for t in TYPES} for reg in REGIONS}
                    B["rows"][f"{fg} | {mg}"] = R
                if kind == "all":
                    B["contrasts"] = [contrast(recs, (ma, rows[ra]), (mb, rows[rb]), reg, t, W, groups, name)
                                      for name, (ma, ra), (mb, rb) in contrast_specs(rows, modes)
                                      for reg in REGIONS for t in TYPES]
                out["blocks"][f"{lv}|{sc}|{kind}"] = B
    for (fg, mg), members in sorted(row_groups(res["hist"].keys()).items()):
        ap = {}
        for t in TYPES:
            v = []
            for k in members:
                by = res["hist"][k].get(t, {})
                if by:
                    v.append(SC.average_precision(np.sum([x[0] for x in by.values()], 0), np.sum([x[1] for x in by.values()], 0)))
            v = [x for x in v if np.isfinite(x)]
            ap[t] = float(np.mean(v)) if v else None
        out["ap"][f"{fg} | {mg}"] = ap
    return out


# ---------------------------------------------------------------- markdown
def _order(name):
    fg, mg = name.split(" | ")
    return (0 if fg == "true" else 1 if fg == "nofill" else 2 if fg == "gaussian" else 3, 0 if mg.startswith("trained") else 1 if mg.startswith("head") else 2, name)


def _cell(e):
    if e is None or e.get("f1") is None:
        return "-"
    ci = e.get("aoi_ci") or [float("nan")] * 2
    p, r, a = e.get("precision"), e.get("recall"), e.get("area_ratio")
    f = lambda x: "-" if x is None or not np.isfinite(x) else f"{x:.2f}"  # noqa: E731
    sd = f"±{e['f1_std']:.3f}" if e.get("f1_std") is not None else ""
    return f"{e['f1']:.3f}{sd} ({f(p)}/{f(r)}) [{f(ci[0])}, {f(ci[1])}] ×{f(a)}"


def to_markdown(agg, res):
    L = [f"# Change-detection benchmark on {res['split']} (F1 vs Dynamic World change: weak labels, not ground truth)",
         f"models: {', '.join(res['models'])}", f"fills: {', '.join(res['fills'])}",
         f"thresholds: {res.get('thresholds') or 'none (argmax only)'}; AOIs: {', '.join(res['aois'])}",
         "Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio "
         "(predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5."]
    for n in res.get("notes", []):
        L.append(f"- note: {n}")
    for bk, B in agg["blocks"].items():
        lv, sc, kind = bk.split("|")
        for reg in REGIONS:
            if kind != "all" and reg == "hidden":
                continue
            L.append(f"\n## {lv}, clouds on {sc}, {kind} pairs ({B['n_pairs']} pairs, {B['n_aois']} AOIs), {reg} pixels")
            L.append("DW change px: " + ", ".join(f"{t} {B['dw_change_px'][reg][t]}" for t in TYPES))
            L.append("| pipeline | mode | " + " | ".join(TYPES) + " |\n|---|---|" + "---|" * len(TYPES))
            for name in sorted(B["rows"], key=_order):
                for mode, R in B["rows"][name].items():
                    tag = " (upper bound)" if name.startswith("true") else ""
                    L.append(f"| {name}{tag} | {mode} | " + " | ".join(_cell(R[reg][t]) for t in TYPES) + " |")
        if B.get("contrasts"):
            L.append(f"\n### Contrasts ({lv}, clouds on {sc}): F1(A) - F1(B); pipeline contrasts on hidden pixels, "
                     "calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted")
            L.append("| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |\n|---|---|---|---|---|---|---|---|")
            for c in B["contrasts"]:
                shown = "whole" if c["name"].startswith("calibrated") else "hidden"
                if c["region"] != shown or not np.isfinite(c["mean_diff"]):
                    continue
                ci = c["aoi"]["ci"]
                fa = c["effect"]["frac_aois_improved"]
                L.append(f"| {c['name']} | {shown} | {c['type']} | {c['mean_diff']:+.3f} | [{ci[0]:+.3f}, {ci[1]:+.3f}] | "
                         f"{c['aoi']['p']:.3f} | {c['scene']['p']:.3f} | "
                         f"{'-' if not np.isfinite(fa) else f'{fa:.0%}'} of {c['effect']['n_aois']} |")
    L.append("\n## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)")
    L.append("| pipeline | " + " | ".join(TYPES) + " |\n|---|" + "---|" * len(TYPES))
    for name in sorted(agg["ap"], key=_order):
        L.append(f"| {name} | " + " | ".join("-" if v is None else f"{v:.3f}" for v in agg["ap"][name].values()) + " |")
    return "\n".join(L)


def thresholds_markdown(th):
    L = [f"\n## Calibrated thresholds fit on {th['split']} ({', '.join(th['fit_on_aois'])}), whole region",
         "| raw key | " + " | ".join(f"{t} τ (F1 in-sample, AP)" for t in TYPES) + " |\n|---|" + "---|" * len(TYPES)]
    for k in sorted(th["keys"]):
        cells = []
        for t in TYPES:
            f = th["keys"][k].get(t, {})
            cells.append("-" if f.get("tau") is None else f"{f['tau']:.2f} ({f['f1']:.3f}, {f['ap']:.3f})")
        L.append(f"| {k} | " + " | ".join(cells) + " |")
    if th["warning_models_trained_on_slice"]:
        L.append(f"- WARNING: trained on the selection slice (thresholds are in-sample for them): {th['warning_models_trained_on_slice']}")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--name", required=True)
    ap.add_argument("--clf", nargs="*", default=[], help="classifier checkpoints (single- or multi-date)")
    ap.add_argument("--head", nargs="*", default=[], help="change-head checkpoints (semantics/train_change.py)")
    ap.add_argument("--fusion", nargs="*", default=[], help="fusion checkpoints for the fusion-fill rows")
    ap.add_argument("--no-rule", action="store_true", help="skip the rule-classifier rows")
    ap.add_argument("--split", default="val", choices=["val", "select", "test"])
    ap.add_argument("--phase5-confirmed", action="store_true")
    ap.add_argument("--levels", nargs="+", default=DEFAULT_LEVELS, choices=list(LEVELS))
    ap.add_argument("--scenarios", nargs="+", default=DEFAULT_SCENARIOS, choices=SCENARIOS)
    ap.add_argument("--pairs", nargs="+", default=list(PAIR_KINDS), choices=PAIR_KINDS)
    ap.add_argument("--thresholds", default="", help="change_thresholds_*.json from a --split select run")
    ap.add_argument("--thresholds-out", default="", help="select runs: where to write the fitted thresholds")
    ap.add_argument("--aois", nargs="*", default=[], help="smoke tests only: restrict AOIs (changes mask seeds)")
    ap.add_argument("--max-dates", type=int, default=0, help="smoke tests only: first N dates per AOI")
    ap.add_argument("--data-dir", default=os.path.join(PROJECT_ROOT, "data"))
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args(argv)
    if not (a.clf or a.head or not a.no_rule):
        ap.error("no models: give --clf and/or --head, or drop --no-rule")
    split_aois(a.split, a.phase5_confirmed)  # refuses the test split before anything is loaded
    if a.threads:
        import torch

        torch.set_num_threads(a.threads)
    thresholds = load_thresholds(a.thresholds) if a.thresholds else None
    out_dir = a.out_dir or os.path.join(PROJECT_ROOT, "results" if a.split == "test" else "logs")
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    res = run(a.clf, a.fusion, a.head, a.split, a.levels, a.scenarios, a.pairs, a.data_dir, a.phase5_confirmed,
              thresholds, a.aois, a.max_dates, not a.no_rule)
    agg = aggregate(res, a.n_boot)
    md = to_markdown(agg, res)
    if a.split == "select":
        th = fit_thresholds(res)
        th_path = a.thresholds_out or os.path.join(out_dir, f"change_thresholds_{a.name}.json")
        with open(th_path, "w") as f:
            json.dump(th, f, indent=1)
        md += "\n" + thresholds_markdown(th)
        print(f"saved thresholds {th_path}")
    base = os.path.join(out_dir, f"change_benchmark_{a.name}_{a.split}")
    with open(base + ".json", "w") as f:
        json.dump({"raw": res, "aggregate": agg}, f)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(md + "\n")
    print(md.encode("ascii", "replace").decode())
    print(f"\nsaved {base}.json/.md ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
