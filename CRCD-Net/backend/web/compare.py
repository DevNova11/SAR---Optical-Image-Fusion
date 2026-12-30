"""Gap-filling method comparison for the web app: the logic of ``dashboard/methods.py`` (same checkpoint discovery,
env vars, fills pasted into hidden pixels only, same scores), with results cached on disk under
``web_cache/compare/<key>/`` so a repeated request is instant.

Checkpoints can only be chosen from what discovery finds (plus the env-var default): a client never names an
arbitrary file, because loading a checkpoint unpickles it.
"""
from __future__ import annotations

import contextlib
import datetime
import glob
import os
import re
import threading
import time
from collections import OrderedDict
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from backend.web import cache as C
from backend.web import geotiff as GT
from backend.web import render as R
from backend.web.catalog import BadRequest, Catalog, SceneCache, Unavailable, scene_dir, source_mtime
from backend.web.config import WebConfig
from dashboard import methods as MT

VERSION = 5  # 2: GeoTIFF outputs (fills, land-cover maps, hidden mask) next to the PNGs (2026-12-21); 4: the empty frame
#               of an export is not ground, for the methods, the scores and the pictures (dashboard/methods.py valid_mask, 2026-12-29);
#               5: a drawn cloud hides the share that was asked for (dashboard/methods.py drawn_cloud, 2026-12-30).
#               The multi-date fill (2026-12-29) has its own version in the settings it is asked with, so older results stay valid
MULTIDATE_VERSION = 6  # raise it when fusion/multidate.py changes what it fills or says (2: the haze step; 3: expected PSNR;
#                       4: all images of the same days at once; 5: the curved fit; 6: its sample does not depend on the threads)
UPDATED_VERSION = 1  # the same for semantics/updated_map.py
CLOUD_MIN, CLOUD_MAX, CLOUD_DEFAULT = 0.05, 0.60, 0.25
SEED_MAX = 10_000
DISCLAIMER = ("Synthetic rectangular clouds on a cloud-free scene, so the hidden optical is known. Land-cover scores "
              "are agreement with Dynamic World weak labels (a pretrained model), not ground truth. One scene and one "
              "mask illustrate the methods; they are not evidence either way. The evaluated numbers are on the "
              "Evaluation page.")

INFERENCE_LOCK = threading.Lock()  # one on-demand inference at a time: the CPU belongs to the training program


@contextlib.contextmanager
def limited_threads(n: int):
    """Cap the threads of an on-demand run (restored afterwards): PyTorch's, and those of numpy and scikit-learn, which the
    multi-date fill runs on. With a thread on every core of a laptop, fast and slow ones, that fill takes twice as long as
    with eight. A library that is not installed needs no cap."""
    n = max(1, int(n))
    try:
        from threadpoolctl import threadpool_limits  # comes with scikit-learn
    except ImportError:
        threadpool_limits = contextlib.nullcontext
    try:
        import torch
    except Exception:  # torch missing: the fake backends in tests or a rule-only install
        with threadpool_limits(n):
            yield
        return
    with threadpool_limits(n):
        old = torch.get_num_threads()
        torch.set_num_threads(n)
        try:
            yield
        finally:
            torch.set_num_threads(old)


# ================================================================ checkpoints
def _patterns(kind: str):
    return MT.FUSION_PATTERNS if kind == "fusion" else MT.CLASSIFIER_PATTERNS


# Plain names for the checkpoint picker, from docs/experiments.md and docs/stageA_results.md. Only the label and the
# group are derived here; which file is the default still comes from the discovery order in dashboard/methods.py.
_UNET_VARIANTS = {"full": "full recipe", "d2": "depth 2", "nomask": "no cloud-mask-aware loss", "nosar": "no radar",
                  "nossim": "no SSIM loss term", "saronly": "radar only (optical zeroed)"}
