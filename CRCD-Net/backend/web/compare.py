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
from backend.web import render as R
from backend.web.catalog import BadRequest, Catalog, SceneCache
from backend.web.config import WebConfig
from dashboard import methods as MT

VERSION = 1
CLOUD_MIN, CLOUD_MAX, CLOUD_DEFAULT = 0.05, 0.60, 0.25
SEED_MAX = 10_000
DISCLAIMER = ("Synthetic rectangular clouds on a cloud-free scene, so the hidden optical is known. Land-cover scores "
              "are agreement with Dynamic World weak labels (a pretrained model), not ground truth. One scene and one "
              "mask illustrate the methods; they are not evidence either way. The evaluated numbers are on the "
              "Results page.")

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


def checkpoint_options(kind: str, cfg: WebConfig) -> Dict:
    found = MT.discover(_patterns(kind), cfg.root)
    default = MT.default_checkpoint(kind, cfg.root)
    options = list(found)
    if default and default not in options:
        options.insert(0, default)
    return {"default": default, "options": [{"path": p, "status": MT.checkpoint_status(p, cfg.root),
                                             "name": os.path.splitext(os.path.basename(p))[0]} for p in options],
            "env_var": MT.ENV_FUSION if kind == "fusion" else MT.ENV_CLASSIFIER}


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
            man = {
                "key": key, "version": VERSION,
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
