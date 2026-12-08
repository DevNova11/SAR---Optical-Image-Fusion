"""Packaging dashboard results for download: one ZIP with the per-method rasters, PNG previews, a CSV of the
scores and a JSON manifest that records the exact settings (AOI, date, cloud fraction, seed, checkpoints), so a
download can be reproduced and is never mistaken for a ground-truth product.
"""
from __future__ import annotations

import csv
import datetime
import io
import json
import zipfile
from typing import Dict, Iterable, Mapping, Optional

import numpy as np

DISCLAIMER = ("Synthetic clouds on a cloud-free scene; land-cover scores are agreement with Dynamic World weak "
              "labels (a pretrained model), not ground truth.")


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def to_json_bytes(obj) -> bytes:
    return json.dumps(_jsonable(obj), indent=1).encode("utf-8")


def rows_to_csv_bytes(rows: Iterable[Mapping], columns: Optional[list] = None) -> bytes:
    rows = [dict(r) for r in rows]
    cols = columns or [k for k in (rows[0] if rows else {}) if not isinstance(rows[0][k], (list, dict, np.ndarray))]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow({c: ("" if r.get(c) is None else r.get(c)) for c in cols})
    return buf.getvalue().encode("utf-8")


def arrays_to_npz_bytes(arrays: Mapping[str, np.ndarray]) -> bytes:
    buf = io.BytesIO()
    np.savez_compressed(buf, **{k: np.asarray(v) for k, v in arrays.items() if v is not None})
    return buf.getvalue()


def png_bytes(rgb: np.ndarray) -> bytes:
    from PIL import Image

    arr = np.asarray(rgb)
    if arr.dtype != np.uint8:
        arr = (np.clip(np.nan_to_num(arr, nan=0.0), 0, 1) * 255).round().astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return buf.getvalue()


def build_zip(files: Mapping[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    return buf.getvalue()


def download_dashboard_data(results: Mapping[str, Mapping], scores: Iterable[Mapping], settings: Mapping,
                            previews: Optional[Mapping[str, np.ndarray]] = None, include_rasters: bool = True) -> bytes:
    """-> ZIP bytes: manifest.json, scores.csv, scores.json, <method>.npz (filled optical, class map, probs),
    previews/<name>.png. `results` is dashboard.methods.run_methods output, `scores` is methods.score output."""
    scores = list(scores)
    manifest = {
        "created": datetime.datetime.now().isoformat(timespec="seconds"),
        "settings": dict(settings),
        "methods": {m: {k: r.get(k) for k in ("label", "status", "message", "ckpt", "classifier", "seconds")}
                    for m, r in results.items()},
        "disclaimer": DISCLAIMER,
    }
    files: Dict[str, bytes] = {"manifest.json": to_json_bytes(manifest), "scores.json": to_json_bytes(scores),
                               "scores.csv": rows_to_csv_bytes(scores)}
    if include_rasters:
        for m, r in results.items():
            if r.get("status") != "ok":
                continue
            arrs = {"class_map": None if r.get("class_map") is None else np.asarray(r["class_map"], np.uint8),
                    "filled_optical": r.get("filled"),
                    "probs": None if r.get("probs") is None else np.asarray(r["probs"], np.float16)}
            files[f"{m}.npz"] = arrays_to_npz_bytes(arrs)
    for name, img in (previews or {}).items():
        files[f"previews/{name}.png"] = png_bytes(img)
    return build_zip(files)
