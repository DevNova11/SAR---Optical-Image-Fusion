"""numpy -> PNG for the web app. Colours and stretches come from ``utils.visualization`` so the web app, the
Streamlit dashboard and ``make_figures.py`` draw the same thing.

Every PNG is RGBA: pixels with no data (invalid S1/S2) or no label (Dynamic World 255) are transparent, so the
same image works as a map overlay and as a card on a dark or light background.
"""
from __future__ import annotations

import io
import os
from typing import Dict, Optional, Tuple

import numpy as np

from dashboard import methods as MT
from utils import frame as F
from utils import visualization as V

# when the code behind a map layer last changed: a layer drawn before that is drawn again (backend/api/web_routes.py)
CODE_MTIME = max(os.path.getmtime(f) for f in (__file__, MT.__file__, F.__file__, V.__file__))

LAYERS = {
    "s2_rgb": "Sentinel-2 true colour (B4, B3, B2)",
    "s2_nir": "Sentinel-2 false colour (B8, B4, B3)",
    "s1_false": "Sentinel-1 false colour (VV, VH, VV-VH)",
    "dw_labels": "Dynamic World labels, merged to 5 classes (weak labels)",
}

# Change map colours: chosen to stay distinct from the five class colours, from each other (for the colour-blind as well)
# and from the greyed image they lie on. "Other" is nearly half of all change, so it must not be a grey.
CHANGE_TYPES = ("urban_gain", "forest_loss", "water_change")
CHANGE_COLORS = {"urban_gain": (255, 55, 95), "forest_loss": (255, 159, 10), "water_change": (100, 210, 255),
                 "other": (165, 92, 255)}
CHANGE_LABELS = {"urban_gain": "Urban gain", "forest_loss": "Forest loss", "water_change": "Water change",
                 "other": "Other change"}


# How likely the class put down under a cloud is wrong (semantics/sureness.py): paper where the map is sure, ink where it is not.
DOUBT = [("0", "under 10%", (243, 243, 239)), ("10", "10 to 25%", (196, 198, 191)), ("25", "25 to 50%", (124, 127, 120)), ("50", "over 50%", (30, 31, 28))]
DOUBT_FROM = (0.10, 0.25, 0.50)


def to_png(rgb: np.ndarray, alpha: Optional[np.ndarray] = None) -> bytes:
    """(H, W, 3) float in [0, 1] or uint8, optional bool alpha -> PNG bytes (RGBA if alpha is given)."""
    from PIL import Image

    arr = V.to_uint8(rgb)
    if arr.ndim == 2:
        arr = np.repeat(arr[..., None], 3, -1)
    if alpha is not None:
        arr = np.dstack([arr[..., :3], np.where(np.asarray(alpha, bool), 255, 0).astype(np.uint8)])
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG", compress_level=6)
    return buf.getvalue()


def sar_false_color(s1: np.ndarray, valid: Optional[np.ndarray] = None) -> np.ndarray:
    """VV -> R, VH -> G, VV-VH -> B on fixed dB ranges (comparable across scenes; same formula as the Streamlit
    Results page)."""
    vv, vh = s1[..., 0].astype(np.float64), s1[..., 1].astype(np.float64)
    rgb = np.stack([np.clip((vv + 25.0) / 25.0, 0, 1), np.clip((vh + 30.0) / 25.0, 0, 1),
                    np.clip((vv - vh + 5.0) / 15.0, 0, 1)], -1)
    rgb = np.nan_to_num(rgb, nan=0.0)
    if valid is not None:
        rgb[~valid] = 0.0
    return rgb


def labelled(labels: np.ndarray, mask: Optional[np.ndarray] = None) -> np.ndarray:
    ok = (labels >= 0) & (labels < len(V.CLASS_NAMES)) & (labels != 255)
    return ok if mask is None else ok & mask


