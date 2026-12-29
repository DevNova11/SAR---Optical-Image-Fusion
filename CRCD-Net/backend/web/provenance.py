"""Multi-date change provenance and early-warning screening for the web app, cached under
``web_cache/provenance/<key>/``.

It runs ``run_provenance_pipeline`` (the August console's engine) on a site's **real** cached dates only:
    - every requested date must be in the catalogue (so its S1 and S2 GeoTIFFs exist and no live Earth Engine call
      or interpolated date can happen); a run that still reports an interpolated date is refused;
    - test-split AOIs are refused by the catalogue guard before anything runs.

What the engine is, said plainly (and repeated in every response): the land-cover maps come from the hand-set
NDVI / SAR rule classifier (``semantics/land_cover_classifier.py``), not the trained classifier; the fusion weights
are hand-built reliability maps (``fusion/reliability_fusion.py``), not the trained fusion model; persistence,
sensor evidence, confidence and priority are rule-based scores. None of it was evaluated against a reference, so
its output is screening, not a measured result.

The "fused" frame is the engine's reliability blend of standardised SAR and optical, min-max scaled per band: a
representation for the rule classifier, not a gap-fill and not in reflectance units, so it gets its own stretch.

The maps are re-drawn here with the web app's palettes (one ordinal ramp per level map, names in the legend), with
unchanged pixels transparent so a map can sit over the optical image.
"""
from __future__ import annotations

import datetime
import os
import threading
import time
from typing import Callable, Dict, List, Optional, Sequence

import numpy as np

from backend.web import cache as C
from backend.web import render as R
from backend.web.catalog import (BadRequest, Catalog, NotFound, SceneCache, Unavailable, WebError, scene_dir,
                                 source_mtime)
from backend.web.compare import INFERENCE_LOCK, limited_threads
from backend.web.config import WebConfig

VERSION = 4  # 2: map_shares, counted over the pixels each map draws; 4 (2026-12-29): the empty frame of an
#               export is not ground (dashboard/methods.py valid_mask)
MIN_DATES, MAX_DATES = 2, 8
MAX_HOTSPOTS = 400
MAX_LISTED = 50  # cached runs offered on the page

DISCLAIMER = ("Rule-based screening, not an evaluated result. The land-cover maps here come from the hand-set "
              "NDVI/SAR rule classifier and the fusion weights from hand-built reliability maps, not the trained "
              "models; persistence, sensor evidence, confidence and priority are rule-based scores. None of it was "
              "checked against a reference.")

# ---------------------------------------------------------------- palettes (RGB); names always travel with them
PRIORITY = [("LOW", "Low", (86, 98, 122)), ("MEDIUM", "Medium", (227, 179, 65)), ("HIGH", "High", (240, 123, 44)),
            ("CRITICAL", "Critical", (255, 77, 61))]
PERSISTENCE = [("Temporary", "Temporary", (94, 106, 128)), ("Emerging", "Emerging", (45, 111, 115)),
               ("Persistent", "Persistent", (63, 169, 165)), ("Confirmed", "Confirmed", (155, 231, 216))]
CONFIDENCE = [("LOW", "Low", (47, 76, 122)), ("MEDIUM", "Medium", (74, 139, 216)), ("HIGH", "High", (166, 210, 255))]
EVIDENCE = [("Both-sensor supported", "Both sensors", (242, 244, 248)), ("SAR-supported", "SAR only", (144, 133, 233)),
            ("Optical-supported", "Optical only", (52, 178, 125)),
            ("Low-evidence / Ambiguous", "Weak or ambiguous", (86, 98, 122))]
# transition groups: the same hues as the two-date change map (render.CHANGE_COLORS), so a colour means one thing
TRANSITION_GROUPS = [
    ("urban", "Urban expansion", R.CHANGE_COLORS["urban_gain"], ("URBANIZATION",)),
    ("veg_loss", "Vegetation loss or clearing", R.CHANGE_COLORS["forest_loss"],
     ("DEFORESTATION", "AGRICULTURAL_EXPANSION", "LAND_DEGRADATION")),
    ("water", "Water gain or loss", R.CHANGE_COLORS["water_change"], ("WATER_LOSS", "INUNDATION")),
    ("regrowth", "Regrowth or greening", (61, 201, 126), ("REVEGETATION", "GREENING")),
    ("other", "Other class change", R.CHANGE_COLORS["other"], ("REDEVELOPMENT",)),
    ("seasonal", "Changed, then changed back", (108, 120, 144), ()),
]
WSAR_LO, WSAR_HI = np.array([12, 18, 34], float), np.array([200, 190, 255], float)


