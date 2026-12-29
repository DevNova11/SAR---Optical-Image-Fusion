"""Explorer real-cloud mode (backend/web/realclouds.py, /api/web/realclouds and /api/web/realcompare) on synthetic
real-cloud exports in a temp dir with fake model backends. No data/ file, no model, no test-split file is touched.
"""
import io
import json
import os
import sys
import zipfile

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

rasterio = pytest.importorskip("rasterio")
flask = pytest.importorskip("flask")

import test_web_api as T  # noqa: E402  (scene writer and fake backends)
from backend.api.web_routes import web_api  # noqa: E402
from backend.web import realclouds as RC  # noqa: E402
from backend.web.config import WebConfig  # noqa: E402
from dashboard import methods as MT  # noqa: E402

H, W = T.H, T.W
T_CLOUDY, T_REF = "2021-03-10", "2021-03-05"


def _tif(path, arr, dtype, nodata, names=None):
    from rasterio.transform import from_origin

    arr = np.asarray(arr)
    with rasterio.open(path, "w", driver="GTiff", width=W, height=H, count=arr.shape[-1], dtype=dtype, nodata=nodata,
                       crs="EPSG:32643", transform=from_origin(780000, 1430000, 10, 10)) as dst:
        dst.write(np.moveaxis(arr, -1, 0).astype(dtype))
        if names:
            dst.descriptions = tuple(names)
        dst.update_tags(t_ref=T_REF, gap_days="-5")


def _write_pair(real, aoi, t, seed=0, labels=True):
    rng = np.random.default_rng(seed)
    pairs, masks = os.path.join(real, "pairs"), os.path.join(real, "masks")
    os.makedirs(pairs, exist_ok=True)
    os.makedirs(masks, exist_ok=True)
    s1 = np.stack([rng.uniform(-20, -5, (H, W)), rng.uniform(-27, -12, (H, W))], -1)
    ref = rng.uniform(0.02, 0.3, (H, W, 4))
    s2 = ref.copy()
    hide = np.zeros((H, W), bool)
    hide[8:30, 10:34] = True
    cloud = hide.copy()
    cloud[24:30] = False
    shadow = hide & ~cloud
    s2[cloud] = 0.45  # bright cloud in the input
    _tif(os.path.join(pairs, f"{aoi}_{t}_S1.tif"), s1, "float32", -9999.0)
    _tif(os.path.join(pairs, f"{aoi}_{t}_S2.tif"), s2, "float32", -9999.0)
    _tif(os.path.join(pairs, f"{aoi}_{t}_S2REF.tif"), ref, "float32", -9999.0)
    dw = np.full((H, W, 9), 255 if not labels else 0, np.uint8)
    if labels:
        dw[..., 1] = 200  # trees everywhere -> Forest
    _tif(os.path.join(pairs, f"{aoi}_{t}_DW.tif"), dw, "uint8", 255)
    m = np.stack([np.zeros((H, W)), cloud, shadow, hide, np.zeros((H, W))], -1).astype(np.uint8)
    _tif(os.path.join(masks, f"{aoi}_{t}_CLOUD.tif"), m, "uint8", 255,
         names=["cloud_prob", "cloud", "shadow", "hide", "scl"])


