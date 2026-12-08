"""JSON / PNG API for the CRCD-Net web app (``web/``), plus the built app itself at ``/app/``.

    GET  /api/web/meta                               classes, methods, split counts, checkpoints, limits
    GET  /api/web/aois                               train + val AOIs with dates and WGS84 bounds (test: never)
    GET  /api/web/aois/<aoi>                         one AOI
    GET  /api/web/layer/<aoi>/<date>/<layer>.png     s2_rgb | s2_nir | s1_false | dw_labels, rendered server-side
    POST /api/web/compare                            {aoi, date, cloud, seed, methods, fusion_ckpt?, classifier_ckpt?}
    GET  /api/web/compare/<key>/<file>.png           an image of a cached comparison
    GET  /api/web/change?aoi=&d1=&d2=&source=dw|classifier[&classifier_ckpt=]
    GET  /api/web/change/<key>/<file>.png            an image of a cached change view
    GET  /api/web/provenance?aoi=&dates=d1,d2,...    multi-date provenance screening (rule-based; real dates only;
                                                     &peek=1: the cached run or 404, never a new run)
    GET  /api/web/provenance/<key>/<file>.png        an image of a cached provenance run
    GET  /api/web/results                            normalised logs/ results

Test-split AOIs get 403 everywhere (see backend/web/catalog.py). Configuration: app.config["CRCD_WEB"] (a
WebConfig; default from env vars), app.config["CRCD_WEB_BACKENDS"] (dashboard.methods.Backends; default the real
models), app.config["CRCD_WEB_MASK_FN"] (cloud-mask generator; default the evaluation's own),
app.config["CRCD_WEB_PROVENANCE_FN"] (the provenance engine; default run_provenance_pipeline).
"""
from __future__ import annotations

import os
import threading

from flask import Blueprint, current_app, jsonify, request, send_file, send_from_directory

from backend.web import cache as C
from backend.web import catalog as CAT
from backend.web import render as R
from backend.web.config import PROJECT_ROOT, WebConfig, from_env

web_api = Blueprint("web_api", __name__, url_prefix="/api/web")
web_ui = Blueprint("web_ui", __name__, url_prefix="/app")

_state_lock = threading.Lock()


class _State:
    def __init__(self):
        self.catalog = CAT.Catalog()
        self.scenes = CAT.SceneCache()
        from backend.web.results import ResultsCache

        self.results = ResultsCache()
        self.backends = None
        self.layer_lock = threading.Lock()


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


def _mask_fn():
    fn = current_app.config.get("CRCD_WEB_MASK_FN")
    if fn is not None:
        return fn
    from dashboard import methods as MT

    return MT.make_cloud_mask


@web_api.errorhandler(CAT.WebError)
def _web_error(exc: CAT.WebError):
    return jsonify({"error": exc.message, "status": exc.status}), exc.status


@web_api.errorhandler(Exception)
def _unexpected(exc: Exception):
    from werkzeug.exceptions import HTTPException

    if isinstance(exc, HTTPException):
        return jsonify({"error": exc.description, "status": exc.code}), exc.code
    current_app.logger.exception("web API error")
    return jsonify({"error": f"{type(exc).__name__}: {exc}"[:400], "status": 500}), 500


def _png(path: str):
    resp = send_file(path, mimetype="image/png", max_age=3600, conditional=True)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


