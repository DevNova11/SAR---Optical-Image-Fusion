"""Folium (Leaflet) map with one toggleable image overlay per method, so the methods can be compared in place.

    m = build_leaflet_map(bounds, {"Gaussian fill": rgb_a, "Fusion fill": rgb_b}, opacity=0.8)
    st_folium(m, ...)   # or m.get_root().render() for plain HTML

`bounds` is (south, west, north, east) in WGS84 degrees, e.g. from ``bounds_from_geotiff`` on the scene's S2 file.
folium and rasterio are imported lazily.
"""
from __future__ import annotations

import base64
import io
from typing import Mapping, Optional, Sequence, Tuple

import numpy as np

# Key-free basemap (CartoDB dark_matter watermarks anonymous requests; see Home.py).
ESRI_DARK = ("https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
             "Esri, HERE, Garmin, FAO, NOAA, USGS, OpenStreetMap contributors, GIS User Community")
ESRI_IMAGERY = ("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                "Esri, Maxar, Earthstar Geographics, GIS User Community")

Bounds = Tuple[float, float, float, float]  # south, west, north, east


def bounds_from_geotiff(path: str) -> Bounds:
    """(south, west, north, east) in WGS84 of a GeoTIFF, whatever its CRS."""
    import rasterio
    from rasterio.warp import transform_bounds

    with rasterio.open(path) as src:
        left, bottom, right, top = src.bounds
        if src.crs is not None and src.crs.to_epsg() != 4326:
            left, bottom, right, top = transform_bounds(src.crs, "EPSG:4326", left, bottom, right, top, densify_pts=21)
    return float(bottom), float(left), float(top), float(right)


def check_bounds(bounds: Sequence[float]) -> Bounds:
    s, w, n, e = (float(x) for x in bounds)
    if not (-90 <= s < n <= 90 and -180 <= w < e <= 180):
        raise ValueError(f"bounds must be (south, west, north, east) in degrees, got {bounds}")
    return s, w, n, e


def rgb_to_data_uri(rgb: np.ndarray, alpha_mask: Optional[np.ndarray] = None) -> str:
    """(H, W, 3) float [0, 1] or uint8 -> PNG data URI; pixels outside alpha_mask become transparent."""
    from PIL import Image

    arr = np.asarray(rgb)
    if arr.dtype != np.uint8:
        arr = (np.clip(np.nan_to_num(arr, nan=0.0), 0, 1) * 255).round().astype(np.uint8)
    if alpha_mask is not None:
        a = np.where(np.asarray(alpha_mask, bool), 255, 0).astype(np.uint8)
        arr = np.dstack([arr, a])
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_leaflet_map(bounds: Sequence[float], overlays: Optional[Mapping[str, np.ndarray]] = None,
                      opacity: float = 0.85, show_first_only: bool = True, basemap: str = "imagery",
                      alpha_masks: Optional[Mapping[str, np.ndarray]] = None, outline: bool = True):
    """-> folium.Map fitted to `bounds` with one ImageOverlay per entry of `overlays` and a layer switcher.

    Only the first overlay is visible initially (others are one click away) unless show_first_only=False.
    """
    import folium

    s, w, n, e = check_bounds(bounds)
    tiles, attr = ESRI_IMAGERY if basemap == "imagery" else ESRI_DARK
    m = folium.Map(location=[(s + n) / 2, (w + e) / 2], tiles=None, control_scale=True)
    folium.TileLayer(tiles=tiles, attr=attr, name="basemap", control=False).add_to(m)
    for i, (name, img) in enumerate((overlays or {}).items()):
        alpha = (alpha_masks or {}).get(name)
        folium.raster_layers.ImageOverlay(
            image=rgb_to_data_uri(img, alpha), bounds=[[s, w], [n, e]], opacity=opacity, name=name,
            show=(i == 0) or not show_first_only, interactive=False, cross_origin=False,
        ).add_to(m)
    if outline:
        folium.Rectangle(bounds=[[s, w], [n, e]], color="#7fffa0", weight=1, fill=False, name="scene extent").add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)
    m.fit_bounds([[s, w], [n, e]])
    return m


def map_html(m) -> str:
    return m.get_root().render()
