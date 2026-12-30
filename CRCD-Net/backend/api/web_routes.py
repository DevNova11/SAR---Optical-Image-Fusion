"""JSON / PNG API for the CRCD-Net web app (``web/``), plus the built app itself at ``/app/``.

    GET  /api/web/meta                               classes, methods, split counts, checkpoints, limits
    GET  /api/web/aois                               train + val AOIs with dates and WGS84 bounds (test: never)
    GET  /api/web/aois/<aoi>                         one AOI
    GET  /api/web/layer/<aoi>/<date>/<layer>.png     s2_rgb | s2_nir | s1_false | dw_labels, rendered server-side
    POST /api/web/compare                            {aoi, date, cloud, seed, methods, fusion_ckpt?, classifier_ckpt?}
    GET  /api/web/compare/<key>/<file>.png           an image of a cached comparison
    GET  /api/web/compare/<key>/download.zip         that comparison: images, scores.csv, manifest.json, README.txt
    GET  /api/web/cloudy/<aoi>/<date>.png            the scene under a drawn cloud (?cloud=0.25&seed=0), before a run
    GET  /api/web/realclouds                         real cloudy scenes per site (val sites, data/real_clouds/)
    GET  /api/web/realclouds/<aoi>/<t>/<layer>.png   cloudy | clear | radar | mask | labels of one real pair; near-<date>:
                                                     an image of the same days that helps to fill a newest image
    POST /api/web/realcompare                        {aoi, t, methods, fusion_ckpt?, classifier_ckpt?}: the methods on a
                                                     REAL cloud + shadow, scored against the nearest clear date (a newest
                                                     image is not scored: every image of its days goes into the fill)
    GET  /api/web/change?aoi=&d1=&d2=&source=dw|classifier[&classifier_ckpt=]
    GET  /api/web/change/<key>/<file>.png            an image of a cached change view
    GET  /api/web/baseline?aoi=&d1=&d2=              the August 2-date baseline: radar+optical blends differenced
    GET  /api/web/baseline/<key>/<file>.png          an image of a cached baseline
    GET  /api/web/provenance?aoi=&dates=d1,d2,...    where a site changed over its dates, how likely, since when (swaps=0
                                                     or 1: without or with those between farmland and forest;
                                                     else with them on the study's sites, without anywhere else)
    GET  /api/web/provenance/<key>/<file>            an image of a cached run; hotspots_<bar>.geojson, change.tif
    GET  /api/web/ablation                           how often that reading is right, and what each of its steps adds
    GET  /api/web/results                            normalised logs/ results
    POST /api/web/live                               {bbox: [w, s, e, n], start, end, n_dates?}: pull a live area from
                                                     Earth Engine in the background (202 + the job; 409 while busy)
    POST /api/web/live/realclouds                    search a pulled live area for real cloudy dates
    POST /api/web/live/newest                        {aoi}: fetch the newest cloudy image of a pulled live area, and the
                                                     images of the ten days to either side of it
    GET  /api/web/live/jobs[/<id>]                   live pulls and their progress

Test-split AOIs get 403 everywhere (see backend/web/catalog.py). Configuration: app.config["CRCD_WEB"] (a
WebConfig; default from env vars), app.config["CRCD_WEB_BACKENDS"] (dashboard.methods.Backends; default the real
models), app.config["CRCD_WEB_MASK_FN"] (valid pixels, share, seed -> a drawn cloud; default dashboard.methods.drawn_cloud),
app.config["CRCD_WEB_REAL_LOADER"] (one real cloudy pair; default backend.web.realclouds.load_pair),
app.config["CRCD_WEB_LIVE_PULL"] (one date's Earth Engine pull; default backend.web.live.pull_date),
app.config["CRCD_WEB_LIVE_REAL"] and app.config["CRCD_WEB_LIVE_NEWEST"] (the two searches for cloudy images; default
live.find_real_pairs and live.find_newest) and app.config["CRCD_WEB_LIVE_SYNC"] (tests: run a pull inline instead of
in a thread).
"""
from __future__ import annotations

import gzip
import io
import os
import threading
import time

from flask import Blueprint, current_app, jsonify, request, send_file, send_from_directory