def layer_png(scene, layer: str) -> Optional[bytes]:
    """One map layer of a scene; None when it does not exist (no Dynamic World export)."""
    if layer == "s2_rgb":
        return to_png(V.s2_to_rgb(scene.s2, None, scene.valid), scene.valid)
    if layer == "s2_nir":
        return to_png(V.s2_to_rgb(scene.s2, None, scene.valid, bands=(3, 2, 1)), scene.valid)
    if layer == "s1_false":
        return to_png(sar_false_color(scene.s1, scene.valid), scene.valid)
    if layer == "dw_labels":
        if scene.labels is None:
            return None
        return to_png(V.class_map_to_rgb(scene.labels, mask=scene.valid), labelled(scene.labels, scene.valid))
    raise KeyError(layer)


def doubt_png(sure: np.ndarray, mask: np.ndarray) -> bytes:
    colours = np.array([c for _, _, c in DOUBT], np.uint8)
    return to_png(colours[np.digitize(1 - sure, DOUBT_FROM)], mask)


def class_png(class_map: np.ndarray, mask: np.ndarray) -> bytes:
    return to_png(V.class_map_to_rgb(class_map, mask=mask), labelled(np.asarray(class_map), mask))


def change_png(ca: np.ndarray, cb: np.ndarray, mask: np.ndarray, typed: Dict[str, np.ndarray]) -> bytes:
    """Typed change over unchanged pixels drawn as a faint veil. Precedence: urban gain, forest loss, water change,
    then any other class change."""
    h, w = ca.shape
    rgb = np.zeros((h, w, 3), np.uint8)
    alpha = np.zeros((h, w), np.uint8)
    stable = mask & (ca == cb)
    rgb[stable] = (128, 128, 140)
    alpha[stable] = 70
    painted = np.zeros((h, w), bool)
    other = mask & (ca != cb)
    for t in CHANGE_TYPES:
        m = typed[t] & mask & ~painted
        rgb[m] = CHANGE_COLORS[t]
        alpha[m] = 255
        painted |= m
    m = other & ~painted
    rgb[m] = CHANGE_COLORS["other"]
    alpha[m] = 255
    from PIL import Image

    buf = io.BytesIO()
    Image.fromarray(np.dstack([rgb, alpha])).save(buf, format="PNG", compress_level=6)
    return buf.getvalue()


def _with_cloud(true_rgb: np.ndarray, hm: np.ndarray) -> np.ndarray:
    return V.overlay_mask(np.where(hm[..., None], 0.85, true_rgb), hm, alpha=0.0)


def cloudy_png(scene, hide: np.ndarray) -> bytes:
    """The "input_cloudy" panel of a comparison on its own: what the cloud hides, shown before anything is filled."""
    true_rgb = V.s2_to_rgb(scene.s2, V.stretch_limits(scene.s2, scene.valid), scene.valid)
    return to_png(_with_cloud(true_rgb, hide & scene.valid), scene.valid)


def comparison_panels(scene, hide: np.ndarray) -> Tuple[Tuple[np.ndarray, np.ndarray], Dict[str, bytes]]:
    """Reference panels for a comparison. ONE stretch (from the true optical) for every optical panel, so a dark
    fill looks dark (see utils/visualization.py)."""
    hm = hide & scene.valid
    limits = V.stretch_limits(scene.s2, scene.valid)
    true_rgb = V.s2_to_rgb(scene.s2, limits, scene.valid)
    out = {
        "true_optical": to_png(true_rgb, scene.valid),
        "input_cloudy": to_png(_with_cloud(true_rgb, hm), scene.valid),
        "cloud_mask": to_png(np.ones(hm.shape + (3,)), hm),
    }
    if scene.labels is not None:
        out["labels"] = to_png(V.class_map_to_rgb(scene.labels, mask=scene.valid), labelled(scene.labels, scene.valid))
    return limits, out


def method_panels(result: Dict, scene, hide: np.ndarray, limits) -> Dict[str, bytes]:
    hm = hide & scene.valid
    out = {}
    if result.get("filled") is not None:
        out["filled"] = to_png(V.overlay_mask(V.s2_to_rgb(result["filled"], limits, scene.valid), hm, alpha=0.0),
                               scene.valid)
    if result.get("class_map") is not None:
        out["landcover"] = class_png(result["class_map"], scene.valid)
        if scene.labels is not None:
            out["agreement"] = to_png(V.disagreement_map(result["class_map"], scene.labels, hm), scene.valid)
    if result.get("sure") is not None:
        out["doubt"] = doubt_png(result["sure"], hm)
    return out
