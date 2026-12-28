"""evaluation/stress_vs.py: paired claims between two stress files, on synthetic files (no real log is read)."""
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from evaluation import stress_vs as SV  # noqa: E402


def _file(shift, split="val", n_aoi=6, per=4, seed=0, gauss=None):
    rng = np.random.default_rng(seed)
    scenes = []
    for c, base_gain in (("baseline", 0.8), ("sar_missing_current", -0.15)):
        for i in range(n_aoi):
            for j in range(per):
                g = 20.0 + i * 0.3 + j * 0.1 if gauss is None else gauss
                m = g + base_gain + shift.get(c, 0.0) + rng.normal(0, 0.02)
                scenes.append({"aoi": f"a{i}", "date": f"2020-0{j + 1}-01", "level": c, "hidden_frac": 0.3,
                               "model": {"psnr": m}, "gaussian_fill": {"psnr": g}})
    return {"name": "x", "split": split, "scenes": scenes}


def test_claims_and_verdicts():
    a = _file({"sar_missing_current": 0.45}, seed=1)  # A ends +0.30 over Gaussian with the radar missing
    b = _file({}, seed=2)
    rep = SV.analyse(a, b, n_boot=2000, label_a="m3", label_b="base")
    by = {r["name"]: r for r in rep["claims"]}
    assert len(rep["claims"]) == 6 and all(r["family_size"] == 6 for r in rep["claims"])
    r = by["m3 fill vs base fill @ sar_missing_current [psnr]"]
    assert r["mean_diff"] == pytest.approx(0.45, abs=0.02) and r["verdict"] == "real"
    assert by["base fill vs Gaussian fill @ sar_missing_current [psnr]"]["mean_diff"] == pytest.approx(-0.15, abs=0.02)
    assert by["m3 fill vs base fill @ baseline [psnr]"]["verdict"] in ("noise", "negligible")
    assert "Holm over 6 claims" in SV.markdown(rep)


def test_refuses_other_pixels_scenes_and_test_split():
    with pytest.raises(ValueError, match="different pixels"):
        SV.analyse(_file({}), _file({}, gauss=19.0), n_boot=100)
    b = _file({})
    b["scenes"] = b["scenes"][1:]
    with pytest.raises(ValueError, match="different scenes"):
        SV.analyse(_file({}), b, n_boot=100)
    with pytest.raises(ValueError, match="val stress files only"):
        SV.analyse(_file({}, split="test"), _file({}), n_boot=100)
    with pytest.raises(ValueError, match="missing"):
        SV.analyse(_file({}), _file({}), conditions=["sar_noise_1"], n_boot=100)


def test_one_file_gives_only_its_fill_vs_gaussian_claims(tmp_path):
    a = _file({"sar_missing_current": 0.45}, seed=1)
    rep = SV.analyse(a, None, n_boot=2000, label_a="base_s1")
    assert [r["name"] for r in rep["claims"]] == ["base_s1 fill vs Gaussian fill @ baseline [psnr]",
                                                  "base_s1 fill vs Gaussian fill @ sar_missing_current [psnr]"]
    assert rep["b"] is None and all(r["family_size"] == 2 for r in rep["claims"])
    assert rep["claims"][1]["mean_diff"] == pytest.approx(0.30, abs=0.02)
    assert "base_s1 vs the Gaussian fill" in SV.markdown(rep)
    with pytest.raises(ValueError):
        SV.analyse(_file({}, split="test"), None, n_boot=100)
    import json
    p = tmp_path / "a.json"
    p.write_text(json.dumps(a))
    out = tmp_path / "out.json"
    assert SV.main([str(p), "--n-boot", "500", "--json-out", str(out)]) == 0
    saved = json.loads(out.read_text())
    assert saved["files"] == [str(p)] and len(saved["claims"]) == 2