from backend.web import cache as C
from backend.web import catalog as CAT
from backend.web import geotiff as GT
from backend.web import render as R
from backend.web.config import PROJECT_ROOT, WebConfig, from_env

web_api = Blueprint("web_api", __name__, url_prefix="/api/web")


@web_api.after_request
def _gzip_json(resp):
    """Gzip larger JSON answers when the browser accepts it: /results is about 620 kB of JSON and every page load
    fetches it, so this cuts the first screen's transfer by roughly ten times. PNGs and ZIPs pass through as is."""
    if (resp.mimetype != "application/json" or resp.direct_passthrough or not 200 <= resp.status_code < 300
            or "Content-Encoding" in resp.headers
            or "gzip" not in request.headers.get("Accept-Encoding", "").lower()):
        return resp
    data = resp.get_data()
    if len(data) < 2048:
        return resp
    body = gzip.compress(data, compresslevel=6)
    resp.set_data(body)
    resp.headers["Content-Encoding"] = "gzip"
    resp.headers["Content-Length"] = str(len(body))
    resp.vary.add("Accept-Encoding")
    return resp


web_ui = Blueprint("web_ui", __name__, url_prefix="/app")

_state_lock = threading.Lock()


class _State:
    def __init__(self):
        self.catalog = CAT.Catalog()
        self.scenes = CAT.SceneCache()
        from backend.web.results import ResultsCache

        self.results = ResultsCache()
        self.backends = None
        self.warmed = False
        self.layer_lock = threading.Lock()
        from backend.web.live import Jobs

        self.live_jobs = Jobs()


def _state() -> _State:
    st = current_app.extensions.get("crcd_web")
    if st is None:
        with _state_lock:
            st = current_app.extensions.setdefault("crcd_web", _State())
    return st


def _cfg() -> WebConfig:
    cfg = current_app.config.get("CRCD_WEB")
    return cfg if isinstance(cfg, WebConfig) else from_env()


def _backends():
    be = current_app.config.get("CRCD_WEB_BACKENDS")
    if be is not None:
        return be
    st = _state()
    if st.backends is None:
        from dashboard import methods as MT

        st.backends = MT.real_backends()  # keeps loaded models across requests (keyed by path + mtime)
    return st.backends


def _warm_models() -> None:
    """Someone opened the app: load the default models in the background, and scikit-learn for the multi-date fill. Importing
    them takes longer than a run does, and this way the first run does not wait for it. Only with
    app.config["CRCD_WEB_WARM"] (app.py sets it), and once."""
    st = _state()
    if st.warmed or not current_app.config.get("CRCD_WEB_WARM"):
        return
    st.warmed = True
    cfg, be = _cfg(), _backends()

    def work():
        from backend.web import compare as CMP
        from backend.web import provenance as PV
        from dashboard import methods as MT
        from fusion.multidate import boosted_trees

        time.sleep(3)  # the page first
        for p in PV.networks(cfg, CMP.resolve_checkpoint("classifier", None, cfg)):
            MT._cached_load(be, "classifier", be.load_classifier, p, cfg.root)
        MT._cached_load(be, "fusion", be.load_fusion, CMP.resolve_checkpoint("fusion", None, cfg), cfg.root)
        boosted_trees()

    threading.Thread(target=work, name="warm-models", daemon=True).start()


def _mask_fn():
    fn = current_app.config.get("CRCD_WEB_MASK_FN")
    if fn is not None:
        return fn
    from dashboard import methods as MT

    return MT.drawn_cloud


@web_api.errorhandler(CAT.WebError)
def _web_error(exc: CAT.WebError):
    return jsonify({"error": exc.message, "status": exc.status}), exc.status


@web_api.errorhandler(Exception)
def _unexpected(exc: Exception):
    from werkzeug.exceptions import HTTPException

    if isinstance(exc, HTTPException):
        return jsonify({"error": exc.description, "status": exc.code}), exc.code
    current_app.logger.exception("web API error")
    said = f"{type(exc).__name__}: {exc}".replace(_cfg().root + os.sep, "")  # paths as the repository names them
    return jsonify({"error": said[:400], "status": 500}), 500


def _png(path):
    """A PNG file, or one drawn in memory (io.BytesIO)."""
    resp = send_file(path, mimetype="image/png", max_age=3600, conditional=True)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