@pytest.fixture
def env(tmp_path):
    root = tmp_path / "root"
    data = root / "data"
    data.mkdir(parents=True)
    for i, d in enumerate(T.DATES):
        T._write_scene(str(data), T.TRAIN, d, seed=i)
        T._write_scene(str(data), T.VAL, d, seed=10 + i)
        T._write_scene(str(data), T.TEST, d, seed=20 + i)
    (root / "evaluation").mkdir()
    (root / "evaluation" / "splits.json").write_text(json.dumps({"train": [T.TRAIN], "val": [T.VAL], "test": [T.TEST]}))
    for p in ("fusion/weights/exp/p2_fake_s0.pt", "semantics/weights/classifier_dw.pt"):
        os.makedirs(os.path.dirname(root / p), exist_ok=True)
        (root / p).write_bytes(b"x")
    real = data / "real_clouds"
    _write_pair(str(real), T.VAL, T_CLOUDY)
    _write_pair(str(real), T.VAL, "2022-02-01", labels=False)
    _write_pair(str(real), T.TEST, T_CLOUDY)  # must never be listed or run
    _write_pair(str(real), T.VAL, "2023-06-01")
    os.remove(str(real / "pairs" / f"{T.VAL}_2023-06-01_DW.tif"))  # no Dynamic World export: listed, labels False
    pair = lambda t: {"t": t, "t_ref": T_REF, "gap_days": -5,  # noqa: E731
                      "cloud": {"hide": 0.23, "cloud": 0.19, "shadow": 0.04}}
    man = {"version": 1, "aois": {
        T.VAL: {"split": "val", "pairs": {T_CLOUDY: {**pair(T_CLOUDY), "cloudy": {"hide": 0.23, "cloud": 0.19, "shadow": 0.04}},
                                         "2022-02-01": {**pair("2022-02-01"), "cloudy": {"hide": 0.23}},
                                         "2023-01-01": {**pair("2023-01-01"), "cloudy": {"hide": 0.3}},  # files missing
                                         "2023-06-01": {**pair("2023-06-01"), "cloudy": {"hide": 0.23}}}},
        T.TEST: {"split": "val", "pairs": {T_CLOUDY: {**pair(T_CLOUDY), "cloudy": {"hide": 0.2}}}}}}
    (real / "manifest.json").write_text(json.dumps(man))
    cfg = WebConfig(root=str(root), data_dir=str(data), cache_dir=str(root / "web_cache"), logs_dir=str(root / "logs"),
                    splits_path=str(root / "evaluation" / "splits.json"), threads=2)
    calls = []
    app = flask.Flask(__name__)
    app.config.update(CRCD_WEB=cfg, CRCD_WEB_BACKENDS=T._fake_backends(calls), TESTING=True)
    app.register_blueprint(web_api)
    return {"client": app.test_client(), "cfg": cfg, "calls": calls}


def test_lists_only_study_sites_with_complete_files(env):
    r = env["client"].get("/api/web/realclouds")
    assert r.status_code == 200
    d = r.get_json()
    assert set(d["pairs"]) == {T.VAL}  # the test site is dropped even though its files exist
    assert [p["t"] for p in d["pairs"][T.VAL]] == [T_CLOUDY, "2022-02-01", "2023-06-01"]  # 2023-01-01 has no files
    assert [p["labels"] for p in d["pairs"][T.VAL]] == [True, False, False]  # all-nodata DW, then no DW file
    p = d["pairs"][T.VAL][0]
    assert p["t_ref"] == T_REF and p["gap_days"] == -5 and p["hide"] == pytest.approx(0.23)
    assert "different image" in d["disclaimer"] and "not ground truth" in d["disclaimer"]
    assert T.TEST not in json.dumps(d)


def test_realcompare_runs_the_methods_on_the_real_mask_and_caches(env):
    c = env["client"]
    body = {"aoi": T.VAL, "t": T_CLOUDY}
    r = c.post("/api/web/realcompare", json=body)
    assert r.status_code == 200, r.get_data(as_text=True)
    m = r.get_json()
    assert m["mode"] == "real" and m["cached"] is False
    assert m["settings"]["mode"] == "real" and m["settings"]["date"] == T_CLOUDY and m["settings"]["t_ref"] == T_REF
    assert [x["method"] for x in m["methods"]] == list(MT.METHODS) and all(x["status"] == "ok" for x in m["methods"])
    real = m["real"]
    assert real["gap_days"] == -5 and real["t_ref"] == T_REF
    assert real["cloud_share_hidden"] + real["shadow_share_hidden"] + real["margin_share_hidden"] == pytest.approx(1.0)
    assert real["margin_share_hidden"] == 0 and real["shadow_share_hidden"] == pytest.approx(6 * 24 / (22 * 24))
    assert real["visible_floor_psnr"] is None or real["visible_floor_psnr"] > 40  # identical outside the cloud
    hidden = (30 - 8) * (34 - 10) / (H * W)
    assert m["scene"]["hidden_fraction"] == pytest.approx(hidden, rel=0.05) and m["scene"]["has_labels"] is True
    base = next(x for x in m["methods"] if x["method"] == "baseline")
    assert base["scores"]["psnr_hidden"] is not None and base["scores"]["miou_hidden"] is not None
    assert set(m["reference"]) == {"true_optical", "input_cloudy", "cloud_mask", "labels"}
    for url in [*m["reference"].values(), *base["images"].values()]:
        img = c.get(url)
        assert img.status_code == 200 and img.mimetype == "image/png", url
    assert "different image" in m["disclaimer"]
    n = len(env["calls"])
    again = c.post("/api/web/realcompare", json=body).get_json()
    assert again["cached"] is True and again["key"] == m["key"] and len(env["calls"]) == n


