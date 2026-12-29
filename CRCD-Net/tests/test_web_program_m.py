"""backend/web/program_m.py: program M's block on the Evaluation page, read from synthetic files in a temp logs/ (no real
log is read). Numbers and verdicts are copied as written; the LORO status follows the files present; the keep decision
is the seed mean against the 0.10 dB tolerance; a broken file only drops its cells.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from backend.web import program_m as PM  # noqa: E402
from backend.web.config import WebConfig  # noqa: E402


def _claim(name, diff, ci, verdict):
    return {"name": name, "metric": "psnr", "mean_diff": diff, "aoi": {"ci": ci, "n_aois": 6}, "verdict": verdict}


def _write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(obj if isinstance(obj, str) else json.dumps(obj))


def _seed(d, ci, v):
    return {"psnr_diff": d, "psnr_ci": ci, "psnr_verdict": v, "comp_ssim_diff": 0.0, "comp_ssim_verdict": "noise"}


@pytest.fixture
def cfg(tmp_path):
    root = tmp_path / "root"
    P = root / "logs" / "postP5"
    _write(str(P / "m_decision.json"), {
        "rule": "fixed 2026-12-20", "winner": "m3_long3k_sardrop", "seeds": [0, 1],
        "candidates": [
            {"candidate": "m3_long3k_sardrop", "flags": "--iters 3000 --sar-dropout 0.2", "qualifies": True, "reasons": [],
             "seeds": {"0": _seed(0.174, [0.058, 0.308], "real"), "1": _seed(0.032, [-0.047, 0.112], "noise")}},
            {"candidate": "m2_sardrop", "flags": "--sar-dropout 0.2", "qualifies": False,
             "reasons": ["s0: val PSNR -0.253 dB below the baseline"],
             "seeds": {"0": _seed(-0.253, [-0.57, -0.05], "real"), "1": _seed(-0.168, [-0.34, -0.05], "real")}}]})
    _write(str(P / "stats" / "rcm_pairs_m3_long3k_sardrop_s0_vs_base.json"),
           {"pair": [_claim("a vs b [psnr]", -0.039, [-0.25, 0.24], "noise"), _claim("a vs b [ssim]", 0.0, [0, 0], "noise")]})
    _write(str(P / "stats" / "rcm_pairs_m3_long3k_sardrop_s1_vs_base.json"), "{broken")
    _write(str(P / "stats" / "stats_m3_long3k_sardrop_s0_vs_base_landcover.json"),
           {"pair": [], "downstream": [_claim("downstream a vs b [IoU Forest]", 0.003, [0, 0.01], "noise"),
                                       _claim("downstream a vs b [mIoU]", 0.0175, [-0.004, 0.026], "suggestive")]})
    _write(str(P / "stats" / "stress_vs_m3_long3k_sardrop_s0_base.json"),
           {"a": "m3_long3k_sardrop_s0", "b": "stagea_c01",
            "claims": [_claim("m3_long3k_sardrop_s0 fill vs Gaussian fill @ sar_missing_current [psnr]", 0.286, [0.1, 0.4], "real"),
                       _claim("m3_long3k_sardrop_s0 fill vs stagea_c01 fill @ sar_missing_current [psnr]", 0.437, [0.18, 0.81], "real")]})
    return WebConfig(root=str(root), data_dir=str(root / "data"), cache_dir=str(root / "web_cache"),
                     logs_dir=str(root / "logs"), splits_path=str(root / "evaluation" / "splits.json"))


def _loro(cfg, s, diff):
    _write(os.path.join(cfg.logs_dir, "postP5", "stats", f"loro_vs_v2_s{s}.json"),
           {"label": "loro_v2", "n_scenes": 115, "n_baseline_seeds": 3,
            "claims": [_claim("loro_v2 vs Gaussian fill, LORO pooled [psnr]", 0.2 + diff, [0, 0.5], "suggestive"),
                       _claim("baseline recipe (3-seed mean) vs Gaussian fill, LORO pooled [psnr]", 0.2, [0, 0.4], "suggestive"),
                       _claim("loro_v2 vs baseline recipe (3-seed mean), LORO pooled [psnr]", diff, [diff - 0.1, diff + 0.1], "noise")]})


def test_cells_are_copied_and_a_broken_file_only_drops_its_cell(cfg):
    r = PM.collect(cfg)
    m3, m2 = r["candidates"]
    assert r["winner"] == "m3_long3k_sardrop" and m3["winner"] and not m2["winner"] and not m2["qualifies"]
    assert [(c["seed"], c["value"], c["verdict"]) for c in m3["val"]] == [(0, 0.174, "real"), (1, 0.032, "noise")]
    assert m3["real"] == [{"seed": 0, "value": -0.039, "ci": [-0.25, 0.24], "verdict": "noise",
                           "source": "logs/postP5/stats/rcm_pairs_m3_long3k_sardrop_s0_vs_base.json"}]
    assert [(c["seed"], c["value"]) for c in m3["radar"]] == [(0, 0.437)]  # the candidate-vs-Stage-A claim, not vs Gaussian
    assert m2["real"] == [] and m2["reasons"] == ["s0: val PSNR -0.253 dB below the baseline"]
    assert m3["recipe"] == "Trained twice as long, radar sometimes hidden"
    assert m3["detail"] == "3000 iterations, radar dropout 0.2"
    assert [(c["seed"], c["value"], c["verdict"]) for c in m3["landcover"]] == [(0, 0.0175, "suggestive")]  # mIoU, not a class
    assert m2["landcover"] == []
    assert any("rcm_pairs_m3_long3k_sardrop_s1" in e["file"] for e in r["errors"])
    assert r["loro"]["status"] == "pending" and r["loro"]["kept"] is None


def test_loro_status_and_the_seed_mean_keep_rule(cfg):
    _loro(cfg, 0, -0.15)
    r = PM.collect(cfg)["loro"]
    assert r["status"] == "interim" and r["kept"] is None and r["seeds"][0]["value"] == -0.15
    assert r["seeds"][0]["gain_vs_gaussian"] == pytest.approx(0.05) and r["seeds"][0]["n_scenes"] == 115
    assert r["seeds"][0]["n_baseline_seeds"] == 3
    _loro(cfg, 1, -0.03)  # mean −0.09: within the tolerance
    r = PM.collect(cfg)["loro"]
    assert r["status"] == "decided" and r["mean"] == pytest.approx(-0.09) and r["kept"] is True
    _loro(cfg, 1, -0.10)  # mean −0.125: below
    assert PM.collect(cfg)["loro"]["kept"] is False


def test_no_decision_file_means_no_block(tmp_path):
    cfg = WebConfig(root=str(tmp_path), data_dir=str(tmp_path / "data"), cache_dir=str(tmp_path / "c"),
                    logs_dir=str(tmp_path / "logs"), splits_path=str(tmp_path / "s.json"))
    assert PM.collect(cfg) is None


def test_results_endpoint_carries_the_block(cfg):
    from backend.web import results as RS
    out = RS.collect(cfg, banned=set())
    assert out["program_m"]["winner"] == "m3_long3k_sardrop"
    assert all(p.startswith(cfg.logs_dir) for p in PM.sources(cfg))


def test_a_seed_after_the_decision_is_read_from_its_stats_file_and_marked(cfg):
    P = os.path.join(cfg.logs_dir, "postP5", "stats")
    _write(os.path.join(P, "stats_m3_long3k_sardrop_s2_vs_base.json"),
           {"pair": [_claim("x vs y [psnr]", 0.08, [-0.02, 0.2], "noise"), _claim("x vs y [ssim]", 0.0, [0, 0], "noise")]})
    m3 = PM.collect(cfg)["candidates"][0]
    assert [(c["seed"], c["value"], c.get("after", False)) for c in m3["val"]] == [(0, 0.174, False), (1, 0.032, False), (2, 0.08, True)]
    assert os.path.join(P, "stats_m3_long3k_sardrop_s2_vs_base.json") in PM.sources(cfg)
    assert os.path.join(P, "stats_m3_long3k_sardrop_s0_vs_base.json") not in PM.sources(cfg)  # s0/s1 come from m_decision


def test_loro_region_fields_are_copied_when_the_file_has_them(cfg):
    _loro(cfg, 0, 0.126)
    r = PM.collect(cfg)["loro"]["seeds"][0]
    assert "regions_ahead" not in r and "without_top" not in r  # a file from before 27 Dec: nothing invented
    p = os.path.join(cfg.logs_dir, "postP5", "stats", "loro_vs_v2_s0.json")
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    d["by_region"] = [{"region": x, "n_scenes": 10} for x in ("a", "b", "c", "d", "e", "f")]
    d["n_regions_ahead"] = 3
    d["drop_one"] = [{"region": "a", "cand_minus_base": 0.151}, {"region": "northwest", "cand_minus_base": 0.020},
                     {"region": "c", "cand_minus_base": 0.0}, {"region": "d", "cand_minus_base": float("nan")}]
    _write(p, d)
    r = PM.collect(cfg)["loro"]["seeds"][0]
    assert r["n_regions"] == 6 and r["regions_ahead"] == 3
    assert r["without_top"] == {"region": "c", "value": 0.0}  # moves the pooled +0.126 most; a 0.0 is a value, NaN is not
    d["drop_one"] = d["drop_one"][:2]
    _write(p, d)
    assert PM.collect(cfg)["loro"]["seeds"][0]["without_top"] == {"region": "northwest", "value": 0.020}


def test_a_loro_seed_after_the_decision_is_shown_but_never_decides(cfg):
    """Seed 2 was trained after the keep decision: a very bad (or good) one must leave the mean and the rule alone."""
    _loro(cfg, 2, -5.0)
    r = PM.collect(cfg)["loro"]
    assert r["status"] == "pending" and r["kept"] is None and r["mean"] is None  # on its own it decides nothing
    _loro(cfg, 0, 0.126)
    _loro(cfg, 1, -0.027)
    r = PM.collect(cfg)["loro"]
    assert r["status"] == "decided" and r["kept"] is True and r["mean"] == pytest.approx(0.0495)
    assert [x["seed"] for x in r["seeds"]] == [0, 1]
    assert [(x["seed"], x["value"], x["after"]) for x in r["later"]] == [(2, -5.0, True)]
    assert any(p.endswith("loro_vs_v2_s2.json") for p in PM.sources(cfg))