_EARLY_FUSION = {"e01_crcdnet_v2": "CRCD-Net, revised (run e01)", "e02_unet_d4": "U-Net, depth 4", "e03_unet_d4_nosar": "U-Net, depth 4, no radar",
                 "e04_unet_d3": "U-Net, depth 3", "e05_unet_d2": "U-Net, depth 2", "e06_unet_d4_plain": "U-Net, depth 4, plain loss"}
CLASSIFIER_NAMES = {"c01_p2_saropt": "radar + optical", "c02_p2_optonly": "optical only", "c03_p2_focal": "focal loss",
                    "c04_p2_temporal": "with multi-date features", "c05_p2_storyholdout": "two story sites held out",
                    "c06_p2_balanced": "class-balanced sampling", "c07_p2_stack2": "two other dates stacked",
                    "c08_p2_ftgauss": "fine-tuned on Gaussian fills", "c09_p2_ftfusion": "fine-tuned on CRCD-Net fills"}
STUDY_CLASSIFIER = "c01_p2_saropt"
_LOSSES = {"l1_ssim": "L1 + SSIM", "l1_ssim_sam": "L1 + SSIM + SAM"}

GROUP_STUDY, GROUP_V2 = "The study's model", "Trained after the study"
GROUP_EARLIER, GROUP_FIRST = "Earlier models", "First runs (weights picked on validation)"

# Program M's keep decision (docs/experiments.md section M). None would keep the Stage A winner as the web app's default
# fill. Set 2026-12-28 08:47: the LORO keep rule kept v2 (candidate − Stage A recipe, pooled out of region: seed 0
# +0.126, seed 1 −0.027, mean +0.049 dB ≥ −0.10; logs/postP5/stats/loro_vs_v2_s{0,1}.json). v2 is post hoc and was
# never scored on the test sites; every test score in the app is the Stage A winner's. It applies only when the file
# is offered (finished training) and CRCD_FUSION_CKPT is unset; the Streamlit dashboard's default (dashboard/methods.py)
# is not changed by it.
WEB_DEFAULT_FUSION: Optional[str] = "fusion/weights/postP5/m3_long3k_sardrop_s0.pt"

# The land-cover classifier a comparison starts with. Set 2026-12-29 from docs/experiments.md section T.4: of the four saved
# families scored after the multi-date fill (validation, 25% cloud, mean of 3 seeds) the class-balanced c06 agrees best with
# Dynamic World, 0.709 mIoU against 0.626 for the study's c01, +0.083 [0.009, 0.094] over sites. So it was picked on
# validation; on the test sites the study scored it on clear images, +0.057 over c01, real. After a one-date fill it is worse
# than c01. The Change page uses it as well (section T.13: ahead of c01 on every kind of change, not established over
# sites). The Streamlit dashboard keeps the study's classifier.
WEB_DEFAULT_CLASSIFIER: Optional[str] = "semantics/weights/exp/c06_p2_balanced_s0.pt"
_WEB_DEFAULT_SOURCE = {"fusion": "program_m", "classifier": "section_t"}


def describe_checkpoint(kind: str, path: str) -> Dict[str, str]:
    """``{"label", "group"}`` for a checkpoint path, in plain words; an unknown file keeps its name."""
    name = os.path.splitext(os.path.basename(path))[0]
    m = re.match(r"^(.*)_s(\d+)$", name)
    stem, seed = (m.group(1), m.group(2)) if m else (name, None)
    sd = f", seed {seed}" if seed is not None else ""
    if kind == "fusion":
        if stem == "r2_d5_w64_early__l1_ssim__refine":
            return {"label": f"Final model{sd}", "group": GROUP_STUDY}
        if stem in ("m3_long3k_sardrop", "v2"):
            return {"label": f"Longer training with radar dropout{sd}", "group": GROUP_V2}
        a = re.match(r"^r2_d(\d+)_w(\d+)_(early|late|mid)__(.+?)(__refine)?$", stem)
        if a:
            loss = _LOSSES.get(a.group(4), a.group(4))
            head = ", refine head" if a.group(5) else ""
            return {"label": f"Depth {a.group(1)}, width {a.group(2)}, {a.group(3)} fusion, {loss}{head}{sd}",
                    "group": "The study's other finalists"}
        if stem == "p2_crcdnet":
            return {"label": f"CRCD-Net (first design){sd}", "group": GROUP_EARLIER}
        u = re.match(r"^p2_unet_(.+)$", stem)
        if u:
            return {"label": f"Dual-encoder U-Net, {_UNET_VARIANTS.get(u.group(1), u.group(1))}{sd}",
                    "group": GROUP_EARLIER}
        if stem in _EARLY_FUSION:
            return {"label": _EARLY_FUSION[stem] + sd, "group": GROUP_FIRST}
        if stem == "crcdnet_maskrec":
            return {"label": "CRCD-Net, mask-reconstruction training", "group": GROUP_FIRST}
    else:
        if stem in CLASSIFIER_NAMES:
            group = "The study's classifier" if stem == STUDY_CLASSIFIER else "Other classifiers"
            return {"label": f"Classifier, {CLASSIFIER_NAMES[stem]}{sd}", "group": group}
        if stem == "classifier_dw":
            return {"label": "First classifier (all 25 train sites)", "group": GROUP_FIRST}
    return {"label": name, "group": "Other"}


