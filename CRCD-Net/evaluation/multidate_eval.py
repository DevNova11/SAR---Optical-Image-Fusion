"""Score the multi-date fills (fusion/multidate.py, fusion/multidate_net.py) on the validation sites.

    python -I -u evaluation/multidate_eval.py fill      --name T [--net fusion/weights/multidate/t1_b32_s0.pt ...]
    python -I -u evaluation/multidate_eval.py landcover --name T [--net ...] [--clf ...]
    python -I -u evaluation/multidate_eval.py real      --name T [--net ...]
    python -I -u evaluation/multidate_eval.py change    --name T [--net ...]
    python -I -u evaluation/multidate_eval.py map       --name T --levels headline_25 high_60 [--clf ...]
    python -I -u evaluation/multidate_eval.py expect    --name T --robust --frame missing
    python -I -u evaluation/multidate_eval.py near      --name T --robust --frame missing
    python -I -u evaluation/multidate_eval.py several   --name T --robust --frame missing --jobs 8
    python -I -u evaluation/multidate_eval.py networks  --name T --frame missing --jobs 2 --threads 8

Post hoc work of December 2026. The test split is spent, so there is no option for it here. Clouds, hidden pixels and
PSNR are those of fusion/eval_fusion.py, so the rows can be read next to the study's own (logs/eval_*_val.json).

fill       reconstruction under the study's drawn clouds, per level; also on the pixels whose Dynamic World class differs
           from the nearest other date (`changed`) and on the others
landcover  a classifier on the filled image against Dynamic World at the date itself, hidden pixels only
real       the 24 real cloudy scenes (data/real_clouds). Every clear date within CHECK_DAYS of the check image is taken
           out: it is a composite that could contain that very image
change     Dynamic World change between two dates when the later one is 25% cloudy; "blind" fills never see the earlier
           date of the pair
map        the land-cover map under drawn and real clouds from Dynamic World's maps of the other dates: the nearest one
           copied, their mean, and that mean corrected by the classifier (semantics/updated_map.py), next to the
           classifier alone. Each with all other dates and with the earlier ones only, which is all a user has on the day
expect     what the fill says of itself (multidate.expected_psnr) next to what comes out, under drawn and real clouds. Under
           a real cloud the check image is another day's, so change between the two days is in the measured PSNR only
near       a drawn cloud on the clear image of each real pair; the pair's cloudy image, 2 to 10 days away, is one more date
           to fill from where its own clouds leave it open. How much is a neighbour worth next to dates years away?
several    where a day has two or more such neighbours: the clearest of them alone, or all at once? Too few places have them
           for an interval, so the areas pulled into data/live/ count too, which are not part of the study
networks   the real cloudy scenes again, filled by the networks that see the cloudy day only: the study's and the web app's

--split train (parts real, networks, map, expect, near): the real cloudy scenes of 23 training sites (data/real_clouds_train,
docs/experiments.md, section AF). There a classifier or network counts where it never saw the region of the site (`AWAY`); the
study's own network, which was trained on these sites, stands beside them.

No two val dates are within multidate.SHARED_DAYS of each other, so no other date shares photos with the target.
--robust: every regression discounts visible pixels that look like haze or shadow (multidate.clear_weights), as the web app
does. Without it the plain fit of the first runs is scored, which is also what the networks were trained on.
--curved: every regression may bend (docs/experiments.md, section AD).
--ref-cloud LEVEL (part fill): the other dates are cloudy too, each under its own drawn cloud of that level, moved to a
random place (`stray_cloud`). The clear dates of the exports are the easy case; this shows what is left when they are not.
--frame missing: the empty frame around the exports (utils/frame.py) is treated as missing data by every fill and is not
scored, as in the apps. The study's own scoring counts it as ground ("kept", the default, so that the rows compare).
Output: logs/multidate/{part}_{name}_{split}.json, one row per scene, level and fill; tables and intervals over sites from
`summary`. Agreement with Dynamic World is not accuracy against ground truth.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion import multidate as MD  # noqa: E402
from fusion import train_fusion as TF  # noqa: E402
from utils.atomic_io import replace_with_retry  # noqa: E402

DATA = os.path.join(PROJECT_ROOT, "data")
LIVE = os.path.join(DATA, "live")  # areas pulled by a user of the web app
OUT = os.path.join(PROJECT_ROOT, "logs", "multidate")
LEVELS = ["low_10", "headline_25", "medium_30", "high_60"]
SEEN_CLOUD = 0.05  # reflectance: below it, the image under the mask is hardly another one than the clear day's (docs/experiments.md, AF)
CHECK_DAYS = 60
STUDY = [os.path.join(PROJECT_ROOT, "logs", f"eval_r2_d5_w64_early__l1_ssim__refine_s{s}_val.json") for s in range(3)]
FRAME = [os.path.join(PROJECT_ROOT, "logs", "frame_check", f"frame_check_val_{x}.json") for x in "ab"]
CLF = [os.path.join(PROJECT_ROOT, "semantics", "weights", "exp", f"{c}_s{s}.pt")
       for c in ("c01_p2_saropt", "c06_p2_balanced", "c04_p2_temporal", "c07_p2_stack2") for s in range(3)]
REAL_PARTS = ("real", "networks", "map", "expect", "near")  # those that --split train can score
TRAIN_PAIRS = os.path.join(DATA, "real_clouds_train")
_F, _C = (os.path.join(PROJECT_ROOT, x, "weights", "") for x in ("fusion", "semantics"))
NETWORKS = {"study": [f"{_F}stageA/r2_d5_w64_early__l1_ssim__refine_s{r}.pt" for r in range(3)], "v2": [f"{_F}postP5/m3_long3k_sardrop_s{r}.pt" for r in range(3)]}
AWAY = {  # trained without a region: what may read the sites of that region
    "study_away": [f"{_F}stageD/loro_fus_{{region}}.pt", *(f"{_F}postP5/loro_fus_s{r}_{{region}}.pt" for r in (1, 2))],
    "v2_away": [f"{_F}postP5/loro_v2_{{region}}_s{r}.pt" for r in range(3)]}
AWAY_CLF = {"b0": [f"{_C}soft/b0_{{region}}_s{r}.pt" for r in range(2)], "study": [f"{_C}stageD/loro_clf_{{region}}.pt"]}
_NETS = {}


def net_of(path):
    if path not in _NETS:
        from fusion.multidate_net import load_net

        _NETS[path] = load_net(path)
    return _NETS[path]


def stem(path):
    return os.path.splitext(os.path.basename(path))[0]


def named(paths) -> dict:
    """{name: file}: a list goes by its file names, a dict has names of its own."""
    return dict(paths) if isinstance(paths, dict) else {stem(p): p for p in paths}


def runs_of(patterns: dict, region: str = "") -> dict:
    """{"b0_s0": file, ...} of {"b0": [pattern, ...]} at a site of `region`."""
    return {f"{n}_s{i}": p.format(region=region) for n, ps in patterns.items() for i, p in enumerate(ps)}


def real_items(a, aoi):
    from evaluation import real_cloud_eval as RC

    return RC.load_pair_items(a.get("pairs") or RC.REAL_DIR, [aoi], log=lambda *_: None)


def without_frame(s1, s2, valid):
    from utils.frame import empty_frame

    return valid & ~empty_frame(s1, s2, valid)


# ---------------------------------------------------------------- the fills
def _how(a: dict, hide=None) -> dict:
    """How the regressions of a run are fitted, for multidate.regression_fill. The curved fit is asked for the hidden pixels
    only, as in the apps; the straight one gives them the same values either way."""
    curved = a.get("curved", False)
    return {"robust": a["robust"], "curved": curved, **({"need": hide} if curved and hide is not None else {})}


def fills_of(site, d, hide, nets=(), which=None, exclude=(), scene=None, tag="", layers=None, robust=False, curved=False):
    """{name: (H, W, 4) reflectance} for date `d` of a site ({date: (s1, s2, valid)}), clouded by `hide`.

    `which` limits the set; `scene` replaces the site's own image of the day (real clouds); `exclude` are dates no fill
    may use; `tag` is added to the names; `layers` is a dict that keeps date_layers between calls; `robust` and `curved`
    go to the regressions, but never to the one a network starts from."""
    s1, s2, valid = scene or site[d]
    layers = {} if layers is None else layers
    lay = lambda q: layers.setdefault(q, MD.date_layers(*site[q]))  # noqa: E731
    visible = ~hide & valid
    dates = MD.other_dates(list(site), d, exclude=exclude, min_gap=MD.SHARED_DAYS)
    now = MD.date_layers(s1, np.zeros_like(s2), valid)
    want = lambda n: which is None or n in which  # noqa: E731
    how = _how({"robust": robust, "curved": curved}, hide)
    out = {}
    if want("gaussian"):
        out["gaussian"] = TF._gaussian_fill(s2, visible)
    if want("nearest") and dates:
        near = site[dates[0]]
        out["nearest"] = np.where(near[2][..., None], near[1], TF._gaussian_fill(s2, visible))
    prior = None
    if want("regression") or nets:
        prior, _ = MD.regression_fill(s2, visible, now, [lay(q) for q in dates])
        out["regression"] = prior
        if robust or curved:
            out["regression"], _ = MD.regression_fill(s2, visible, now, [lay(q) for q in dates], **how)
    if want("regression_nosar"):
        out["regression_nosar"], _ = MD.regression_fill(s2, visible, now, [lay(q) for q in dates], use_sar=False, **how)
    if want("regression_1") and dates:
        out["regression_1"], _ = MD.regression_fill(s2, visible, now, [lay(dates[0])], **how)
    if want("regression_past"):
        past = [q for q in dates if q < d]
        if past:
            out["regression_past"], _ = MD.regression_fill(s2, visible, now, [lay(q) for q in past], **how)
    if nets and dates:
        from fusion.multidate_net import net_fill

        for p in nets:
            model, ck = net_of(p)
            out[f"net:{stem(p)}"] = net_fill(model, ck["norm"], s1, s2, valid, visible, prior, [lay(q) for q in dates],
                                             [site[q][0] for q in dates])
    return {k + tag: np.clip(v, 0, TF.S2_SCALE).astype(np.float32) for k, v in out.items()}


def _labels(aoi, d, valid, folder=DATA):
    from semantics.dw_labels import load_dw_labels

    lab = load_dw_labels(aoi, d, folder, valid=valid)
    return lab[0] if lab is not None else np.full(valid.shape, 255, np.uint8)


def stray_cloud(shape, i, level):
    """The study's drawn cloud number `i` at a random place, wrapped around the edges. Drawn clouds sit near the middle of
    a scene; left there, those of several dates hide the same ground far more often than real clouds would."""
    from fusion import eval_fusion as EF

    g = np.random.default_rng(90_000 + i)
    return np.roll(EF.level_mask(shape, i, level), tuple(int(g.integers(n)) for n in shape), (0, 1))


def _mean_db(mse):
    from fusion.eval_fusion import psnr_from_mse

    return psnr_from_mse(float(mse)) if np.isfinite(mse) else None


# ---------------------------------------------------------------- one site at a time, in worker processes
def fill_site(job):
    from threadpoolctl import threadpool_limits

    from fusion import eval_fusion as EF
    from fusion import metrics as M

    aoi, site, index, a = job
    if a["nets"]:
        import torch

        torch.set_num_threads(a["threads"])
    rows, layers = [], {}
    seen = site  # the other dates as the fills see them
    if a["ref_cloud"]:
        seen = {q: (x, y, v & ~stray_cloud(v.shape, index[q], a["ref_cloud"])) for q, (x, y, v) in site.items()}
    with threadpool_limits(a["threads"]):
        for d in sorted(site):
            s1, s2, valid = site[d]
            lab = _labels(aoi, d, valid)
            dates = MD.other_dates(list(site), d, min_gap=MD.SHARED_DAYS)
            old = _labels(aoi, dates[0], site[dates[0]][2])
            both = (lab != 255) & (old != 255)
            tgt = np.clip(s2, 0, TF.S2_SCALE)
            shown = np.logical_or.reduce([seen[q][2] for q in dates])
            for level in a["levels"]:
                hide = EF.level_mask(valid.shape, index[d], level)
                hm = hide & valid
                for name, f in fills_of(seen, d, hide, a["nets"], a["fills"], scene=site[d], layers=layers, **_how(a)).items():
                    e = ((f - tgt) ** 2).mean(-1)
                    ch, same = hm & both & (lab != old), hm & both & (lab == old)
                    rows.append({"aoi": aoi, "date": d, "level": level, "fill": name, "psnr": EF.psnr_from_mse(float(e[hm].mean())),
                                 "ssim_composite": EF.ssim_composite(f, tgt, hm), "sam_deg": M.sam(f, tgt, hm),
                                 "no_date": float((~shown)[hm].mean()),  # hidden pixels that no other date shows either
                                 "mse_changed": float(e[ch].mean()) if ch.sum() > 50 else None, "n_changed": int(ch.sum()),
                                 "mse_same": float(e[same].mean()) if same.sum() > 50 else None, "n_same": int(same.sum())})
    return rows


def landcover_site(job):
    import torch
    from threadpoolctl import threadpool_limits

    from evaluation import classifier_benchmark as CB
    from fusion import eval_fusion as EF
    from semantics.train_classifier import context_for

    aoi, site, index, a = job
    torch.set_num_threads(a["threads"])
    store = {(aoi, d): v for d, v in site.items()}
    clfs = {CB.name_of(p): CB.load_classifier(p) for p in a["clfs"]}
    ctx = {n: context_for(store, c["norm"], c["cfg"]) for n, c in clfs.items()}
    rows, layers = [], {}
    with threadpool_limits(a["threads"]):
        for d in sorted(site):
            s1, s2, valid = site[d]
            lab = _labels(aoi, d, valid)
            for level in a["levels"]:
                hide = EF.level_mask(valid.shape, index[d], level)
                hm = hide & valid
                fills = fills_of(site, d, hide, a["nets"], ("gaussian", "regression"), layers=layers, **_how(a))
                fills = {k: np.where(hm[..., None], f, s2).astype(np.float32) for k, f in fills.items()}
                for n, c in clfs.items():
                    for pipe, z in CB.pipeline_logits(c, ctx[n], (aoi, d), s1, s2, valid, hide, fills).items():
                        rows.append({"aoi": aoi, "date": d, "level": level, "fill": pipe, "clf": n,
                                     "cm": EF.confusion(z.argmax(-1), lab, hm).tolist()})
    return rows


def real_site(job):
    import torch
    from threadpoolctl import threadpool_limits

    from evaluation import real_cloud_eval as RC

    aoi, site, _, a = job
    torch.set_num_threads(a["threads"])
    clfs, rows, layers = {n: RC.build_clfs([p])[stem(p)] for n, p in named(a["clfs"]).items()}, [], {}
    which = tuple(f for f in a.get("fills") or ("regression",) if f != "gaussian")
    with threadpool_limits(a["threads"]):
        for it in real_items(a, aoi):
            if a["frame"] == "missing":
                it["valid_in"] = without_frame(it["s1"], it["s2_in"], it["valid_in"])
                it["valid"] = it["valid"] & it["valid_in"]
            shapes = {v[2].shape for v in site.values()} | {it["valid"].shape}
            if len(shapes) != 1:
                raise SystemExit(f"{aoi}: the real cloudy scene and the clear dates are on different grids {shapes}")
            ref = it["meta"]["t_ref"]
            drop = [q for q in site if abs(MD.day_number(q) - MD.day_number(ref)) <= CHECK_DAYS]
            scene = (it["s1"], it["s2_in"], it["valid_in"])
            under = np.abs(it["s2_in"][..., 0] - it["target"][..., 0])[it["hide"] & it["valid"]]  # blue, where haze shows first
            got = {}
            for tag, ex in (("", drop), ("_past", drop + [q for q in site if q > it["date"]])):
                if len(set(ex)) < len(site):
                    got.update(fills_of(site, it["date"], it["hide"], a["nets"] if not tag else (), which if not tag else ("regression",), ex, scene, tag, layers, **_how(a)))
            fns = {k: (lambda *_, _f=f: _f) for k, f in got.items()}
            ev, bench = RC.evaluate_items([it], fns, clfs, log=lambda *_: None)
            for k, r in ev.items():
                rows += [{**{q: v for q, v in x.items() if q not in ("mean_fill",)}, "fill": k, "dropped": drop, "blue_under_mask": float(under.mean()) if under.size else None,
                          "refs": MD.other_dates(list(site), it["date"], exclude=drop, min_gap=MD.SHARED_DAYS)} for x in r]
            rows += [{"aoi": aoi, "date": b["date"], "fill": "cms", "hidden": b["hidden"]} for b in bench]
    return rows


def networks_site(job):
    import torch

    from evaluation import real_cloud_eval as RC
    from fusion import eval_fusion as EF

    aoi, _, _, a = job
    torch.set_num_threads(a["threads"])
    rows, items = [], real_items(a, aoi)
    for name, path in a["networks"].items() if items else ():
        model, ck = EF.load_fusion_model(path, "cpu")
        for it in items:
            seen = without_frame(it["s1"], it["s2_in"], it["valid_in"]) if a["frame"] == "missing" else it["valid_in"]
            hm, target = it["hide"] & it["valid"] & seen, np.clip(it["target"], 0, TF.S2_SCALE)
            if hm.sum() < RC.MIN_HIDDEN_PX:
                continue
            psnr = lambda f: {"psnr": EF.psnr_from_mse(float(((np.clip(f, 0, TF.S2_SCALE) - target) ** 2).mean(-1)[hm].mean()))}  # noqa: E731, B023
            rows.append({"aoi": aoi, "date": it["date"], "fill": name, "model": psnr(TF._predict_scene(model, ck["norm"], it["s1"], it["s2_in"], seen, it["hide"], "cpu")),
                         "gaussian_fill": psnr(TF._gaussian_fill(it["s2_in"], ~it["hide"] & seen))})
    return rows


def change_site(job):
    import torch
    from threadpoolctl import threadpool_limits

    from change_detection import semantic_change as SC
    from evaluation import classifier_benchmark as CB
    from fusion import eval_fusion as EF
    from semantics.train_classifier import predict_logits

    aoi, site, index, a = job
    torch.set_num_threads(a["threads"])
    clfs = {CB.name_of(p): CB.load_classifier(p) for p in a["clfs"] if "stack" not in p and "temporal" not in p}
    rows, layers = [], {}
    labels = {d: _labels(aoi, d, v[2]) for d, v in site.items()}
    with threadpool_limits(a["threads"]):
        cls = lambda c, d, s2x: predict_logits(c["model"], c["norm"], site[d][0], s2x, site[d][2]).argmax(-1)  # noqa: E731
        clean = {(n, d): cls(c, d, site[d][1]) for n, c in clfs.items() for d in site}
        for d1, d2, kinds in SC.date_pairs(list(site)):
            s2, valid = site[d2][1], site[d2][2]
            ev = site[d1][2] & valid & SC.labelled_both(labels[d1], labels[d2])
            truth = SC.label_change(labels[d1], labels[d2])
            for level in a["levels"]:
                hide = EF.level_mask(valid.shape, index[d2], level)
                m = hide & ev
                fills = fills_of(site, d2, hide, a["nets"], ("gaussian", "regression"), layers=layers, **_how(a))
                fills.update(fills_of(site, d2, hide, a["nets"], ("regression",), exclude=(d1,), tag="_blind", layers=layers, **_how(a)))
                maps = {k: np.where((hide & valid)[..., None], f, s2).astype(np.float32) for k, f in fills.items()}
                for n, c in clfs.items():
                    out = {k: cls(c, d2, x) for k, x in maps.items()}
                    out["true"] = clean[(n, d2)]
                    out["no_change"] = clean[(n, d1)]  # predicts that nothing changed: the floor any fill must beat
                    for k, b in out.items():
                        pred = SC.label_change(clean[(n, d1)], b)
                        rows.append({"aoi": aoi, "t1": d1, "t2": d2, "kinds": kinds, "level": level, "fill": k, "clf": n,
                                     "counts": {t: SC.counts(pred[t], truth[t], m) for t in SC.CHANGE_TYPES}})
    return rows


def _copied(labels):
    """The first label map with holes closed by the next ones, then by its most frequent class."""
    out = np.full(labels[0].shape, 255, np.uint8)
    for lab in labels:
        out = np.where(out == 255, lab, out)
    known = out[out != 255]
    return np.where(out == 255, np.bincount(known, minlength=5).argmax() if known.size else 0, out)


def _changes(pred, today, before, m):
    """Hidden pixels with a confident label on both dates: [changed, of these mapped right, mapped as changed, of these right]"""
    m = m & (today != 255) & (before != 255)
    new, said, right = m & (today != before), m & (pred != before), m & (pred == today)
    return [int(new.sum()), int((new & right).sum()), int(said.sum()), int((said & right).sum())]


def map_site(job):
    import torch
    from threadpoolctl import threadpool_limits

    from evaluation import classifier_benchmark as CB
    from evaluation import real_cloud_eval as RC
    from fusion import eval_fusion as EF
    from semantics import updated_map as UM
    from semantics.train_classifier import predict_logits

    aoi, site, index, a = job
    torch.set_num_threads(a["threads"])
    clfs = {n: CB.load_classifier(p) for n, p in named(a["clfs"]).items()}
    labels = {d: _labels(aoi, d, v[2]) for d, v in site.items()}
    probs = {d: UM.known_probs(aoi, d, v[2], DATA) for d, v in site.items()}
    scenes = [(d, level, *site[d], EF.level_mask(site[d][2].shape, index[d], level), site[d][2], labels[d], ()) for d in sorted(site) for level in a["levels"]]
    for it in real_items(a, aoi):
        near = tuple(q for q in site if abs(MD.day_number(q) - MD.day_number(it["meta"]["t_ref"])) <= CHECK_DAYS)
        valid = without_frame(it["s1"], it["s2_in"], it["valid_in"]) if a.get("frame") == "missing" else it["valid_in"]
        scenes.append((it["date"], "real", it["s1"], it["s2_in"], valid, it["hide"], it["valid"] & valid, RC.item_labels(it), near))
    rows, layers = [], {}
    with threadpool_limits(a["threads"]):
        for d, level, s1, s2, valid, hide, scored, lab, drop in scenes:
            hm = hide & scored
            look = lambda c, x, vis=None: predict_logits(c["model"], c["norm"], s1, x, valid, vis_opt=vis, zero_sar=not c["use_sar"])  # noqa: E731
            gap = {n: look(c, s2, ~hide) for n, c in clfs.items()}
            clear = {n: look(c, s2) for n, c in clfs.items()} if level != "real" else {}
            for scope in ("", "_past"):
                dates = MD.other_dates(list(site), d, past_only=bool(scope), exclude=drop, min_gap=MD.SHARED_DAYS)
                if not dates:
                    continue
                out_of = drop if not scope else (*drop, *(q for q in site if q > d))
                fill = fills_of(site, d, hide, (), ("regression",), exclude=out_of, scene=(s1, s2, valid), layers=layers, **_how(a))["regression"]
                shown = np.where((hide & valid)[..., None], fill, s2).astype(np.float32)
                before = labels[dates[0]]
                old = UM.old_map([probs[q] for q in dates], [(MD.day_number(d) - MD.day_number(q)) / 365.25 for q in dates])
                maps = {("copied", ""): _copied([labels[q] for q in dates]), ("old", ""): UM.updated_map(old).argmax(-1)}
                for n, c in clfs.items():
                    z = look(c, shown)
                    maps.update({("fill", n): z.argmax(-1), ("nofill", n): gap[n].argmax(-1), ("updated", n): UM.updated_map(old, z, gap[n]).argmax(-1)})
                    if n in clear:
                        maps[("true", n)] = clear[n].argmax(-1)
                rows += [{"aoi": aoi, "date": d, "level": level, "scope": scope or "all", "map": k, "clf": n, "dates": dates, "cm": EF.confusion(p, lab, hm).tolist(),
                          "changes": _changes(p, lab, before, hm)} for (k, n), p in maps.items()]
    return rows


def expect_site(job):
    from threadpoolctl import threadpool_limits

    from fusion import eval_fusion as EF

    aoi, site, index, a = job
    scenes = [(d, level, *site[d], EF.level_mask(site[d][2].shape, index[d], level), site[d][2], site[d][1], ()) for d in sorted(site) for level in a["levels"]]
    for it in real_items(a, aoi):
        near = tuple(q for q in site if abs(MD.day_number(q) - MD.day_number(it["meta"]["t_ref"])) <= CHECK_DAYS)
        valid = without_frame(it["s1"], it["s2_in"], it["valid_in"]) if a["frame"] == "missing" else it["valid_in"]
        scenes.append((it["date"], "real", it["s1"], it["s2_in"], valid, it["hide"], it["valid"] & valid, it["target"], near))
    rows, layers = [], {}
    seen = lambda x: np.clip(x, 0, MD.SCALE)  # noqa: E731
    with threadpool_limits(a["threads"]):
        for d, level, s1, s2, valid, hide, scored, target, drop in scenes:
            now = MD.date_layers(s1, np.zeros_like(s2), valid)
            for scope in ("all", "past"):
                dates = MD.other_dates(list(site), d, past_only=scope == "past", exclude=drop, min_gap=MD.SHARED_DAYS)
                if not dates:
                    continue
                info = {}
                f, _ = MD.regression_fill(s2, ~hide & valid, now, [layers.setdefault(q, MD.date_layers(*site[q])) for q in dates], info=info, **_how(a, hide))
                rows.append({"aoi": aoi, "date": d, "level": level, "scope": scope, "dates": dates, "expected": MD.expected_psnr(**info),
                             "psnr": _mean_db(((seen(f) - seen(target)) ** 2).mean(-1)[hide & scored].mean())})
    return rows


def near_site(job):
    """Today is the clear image of a real pair under a drawn cloud, so the truth is known. The pair's cloudy image, a few
    days away, is one more date to fill from, as far as its own clouds leave it open. With --across the site's other cloudy
    images take its place in turn: fill "far_near" then has a row per neighbour, and `days` says how far away it is."""
    from threadpoolctl import threadpool_limits

    from fusion import eval_fusion as EF

    aoi, site, index, a = job
    rows, layers = [], {}
    seen = lambda x: np.clip(x, 0, MD.SCALE)  # noqa: E731
    with threadpool_limits(a["threads"]):
        items = real_items(a, aoi)
        for i, it in enumerate(items):
            today, s2, valid = it["meta"]["t_ref"], it["target"], it["valid"]
            if a["frame"] == "missing":
                valid = without_frame(it["s1"], it["s2_in"], valid)
            days = {q["date"]: abs(MD.day_number(q["date"]) - MD.day_number(today)) for q in items}
            open_near = valid & ~it["hide"]
            # a neighbour comes without a radar image of its own, as in the app: it gets today's
            near = MD.date_layers(it["s1"], it["s2_in"], open_near)
            now = MD.date_layers(it["s1"], np.zeros_like(s2), valid)
            dates = MD.other_dates(list(site), today, min_gap=MD.SHARED_DAYS)
            far = [layers.setdefault(q, MD.date_layers(*site[q])) for q in dates]
            for level in a["levels"]:
                hide = EF.level_mask(valid.shape, 500 + min(index.values()) + i, level)  # clouds of their own, not those of the site's dates
                hm, visible = hide & valid, ~hide & valid
                fills, info = {"gaussian": TF._gaussian_fill(s2, visible)}, {}
                for name, refs, close in (("far", far, ()), ("far_near", far, (near,)), ("near", [], (near,))):
                    info[name] = {}
                    fills[name], _ = MD.regression_fill(s2, visible, now, refs, info=info[name], near=close, **_how(a, hide))
                fills["copied"] = np.where(open_near[..., None], it["s2_in"], fills["far"])
                for name, f in fills.items():
                    e = ((seen(f) - seen(s2)) ** 2).mean(-1)
                    part = lambda m: _mean_db(e[m].mean()) if m.sum() > 50 else None  # noqa: E731, B023
                    rows.append({"aoi": aoi, "date": it["date"], "today": today, "level": level, "fill": name, "dates": dates,
                                 "days": days[it["date"]], "shown": float(open_near[hm].mean()), "psnr": part(hm),
                                 "psnr_shown": part(hm & open_near), "psnr_not": part(hm & ~open_near),
                                 "expected": MD.expected_psnr(**info[name]) if name in info else None})
                e_far = ((seen(fills["far"]) - seen(s2)) ** 2).mean(-1)
                for q in items if a["across"] else ():
                    if q is it or q["date"] == today:
                        continue
                    shows = valid & q["valid_in"] & ~q["hide"]
                    if a["frame"] == "missing":
                        shows = without_frame(q["s1"], q["s2_in"], shows)
                    refs = sorted([(days[q["date"]], MD.date_layers(it["s1"], q["s2_in"], shows)),
                                   *((abs(MD.day_number(x) - MD.day_number(today)), y) for x, y in zip(dates, far))], key=lambda x: x[0])
                    f, _ = MD.regression_fill(s2, visible, now, [y for _, y in refs], **_how(a, hide))
                    m = hm & shows
                    if m.sum() > 50:
                        rows.append({"aoi": aoi, "date": it["date"], "today": today, "level": level, "fill": "across", "near": q["date"],
                                     "days": days[q["date"]], "shown": float(shows[hm].mean()), "psnr_far_shown": _mean_db(e_far[m].mean()),
                                     "psnr_shown": _mean_db(((seen(f) - seen(s2)) ** 2).mean(-1)[m].mean())})
    return rows


def several_site(job):
    """Every image of a site's real pairs, cloudy or clear, with two or more others within NEAR_DAYS of it. Clouds are drawn
    over the ground it shows itself, so the truth is known. Fills: the old dates; those and the clearest neighbour; those and
    all neighbours."""
    from threadpoolctl import threadpool_limits

    from evaluation import real_cloud_eval as RC
    from fusion import eval_fusion as EF

    aoi, site, _, a = job
    rows, images, turn = [], {}, 0
    seen = lambda x: np.clip(x, 0, MD.SCALE)  # noqa: E731
    with threadpool_limits(a["threads"]):
        for it in RC.load_pair_items(os.path.join(LIVE, "real_clouds") if aoi.startswith("live_") else RC.REAL_DIR, [aoi], log=lambda *_: None):
            v = without_frame(it["s1"], it["s2_in"], it["valid_in"]) if a["frame"] == "missing" else it["valid_in"]
            images[it["date"]] = (it["s1"], it["s2_in"], v & ~it["hide"], v)
            images[it["meta"]["t_ref"]] = (it["s1"], it["target"], v & it["valid"], v & it["valid"])
        for today, (s1, s2, known, valid) in sorted(images.items()):
            days = {d: abs(MD.day_number(d) - MD.day_number(today)) for d in images if d != today}
            near = sorted((d for d in days if days[d] <= MD.NEAR_DAYS), key=lambda d: (round(1 - images[d][2][valid].mean(), 1), days[d]))  # as the search
            if len(near) < 2:
                continue
            now = MD.date_layers(s1, np.zeros_like(s2), valid)
            dates = MD.other_dates(list(site), today, min_gap=MD.SHARED_DAYS)
            far = [MD.date_layers(*site[d]) for d in dates]
            close = [MD.date_layers(s1, images[d][1], images[d][2] & valid) for d in near]
            twice = sum(c["valid"].astype(int) for c in close) > 1
            for level in a["levels"]:
                for n in range(3):
                    turn += 1
                    if turn % a["shard"][1] != a["shard"][0]:
                        continue
                    hide = EF.level_mask(valid.shape, 700 + n, level)
                    hm = hide & known
                    for name, use in (("far", ()), ("one", close[:1]), ("all", close)):
                        info = {}
                        f, _ = MD.regression_fill(s2, ~hide & known, now, far, info=info, near=use, need=hm, **_how(a))
                        e = ((seen(f) - seen(s2)) ** 2).mean(-1)
                        rows.append({"aoi": aoi, "today": today, "level": level, "cloud": n, "fill": name, "dates": dates,
                                     "near": {d: days[d] for d in near}, "open": {d: float(images[d][2][valid].mean()) for d in (today, *near)},
                                     "shown_twice": float(twice[hm].mean()), "psnr": _mean_db(e[hm].mean()), "psnr_twice": _mean_db(e[hm & twice].mean()),
                                     "expected": MD.expected_psnr(**info)})
    return rows


# ---------------------------------------------------------------- tables
def _sites(vals, groups):
    from evaluation import stats as ST

    b = ST.bootstrap_mean_diff(np.asarray(vals, float), None, groups)
    by = defaultdict(list)
    for v, g in zip(vals, groups):
        by[g].append(v)
    return {"mean": b["mean_diff"], "ci_sites": b["aoi"]["ci"], "sites": {g: float(np.mean(v)) for g, v in by.items()}, "n": len(vals)}


def study_rows(frame="kept"):
    """The study's own fill on the same scenes and clouds, mean of its three seeds: (PSNR, composite SSIM or None, PSNR of
    the Gaussian fill). Saved by fusion/eval_fusion.py, or by evaluation/frame_check.py with the frame as missing data."""
    acc = defaultdict(list)
    if frame == "missing":
        for p in FRAME:
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    for run in json.load(f)["runs"].values():
                        for s in run["scenes"]:
                            x = s["no_data"]
                            acc[(s["aoi"], s["date"], s["level"])].append((x["model"]["psnr"], x["gaussian_fill"]["psnr"]))
        return {k: (float(np.mean([x[0] for x in v])), None, float(np.mean([x[1] for x in v]))) for k, v in acc.items()}
    for p in STUDY:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                for s in json.load(f)["scenes"]:
                    acc[(s["aoi"], s["date"], s["level"])].append((s["model"]["psnr"], s["model"]["ssim_composite"], s["gaussian_fill"]["psnr"]))
    return {k: np.mean(v, 0).tolist() for k, v in acc.items()}


def summary_fill(rows, frame="kept"):
    study, out = study_rows(frame), {}
    by = {(r["aoi"], r["date"], r["level"], r["fill"]): r for r in rows}
    for level in sorted({r["level"] for r in rows}, key=LEVELS.index):
        keys = sorted({(r["aoi"], r["date"]) for r in rows if r["level"] == level})
        g = {k: by[(*k, level, "gaussian")] for k in keys}
        check = [abs(study[(*k, level)][2] - g[k]["psnr"]) for k in keys if (*k, level) in study]
        t = {"n": len(keys), "gaussian_psnr": float(np.mean([g[k]["psnr"] for k in keys])),
             "gaussian_ssim": float(np.mean([g[k]["ssim_composite"] for k in keys])),
             "largest_difference_from_the_saved_gaussian": max(check) if check else None, "fills": {}}
        if all((*k, level) in study for k in keys):
            v = [study[(*k, level)] for k in keys]
            t["fills"]["study"] = {"psnr": float(np.mean([x[0] for x in v])),
                                   "ssim": float(np.mean([x[1] for x in v])) if v[0][1] is not None else None,
                                   "gain": _sites([x[0] - x[2] for x in v], [k[0] for k in keys])}
        for name in sorted({r["fill"] for r in rows}):
            ks = [k for k in keys if (*k, level, name) in by]
            if not ks:
                continue
            r = [by[(*k, level, name)] for k in ks]
            db = lambda key: [(-10 * np.log10(x[key] / g[k][key])) for x, k in zip(r, ks) if x[key] and g[k][key]]  # noqa: E731
            e = {"psnr": float(np.mean([x["psnr"] for x in r])), "ssim": float(np.mean([x["ssim_composite"] for x in r])),
                 "sam_deg": float(np.mean([x["sam_deg"] for x in r])),
                 "gain": _sites([x["psnr"] - g[k]["psnr"] for x, k in zip(r, ks)], [k[0] for k in ks]),
                 "gain_changed": float(np.mean(db("mse_changed"))) if db("mse_changed") else None,
                 "gain_same": float(np.mean(db("mse_same"))) if db("mse_same") else None}
            if all((*k, level) in study for k in ks):
                e["over_study"] = _sites([x["psnr"] - study[(*k, level)][0] for x, k in zip(r, ks)], [k[0] for k in ks])
            if name.startswith("net:") :
                e["over_regression"] = _sites([x["psnr"] - by[(*k, level, "regression")]["psnr"] for x, k in zip(r, ks)], [k[0] for k in ks])
            t["fills"][name] = e
        out[level] = t
    return out


def _miou(cm):
    from fusion.eval_fusion import miou

    return miou(np.asarray(cm, float))[0]


def summary_landcover(rows, frame="kept"):
    """mIoU of the pooled hidden pixels per classifier run, then the mean of its seeds; difference to no fill per site."""
    from evaluation import stats as ST

    fam = lambda c: c.rsplit("_s", 1)[0]  # noqa: E731
    out = {}
    for level in sorted({r["level"] for r in rows}, key=LEVELS.index):
        rs = [r for r in rows if r["level"] == level]
        t = {}
        for f in sorted({fam(r["clf"]) for r in rs}):
            keys = sorted({(r["aoi"], r["date"]) for r in rs})
            seeds = sorted({r["clf"] for r in rs if fam(r["clf"]) == f})
            cms = {p: {s: np.array([next(np.array(r["cm"]) for r in rs if r["clf"] == s and r["fill"] == p and (r["aoi"], r["date"]) == k)
                                    for k in keys]) for s in seeds} for p in sorted({r["fill"] for r in rs})}
            pooled = {p: sum(c.values()) for p, c in cms.items()}
            t[f] = {p: {"miou": float(np.mean([_miou(c[s].sum(0)) for s in seeds])), "std": float(np.std([_miou(c[s].sum(0)) for s in seeds])),
                        "agree": float(np.mean([np.trace(c[s].sum(0)) / c[s].sum() for s in seeds])),
                        **({} if p == "nofill" else {"minus_nofill": {k: v for k, v in ST.compare_cm(
                            pooled[p], pooled["nofill"], [k[0] for k in keys], p, n_boot=2000).items() if k in ("mean_diff", "scene", "aoi")}})}
                    for p, c in cms.items()}
        out[level] = t
    return out


def summary_change(rows, frame="kept"):
    """{level: {pairing: {classifier: {fill: {kind of change: precision, recall, F1}}}}}, mean over the classifier's seeds."""
    from change_detection import semantic_change as SC

    fam = lambda c: c.rsplit("_s", 1)[0]  # noqa: E731
    out = {}
    for level in sorted({r["level"] for r in rows}, key=LEVELS.index):
        t = {}
        for kind in ("first_last", "consecutive"):
            t[kind] = {}
            for f in sorted({fam(r["clf"]) for r in rows}):
                rs = [r for r in rows if r["level"] == level and kind in r["kinds"] and fam(r["clf"]) == f]
                t[kind][f] = {}
                for fill in sorted({r["fill"] for r in rs}):
                    per = defaultdict(lambda: np.zeros(4))
                    for r in rs:
                        if r["fill"] == fill:
                            for ty, c in r["counts"].items():
                                per[(r["clf"], ty)] += np.array(c)
                    t[kind][f][fill] = {ty: {k: float(np.mean([SC.prf(c)[k] for (_, y), c in per.items() if y == ty]))
                                             for k in ("precision", "recall", "f1")} for ty in SC.CHANGE_TYPES}
        out[level] = t
    return out