# ================================================================ meta / catalogue
@web_api.get("/meta")
def meta():
    from dashboard import methods as MT
    from backend.web import compare as CMP
    from backend.web import live as LIVE
    from utils.visualization import CLASS_COLORS, CLASS_NAMES

    cfg = _cfg()
    items = _state().catalog.items(cfg)
    _warm_models()
    return jsonify({
        "classes": [{"name": n, "color": c} for n, c in zip(CLASS_NAMES, CLASS_COLORS)],
        "methods": [{"id": m, "label": MT.METHOD_LABELS[m]} for m in MT.METHODS],
        "layers": [{"id": k, "label": v} for k, v in R.LAYERS.items()],
        "doubt": [{"label": label, "color": "#%02x%02x%02x" % c} for _, label, c in R.DOUBT],
        "change_types": [{"type": t, "label": R.CHANGE_LABELS[t], "color": "#%02x%02x%02x" % R.CHANGE_COLORS[t]}
                         for t in (*R.CHANGE_TYPES, "other")],
        "counts": CAT.counts(cfg, items),
        "checkpoints": {"fusion": CMP.checkpoint_options("fusion", cfg),
                        "classifier": CMP.checkpoint_options("classifier", cfg)},
        "cloud": {"min": CMP.CLOUD_MIN, "max": CMP.CLOUD_MAX, "default": CMP.CLOUD_DEFAULT, "step": 0.05},
        "seed_max": CMP.SEED_MAX,
        "live": LIVE.limits(),
        "threads": cfg.threads,
        "disclaimer": ("Scores are agreement with Dynamic World weak labels (a pretrained model), not ground truth. "
                       "The 7 test-split AOIs are not shown in this app."),
    })


@web_api.get("/aois")
def aois():
    cfg = _cfg()
    items = _state().catalog.items(cfg)
    return jsonify({"aois": [CAT.public_item(i) for i in items.values()], "counts": CAT.counts(cfg, items)})


@web_api.get("/aois/<aoi>")
def aoi_detail(aoi):
    return jsonify(CAT.public_item(_state().catalog.resolve(_cfg(), aoi)))


# ================================================================ layers
@web_api.get("/layer/<aoi>/<date>/<layer>.png")
def layer(aoi, date, layer):
    cfg = _cfg()
    st = _state()
    st.catalog.resolve(cfg, aoi, date)
    if layer not in R.LAYERS:
        raise CAT.NotFound(f"unknown layer; choose one of {list(R.LAYERS)}")
    d = C.ensure_dir(cfg.cache_dir, "layers", aoi, date)
    path = os.path.join(d, f"{layer}.png")
    src = max(CAT.source_mtime(cfg, aoi, date), R.CODE_MTIME)  # a changed export or a changed way of drawing it

    def stale():
        return not os.path.exists(path) or os.path.getmtime(path) < src

    if stale():
        # one request draws and its twins wait: drawn twice, the second rename could hit the file while a first
        # request opens it, which Windows refuses (a 500)
        with st.layer_lock:
            if stale():
                data = R.layer_png(st.scenes.load(cfg, aoi, date), layer)
                if data is None:
                    raise CAT.NotFound("no Dynamic World labels for this scene")
                C.write_bytes(path, data)
    return _png(path)


@web_api.get("/cloudy/<aoi>/<date>.png")
def cloudy(aoi, date):
    """The scene under a drawn cloud, drawn again for every step of the slider: ?cloud=0.25&seed=0."""
    from backend.web import compare as CMP

    st = _state()
    try:
        seed = float(request.args.get("seed", 0))
    except ValueError:
        seed = None  # refused below, in the words of the comparison
    data = CMP.cloudy_png(_cfg(), st.catalog, st.scenes, aoi, date, request.args.get("cloud", CMP.CLOUD_DEFAULT), seed, _mask_fn())
    return _png(io.BytesIO(data))


# ================================================================ compare
@web_api.post("/compare")
def compare():
    from backend.web import compare as CMP

    cfg = _cfg()
    st = _state()
    req = CMP.parse_request(request.get_json(silent=True), cfg)
    man = CMP.run_compare(cfg, req, st.catalog, st.scenes, _backends(), mask_fn=_mask_fn())
    return jsonify(_with_urls(man, "compare"))


