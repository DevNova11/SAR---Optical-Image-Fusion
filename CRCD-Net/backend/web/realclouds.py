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

A live area can also have a cloudy scene without a reference (added 2026-12-29, backend/web/live.py find_newest): its
newest one. The images of the ten days to either side come with it (``near``) and go into the multi-date fill, a clear one
too, so nothing is left to check the fills against: its ``t_ref`` is None, it has no labels, and nothing on it is scored.
What is known about its fill is the fill's own estimate (fusion/multidate.py expected_psnr).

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


NEWEST_DISCLAIMER = ("Live area, outside the study: a real cloud and its shadow, masked from Sentinel-2's own cloud "
                     "probability. Every image of the ten days to either side goes into the multi-date fill, a clear one too, so none "
                     "is left to check the fills against and nothing here is scored. The expected PSNR is that fill's own estimate, "
                     "from how well it matches the ground that is still visible. On validation scenes with 25% drawn cloud it was "
                     "1.1 dB off on average, with an image of the same days (24 scenes) and from earlier dates only (18 scenes). On "
                     "the 24 real cloudy scenes the measured value was 3.0 dB lower, against an image from another day.")


# ================================================================ listing
def root(cfg: WebConfig, aoi: str) -> str:
    """The export folder an AOI's pairs live in: the live areas' own, or the study's."""
    return cfg.live_real if CAT.is_live(aoi) else cfg.real


def _paths(cfg: WebConfig, aoi: str, t: str) -> Dict[str, str]:
    d = root(cfg, aoi)
    out = {k: os.path.join(d, "pairs", f"{aoi}_{t}{SUFFIX[k]}") for k in ("s1", "s2", "ref", "dw")}
    out["mask"] = os.path.join(d, "masks", f"{aoi}_{t}{SUFFIX['mask']}")
    return out


def _near_paths(cfg: WebConfig, aoi: str, t: str) -> Dict[str, str]:
    """An image taken a few days from a cloudy one, and its own cloud mask (data_tools/real_cloud_export.py near_path)."""
    return {k: os.path.join(root(cfg, aoi), "near", f"{aoi}_{t}{SUFFIX[k]}") for k in ("s2", "mask")}


_list_lock = threading.Lock()
_list_cache: Dict[tuple, Dict] = {}


REQUIRED = ("s1", "s2", "mask")  # and "ref" where there is a clear date; Dynamic World is optional: 2 at Madikeri have none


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
        for sub in ("pairs", "masks", "near"):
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


def _ground(s1: np.ndarray, s2: np.ndarray, ref: Optional[np.ndarray], known: np.ndarray) -> tuple:
    """(what the methods may see, what is scored) of one pair; `known`: where the cloud mask says anything."""
    from utils.frame import empty_frame

    seen = MT.valid_mask(s1, s2) & known
    if ref is None:
        return seen, seen.copy()
    scored = seen & (ref != NODATA).all(-1) & np.isfinite(ref).all(-1)
    return seen, scored & ~empty_frame(ref, ref, scored)


SHARES = ("hide", "cloud", "shadow")


def _count_shares(cfg: WebConfig, aoi: str, t: str, checked: bool) -> Dict[str, float]:
    """How much of a scene is hidden, and how much of that is cloud and shadow (the rest is the margin), over the pixels a run
    counts: the page shows them next to a run's own number. The search has them from pixels of 60 m, and takes bright specks
    for cloud that the mask leaves open. Kept on disk until a file changes."""
    p = _paths(cfg, aoi, t)
    use = ("s1", "s2", "mask", *(("ref",) if checked else ()))
    src = [round(os.path.getmtime(p[k]), 3) for k in use]
    path = os.path.join(C.ensure_dir(cfg.cache_dir, "real_layers", aoi, t), "shares.json")
    info = C.read_json(path)
    if not info or info.get("src") != src or info.get("v") != 2:
        s1, s2 = (_read(p[k])[0].astype(np.float32) for k in ("s1", "s2"))
        m = _mask_bands(p["mask"])
        ground = _ground(s1, s2, _read(p["ref"])[0].astype(np.float32) if checked else None, m["hide"] != MASK_NODATA)[1]
        hidden = (m["hide"] == 1) & ground
        cloud = (m["cloud"] == 1) & hidden
        parts = {"hide": hidden, "cloud": cloud, "shadow": (m["shadow"] == 1) & hidden & ~cloud}
        info = {"v": 2, "src": src, **{k: float(parts[k].sum() / max(int(ground.sum()), 1)) for k in SHARES}}
        C.write_json(path, info)
    return {k: info[k] for k in SHARES}


