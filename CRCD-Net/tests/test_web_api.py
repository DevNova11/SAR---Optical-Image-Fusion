"""Web API tests (backend/api/web_routes.py + backend/web/*) with Flask's test client on synthetic GeoTIFFs in a temp
dir, fake model backends and synthetic logs. No data/ scene, no model, no test-split file is touched.

    python -I -m pytest -q tests/test_web_api.py
"""
import io
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

rasterio = pytest.importorskip("rasterio")
flask = pytest.importorskip("flask")

from backend.api.web_routes import web_api, web_ui  # noqa: E402
from backend.web.config import WebConfig  # noqa: E402
from dashboard import methods as MT  # noqa: E402

try:
    import torch

    torch.set_num_threads(2)
except Exception:  # torch is optional for these tests
    pass

H = W = 48
TRAIN, VAL, TEST = "synth_train", "synth_val", "secret_test"
DATES = ["2020-01-01", "2022-01-01"]


# ================================================================ fixtures
def _write_scene(d, aoi, date, seed=0, change=False):
    from rasterio.transform import from_origin

    rng = np.random.default_rng(seed)
    s1 = np.stack([rng.uniform(-20, -5, (H, W)), rng.uniform(-27, -12, (H, W))], -1).astype(np.float32)
    s2 = rng.uniform(0.02, 0.3, (H, W, 4)).astype(np.float32)
    s2[:2, :3] = -9999.0  # a few nodata pixels
    labels = np.zeros((H, W), np.int64)
    labels[:, W // 2:] = 1
    labels[H // 2:, :] = 4
    if change:
        labels[:10, :10] = 2  # forest -> urban: urban gain + forest loss
    tr = from_origin(780000, 1430000, 10, 10)
    kw = dict(driver="GTiff", width=W, height=H, crs="EPSG:32643", transform=tr)
    for kind, arr in (("S1", s1), ("S2", s2)):
        with rasterio.open(os.path.join(d, f"{aoi}_{date}_{kind}.tif"), "w", count=arr.shape[-1], dtype="float32",
                           nodata=-9999.0, **kw) as dst:
            dst.write(np.moveaxis(arr, -1, 0))
    dw = np.zeros((9, H, W), np.uint8)
    for c, b in {0: 1, 1: 2, 2: 6, 3: 7, 4: 0}.items():  # CRCD class -> one DW band
        dw[b][labels == c] = 200
    with rasterio.open(os.path.join(d, f"{aoi}_{date}_DW.tif"), "w", count=9, dtype="uint8", nodata=255, **kw) as dst:
        dst.write(dw)


def _fake_backends(calls):
    def gfill(s2, vis):
        calls.append("gaussian")
        return np.full_like(s2, 0.1)

    def load_fusion(path):
        calls.append(("load_fusion", os.path.basename(path)))
        return "FUSION"

    def ffill(h, s1, s2, valid, hide):
        calls.append("fusion")
        return np.full_like(s2, 0.15)

    def load_clf(path):
        calls.append(("load_clf", os.path.basename(path)))
        return "CLF"

    def classify(h, s1, s2, valid, vis_opt):
        calls.append(("classify", vis_opt is not None))
        p = np.zeros(s2.shape[:2] + (5,), np.float32)
        p[..., 0] = 0.6
        p[:, W // 2:, 1] = 1.0
        p[H // 2:, :, 4] = 2.0
        return p

    def rule(s1, s2, valid):
        return np.full(s2.shape[:2], 2, np.int32)

    return MT.Backends(gfill, load_fusion, ffill, load_clf, classify, rule)


def _mask_fn(valid, share, seed):
    m = np.zeros(valid.shape, bool)
    k = max(1, int(round(len(m) * share)))
    m[seed % 5: seed % 5 + k, 5: 5 + k] = True
    return m


def _logs(d):
    os.makedirs(d)
    lvl = {
        "overall": {"model": {"psnr": 21.4, "ssim": 0.49, "rmse": 0.05, "sam_deg": 8.2},
                    "gaussian_fill": {"psnr": 20.9, "ssim": 0.48, "rmse": 0.052, "sam_deg": 8.4}},
        "by_class": {"model": {"Forest": {"psnr": 23.4}}},
        "by_aoi": {VAL: {"model": {"psnr": 12.5}}, TEST: {"model": {"psnr": 99.0}}},
        "bootstrap_model_vs_gaussian": {"psnr": {"mean_gain": 0.41, "n_scenes": 24, "n_aois": 6,
                                                 "scene_ci95": [0.21, 0.64], "aoi_p_gain_le_0": 0.0016}},
        "downstream": {"model": {"mIoU": 0.43, "iou": [0.5] * 5}, "gaussian_fill": {"mIoU": 0.46, "iou": [0.5] * 5}},
        "downstream_bootstrap_model_vs_gaussian": {"gain": -0.027, "scene_ci95": [-0.05, 0.0], "p_gain_le_0": 0.96},
    }
    json.dump({"ckpt": "fusion\\weights\\exp\\e01_crcdnet_v2.pt", "split": "val", "n_scenes": 24,
               "config": {"arch": "dual_unet", "depth": 4}, "levels": {"headline_25": lvl, "low_10": lvl},
               "scenes": [{"aoi": VAL, "level": "headline_25", "hidden_frac": x} for x in (0.27, 0.32)]},
              open(os.path.join(d, "eval_e01_crcdnet_v2_val.json"), "w"))
    json.dump({"raw": {"split": "val", "fusion": ["fusion\\weights\\exp\\e01_crcdnet_v2.pt"], "scenes": [{}]},
               "aggregate": {"headline_25": {
                   "rows": {"nofill | trained:classifier_dw": {"hidden": {"mIoU_mean": 0.44, "n": 1}, "whole": {"mIoU_mean": 0.62}},
                            "gaussian | trained:classifier_dw": {"hidden": {"mIoU_mean": 0.46}, "whole": {"mIoU_mean": 0.63}}},
                   "contrasts": {"nofill vs gaussian | trained:classifier_dw": {"diff": -0.018, "ci95": [-0.07, 0.03],
                                                                                "p_le_0": 0.81}}}}},
              open(os.path.join(d, "landcover_benchmark_dev_p1_val.json"), "w"))
    json.dump({"name": "p2_unet_full_s0", "config": {"arch": "dual_unet", "protocol": "P2"}, "params": 3103180,
               "select": {"trained_crcdnet": {"psnr": 20.7}, "gaussian_fill_no_sar": {"psnr": 20.4}}},
              open(os.path.join(d, "p2_unet_full_s0.json"), "w"))
    json.dump({"ckpt": "semantics\\weights\\classifier_dw.pt",
               "stories": {VAL: {"class": "Urban", "clf_delta": 0.1, "dw_delta": 0.2, "pass": True, "dates": []},
                           TEST: {"class": "Water", "clf_delta": 0.3, "dw_delta": 0.3, "pass": True, "dates": []}}},
              open(os.path.join(d, "story_shipped_classifier.json"), "w"))
    json.dump({"secret": 1}, open(os.path.join(d, "eval_leak_test.json"), "w"))  # *_test.json: never read
    open(os.path.join(d, "eval_broken_val.json"), "w").write("{not json")


@pytest.fixture
def env(tmp_path):
    root = tmp_path / "root"
    data = root / "data"
    data.mkdir(parents=True)
    for i, d in enumerate(DATES):
        _write_scene(str(data), TRAIN, d, seed=i, change=(i == 1))
        _write_scene(str(data), VAL, d, seed=10 + i)
        _write_scene(str(data), TEST, d, seed=20 + i)
    (root / "evaluation").mkdir()
    (root / "evaluation" / "splits.json").write_text(json.dumps({"train": [TRAIN], "val": [VAL], "test": [TEST]}))
    for p in ("fusion/weights/exp/p2_fake_s0.pt", "semantics/weights/classifier_dw.pt"):
        os.makedirs(os.path.dirname(root / p), exist_ok=True)
        (root / p).write_bytes(b"x")
    _logs(str(root / "logs"))
    cfg = WebConfig(root=str(root), data_dir=str(data), cache_dir=str(root / "web_cache"), logs_dir=str(root / "logs"),
                    splits_path=str(root / "evaluation" / "splits.json"), threads=2)
    calls = []
    app = flask.Flask(__name__)
    app.config.update(CRCD_WEB=cfg, CRCD_WEB_BACKENDS=_fake_backends(calls), CRCD_WEB_MASK_FN=_mask_fn,
                      CRCD_WEB_DIST=str(tmp_path / "dist"), TESTING=True)
    app.register_blueprint(web_api)
    app.register_blueprint(web_ui)
    return {"client": app.test_client(), "cfg": cfg, "calls": calls, "root": root, "tmp": tmp_path}


def _png_size(data):
    from PIL import Image

    im = Image.open(io.BytesIO(data))
    return im.size, im.mode


# ================================================================ catalogue + guard
def test_aois_list_train_and_val_only(env):
    r = env["client"].get("/api/web/aois")
    assert r.status_code == 200
    body = r.get_json()
    names = {a["aoi"] for a in body["aois"]}
    assert names == {TRAIN, VAL}
    assert TEST not in r.get_data(as_text=True)
    a = next(x for x in body["aois"] if x["aoi"] == VAL)
    assert a["split"] == "val" and a["dates"] == DATES and a["dw_dates"] == DATES
    s, w, n, e = a["bounds"]
    assert -90 < s < n < 90 and -180 < w < e < 180 and a["center"][0] == pytest.approx((s + n) / 2, abs=1e-4)
    assert body["counts"] == {"train": 1, "val": 1, "test_withheld": 1, "scenes": 4, "live": 0}


@pytest.mark.parametrize("name", [TEST, TEST.upper(), "Secret_Test"])
def test_test_split_aoi_refused_everywhere(env, name):
    c = env["client"]
    d = DATES[0]
    for resp in (c.get(f"/api/web/aois/{name}"),
                 c.get(f"/api/web/layer/{name}/{d}/s2_rgb.png"),
                 c.get(f"/api/web/cloudy/{name}/{d}.png"),
                 c.post("/api/web/compare", json={"aoi": name, "date": d, "cloud": 0.25, "methods": ["baseline"]}),
                 c.get(f"/api/web/change?aoi={name}&d1={DATES[0]}&d2={DATES[1]}")):
        assert resp.status_code == 403, resp.get_data(as_text=True)
        assert "test split" in resp.get_json()["error"]
    assert not os.path.exists(os.path.join(env["cfg"].cache_dir, "layers", name))
    assert env["calls"] == []  # nothing was run


def test_bad_names_dates_and_unknown_aoi(env):
    c = env["client"]
    assert c.get("/api/web/aois/nope").status_code == 404
    assert c.get(f"/api/web/layer/{VAL}/2020-13-1x/s2_rgb.png").status_code == 400
    assert c.get(f"/api/web/layer/{VAL}/1999-01-01/s2_rgb.png").status_code == 404
    assert c.get(f"/api/web/layer/{VAL}/{DATES[0]}/nope.png").status_code == 404
    assert c.get("/api/web/layer/..%2Fevil/2020-01-01/s2_rgb.png").status_code in (400, 404)


def test_unreadable_splits_fails_closed(env):
    os.remove(env["cfg"].splits_path)
    c = env["client"]
    assert c.get("/api/web/aois").status_code == 503
    assert c.get(f"/api/web/layer/{VAL}/{DATES[0]}/s2_rgb.png").status_code == 503
    assert c.get("/api/web/results").status_code == 503


# ================================================================ layers
@pytest.mark.parametrize("layer", ["s2_rgb", "s2_nir", "s1_false", "dw_labels"])
def test_layers_render_and_cache(env, layer):
    c = env["client"]
    r = c.get(f"/api/web/layer/{VAL}/{DATES[0]}/{layer}.png")
    assert r.status_code == 200 and r.mimetype == "image/png"
    assert _png_size(r.data) == ((W, H), "RGBA")
    path = os.path.join(env["cfg"].cache_dir, "layers", VAL, DATES[0], f"{layer}.png")
    assert os.path.isfile(path)
    assert open(os.path.join(env["cfg"].cache_dir, ".gitignore")).read().strip().endswith("*")
    mtime = os.path.getmtime(path)
    assert c.get(f"/api/web/layer/{VAL}/{DATES[0]}/{layer}.png").status_code == 200
    assert os.path.getmtime(path) == mtime  # served from the disk cache


def test_a_date_whose_image_is_almost_empty_is_not_offered(env, monkeypatch):
    """The export gate refuses a pair with more than 60% nodata, so no page may offer that date. What was looked at is
    remembered, and the study's scene count keeps it (the study used it as exported)."""
    from backend.web import catalog as CAT

    c, d = env["client"], env["cfg"].data_dir
    empty = "2019-03-03"
    _write_scene(d, TRAIN, empty, seed=5)
    with rasterio.open(os.path.join(d, f"{TRAIN}_{empty}_S2.tif"), "r+") as f:
        a = f.read()
        a[:, 4:] = -9999.0
        f.write(a)
    looked, real = [], CAT._nodata_share
    monkeypatch.setattr(CAT, "_nodata_share", lambda p: looked.append(os.path.basename(p)) or real(p))
    body = c.get("/api/web/aois").get_json()
    site = next(a for a in body["aois"] if a["aoi"] == TRAIN)
    assert site["dates"] == DATES and empty not in site["dw_dates"] and "refused" not in site
    assert body["counts"]["scenes"] == 5  # four that open and the empty one
    assert not any(TEST in p for p in looked)  # the test scenes are not even opened
    r = c.get(f"/api/web/layer/{TRAIN}/{empty}/s2_rgb.png")
    assert r.status_code == 404 and "almost empty" in r.get_json()["error"]
    looked.clear()
    assert CAT.Catalog().items(env["cfg"])[TRAIN]["refused"] == [empty] and looked == []  # a new start remembers


def test_an_unexpected_error_names_no_folder_of_the_computer(env, monkeypatch):
    from backend.api import web_routes as WR

    def boom(*a, **k):
        raise RuntimeError(f"cannot read {os.path.join(env['cfg'].root, 'data', 'x.tif')}")

    monkeypatch.setattr(WR.CAT, "counts", boom)
    env["client"].application.config["PROPAGATE_EXCEPTIONS"] = False
    r = env["client"].get("/api/web/aois")
    assert r.status_code == 500 and r.get_json()["error"] == f"RuntimeError: cannot read {os.path.join('data', 'x.tif')}"


def test_the_empty_frame_is_not_drawn_and_a_new_way_of_drawing_redraws(env, monkeypatch):
    """The zeros Earth Engine writes around a scene are transparent in the pictures (black and yellow lines else), and
    a layer drawn before the drawing code last changed is drawn again."""
    from PIL import Image

    from backend.api import web_routes as WR

    c, d = env["client"], env["cfg"].data_dir
    for kind in ("S1", "S2"):
        with rasterio.open(os.path.join(d, f"{VAL}_{DATES[1]}_{kind}.tif"), "r+") as f:
            a = f.read()
            a[:, -3:], a[:, :, -2:] = 0.0, 0.0
            f.write(a)
    for layer in ("s2_rgb", "s2_nir", "s1_false", "dw_labels"):
        alpha = np.asarray(Image.open(io.BytesIO(c.get(f"/api/web/layer/{VAL}/{DATES[1]}/{layer}.png").data)))[..., 3]
        assert not alpha[-3:].any() and not alpha[:, -2:].any() and alpha[5:-3, 5:-2].all(), layer
    path = os.path.join(env["cfg"].cache_dir, "layers", VAL, DATES[1], "s2_rgb.png")
    before = os.stat(path).st_mtime_ns
    c.get(f"/api/web/layer/{VAL}/{DATES[1]}/s2_rgb.png")
    assert os.stat(path).st_mtime_ns == before  # still fresh
    monkeypatch.setattr(WR.R, "CODE_MTIME", os.path.getmtime(path) + 5)
    c.get(f"/api/web/layer/{VAL}/{DATES[1]}/s2_rgb.png")
    assert os.stat(path).st_mtime_ns != before


def test_simultaneous_requests_draw_a_layer_once(env, monkeypatch):
    """Twelve requests for one undrawn layer: one draws it, the rest wait for that file, and none fails."""
    import threading
    import time

    from backend.api import web_routes as WR

    real, drawn = WR.R.layer_png, []

    def slow(scene, layer):
        drawn.append(layer)
        time.sleep(0.1)  # long enough for the others to arrive
        return real(scene, layer)

    monkeypatch.setattr(WR.R, "layer_png", slow)
    app, go, codes = env["client"].application, threading.Barrier(12), []

    def ask():
        c = app.test_client()
        go.wait(10)
        codes.append(c.get(f"/api/web/layer/{VAL}/{DATES[0]}/s2_rgb.png").status_code)

    ts = [threading.Thread(target=ask) for _ in range(12)]
    [t.start() for t in ts]
    [t.join(30) for t in ts]
    assert codes == [200] * 12 and drawn == ["s2_rgb"]


def test_nodata_pixels_are_transparent(env):
    from PIL import Image

    r = env["client"].get(f"/api/web/layer/{VAL}/{DATES[0]}/s2_rgb.png")
    im = np.asarray(Image.open(io.BytesIO(r.data)))
    assert im[0, 0, 3] == 0 and im[10, 10, 3] == 255


# ================================================================ compare
def test_compare_runs_three_methods_and_caches(env):
    c = env["client"]
    body = {"aoi": VAL, "date": DATES[0], "cloud": 0.25, "seed": 1}
    r = c.post("/api/web/compare", json=body)
    assert r.status_code == 200, r.get_data(as_text=True)
    m = r.get_json()
    assert m["cached"] is False and m["settings"]["split"] == "val"
    assert [x["method"] for x in m["methods"]] == list(MT.METHODS)
    assert all(x["status"] == "ok" for x in m["methods"])
    assert m["settings"]["fusion_ckpt"] == "fusion/weights/exp/p2_fake_s0.pt"
    assert m["settings"]["classifier_ckpt"] == "semantics/weights/classifier_dw.pt"
    base, fus, ca = (next(x for x in m["methods"] if x["method"] == k) for k in ("baseline", "fusion", "cloud_aware"))
    assert set(base["images"]) == {"filled", "landcover", "agreement"} and "filled" not in ca["images"]
    assert base["scores"]["psnr_hidden"] is not None and ca["scores"]["psnr_hidden"] is None
    assert 0 <= base["scores"]["miou_hidden"] <= 1 and len(base["scores"]["iou_hidden"]) == 5
    assert 0 < m["scene"]["hidden_fraction"] < 1 and m["label_fractions_hidden"] is not None
    assert "not ground truth" in m["disclaimer"]
    for url in [*m["reference"].values(), *base["images"].values(), *fus["images"].values()]:
        img = c.get(url)
        assert img.status_code == 200 and img.mimetype == "image/png", url
    n_calls = len(env["calls"])
    r2 = c.post("/api/web/compare", json=body).get_json()
    assert r2["cached"] is True and r2["key"] == m["key"] and len(env["calls"]) == n_calls
    r3 = c.post("/api/web/compare", json={**body, "seed": 2}).get_json()
    assert r3["key"] != m["key"]


def test_doubt_is_drawn_only_where_it_holds(env, monkeypatch):
    import zipfile

    import rasterio
    from PIL import Image

    from semantics import sureness as SU

    c = env["client"]
    body = {"aoi": VAL, "date": DATES[0], "cloud": 0.25, "seed": 1, "methods": ["baseline", "fusion", "cloud_aware"]}
    before = c.post("/api/web/compare", json=body).get_json()
    assert all("doubt" not in m["images"] and m["sure"] is None for m in before["methods"])  # another classifier has no numbers
    monkeypatch.setattr(SU, "RECIPE", "classifier_dw")
    monkeypatch.setattr(SU, "WEIGHTS", {"baseline": (0.0, 1.0), "cloud_aware": (0.0, 1.0)})
    monkeypatch.setattr(SU, "HOLDS", {"drawn": ("baseline", "fusion"), "real": ("cloud_aware",)})
    m = c.post("/api/web/compare", json=body).get_json()
    assert m["key"] != before["key"] and m["cached"] is False
    base, fus, gap = m["methods"][1 if m["methods"][0]["method"] == "fusion" else 0], next(x for x in m["methods"] if x["method"] == "fusion"), next(x for x in m["methods"] if x["method"] == "cloud_aware")
    assert "doubt" in base["images"] and "doubt" in fus["images"] and "doubt" not in gap["images"] and gap["sure"] is None
    assert set(base["sure"]) == {"from", "share", "agrees", "rest_agrees"} and base["sure"]["from"] == SU.SURE and 0 <= base["sure"]["share"] <= 1
    legend = [d["color"] for d in c.get("/api/web/meta").get_json()["doubt"]]
    img = np.asarray(Image.open(io.BytesIO(c.get(base["images"]["doubt"]).data)))
    seen = {"#%02x%02x%02x" % tuple(p) for p in img[img[..., 3] > 0][:, :3]}
    assert seen <= set(legend) and abs((img[..., 3] > 0).sum() / (m["scene"]["valid_fraction"] * H * W) - m["scene"]["hidden_fraction"]) < 1e-6
    z = zipfile.ZipFile(io.BytesIO(c.get(f"/api/web/compare/{m['key']}/download.zip").data))
    assert "geotiff/baseline_landcover_sure.tif" in z.namelist() and "geotiff/cloud_aware_landcover_sure.tif" not in z.namelist()
    assert "_landcover_sure.tif" in z.read("README.txt").decode()
    with rasterio.MemoryFile(z.read("geotiff/baseline_landcover_sure.tif")) as mf, mf.open() as f, rasterio.MemoryFile(z.read("geotiff/hidden_mask.tif")) as mh, mh.open() as h:
        percent, hidden = f.read(1), h.read(1) == 1
    assert (percent[hidden] <= 100).all() and (percent[~hidden] == 255).all()


def test_the_drawn_cloud_is_shown_before_a_run_as_the_run_will_see_it(env):
    c = env["client"]
    url = f"/api/web/cloudy/{VAL}/{DATES[0]}.png"
    r = c.get(f"{url}?cloud=0.25&seed=1")
    assert r.status_code == 200 and r.mimetype == "image/png" and _png_size(r.data) == ((W, H), "RGBA")
    assert env["calls"] == []  # nothing is filled for it
    m = c.post("/api/web/compare", json={"aoi": VAL, "date": DATES[0], "cloud": 0.25, "seed": 1, "methods": ["baseline"]}).get_json()
    assert c.get(m["reference"]["input_cloudy"]).data == r.data
    assert c.get(f"{url}?cloud=0.25&seed=2").data != r.data != c.get(f"{url}?cloud=0.5&seed=1").data
    assert c.get(url).status_code == 200  # the settings a page opens with
    for bad in ("cloud=0.9", "cloud=x", "cloud=0.25&seed=-1", "cloud=0.25&seed=1.5", "cloud=0.25&seed=x"):
        assert c.get(f"{url}?{bad}").status_code == 400, bad
    assert c.get(f"/api/web/cloudy/{VAL}/1999-01-01.png").status_code == 404


def test_multidate_fill_names_its_dates_and_follows_the_catalogue(env):
    c = env["client"]
    body = {"aoi": VAL, "date": DATES[0], "cloud": 0.25, "seed": 1, "methods": ["multidate"]}
    m = c.post("/api/web/compare", json=body).get_json()
    r = m["methods"][0]
    assert m["settings"]["multidate"]["refs"] == [DATES[1]] == r["refs"] and 0 <= r["covered"] <= 1
    assert set(r["images"]) == {"filled", "landcover", "agreement"} and r["ckpt"] is None
    import zipfile

    names = zipfile.ZipFile(io.BytesIO(c.get(f"/api/web/compare/{m['key']}/download.zip").data))
    assert f"multi-date fill: from the clear dates {DATES[1]}" in names.read("README.txt").decode()
    # a result without it says nothing about it, and a new clear date asks for a new fill
    assert "multidate" not in c.post("/api/web/compare", json={**body, "methods": ["baseline"]}).get_json()["settings"]
    _write_scene(str(env["cfg"].data_dir), VAL, "2018-01-01", seed=5)
    m2 = c.post("/api/web/compare", json=body).get_json()
    assert m2["key"] != m["key"] and m2["methods"][0]["refs"] == ["2018-01-01", DATES[1]]  # nearest first: 730 and 731 days


def test_updated_map_names_its_old_maps(env):
    c = env["client"]
    body = {"aoi": VAL, "date": DATES[0], "cloud": 0.25, "seed": 1, "methods": ["updated"]}
    m = c.post("/api/web/compare", json=body).get_json()
    r = m["methods"][0]
    assert r["status"] == "ok" and r["refs"] == [DATES[1]] == m["settings"]["updated"]["refs"]
    assert set(r["images"]) == {"landcover", "agreement"} and r["scores"]["psnr_hidden"] is None and r["scores"]["miou_hidden"] is not None
    import zipfile

    z = zipfile.ZipFile(io.BytesIO(c.get(f"/api/web/compare/{m['key']}/download.zip").data))
    text = z.read("README.txt").decode()
    assert f"updated map: from Dynamic World's maps of {DATES[1]}" in text and "multi-date fill:" not in text
    # a date without a map cannot be a start, though its image still helps the fill
    _write_scene(str(env["cfg"].data_dir), VAL, "2018-01-01", seed=5)
    os.remove(os.path.join(str(env["cfg"].data_dir), f"{VAL}_2018-01-01_DW.tif"))
    m2 = c.post("/api/web/compare", json=body).get_json()
    assert m2["settings"]["updated"]["refs"] == [DATES[1]] and "2018-01-01" in m2["settings"]["multidate"]["refs"]


def test_compare_validation(env):
    c = env["client"]
    ok = {"aoi": VAL, "date": DATES[0]}
    assert c.post("/api/web/compare", json={**ok, "cloud": 0.9}).status_code == 400
    assert c.post("/api/web/compare", json={**ok, "seed": -1}).status_code == 400
    assert c.post("/api/web/compare", json={**ok, "seed": 1.5}).status_code == 400
    assert c.post("/api/web/compare", json={**ok, "methods": ["magic"]}).status_code == 400
    assert c.post("/api/web/compare", data="nope", content_type="text/plain").status_code == 400
    # a client can never name an arbitrary file to unpickle
    r = c.post("/api/web/compare", json={**ok, "fusion_ckpt": "../../evil.pt", "methods": ["fusion"]})
    assert r.status_code == 400 and "unknown fusion checkpoint" in r.get_json()["error"]
    assert env["calls"] == []


def test_compare_missing_classifier_degrades(env):
    os.remove(env["root"] / "semantics" / "weights" / "classifier_dw.pt")
    r = env["client"].post("/api/web/compare", json={"aoi": TRAIN, "date": DATES[0], "cloud": 0.3})
    m = r.get_json()
    st = {x["method"]: x for x in m["methods"]}
    assert st["cloud_aware"]["status"] == "unavailable" and st["baseline"]["classifier"] == "rule"
    assert "rule-based" in st["baseline"]["message"]


def test_cached_png_routes_reject_bad_keys(env):
    c = env["client"]
    assert c.get("/api/web/compare/zzz/true_optical.png").status_code == 404
    assert c.get("/api/web/compare/0123456789abcdef0123/..%2Fmanifest.json").status_code == 404
    assert c.get("/api/web/change/0123456789abcdef0123/t1.png").status_code == 404


# ================================================================ change
def test_change_dw_source(env):
    c = env["client"]
    r = c.get(f"/api/web/change?aoi={TRAIN}&d1={DATES[1]}&d2={DATES[0]}&source=dw")  # reversed: ordered server-side
    assert r.status_code == 200, r.get_data(as_text=True)
    m = r.get_json()
    assert (m["settings"]["d1"], m["settings"]["d2"]) == tuple(DATES)
    assert m["by_type"]["urban_gain"] > 0 and m["by_type"]["forest_loss"] > 0
    keys = {c["type"]: tuple(int(c["color"][i:i + 2], 16) for i in (1, 3, 5)) for c in m["change_legend"]}
    assert list(keys) == ["urban_gain", "forest_loss", "water_change", "other"] and set(m["by_type"]) == set(keys)
    assert max(keys["other"]) - min(keys["other"]) > 100  # not a grey: it lies on a grey image
    assert m["top_changes"][0] == {"from": "Forest", "to": "Urban", "fraction": pytest.approx(m["by_type"]["urban_gain"])}
    assert len(m["transitions"]) == 5 and sum(map(sum, m["transitions"])) == pytest.approx(1.0)
    assert m["agreement"] is None
    for url in m["images"].values():
        assert c.get(url).status_code == 200
    assert c.get(f"/api/web/change?aoi={TRAIN}&d1={DATES[0]}&d2={DATES[1]}&source=dw").get_json()["cached"] is True


def test_change_classifier_source_scores_against_dw(env):
    r = env["client"].get(f"/api/web/change?aoi={VAL}&d1={DATES[0]}&d2={DATES[1]}&source=classifier")
    assert r.status_code == 200, r.get_data(as_text=True)
    m = r.get_json()
    assert m["maps"].startswith("trained classifier") and set(m["agreement"]) == {"urban_gain", "forest_loss", "water_change"}
    assert m["settings"]["classifier_ckpt"] == env["client"].get("/api/web/meta").get_json()["checkpoints"]["classifier"]["default"]
    assert ("classify", False) in env["calls"]


def test_change_validation(env):
    c = env["client"]
    assert c.get(f"/api/web/change?aoi={VAL}&d1={DATES[0]}&d2={DATES[0]}").status_code == 400
    assert c.get(f"/api/web/change?aoi={VAL}&d1={DATES[0]}").status_code == 400
    assert c.get(f"/api/web/change?aoi={VAL}&d1={DATES[0]}&d2={DATES[1]}&source=x").status_code == 400


def test_change_zip_download(env):
    """The Change page's ZIP (2026-12-21): CSVs whose shares add up, and GeoTIFFs on the source grid that agree
    with the maps the numbers came from."""
    import csv
    import zipfile

    import rasterio

    c = env["client"]
    m = c.get(f"/api/web/change?aoi={TRAIN}&d1={DATES[0]}&d2={DATES[1]}&source=dw").get_json()
    assert m["pixel_area_m2"] == pytest.approx(100.0) and m["area_km2"] == pytest.approx(m["n_pixels"] * 1e-4)
    assert set(m["geotiffs"]) == {"t1_landcover.tif", "t2_landcover.tif", "change_type.tif", "transition.tif"}
    r = c.get(f"/api/web/change/{m['key']}/download.zip")
    assert r.status_code == 200 and r.mimetype == "application/zip"
    assert f"crcd_change_{TRAIN}_{DATES[0]}_{DATES[1]}_dw.zip" in r.headers["Content-Disposition"]
    z = zipfile.ZipFile(io.BytesIO(r.data))
    names = set(z.namelist())
    assert {"README.txt", "transitions.csv", "class_shares.csv", "manifest.json", "images/change.png",
            *(f"geotiff/{f}" for f in m["geotiffs"])} <= names
    assert "agreement_vs_dw.csv" not in names  # the DW source has nothing to agree with
    rows = list(csv.DictReader(io.StringIO(z.read("transitions.csv").decode())))
    assert len(rows) == 25 and sum(float(x["fraction_of_pixels"]) for x in rows) == pytest.approx(1.0)
    assert sum(int(x["pixels"]) for x in rows) == m["n_pixels"]
    fu = [x for x in rows if (x["from_class"], x["to_class"]) == ("Forest", "Urban")][0]
    assert float(fu["area_km2"]) == pytest.approx(float(fu["fraction_of_pixels"]) * m["area_km2"])
    shares = list(csv.DictReader(io.StringIO(z.read("class_shares.csv").decode())))
    assert [x["class"] for x in shares] == m["classes"]

    def tif(name):
        with rasterio.MemoryFile(z.read(f"geotiff/{name}")) as mf, mf.open() as t:
            return t.read(1), t.crs, t.transform, t.nodata

    with rasterio.open(os.path.join(env["cfg"].data_dir, f"{TRAIN}_{DATES[0]}_S2.tif")) as src:
        crs, tr = src.crs, src.transform
    t1, c1, g1, nd = tif("t1_landcover.tif")
    t2, *_ = tif("t2_landcover.tif")
    ct, *_ = tif("change_type.tif")
    tt, c4, g4, _ = tif("transition.tif")
    assert (c1, g1, c4, g4, nd) == (crs, tr, crs, tr, 255)
    ok = t1 != 255
    assert ok.sum() == m["n_pixels"] and np.array_equal(ok, t2 != 255) and np.array_equal(ok, ct != 255)
    np.testing.assert_array_equal(tt[ok], 10 * t1[ok] + t2[ok])
    assert np.array_equal(ct[ok] == 0, t1[ok] == t2[ok])  # code 0 exactly where nothing changed
    assert (ct[ok] == 1).mean() == pytest.approx(m["by_type"]["urban_gain"])  # urban gain is painted first
    assert (ct[ok] == 4).mean() == pytest.approx(m["by_type"]["other"])
    assert (t1[ok] != t2[ok]).mean() == pytest.approx(m["changed_fraction"])
    assert "not ground truth" in z.read("README.txt").decode()
    assert c.get("/api/web/change/0123456789abcdef0123/download.zip").status_code == 404
    assert c.get("/api/web/change/nothex/download.zip").status_code == 404


def test_change_zip_has_the_classifier_agreement(env):
    import zipfile

    c = env["client"]
    m = c.get(f"/api/web/change?aoi={VAL}&d1={DATES[0]}&d2={DATES[1]}&source=classifier").get_json()
    z = zipfile.ZipFile(io.BytesIO(c.get(f"/api/web/change/{m['key']}/download.zip").data))
    rows = z.read("agreement_vs_dw.csv").decode().splitlines()
    assert rows[0] == "change_type,precision_vs_dw,recall_vs_dw,f1_vs_dw,dw_fraction" and len(rows) == 4


# ================================================================ meta + results
def test_meta(env):
    m = env["client"].get("/api/web/meta").get_json()
    assert [x["id"] for x in m["methods"]] == list(MT.METHODS)
    assert [x["name"] for x in m["classes"]] == ["Forest", "Agriculture", "Urban", "Bare Land", "Water"]
    assert m["counts"]["test_withheld"] == 1 and m["checkpoints"]["fusion"]["default"].endswith("p2_fake_s0.pt")
    assert set(m["checkpoints"]) == {"fusion", "classifier"}
    assert all(o["label"] and o["group"] for g in m["checkpoints"].values() for o in g["options"])
    assert TEST not in json.dumps(m)


def test_results_normalised_scrubbed_and_degrading(env):
    r = env["client"].get("/api/web/results")
    assert r.status_code == 200
    body = r.get_json()
    text = json.dumps(body)
    assert TEST not in text and "secret" not in text  # test AOI scrubbed, *_test.json never read
    fe = body["fusion_eval"][0]
    assert fe["run"] == "e01_crcdnet_v2" and fe["ckpt"] == "e01_crcdnet_v2"
    g = fe["levels"]["headline_25"]["gain"]["psnr"]
    assert g["mean"] == pytest.approx(0.41) and g["ci95"] == [0.21, 0.64]
    assert fe["levels"]["headline_25"]["downstream"]["gaussian_fill"] == pytest.approx(0.46)
    assert fe["levels"]["headline_25"]["hidden"] == 0.295 and fe["levels"]["low_10"]["hidden"] is None
    lc = body["landcover"][0]["levels"]["headline_25"]
    assert {x["pipeline"] for x in lc["rows"]} == {"nofill", "gaussian"}
    assert lc["contrasts"][0]["diff"] == pytest.approx(-0.018) and lc["contrasts"][0]["p_le_0"] == pytest.approx(0.81)
    assert lc["contrasts"][0]["p"] is None  # a one-sided P(diff <= 0) is never reported as a two-sided p
    assert body["training_runs"][0]["protocol"] == "P2"
    assert [s["aoi"] for s in body["stories"][0]["stories"]] == [VAL]
    assert any(e["file"].endswith("eval_broken_val.json") for e in body["errors"])
    assert any("stageA" in m for m in body["missing"]) and any("classifier_benchmark" in m for m in body["missing"])
    assert body["stage_a"] is None
    assert body["superseded"] == []
    # who the study is does not depend on which weights or scenes this computer has: here there are no real ones
    st = body["study"]
    assert (st["fusion"], st["classifier"]) == ("r2_d5_w64_early__l1_ssim__refine", "c01_p2_saropt")
    assert (st["train"], st["val"], st["test"]) == (1, 1, 1) and st["classifiers"][st["classifier"]] == "radar + optical"


def test_results_rescored_eval_replaces_its_original(env):
    logs = env["cfg"].logs_dir
    orig = json.load(open(os.path.join(logs, "eval_e01_crcdnet_v2_val.json")))
    rescored = json.loads(json.dumps(orig))
    rescored["levels"]["headline_25"]["bootstrap_model_vs_gaussian"]["ssim_composite"] = {"mean_gain": 0.009}
    json.dump(rescored, open(os.path.join(logs, "eval_E_e01_crcdnet_v2_val.json"), "w"))
    other = json.loads(json.dumps(orig))
    other["ckpt"] = "fusion\\weights\\exp\\something_else.pt"  # same name pattern, different checkpoint: not a rescore
    json.dump(orig, open(os.path.join(logs, "eval_p2_unet_full_s0_val.json"), "w"))
    json.dump(other, open(os.path.join(logs, "eval_E_p2_unet_full_s0_val.json"), "w"))
    json.dump(orig, open(os.path.join(logs, "eval_E_orphan_val.json"), "w"))  # no original to replace

    body = env["client"].get("/api/web/results").get_json()
    runs = [e["run"] for e in body["fusion_eval"]]
    assert "e01_crcdnet_v2" not in runs and runs.count("E_e01_crcdnet_v2") == 1
    fe = next(e for e in body["fusion_eval"] if e["run"] == "E_e01_crcdnet_v2")
    assert fe["supersedes"] == "eval_e01_crcdnet_v2_val.json" and "ssim_composite" in fe["levels"]["headline_25"]["gain"]
    assert {"p2_unet_full_s0", "E_p2_unet_full_s0", "E_orphan"} <= set(runs)
    assert body["superseded"] == [{"file": "eval_e01_crcdnet_v2_val.json", "by": "eval_E_e01_crcdnet_v2_val.json"}]


def test_supersede_rescored_keeps_order_and_needs_same_split():
    from backend.web.results import supersede_rescored

    evals = [{"run": "a", "file": "eval_a_val.json", "ckpt": "a", "split": "val"},
             {"run": "b", "file": "eval_b_val.json", "ckpt": "b", "split": "val"},
             {"run": "E_b", "file": "eval_E_b_val.json", "ckpt": "b", "split": "val"},
             {"run": "E_a", "file": "eval_E_a_val.json", "ckpt": "a", "split": "train"}]
    kept, replaced = supersede_rescored(evals)
    assert [e["run"] for e in kept] == ["a", "E_b", "E_a"]
    assert replaced == [{"file": "eval_b_val.json", "by": "eval_E_b_val.json"}]
    assert supersede_rescored([]) == ([], [])


def test_results_stage_a_appears_when_written(env):
    sa = os.path.join(env["cfg"].logs_dir, "stageA")
    os.makedirs(sa)
    json.dump({"name": "r0_d4_w32_early", "config": {"arch": "flex", "depth": 4},  # the search saved its scores flat
               "select": {"iter": 150, "psnr": 21.0, "ssim": 0.41, "rmse": 0.05, "sam_deg": 7.3}},
              open(os.path.join(sa, "r0_d4_w32_early.json"), "w"))
    json.dump({"n_rung0": 63, "promoted": ["r0_d4_w32_early"]}, open(os.path.join(sa, "promote1.json"), "w"))
    body = env["client"].get("/api/web/results").get_json()
    assert body["stage_a"]["runs"][0]["name"] == "r0_d4_w32_early" and "promote1" in body["stage_a"]["deciders"]
    assert body["stage_a"]["runs"][0]["metrics"]["trained_crcdnet"]["psnr"] == 21.0


def test_results_without_logs(env):
    import shutil

    shutil.rmtree(env["cfg"].logs_dir)
    body = env["client"].get("/api/web/results").get_json()
    assert body["fusion_eval"] == [] and body["missing"]


# ================================================================ app wiring + built app
def test_spa_route_and_app_registration(env):
    c = env["client"]
    r = c.get("/app/")
    assert r.status_code == 404 and "npm run build" in r.get_json()["error"]
    dist = env["tmp"] / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>CRCD-Net</title>")
    (dist / "assets" / "a.js").write_text("console.log(1)")
    assert b"CRCD-Net" in c.get("/app/").data and b"CRCD-Net" in c.get("/app/explorer").data
    assert c.get("/app/assets/a.js").data == b"console.log(1)"
    (dist / "assets" / "w.mjs").write_text("self.onmessage = () => {}")
    r = c.get("/app/assets/w.mjs")
    assert r.status_code == 200 and r.mimetype == "text/javascript"  # module workers need a JS MIME type
    r = c.get("/app/assets/Explorer-OldBuild.js")  # asked for by a tab from before the last build
    assert r.status_code == 404 and "reload" in r.get_json()["error"]


def test_built_app_caching(env):
    """Hashed build assets are cached for a year as immutable; the page shell is revalidated on every visit."""
    c = env["client"]
    dist = env["tmp"] / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>CRCD-Net</title>")
    (dist / "assets" / "index-AbC123.js").write_text("console.log(1)")
    (dist / "favicon.svg").write_text("<svg/>")
    a = c.get("/app/assets/index-AbC123.js")
    assert a.cache_control.max_age == 31536000 and a.cache_control.immutable
    for url in ("/app/", "/app/explorer", "/app/favicon.svg"):
        r = c.get(url)
        assert r.status_code == 200 and r.cache_control.no_cache and r.cache_control.max_age == 0, url
        assert not r.cache_control.immutable, url


def test_main_app_registers_web_blueprints():
    import app as main_app

    rules = {r.rule for r in main_app.app.url_map.iter_rules()}
    assert {"/api/web/meta", "/api/web/compare", "/api/web/results", "/api/web/provenance", "/app/"} <= rules
    assert "/api/health" in rules  # the existing API is untouched


# ================================================================ provenance (tests/test_change_story.py has the rest)
def test_date_parsing():
    from backend.web import provenance as PRV

    assert PRV.parse_dates(None, ["a", "b", "c"]) == ["a", "b", "c"]
    assert PRV.parse_dates(None, [f"d{i}" for i in range(10)]) == [f"d{i}" for i in range(2, 10)]
    assert PRV.parse_dates("c, a,a", ["a", "b", "c"]) == ["a", "c"]
    for bad in ("a", "a,z"):
        with pytest.raises(Exception):
            PRV.parse_dates(bad, ["a", "b", "c"])
    lm = np.array([[0, 0, 1], [2, 0, 3]])
    mask = np.array([[False, True, True], [True, False, True]])  # a pixel that is not shown does not count
    sh = PRV.map_shares(lm, PRV.LIKELIHOOD, mask, n_valid=6)
    assert [r["pixels"] for r in sh] == [1, 1, 1, 1] and abs(sum(r["fraction"] for r in sh) - 4 / 6) < 1e-12


# ================================================================ live areas (Earth Engine on request; faked here)
LIVE_BOX = [10.0, 45.0, 10.03, 45.02]  # ~2.4 x 2.2 km, far from the synthetic scenes
LIVE_BODY = {"bbox": LIVE_BOX, "start": "2020-01-01", "end": "2021-01-01", "n_dates": 4}


def _fake_pull(calls, fail=()):
    def pull(cfg, req, date, log):
        calls.append(date)
        if date in fail:
            raise RuntimeError(f"no cloud-free Sentinel-2 image near {date}\nsecond line")
        log(f"{date}: fake pull")
        _write_scene(cfg.live, req["aoi"], date, seed=len(calls))
    return pull


def test_live_helpers():
    from backend.web import live as LIVE
    import datetime as dt

    assert LIVE.live_name([77.5946, 12.9716, 77.61, 13.0012]) == "live_12p9716_77p5946_13p0012_77p6100"
    assert LIVE.live_name([-0.1, -1.5, 0.1, -1.4]) == "live_m1p5000_m0p1000_m1p4000_0p1000"
    assert LIVE.spread_dates(dt.date(2020, 1, 1), dt.date(2020, 12, 31), 4) == \
        ["2020-01-01", "2020-05-02", "2020-08-31", "2020-12-31"]
    # whole years apart: the same day of other years (web/src/lib/live.test.ts pins the same dates)
    spread = lambda a, b, n: LIVE.spread_dates(dt.date.fromisoformat(a), dt.date.fromisoformat(b), n)
    assert spread("2020-02-01", "2026-02-01", 4) == ["2020-02-01", "2022-02-01", "2024-02-01", "2026-02-01"]
    assert spread("2021-12-20", "2025-12-20", 4) == ["2021-12-20", "2022-12-20", "2024-12-20", "2025-12-20"]
    assert spread("2020-02-01", "2024-02-20", 3) == ["2020-02-01", "2022-02-01", "2024-02-20"]
    assert spread("2020-12-25", "2023-01-05", 3) == ["2020-12-25", "2021-12-25", "2023-01-05"]
    assert spread("2020-02-29", "2023-02-28", 4) == ["2020-02-29", "2021-02-28", "2022-02-28", "2023-02-28"]
    assert spread("2020-02-01", "2022-02-01", 4) == ["2020-02-01", "2020-10-02", "2021-06-02", "2022-02-01"]
    assert spread("2020-02-01", "2024-08-01", 3) == ["2020-02-01", "2022-05-03", "2024-08-01"]
    for years in range(1, 10):  # always n different dates, in order, no closer than the server asks for
        for n in range(2, 7):
            d = [dt.date.fromisoformat(x) for x in spread("2017-04-01", f"{2017 + years}-04-01", n)]
            assert len(d) == n and all((b - a).days >= LIVE.MIN_GAP_DAYS for a, b in zip(d, d[1:]))
    w, h = LIVE.side_km(LIVE_BOX)
    assert 2.0 < w < 2.6 and 2.1 < h < 2.3
    lim = LIVE.limits(dt.date(2026, 12, 8))
    assert lim["latest"] == "2026-11-28" and lim["n_dates"]["default"] == 4 and "not evidence" in lim["disclaimer"]


def test_live_request_validation(env):
    c = env["client"]
    bad = [
        None,
        {**LIVE_BODY, "bbox": [10, 45, 10.03]},
        {**LIVE_BODY, "bbox": [10.03, 45, 10.0, 45.02]},  # west > east
        {**LIVE_BODY, "bbox": [10, 45, 10.005, 45.02]},  # 0.4 km wide
        {**LIVE_BODY, "bbox": [10, 45, 10.2, 45.2]},  # ~15 x 22 km
        {**LIVE_BODY, "bbox": [10, 45, "x", 45.02]},
        {**LIVE_BODY, "start": "2015-01-01"},
        {**LIVE_BODY, "end": "2099-01-01"},
        {**LIVE_BODY, "start": "2020-13-01"},
        {**LIVE_BODY, "end": "2020-02-01"},  # 31 days for 4 dates
        {**LIVE_BODY, "n_dates": 9},
        {**LIVE_BODY, "n_dates": True},
    ]
    for body in bad:
        r = c.post("/api/web/live", json=body)
        assert r.status_code == 400, (body, r.get_json())
    assert c.get("/api/web/meta").get_json()["live"]["max_area_km2"] == 25.0


def test_live_refuses_boxes_over_test_sites_and_fails_closed(env):
    from dashboard.leaflet_map import bounds_from_geotiff

    calls = []
    env["client"].application.config.update(CRCD_WEB_LIVE_PULL=_fake_pull(calls), CRCD_WEB_LIVE_SYNC=True)
    s, w, n, e = bounds_from_geotiff(os.path.join(env["cfg"].data_dir, f"{TEST}_{DATES[0]}_S2.tif"))
    box = [round(w - 0.005, 4), round(s - 0.005, 4), round(w + 0.02, 4), round(s + 0.015, 4)]  # covers its corner
    r = env["client"].post("/api/web/live", json={**LIVE_BODY, "bbox": box})
    assert r.status_code == 403 and TEST not in json.dumps(r.get_json()) and "test" in r.get_json()["error"]
    near = [round(e + 0.004, 4), s, round(e + 0.03, 4), round(s + 0.02, 4)]  # inside the 1 km margin
    assert env["client"].post("/api/web/live", json={**LIVE_BODY, "bbox": near}).status_code == 403
    (env["root"] / "evaluation" / "splits.json").write_text("{not json")
    r = env["client"].post("/api/web/live", json=LIVE_BODY)
    assert r.status_code == 503 and calls == []


def test_live_pull_lists_and_serves_the_area_outside_the_study(env):
    c = env["client"]
    calls = []
    c.application.config.update(CRCD_WEB_LIVE_PULL=_fake_pull(calls, fail={"2020-05-02"}), CRCD_WEB_LIVE_SYNC=True)
    before = c.get("/api/web/aois").get_json()["counts"]
    r = c.post("/api/web/live", json=LIVE_BODY)
    assert r.status_code == 202
    job = r.get_json()
    aoi = "live_45p0000_10p0000_45p0200_10p0300"
    assert job["aoi"] == aoi and job["state"] == "done" and job["done"] == job["total"] == 4
    assert job["ok"] == ["2020-01-01", "2020-09-01", "2021-01-01"] and list(job["failed"]) == ["2020-05-02"]
    assert "second line" not in job["failed"]["2020-05-02"]
    assert c.get(f"/api/web/live/jobs/{job['id']}").get_json()["state"] == "done"
    assert c.get("/api/web/live/jobs").get_json()["jobs"][0]["id"] == job["id"]
    assert c.get("/api/web/live/jobs/nothex").status_code == 404
    body = c.get("/api/web/aois").get_json()
    item = next(a for a in body["aois"] if a["aoi"] == aoi)
    assert item["split"] == "live" and item["dates"] == job["ok"] and item["dw_dates"] == job["ok"]
    assert body["counts"]["live"] == 1 and body["counts"]["scenes"] == before["scenes"]
    assert c.get(f"/api/web/layer/{aoi}/2020-01-01/s2_rgb.png").status_code == 200
    r = c.get(f"/api/web/change?aoi={aoi}&d1=2020-01-01&d2=2021-01-01&source=dw")
    assert r.status_code == 200 and r.get_json()["settings"]["aoi"] == aoi
    # saved apart from the study's data/, with a .gitignore of '*'
    live = env["cfg"].live
    assert os.path.dirname(live) == env["cfg"].data_dir and open(os.path.join(live, ".gitignore")).read().endswith("*\n")
    assert not [f for f in os.listdir(env["cfg"].data_dir) if f.startswith("live_")]
    # the same box again: finished dates are not pulled twice
    calls.clear()
    job2 = c.post("/api/web/live", json=LIVE_BODY).get_json()
    assert calls == ["2020-05-02"] and job2["ok"] == ["2020-01-01", "2020-09-01", "2021-01-01"]


def test_live_jobs_one_at_a_time_and_total_failure(env):
    from backend.web import live as LIVE

    jobs = LIVE.Jobs()
    req = LIVE.parse_request(LIVE_BODY, env["cfg"])
    gate = __import__("threading").Event()

    def slow(cfg, r, d, log):
        gate.wait(5)
        raise RuntimeError("no radar pass")

    first = jobs.start(env["cfg"], req, slow, background=True)
    with pytest.raises(LIVE.Busy):
        jobs.start(env["cfg"], req, slow, background=True)
    gate.set()
    for _ in range(100):
        if jobs.get(first["id"])["state"] == "failed":
            break
        __import__("time").sleep(0.05)
    done = jobs.get(first["id"])
    assert done["state"] == "failed" and done["ok"] == [] and len(done["failed"]) == 4 and done["error"]
    assert done["finished"] and done["seconds"] is not None


def test_compare_zip_download(env):
    import zipfile

    c = env["client"]
    m = c.post("/api/web/compare", json={"aoi": VAL, "date": DATES[0], "cloud": 0.25, "seed": 1}).get_json()
    r = c.get(f"/api/web/compare/{m['key']}/download.zip")
    assert r.status_code == 200 and r.mimetype == "application/zip"
    assert f"crcd_compare_{VAL}_{DATES[0]}_c25_s1.zip" in r.headers["Content-Disposition"]
    z = zipfile.ZipFile(io.BytesIO(r.data))
    names = set(z.namelist())
    assert {"README.txt", "scores.csv", "manifest.json", "images/true_optical.png", "images/fusion_filled.png"} <= names
    rows = z.read("scores.csv").decode().splitlines()
    assert rows[0].startswith("method,label,status,psnr_hidden_db") and len(rows) == 1 + len(MT.METHODS)
    readme = z.read("README.txt").decode()
    assert "not ground truth" in readme
    assert "fusion checkpoint: " in readme and "classifier checkpoint: " in readme  # path plus a plain name
    assert any(ln.startswith("fusion checkpoint: ") and "(" in ln for ln in readme.splitlines())
    # GeoTIFFs (2026-12-21): same grid and CRS as the input, visible pixels untouched, hidden mask matches the manifest
    import rasterio

    assert {"geotiff/hidden_mask.tif", "geotiff/fusion_filled.tif", "geotiff/fusion_landcover.tif",
            "geotiff/baseline_filled.tif", "geotiff/cloud_aware_landcover.tif"} <= names
    assert set(m["geotiffs"]) == {n.split("/", 1)[1] for n in names if n.startswith("geotiff/")}
    assert not any(n.startswith("geotiff/cloud_aware_filled") for n in names)  # no fill: no filled image
    with rasterio.open(os.path.join(env["cfg"].data_dir, f"{VAL}_{DATES[0]}_S2.tif")) as src:
        s2, crs, tr = src.read(), src.crs, src.transform
    with rasterio.MemoryFile(z.read("geotiff/hidden_mask.tif")) as mf, mf.open() as h:
        hm = h.read(1)
        assert h.crs == crs and h.transform == tr and h.nodata == 255
    with rasterio.MemoryFile(z.read("geotiff/fusion_filled.tif")) as mf, mf.open() as f:
        fill = f.read()
        assert f.crs == crs and f.transform == tr and f.count == s2.shape[0] and f.dtypes[0] == "float32"
    vis = hm == 0
    assert vis.any() and (hm == 1).any()
    np.testing.assert_array_equal(fill[:, vis], s2[:, vis])  # only hidden pixels are filled
    assert abs((hm == 1).sum() / (hm != 255).sum() - m["scene"]["hidden_fraction"]) < 1e-9
    with rasterio.MemoryFile(z.read("geotiff/fusion_landcover.tif")) as mf, mf.open() as lc:
        cls = lc.read(1)
        assert lc.dtypes[0] == "uint8" and set(np.unique(cls)) <= set(range(5)) | {255}
    assert "geotiff/" in z.read("README.txt").decode()
    assert c.get("/api/web/compare/0123456789abcdef0123/download.zip").status_code == 404
    assert c.get("/api/web/compare/nothex/download.zip").status_code == 404


def test_baseline_two_date_difference(env):
    c = env["client"]
    r = c.get(f"/api/web/baseline?aoi={TRAIN}&d1={DATES[1]}&d2={DATES[0]}")
    assert r.status_code == 200, r.get_data(as_text=True)
    m = r.get_json()
    assert m["cached"] is False and m["settings"]["d1"] == DATES[0] and m["settings"]["d2"] == DATES[1]
    st = m["stats"]
    assert st["valid_pixels"] > 0 and 0 <= st["changed_fraction"] <= 1 and st["threshold_method"] == "otsu"
    assert abs(st["changed_area_km2"] - st["changed_pixels"] * 1e-4) < 1e-9
    assert "not land-cover change" in m["disclaimer"] and m["direction"]["label"]
    for url in m["images"].values():
        img = c.get(url)
        assert img.status_code == 200 and img.mimetype == "image/png", url
    assert c.get(f"/api/web/baseline?aoi={TRAIN}&d1={DATES[0]}&d2={DATES[1]}").get_json()["cached"] is True
    assert c.get(f"/api/web/baseline?aoi={TEST}&d1={DATES[0]}&d2={DATES[1]}").status_code == 403
    assert c.get(f"/api/web/baseline?aoi={TRAIN}&d1={DATES[0]}&d2={DATES[0]}").status_code == 400
    assert c.get(f"/api/web/baseline?aoi={TRAIN}&d1={DATES[0]}").status_code == 400


def test_large_json_is_gzipped_only_when_accepted(env):
    """/results is the biggest JSON answer; gzip only when the client asks for it, and the body decodes to the same
    document. Small answers and clients without gzip get plain JSON."""
    import gzip as _gz

    c = env["client"]
    plain = c.get("/api/web/results")
    assert plain.status_code == 200 and "Content-Encoding" not in plain.headers
    zipped = c.get("/api/web/results", headers={"Accept-Encoding": "gzip, deflate"})
    assert zipped.status_code == 200
    if len(plain.data) >= 2048:
        assert zipped.headers.get("Content-Encoding") == "gzip"
        assert "Accept-Encoding" in zipped.headers.get("Vary", "")
        assert json.loads(_gz.decompress(zipped.data)) == plain.get_json()
    else:
        assert "Content-Encoding" not in zipped.headers
    small = c.get("/api/web/aois", headers={"Accept-Encoding": "gzip"})
    assert small.status_code == 200
    if len(c.get("/api/web/aois").data) < 2048:
        assert "Content-Encoding" not in small.headers


def test_checkpoint_options_have_plain_labels():
    """Every checkpoint the picker offers carries a plain label and a group; the study's model is named as such."""
    from backend.web.compare import describe_checkpoint as d
    assert d("fusion", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt") == {
        "label": "Final model, seed 0", "group": "The study's model"}
    assert d("fusion", "fusion/weights/stageA/r2_d3_w48_early__l1_ssim_sam_s1.pt")["label"] == \
        "Depth 3, width 48, early fusion, L1 + SSIM + SAM, seed 1"
    assert d("fusion", "fusion/weights/postP5/m3_long3k_sardrop_s1.pt")["group"] == "Trained after the study"
    assert d("classifier", "semantics/weights/exp/c01_p2_saropt_s2.pt") == {
        "label": "Classifier, radar + optical, seed 2", "group": "The study's classifier"}
    assert d("fusion", "somewhere/unknown_thing.pt") == {"label": "unknown_thing", "group": "Other"}


def test_web_default_fusion_switch_applies_only_to_an_offered_file(tmp_path, monkeypatch):
    """Program M's keep switch: set on 2026-12-28 to v2 seed 0 (the LORO keep rule kept it); off gives the Stage A
    winner; when set, only a finished, offered file becomes the default, and CRCD_FUSION_CKPT still wins."""
    from backend.web import compare as CMP
    from backend.web.config import WebConfig
    from dashboard import methods as MT
    assert CMP.WEB_DEFAULT_FUSION == "fusion/weights/postP5/m3_long3k_sardrop_s0.pt"
    monkeypatch.setattr(CMP, "WEB_DEFAULT_FUSION", None)
    root = tmp_path
    for rel in ("fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt",
                "fusion/weights/postP5/m3_long3k_sardrop_s0.pt"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(b"")
    cfg = WebConfig(root=str(root), data_dir=str(root / "data"), cache_dir=str(root / "c"), logs_dir=str(root / "logs"),
                    splits_path=str(root / "s.json"))
    monkeypatch.delenv(MT.ENV_FUSION, raising=False)
    v2 = "fusion/weights/postP5/m3_long3k_sardrop_s0.pt"
    winner = "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt"
    assert CMP.checkpoint_options("fusion", cfg)["default"] == winner
    assert CMP.checkpoint_options("fusion", cfg)["default_source"] == "discovered"
    monkeypatch.setattr(CMP, "WEB_DEFAULT_FUSION", v2)
    assert CMP.checkpoint_options("fusion", cfg)["default"] == winner  # not finished: no .done marker, not offered
    (root / "logs/postP5/train").mkdir(parents=True)
    (root / "logs/postP5/train/m3_long3k_sardrop_s0.done").write_bytes(b"")
    assert CMP.checkpoint_options("fusion", cfg)["default"] == v2
    assert CMP.checkpoint_options("fusion", cfg)["default_source"] == "program_m"
    assert CMP.resolve_checkpoint("fusion", "default", cfg) == v2
    assert CMP.checkpoint_options("classifier", cfg)["default"] != v2
    monkeypatch.setenv(MT.ENV_FUSION, "x/custom.pt")
    assert CMP.checkpoint_options("fusion", cfg)["default"] == "x/custom.pt"
    assert CMP.checkpoint_options("fusion", cfg)["default_source"] == "env"


def test_threads_follow_the_computer_unless_a_number_is_set(tmp_path):
    from backend.web.config import from_env, own_threads
    assert [own_threads(n) for n in (1, 2, 4, 8, 12, 16, 22, 64)] == [2, 2, 2, 4, 6, 8, 8, 8]
    assert from_env(str(tmp_path), {}).threads == own_threads()
    assert from_env(str(tmp_path), {"CRCD_WEB_THREADS": "3"}).threads == 3
    assert from_env(str(tmp_path), {"CRCD_WEB_THREADS": "many"}).threads == own_threads()


def test_the_comparison_and_the_change_page_have_their_own_default_classifier(tmp_path, monkeypatch):
    """The class-balanced classifier agrees best after the multi-date fill, so a comparison starts with it; the known
    changes were checked with the study's classifier, so the Change page keeps that one."""
    from backend.web import compare as CMP
    from backend.web.config import WebConfig
    from dashboard import methods as MT
    study, balanced = "semantics/weights/exp/c01_p2_saropt_s0.pt", "semantics/weights/exp/c06_p2_balanced_s0.pt"
    monkeypatch.delenv(MT.ENV_CLASSIFIER, raising=False)
    cfg = WebConfig(root=str(tmp_path), data_dir=str(tmp_path / "data"), cache_dir=str(tmp_path / "c"),
                    logs_dir=str(tmp_path / "logs"), splits_path=str(tmp_path / "s.json"))
    (tmp_path / study).parent.mkdir(parents=True)
    (tmp_path / study).write_bytes(b"")
    assert CMP.WEB_DEFAULT_CLASSIFIER == balanced
    got = CMP.checkpoint_options("classifier", cfg)
    assert (got["default"], got["default_source"]) == (study, "discovered")  # not on this computer: the study's
    (tmp_path / balanced).write_bytes(b"")
    got = CMP.checkpoint_options("classifier", cfg)
    assert (got["default"], got["default_source"]) == (balanced, "section_t")
    assert CMP.resolve_checkpoint("classifier", None, cfg) == balanced
    monkeypatch.setenv(MT.ENV_CLASSIFIER, "x/own.pt")
    assert CMP.checkpoint_options("classifier", cfg)["default"] == "x/own.pt"


def test_a_run_keeps_to_its_threads():
    """numpy's and scikit-learn's threads are capped during a run, as PyTorch's are, and given back afterwards."""
    pools = pytest.importorskip("threadpoolctl").threadpool_info
    import torch

    from backend.web.compare import limited_threads
    from fusion.multidate import boosted_trees

    boosted_trees()  # scikit-learn's own pool is there only once it is loaded
    before, torch_before = {p["filepath"]: p["num_threads"] for p in pools()}, torch.get_num_threads()
    assert len(before) >= 2
    with pytest.raises(RuntimeError):
        with limited_threads(2):
            assert max(p["num_threads"] for p in pools()) <= 2 and torch.get_num_threads() == 2
            raise RuntimeError("a run that fails gives them back too")
    assert {p["filepath"]: p["num_threads"] for p in pools()} == before and torch.get_num_threads() == torch_before