def _without_prose(man: Dict) -> Dict:
    """Drop the engine's per-hotspot prose ("Verified transition ... HIGH early-warning investigation priority").

    The engine is rule-based and was never evaluated, and that prose reads like a validated finding. The web app
    never showed it; it is now not served either (also from manifests cached before this change)."""
    if not isinstance(man.get("hotspots"), list):
        return man
    return {**man, "hotspots": [{k: v for k, v in h.items() if k != "explanation"} for h in man["hotspots"]]}


def _legend(entries) -> List[Dict]:
    return [{"id": e[0], "label": e[1], "color": "#%02x%02x%02x" % tuple(e[2])} for e in entries]


def legends() -> Dict[str, List[Dict]]:
    return {"priority": _legend(PRIORITY), "persistence": _legend(PERSISTENCE), "confidence": _legend(CONFIDENCE),
            "evidence": _legend(EVIDENCE), "transition": _legend(TRANSITION_GROUPS)}


# ---------------------------------------------------------------- request
def parse_dates(raw: Optional[str], available: Sequence[str]) -> List[str]:
    """'a,b,c' -> sorted unique dates, each one of the site's catalogued dates; default: all of them (the last
    MAX_DATES when there are more)."""
    if raw is None or not str(raw).strip():
        dates = list(available)[-MAX_DATES:]
    else:
        dates = sorted({d.strip() for d in str(raw).split(",") if d.strip()})
        bad = [d for d in dates if d not in available]
        if bad:
            raise BadRequest(f"not a date of this site: {', '.join(bad[:3])}")
    if len(dates) < MIN_DATES:
        have = f"this site has only {len(available)}" if len(available) < MIN_DATES else "pick more"
        raise BadRequest(f"provenance needs at least {MIN_DATES} dates; {have}")
    if len(dates) > MAX_DATES:
        raise BadRequest(f"at most {MAX_DATES} dates per run")
    return sorted(dates)


# ---------------------------------------------------------------- rendering
def _rgba(level_map: np.ndarray, palette, mask: np.ndarray, alpha: int = 255) -> bytes:
    from PIL import Image
    import io

    h, w = level_map.shape
    rgb = np.zeros((h, w, 3), np.uint8)
    a = np.zeros((h, w), np.uint8)
    for i, entry in enumerate(palette):
        m = mask & (level_map == i)
        rgb[m] = entry[2]
        a[m] = alpha
    buf = io.BytesIO()
    Image.fromarray(np.dstack([rgb, a])).save(buf, format="PNG", compress_level=6)
    return buf.getvalue()


def map_shares(level_map: np.ndarray, palette, mask: np.ndarray, n_valid: int) -> List[dict]:
    """Pixels and share of the site per level, counted over the pixels the map draws (``mask``). The engine's own
    summaries count over the whole site, where an unchanged pixel defaults to level 0 ("Temporary", "Low"), so they
    do not match the drawn map."""
    out = []
    for i, entry in enumerate(palette):
        px = int((mask & (level_map == i)).sum())
        out.append({"id": entry[0], "pixels": px, "fraction": px / max(1, n_valid)})
    return out


def transition_groups(traj: np.ndarray) -> np.ndarray:
    """(N, H, W) class ids -> (H, W) index into TRANSITION_GROUPS, -1 where nothing changed."""
    from provenance.trajectory_engine import TRANSITION_DEFINITIONS

    first, last = traj[0], traj[-1]
    out = np.full(first.shape, -1, np.int16)
    changed = first != last
    out[changed] = 4  # "other" until a listed transition claims the pixel
    by_cat = {cat: gi for gi, g in enumerate(TRANSITION_GROUPS) for cat in g[3]}
    for (cf, ct), (_name, _sev, cat) in TRANSITION_DEFINITIONS.items():
        m = changed & (first == cf) & (last == ct)
        out[m] = by_cat.get(cat, 4)
    if traj.shape[0] >= 3:
        back = (~changed) & (traj[1:-1] != first[None]).any(0)
        out[back] = 5
    return out


