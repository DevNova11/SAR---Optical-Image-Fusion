"""Gap-filling method comparison for the web app: the logic of ``dashboard/methods.py`` (same checkpoint discovery,
env vars, fills pasted into hidden pixels only, same scores), with results cached on disk under
``web_cache/compare/<key>/`` so a repeated request is instant.

Checkpoints can only be chosen from what discovery finds (plus the env-var default): a client never names an
arbitrary file, because loading a checkpoint unpickles it.
"""
from __future__ import annotations

import contextlib
import datetime
import os
import threading
import time
from typing import Callable, Dict, List, Optional

import numpy as np

from backend.web import cache as C
from backend.web import geotiff as GT
from backend.web import render as R
from backend.web.catalog import BadRequest, Catalog, SceneCache, scene_dir
from backend.web.config import WebConfig
from dashboard import methods as MT

VERSION = 4  # 2: GeoTIFF outputs (fills, land-cover maps, hidden mask) next to the PNGs (2026-12-21); 4: the empty frame
#               of an export is not ground, for the methods, the scores and the pictures (dashboard/methods.py valid_mask, 2026-12-29)
CLOUD_MIN, CLOUD_MAX, CLOUD_DEFAULT = 0.05, 0.60, 0.25
SEED_MAX = 10_000
DISCLAIMER = ("Synthetic rectangular clouds on a cloud-free scene, so the hidden optical is known. Land-cover scores "
              "are agreement with Dynamic World weak labels (a pretrained model), not ground truth. One scene and one "
              "mask illustrate the methods; they are not evidence either way. The evaluated numbers are on the "
              "Evaluation page.")

INFERENCE_LOCK = threading.Lock()  # one on-demand inference at a time: the CPU belongs to the training program


@contextlib.contextmanager
def limited_threads(n: int):
    """Cap torch threads for an on-demand run (restored afterwards). No-op without torch."""
    try:
        import torch
    except Exception:  # torch missing: the fake backends in tests or a rule-only install
        yield
        return
    old = torch.get_num_threads()
    torch.set_num_threads(max(1, int(n)))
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


def describe_checkpoint(kind: str, path: str) -> Dict[str, str]:
    """``{"label", "group"}`` for a checkpoint path, in plain words; an unknown file keeps its name."""
    import re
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
    if kind == "fusion" and WEB_DEFAULT_FUSION and WEB_DEFAULT_FUSION in found and source != "env":
        default, source = WEB_DEFAULT_FUSION, "program_m"
    options = list(found)
    if default and default not in options:
        options.insert(0, default)
    return {"default": default, "options": [{"path": p, "status": MT.checkpoint_status(p, cfg.root),
                                             "name": os.path.splitext(os.path.basename(p))[0],
                                             **describe_checkpoint(kind, p)} for p in options],
            "env_var": env_var,
            # why this is the default: "discovered" (first match of the preference order), "program_m" (the kept v2,
            # WEB_DEFAULT_FUSION) or "env" (CRCD_FUSION_CKPT / CRCD_CLASSIFIER_CKPT)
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


# ================================================================ request
def parse_request(body: Dict, cfg: WebConfig) -> Dict:
    if not isinstance(body, dict):
        raise BadRequest("expected a JSON object")
    try:
        cloud = round(float(body.get("cloud", CLOUD_DEFAULT)), 2)
    except (TypeError, ValueError):
        raise BadRequest("cloud must be a number") from None
    if not (CLOUD_MIN - 1e-9 <= cloud <= CLOUD_MAX + 1e-9):
        raise BadRequest(f"cloud must be between {CLOUD_MIN} and {CLOUD_MAX}")
    seed = body.get("seed", 0)
    if isinstance(seed, bool) or not isinstance(seed, (int, float)) or int(seed) != seed or not 0 <= seed <= SEED_MAX:
        raise BadRequest(f"seed must be an integer in 0..{SEED_MAX}")
    methods = body.get("methods") or list(MT.METHODS)
    if not isinstance(methods, list) or not methods or any(m not in MT.METHODS for m in methods):
        raise BadRequest(f"methods must be a non-empty subset of {list(MT.METHODS)}")
    return {
        "aoi": body.get("aoi"), "date": body.get("date"), "cloud": cloud, "seed": int(seed),
        "methods": [m for m in MT.METHODS if m in methods],  # canonical order
        "fusion_ckpt": resolve_checkpoint("fusion", body.get("fusion_ckpt"), cfg) if "fusion" in methods else None,
        "classifier_ckpt": resolve_checkpoint("classifier", body.get("classifier_ckpt"), cfg),
    }


# ================================================================ run
def _scores(row: Dict) -> Dict:
    keep = ("psnr_hidden", "rmse_hidden", "miou_hidden", "agree_hidden", "miou_whole", "iou_hidden", "fractions_hidden")
    return {k: row.get(k) for k in keep}


def run_compare(cfg: WebConfig, req: Dict, catalog: Catalog, scenes: SceneCache, backends: MT.Backends,
                mask_fn: Callable = MT.make_cloud_mask, lock: threading.Lock = INFERENCE_LOCK) -> Dict:
    item = catalog.resolve(cfg, req["aoi"], req["date"])  # guard first: test AOIs are refused here
    settings = {"aoi": req["aoi"], "date": req["date"], "split": item["split"], "cloud": req["cloud"],
                "seed": req["seed"], "methods": req["methods"], "fusion_ckpt": req["fusion_ckpt"],
                "classifier_ckpt": req["classifier_ckpt"]}
    key = C.key_of({"v": VERSION, **settings, "fusion_sig": _ckpt_sig(req["fusion_ckpt"], cfg),
                    "clf_sig": _ckpt_sig(req["classifier_ckpt"], cfg)})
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
            hide = np.asarray(mask_fn(scene.valid.shape, req["cloud"], req["seed"]), bool)
            results = MT.run_methods(scene.s1, scene.s2, scene.valid, hide, req["methods"], req["fusion_ckpt"],
                                     req["classifier_ckpt"], backends, root=cfg.root)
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
                methods_out.append({"method": m, "label": r["label"], "status": r["status"], "message": r["message"],
                                    "classifier": r.get("classifier"), "ckpt": r.get("ckpt"),
                                    "seconds": r.get("seconds"), "images": images, "scores": _scores(rows.get(m, {}))})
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
