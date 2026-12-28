"""evaluation/m_decide.py: the fixed v2 rule applied to synthetic stats, eval and stress files in a temp dir."""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from evaluation import m_decide as MD  # noqa: E402


def _w(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


def _cand(post, name, psnr, comp, val_psnr, sar=None, seeds=(0, 1)):
    for s in seeds:
        _w(MD.stats_path(name, s, post), {"pair": [
            {"name": f"a vs b [psnr]", "mean_diff": psnr[s], "aoi": {"ci": [psnr[s] - 0.1, psnr[s] + 0.1]}, "verdict": "real"},
            {"name": f"a vs b [ssim]", "mean_diff": 0.0, "aoi": {"ci": [0, 0]}, "verdict": "noise"},
            {"name": f"a vs b [ssim_composite]", "mean_diff": comp[s], "aoi": {"ci": [0, 0]}, "verdict": "noise"}]})
        _w(MD.eval_path(name, s, post), {"scenes": [{"level": "headline_25", "model": {"psnr": val_psnr[s]}},
                                                    {"level": "cloud_10", "model": {"psnr": 99.0}}]})
    if sar is not None:
        _w(MD.stress_path(name, 0, post), {"levels": {"sar_missing_current": {"fusion_gain_model_vs_gaussian": {"psnr": sar}}}})


def test_rule(tmp_path):
    post = str(tmp_path)
    _cand(post, "m1_long3k", [0.13, 0.05], [0.002, -0.004], [21.8, 21.7])
    _cand(post, "m3_long3k_sardrop", [0.17, 0.10], [0.004, 0.001], [21.85, 21.75], sar=0.29)
    _cand(post, "m2_sardrop", [0.30, 0.25], [0.0, 0.0], [22.0, 21.9], sar=-0.01)  # best PSNR, fails the SAR rule
    d = MD.decide(post)
    by = {r["candidate"]: r for r in d["candidates"]}
    assert by["m1_long3k"]["qualifies"] and by["m3_long3k_sardrop"]["qualifies"]
    assert not by["m2_sardrop"]["qualifies"] and "Gaussian" in by["m2_sardrop"]["reasons"][0]
    assert d["winner"] == "m3_long3k_sardrop" and "--sar-dropout 0.2" in d["winner_flags"]
    assert by["m3_long3k_sardrop"]["mean_val_psnr"] == pytest.approx(21.8)
    assert "v2: `m3_long3k_sardrop`" in MD.markdown(d)


def test_fails_closed(tmp_path):
    post = str(tmp_path)
    _cand(post, "m1_long3k", [0.13, -0.01], [0.0, 0.0], [21.8, 21.7])  # s1 below the baseline
    _cand(post, "m3_long3k_sardrop", [0.17, 0.10], [0.0, -0.006], [21.9, 21.8], sar=0.3)  # composite SSIM too low
    _cand(post, "m2_sardrop", [0.2, 0.2], [0.0, 0.0], [21.9, 21.8], seeds=(0,))  # s1 and the stress file missing
    d = MD.decide(post)
    assert d["winner"] is None
    by = {r["candidate"]: r for r in d["candidates"]}
    assert by["m1_long3k"]["reasons"] == ["s1: val PSNR -0.010 dB below the baseline"]
    assert "composite SSIM" in by["m3_long3k_sardrop"]["reasons"][0]
    assert len(by["m2_sardrop"]["missing"]) == 3 and by["m2_sardrop"]["mean_val_psnr"] is None
    assert MD.main(["decide", "--post-dir", post]) == 3 and MD.main(["flags", "--post-dir", post]) == 3
    assert "none; the Stage A winner stays the fill" in open(os.path.join(post, "m_decision.md"), encoding="utf-8").read()


def test_flags_command(tmp_path, capsys):
    post = str(tmp_path)
    _cand(post, "m1_long3k", [0.13, 0.05], [0.0, 0.0], [21.8, 21.7])
    assert MD.main(["decide", "--post-dir", post]) == 0
    capsys.readouterr()
    assert MD.main(["flags", "--post-dir", post]) == 0
    assert capsys.readouterr().out.strip() == "--iters 3000 --patience 6"