def checkpoint_options(kind: str, cfg: WebConfig) -> Dict:
    found = MT.discover(_patterns(kind), cfg.root)
    default = MT.default_checkpoint(kind, cfg.root)
    env_var = MT.ENV_FUSION if kind == "fusion" else MT.ENV_CLASSIFIER
    source = "env" if os.environ.get(env_var) else "discovered"
    chosen = WEB_DEFAULT_FUSION if kind == "fusion" else WEB_DEFAULT_CLASSIFIER
    if chosen and chosen in found and source != "env":
        default, source = chosen, _WEB_DEFAULT_SOURCE[kind]
    options = list(found)
    if default and default not in options:
        options.insert(0, default)
    return {"default": default, "options": [{"path": p, "status": MT.checkpoint_status(p, cfg.root),
                                             "name": os.path.splitext(os.path.basename(p))[0],
                                             **describe_checkpoint(kind, p)} for p in options],
            "env_var": env_var,
            # why this is the default: "discovered" (first match of the preference order), "program_m" (the kept v2,
            # WEB_DEFAULT_FUSION), "section_t" (WEB_DEFAULT_CLASSIFIER) or "env" (CRCD_FUSION_CKPT / CRCD_CLASSIFIER_CKPT)
            "default_source": source if default else None}


def resolve_checkpoint(kind: str, requested, cfg: WebConfig) -> Optional[str]:
    opts = checkpoint_options(kind, cfg)
    if requested in (None, "", "default"):
        return opts["default"]
    allowed = [o["path"] for o in opts["options"]]
    if requested not in allowed:
        raise BadRequest(f"unknown {kind} checkpoint; choose one of {allowed or 'none found'}")
    return requested


def _ckpt_sig(path: Optional[str], cfg: WebConfig):
    if not path:
        return None
    full = MT.resolve(path, cfg.root)
    try:
        st = os.stat(full)
        return [path, round(st.st_mtime, 3), st.st_size]
    except OSError:
        return [path, None, None]


SEED = re.compile(r"_s\d+(?=\.pt$)")
KEEP_CLASSIFIED = 16  # scenes, some 4 to 11 MB each


def run_files(ckpt: Optional[str], cfg: WebConfig) -> List[str]:
    """`ckpt` first, then the files beside it that are the same recipe trained from another seed (..._s0.pt, ..._s1.pt)."""
    if not ckpt or not SEED.search(ckpt):
        return [ckpt] if ckpt else []
    folder, name = os.path.split(ckpt)
    beside = sorted(os.path.basename(p) for p in glob.glob(MT.resolve(os.path.join(folder, SEED.sub("_s*", name)), cfg.root)))
    return [ckpt, *(os.path.join(folder, n).replace("\\", "/") for n in beside if n != name and SEED.search(n) and SEED.sub("", n) == SEED.sub("", name))]