@web_api.get("/realclouds")
def realclouds():
    """Real cloudy scenes per site (validation sites; data/real_clouds/), for the Explorer's real-cloud mode."""
    from backend.web import realclouds as RC

    return jsonify({"pairs": RC.list_pairs(_cfg(), _state().catalog), "disclaimer": RC.DISCLAIMER})


@web_api.get("/realclouds/<aoi>/<t>/<layer>.png")
def realcloud_layer(aoi, t, layer):
    from backend.web import realclouds as RC

    loader = current_app.config.get("CRCD_WEB_REAL_LOADER") or RC.load_pair
    path = RC.layer_path(_cfg(), _state().catalog, aoi, t, layer, loader=loader)
    if path is None:
        raise CAT.NotFound("no Dynamic World labels for this scene")
    return _png(path)


@web_api.post("/realcompare")
def realcompare():
    from backend.web import realclouds as RC

    cfg = _cfg()
    req = RC.parse_request(request.get_json(silent=True), cfg)
    loader = current_app.config.get("CRCD_WEB_REAL_LOADER") or RC.load_pair
    man = RC.run_real(cfg, req, _state().catalog, _backends(), loader=loader, scenes=_state().scenes)
    return jsonify(_with_urls(man, "compare"))


def _with_urls(man: dict, kind: str) -> dict:
    base = f"/api/web/{kind}/{man['key']}/"
    out = dict(man)
    if kind == "compare":
        out["reference"] = {k: base + v for k, v in (man.get("reference") or {}).items()}
        out["methods"] = [{**m, "images": {k: base + v for k, v in (m.get("images") or {}).items()}}
                          for m in man.get("methods") or []]
    else:
        out["images"] = {k: base + v for k, v in (man.get("images") or {}).items()}
    return out


def _cached_file(kind: str, key: str, filename: str, allowed) -> tuple:
    """(manifest, path) of a file in a cached result; `allowed` is the pattern its name must match."""
    cfg = _cfg()
    if not C.KEY_RE.match(key) or not allowed.match(filename):
        raise CAT.NotFound("no such file")
    d = os.path.join(cfg.cache_dir, kind, key)
    man = C.read_json(os.path.join(d, "manifest.json"))
    if not man:
        raise CAT.NotFound("no such result")
    if CAT.is_test((man.get("settings") or {}).get("aoi", ""), cfg):  # defence in depth
        raise CAT.Refused(CAT.TEST_REFUSAL)
    path = os.path.join(d, filename)
    if not os.path.isfile(path):
        raise CAT.NotFound("no such file")
    return man, path


def _cached_png(kind: str, key: str, filename: str):
    return _png(_cached_file(kind, key, filename, C.FILE_RE)[1])


@web_api.get("/compare/<key>/<filename>")
def compare_png(key, filename):
    if filename == "download.zip":
        return _compare_zip(key)
    return _cached_png("compare", key, filename)