def test_the_fusion_fill_sees_the_cloudy_input_and_the_real_mask(env):
    seen = {}
    be = T._fake_backends([])

    def ffill(h, s1, s2, valid, hide):
        seen["hide"], seen["s2"] = hide.copy(), s2.copy()
        return np.full_like(s2, 0.15)

    env["client"].application.config["CRCD_WEB_BACKENDS"] = MT.Backends(be.gaussian_fill, be.load_fusion, ffill,
                                                                        be.load_classifier, be.classify, be.rule_classify)
    r = env["client"].post("/api/web/realcompare", json={"aoi": T.VAL, "t": T_CLOUDY, "methods": ["fusion"]})
    assert r.status_code == 200, r.get_data(as_text=True)
    assert seen["hide"][8:30, 10:34].all() and seen["hide"].sum() == 22 * 24
    assert np.allclose(seen["s2"][10, 12], 0.45)  # the real (bright) cloud is in the input, the fill replaces it


@pytest.mark.parametrize("t", ["2022-02-01", "2023-06-01"])  # an all-nodata DW export, and none at all
def test_missing_labels_are_reported_not_scored(env, t):
    m = env["client"].post("/api/web/realcompare", json={"aoi": T.VAL, "t": t}).get_json()
    assert m["scene"]["has_labels"] is False and "labels" not in m["reference"]
    base = next(x for x in m["methods"] if x["method"] == "baseline")
    assert base["scores"]["psnr_hidden"] is not None and base["scores"]["miou_hidden"] is None
    assert env["client"].get(f"/api/web/realclouds/{T.VAL}/{t}/labels.png").status_code == 404


def test_guards(env):
    c = env["client"]
    assert c.post("/api/web/realcompare", json={"aoi": T.TEST, "t": T_CLOUDY}).status_code == 403
    assert c.post("/api/web/realcompare", json={"aoi": T.VAL, "t": "2019-01-01"}).status_code == 404
    assert c.post("/api/web/realcompare", json={"aoi": T.VAL, "t": "not-a-date"}).status_code == 400
    assert c.post("/api/web/realcompare", json={"aoi": T.VAL, "t": T_CLOUDY, "methods": ["magic"]}).status_code == 400
    assert c.post("/api/web/realcompare", json={"aoi": T.TRAIN, "t": T_CLOUDY}).status_code == 404  # no pair there
    assert c.post("/api/web/realcompare", json=[1]).status_code == 400


def test_zip_download_says_the_reference_is_another_date(env):
    c = env["client"]
    m = c.post("/api/web/realcompare", json={"aoi": T.VAL, "t": T_CLOUDY}).get_json()
    r = c.get(f"/api/web/compare/{m['key']}/download.zip")
    assert r.status_code == 200
    assert f"crcd_compare_{T.VAL}_{T_CLOUDY}_realcloud.zip" in r.headers["Content-Disposition"]
    z = zipfile.ZipFile(io.BytesIO(r.data))
    readme = z.read("README.txt").decode()
    assert "REAL cloud" in readme and T_REF in readme and "different date" in readme
    assert {"images/input_cloudy.png", "images/cloud_mask.png", "scores.csv"} <= set(z.namelist())
    # GeoTIFFs (2026-12-21): the hidden mask is the real cloud + shadow mask, on the cloudy image's grid
    assert {"geotiff/hidden_mask.tif", "geotiff/fusion_filled.tif"} <= set(z.namelist())
    assert "real cloud, its shadow and margin" in readme
    with rasterio.MemoryFile(z.read("geotiff/hidden_mask.tif")) as mf, mf.open() as h:
        hm = h.read(1)
    pair = RC.load_pair(env["cfg"], T.VAL, T_CLOUDY)
    np.testing.assert_array_equal(hm == 1, pair["hide"] & pair["valid_in"])
    with rasterio.MemoryFile(z.read("geotiff/fusion_filled.tif")) as mf, mf.open() as f:
        fill = f.read()
    vis = hm == 0
    np.testing.assert_array_equal(fill[:, vis], np.moveaxis(pair["s2_in"], -1, 0)[:, vis])  # the cloudy input kept