def recipe_of(ckpt: str) -> str:
    """What the runs of one recipe have in common: the file without its seed."""
    return SEED.sub("", ckpt)


def load_runs(ckpts: Sequence[Optional[str]], cfg: WebConfig, backends: MT.Backends) -> List[Tuple[str, object]]:
    """[(file, network)] of the classifiers that can be used; without the first there is nothing to show."""
    out = []
    for p in ckpts or [None]:
        clf, msg = MT._cached_load(backends, "classifier", backends.load_classifier, p, cfg.root)
        if clf is None and not out:
            raise Unavailable(f"the trained classifier is unavailable: {msg}")
        if clf is not None:
            out.append((p, clf))
    return out


def classified(cfg: WebConfig, aoi: str, date: str, scene: MT.Scene, runs: Sequence[Tuple[str, object]], backends: MT.Backends) -> np.ndarray:
    """The five class probabilities per pixel of a cloud-free scene, (H, W, 5), averaged over `runs` (load_runs): the runs of
    each recipe first, then the recipes, so that three runs of one count no more than the single run of another. The last
    scenes stay in memory: Change and Provenance ask for the same ones whenever a visitor picks another date. Call it under
    the inference lock."""
    kept = backends.cache.setdefault("classified", OrderedDict())
    key = (aoi, date, source_mtime(cfg, aoi, date, kinds=("S1", "S2")), *(tuple(_ckpt_sig(p, cfg)) for p, _ in runs))
    if key not in kept:
        by: Dict[str, List[np.ndarray]] = {}
        for p, clf in runs:
            by.setdefault(recipe_of(p), []).append(backends.classify(clf, scene.s1, scene.s2, scene.valid, None))
        kept[key] = np.asarray(sum(sum(v) / len(v) for v in by.values()) / len(by), np.float32)
        while len(kept) > KEEP_CLASSIFIED:
            kept.popitem(last=False)
    kept.move_to_end(key)
    return kept[key]


# ================================================================ request
def parse_cloud(cloud, seed) -> tuple:
    """A drawn cloud: (share of the scene, seed of its shape), both checked."""
    try:
        cloud = round(float(cloud), 2)
    except (TypeError, ValueError):
        raise BadRequest("cloud must be a number") from None
    if not (CLOUD_MIN - 1e-9 <= cloud <= CLOUD_MAX + 1e-9):
        raise BadRequest(f"cloud must be between {CLOUD_MIN} and {CLOUD_MAX}")
    if isinstance(seed, bool) or not isinstance(seed, (int, float)) or int(seed) != seed or not 0 <= seed <= SEED_MAX:
        raise BadRequest(f"seed must be an integer in 0..{SEED_MAX}")
    return cloud, int(seed)


def parse_request(body: Dict, cfg: WebConfig) -> Dict:
    if not isinstance(body, dict):
        raise BadRequest("expected a JSON object")
    cloud, seed = parse_cloud(body.get("cloud", CLOUD_DEFAULT), body.get("seed", 0))
    methods = body.get("methods") or list(MT.METHODS)
    if not isinstance(methods, list) or not methods or any(m not in MT.METHODS for m in methods):
        raise BadRequest(f"methods must be a non-empty subset of {list(MT.METHODS)}")
    return {
        "aoi": body.get("aoi"), "date": body.get("date"), "cloud": cloud, "seed": seed,
        "methods": [m for m in MT.METHODS if m in methods],  # canonical order
        "fusion_ckpt": resolve_checkpoint("fusion", body.get("fusion_ckpt"), cfg) if "fusion" in methods else None,
        "classifier_ckpt": resolve_checkpoint("classifier", body.get("classifier_ckpt"), cfg),
    }


# ================================================================ run
def other_scenes(cfg: WebConfig, aoi: str, refs: List[str], scenes: SceneCache, shape) -> List[tuple]:
    """[(date, s1, s2, valid)] of the other dates, in the order of `refs`; a date on another grid is left out."""
    out = []
    for d in refs:
        sc = scenes.load(cfg, aoi, d)
        if sc.valid.shape == shape:
            out.append((d, sc.s1, sc.s2, sc.valid))
    return out