def _wsar_rgb(w: np.ndarray) -> np.ndarray:
    t = np.clip(np.nan_to_num(np.asarray(w, float), nan=0.0), 0, 1)[..., None]
    return (WSAR_LO + (WSAR_HI - WSAR_LO) * t).astype(np.uint8)


def _mean(a: np.ndarray, m: np.ndarray) -> Optional[float]:
    v = np.asarray(a, float)[m]
    v = v[np.isfinite(v)]
    return float(v.mean()) if v.size else None


def _default_pipeline(aoi: str, dates: List[str], data_dir: str):
    from run_provenance_pipeline import run_provenance_pipeline

    return run_provenance_pipeline(aoi, dates=dates, data_dir=data_dir)


# ---------------------------------------------------------------- run
def _run_key(cfg: WebConfig, settings: Dict) -> str:
    """The cache key of a run: its settings, the engine version and the source files' times."""
    sig = [source_mtime(cfg, settings["aoi"], d, kinds=("S1", "S2")) for d in settings["dates"]]
    return C.key_of({"v": VERSION, **settings, "src": sig})


def cached_runs(cfg: WebConfig, catalog: Catalog) -> List[Dict]:
    """The cached runs a visitor can open at once, newest first: [{aoi, split, dates, created}].

    Each one goes through the same guard as a run (test AOIs and unknown sites are dropped), and only a run whose key
    still matches the files on disk is listed, so every entry opens without starting the engine."""
    root = os.path.join(cfg.cache_dir, "provenance")
    try:
        names = [n for n in os.listdir(root) if C.KEY_RE.match(n)]
    except OSError:
        return []
    out = []
    for name in names:
        man = C.read_json(os.path.join(root, name, "manifest.json"))
        if not isinstance(man, dict) or not isinstance(man.get("settings"), dict):
            continue
        aoi = man["settings"].get("aoi")
        try:
            item = catalog.resolve(cfg, aoi)
            dates = parse_dates(",".join(man["settings"].get("dates") or []), item["dates"])
            settings = {"aoi": aoi, "split": item["split"], "dates": dates}
            if _run_key(cfg, settings) != name:
                continue
        except (WebError, OSError, TypeError):
            continue
        out.append({**settings, "created": man.get("created")})
    out.sort(key=lambda r: (str(r["created"] or ""), r["aoi"]), reverse=True)
    return out[:MAX_LISTED]