def _compare_zip(key: str):
    """One cached comparison as a ZIP (the August dashboard's "Download this comparison"): every image, the scores
    as CSV, the manifest, and a README that says what the numbers are and are not."""
    import csv
    import io
    import json
    import zipfile

    from backend.web import compare as CMP

    cfg = _cfg()
    if not C.KEY_RE.match(key):
        raise CAT.NotFound("no such result")
    d = os.path.join(cfg.cache_dir, "compare", key)
    man = C.read_json(os.path.join(d, "manifest.json"))
    if not man:
        raise CAT.NotFound("no such result")
    st = man.get("settings") or {}
    if CAT.is_test(st.get("aoi", ""), cfg):  # defence in depth
        raise CAT.Refused(CAT.TEST_REFUSAL)
    from utils.visualization import CLASS_NAMES

    rows = io.StringIO()
    w = csv.writer(rows)
    w.writerow(["method", "label", "status", "psnr_hidden_db", "rmse_hidden", "miou_hidden_vs_dw", "agreement_hidden_vs_dw",
                "miou_whole_vs_dw", *[f"iou_hidden_{c.lower().replace(' ', '_')}" for c in CLASS_NAMES], "seconds",
                "psnr_expected_by_the_fill_db"])
    for m in man.get("methods") or []:
        s = m.get("scores") or {}
        iou = list(s.get("iou_hidden") or []) + [None] * len(CLASS_NAMES)
        w.writerow([m.get("method"), m.get("label"), m.get("status"), s.get("psnr_hidden"), s.get("rmse_hidden"),
                    s.get("miou_hidden"), s.get("agree_hidden"), s.get("miou_whole"), *iou[:len(CLASS_NAMES)],
                    m.get("seconds"), (m.get("expected") or {}).get("psnr")])
    real = st.get("mode") == "real"
    rinfo = man.get("real") or {}
    unseen = real and not rinfo.get("t_ref")  # a newest image, filled with everything there is: nothing is scored

    def named(kind, path):  # "path (Final model, seed 0; the study's model)"
        if not path:
            return "none"
        dsc = CMP.describe_checkpoint(kind, path)
        note = {CMP.GROUP_STUDY: "the study's model", "The study's classifier": "the study's classifier",
                CMP.GROUP_V2: "post hoc, never scored on the test sites, not the study's model"}.get(
            dsc["group"], "not the study's model" if kind == "fusion" else "not the study's classifier")
        return f"{path} ({dsc['label']}; {note})"

    dates_of = {m.get("method"): m.get("refs") for m in man.get("methods") or [] if m.get("status") == "ok"}
    refs, maps = dates_of.get("multidate"), dates_of.get("updated")
    near = next((m.get("near") for m in man.get("methods") or [] if m.get("method") == "multidate"), None) or []
    seen = ([f"the clear dates {', '.join(refs)}"] if refs else []) + ([f"the images of {', '.join(near)} (a few days from it)"] if near else [])
    readme = "\n".join([
        "CRCD-Net web app: one gap-filling comparison" + (" on a REAL cloud" if real else ""),
        "",
        f"site: {st.get('aoi')}   date: {st.get('date')}   split: {st.get('split')}",
        (f"real cloud + shadow mask of {st.get('date')}; no image is kept back to check the fills against" if unseen else
         f"real cloud + shadow mask of {st.get('date')}; clear reference {rinfo.get('t_ref')} "
         f"({rinfo.get('gap_days')} days); visible-pixel PSNR between the two dates: {rinfo.get('visible_floor_psnr')}"
         if real else f"synthetic cloud cover: {st.get('cloud')}   mask seed: {st.get('seed')}"),
        f"fusion checkpoint: {named('fusion', st.get('fusion_ckpt'))}",
        f"classifier checkpoint: {named('classifier', st.get('classifier_ckpt'))}",
        *([f"multi-date fill: from {', '.join(seen)} and the radar images (fusion/multidate.py; no trained weights; post hoc, "
           "never scored on the test sites)"] if seen else []),
        *([f"updated map: from Dynamic World's maps of {', '.join(maps)}, corrected by the classifier (semantics/updated_map.py; "
           "post hoc, never scored on the test sites). It is checked against Dynamic World too, so its score counts the habits "
           "both maps share as agreement"] if maps else []),
        "",
        str(man.get("disclaimer") or ""),
        "",
        *(["scores.csv: nothing is scored, because every image of those days went into the fill. The last column is what the",
           "multi-date fill expects of itself."] if unseen else
          [("scores.csv: PSNR / RMSE on the hidden pixels against the nearest CLEAR acquisition (a different date);"
            if real else
            "scores.csv: PSNR / RMSE on the hidden pixels against the real cloud-free optical;")
           + " mIoU and agreement against",
           "Dynamic World weak labels (a pretrained model), not ground truth. One scene, one mask: an illustration. The last",
           "column is the PSNR the multi-date fill expected of itself, told from its misfit on the visible ground."]),
        "",
        "geotiff/ (when the scene's source GeoTIFF was on disk): same grid and CRS as the input image.",
        "  <method>_filled.tif     the filled optical image, float32, the input's bands and units; only the hidden",
        "                          pixels are filled, the visible ones are the input; nodata -9999",
        "  <method>_landcover.tif  the land-cover map, uint8 class index ("
        + ", ".join(f"{i} {n}" for i, n in enumerate(CLASS_NAMES)) + "), 255 = no data",
        *(["  <method>_landcover_sure.tif  uint8: how likely Dynamic World agrees with that class, in percent, on the hidden",
           "                          pixels; 255 elsewhere. Only for the methods whose estimate held up on the validation sites"]
          if any(f.endswith("_landcover_sure.tif") for f in man.get("geotiffs") or []) else []),
        "  hidden_mask.tif         1 = hidden by the " + ("real cloud, its shadow and margin" if real else "synthetic cloud")
        + " (filled), 0 = visible, 255 = no data",
        "",
    ])
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", readme)
        z.writestr("scores.csv", rows.getvalue())
        z.writestr("manifest.json", json.dumps(man, indent=1))
        for f in sorted(os.listdir(d)):
            if C.FILE_RE.match(f):
                z.write(os.path.join(d, f), f"images/{f}")
            elif GT.TIF_RE.match(f):
                z.write(os.path.join(d, f), f"geotiff/{f}")
    buf.seek(0)
    cloud = st.get("cloud")
    if real:
        name = f"crcd_compare_{st.get('aoi')}_{st.get('date')}_realcloud.zip"
    else:
        name = (f"crcd_compare_{st.get('aoi')}_{st.get('date')}_c{int(round(float(cloud) * 100)) if cloud is not None else 'x'}"
                f"_s{st.get('seed')}.zip")
    return send_file(buf, mimetype="application/zip", as_attachment=True, download_name=name, max_age=0)