# ================================================================ meta / catalogue
@web_api.get("/meta")
def meta():
    from dashboard import methods as MT
    from backend.web import compare as CMP
    from utils.visualization import CLASS_COLORS, CLASS_NAMES

    cfg = _cfg()
    items = _state().catalog.items(cfg)
    return jsonify({
        "classes": [{"name": n, "color": c} for n, c in zip(CLASS_NAMES, CLASS_COLORS)],
        "methods": [{"id": m, "label": MT.METHOD_LABELS[m]} for m in MT.METHODS],
        "layers": [{"id": k, "label": v} for k, v in R.LAYERS.items()],
        "change_types": [{"type": t, "label": R.CHANGE_LABELS[t], "color": "#%02x%02x%02x" % R.CHANGE_COLORS[t]}
                         for t in (*R.CHANGE_TYPES, "other")],
        "counts": CAT.counts(cfg, items),
        "checkpoints": {"fusion": CMP.checkpoint_options("fusion", cfg),
                        "classifier": CMP.checkpoint_options("classifier", cfg)},
        "cloud": {"min": CMP.CLOUD_MIN, "max": CMP.CLOUD_MAX, "default": CMP.CLOUD_DEFAULT, "step": 0.05},
        "seed_max": CMP.SEED_MAX,
        "threads": cfg.threads,
        "disclaimer": ("Scores are agreement with Dynamic World weak labels (a pretrained model), not ground truth. "
                       "The 7 test-split AOIs are withheld until the Phase 5 sign-off."),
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
    src = CAT.source_mtime(cfg, aoi, date)
    if not os.path.exists(path) or os.path.getmtime(path) < src:
        scene = st.scenes.load(cfg, aoi, date)
        data = R.layer_png(scene, layer)
        if data is None:
            raise CAT.NotFound("no Dynamic World labels for this scene")
        C.write_bytes(path, data)
    return _png(path)


# ================================================================ compare
@web_api.post("/compare")
def compare():
    from backend.web import compare as CMP

    cfg = _cfg()
    st = _state()
    req = CMP.parse_request(request.get_json(silent=True), cfg)
    man = CMP.run_compare(cfg, req, st.catalog, st.scenes, _backends(), mask_fn=_mask_fn())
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


def _cached_png(kind: str, key: str, filename: str):
    cfg = _cfg()
    if not C.KEY_RE.match(key) or not C.FILE_RE.match(filename):
        raise CAT.NotFound("no such image")
    d = os.path.join(cfg.cache_dir, kind, key)
    man = C.read_json(os.path.join(d, "manifest.json"))
    if not man:
        raise CAT.NotFound("no such result")
    if CAT.is_test((man.get("settings") or {}).get("aoi", ""), cfg):  # defence in depth
        raise CAT.Refused(CAT.TEST_REFUSAL)
    path = os.path.join(d, filename)
    if not os.path.isfile(path):
        raise CAT.NotFound("no such image")
    return _png(path)


@web_api.get("/compare/<key>/<filename>")
def compare_png(key, filename):
    return _cached_png("compare", key, filename)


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
    return _cached_png("change", key, filename)


# ================================================================ provenance (rule-based screening)
@web_api.get("/provenance")
def provenance():
    from backend.web import provenance as PRV

    cfg = _cfg()
    st = _state()
    a = request.args
    if not a.get("aoi"):
        raise CAT.BadRequest("aoi is required")
    man = PRV.run_provenance(cfg, a.get("aoi"), a.get("dates"), st.catalog, st.scenes,
                             pipeline=current_app.config.get("CRCD_WEB_PROVENANCE_FN"),
                             peek=a.get("peek") in ("1", "true"))
    base = f"/api/web/provenance/{man['key']}/"
    out = dict(man)
    out["frames"] = [{**f, "images": {k: base + v for k, v in (f.get("images") or {}).items()}}
                     for f in man.get("frames") or []]
    out["maps"] = {k: base + v for k, v in (man.get("maps") or {}).items()}
    return jsonify(out)


@web_api.get("/provenance/<key>/<filename>")
def provenance_png(key, filename):
    return _cached_png("provenance", key, filename)


# ================================================================ results
@web_api.get("/results")
def results():
    cfg = _cfg()
    banned = CAT.test_names(cfg)  # fails closed when splits.json is unreadable
    return jsonify(_state().results.get(cfg, banned))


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
        return send_from_directory(dist, path, mimetype=mt)
    return send_from_directory(dist, "index.html")