def shares(cfg: WebConfig, aoi: str, t: str, checked: bool, told: Dict) -> Dict[str, Optional[float]]:
    """`_count_shares`, or what the search said (`told`) of files that cannot be read: a run will say what is wrong with them."""
    try:
        return _count_shares(cfg, aoi, t, checked)
    except Exception:
        return {k: told.get(k) for k in SHARES}


def near_hide(cfg: WebConfig, aoi: str, t: str, told: Optional[float]) -> Optional[float]:
    """The share of an image of the same days that its own mask hides; what the search said where that cannot be read."""
    try:
        m = _mask_bands(_near_paths(cfg, aoi, t)["mask"])["hide"]
        return float((m[m != MASK_NODATA] == 1).mean()) if (m != MASK_NODATA).any() else told
    except Exception:
        return told


def list_pairs(cfg: WebConfig, catalog: Catalog) -> Dict[str, List[Dict]]:
    """aoi -> [{t, t_ref, gap_days, hide, cloud, shadow, labels, near, radar}] for the train/val sites in the catalogue, and the
    live areas (from their own manifest), whose cloudy, clear, radar and mask files exist (``labels``: a usable
    Dynamic World export; ``radar``: the days its radar image was taken; ``t_ref`` None: a live area's newest scene, with
    the images of the same days as ``near``: [{t, hide}], the clearest first). Test sites are dropped even if a file named
    after one appeared (fail closed, like the catalogue); a study site in the live manifest, or a live area in the study's,
    is ignored."""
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
            files, checked = _paths(cfg, aoi, t), bool(p.get("t_ref"))
            if not all(os.path.isfile(files[k]) for k in (*REQUIRED, *(["ref"] if checked else []))):
                continue
            if not checked and not CAT.is_live(aoi):  # every scene of the study has its clear date
                continue
            rows.append({"t": t, "t_ref": p.get("t_ref") or None, "gap_days": p.get("gap_days") if checked else None,
                         **shares(cfg, aoi, t, checked, p.get("cloudy") or {}),
                         "labels": checked and _has_labels(files["dw"]), "radar": p.get("s1_dates") or [],
                         "near": [{"t": n["date"], "hide": near_hide(cfg, aoi, n["date"], n["hide"])}
                                  for n in (() if checked else p.get("near") or ())
                                  if all(os.path.isfile(f) for f in _near_paths(cfg, aoi, n["date"]).values())]})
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


def _mask_bands(path: str) -> Dict[str, np.ndarray]:
    m, names, _ = _read(path)
    if not names or any(n is None for n in names):
        names = MASK_BANDS
    return {n: m[..., i] for i, n in enumerate(names)}


def load_near(cfg: WebConfig, aoi: str, dates: List[str], shape) -> List[tuple]:
    """[(date, s2, where it shows the ground)] of the images taken a few days from a cloudy one, in the order of `dates`."""
    from utils.frame import empty_frame

    out = []
    for d in dates:
        p = _near_paths(cfg, aoi, d)
        s2, hide = _read(p["s2"])[0].astype(np.float32), _mask_bands(p["mask"])["hide"]
        if s2.shape[:2] != shape or hide.shape != shape:
            raise BadRequest(f"the image of {d} is on a different grid from the scene")
        seen = (s2 != NODATA).all(-1) & np.isfinite(s2).all(-1)
        out.append((d, s2, seen & ~empty_frame(s2, s2, seen) & (hide == 0)))  # 0 is open ground, 1 cloud or shadow, 255 no data
    return out