# ================================================================ change
@web_api.get("/change")
def change():
    from backend.web import change as CHG

    cfg = _cfg()
    st = _state()
    a = request.args
    man = CHG.run_change(cfg, a.get("aoi"), a.get("d1"), a.get("d2"), a.get("source", "dw"),
                         a.get("classifier_ckpt"), st.catalog, st.scenes, _backends())
    return jsonify(_with_urls(man, "change"))


@web_api.get("/change/<key>/<filename>")
def change_png(key, filename):
    if filename == "download.zip":
        return _change_zip(key)
    return _cached_png("change", key, filename)


def _change_zip(key: str):
    """One cached two-date change result as a ZIP (added 2026-12-21): the maps as PNG and GeoTIFF, the from-to
    transitions and class shares as CSV (with areas when the pixel size is known), the manifest and a README."""
    import csv
    import io
    import json
    import zipfile

    cfg = _cfg()
    if not C.KEY_RE.match(key):
        raise CAT.NotFound("no such result")
    d = os.path.join(cfg.cache_dir, "change", key)
    man = C.read_json(os.path.join(d, "manifest.json"))
    if not man:
        raise CAT.NotFound("no such result")
    st = man.get("settings") or {}
    if CAT.is_test(st.get("aoi", ""), cfg):  # defence in depth
        raise CAT.Refused(CAT.TEST_REFUSAL)
    classes = list(man.get("classes") or [])
    n = int(man.get("n_pixels") or 0)
    area = man.get("area_km2")

    def km2(frac):
        return None if area is None or frac is None else frac * area

    tr = io.StringIO()
    w = csv.writer(tr)
    w.writerow(["from_class", "to_class", "changed", "fraction_of_pixels", "pixels", "area_km2"])
    for i, row in enumerate(man.get("transitions") or []):
        for j, f in enumerate(row):
            w.writerow([classes[i], classes[j], i != j, f, int(round(f * n)), km2(f)])
    cf = io.StringIO()
    w = csv.writer(cf)
    w.writerow(["class", f"fraction_{st.get('d1')}", f"fraction_{st.get('d2')}", f"area_km2_{st.get('d1')}",
                f"area_km2_{st.get('d2')}"])
    fr = man.get("fractions") or {}
    for i, c in enumerate(classes):
        a, b = (fr.get("t1") or [None] * len(classes))[i], (fr.get("t2") or [None] * len(classes))[i]
        w.writerow([c, a, b, km2(a), km2(b)])
    files = {"transitions.csv": tr.getvalue(), "class_shares.csv": cf.getvalue()}
    if man.get("agreement"):
        ag = io.StringIO()
        w = csv.writer(ag)
        w.writerow(["change_type", "precision_vs_dw", "recall_vs_dw", "f1_vs_dw", "dw_fraction"])
        for t, v in man["agreement"].items():
            w.writerow([t, v.get("precision"), v.get("recall"), v.get("f1"), v.get("dw_fraction")])
        files["agreement_vs_dw.csv"] = ag.getvalue()
    readme = "\n".join([
        "CRCD-Net web app: land-cover change between two dates",
        "",
        f"site: {st.get('aoi')}   dates: {st.get('d1')} -> {st.get('d2')}   split: {st.get('split')}",
        f"maps: {man.get('maps')}",
        f"pixels valid on both dates: {n}" + (f"   area: {area:.3f} km2 ({man.get('pixel_area_m2'):g} m2 per pixel)"
                                               if area is not None else ""),
        "",
        str(man.get("disclaimer") or ""),
        "Every figure here is agreement with Dynamic World, not ground truth.",
        "",
        "transitions.csv   share (and area) of the valid pixels for every from-class -> to-class pair",
        "class_shares.csv  each class's share (and area) on each date",
        *(["agreement_vs_dw.csv  the classifier's change against Dynamic World change (agreement, not accuracy)"]
          if "agreement_vs_dw.csv" in files else []),
        "images/           the PNGs the Change page shows",
        "",
        "geotiff/ (when the scene's source GeoTIFF was on disk): same grid and CRS as the input image.",
        "  t1_landcover.tif, t2_landcover.tif  uint8 class index ("
        + ", ".join(f"{i} {c}" for i, c in enumerate(classes)) + "), 255 = no data",
        "  change_type.tif    uint8: " + ", ".join(f"{k} {v}" for k, v in GT.CHANGE_TYPE_CODES.items())
        + ", 255 = no data (a pixel with several types gets the first in this order)",
        "  transition.tif     uint8: 10 x from-class + to-class (12 = " + (f"{classes[1]} -> {classes[2]}" if len(classes) > 2 else "")
        + "; 11, 22, ... = no change), 255 = no data",
        "",
    ])
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", readme)
        for name, text in files.items():
            z.writestr(name, text)
        z.writestr("manifest.json", json.dumps(man, indent=1))
        for f in sorted(os.listdir(d)):
            if C.FILE_RE.match(f):
                z.write(os.path.join(d, f), f"images/{f}")
            elif GT.TIF_RE.match(f):
                z.write(os.path.join(d, f), f"geotiff/{f}")
    buf.seek(0)
    name = f"crcd_change_{st.get('aoi')}_{st.get('d1')}_{st.get('d2')}_{st.get('source')}.zip"
    return send_file(buf, mimetype="application/zip", as_attachment=True, download_name=name, max_age=0)