def run_provenance(cfg: WebConfig, aoi, raw_dates, catalog: Catalog, scenes: SceneCache,
                   pipeline: Optional[Callable] = None, lock: threading.Lock = INFERENCE_LOCK,
                   peek: bool = False) -> Dict:
    """``peek``: return the cached run or raise NotFound, never start the engine (so a page can show a cached
    run at once and leave a fresh, slow run to a click)."""
    from utils.visualization import CLASS_NAMES, s2_to_rgb, stretch_limits

    item = catalog.resolve(cfg, aoi)  # the guard: test AOIs are refused here, before anything runs
    dates = parse_dates(raw_dates, item["dates"])
    for d in dates:
        catalog.resolve(cfg, aoi, d)
    settings = {"aoi": aoi, "split": item["split"], "dates": dates}
    key = _run_key(cfg, settings)
    final = os.path.join(C.ensure_dir(cfg.cache_dir, "provenance"), key)
    man = C.read_json(os.path.join(final, "manifest.json"))
    if man:
        return {**_without_prose(man), "cached": True}
    if peek:
        raise NotFound("not run yet for these dates")

    t0 = time.time()
    run = pipeline or _default_pipeline
    with lock, limited_threads(cfg.threads):
        res = run(aoi, dates, scene_dir(cfg, aoi))
    interp = list((res.metrics or {}).get("interpolated_observation_dates") or [])
    if interp:
        raise Unavailable(f"the engine filled {len(interp)} date(s) by interpolation ({', '.join(interp)}); "
                          "only real observations are shown")

    sc = [scenes.load(cfg, aoi, d) for d in dates]
    shape = sc[0].valid.shape
    if any(s.valid.shape != shape for s in sc) or np.asarray(res.trajectory.trajectory_matrix).shape[1:] != shape:
        raise BadRequest("the dates of this site are not on one pixel grid")
    valid = np.logical_and.reduce([s.valid for s in sc])
    traj = np.asarray(res.trajectory.trajectory_matrix)
    changed = np.asarray(res.trajectory.changed_mask, bool) & valid
    moved = (traj != traj[0][None]).any(0) & valid  # changed at any date, including changed-then-back
    limits = stretch_limits(np.concatenate([s.s2 for s in sc], 0), np.concatenate([s.valid for s in sc], 0))
    n_valid = max(1, int(valid.sum()))

    with C.ResultDir(final) as tmp:
        def put(name: str, data: bytes) -> str:
            C.write_bytes(os.path.join(tmp, name), data)
            return name

        frames = []
        for i, (d, s) in enumerate(zip(dates, sc)):
            fused = np.asarray(res.fused_series[i], np.float32)
            w_sar = np.asarray(res.sar_weight_series[i], np.float32)
            w_opt = np.asarray(res.opt_weight_series[i], np.float32)
            cls = np.asarray(res.class_map_series[i])
            frames.append({
                "index": i, "date": d,
                "images": {
                    "optical": put(f"opt_{i}.png", R.to_png(s2_to_rgb(s.s2, limits, s.valid), s.valid)),
                    "sar": put(f"sar_{i}.png", R.to_png(R.sar_false_color(s.s1, s.valid), s.valid)),
                    "fused": put(f"fused_{i}.png", R.to_png(s2_to_rgb(fused, None, s.valid), s.valid)),  # own stretch: not reflectance
                    "w_sar": put(f"wsar_{i}.png", R.to_png(_wsar_rgb(w_sar), s.valid)),
                    "landcover": put(f"lc_{i}.png", R.class_png(cls, s.valid)),
                },
                "w_sar_mean": _mean(w_sar, s.valid), "w_opt_mean": _mean(w_opt, s.valid),
                "class_fractions": [float(((cls == c) & valid).sum() / n_valid) for c in range(len(CLASS_NAMES))],
            })
        groups = transition_groups(traj)
        layers = {  # name -> (level map, palette, drawn pixels)
            "transition": (groups, TRANSITION_GROUPS, valid & (groups >= 0)),
            "persistence": (np.asarray(res.persistence.persistence_level_map), PERSISTENCE, moved),
            "evidence": (np.asarray(res.sensor_evidence.attribution_id_map), EVIDENCE, changed),
            "confidence": (np.asarray(res.confidence.confidence_level_map), CONFIDENCE, changed),
            "priority": (np.asarray(res.provenance.priority_level_map), PRIORITY, changed),
        }
        maps = {name: put(f"{name}.png", _rgba(lm, pal, m)) for name, (lm, pal, m) in layers.items()}
        shares = {name: map_shares(lm, pal, m, n_valid) for name, (lm, pal, m) in layers.items()}
        hotspots = [h.to_dict() for h in res.provenance.hotspots[:MAX_HOTSPOTS]]
        for h in hotspots:
            h["first_detected_interpolated"] = h.get("first_detected") in interp
            h.pop("explanation", None)  # see _without_prose
        group_px = {g[0]: int((groups == gi).sum()) for gi, g in enumerate(TRANSITION_GROUPS)}
        man = {
            "key": key, "version": VERSION,
            "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "settings": settings, "shape": list(shape), "pixel_size_m": 10.0,
            "classes": list(CLASS_NAMES),
            "frames": frames,
            "maps": maps,
            "map_shares": shares,
            "changed_fraction": int(changed.sum()) / n_valid,
            "moved_fraction": int(moved.sum()) / n_valid,
            "legends": legends(),
            "metrics": res.metrics,
            "transition_groups": {k: {"pixels": v, "fraction": v / n_valid} for k, v in group_px.items()},
            "transition_summary": res.trajectory.transition_summary,
            "persistence_summary": res.persistence.category_summary,
            "evidence_summary": res.sensor_evidence.evidence_summary,
            "confidence_breakdown": res.confidence.component_breakdown,
            "priority_summary": res.provenance.summary,
            "hotspots": hotspots,
            "hotspots_total": len(res.provenance.hotspots),
            "engine": {"classifier": "rule-based (NDVI and SAR thresholds, hand-set)",
                       "fusion": "hand-built reliability weights", "evaluated": False},
            "elapsed": round(time.time() - t0, 2),
            "disclaimer": DISCLAIMER,
        }
        C.write_json(os.path.join(tmp, "manifest.json"), man)
    return {**C.jsonable(man), "cached": False}
