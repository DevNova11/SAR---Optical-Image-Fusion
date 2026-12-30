"""Dashboard tests on tiny synthetic arrays / synthetic GeoTIFFs in a temp dir. No data/ scenes, no test split.

    python -I -m pytest -q tests/test_dashboard.py

The "real backends" tests run the existing checkpoints on a 64x64 random array (milliseconds) to check the wiring
to fusion.eval_fusion / fusion.train_fusion / semantics.train_classifier; they skip if torch or a file is missing.
"""
import io
import json
import os
import sys
import zipfile

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dashboard import charts, download, leaflet_map  # noqa: E402
from dashboard import methods as MT  # noqa: E402
from utils import visualization as V  # noqa: E402

H = W = 64


def _synthetic(seed=0, h=H, w=W):
    rng = np.random.default_rng(seed)
    s1 = np.stack([rng.uniform(-20, -5, (h, w)), rng.uniform(-27, -12, (h, w))], -1).astype(np.float32)
    s2 = rng.uniform(0.02, 0.3, (h, w, 4)).astype(np.float32)
    valid = np.ones((h, w), bool)
    valid[:3, :5] = False
    hide = np.zeros((h, w), bool)
    hide[10:40, 20:50] = True
    labels = rng.integers(0, 5, (h, w)).astype(np.uint8)
    labels[0:2] = 255
    return s1, s2, valid, hide, labels


# ================================================================ utils/visualization.py
def test_class_palette_matches_semantics_module():
    from semantics.land_cover_classifier import LAND_COVER_CLASSES

    assert V.CLASS_NAMES == [LAND_COVER_CLASSES[i]["name"] for i in range(5)]
    assert V.CLASS_COLORS == [LAND_COVER_CLASSES[i]["color"] for i in range(5)]
    assert [tuple(c) for c in V.CLASS_RGB] == [LAND_COVER_CLASSES[i]["rgb"] for i in range(5)]
    assert charts.CLASS_COLORS == V.CLASS_COLORS and charts.CLASS_NAMES == V.CLASS_NAMES


def test_every_method_keeps_its_own_colour_under_its_long_name():
    for theme in charts.THEMES:
        long = charts.series_colors(list(MT.METHOD_LABELS.values()), theme)
        assert len(set(long.values())) == len(MT.METHODS)
        for m, label in MT.METHOD_LABELS.items():  # the same colour alone, by its id and in a chart with a run beside it
            assert long[label] == charts.method_color(m, theme) == charts.series_colors([label, "some run"], theme)[label]


def test_the_legend_of_all_methods_fits_the_figure():
    fig = charts.per_class_iou_chart({label: [0.5] * 5 for label in MT.METHOD_LABELS.values()})
    legend, = fig.legends
    assert sorted(t.get_text() for t in legend.get_texts()) == sorted(MT.METHOD_LABELS.values())
    box, page = legend.get_window_extent(fig.canvas.get_renderer()), fig.bbox
    assert box.x1 <= page.x1 and box.y1 < fig.axes[0].get_window_extent().y0


def test_shared_stretch_keeps_a_dark_fill_dark():
    _, s2, valid, _, _ = _synthetic()
    dark = s2 * 0.5
    lim = V.stretch_limits(s2, valid)
    shared = V.s2_to_rgb(dark, lim, valid).mean()
    own = V.s2_to_rgb(dark, None, valid).mean()  # a per-image stretch would hide the darkening
    assert shared < 0.6 * V.s2_to_rgb(s2, lim, valid).mean()
    assert own > shared
    rgb = V.s2_to_rgb(s2, lim, valid)
    assert rgb.shape == (H, W, 3) and rgb.min() >= 0 and rgb.max() <= 1
    assert np.all(rgb[~valid] == 0)


def test_class_map_to_rgb_and_ignore():
    cm = np.array([[0, 1, 2], [3, 4, 255]])
    rgb = V.class_map_to_rgb(cm)
    assert tuple(rgb[0, 0]) == (44, 160, 44) and tuple(rgb[1, 1]) == (31, 119, 180)
    assert tuple(rgb[1, 2]) == V.IGNORE_RGB
    masked = V.class_map_to_rgb(cm, mask=np.array([[True, False, True], [True, True, True]]))
    assert tuple(masked[0, 1]) == V.IGNORE_RGB


def test_overlay_error_disagreement_and_fractions():
    _, s2, valid, hide, labels = _synthetic()
    rgb = V.overlay_mask(np.zeros((H, W, 3)), hide, color=(1, 1, 1), alpha=0.5)
    assert rgb[25, 30].tolist() == pytest.approx([0.5, 0.5, 0.5]) and rgb[10, 20].tolist() == [1, 1, 1]
    assert rgb[0, 0].tolist() == [0, 0, 0]
    e = V.error_map(s2 + 0.1, s2, hide)
    assert np.nanmax(np.abs(e - 0.1)) < 1e-6 and np.isnan(e[0, 0])
    d = V.disagreement_map(labels.astype(np.int64), labels, hide)
    assert np.allclose(d[hide & (labels != 255)], (0.20, 0.75, 0.35))
    fr = V.class_fractions(np.zeros((4, 4), int))
    assert fr["Forest"] == 1.0 and sum(fr.values()) == pytest.approx(1.0)


