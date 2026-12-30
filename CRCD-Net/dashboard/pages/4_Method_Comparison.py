"""Method comparison: the ways to handle a cloud gap (dashboard/methods.py METHODS: three fills, no fill, and the map that
starts from the other dates' maps), side by side on one train/val scene with a synthetic cloud.

The heavy lifting is in dashboard/methods.py (testable without Streamlit). Nothing runs until the button is
pressed; checkpoints are configurable below and a missing one only disables its method.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common  # noqa: E402  (puts CRCD-Net root on sys.path)
from common import DATA_DIR  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

import charts  # noqa: E402
import download  # noqa: E402
import methods as MT  # noqa: E402
from utils import visualization as V  # noqa: E402

common.configure_page("Method Comparison")

st.markdown('<div class="section-title">Cloud Gap-Filling: Method Comparison</div>'
            '<div class="section-underline"></div>', unsafe_allow_html=True)
st.caption(
    "A synthetic cloud is placed on a cloud-free scene, so the hidden optical pixels are known. Each method then "
    "produces a land-cover map. Scores are agreement with **Dynamic World weak labels** (a pretrained model), "
    "not ground truth, and one scene is an illustration, not an evaluation. The evaluated numbers live in the "
    "land-cover benchmark (`logs/landcover_benchmark_*_val.json`). Test-split AOIs are not offered: that split "
    "is frozen until sign-off."
)

data_dir = os.environ.get("CRCD_DASHBOARD_DATA_DIR", DATA_DIR)
scenes = MT.list_scenes(data_dir)
if not scenes:
    st.info(f"No S1/S2 GeoTIFF pairs found in `{data_dir}` (test-split AOIs are excluded by design).")
    st.stop()

# ------------------------------------------------------------------ inputs
c1, c2, c3, c4 = st.columns([2.2, 1.3, 1.3, 0.8])
with c1:
    aoi = st.selectbox("AOI (train / val only)", list(scenes), format_func=lambda a: f"{a}  [{MT.split_of(a)}]",
                       key="mc_aoi")
with c2:
    date = st.selectbox("Date", scenes[aoi], key="mc_date")
with c3:
    cloud = st.slider("Synthetic cloud cover", 0.05, 0.60, 0.25, 0.05, key="mc_cloud")
with c4:
    seed = int(st.number_input("Mask seed", 0, 10_000, 0, key="mc_seed"))

chosen = st.multiselect("Methods (shown side by side)", list(MT.METHODS), default=list(MT.METHODS),
                        format_func=lambda m: MT.METHOD_LABELS[m], key="mc_methods")

CUSTOM = "(custom path)"


def _ckpt_picker(kind: str, patterns, label: str) -> str | None:
    found = MT.discover(patterns)
    default = MT.default_checkpoint(kind)
    options = list(found)
    if default and default not in options:
        options.insert(0, default)
    options.append(CUSTOM)
    pick = st.selectbox(label, options, index=options.index(default) if default in options else len(options) - 1,
                        key=f"mc_{kind}_pick")
    path = st.text_input(f"{label}: custom path (relative to CRCD-Net/ or absolute)", key=f"mc_{kind}_custom") \
        if pick == CUSTOM else pick
    status = MT.checkpoint_status(path)
    (st.success if status == "found" else st.warning)(f"{kind} checkpoint: `{path or '-'}` ({status})")
    return path or None


with st.expander("Checkpoints", expanded=False):
    st.caption(f"Defaults: the first existing file of `{MT.FUSION_PATTERNS[0]}`, `{MT.FUSION_PATTERNS[1]}`, ... "
               f"(Stage A finals win once they exist). Override with env vars `{MT.ENV_FUSION}` / `{MT.ENV_CLASSIFIER}`.")
    k1, k2 = st.columns(2)
    with k1:
        fusion_ckpt = _ckpt_picker("fusion", MT.FUSION_PATTERNS, "Fusion checkpoint")
    with k2:
        clf_ckpt = _ckpt_picker("classifier", MT.CLASSIFIER_PATTERNS, "Classifier checkpoint")


@st.cache_resource(show_spinner=False)
def _backends():
    return MT.real_backends()  # keeps loaded models across reruns (keyed by path + mtime inside)


@st.cache_data(show_spinner=False, max_entries=10)
def _scene(aoi_: str, date_: str, data_dir_: str):
    return MT.load_scene(aoi_, date_, data_dir_)


run = st.button("Run comparison", type="primary", disabled=not chosen, key="mc_run")
settings = {"aoi": aoi, "date": date, "split": MT.split_of(aoi), "cloud_fraction": cloud, "mask_seed": seed,
            "methods": chosen, "fusion_ckpt": fusion_ckpt, "classifier_ckpt": clf_ckpt}

if run:
    with st.spinner(f"Running {len(chosen)} method(s) on {aoi} {date}..."):
        try:
            scene = _scene(aoi, date, data_dir)
        except PermissionError as exc:
            st.error(str(exc))
            st.stop()
        except Exception as exc:
            st.error(f"Could not load {aoi} {date}: {exc}")
            st.stop()
        hide = MT.make_cloud_mask(scene.valid.shape, cloud, seed)
        others = []
        if {"multidate", "updated"} & set(chosen):
            for d in MT.reference_dates(scenes[aoi], date):
                try:
                    o = _scene(aoi, d, data_dir)
                except Exception:  # an image that is almost empty is refused: the fill does without it
                    continue
                if o.valid.shape == scene.valid.shape:
                    others.append((d, o.s1, o.s2, o.valid))
        results = MT.run_methods(scene.s1, scene.s2, scene.valid, hide, chosen, fusion_ckpt, clf_ckpt, _backends(), others=others,
                                 old=MT.old_maps(aoi, date, others, data_dir) if "updated" in chosen else ())
        scores = MT.score(results, scene.s2, scene.valid, hide, scene.labels)
        st.session_state["mc_last"] = {"settings": settings, "scene": scene, "hide": hide, "results": results,
                                       "scores": scores}

last = st.session_state.get("mc_last")
if not last:
    st.info("Pick a scene and methods, then press **Run comparison**.")
    st.stop()
if last["settings"] != settings:
    st.caption("Showing the previous run; settings above have changed since. Press **Run comparison** to refresh.")

scene, hide, results, scores = last["scene"], last["hide"], last["results"], last["scores"]
hm = hide & scene.valid
for m, r in results.items():
    if r["status"] != "ok":
        st.warning(f"**{r['label']}** {r['status']}: {r['message']}")
    elif r["message"]:
        st.info(f"**{r['label']}**: {r['message']}")

# ------------------------------------------------------------------ side-by-side panels
limits = V.stretch_limits(scene.s2, scene.valid)  # ONE stretch for every panel, so dark fills look dark
true_rgb = V.s2_to_rgb(scene.s2, limits, scene.valid)
cloudy_rgb = V.overlay_mask(np.where(hm[..., None], 0.85, true_rgb), hm, alpha=0.0)
label_rgb = V.class_map_to_rgb(scene.labels, mask=scene.valid) if scene.labels is not None else None
ok = [m for m in last["settings"]["methods"] if results.get(m, {}).get("status") == "ok"]

cols = st.columns(1 + max(len(ok), 1))
with cols[0]:
    st.markdown("**Reference**")
    st.image(cloudy_rgb, caption=f"Input optical, {hm.mean():.0%} hidden (synthetic cloud)", width="stretch")
    st.image(true_rgb, caption="True cloud-free optical (never shown to the methods)", width="stretch")
    if label_rgb is not None:
        st.image(label_rgb, caption="Dynamic World labels (weak, merged to 5 classes)", width="stretch")
for col, m in zip(cols[1:], ok):
    r = results[m]
    with col:
        st.markdown(f"**{r['label']}**")
        if r["filled"] is not None:
            st.image(V.overlay_mask(V.s2_to_rgb(r["filled"], limits, scene.valid), hm, alpha=0.0),
                     caption="Gap-filled optical (cloud outline in white)", width="stretch")
        else:
            st.image(cloudy_rgb, width="stretch", caption="No image, only a map" if m == "updated" else
                     "No fill: classifier sees the cloudy optical + SAR + cloud mask")
        st.image(V.class_map_to_rgb(r["class_map"], mask=scene.valid),
                 caption="Land cover (Dynamic World's other dates, corrected by the classifier)" if m == "updated" else
                 f"Land cover ({r['classifier']} classifier)", width="stretch")
        if scene.labels is not None:
            st.image(V.disagreement_map(r["class_map"], scene.labels, hm),
                     caption="Hidden px: green agrees with DW, red disagrees", width="stretch")
st.caption("Legend: " + " · ".join(f'<span style="color:{c}">■</span> {n}' for n, c in zip(V.CLASS_NAMES, V.CLASS_COLORS)),
           unsafe_allow_html=True)

# ------------------------------------------------------------------ scores + charts
st.markdown("#### Scores on the hidden pixels of this scene")
table = pd.DataFrame([{
    "method": s["label"], "status": s["status"], "classifier": s["classifier"],
    "PSNR (dB)": s["psnr_hidden"], "RMSE": s["rmse_hidden"], "mIoU vs DW (hidden)": s["miou_hidden"],
    "agreement vs DW (hidden)": s["agree_hidden"], "mIoU vs DW (whole scene)": s["miou_whole"], "seconds": s["seconds"],
} for s in scores])
st.dataframe(table, hide_index=True, width="stretch")
said = (results.get("multidate") or {}).get("expected")
if said is not None:
    st.caption(f"The multi-date fill expected {said:.1f} dB of itself, told from how well it matches the ground that is still visible. "
               "That needs no true image.")
st.caption("PSNR/RMSE compare a fill with the true optical (data range 0.5 reflectance); the cloud-aware classifier and "
           "the updated map make no fill, so they have none. The updated map starts from Dynamic World's own maps of other "
           "dates, so part of its agreement is that product agreeing with itself. One scene and one mask: differences here "
           "are not evidence either way.")

scored = [s for s in scores if s["status"] == "ok" and s.get("iou_hidden")]
if scored:
    g1, g2 = st.columns(2)
    with g1:
        fig = charts.per_class_iou_chart({s["label"]: s["iou_hidden"] for s in scored},
                                         title="Per-class IoU vs DW, hidden pixels", theme="dark")
        st.pyplot(fig)
    with g2:
        fr = {s["label"]: s.get("fractions_hidden") for s in scores if s.get("fractions_hidden")}
        if scene.labels is not None and hm.any():
            lab = scene.labels.astype(np.int64)
            fr = {"Dynamic World": V.class_fractions(lab, hm & (lab != 255)), **fr}
        st.pyplot(charts.class_fraction_chart(fr, theme="dark"))

# ------------------------------------------------------------------ map + download
with st.expander("Map view (toggle methods as layers)", expanded=False):
    if scene.bounds_wgs84 is None:
        st.caption("No georeferencing available for this scene.")
    else:
        try:
            from streamlit_folium import st_folium

            from leaflet_map import build_leaflet_map

            overlays = {"True optical": true_rgb}
            if label_rgb is not None:
                overlays["Dynamic World labels"] = label_rgb
            for m in ok:
                overlays[f"{MT.METHOD_LABELS[m]}: land cover"] = V.class_map_to_rgb(results[m]["class_map"], mask=scene.valid)
            fmap = build_leaflet_map(scene.bounds_wgs84, overlays, show_first_only=True)
            st_folium(fmap, key="mc_map", height=420, use_container_width=True, returned_objects=[])
        except Exception as exc:
            st.caption(f"Map unavailable: {exc}")

previews = {"true_optical": true_rgb, "input_cloudy": cloudy_rgb}
if label_rgb is not None:
    previews["dynamic_world_labels"] = label_rgb
for m in ok:
    previews[f"{m}_landcover"] = V.class_map_to_rgb(results[m]["class_map"], mask=scene.valid)
    if results[m]["filled"] is not None:
        previews[f"{m}_filled_optical"] = V.s2_to_rgb(results[m]["filled"], limits, scene.valid)
st.download_button(
    "Download this comparison (ZIP)",
    data=download.download_dashboard_data(results, scores, last["settings"], previews),
    file_name=f"crcd_compare_{scene.aoi}_{scene.date}_c{int(round(last['settings']['cloud_fraction'] * 100))}_s{last['settings']['mask_seed']}.zip",
    mime="application/zip", key="mc_download",
)