# ================================================================ the August 2-date baseline
@web_api.get("/baseline")
def baseline():
    from backend.web import baseline as BL

    cfg = _cfg()
    st = _state()
    a = request.args
    man = BL.run_baseline(cfg, a.get("aoi"), a.get("d1"), a.get("d2"), st.catalog, st.scenes)
    return jsonify(_with_urls(man, "baseline"))


@web_api.get("/baseline/<key>/<filename>")
def baseline_png(key, filename):
    return _cached_png("baseline", key, filename)


# ================================================================ provenance (change over all dates of a site)
@web_api.get("/ablation")
def ablation():
    """How often the change reading is right and what each of its steps adds, from the logs."""
    from backend.web import ablation as AB

    return jsonify(AB.measured(_cfg()))


@web_api.get("/provenance")
def provenance():
    from backend.web import provenance as PRV

    cfg = _cfg()
    st = _state()
    a = request.args
    if not a.get("aoi"):
        raise CAT.BadRequest("aoi is required")
    man = PRV.run_provenance(cfg, a.get("aoi"), a.get("dates"), st.catalog, st.scenes, _backends(), swaps={"0": False, "1": True}.get(a.get("swaps")))
    base = f"/api/web/provenance/{man['key']}/"
    url = lambda files: {k: base + v for k, v in files.items()}  # noqa: E731
    return jsonify({**man, "frames": [{**f, "images": url(f["images"])} for f in man["frames"]],
                    "bars": {k: {**b, "maps": url(b["maps"])} for k, b in man["bars"].items()}})


@web_api.get("/provenance/<key>/<filename>")
def provenance_file(key, filename):
    """An image of a run, or one of its files for a GIS: hotspots_<bar>.geojson, change.tif."""
    from backend.web import provenance as PRV

    if filename.endswith(".png"):
        return _cached_png("provenance", key, filename)
    man, path = _cached_file("provenance", key, filename, PRV.GIS_FILES)
    kind = "image/tiff" if filename.endswith(".tif") else "application/geo+json"
    return send_file(path, mimetype=kind, as_attachment=True, download_name=PRV.download_name(man, filename), max_age=0)