def date_settings(item: Dict, methods: List[str], date: str, check: Optional[str] = None, scored: bool = True) -> Dict:
    """What the cache key and the manifest say about the other dates: which the multi-date fill may see, and which old
    maps the updated map starts from (nothing when neither was asked for, so that a result without them keeps its key)."""
    from fusion.multidate import other_dates

    if "multidate" not in methods and "updated" not in methods:
        return {}
    refs = MT.reference_dates(item["dates"], date, check, scored)
    out = {"multidate": {"v": MULTIDATE_VERSION, "refs": refs}}  # the updated map reads that fill as well
    if "updated" in methods:
        maps = refs if scored else other_dates(item["dates"], date)  # no map is fitted to today's image: the nearest is the best
        out["updated"] = {"v": UPDATED_VERSION, "refs": [d for d in maps if d in item["dw_dates"]]}
    return out


def old_maps(cfg: WebConfig, settings: Dict, aoi: str, date: str, scenes: SceneCache, shape) -> List[tuple]:
    """Dynamic World's maps of the dates that `settings` names, for the updated map."""
    names = settings.get("updated", {}).get("refs", [])
    return MT.old_maps(aoi, date, other_scenes(cfg, aoi, names, scenes, shape), scene_dir(cfg, aoi))


def _scores(row: Dict) -> Dict:
    keep = ("psnr_hidden", "rmse_hidden", "miou_hidden", "agree_hidden", "miou_whole", "iou_hidden", "fractions_hidden")
    return {k: row.get(k) for k in keep}


def sure_settings(methods: Sequence[str], classifier: Optional[str], clouds: str) -> Dict:
    """The numbers behind the doubt pictures, for the cache key: other numbers, other pictures."""
    from semantics import sureness as SU

    got = {m: SU.numbers_for(m, classifier, clouds) for m in methods}
    return {"sure": got} if any(got.values()) else {}


def add_sure(results: Dict[str, Dict], classifier: Optional[str], clouds: str) -> Dict[str, Dict]:
    """Give every finished land-cover map its likelihood of being right, pixel by pixel, where such numbers were measured and
    hold under these clouds, "drawn" or "real" (semantics/sureness.py)."""
    from semantics import sureness as SU

    for m, r in results.items():
        r["sure"] = SU.likelihood(r.get("probs"), m, classifier, clouds) if r["status"] == "ok" else None
    return results


def method_row(r: Dict, images: Dict[str, str], row: Dict, scene: MT.Scene, hide: np.ndarray) -> Dict:
    """One method in a manifest: what it did, its pictures, and its scores (`row` of dashboard/methods.py score)."""
    from fusion.multidate import MARGIN_DB
    from semantics import sureness as SU

    keep = ("method", "label", "status", "message", "classifier", "ckpt", "refs", "near", "covered", "seconds")
    said = r.get("expected")
    return {**{k: r.get(k) for k in keep}, "expected": None if said is None else {"psnr": said, "margin": MARGIN_DB},
            "sure": None if r.get("sure") is None else SU.summary(r["sure"], hide & scene.valid, r["class_map"], scene.labels),
            "images": images, "scores": _scores(row)}


def cloudy_png(cfg: WebConfig, catalog: Catalog, scenes: SceneCache, aoi: str, date: str, cloud, seed,
               mask_fn: Callable = MT.drawn_cloud) -> bytes:
    """The cloudy picture a run with these settings will start from, before it is run (no model, no lock)."""
    catalog.resolve(cfg, aoi, date)  # guard first: test AOIs are refused here
    cloud, seed = parse_cloud(cloud, seed)
    scene = scenes.load(cfg, aoi, date)
    return R.cloudy_png(scene, np.asarray(mask_fn(scene.valid, cloud, seed), bool))


