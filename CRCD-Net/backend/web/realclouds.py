"""Real clouds for the Explorer (added 2026-12-20): fill a REAL cloud and its shadow, not a synthetic rectangle.

The cloudy/clear pairs come from ``data_tools/real_cloud_export.py`` (``data/real_clouds/``, untracked; manifest dated
2026-12-07; up to 4 pairs per validation site, never a test site). For a site and a cloudy date t:

  input      the cloudy Sentinel-2 acquisition at t (not cloud-masked) and Sentinel-1 near t;
  mask       the real cloud + shadow mask at t (Sentinel-2 cloud probability and shadow projection), opened by 2 px
             and widened by ~100 m (data_tools/real_cloud_export.py): the margin is hidden and scored too;
  reference  the nearest clear acquisition t_ref, within 15 days. It is a DIFFERENT image: real change, crop
             growth, illumination and haze between t and t_ref count as error for every method. So compare methods
             with each other, not with the synthetic-cloud numbers. ``visible_floor_psnr`` says how far apart the
             two dates are on the pixels the cloud did not cover;
  labels     Dynamic World at t_ref (weak labels from a pretrained model, not ground truth).
  radar      Sentinel-1 within 6 days of t (12 at most): a 1-3 scene median, not the training's +/-45-day composite.

The methods are the Explorer's (``dashboard/methods.py`` run_methods / score), so the Gaussian fill, the fusion fill
and the no-fill classifier are exactly what the synthetic comparison runs. Results are cached like a comparison
(``web_cache/compare/<key>/``), so the same image and ZIP routes serve them. This is what ``evaluation/
real_cloud_eval.py --mode pairs`` scores over all 24 pairs (claims R1, R5); one scene here is an illustration.
"""
from __future__ import annotations

import datetime
import json
import os
import threading
import time
from typing import Callable, Dict, List, Optional

import numpy as np

from backend.web import cache as C
from backend.web import catalog as CAT
from backend.web import compare as CMP
from backend.web import geotiff as GT
from backend.web import render as R
from backend.web.catalog import BadRequest, Catalog, NotFound
from backend.web.config import WebConfig
from dashboard import methods as MT

VERSION = 6  # 2: the mask margin is drawn and counted apart (2026-12-20); 3: GeoTIFF outputs (2026-12-21); 6: the empty
#               frame of an export is not ground (dashboard/methods.py valid_mask), one stretch over both dates (2026-12-29)
# Live areas (2026-12-21) have their own pairs under cfg.live_real, exported on request from the Any area page with
# the same tool and rules (backend/web/live.py find_real_pairs); they are outside the study and are never evidence.
NODATA = -9999.0
MASK_NODATA = 255
MASK_BANDS = ["cloud_prob", "cloud", "shadow", "hide", "scl"]  # = data_tools/real_cloud_export.MASK_BANDS
SUFFIX = {"mask": "_CLOUD.tif", "s1": "_S1.tif", "s2": "_S2.tif", "ref": "_S2REF.tif", "dw": "_DW.tif"}
DISCLAIMER = ("A real cloud and its shadow, masked from Sentinel-2's own cloud probability. The reference is the nearest "
              "clear acquisition, a different image taken some days apart, so real change, crop growth and haze between "
              "the two dates count as error for every method: compare the methods with each other, not with the "
              "synthetic-cloud scores. Land-cover scores are agreement with Dynamic World weak labels, not ground truth. "
              "One scene is an illustration; the 24 real pairs are scored together on the Evaluation page (claims R1, R5).")
LIVE_DISCLAIMER = ("Live area, outside the study: a real cloud and its shadow, masked from Sentinel-2's own cloud "
                   "probability, filled by models that never saw this place. The reference is the nearest clear "
                   "acquisition, a different image taken some days apart, so real change, crop growth and haze between "
                   "the two dates count as error for every method. Land-cover scores are agreement with Dynamic World "
                   "weak labels, not ground truth. One scene is an illustration, not evidence about the models.")