def load_pair(cfg: WebConfig, aoi: str, t: str, checked: bool = True) -> Dict:
    """One real pair, the same arrays as evaluation/real_cloud_eval.load_pair_items builds for it, except that the empty
    frame around the exports is not ground here (dashboard/methods.py valid_mask). Of a scene that is not `checked` the
    clear image stays shut even if an older search left one (it goes into the fill now): `target` and `labels` are None."""
    from semantics.dw_labels import load_dw_labels
    from validate_export import validate_geotiff_pair

    p = _paths(cfg, aoi, t)
    validate_geotiff_pair(p["s1"], p["s2"])
    s1 = _read(p["s1"])[0].astype(np.float32)
    s2 = _read(p["s2"])[0].astype(np.float32)
    ref, tags = None, {}
    if checked and os.path.isfile(p["ref"]):
        validate_geotiff_pair(p["s2"], p["ref"])  # same CRS / transform / shape, sane nodata
        ref, _, tags = _read(p["ref"])
        ref = ref.astype(np.float32)
    m = _mask_bands(p["mask"])
    hide, cloud, shadow = m["hide"] == 1, m["cloud"] == 1, m["shadow"] == 1
    if hide.shape != s2.shape[:2]:
        raise BadRequest("the cloud mask is on a different grid from the scene")
    valid_in, valid = _ground(s1, s2, ref, m["hide"] != MASK_NODATA)
    lab = load_dw_labels(aoi, t, os.path.dirname(p["dw"]), valid=valid) if ref is not None and os.path.isfile(p["dw"]) else None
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
    """PNG path of one real-pair layer (all are rendered together on the first request and cached until the exports
    change); None when the layer does not exist (no clear image, or no Dynamic World labels). `near-<date>` is an image
    of the same days, in the stretch of the cloudy one."""
    catalog.resolve(cfg, aoi)  # test sites: 403 before anything is read
    CAT.check_date(t)
    row = next((r for r in list_pairs(cfg, catalog).get(aoi, []) if r["t"] == t), None)
    near = [n["t"] for n in row["near"]] if row else []
    if layer not in LAYERS and layer not in [f"near-{day}" for day in near]:
        raise NotFound(f"unknown layer; choose one of {list(LAYERS)}")
    if row is None:
        raise NotFound("no real cloudy scene for this site on that date")
    sources = [*_paths(cfg, aoi, t).values(), *(f for day in near for f in _near_paths(cfg, aoi, day).values())]
    src = max(os.path.getmtime(f) for f in sources if os.path.isfile(f))
    d = C.ensure_dir(cfg.cache_dir, "real_layers", aoi, t)
    stamp = os.path.join(d, "rendered.json")
    with _layer_lock:
        info = C.read_json(stamp)
        if not info or info.get("src") != src or info.get("v") != VERSION:
            from utils import visualization as V

            pair = (loader or load_pair)(cfg, aoi, t, bool(row["t_ref"]))
            limits, ref = reference_panels(pair)
            names = {"cloudy": "input_cloudy", "clear": "true_optical", "mask": "cloud_mask", "labels": "labels"}
            pngs = {k: ref[v] for k, v in names.items() if v in ref}
            pngs["radar"] = R.to_png(R.sar_false_color(pair["s1"], pair["valid_in"]), pair["valid_in"])
            for day, s2, _ in load_near(cfg, aoi, near, pair["valid_in"].shape):
                pngs[f"near-{day}"] = R.to_png(V.s2_to_rgb(s2, limits, pair["valid_in"]), pair["valid_in"])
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
    clear = pair["target"]
    ground = [pair["s2_in"][valid_in & ~pair["hide"]]] + ([] if clear is None else [clear[valid]])
    limits = V.stretch_limits(np.concatenate(ground)[None])
    cloud_rgb = np.full(hm.shape + (3,), 0.22, np.float32)  # the ~100 m margin the export adds around both: dark grey
    cloud_rgb[pair["shadow"]] = 0.55  # shadow grey
    cloud_rgb[pair["cloud"]] = 1.0  # cloud white
    out = {
        "input_cloudy": R.to_png(V.s2_to_rgb(pair["s2_in"], limits, valid_in), valid_in),
        "cloud_mask": R.to_png(cloud_rgb, pair["hide"] & valid_in),
    }
    if clear is not None:
        out["true_optical"] = R.to_png(V.s2_to_rgb(clear, limits, valid), valid)
    if pair["labels"] is not None:
        out["labels"] = R.to_png(V.class_map_to_rgb(pair["labels"], mask=valid), R.labelled(pair["labels"], valid))
    return limits, out