# ================================================================ results
@web_api.get("/results")
def results():
    cfg = _cfg()
    banned = CAT.test_names(cfg)  # fails closed when splits.json is unreadable
    return jsonify(_state().results.get(cfg, banned))


# ================================================================ live areas (Earth Engine, on request)
@web_api.post("/live")
def live_start():
    from backend.web import live as LIVE

    cfg = _cfg()
    req = LIVE.parse_request(request.get_json(silent=True), cfg)
    puller = current_app.config.get("CRCD_WEB_LIVE_PULL") or LIVE.pull_date
    job = _state().live_jobs.start(cfg, req, puller, background=not current_app.config.get("CRCD_WEB_LIVE_SYNC"))
    return jsonify(job), 202


@web_api.post("/live/realclouds")
def live_realclouds():
    """Search a pulled live area for real cloudy dates and export cloudy/clear pairs (added 2026-12-21)."""
    from backend.web import live as LIVE

    cfg = _cfg()
    st = _state()
    req = LIVE.parse_real_request(request.get_json(silent=True), cfg, st.catalog)
    finder = current_app.config.get("CRCD_WEB_LIVE_REAL") or LIVE.find_real_pairs
    job = st.live_jobs.start(cfg, req, finder, background=not current_app.config.get("CRCD_WEB_LIVE_SYNC"),
                             kind="realclouds")
    return jsonify(job), 202


@web_api.post("/live/newest")
def live_newest():
    """Fetch the newest cloudy image of a pulled live area (added 2026-12-29)."""
    from backend.web import live as LIVE

    cfg = _cfg()
    st = _state()
    req = LIVE.parse_newest_request(request.get_json(silent=True), cfg, st.catalog)
    finder = current_app.config.get("CRCD_WEB_LIVE_NEWEST") or LIVE.find_newest
    job = st.live_jobs.start(cfg, req, finder, background=not current_app.config.get("CRCD_WEB_LIVE_SYNC"), kind="newest")
    return jsonify(job), 202


@web_api.get("/live/jobs")
def live_jobs():
    return jsonify({"jobs": _state().live_jobs.list()})


@web_api.get("/live/jobs/<job_id>")
def live_job(job_id):
    if not C.KEY_RE.match(job_id):
        raise CAT.NotFound("no such live pull")
    return jsonify(_state().live_jobs.get(job_id))


# ================================================================ the built web app (npm run build -> web/dist)
def _dist() -> str:
    return current_app.config.get("CRCD_WEB_DIST") or os.path.join(PROJECT_ROOT, "web", "dist")


@web_ui.get("/")
@web_ui.get("/<path:path>")
def spa(path: str = ""):
    dist = _dist()
    if not os.path.isfile(os.path.join(dist, "index.html")):
        return jsonify({"error": "the web app is not built yet: cd web && npm install && npm run build "
                                 "(or use the dev server: npm run dev)"}), 404
    if path and os.path.isfile(os.path.join(dist, path)):
        # MapLibre's worker is an ES module (.mjs); Python's mimetypes may not know the extension, and browsers
        # refuse a module worker served as text/plain.
        mt = "text/javascript" if path.endswith((".mjs", ".js")) else None
        if path.startswith("assets/"):
            # Vite names every built asset by its content hash, so a cached copy can never be stale: a year, immutable
            resp = send_from_directory(dist, path, mimetype=mt, max_age=31536000)
            resp.cache_control.immutable = True
            return resp
        return _revalidate(send_from_directory(dist, path, mimetype=mt))
    if path.startswith("assets/"):
        # a tab from before the last build asks for a file that is gone: the page shell would be no answer to that
        return jsonify({"error": "this file is not in the present build; reload the page"}), 404
    # the page shell names the current hashes, so the browser checks it on every visit and a new build shows at once
    return _revalidate(send_from_directory(dist, "index.html"))


def _revalidate(resp):
    resp.cache_control.no_cache = True
    resp.cache_control.max_age = 0
    return resp