# ================================================================ listing
def root(cfg: WebConfig, aoi: str) -> str:
    """The export folder an AOI's pairs live in: the live areas' own, or the study's."""
    return cfg.live_real if CAT.is_live(aoi) else cfg.real


def _paths(cfg: WebConfig, aoi: str, t: str) -> Dict[str, str]:
    d = root(cfg, aoi)
    out = {k: os.path.join(d, "pairs", f"{aoi}_{t}{SUFFIX[k]}") for k in ("s1", "s2", "ref", "dw")}
    out["mask"] = os.path.join(d, "masks", f"{aoi}_{t}{SUFFIX['mask']}")
    return out


_list_lock = threading.Lock()
_list_cache: Dict[tuple, Dict] = {}


REQUIRED = ("s1", "s2", "ref", "mask")  # Dynamic World is optional: 2 clear dates at Madikeri have no DW image


def _has_labels(path: str) -> bool:
    """True when the Dynamic World export exists and labels at least one pixel (some exports are all nodata)."""
    if not os.path.isfile(path):
        return False
    import rasterio

    with rasterio.open(path) as src:
        return bool((src.read() != 255).any())


def _stamp(cfg: WebConfig) -> tuple:
    """Changes whenever an export file is added, removed or rewritten (a few hundred stat calls: well under 10 ms)."""
    out = []
    for base in (cfg.real, cfg.live_real):
        for sub in ("pairs", "masks"):
            d = os.path.join(base, sub)
            try:
                out += [(d, e.name, e.stat().st_mtime) for e in os.scandir(d) if e.is_file()]
            except OSError:
                pass
    return tuple(sorted(out))


def _manifest_stamp(path: str):
    try:
        return os.path.getmtime(path)
    except OSError:
        return None


def _read_manifest(path: str) -> Dict:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def list_pairs(cfg: WebConfig, catalog: Catalog) -> Dict[str, List[Dict]]:
    """aoi -> [{t, t_ref, gap_days, hide, cloud, shadow, labels}] for the train/val sites in the catalogue, and the
    live areas (from their own manifest), whose cloudy, clear, radar and mask files exist (``labels``: a usable
    Dynamic World export). Test sites are dropped even if a file named after one appeared (fail closed, like the
    catalogue); a study site in the live manifest, or a live area in the study's, is ignored."""
    study_p, live_p = os.path.join(cfg.real, "manifest.json"), os.path.join(cfg.live_real, "manifest.json")
    key = (_manifest_stamp(study_p), _manifest_stamp(live_p), cfg.real, cfg.live_real, cfg.splits_path, _stamp(cfg))
    if key[0] is None and key[1] is None:
        return {}
    with _list_lock:
        if key in _list_cache:
            return _list_cache[key]
    items = catalog.items(cfg)
    out: Dict[str, List[Dict]] = {}
    entries = [(aoi, a, ("train", "val")) for aoi, a in (_read_manifest(study_p).get("aois") or {}).items()]
    entries += [(aoi, a, ("live",)) for aoi, a in (_read_manifest(live_p).get("aois") or {}).items()]
    for aoi, a, splits in sorted(entries, key=lambda e: e[0]):
        if CAT.is_test(aoi, cfg) or aoi not in items or items[aoi].get("split") not in splits:
            continue
        rows = []
        for t, p in sorted((a.get("pairs") or {}).items()):
            files = _paths(cfg, aoi, t)
            if not all(os.path.isfile(files[k]) for k in REQUIRED):
                continue
            cl = p.get("cloudy") or {}
            rows.append({"t": t, "t_ref": p.get("t_ref"), "gap_days": p.get("gap_days"),
                         "hide": cl.get("hide"), "cloud": cl.get("cloud"), "shadow": cl.get("shadow"),
                         "labels": _has_labels(files["dw"])})
        if rows:
            out[aoi] = rows
    with _list_lock:
        _list_cache.clear()
        _list_cache[key] = out
    return out


# ================================================================ loading one pair
def _read(path: str):
    import rasterio

    with rasterio.open(path) as src:
        return np.moveaxis(src.read(), 0, -1), list(src.descriptions or ()), src.tags()