def test_sar_to_gray_fixed_range():
    s1 = np.full((2, 2, 2), -12.5, np.float32)
    s1[0, 0] = -9999.0
    g = V.sar_to_gray(s1)
    assert g[1, 1].tolist() == pytest.approx([0.5] * 3) and g[0, 0].tolist() == [0, 0, 0]


def test_plot_result_and_png_bytes():
    _, s2, valid, hide, labels = _synthetic()
    fig = V.plot_result({"rgb": V.s2_to_rgb(s2), "classes": V.class_map_to_rgb(labels), "err": V.error_map(s2, s2 * 0.9, hide)},
                        ncols=2, class_legend=True, suptitle="t")
    assert len([a for a in fig.axes if a.get_title()]) == 3
    png = V.figure_to_png_bytes(fig, dpi=40)
    assert png[:8] == b"\x89PNG\r\n\x1a\n"


# ================================================================ checkpoint discovery + split guard
def _touch(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").close()


def test_discover_preference_order_and_env_override(tmp_path):
    root = str(tmp_path)
    for rel in ["fusion/weights/exp/e01_crcdnet_v2.pt", "fusion/weights/exp/e02_unet_d4.pt",
                "fusion/weights/exp/p2_crcdnet_s10.pt", "fusion/weights/exp/p2_crcdnet_s2.pt",
                "fusion/weights/crcdnet_maskrec.pt", "semantics/weights/classifier_dw.pt"]:
        _touch(os.path.join(root, rel))
    found = MT.discover(MT.FUSION_PATTERNS, root)
    assert found[:2] == ["fusion/weights/exp/p2_crcdnet_s2.pt", "fusion/weights/exp/p2_crcdnet_s10.pt"]
    assert found.index("fusion/weights/exp/e01_crcdnet_v2.pt") < found.index("fusion/weights/exp/e02_unet_d4.pt")
    assert found[-1] == "fusion/weights/crcdnet_maskrec.pt" and len(found) == len(set(found))
    assert MT.default_checkpoint("fusion", root, env={}) == "fusion/weights/exp/p2_crcdnet_s2.pt"
    assert MT.default_checkpoint("classifier", root, env={}) == "semantics/weights/classifier_dw.pt"
    # a Stage A final appears later and becomes the default
    _touch(os.path.join(root, "fusion/weights/stageA/r2_d4_w48_mid_shared__l1_ssim_s0.pt"))
    assert MT.default_checkpoint("fusion", root, env={}).startswith("fusion/weights/stageA/r2_")
    # the Stage A winner beats every other Stage A final, whatever the alphabet says (seed 0 first)
    for s in (2, 0, 1):
        _touch(os.path.join(root, f"fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s{s}.pt"))
    _touch(os.path.join(root, "fusion/weights/stageA/r2_d3_w48_early__l1_ssim_sam_s0.pt"))
    assert MT.default_checkpoint("fusion", root, env={}) == "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt"
    # program M's post-hoc v2 candidate is offered after the Stage A finals and never displaces the winner,
    # and only once its training wrote the completion marker (the file is rewritten while it trains)
    _touch(os.path.join(root, "fusion/weights/postP5/m3_long3k_sardrop_s0.pt"))
    assert "fusion/weights/postP5/m3_long3k_sardrop_s0.pt" not in MT.discover(MT.FUSION_PATTERNS, root)
    _touch(os.path.join(root, "logs/postP5/train/m3_long3k_sardrop_s0.done"))
    found = MT.discover(MT.FUSION_PATTERNS, root)
    assert "fusion/weights/postP5/m3_long3k_sardrop_s0.pt" in found
    assert found.index("fusion/weights/postP5/m3_long3k_sardrop_s0.pt") > found.index("fusion/weights/stageA/r2_d3_w48_early__l1_ssim_sam_s0.pt")
    assert MT.default_checkpoint("fusion", root, env={}) == "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt"
    assert MT.default_checkpoint("fusion", root, env={MT.ENV_FUSION: "x/custom.pt"}) == "x/custom.pt"
    assert MT.checkpoint_status("x/custom.pt", root) == "missing"
    assert MT.checkpoint_status("semantics/weights/classifier_dw.pt", root) == "found"
    assert MT.checkpoint_status(None, root) == "not set"


def test_default_checkpoint_none_when_nothing_exists(tmp_path):
    assert MT.default_checkpoint("fusion", str(tmp_path), env={}) is None
    assert MT.default_checkpoint("classifier", str(tmp_path), env={}) is None


def test_test_split_aois_are_refused_and_hidden(tmp_path):
    with open(MT.SPLITS_PATH) as f:
        sp = json.load(f)
    t_aoi, v_aoi = sp["test"][0], sp["val"][0]
    for aoi in (t_aoi, v_aoi):
        for kind in ("S1", "S2"):
            _touch(os.path.join(tmp_path, f"{aoi}_2020-01-01_{kind}.tif"))
    _touch(os.path.join(tmp_path, "lonely_2020-01-01_S1.tif"))  # no S2 partner
    scenes = MT.list_scenes(str(tmp_path))
    assert v_aoi in scenes and t_aoi not in scenes and "lonely" not in scenes
    with pytest.raises(PermissionError):
        MT.assert_not_test(t_aoi)
    with pytest.raises(PermissionError):
        MT.load_scene(t_aoi, "2020-01-01", str(tmp_path))
    assert MT.split_of(v_aoi) == "val" and MT.split_of("nowhere") == "not in split"


# ================================================================ run_methods with fake backends
class Recorder:
    def __init__(self):
        self.calls = []


def _fake_backends(rec, fail=None):
    def gfill(s2, vis):
        rec.calls.append(("gaussian", vis.sum()))
        return np.full_like(s2, 0.1)

    def load_fusion(path):
        rec.calls.append(("load_fusion", os.path.basename(path)))
        return "FUSION"

    def ffill(h, s1, s2, valid, hide):
        assert h == "FUSION"
        if fail == "fusion":
            raise RuntimeError("boom")
        return np.full_like(s2, 0.2)

    def load_clf(path):
        rec.calls.append(("load_clf", os.path.basename(path)))
        return "CLF"

    def classify(h, s1, s2, valid, vis_opt):
        rec.calls.append(("classify", None if vis_opt is None else int(vis_opt.sum()), float(s2[25, 30, 0])))
        p = np.zeros(s2.shape[:2] + (5,), np.float32)
        p[..., 4 if vis_opt is not None else 1] = 1.0
        return p

    def rule(s1, s2, valid):
        rec.calls.append(("rule",))
        return np.full(s2.shape[:2], 2, np.int32)

    return MT.Backends(gfill, load_fusion, ffill, load_clf, classify, rule)


@pytest.fixture
def fake_root(tmp_path):
    _touch(os.path.join(tmp_path, "f.pt"))
    _touch(os.path.join(tmp_path, "c.pt"))
    return str(tmp_path)


ONE_DATE = ("baseline", "fusion", "cloud_aware")  # the study's three; the multi-date fill needs other dates


def test_reference_dates_leave_out_whatever_could_hold_the_answer():
    d = ["2018-02-01", "2020-02-01", "2020-04-20", "2022-02-01"]
    assert MT.reference_dates(d, "2020-02-01") == ["2018-02-01", "2022-02-01"]  # 79 days apart: photos may be shared
    assert MT.reference_dates(d, "2021-11-20", check="2021-11-25") == ["2020-04-20", "2020-02-01", "2018-02-01"]
    assert MT.reference_dates(d, "2021-12-20", check="2022-01-02") == ["2020-04-20", "2020-02-01", "2018-02-01"]
    assert MT.reference_dates(["2020-02-01"], "2020-02-01") == []


def test_reference_dates_keep_more_where_nothing_is_scored():
    d = ["2018-02-01", "2020-02-01", "2020-03-10", "2020-04-20", "2022-02-01"]
    assert MT.reference_dates(d, "2020-02-01", scored=False) == ["2020-04-20", "2018-02-01", "2022-02-01"]  # 38 days: may hold today's own photo
    assert MT.reference_dates(d, "2020-02-01") == ["2018-02-01", "2022-02-01"]


def test_images_of_the_same_days_reach_the_multidate_fill(fake_root):
    s1, s2, valid, hide, _ = _synthetic()
    got = {}

    def fill(s1_, s2_, valid_, hide_, others, near=None):
        got.update(others=len(others), near=near)
        return np.full_like(s2, 0.3), np.ones(valid.shape, bool), 27.0

    be = _fake_backends(Recorder())
    be.multidate_fill = fill
    ground, others = ~hide, [("2018-02-01", s1, s2, valid)]
    run = lambda **k: MT.run_methods(s1, s2, valid, hide, ["multidate"], None, "c.pt", be, root=fake_root, **k)["multidate"]  # noqa: E731
    r = run(others=others, near=[("2020-02-06", np.full_like(s2, 0.09), ground)])
    assert r["refs"] == ["2018-02-01"] and r["near"] == ["2020-02-06"] and r["expected"] == 27.0
    assert got["others"] == 1 and len(got["near"]) == 1 and float(got["near"][0][0][0, 0, 0]) == pytest.approx(0.09) and got["near"][0][1] is ground
    assert run(others=others)["near"] == [] and got["near"] is None  # a fill that knows no neighbours is still called as before
    alone = run(near=[("2020-02-06", s2, ground)])  # a new place without any older date
    assert alone["status"] == "ok" and alone["refs"] == [] and got["others"] == 0


def test_multidate_fill_uses_the_other_dates_and_says_which(fake_root):
    s1, s2, valid, hide, _ = _synthetic()
    seen = {}

    def fill(s1_, s2_, valid_, hide_, others):
        seen.update(n=len(others), first=float(others[0][1][0, 0, 0]))
        done = np.zeros(valid.shape, bool)
        done[:, : valid.shape[1] // 2] = True
        return np.full_like(s2, 0.3), done, 28.0

    be = _fake_backends(Recorder())
    be.multidate_fill = fill
    others = [("2022-02-01", s1, np.full_like(s2, 0.07), valid), ("2018-02-01", s1, s2, valid)]
    r = MT.run_methods(s1, s2, valid, hide, ["multidate"], None, "c.pt", be, root=fake_root, others=others)["multidate"]
    hm = hide & valid
    assert r["status"] == "ok" and r["refs"] == ["2022-02-01", "2018-02-01"] and seen == {"n": 2, "first": pytest.approx(0.07)}
    assert np.allclose(r["filled"][hm], 0.3) and np.allclose(r["filled"][~hm], s2[~hm])  # pasted into the gap only
    assert r["covered"] == pytest.approx(hm[:, : valid.shape[1] // 2].sum() / hm.sum()) and r["classifier"] == "trained"
    assert r["expected"] is None  # half the gap is a smooth guess: its own estimate says nothing about that
    be.multidate_fill = lambda *a: (np.full_like(s2, 0.3), np.ones(valid.shape, bool), 28.0)
    assert MT.run_methods(s1, s2, valid, hide, ["multidate"], None, "c.pt", be, root=fake_root, others=others)["multidate"]["expected"] == 28.0
    none = MT.run_methods(s1, s2, valid, hide, MT.METHODS, "f.pt", "c.pt", be, root=fake_root)
    assert none["multidate"]["status"] == "unavailable" and "no other clear date" in none["multidate"]["message"]
    assert all(none[m]["status"] == "ok" for m in ONE_DATE)


def test_updated_map_starts_from_the_old_maps(fake_root):
    """The classifier only corrects Dynamic World's old maps; both of its readings are reused when they were made already."""
    s1, s2, valid, hide, _ = _synthetic()
    be, calls = _fake_backends(Recorder()), []
    says = lambda c: (np.eye(5, dtype=np.float32)[np.full(valid.shape, c)] * 0.96 + 0.008).astype(np.float32)  # noqa: E731
    be.classify = lambda clf, a, b, v, vis=None: calls.append("gap" if vis is not None else "fill") or says(3)
    be.multidate_fill = lambda *a: (np.full_like(s2, 0.3), np.ones(valid.shape, bool), None)
    others = [("2022-02-01", s1, s2, valid), ("2018-02-01", s1, s2, valid)]
    old = [("2022-02-01", 2.0, says(1)), ("2018-02-01", 2.0, says(1))]
    run = lambda methods, **k: MT.run_methods(s1, s2, valid, hide, methods, None, "c.pt", be, root=fake_root, **k)["updated"]  # noqa: E731
    r = run(["updated"], others=others, old=old)
    assert r["status"] == "ok" and r["filled"] is None and r["refs"] == ["2022-02-01", "2018-02-01"] and r["classifier"] == "old maps"
    assert (r["class_map"] == 1).all() and calls == ["fill", "gap"]  # two readings at a tenth each do not outvote two maps
    calls.clear()
    again = run(["cloud_aware", "multidate", "updated"], others=others, old=old)
    assert sorted(calls) == ["fill", "gap"]
    np.testing.assert_allclose(again["probs"], r["probs"], atol=1e-6)
    unknown = [("2022-02-01", 2.0, np.full_like(says(1), np.nan))]
    assert (run(["updated"], others=others, old=unknown)["class_map"] == 3).all()  # no old map there: the classifier decides
    assert run(["updated"], others=others)["status"] == "unavailable"
    be.load_classifier = lambda p: (_ for _ in ()).throw(ValueError("broken"))
    be.cache.clear()
    alone = run(["updated"], others=others, old=old)
    assert (alone["class_map"] == 1).all() and "uncorrected" in alone["message"]


def test_the_real_multidate_fill_needs_no_weights(fake_root):
    s1, s2, valid, hide, _ = _synthetic()
    rng = np.random.default_rng(3)
    older = np.clip(s2 * 0.8 + 0.02 + rng.normal(0, 0.001, s2.shape), 0, 0.5).astype(np.float32)
    r = MT.run_methods(s1, s2, valid, hide, ["baseline", "multidate"], None, "c.pt",
                       MT.Backends(MT._real_gaussian_fill, load_classifier=lambda p: "CLF",
                                   classify=_fake_backends(Recorder()).classify), root=fake_root, others=[("2018-02-01", s1, older, valid)])
    rows = {x["method"]: x for x in MT.score(r, s2, valid, hide)}
    assert rows["multidate"]["psnr_hidden"] > rows["baseline"]["psnr_hidden"] + 3
    assert abs(r["multidate"]["expected"] - rows["multidate"]["psnr_hidden"]) < 2.5 and r["baseline"]["expected"] is None


def test_the_real_multidate_fill_gains_from_an_image_of_the_same_days(fake_root):
    s1, s2, valid, hide, _ = _synthetic()
    rng = np.random.default_rng(4)
    older = np.clip(s2 * 0.8 + 0.02 + rng.normal(0, 0.02, s2.shape), 0, 0.5).astype(np.float32)
    days_ago = np.clip(s2 + rng.normal(0, 0.002, s2.shape), 0, 0.5).astype(np.float32)
    be = MT.Backends(MT._real_gaussian_fill, load_classifier=lambda p: "CLF", classify=_fake_backends(Recorder()).classify)

    def psnr(**k):
        r = MT.run_methods(s1, s2, valid, hide, ["multidate"], None, "c.pt", be, root=fake_root, others=[("2018-02-01", s1, older, valid)], **k)
        return MT.score(r, s2, valid, hide)[0]["psnr_hidden"]

    assert psnr(near=[("2020-02-06", days_ago, np.ones(valid.shape, bool))]) > psnr() + 3


def test_nothing_is_scored_without_a_clear_image(fake_root):
    s1, s2, valid, hide, labels = _synthetic()
    r = MT.run_methods(s1, s2, valid, hide, ONE_DATE, "f.pt", "c.pt", _fake_backends(Recorder()), root=fake_root)
    assert all(x["psnr_hidden"] is None and x["rmse_hidden"] is None for x in MT.score(r, None, valid, hide))
    assert MT.score(r, s2, valid, hide)[0]["psnr_hidden"] is not None


def test_run_methods_all_three_side_by_side(fake_root):
    s1, s2, valid, hide, labels = _synthetic()
    rec = Recorder()
    res = MT.run_methods(s1, s2, valid, hide, ONE_DATE, "f.pt", "c.pt", _fake_backends(rec), root=fake_root)
    assert list(res) == list(ONE_DATE)
    assert all(r["status"] == "ok" for r in res.values())
    hm = hide & valid
    # fills are pasted into hidden pixels only
    assert np.allclose(res["baseline"]["filled"][hm], 0.1) and np.allclose(res["baseline"]["filled"][~hm], s2[~hm])
    assert np.allclose(res["fusion"]["filled"][hm], 0.2)
    assert res["cloud_aware"]["filled"] is None
    # cloud-aware: classifier gets the ORIGINAL optical plus vis_opt = ~cloud; fills: no vis_opt
    cls = [c for c in rec.calls if c[0] == "classify"]
    assert cls[0][1] is None and cls[0][2] == pytest.approx(0.1)  # baseline: filled optical, no mask
    assert cls[-1][1] == int((~hide).sum()) and cls[-1][2] == pytest.approx(float(s2[25, 30, 0]))
    assert (res["cloud_aware"]["class_map"] == 4).all() and (res["baseline"]["class_map"] == 1).all()
    assert all(r["classifier"] == "trained" for r in res.values())


def test_missing_fusion_checkpoint_degrades_gracefully(fake_root):
    s1, s2, valid, hide, _ = _synthetic()
    res = MT.run_methods(s1, s2, valid, hide, MT.METHODS, "nope.pt", "c.pt", _fake_backends(Recorder()), root=fake_root)
    assert res["fusion"]["status"] == "unavailable" and "not found" in res["fusion"]["message"]
    assert res["baseline"]["status"] == "ok" and res["cloud_aware"]["status"] == "ok"
    res = MT.run_methods(s1, s2, valid, hide, ["fusion"], None, "c.pt", _fake_backends(Recorder()), root=fake_root)
    assert res["fusion"]["status"] == "unavailable" and "no fusion checkpoint" in res["fusion"]["message"]


def test_missing_classifier_uses_rule_fallback_and_disables_cloud_aware(fake_root):
    s1, s2, valid, hide, _ = _synthetic()
    rec = Recorder()
    res = MT.run_methods(s1, s2, valid, hide, MT.METHODS, "f.pt", None, _fake_backends(rec), root=fake_root)
    assert res["cloud_aware"]["status"] == "unavailable"
    for m in ("baseline", "fusion"):
        assert res[m]["status"] == "ok" and res[m]["classifier"] == "rule" and res[m]["probs"] is None
        assert "rule-based" in res[m]["message"]
    assert ("rule",) in rec.calls


def test_failing_backend_only_breaks_its_method(fake_root):
    s1, s2, valid, hide, _ = _synthetic()
    res = MT.run_methods(s1, s2, valid, hide, MT.METHODS, "f.pt", "c.pt", _fake_backends(Recorder(), fail="fusion"),
                         root=fake_root)
    assert res["fusion"]["status"] == "error" and "boom" in res["fusion"]["message"]
    assert res["baseline"]["status"] == "ok" and res["cloud_aware"]["status"] == "ok"


def test_loader_exception_reported_and_models_cached(fake_root):
    s1, s2, valid, hide, _ = _synthetic()
    be = _fake_backends(Recorder())
    be.load_fusion = lambda p: (_ for _ in ()).throw(ValueError("old input layout"))
    res = MT.run_methods(s1, s2, valid, hide, ["fusion"], "f.pt", "c.pt", be, root=fake_root)
    assert res["fusion"]["status"] == "unavailable" and "old input layout" in res["fusion"]["message"]
    rec = Recorder()
    be = _fake_backends(rec)
    for _ in range(3):
        MT.run_methods(s1, s2, valid, hide, MT.METHODS, "f.pt", "c.pt", be, root=fake_root)
    assert sum(c[0] == "load_clf" for c in rec.calls) == 1 and sum(c[0] == "load_fusion" for c in rec.calls) == 1


def test_unknown_method_rejected():
    s1, s2, valid, hide, _ = _synthetic()
    with pytest.raises(ValueError):
        MT.run_methods(s1, s2, valid, hide, ["magic"], backends=_fake_backends(Recorder()))


def test_score_perfect_and_label_agreement(fake_root):
    s1, s2, valid, hide, labels = _synthetic()
    be = _fake_backends(Recorder())
    be.gaussian_fill = lambda s2_, vis: s2_.copy()  # a perfect fill
    lab = labels.copy()
    be.classify = lambda h, a, b, v, vis_opt: np.eye(5, dtype=np.float32)[np.where(lab == 255, 0, lab)]
    res = MT.run_methods(s1, s2, valid, hide, ["baseline", "cloud_aware"], "f.pt", "c.pt", be, root=fake_root)
    rows = {r["method"]: r for r in MT.score(res, s2, valid, hide, lab)}
    assert rows["baseline"]["psnr_hidden"] == float("inf") and rows["baseline"]["rmse_hidden"] == 0
    assert rows["baseline"]["miou_hidden"] == pytest.approx(1.0) and rows["baseline"]["agree_hidden"] == 1.0
    assert rows["cloud_aware"]["psnr_hidden"] is None and rows["cloud_aware"]["miou_hidden"] == pytest.approx(1.0)
    assert sum(rows["baseline"]["fractions_hidden"].values()) == pytest.approx(1.0)


# ================================================================ real backends on a tiny synthetic array
def _real_ckpt(kind):
    p = MT.default_checkpoint(kind, env={})
    return p if p and os.path.isfile(MT.resolve(p)) else None


@pytest.mark.parametrize("kind", ["fusion", "classifier"])
def test_real_checkpoints_load_and_run_on_synthetic_array(kind):
    pytest.importorskip("torch")
    fus, clf = _real_ckpt("fusion"), _real_ckpt("classifier")
    if (kind == "fusion" and not fus) or not clf:
        pytest.skip("checkpoint not present")
    s1, s2, valid, hide, _ = _synthetic(1)
    methods = ["baseline", "fusion"] if kind == "fusion" else ["cloud_aware"]
    res = MT.run_methods(s1, s2, valid, hide, methods, fus, clf)
    for m in methods:
        r = res[m]
        assert r["status"] == "ok", r["message"]
        assert r["class_map"].shape == (H, W) and r["probs"].shape == (H, W, 5)
        assert np.allclose(r["probs"].sum(-1), 1, atol=1e-4)
        if r["filled"] is not None:
            assert r["filled"].shape == (H, W, 4) and np.isfinite(r["filled"]).all()
            assert np.allclose(r["filled"][~(hide & valid)], s2[~(hide & valid)])


def test_a_drawn_cloud_hides_the_share_it_is_asked_for():
    from fusion.train_fusion import random_hide_mask

    valid = np.ones((200, 210), bool)
    valid[:, :13] = False  # an empty border is no part of the scene
    for seed in range(12):
        smaller = np.zeros(valid.shape, bool)
        for share in np.arange(1, 13) / 20:
            m = MT.drawn_cloud(valid, share, seed)
            assert m.dtype == bool and (m & valid).sum() / valid.sum() == pytest.approx(share, abs=0.0025)
            assert not (smaller & ~m).any()  # more cloud never uncovers anything: moving the slider only grows it
            study = random_hide_mask(*valid.shape, np.random.default_rng(seed), share, share)
            assert not (m & ~study).any() or (study & valid).mean() < share  # the evaluation's rectangles, the last one kept smaller
            smaller = m
    whole = random_hide_mask(200, 210, np.random.default_rng(5), 0.3, 0.3)
    assert np.array_equal(MT.drawn_cloud(np.ones_like(valid), whole.mean(), 5), whole)  # its own share: the same cloud
    assert not MT.drawn_cloud(np.zeros_like(valid), 0.3).any() and MT.drawn_cloud(valid, 1.0).mean() > 0.9  # nothing to hide; it gives up


# ================================================================ leaflet map
def test_build_leaflet_map_has_one_overlay_per_method():
    pytest.importorskip("folium")
    _, s2, valid, hide, labels = _synthetic()
    m = leaflet_map.build_leaflet_map((12.0, 77.0, 12.1, 77.1), {"Gaussian fill": V.s2_to_rgb(s2),
                                                                 "Cloud-aware": V.class_map_to_rgb(labels)},
                                      alpha_masks={"Cloud-aware": valid})
    html = leaflet_map.map_html(m)
    assert html.count("data:image/png;base64") == 2
    assert "Gaussian fill" in html and "Cloud-aware" in html
    with pytest.raises(ValueError):
        leaflet_map.build_leaflet_map((12.1, 77.0, 12.0, 77.1), {})


def test_bounds_from_synthetic_utm_geotiff(tmp_path):
    rasterio = pytest.importorskip("rasterio")
    from rasterio.transform import from_origin

    p = os.path.join(tmp_path, "x_S2.tif")
    # 100 px of 10 m in UTM 43N around 77.6E, 12.9N
    with rasterio.open(p, "w", driver="GTiff", width=100, height=100, count=1, dtype="float32", crs="EPSG:32643",
                       transform=from_origin(780000, 1430000, 10, 10)) as dst:
        dst.write(np.zeros((1, 100, 100), np.float32))
    s, w, n, e = leaflet_map.bounds_from_geotiff(p)
    assert 12.8 < s < n < 13.0 and 77.5 < w < e < 77.7
    assert (n - s) == pytest.approx(1000 / 111_000, rel=0.05)


# ================================================================ charts
def test_charts_return_figures_and_dispatch():
    from matplotlib.figure import Figure

    iou = {"baseline": [0.5, None, 0.3, 0.1, 0.9], "fusion": [0.6, 0.2, 0.3, None, 0.8]}
    figs = [
        charts.per_class_iou_chart(iou),
        charts.class_fraction_chart({"DW": {"Forest": 0.5, "Water": 0.5}, "fusion": {"Urban": 1.0}}),
        charts.confusion_heatmap(np.eye(5) * 10 + 1),
        charts.metric_bars({"baseline": 20.9, "fusion": 21.4}, "PSNR", ci={"fusion": [21.2, 21.6]}, reference=20.9),
        charts.forest_plot([{"name": "a", "diff": 0.4, "ci": [0.2, 0.6], "verdict": "real"},
                            {"name": "b", "diff": -0.01, "ci": [-0.03, 0.02]}]),
        charts.build_chart("per_class_iou", iou),
    ]
    assert all(isinstance(f, Figure) for f in figs)
    assert len(figs[0].axes[0].patches) == 10  # 2 methods x 5 classes (None drawn as a NaN gap)
    with pytest.raises(ValueError):
        charts.build_chart("nope", {})


# ================================================================ download
def test_download_zip_contents(fake_root):
    s1, s2, valid, hide, labels = _synthetic()
    res = MT.run_methods(s1, s2, valid, hide, MT.METHODS, "nope.pt", "c.pt", _fake_backends(Recorder()), root=fake_root)
    scores = MT.score(res, s2, valid, hide, labels)
    blob = download.download_dashboard_data(res, scores, {"aoi": "x", "cloud_fraction": 0.25},
                                            previews={"true": V.s2_to_rgb(s2)})
    z = zipfile.ZipFile(io.BytesIO(blob))
    names = set(z.namelist())
    assert {"manifest.json", "scores.csv", "scores.json", "baseline.npz", "cloud_aware.npz", "previews/true.png"} <= names
    assert "fusion.npz" not in names  # unavailable method: no raster
    man = json.loads(z.read("manifest.json"))
    assert man["methods"]["fusion"]["status"] == "unavailable" and "Dynamic World" in man["disclaimer"]
    npz = np.load(io.BytesIO(z.read("baseline.npz")))
    assert npz["class_map"].shape == (H, W) and npz["filled_optical"].shape == (H, W, 4)
    csv_text = z.read("scores.csv").decode()
    header = csv_text.splitlines()[0].split(",")
    assert header[0] == "method" and "miou_hidden" in header
    assert "iou_hidden" not in header and "cm_hidden" not in header  # list-valued columns stay out of the CSV


# ================================================================ Streamlit page, end to end on a synthetic scene
def _write_scene(d, aoi, date, seed=0):
    import rasterio
    from rasterio.transform import from_origin

    s1, s2, _, _, labels = _synthetic(seed)
    tr = from_origin(780000, 1430000, 10, 10)
    kw = dict(driver="GTiff", width=W, height=H, crs="EPSG:32643", transform=tr)
    for kind, arr in (("S1", s1), ("S2", s2)):
        with rasterio.open(os.path.join(d, f"{aoi}_{date}_{kind}.tif"), "w", count=arr.shape[-1], dtype="float32",
                           nodata=-9999.0, **kw) as dst:
            dst.write(np.moveaxis(arr, -1, 0))
    dw = np.zeros((9, H, W), np.uint8)
    dw_band = {0: 1, 1: 2, 2: 6, 3: 7, 4: 0}  # CRCD class -> one DW band (trees, grass, built, bare, water)
    lab = np.where(labels == 255, 0, labels)
    for c, b in dw_band.items():
        dw[b][lab == c] = 200
    with rasterio.open(os.path.join(d, f"{aoi}_{date}_DW.tif"), "w", count=9, dtype="uint8", nodata=255, **kw) as dst:
        dst.write(dw)


def test_method_comparison_page_runs_end_to_end(tmp_path, monkeypatch):
    pytest.importorskip("streamlit")
    pytest.importorskip("rasterio")
    from streamlit.testing.v1 import AppTest

    for date in ("2020-01-01", "2022-01-01"):  # the second is the other date the multi-date fill and the updated map start from
        _write_scene(str(tmp_path), "synthetic_aoi", date)
    monkeypatch.setenv("CRCD_DASHBOARD_DATA_DIR", str(tmp_path))
    at = AppTest.from_file(os.path.join(ROOT, "dashboard", "pages", "4_Method_Comparison.py"), default_timeout=180)
    at.run()
    assert not at.exception, at.exception
    assert at.selectbox(key="mc_aoi").value == "synthetic_aoi"
    methods = ["baseline", "cloud_aware", "multidate", "updated"] + (["fusion"] if _real_ckpt("fusion") else [])
    at.multiselect(key="mc_methods").set_value(methods)
    at.button(key="mc_run").click()
    at.run()
    assert not at.exception, at.exception
    assert "mc_last" in at.session_state
    res = at.session_state["mc_last"]["results"]
    assert set(res) == set(methods)
    want_ok = {"baseline", "multidate"} | ({"cloud_aware", "fusion"} & set(methods) if _real_ckpt("classifier") else set())
    assert {m for m, r in res.items() if r["status"] == "ok"} >= want_ok
    assert [f"{res['multidate']['expected']:.1f} dB of itself" in c.value for c in at.caption].count(True) == 1
    assert len(at.dataframe) >= 1


@pytest.mark.parametrize("page", ["Home.py", "pages/1_Results.py", "pages/3_Research_Ablation_Suite.py"])
def test_the_console_says_how_often_its_rules_are_right(page):
    """Every page that runs the hand-set rules, or shows their results, opens with their measured record."""
    testing = pytest.importorskip("streamlit.testing.v1")
    pytest.importorskip("streamlit_folium")
    path = os.path.join(ROOT, "logs", "change_story", "val_averaged.json")  # what the web app quotes
    if not os.path.exists(path):
        pytest.skip("not scored here")
    at = testing.AppTest.from_file(os.path.join(ROOT, "dashboard", page), default_timeout=120).run()
    assert not at.exception
    s = json.load(open(path, encoding="utf-8"))["summary"]["c06_p2_balanced"]
    (said,) = [w.value for w in at.warning if "hand-set rules" in w.value]
    assert f"{s['flagged']['rules']['precision']:.0%} of the pixels" in said and f"{s['hotspots']['rules']['held']:.0%} of their hotspots" in said
    assert f"reaches {s['flagged']['balanced']['precision']:.0%} and {s['hotspots']['balanced']['held']:.0%}" in said
    assert "not ground truth" in said


def test_the_console_admits_when_its_rules_were_not_measured(tmp_path):
    pytest.importorskip("streamlit")
    pytest.importorskip("pyproj")
    from dashboard import common

    assert "has not been measured" in common.rules_record(str(tmp_path / "none.json"))
    (tmp_path / "bad.json").write_text("{}")
    assert "has not been measured" in common.rules_record(str(tmp_path / "bad.json"))