def test_the_pictures_share_one_stretch_over_both_dates():
    """A cloudy date much darker than its clear reference was drawn black (Nagarjuna Sagar, 2019-05-29). The stretch
    now covers the visible ground of both dates, and never the cloud."""
    from backend.web import realclouds as RC

    rng = np.random.default_rng(0)
    clear = rng.uniform(0.10, 0.20, (40, 40, 4)).astype(np.float32)
    cloudy = rng.uniform(0.01, 0.06, (40, 40, 4)).astype(np.float32)
    hide = np.zeros((40, 40), bool)
    hide[:20] = True
    cloudy[:20] = 0.9
    ok = np.ones((40, 40), bool)
    (lo, hi), out = RC.reference_panels({"target": clear, "s2_in": cloudy, "valid": ok, "valid_in": ok, "hide": hide,
                                         "cloud": hide, "shadow": ~ok, "labels": None})
    assert (lo < 0.02).all() and (hi > 0.19).all() and (hi < 0.21).all()
    assert set(out) == {"true_optical", "input_cloudy", "cloud_mask"}


def test_layers_render_before_a_run_and_are_guarded(env):
    c = env["client"]
    for layer in ("cloudy", "clear", "radar", "mask", "labels"):
        r = c.get(f"/api/web/realclouds/{T.VAL}/{T_CLOUDY}/{layer}.png")
        assert r.status_code == 200 and r.mimetype == "image/png", layer
        assert T._png_size(r.data)[0] == (W, H)
    assert c.get(f"/api/web/realclouds/{T.VAL}/2022-02-01/labels.png").status_code == 404  # no labels exported
    assert c.get(f"/api/web/realclouds/{T.VAL}/2022-02-01/cloudy.png").status_code == 200
    assert c.get(f"/api/web/realclouds/{T.TEST}/{T_CLOUDY}/cloudy.png").status_code == 403
    assert c.get(f"/api/web/realclouds/{T.VAL}/{T_CLOUDY}/secret.png").status_code == 404
    assert c.get(f"/api/web/realclouds/{T.VAL}/2019-01-01/cloudy.png").status_code == 404
    assert env["calls"] == []  # no model is touched for a map layer


# ================================================================ live areas (2026-12-21): real clouds on request
LIVE_AOI = "live_45p0000_10p0000_45p0200_10p0300"  # = live_name([10.0, 45.0, 10.03, 45.02]), far from every site


def _live_finder(calls, t=T_CLOUDY, fail=None):
    """Stands in for live.find_real_pairs: writes one exported pair in the export tool's layout, no Earth Engine."""
    def finder(cfg, req, window, log):
        calls.append((req["aoi"], window, req["max_pairs"]))
        if fail:
            raise RuntimeError(fail)
        _write_pair(cfg.live_real, req["aoi"], t, seed=3)
        man = {"version": 1, "aois": {req["aoi"]: {"split": "live", "pairs": {
            t: {"t": t, "t_ref": T_REF, "gap_days": -5, "status": "ok",
                "cloudy": {"hide": 0.23, "cloud": 0.19, "shadow": 0.04}}}}}}
        with open(os.path.join(cfg.live_real, "manifest.json"), "w") as f:
            json.dump(man, f)
        log(f"{t}: fake export")
        req["result"] = {"pairs": [t]}
    return finder


def _pull_live(env, aoi=LIVE_AOI):
    os.makedirs(env["cfg"].live, exist_ok=True)
    T._write_scene(env["cfg"].live, aoi, T.DATES[0], seed=7)


def test_live_area_real_clouds_are_found_listed_and_run(env):
    c = env["client"]
    calls = []
    c.application.config.update(CRCD_WEB_LIVE_REAL=_live_finder(calls), CRCD_WEB_LIVE_SYNC=True)
    _pull_live(env)
    assert LIVE_AOI not in c.get("/api/web/realclouds").get_json()["pairs"]
    r = c.post("/api/web/live/realclouds", json={"aoi": LIVE_AOI, "start": "2021-01-01", "end": "2021-12-31"})
    assert r.status_code == 202, r.get_json()
    job = r.get_json()
    assert job["kind"] == "realclouds" and job["state"] == "done" and job["result"] == {"pairs": [T_CLOUDY]}
    assert calls == [(LIVE_AOI, "2021-01-01..2021-12-31", 2)]
    assert c.get(f"/api/web/live/jobs/{job['id']}").get_json()["result"] == {"pairs": [T_CLOUDY]}
    pairs = c.get("/api/web/realclouds").get_json()["pairs"]
    assert [p["t"] for p in pairs[LIVE_AOI]] == [T_CLOUDY] and [p["t"] for p in pairs[T.VAL]][0] == T_CLOUDY
    assert c.get(f"/api/web/realclouds/{LIVE_AOI}/{T_CLOUDY}/cloudy.png").status_code == 200
    m = c.post("/api/web/realcompare", json={"aoi": LIVE_AOI, "t": T_CLOUDY}).get_json()
    assert m["settings"]["split"] == "live" and m["mode"] == "real"
    assert m["disclaimer"].startswith("Live area, outside the study") and "not evidence" in m["disclaimer"]
    assert "hidden_mask.tif" in m["geotiffs"] and all(x["status"] == "ok" for x in m["methods"])
    # the files went to the live folder, not to the study's real_clouds/
    assert os.path.isfile(os.path.join(env["cfg"].live_real, "pairs", f"{LIVE_AOI}_{T_CLOUDY}_S2.tif"))
    assert not os.path.exists(os.path.join(env["cfg"].real, "pairs", f"{LIVE_AOI}_{T_CLOUDY}_S2.tif"))