def load_pair(cfg: WebConfig, aoi: str, t: str) -> Dict:
    """One real pair, the same arrays as evaluation/real_cloud_eval.load_pair_items builds for it, except that the empty
    frame around the exports is not ground here (dashboard/methods.py valid_mask)."""
    from semantics.dw_labels import load_dw_labels
    from utils.frame import empty_frame
    from validate_export import validate_geotiff_pair

    p = _paths(cfg, aoi, t)
    validate_geotiff_pair(p["s1"], p["s2"])
    validate_geotiff_pair(p["s2"], p["ref"])  # same CRS / transform / shape, sane nodata
    s1 = _read(p["s1"])[0].astype(np.float32)
    s2 = _read(p["s2"])[0].astype(np.float32)
    ref, _, tags = _read(p["ref"])
    ref = ref.astype(np.float32)
    m, names, _ = _read(p["mask"])
    if not names or any(n is None for n in names):
        names = list(MASK_BANDS)
    band = lambda n: m[..., names.index(n)]  # noqa: E731
    hide, cloud, shadow = band("hide") == 1, band("cloud") == 1, band("shadow") == 1
    mask_valid = band("hide") != MASK_NODATA
    if hide.shape != s2.shape[:2]:
        raise BadRequest("the cloud mask is on a different grid from the scene")
    valid_in = MT.valid_mask(s1, s2) & mask_valid  # what the methods may see
    valid = valid_in & (ref != NODATA).all(-1) & np.isfinite(ref).all(-1)
    valid &= ~empty_frame(ref, ref, valid)  # what is scored
    lab = load_dw_labels(aoi, t, os.path.dirname(p["dw"]), valid=valid) if os.path.isfile(p["dw"]) else None
    if lab is not None and not (lab[0] != 255).any():  # some exports have no Dynamic World image at t_ref
        lab = None
    try:
        from dashboard.leaflet_map import bounds_from_geotiff

        bounds = bounds_from_geotiff(p["s2"])
    except Exception:
        bounds = None

    def tag(k, cast=str):
        try:
            return cast(tags[k]) if k in tags and tags[k] not in ("", "None") else None
        except (TypeError, ValueError):
            return None

    return {"s1": s1, "s2_in": s2, "target": ref, "valid_in": valid_in, "valid": valid, "hide": hide, "cloud": cloud,
            "shadow": shadow, "labels": None if lab is None else lab[0], "bounds": bounds,
            "t_ref": tag("t_ref"), "gap_days": tag("gap_days", int)}


# ================================================================ map layers (before a run)
LAYERS = {
    "cloudy": "Sentinel-2 true colour on the cloudy date (the input; same stretch as the clear reference)",
    "clear": "Sentinel-2 true colour of the nearest clear date (the reference)",
    "radar": "Sentinel-1 radar near the cloudy date (VV, VH, VV-VH): sees through cloud",
    "mask": "Real cloud (white), shadow (grey) and the margin around them (dark grey) on the cloudy date",
    "labels": "Dynamic World labels of the clear date, merged to 5 classes (weak labels)",
}
_layer_lock = threading.Lock()


