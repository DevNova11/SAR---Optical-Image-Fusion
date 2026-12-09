"""evaluation/loro_seed_check.py on synthetic per-scene rows (no data/, no models, no test split).

    python -I -m pytest -q tests/test_loro_seed_check.py
"""
import importlib.util
import json
import os
import zlib

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("_crcd_loro_seed_check", os.path.join(ROOT, "evaluation", "loro_seed_check.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)

GROUPS = {"v1": "val", "v2": "val", "s1": "selection", "t1": "train", "w1": "val"}
REGION_OF = {"v1": "gulf", "v2": "gulf", "s1": "gulf", "t1": "gulf", "w1": "northwest"}


def _row(aoi, date, model_psnr, gauss_psnr, hidden=0.25):
    return {"aoi": aoi, "date": date, "level": "headline_25", "hidden_frac": hidden,
            "model": {"psnr": model_psnr}, "gaussian_fill": {"psnr": gauss_psnr}}


def _world(tmp_path, s1_shift=0.1, full_bonus=0.4):
    loro_dir, post_dir = tmp_path / "stageD", tmp_path / "postP5"
    loro_dir.mkdir()
    post_dir.mkdir()
    for region in ("gulf", "northwest"):
        rows0, rows1, full = [], [], []
        for a in [x for x in GROUPS if REGION_OF[x] == region]:
            for d in ("2018", "2020", "2022"):
                gp = 20.0 + int(d) % 7 * 0.1
                bump = 0.01 * (zlib.crc32(f"{a}{d}".encode()) % 5)
                rows0.append(_row(a, d, gp + 0.3 + bump, gp))
                rows1.append(_row(a, d, gp + 0.3 + s1_shift + bump, gp))
                full.append(_row(a, d, gp + 0.3 + full_bonus + bump, gp))
        (loro_dir / f"loro_fus_{region}.json").write_text(json.dumps({"region": region, "scenes": rows0}))
        if region == "gulf":  # only one region gets a seed-1 LORO model
            (post_dir / f"loro_fus_s1_{region}.json").write_text(json.dumps({"region": region, "scenes": rows1}))
        for n in K.FULL_NAMES:
            (post_dir / f"loro_{n}_{region}.json").write_text(json.dumps({"region": region, "scenes": full}))
    return dict(loro_dir=str(loro_dir), post_dir=str(post_dir), n_boot=200, groups=GROUPS)


def test_seed_spread_and_effects_on_the_regions_with_a_seed1_model(tmp_path):
    rep = K.run(**_world(tmp_path, s1_shift=0.1, full_bonus=0.4))
    by = {r["name"]: r for r in rep["records"]}
    assert rep["regions"] == ["gulf"]
    assert by["LORO s1 vs LORO s0, same pixels @ unseen (val + selection) [psnr]"]["mean_diff"] == pytest.approx(0.1)
    assert by["fullA_s0 vs LORO s1, same pixels @ unseen (val + selection) [psnr]"]["mean_diff"] == pytest.approx(0.3)
    assert by["fullA_s2 vs LORO s0, same pixels @ unseen (val + selection) [psnr]"]["mean_diff"] == pytest.approx(0.4)
    assert set(rep["per_aoi"]) == {"v1", "v2", "s1", "t1"}  # northwest has no seed-1 model, so w1 is not used
    assert rep["per_aoi"]["v1"]["loro_s1"] - rep["per_aoi"]["v1"]["loro_s0"] == pytest.approx(0.1)
    assert all(r["family_size"] == len(rep["records"]) for r in rep["records"])
    assert (tmp_path / "postP5" / "loro_seed_check.md").read_text().startswith("# Is the LORO-gap model effect")


def test_refuses_other_pixels_and_aois_outside_train_val(tmp_path):
    kw = _world(tmp_path)
    p = tmp_path / "postP5" / "loro_fus_s1_gulf.json"
    d = json.loads(p.read_text())
    d["scenes"][0]["hidden_frac"] = 0.3
    p.write_text(json.dumps(d))
    with pytest.raises(ValueError, match="masks differ"):
        K.run(**kw)
    d["scenes"][0]["hidden_frac"] = 0.25
    d["scenes"][0]["gaussian_fill"]["psnr"] += 1.0
    p.write_text(json.dumps(d))
    with pytest.raises(ValueError, match="Gaussian fill differs"):
        K.run(**kw)
    with pytest.raises(SystemExit, match="outside train"):
        K.run(**dict(kw, groups={k: v for k, v in GROUPS.items() if k != "t1"}))


def test_no_seed1_files_is_an_error(tmp_path):
    with pytest.raises(SystemExit, match="no loro_fus_s1"):
        K.run(post_dir=str(tmp_path), loro_dir=str(tmp_path), groups=GROUPS)


def test_landscape_sensitivity_averages_the_two_loro_seeds_where_both_exist(tmp_path):
    kw = _world(tmp_path, s1_shift=0.2, full_bonus=0.4)
    rows = [{"aoi": a, "region": REGION_OF[a], "group": GROUPS[a], "delta_sim": d, "delta_spec": -d,
             "effect": {n: 0.4 for n in K.FULL_NAMES}, "effect_mean": 0.4}
            for a, d in (("v1", 0.1), ("v2", 0.3), ("s1", 0.2), ("w1", 0.4))]
    lp = tmp_path / "landscape.json"
    lp.write_text(json.dumps({"full_models": list(K.FULL_NAMES), "rows": rows}))
    rep = K.run(**kw, landscape_path=str(lp))
    ls = rep["landscape_sensitivity"]
    by = {r["aoi"]: r for r in ls["rows"]}
    assert ls["n_aois"] == 4 and ls["n_two_loro_seeds"] == 3  # w1 (northwest) has no seed-1 model
    assert by["v1"]["effect_mean"] == pytest.approx(0.3) and by["w1"]["effect_mean"] == pytest.approx(0.4)
    assert by["v1"]["effect_mean_s0"] == pytest.approx(0.4)
    assert ls["delta_sim"]["mean of seeds"]["n_aois"] == 4 and "delta_spec" in ls
    assert "## Section Q.1 with the LORO side averaged" in (tmp_path / "postP5" / "loro_seed_check.md").read_text()
    rows[0]["effect"]["fullA_s0"] = 0.9  # a landscape file that does not describe the same pixels is refused
    lp.write_text(json.dumps({"full_models": list(K.FULL_NAMES), "rows": rows}))
    with pytest.raises(ValueError, match="does not match"):
        K.run(**kw, landscape_path=str(lp))


def test_regions_option_and_no_silent_overwrite_of_another_region_set(tmp_path):
    kw = _world(tmp_path)
    nw = tmp_path / "postP5" / "loro_fus_s1_northwest.json"
    nw.write_text((tmp_path / "stageD" / "loro_fus_northwest.json").read_text())  # seed-1 file for northwest too
    rep = K.run(regions=["gulf"], **kw)
    assert rep["regions"] == ["gulf"] and "w1" not in rep["per_aoi"]
    with pytest.raises(SystemExit, match="written for regions"):
        K.run(**kw)  # both regions now, same default output: refused
    out = str(tmp_path / "postP5" / "loro_seed_check_2folds")
    rep2 = K.run(out_stem=out, **kw)
    assert rep2["regions"] == ["northwest", "gulf"] or rep2["regions"] == ["gulf", "northwest"]
    assert "w1" in rep2["per_aoi"]
    assert json.loads((tmp_path / "postP5" / "loro_seed_check.json").read_text())["regions"] == ["gulf"]
    with pytest.raises(SystemExit, match="no seed-1 LORO file"):
        K.run(regions=["tn_coast"], out_stem=str(tmp_path / "x"), **kw)


def _add_seed(tmp_path, seed, shift, regions=("gulf", "northwest")):
    """A LORO seed-<seed> file per region: the stage D (seed 0) rows with the model PSNR shifted by `shift`."""
    for region in regions:
        d = json.loads((tmp_path / "stageD" / f"loro_fus_{region}.json").read_text())
        for r in d["scenes"]:
            r["model"]["psnr"] += shift
        (tmp_path / "postP5" / f"loro_fus_s{seed}_{region}.json").write_text(json.dumps(d))


def test_three_seeds_compares_seed2_and_the_seed_mean_on_every_region_with_all_three(tmp_path):
    kw = _world(tmp_path, s1_shift=0.1, full_bonus=0.4)
    _add_seed(tmp_path, 1, 0.1, regions=("northwest",))  # northwest now has seed 1 too
    _add_seed(tmp_path, 2, -0.2)
    rep = K.run_seeds(**kw)
    by = {r["name"]: r for r in rep["records"]}
    assert rep["regions"] == ["gulf", "northwest"] and rep["loro_seeds"] == list(K.LORO_SEEDS)
    assert by["LORO s2 vs LORO s0, same pixels @ unseen (val + selection) [psnr]"]["mean_diff"] == pytest.approx(-0.2)
    assert by["LORO s2 vs LORO s1, same pixels @ all held-out AOIs [psnr]"]["mean_diff"] == pytest.approx(-0.3)
    assert by["fullA_s0 vs LORO s2, same pixels @ unseen (val + selection) [psnr]"]["mean_diff"] == pytest.approx(0.6)
    mean_name = "fullA_s1 vs LORO mean of s0-s2, same pixels @ unseen (val + selection) [psnr]"
    assert by[mean_name]["mean_diff"] == pytest.approx(0.4 - (0.1 - 0.2) / 3)
    assert len(rep["records"]) == 4 + 2 * len(K.FULL_NAMES)
    assert all(r["family_size"] == len(rep["records"]) for r in rep["records"])
    v1 = rep["per_aoi"]["v1"]
    assert v1["loro_spread"]["range"] == pytest.approx(0.3) and v1["full_spread"]["range"] == pytest.approx(0.0)
    assert rep["spread_summary"]["unseen"] == {"n_aois": 4, "loro_range_larger": 4, "median_loro_range": 0.3,
                                               "median_full_range": 0.0}
    assert rep["spread_summary"]["all held-out"]["n_aois"] == 5
    md = (tmp_path / "postP5" / "loro_seed_check_3seeds.md").read_text()
    assert md.startswith("# The LORO-gap model effect with three LORO seeds") and "| v1 | val | gulf |" in md
    assert not (tmp_path / "postP5" / "loro_seed_check.json").exists()  # the 2-seed outputs are left alone


def test_three_seeds_uses_only_regions_with_all_three_and_refuses_mismatched_seeds(tmp_path):
    kw = _world(tmp_path)
    with pytest.raises(SystemExit, match="no region has both"):
        K.run_seeds(**kw)
    _add_seed(tmp_path, 2, 0.05, regions=("gulf",))
    rep = K.run_seeds(**kw)
    assert rep["regions"] == ["gulf"] and "w1" not in rep["per_aoi"]
    _add_seed(tmp_path, 1, 0.1, regions=("northwest",))
    _add_seed(tmp_path, 2, 0.05, regions=("northwest",))
    with pytest.raises(SystemExit, match="written for regions"):
        K.run_seeds(**kw)  # same default output, other regions: refused
    p = tmp_path / "postP5" / "loro_fus_s2_gulf.json"
    d = json.loads(p.read_text())
    d["scenes"][0]["gaussian_fill"]["psnr"] += 1.0
    p.write_text(json.dumps(d))
    with pytest.raises(ValueError, match="Gaussian fill differs"):
        K.run_seeds(out_stem=str(tmp_path / "other"), **kw)
    d["scenes"][0]["gaussian_fill"]["psnr"] -= 1.0
    d["scenes"] = d["scenes"][1:]
    p.write_text(json.dumps(d))
    with pytest.raises(ValueError, match="missing from one of the seeds"):
        K.run_seeds(out_stem=str(tmp_path / "other"), **kw)


def test_mean_rows_and_three_seed_landscape_shift():
    a = [_row("v1", "2018", 21.0, 20.0), _row("v1", "2020", 22.0, 20.0)]
    b = [_row("v1", "2018", 21.3, 20.0), _row("v1", "2020", 22.3, 20.0)]
    c = [_row("v1", "2018", 20.4, 20.0), _row("v1", "2020", 21.4, 20.0), _row("v2", "2018", 1.0, 1.0)]
    assert [r["model"]["psnr"] for r in K.mean_rows([a, b, b])] == pytest.approx([21.2, 22.2])
    with pytest.raises(ValueError, match="same scenes"):
        K.mean_rows([a, b, c])  # an extra scene in one seed
    per_aoi = {"v1": {"loro_s0": 0.3, "loro_s1": 0.6, "loro_s2": 0.0, **{n: 0.7 for n in K.FULL_NAMES}}}
    land = {"full_models": list(K.FULL_NAMES),
            "rows": [{"aoi": "v1", "region": "gulf", "delta_sim": 0.1, "effect": {n: 0.4 for n in K.FULL_NAMES},
                      "effect_mean": 0.4}]}
    three = K.landscape_sensitivity(per_aoi, land, seed_keys=K.LORO_SEEDS)
    assert three["rows"][0]["effect_mean"] == pytest.approx(0.4) and three["rows"][0]["loro_seeds"] == 3
    assert three["n_all_loro_seeds"] == 1
    two = K.landscape_sensitivity(per_aoi, land)  # default: seeds 0 and 1 only
    assert two["rows"][0]["effect_mean"] == pytest.approx(0.25) and two["n_two_loro_seeds"] == 1