def test_live_real_clouds_guards(env):
    from dashboard.leaflet_map import bounds_from_geotiff
    from backend.web import live as LIVE

    c = env["client"]
    calls = []
    c.application.config.update(CRCD_WEB_LIVE_REAL=_live_finder(calls), CRCD_WEB_LIVE_SYNC=True)
    _pull_live(env)
    body = {"aoi": LIVE_AOI, "start": "2021-01-01", "end": "2021-12-31"}
    for bad in (None, {**body, "aoi": T.VAL}, {**body, "end": "2021-01-15"}, {**body, "start": "2016-01-01"},
                {**body, "start": "2018-01-01", "end": "2021-12-31"}, {**body, "max_pairs": 9},
                {**body, "max_pairs": True}, {**body, "end": "2099-01-01"}):
        assert c.post("/api/web/live/realclouds", json=bad).status_code == 400, bad
    not_pulled = LIVE.live_name([11.0, 45.0, 11.03, 45.02])
    assert c.post("/api/web/live/realclouds", json={**body, "aoi": not_pulled}).status_code == 404
    # a live area whose box touches a test site is refused even when its files exist, and the site is not named
    s, w, n, e = bounds_from_geotiff(os.path.join(env["cfg"].data_dir, f"{T.TEST}_{T.DATES[0]}_S2.tif"))
    near = LIVE.live_name([round(w - 0.005, 4), round(s - 0.005, 4), round(w + 0.02, 4), round(s + 0.015, 4)])
    _pull_live(env, near)
    r = c.post("/api/web/live/realclouds", json={**body, "aoi": near})
    assert r.status_code == 403 and T.TEST not in json.dumps(r.get_json())
    assert calls == []  # nothing reached Earth Engine
    # a study site written into the live manifest is never listed from there
    _write_pair(env["cfg"].live_real, T.TRAIN, T_CLOUDY)
    with open(os.path.join(env["cfg"].live_real, "manifest.json"), "w") as f:
        json.dump({"aois": {T.TRAIN: {"split": "live", "pairs": {T_CLOUDY: {"t_ref": T_REF, "cloudy": {}}}}}}, f)
    assert T.TRAIN not in c.get("/api/web/realclouds").get_json()["pairs"]


def test_live_real_clouds_none_found_says_why(env):
    from backend.web import live as LIVE

    c = env["client"]
    calls = []
    c.application.config.update(CRCD_WEB_LIVE_REAL=_live_finder(calls, fail=LIVE.NO_REAL_PAIR), CRCD_WEB_LIVE_SYNC=True)
    _pull_live(env)
    job = c.post("/api/web/live/realclouds", json={"aoi": LIVE_AOI, "start": "2021-01-01", "end": "2021-12-31",
                                                   "max_pairs": 1}).get_json()
    assert job["state"] == "failed" and job["error"] == LIVE.NO_REAL_PAIR and job["result"] is None
    assert calls == [(LIVE_AOI, "2021-01-01..2021-12-31", 1)]
    assert LIVE_AOI not in c.get("/api/web/realclouds").get_json()["pairs"]


def test_bbox_of_inverts_live_name():
    from backend.web import live as LIVE

    for b in ([10.0, 45.0, 10.03, 45.02], [-0.1, -1.5, 0.1, -1.4], [77.5946, 12.9716, 77.61, 13.0012]):
        assert LIVE.bbox_of(LIVE.live_name(b)) == pytest.approx(b)
    for bad in ("mandya_city", "live_1_2_3", "live_a_b_c_d"):
        with pytest.raises(Exception):
            LIVE.bbox_of(bad)