def run_compare(cfg: WebConfig, req: Dict, catalog: Catalog, scenes: SceneCache, backends: MT.Backends,
                mask_fn: Callable = MT.drawn_cloud, lock: threading.Lock = INFERENCE_LOCK) -> Dict:
    item = catalog.resolve(cfg, req["aoi"], req["date"])  # guard first: test AOIs are refused here
    settings = {"aoi": req["aoi"], "date": req["date"], "split": item["split"], "cloud": req["cloud"],
                "seed": req["seed"], "methods": req["methods"], "fusion_ckpt": req["fusion_ckpt"],
                "classifier_ckpt": req["classifier_ckpt"], **date_settings(item, req["methods"], req["date"])}
    key = C.key_of({"v": VERSION, **settings, "fusion_sig": _ckpt_sig(req["fusion_ckpt"], cfg),
                    "clf_sig": _ckpt_sig(req["classifier_ckpt"], cfg), **sure_settings(req["methods"], req["classifier_ckpt"], "drawn")})
    final = os.path.join(C.ensure_dir(cfg.cache_dir, "compare"), key)
    man = C.read_json(os.path.join(final, "manifest.json"))
    if man:
        return {**man, "cached": True}
    with lock:
        man = C.read_json(os.path.join(final, "manifest.json"))  # finished by another request while we waited
        if man:
            return {**man, "cached": True}
        t0 = time.time()
        with limited_threads(cfg.threads):
            scene = scenes.load(cfg, req["aoi"], req["date"])
            hide = np.asarray(mask_fn(scene.valid, req["cloud"], req["seed"]), bool)
            others = other_scenes(cfg, req["aoi"], settings.get("multidate", {}).get("refs", []), scenes, scene.valid.shape)
            results = MT.run_methods(scene.s1, scene.s2, scene.valid, hide, req["methods"], req["fusion_ckpt"],
                                     req["classifier_ckpt"], backends, root=cfg.root, others=others,
                                     old=old_maps(cfg, settings, req["aoi"], req["date"], scenes, scene.valid.shape))
            add_sure(results, req["classifier_ckpt"], "drawn")
        rows = {r["method"]: r for r in MT.score(results, scene.s2, scene.valid, hide, scene.labels)}
        hm = hide & scene.valid
        nvalid = max(int(scene.valid.sum()), 1)
        with C.ResultDir(final) as tmp:
            limits, ref = R.comparison_panels(scene, hide)
            for name, data in ref.items():
                C.write_bytes(os.path.join(tmp, f"{name}.png"), data)
            methods_out: List[Dict] = []
            for m in req["methods"]:
                r = results[m]
                images = {}
                if r["status"] == "ok":
                    for kind, data in R.method_panels(r, scene, hide, limits).items():
                        fn = f"{m}_{kind}.png"
                        C.write_bytes(os.path.join(tmp, fn), data)
                        images[kind] = fn
                methods_out.append(method_row(r, images, rows.get(m, {}), scene, hide))
            label_fr = None
            if scene.labels is not None and hm.any():
                from utils.visualization import class_fractions

                lab = scene.labels.astype(np.int64)
                sel = hm & (lab != 255)
                label_fr = class_fractions(lab, sel) if sel.any() else None
            geotiffs = GT.write_outputs(tmp, os.path.join(scene_dir(cfg, req["aoi"]), f"{req['aoi']}_{req['date']}_S2.tif"),
                                        results, req["methods"], hide, scene.valid, settings)
            man = {
                "key": key, "version": VERSION, "geotiffs": geotiffs,
                "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "settings": settings,
                "scene": {"height": int(hm.shape[0]), "width": int(hm.shape[1]), "bounds": scene.bounds_wgs84,
                          "hidden_fraction": float(hm.sum() / nvalid), "valid_fraction": float(scene.valid.mean()),
                          "has_labels": scene.labels is not None},
                "reference": {k: f"{k}.png" for k in ref},
                "methods": methods_out,
                "label_fractions_hidden": label_fr,
                "elapsed": round(time.time() - t0, 2),
                "disclaimer": DISCLAIMER,
            }
            C.write_json(os.path.join(tmp, "manifest.json"), man)
    return {**C.jsonable(man), "cached": False}