def saved_real():
    """The study's fill on the same real cloudy scenes: per scene the mean of its three seeds."""
    acc = defaultdict(list)
    for s in range(3):
        p = os.path.join(PROJECT_ROOT, "logs", "real_clouds", f"realcloud_eval_pairs_rc1_r2_d5_w64_early__l1_ssim__refine_s{s}_val.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                for x in json.load(f)["scenes"]:
                    acc[(x["aoi"], x["date"])].append((x["model"]["psnr"], x["gaussian_fill"]["psnr"]))
    return {k: np.mean(v, 0).tolist() for k, v in acc.items()}


def summary_real(rows, frame="kept"):
    out, study = {}, saved_real() if frame == "kept" else {}
    for f in sorted({r["fill"] for r in rows if r["fill"] != "cms"}):
        rs = [r for r in rows if r["fill"] == f]
        g = [r["aoi"] for r in rs]
        out[f] = {"psnr": float(np.mean([r["model"]["psnr"] for r in rs])), "gaussian": float(np.mean([r["gaussian_fill"]["psnr"] for r in rs])),
                  "gain": _sites([r["model"]["psnr"] - r["gaussian_fill"]["psnr"] for r in rs], g),
                  "scenes_better": sum(r["model"]["psnr"] > r["gaussian_fill"]["psnr"] for r in rs)}
        if all((r["aoi"], r["date"]) in study for r in rs):
            out[f]["study"] = float(np.mean([study[(r["aoi"], r["date"])][0] for r in rs]))
            out[f]["over_study"] = _sites([r["model"]["psnr"] - study[(r["aoi"], r["date"])][0] for r in rs], g)
    cms = [r["hidden"] for r in rows if r["fill"] == "cms"]
    if cms:
        out["miou"] = {k: _miou(sum(np.array(c[k]) for c in cms if k in c)) for k in sorted(cms[0])}
    return out


def summary_map(rows, frame="kept"):
    """{level: {scope: {map: mIoU (mean of the classifier's runs), agreement, changed ground, difference to `updated` over sites}}}"""
    from evaluation import stats as ST

    out = {}
    for level in dict.fromkeys(r["level"] for r in rows):
        for scope in ("all", "_past"):
            rs = [r for r in rows if r["level"] == level and r["scope"] == scope]
            if not rs:
                continue
            keys = sorted({(r["aoi"], r["date"]) for r in rs})
            runs = sorted({r["clf"] for r in rs if r["clf"]})
            by = {(r["map"], r["clf"], r["aoi"], r["date"]): r for r in rs}
            cms, t = {}, {}
            for k in dict.fromkeys(r["map"] for r in rs):
                own = runs if (k, runs[0], *keys[0]) in by else [""]
                got = {n: [by[(k, n, *key)] for key in keys] for n in own}
                pooled = {n: sum(np.array(r["cm"]) for r in x) for n, x in got.items()}
                new, found, said, right = np.sum([r["changes"] for x in got.values() for r in x], 0)
                t[k] = {"miou": float(np.mean([_miou(c) for c in pooled.values()])), "std": float(np.std([_miou(c) for c in pooled.values()])),
                        "agree": float(np.mean([np.trace(c) / c.sum() for c in pooled.values()])), "changed_share": float(new / sum(c.sum() for c in pooled.values())),
                        "found": float(found / new) if new else None, "right": float(right / said) if said else None}
                cms[k] = sum(np.array([r["cm"] for r in x]) for x in got.values()) * (len(runs) // len(own))
            for k in t:
                if k != "updated":
                    t[k]["updated_minus"] = {q: v for q, v in ST.compare_cm(cms["updated"], cms[k], [key[0] for key in keys], k, n_boot=2000).items() if q in ("mean_diff", "scene", "aoi")}
            out.setdefault(level, {})[scope.strip("_")] = {"n": len(keys), "maps": t}
    return out


def summary_expect(rows, frame="kept"):
    """{level: {scope: expected against measured PSNR}}; `guess` is the miss when every scene gets the mean of the other sites."""
    out = {}
    for level in dict.fromkeys(r["level"] for r in rows):
        for scope in ("all", "past"):
            rs = [r for r in rows if r["level"] == level and r["scope"] == scope and r["expected"] is not None and r["psnr"] is not None]
            if len(rs) < 3:
                continue
            g = [r["aoi"] for r in rs]
            e, p = (np.array([r[k] for r in rs]) for k in ("expected", "psnr"))
            guess = [p[[x != a for x in g]].mean() for a in g] if len(set(g)) > 1 else np.full(len(p), p.mean())
            out.setdefault(level, {})[scope] = {
                "n": len(rs), "expected": float(e.mean()), "measured": float(p.mean()), "bias": _sites(e - p, g), "miss": _sites(np.abs(e - p), g),
                "within": float(np.mean(np.abs(e - p) <= MD.MARGIN_DB)), "margin": MD.MARGIN_DB, "r": float(np.corrcoef(e, p)[0, 1]),
                "guess": float(np.abs(np.array(guess) - p).mean())}
    return out


def summary_near(rows, frame="kept"):
    """{level: {fill: PSNR and its lead over the other dates alone, over all hidden pixels and those the near image shows}}"""
    out = {}
    for level in dict.fromkeys(r["level"] for r in rows):
        by = {(r["aoi"], r["date"], r["fill"]): r for r in rows if r["level"] == level and r["fill"] != "across"}
        keys = sorted({k[:2] for k in by})
        t = {"n": len(keys), "shown": float(np.mean([by[(*k, "far")]["shown"] for k in keys])), "fills": {}}
        for name in dict.fromkeys(k[2] for k in by):
            e = {}
            for part in ("psnr", "psnr_shown", "psnr_not"):
                ks = [k for k in keys if by[(*k, name)][part] is not None]
                e[part] = float(np.mean([by[(*k, name)][part] for k in ks])) if ks else None
                if name != "far" and ks:
                    lead = [by[(*k, name)][part] - by[(*k, "far")][part] for k in ks]
                    e[part.replace("psnr", "lead")] = {**_sites(lead, [k[0] for k in ks]), "better": int(np.sum(np.array(lead) > 0)), "median": float(np.median(lead))}
            told = [(r["expected"], r["psnr"]) for k in keys if (r := by[(*k, name)])["expected"] is not None]
            if told:
                e["told_off_by"] = float(np.mean([abs(x - y) for x, y in told]))
            t["fills"][name] = e
        # the gain on the ground a neighbour shows, by how far away it is
        lead = [(r["days"], r["psnr_shown"] - r["psnr_far_shown"], r["aoi"]) for r in rows if r["level"] == level and r["fill"] == "across"]
        if lead:
            lead += [(by[(*k, "far")]["days"], by[(*k, "far_near")]["psnr_shown"] - by[(*k, "far")]["psnr_shown"], k[0]) for k in keys
                     if by[(*k, "far")]["psnr_shown"] is not None]
            t["by_days"] = [{"from": lo, "to": hi, **_sites([x[1] for x in got], [x[2] for x in got]), "median": float(np.median([x[1] for x in got])),
                             "better": int(sum(x[1] > 0 for x in got)), "days": sorted(x[0] for x in got)}
                            for lo, hi in NEAR_BINS if (got := [x for x in lead if lo <= x[0] <= hi])]
        out[level] = t
    return out


NEAR_BINS = ((0, 10), (11, 60), (61, 200), (201, 500), (501, 5000))  # days


def summary_several(rows, frame="kept"):
    """{level: {images: one entry per image, the mean of its drawn clouds; fills: the mean of the images}}. `lead`: over the
    clearest neighbour alone. No intervals: the images come from two or three places."""
    out = {}
    for level in dict.fromkeys(r["level"] for r in rows):
        by = defaultdict(list)
        for r in rows:
            if r["level"] == level:
                by[(r["aoi"], r["today"], r["fill"])].append(r)
        mean = lambda k, f, x: float(np.mean([r[x] for r in by[(*k, f)]]))  # noqa: E731, B023
        images = []
        for k in sorted({k[:2] for k in by}):
            r = by[(*k, "all")][0]
            images.append({"aoi": k[0], "today": k[1], "near": r["near"], "open": r["open"], "shown_twice": mean(k, "all", "shown_twice"), "clouds": len(by[(*k, "all")]),
                           "psnr": {f: mean(k, f, "psnr") for f in ("far", "one", "all")}, "expected": {f: mean(k, f, "expected") for f in ("far", "one", "all")},
                           "lead": mean(k, "all", "psnr") - mean(k, "one", "psnr"), "lead_twice": mean(k, "all", "psnr_twice") - mean(k, "one", "psnr_twice"),
                           "better": sum(x["psnr"] > y["psnr"] for x in by[(*k, "all")] for y in by[(*k, "one")] if x["cloud"] == y["cloud"])})
        told = {f: [(r["expected"], r["psnr"]) for k in by if k[2] == f for r in by[k]] for f in ("far", "one", "all")}
        out[level] = {"images": images, "fills": {f: float(np.mean([i["psnr"][f] for i in images])) for f in ("far", "one", "all")},
                      "lead": float(np.mean([i["lead"] for i in images])), "told_off_by": {f: float(np.mean([abs(x - y) for x, y in v])) for f, v in told.items()},
                      "told_too_high_by": {f: float(np.mean([x - y for x, y in v])) for f, v in told.items()}}
    return out


PARTS = {"near": (near_site, summary_near), "networks": (networks_site, summary_real), "several": (several_site, summary_several), "fill": (fill_site, summary_fill), "landcover": (landcover_site, summary_landcover), "real": (real_site, summary_real),
         "change": (change_site, summary_change), "map": (map_site, summary_map), "expect": (expect_site, summary_expect)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=list(PARTS))
    ap.add_argument("--name", required=True)
    ap.add_argument("--split", choices=["val", "train"], default="val", help="train: the real cloudy scenes of the training sites")
    ap.add_argument("--sites", nargs="*", help="only these, for a trial: nothing is written")
    ap.add_argument("--net", nargs="*", default=[])
    ap.add_argument("--clf", nargs="*", default=None)
    ap.add_argument("--levels", nargs="*", default=["headline_25"], choices=LEVELS)
    ap.add_argument("--fills", nargs="*", default=None, help="part fill: only these fills (default all); part real: these instead of `regression`")
    ap.add_argument("--frame", choices=["kept", "missing"], default="kept", help="the empty frame around the exports")
    ap.add_argument("--ref-cloud", choices=LEVELS, default=None, help="part fill: the other dates are cloudy too")
    ap.add_argument("--across", action="store_true", help="part near: also the site's other cloudy images, up to years away")
    ap.add_argument("--robust", action="store_true", help="regressions discount haze and shadow edges, as in the web app")
    ap.add_argument("--curved", action="store_true", help="regressions may bend (docs/experiments.md, section AD)")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    if a.ref_cloud and a.part != "fill":
        ap.error("--ref-cloud is for the part 'fill'")
    away = a.split == "train"
    if away and (a.part not in REAL_PARTS or a.levels and a.part in ("map", "expect") or a.clf or a.net):
        ap.error(f"--split train scores the real cloudy scenes in the parts {', '.join(REAL_PARTS)} (map and expect with an empty --levels), with networks that never saw the region")
    clfs = a.clf if a.clf is not None else {"landcover": CLF, "map": CLF[3:6]}.get(a.part, CLF[:3])
    sites = [s for s in TF.load_splits()[a.split] if not a.sites or s in a.sites]
    if away:
        from evaluation.change_story_eval import regions
        from fusion.train_fusion import list_scenes

        region, there = regions(), list_scenes(os.path.join(TRAIN_PAIRS, "pairs"))
        sites = [s for s in sites if s in there]
    store = TF.load_store(DATA, sites)
    if a.part == "several":  # only sites with real pairs can have any
        pulled = os.path.join(LIVE, "real_clouds", "manifest.json")
        store.update(TF.load_store(LIVE, sorted(json.load(open(pulled, encoding="utf-8"))["aois"])) if os.path.exists(pulled) else {})
    if a.frame == "missing":
        store = {k: (s1, s2, without_frame(s1, s2, v)) for k, (s1, s2, v) in store.items()}
    keys = sorted(store)
    sites = {aoi: {k[1]: store[k] for k in keys if k[0] == aoi} for aoi in sorted({k[0] for k in keys})}
    fills = a.fills and ["gaussian", *(f for f in a.fills if f != "gaussian")]  # the Gaussian fill is the zero of every gain
    cfg = {"nets": a.net, "clfs": clfs, "levels": a.levels, "threads": a.threads, "fills": fills, "frame": a.frame, "robust": a.robust, "curved": a.curved,
           "ref_cloud": a.ref_cloud, "across": a.across, "networks": runs_of(NETWORKS)}
    parts = range(a.jobs if a.part == "several" else 1)  # few sites, many clouds: every process takes some of each
    if away:  # b0 alone reads the maps, as c06 does on the validation sites
        own = lambda aoi: {"pairs": TRAIN_PAIRS, "networks": runs_of({"study": NETWORKS["study"], **AWAY}, region[aoi]),  # noqa: E731
                           "clfs": runs_of({"b0": AWAY_CLF["b0"]} if a.part == "map" else AWAY_CLF, region[aoi])}
    else:
        own = lambda aoi: {}  # noqa: E731
    jobs = [(aoi, site, {d: keys.index((aoi, d)) for d in site}, {**cfg, **own(aoi), "shard": (i, len(parts))}) for i in parts for aoi, site in sites.items()]
    t0, rows = time.time(), []
    work, table = PARTS[a.part]
    if a.jobs > 1:
        with ProcessPoolExecutor(min(a.jobs, len(jobs))) as ex:
            for job, r in zip(jobs, ex.map(work, jobs)):
                rows += r
                print(f"  {job[0]}: {len(r)} rows ({time.time() - t0:.0f} s)", flush=True)
    else:
        for job in jobs:
            rows += work(job)
    if a.sites:
        print(json.dumps(table(rows, a.frame), indent=1)[:6000], f"\n{len(rows)} rows in {time.time() - t0:.0f} s, nothing written")
        return
    res = {"part": a.part, "split": a.split, "post_hoc": True, "levels": a.levels, "nets": a.net, "frame": a.frame, "robust": a.robust, "curved": a.curved, "ref_cloud": a.ref_cloud,
           "clf": [] if a.part in ("fill", "expect", "near", "several", "networks") else sorted(jobs[0][3]["clfs"]) if away else [stem(p) for p in clfs], "summary": table(rows, a.frame), "rows": rows}
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"{a.part}_{a.name}_{a.split}.json")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(res, f)
    replace_with_retry(path + ".tmp", path)
    print(json.dumps(res["summary"], indent=1)[:6000])
    print(f"wrote {os.path.relpath(path, PROJECT_ROOT)} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