def run_real(cfg: WebConfig, req: Dict, catalog: Catalog, backends: MT.Backends,
             lock: threading.Lock = CMP.INFERENCE_LOCK, loader: Callable = load_pair,
             scenes: Optional[CAT.SceneCache] = None) -> Dict:
    aoi, t = req["aoi"], req["t"]
    item = catalog.resolve(cfg, aoi)  # guard first: a test AOI is refused (403) before anything is read
    CAT.check_date(t)
    pairs = {r["t"]: r for r in list_pairs(cfg, catalog).get(aoi, [])}
    if t not in pairs:
        raise NotFound("no real cloudy scene for this site on that date")
    settings = {"mode": "real", "aoi": aoi, "date": t, "t_ref": pairs[t]["t_ref"], "split": item["split"],
                "methods": req["methods"], "fusion_ckpt": req["fusion_ckpt"], "classifier_ckpt": req["classifier_ckpt"],
                **CMP.date_settings(item, req["methods"], t, pairs[t]["t_ref"], scored=bool(pairs[t]["t_ref"]))}
    near = [n["t"] for n in pairs[t]["near"]] if "multidate" in settings else []
    if near:
        settings["multidate"]["near"] = near
    files = _paths(cfg, aoi, t)
    read = [*files.values(), *(f for d in near for f in _near_paths(cfg, aoi, d).values())]
    key = C.key_of({"v": VERSION, **settings, "fusion_sig": CMP._ckpt_sig(req["fusion_ckpt"], cfg),
                    "clf_sig": CMP._ckpt_sig(req["classifier_ckpt"], cfg),
                    "files": [round(os.path.getmtime(f), 3) if os.path.isfile(f) else None for f in read],
                    **CMP.sure_settings(req["methods"], req["classifier_ckpt"], "real")})
    final = os.path.join(C.ensure_dir(cfg.cache_dir, "compare"), key)
    man = C.read_json(os.path.join(final, "manifest.json"))
    if man:
        return {**man, "cached": True}
    with lock:
        man = C.read_json(os.path.join(final, "manifest.json"))
        if man:
            return {**man, "cached": True}
        t0 = time.time()
        pair = loader(cfg, aoi, t, bool(pairs[t]["t_ref"]))
        with CMP.limited_threads(cfg.threads):
            shape, scenes = pair["valid"].shape, scenes or CAT.SceneCache()
            same_days = load_near(cfg, aoi, near, shape)
            results = MT.run_methods(pair["s1"], pair["s2_in"], pair["valid_in"], pair["hide"], req["methods"],
                                     req["fusion_ckpt"], req["classifier_ckpt"], backends, root=cfg.root,
                                     others=CMP.other_scenes(cfg, aoi, settings.get("multidate", {}).get("refs", []), scenes, shape),
                                     old=CMP.old_maps(cfg, settings, aoi, t, scenes, shape), near=same_days)
            CMP.add_sure(results, req["classifier_ckpt"], "real")
        valid, hide = pair["valid"], pair["hide"]
        hm = hide & valid
        rows = {r["method"]: r for r in MT.score(results, pair["target"], valid, hide, pair["labels"])}
        scene = MT.Scene(aoi, t, pair["s1"], pair["s2_in"] if pair["target"] is None else pair["target"], valid, pair["labels"], pair["bounds"])
        nh = max(int(hm.sum()), 1)
        real = {"t": t, "t_ref": pair["t_ref"] or pairs[t]["t_ref"],
                "gap_days": pair["gap_days"] if pair["gap_days"] is not None else pairs[t]["gap_days"],
                "cloud_share_hidden": float((pair["cloud"] & hm).sum() / nh),
                "shadow_share_hidden": float((pair["shadow"] & ~pair["cloud"] & hm).sum() / nh),
                "margin_share_hidden": float((hm & ~pair["cloud"] & ~pair["shadow"]).sum() / nh),
                "visible_floor_psnr": None if pair["target"] is None else _psnr(pair["s2_in"], pair["target"], ~hide & valid),
                "near": [{**n, "shows": float((ok & hm).sum() / nh)} for n, (_, _, ok) in zip(pairs[t]["near"], same_days)],
                "near_shown": float((np.logical_or.reduce([ok for _, _, ok in same_days]) & hm).sum() / nh) if same_days else None}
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
                methods_out.append(CMP.method_row(r, images, rows.get(m, {}), scene, hide))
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
                "disclaimer": NEWEST_DISCLAIMER if not pairs[t]["t_ref"] else LIVE_DISCLAIMER if item["split"] == "live" else DISCLAIMER,
            }
            C.write_json(os.path.join(tmp, "manifest.json"), man)
    return {**C.jsonable(man), "cached": False}
