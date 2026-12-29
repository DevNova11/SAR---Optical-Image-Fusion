"""backend/web/robustness.py: the Evaluation page's "how far the gain carries" rows, read from synthetic stats files in
a temp logs/ (no real log is read). Checks that numbers and verdicts are copied as written, that a broken or missing
file only drops its rows, and that /api/web/results carries the block.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from backend.web import robustness as RB  # noqa: E402
from backend.web.config import WebConfig  # noqa: E402


def _claim(name, diff, ci, verdict, n=24, k=6):
    return {"name": name, "metric": "psnr", "mean_diff": diff, "n": n, "aoi": {"ci": ci, "n_aois": k}, "verdict": verdict}


def _write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(obj if isinstance(obj, str) else json.dumps(obj))


@pytest.fixture
def cfg(tmp_path):
    root = tmp_path / "root"
    L = root / "logs"
    for s, d in enumerate((0.668, 0.716, 0.676)):
        _write(str(L / "stageA" / "stats" / f"stats_winner_s{s}.json"),
               {f"logs/eval_{RB.WINNER}_s{s}_val.json": [_claim("model vs gaussian_fill [ssim]", 0.02, [0, 0.03], "real"),
                                                          _claim(RB.PSNR_CLAIM, d, [0.3, 1.2], "real"),
                                                          _claim(RB.MIOU_CLAIM, 0.05 + s / 100, [0.0, 0.1], "suggestive")]})
    _write(str(L / "real_clouds" / "stats" / "rc1_pairs_fill.json"),
           {**{f"logs/real_clouds/realcloud_eval_pairs_rc1_{RB.WINNER}_s{s}_val.json": [_claim(RB.PSNR_CLAIM, 0.7 + s / 100, [0.1, 1.4], "real")]
               for s in range(3)},
            "logs/real_clouds/realcloud_eval_pairs_rc1_p2_crcdnet_s0_val.json": [_claim(RB.PSNR_CLAIM, 0.34, [0.01, 0.65], "suggestive")]})
    _write(str(L / "stageD" / "stats" / "stats_loro_fus_region.json"),
           {"logs/stageD/loro_fus_summary.json": [_claim(RB.PSNR_CLAIM, 0.19, [-0.24, 0.42], "suggestive", n=115)]})
    _write(str(L / "postP5" / "stats" / "stats_loro_fus_s1_region.json"),
           {"x": [_claim(RB.PSNR_CLAIM, 0.17, [-0.39, 0.45], "noise", n=115)]})
    _write(str(L / "postP5" / "stats" / "stats_loro_fus_s2_region.json"), "{broken")  # a broken file
    _write(str(L / "stageD" / "stress_stagea_c01.json"),
           {"levels": {"baseline": {}, "sar_missing_current": {"n_scenes": 24, "n_aois": 6,
                                                                "fusion_gain_model_vs_gaussian": {"psnr": -0.152}}}})
    _write(str(L / "stageD" / "stats" / "stats_stress_stagea_c01.json"),
           {"s": [_claim("sar_missing_current vs baseline @ fusion fill [psnr]", -0.82, [-1.77, -0.25], "real")]})
    _write(str(L / "postP5" / "lolo_gap.json"),
           {"n_scenes": 38, "seed_counts": [{"full": 3, "loro": 3, "lolo": 2}],
            "primary": [_claim("LORO model vs LOLO model, same pixels @ size-matched folds [psnr]", 0.144, [-0.03, 0.31], "noise", 26, 7),
                        _claim("full model vs LOLO model, same pixels @ size-matched folds [psnr]", 0.358, [0.15, 0.58], "real", 26, 7),
                        _claim("full model vs LORO model, same pixels @ size-matched folds [psnr]", 0.214, [0.1, 0.34], "real", 26, 7)]})
    cell = lambda g: {"gain": g, "aoi_ci95": [g - 0.4, g + 0.5], "verdict": "real", "n_scenes": 24}  # noqa: E731
    _write(str(L / "frame_check" / "frame_check_val_b.json"),
           {"split": "val", "levels": ["high_60"], "runs": {
               **{f"{RB.WINNER}_s{s}": {"summary": {"high_60": {"as_scored": cell(0.84 + s / 100), "no_data": cell(0.63 + s / 100)}}}
                  for s in range(3)},
               "some_other_fill_s0": {"summary": {"high_60": {"as_scored": cell(9.0), "no_data": cell(9.0)}}}}})
    return WebConfig(root=str(root), data_dir=str(root / "data"), cache_dir=str(root / "web_cache"), logs_dir=str(L),
                     splits_path=str(root / "evaluation" / "splits.json"))


def test_rows_copy_numbers_and_verdicts(cfg):
    r = RB.collect(cfg)
    by = {(x["group"], x["seed"]): x for x in r["rows"]}
    assert [by[("val", s)]["value"] for s in range(3)] == [0.668, 0.716, 0.676]
    assert by[("val", 0)]["verdict"] == "real" and by[("val", 0)]["ci"] == [0.3, 1.2] and by[("val", 0)]["cluster"] == "aoi"
    assert [by[("real", s)]["value"] for s in range(3)] == [0.7, 0.71, 0.72]  # the final model's rows, not P2 CRCDNet
    assert by[("loro", 0)]["verdict"] == "suggestive" and by[("loro", 0)]["n_scenes"] == 115
    assert by[("loro", 1)]["cluster"] == "region" and by[("loro", 1)]["source"] == "logs/postP5/stats/stats_loro_fus_s1_region.json"
    sar = by[("sar_missing", 0)]
    assert sar["value"] == -0.152 and sar["ci"] is None and sar["verdict"] is None  # a point value, no invented CI
    assert sar["drop"]["value"] == -0.82 and sar["drop"]["verdict"] == "real"
    assert r["lolo"]["loro_minus_lolo"]["verdict"] == "noise" and r["lolo"]["full_minus_lolo"]["value"] == 0.358
    assert r["lolo"]["seed_counts"] == {"full": 3, "loro": 3, "lolo": 2}
    assert set(r["groups"]) == {"val", "real", "loro", "sar_missing"}
    # the land-cover claim of the same three runs, apart from the PSNR rows
    assert [x["seed"] for x in r["landcover"]] == [0, 1, 2]
    assert [x["value"] for x in r["landcover"]] == pytest.approx([0.05, 0.06, 0.07])
    assert {x["verdict"] for x in r["landcover"]} == {"suggestive"}
    assert r["landcover"][0]["source"] == "logs/stageA/stats/stats_winner_s0.json"


def test_the_empty_frame_check_is_read_per_level_and_seed(cfg):
    r = RB.collect(cfg)
    assert set(r["frame"]) == {"high_60"}  # part a (10 and 25 %) is not there
    assert "logs/frame_check/frame_check_val_a.json" in r["missing"]
    rows = r["frame"]["high_60"]
    assert [x["seed"] for x in rows] == [0, 1, 2]  # the study's fill only
    assert [x["as_scored"]["value"] for x in rows] == pytest.approx([0.84, 0.85, 0.86])
    assert [x["no_data"]["value"] for x in rows] == pytest.approx([0.63, 0.64, 0.65])
    assert rows[0]["no_data"]["verdict"] == "real" and rows[0]["source"] == "logs/frame_check/frame_check_val_b.json"


def test_a_broken_or_missing_file_only_drops_its_rows(cfg):
    r = RB.collect(cfg)
    assert ("loro", 2) not in {(x["group"], x["seed"]) for x in r["rows"]}  # broken s2 file
    assert [e["file"] for e in r["errors"]] == ["logs/postP5/stats/stats_loro_fus_s2_region.json"]
    os.remove(os.path.join(cfg.logs_dir, "postP5", "lolo_gap.json"))
    r = RB.collect(cfg)
    assert r["lolo"] is None and "logs/postP5/lolo_gap.json" in r["missing"]
    assert len([x for x in r["rows"] if x["group"] == "val"]) == 3


def test_reads_no_test_split_file(cfg):
    assert not any("_test" in os.path.basename(p) or os.sep + "results" + os.sep in p for p in RB.sources(cfg))


def test_results_endpoint_carries_the_block(cfg):
    flask = pytest.importorskip("flask")
    from backend.api.web_routes import web_api

    os.makedirs(os.path.dirname(cfg.splits_path), exist_ok=True)
    with open(cfg.splits_path, "w") as f:
        json.dump({"train": ["a"], "val": ["b"], "test": ["c"]}, f)
    app = flask.Flask(__name__)
    app.config.update(CRCD_WEB=cfg, TESTING=True)
    app.register_blueprint(web_api)
    d = app.test_client().get("/api/web/results").get_json()
    assert d["robustness"]["rows"] and d["robustness"]["lolo"]["loro_minus_lolo"]["value"] == 0.144


def test_radar_missing_rows_per_seed_with_intervals(cfg):
    """stress_vs.py one-file stats give one row per seed with its AOI interval; a stats file whose stress file is not
    the final fill's seed is refused (an error, no row); seed 0 keeps the drop from radar on."""
    L = cfg.logs_dir
    name = " fill vs Gaussian fill @ sar_missing_current [psnr]"
    stress = {0: "logs/stageD/stress_stagea_c01.json", 1: "logs/postP5/stress/stress_stagea_s1.json",
              2: "logs/postP5/stress/stress_stagea_s2.json"}
    ckpt = {0: f"fusion/weights/stageA/{RB.WINNER}_s0.pt", 1: f"fusion\\weights\\stageA\\{RB.WINNER}_s1.pt",
            2: f"fusion/weights/stageA/{RB.WINNER}_s0.pt"}  # seed 2's file wrongly holds seed 0
    for s in (0, 1, 2):
        p = os.path.join(cfg.root, stress[s])
        old = json.load(open(p)) if os.path.isfile(p) else {"levels": {}}
        _write(p, {**old, "fusion_ckpt": ckpt[s]})
        _write(os.path.join(L, "postP5", "stats", f"stress_fill_stagea_s{s}.json"),
               {"a": f"base{s}", "b": None, "files": [stress[s]],
                "claims": [_claim(f"base{s} fill vs Gaussian fill @ baseline [psnr]", 0.7, [0.3, 1.2], "real"),
                           _claim(f"base{s}{name}", -0.15 + s / 10, [-0.59, 0.21], "noise")]})
    r = RB.collect(cfg)
    sar = sorted((x for x in r["rows"] if x["group"] == "sar_missing"), key=lambda x: x["seed"])
    assert [x["seed"] for x in sar] == [0, 1]
    assert sar[0]["value"] == pytest.approx(-0.15) and sar[0]["ci"] == [-0.59, 0.21] and sar[0]["verdict"] == "noise"
    assert sar[0]["drop"]["value"] == -0.82 and "drop" not in sar[1]
    assert sar[1]["source"] == "logs/postP5/stats/stress_fill_stagea_s1.json" and sar[1]["cluster"] == "aoi"
    assert any("seed 2" in e["error"] for e in r["errors"])