def layer_path(cfg: WebConfig, catalog: Catalog, aoi: str, t: str, layer: str,
               loader: Callable = None) -> Optional[str]:
    """PNG path of one real-pair layer (all five are rendered together on the first request and cached until the
    exports change); None when the layer does not exist (no Dynamic World labels)."""
    catalog.resolve(cfg, aoi)  # test sites: 403 before anything is read
    CAT.check_date(t)
    if layer not in LAYERS:
        raise NotFound(f"unknown layer; choose one of {list(LAYERS)}")
    if t not in {r["t"] for r in list_pairs(cfg, catalog).get(aoi, [])}:
        raise NotFound("no real cloudy scene for this site on that date")
    src = max(os.path.getmtime(f) for f in _paths(cfg, aoi, t).values() if os.path.isfile(f))
    d = C.ensure_dir(cfg.cache_dir, "real_layers", aoi, t)
    stamp = os.path.join(d, "rendered.json")
    with _layer_lock:
        info = C.read_json(stamp)
        if not info or info.get("src") != src or info.get("v") != VERSION:
            pair = (loader or load_pair)(cfg, aoi, t)
            _, ref = reference_panels(pair)
            pngs = {"cloudy": ref["input_cloudy"], "clear": ref["true_optical"], "mask": ref["cloud_mask"],
                    "radar": R.to_png(R.sar_false_color(pair["s1"], pair["valid_in"]), pair["valid_in"])}
            if "labels" in ref:
                pngs["labels"] = ref["labels"]
            for k, data in pngs.items():
                C.write_bytes(os.path.join(d, f"{k}.png"), data)
            info = {"v": VERSION, "src": src, "layers": sorted(pngs)}
            C.write_json(stamp, info)
    return os.path.join(d, f"{layer}.png") if layer in info["layers"] else None


# ================================================================ request / run
def parse_request(body: Dict, cfg: WebConfig) -> Dict:
    if not isinstance(body, dict):
        raise BadRequest("expected a JSON object")
    methods = body.get("methods") or list(MT.METHODS)
    if not isinstance(methods, list) or not methods or any(m not in MT.METHODS for m in methods):
        raise BadRequest(f"methods must be a non-empty subset of {list(MT.METHODS)}")
    return {
        "aoi": body.get("aoi"), "t": body.get("t"),
        "methods": [m for m in MT.METHODS if m in methods],
        "fusion_ckpt": CMP.resolve_checkpoint("fusion", body.get("fusion_ckpt"), cfg) if "fusion" in methods else None,
        "classifier_ckpt": CMP.resolve_checkpoint("classifier", body.get("classifier_ckpt"), cfg),
    }


def _psnr(a: np.ndarray, b: np.ndarray, m: np.ndarray) -> Optional[float]:
    if m.sum() < 100:
        return None
    mse = float(((np.clip(a, 0, MT.S2_SCALE) - np.clip(b, 0, MT.S2_SCALE)) ** 2).mean(-1)[m].mean())
    return float(10 * np.log10(MT.S2_SCALE ** 2 / mse)) if mse > 0 else None


def reference_panels(pair: Dict):
    """Optical panels share ONE stretch, over the clear image and the ground the cloud left visible: a dark fill looks
    dark, the cloud looks bright, and neither date is clipped where haze or glint set the two apart."""
    from utils import visualization as V

    valid, valid_in, hm = pair["valid"], pair["valid_in"], pair["hide"] & pair["valid"]
    ground = np.concatenate([pair["target"][valid], pair["s2_in"][valid_in & ~pair["hide"]]])
    limits = V.stretch_limits(ground[None])
    cloud_rgb = np.full(hm.shape + (3,), 0.22, np.float32)  # the ~100 m margin the export adds around both: dark grey
    cloud_rgb[pair["shadow"]] = 0.55  # shadow grey
    cloud_rgb[pair["cloud"]] = 1.0  # cloud white
    out = {
        "true_optical": R.to_png(V.s2_to_rgb(pair["target"], limits, valid), valid),
        "input_cloudy": R.to_png(V.s2_to_rgb(pair["s2_in"], limits, valid_in), valid_in),
        "cloud_mask": R.to_png(cloud_rgb, pair["hide"] & valid_in),
    }
    if pair["labels"] is not None:
        out["labels"] = R.to_png(V.class_map_to_rgb(pair["labels"], mask=valid), R.labelled(pair["labels"], valid))
    return limits, out


