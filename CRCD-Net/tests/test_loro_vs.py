"""evaluation/loro_vs.py: a candidate recipe's pooled LORO gain against the baseline recipe's seeds, on synthetic
summaries (no real log is read)."""
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from evaluation import loro_vs as LV  # noqa: E402

REGIONS = ["east_coast", "gulf", "northwest", "deccan_south", "tn_coast", "western_ghats"]


def _summary(gain, seed=0, gauss=None, drop_region=None):
    rng = np.random.default_rng(seed)
    scenes = []
    for ri, r in enumerate(REGIONS):
        if r == drop_region:
            continue
        for a in range(3):
            for d in range(4):
                g = 20 + ri * 0.2 + a * 0.1 + d * 0.05 if gauss is None else gauss
                for lv in ("headline_25", "cloud_10"):
                    scenes.append({"aoi": f"{r}_{a}", "date": f"2020-0{d + 1}-01", "level": lv, "region": r,
                                   "hidden_frac": 0.3, "model": {"psnr": g + gain + rng.normal(0, 0.03)},
                                   "gaussian_fill": {"psnr": g}})
    return {"kind": "loro_fusion_summary", "name": "x", "scenes": scenes}


def test_claims_rule_and_seed_mean():
    bases = [_summary(0.19, 1), _summary(0.17, 2), _summary(0.30, 3)]
    rep = LV.analyse(_summary(0.25, 4), bases, n_boot=2000, label="v2")
    by = [r["name"] for r in rep["claims"]]
    assert by[2] == "v2 vs baseline recipe (3-seed mean), LORO pooled [psnr]"
    assert rep["n_scenes"] == 72 and rep["claims"][1]["mean_diff"] == pytest.approx(0.22, abs=0.02)
    assert rep["claims"][0]["aoi"]["n_aois"] == 6  # region clusters
    assert rep["rule"]["kept"] and rep["rule"]["candidate_minus_baseline"] == pytest.approx(0.03, abs=0.02)
    assert LV.analyse(_summary(0.05, 4), bases, n_boot=500)["rule"]["kept"] is False  # 0.17 below: not kept
    assert LV.analyse(_summary(0.25, 4), bases, cluster="aoi", n_boot=500)["claims"][0]["aoi"]["n_aois"] == 18
    assert "kept" in LV.markdown(rep)


def test_refuses_mismatched_files():
    with pytest.raises(ValueError, match="other scenes"):
        LV.analyse(_summary(0.2), [_summary(0.2, drop_region="gulf")], n_boot=100)
    with pytest.raises(ValueError, match="different pixels"):
        LV.analyse(_summary(0.2), [_summary(0.2, gauss=19.0)], n_boot=100)
    with pytest.raises(ValueError, match="no scenes"):
        LV.analyse(_summary(0.2), [_summary(0.2)], level="headline_60", n_boot=100)


def test_by_region_and_drop_one_are_descriptive_and_exact():
    """A gain carried by one region shows in by_region and in drop_one, and leaves the claims untouched."""
    base = _summary(0.20, 1)
    cand = _summary(0.20, 1)  # same noise draws as the baseline: differences are exact
    for s in cand["scenes"]:
        if s["region"] == "northwest":
            s["model"]["psnr"] += 0.6
    rep = LV.analyse(cand, [base], n_boot=500, label="v2")
    rows = {x["region"]: x for x in rep["by_region"]}
    assert list(rows) == sorted(REGIONS) and all(x["n_scenes"] == 12 for x in rows.values())
    assert rows["northwest"]["cand_minus_base"] == pytest.approx(0.6)
    assert rows["gulf"]["cand_minus_base"] == pytest.approx(0.0, abs=1e-12)
    assert rows["northwest"]["cand_minus_gauss"] == pytest.approx(rows["northwest"]["base_minus_gauss"] + 0.6)
    assert rep["n_regions_ahead"] == 1
    drop = {x["region"]: x["cand_minus_base"] for x in rep["drop_one"]}
    assert drop["northwest"] == pytest.approx(0.0, abs=1e-12) and drop["gulf"] == pytest.approx(0.6 / 5)
    assert rep["rule"]["candidate_minus_baseline"] == pytest.approx(0.1)  # pooled: 0.6 on 1 of 6 equal regions
    md = LV.markdown(rep)
    assert "candidate ahead in 1 of 6" in md and "| northwest | 12 | +0.600 |" in md


def test_no_by_region_without_regions():
    cand, base = _summary(0.25, 4), _summary(0.20, 1)
    for f in (cand, base):
        for s in f["scenes"]:
            del s["region"]
    rep = LV.analyse(cand, [base], cluster="aoi", n_boot=200)
    assert "by_region" not in rep and "drop_one" not in rep
    assert "By held-out region" not in LV.markdown(rep)


def test_more_seeds_compares_seed_means_and_applies_no_rule(tmp_path):
    """3 seeds against 3: the candidate side is averaged scene by scene, and the single-seed keep rule is left out."""
    import json

    def save(name, summary):
        summary["name"] = name
        (tmp_path / f"{name}.json").write_text(json.dumps(summary), encoding="utf-8")
        return str(tmp_path / f"{name}.json")

    cands = [save(f"v2_s{i}", _summary(g, 10 + i)) for i, g in enumerate((0.40, 0.10, 0.25))]
    bases = [save(f"base_s{i}", _summary(0.20, 20 + i)) for i in range(3)]
    out = tmp_path / "mean.json"
    assert LV.main([cands[0], "--more-seeds", *cands[1:], "--vs", *bases, "--n-boot", "300", "--json-out", str(out)]) == 0
    rep = json.loads(out.read_text(encoding="utf-8"))
    singles = [LV.analyse(json.loads(open(c, encoding="utf-8").read()), [json.loads(open(b, encoding="utf-8").read()) for b in bases],
                          n_boot=100)["claims"][2]["mean_diff"] for c in cands]
    assert rep["claims"][2]["mean_diff"] == pytest.approx(np.mean(singles))  # the mean of the seeds, exactly
    assert rep["claims"][2]["name"].startswith("v2 (3-seed mean) vs baseline recipe (3-seed mean)")
    assert rep["n_candidate_seeds"] == 3 and "rule" not in rep and len(rep["files"]["candidate"]) == 3
    assert "no rule is applied" in (tmp_path / "mean.md").read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="different pixels"):
        LV.seed_mean([_summary(0.2), _summary(0.2, gauss=19.0)])