def run_real(cfg: WebConfig, req: Dict, catalog: Catalog, backends: MT.Backends,
             lock: threading.Lock = CMP.INFERENCE_LOCK, loader: Callable = load_pair) -> Dict:
    aoi, t = req["aoi"], req["t"]
    item = catalog.resolve(cfg, aoi)  # guard first: a test AOI is refused (403) before anything is read
    CAT.check_date(t)
    pairs = {r["t"]: r for r in list_pairs(cfg, catalog).get(aoi, [])}
    if t not in pairs:
        raise NotFound("no real cloudy scene for this site on that date")
    settings = {"mode": "real", "aoi": aoi, "date": t, "t_ref": pairs[t]["t_ref"], "split": item["split"],
                "methods": req["methods"], "fusion_ckpt": req["fusion_ckpt"], "classifier_ckpt": req["classifier_ckpt"]}
    files = _paths(cfg, aoi, t)
    key = C.key_of({"v": VERSION, **settings, "fusion_sig": CMP._ckpt_sig(req["fusion_ckpt"], cfg),
                    "clf_sig": CMP._ckpt_sig(req["classifier_ckpt"], cfg),
                    "files": [round(os.path.getmtime(f), 3) if os.path.isfile(f) else None for f in files.values()]})
    final = os.path.join(C.ensure_dir(cfg.cache_dir, "compare"), key)
    man = C.read_json(os.path.join(final, "manifest.json"))
    if man:
        return {**man, "cached": True}
    with lock:
        man = C.read_json(os.path.join(final, "manifest.json"))
        if man:
            return {**man, "cached": True}
        t0 = time.time()
        pair = loader(cfg, aoi, t)
        with CMP.limited_threads(cfg.threads):
            results = MT.run_methods(pair["s1"], pair["s2_in"], pair["valid_in"], pair["hide"], req["methods"],
                                     req["fusion_ckpt"], req["classifier_ckpt"], backends, root=cfg.root)
        valid, hide = pair["valid"], pair["hide"]
        hm = hide & valid
        rows = {r["method"]: r for r in MT.score(results, pair["target"], valid, hide, pair["labels"])}
        scene = MT.Scene(aoi, t, pair["s1"], pair["target"], valid, pair["labels"], pair["bounds"])
        nh = max(int(hm.sum()), 1)
        real = {"t": t, "t_ref": pair["t_ref"] or pairs[t]["t_ref"],
                "gap_days": pair["gap_days"] if pair["gap_days"] is not None else pairs[t]["gap_days"],
                "cloud_share_hidden": float((pair["cloud"] & hm).sum() / nh),
                "shadow_share_hidden": float((pair["shadow"] & ~pair["cloud"] & hm).sum() / nh),
                "margin_share_hidden": float((hm & ~pair["cloud"] & ~pair["shadow"]).sum() / nh),
                "visible_floor_psnr": _psnr(pair["s2_in"], pair["target"], ~hide & valid)}
        with C.ResultDir(final) as tmp:
            limits, ref = reference_panels(pair)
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
                                    "seconds": r.get("seconds"), "images": images, "scores": CMP._scores(rows.get(m, {}))})
            label_fr = None
            if pair["labels"] is not None and hm.any():
                from utils.visualization import class_fractions

                lab = pair["labels"].astype(np.int64)
                sel = hm & (lab != 255)
                label_fr = class_fractions(lab, sel) if sel.any() else None
            geotiffs = GT.write_outputs(tmp, files["s2"], results, req["methods"], hide, pair["valid_in"], settings)
            man = {
                "key": key, "version": VERSION, "mode": "real", "geotiffs": geotiffs,
                "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "settings": settings,
                "scene": {"height": int(hm.shape[0]), "width": int(hm.shape[1]), "bounds": pair["bounds"],
                          "hidden_fraction": float(hm.sum() / max(int(valid.sum()), 1)),
                          "valid_fraction": float(valid.mean()), "has_labels": pair["labels"] is not None},
                "real": real,
                "reference": {k: f"{k}.png" for k in ref},
                "methods": methods_out,
                "label_fractions_hidden": label_fr,
                "elapsed": round(time.time() - t0, 2),
                "disclaimer": LIVE_DISCLAIMER if item["split"] == "live" else DISCLAIMER,
            }
            C.write_json(os.path.join(tmp, "manifest.json"), man)
    return {**C.jsonable(man), "cached": False}
