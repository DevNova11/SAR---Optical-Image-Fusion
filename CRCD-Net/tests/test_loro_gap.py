"""evaluation/loro_gap.py on synthetic per-scene rows (no data/, no models, no test split).

    python -I -m pytest -q tests/test_loro_gap.py
"""
import importlib.util
import os
import zlib

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("_crcd_loro_gap", os.path.join(ROOT, "evaluation", "loro_gap.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def _row(aoi, date, model_psnr, gauss_psnr, hidden=0.25, level="headline_25", region="r"):
    m = {"psnr": model_psnr, "ssim_composite": 0.5 + model_psnr / 100}
    g = {"psnr": gauss_psnr, "ssim_composite": 0.5 + gauss_psnr / 100}
    cm = [[10, 0, 0, 0, 0], [0, 10, 0, 0, 0], [0, 0, 10, 0, 0], [0, 0, 0, 10, 0], [0, 0, 0, 0, 10]]
    return {"aoi": aoi, "date": date, "level": level, "hidden_frac": hidden, "region": region, "model": m,
            "gaussian_fill": g, "downstream_cm": {"model": cm}}


GROUPS = {"v1": "val", "v2": "val", "v3": "val", "s1": "selection", "s2": "selection", "t1": "train"}


def _world(full_bonus=0.5, mask_bonus=0.2):
    full, loro, val = [], [], []
    for i, a in enumerate(sorted(GROUPS)):
        for d in ("2018", "2020", "2022"):
            gp = 20.0 + i + int(d) % 7 * 0.1
            bump = 0.01 * (zlib.crc32(f"{a}{d}".encode()) % 5)  # deterministic scene noise: the bootstrap is not degenerate
            loro.append(_row(a, d, gp + 0.2 + bump, gp))
            full.append(_row(a, d, gp + 0.2 + full_bonus + bump, gp))
            if GROUPS[a] == "val":  # val-protocol masks: other pixels, a different Gaussian baseline
                val.append(_row(a, d, gp + 1.0 + 0.2 + full_bonus + mask_bonus + bump, gp + 1.0, hidden=0.26))
                val.append(_row(a, d, 0.0, 0.0, hidden=0.6, level="high_60"))  # other levels must be ignored
    return full, loro, val


def test_pair_refuses_different_masks():
    a = [_row("v1", "2018", 21, 20, hidden=0.25)]
    with pytest.raises(ValueError, match="masks differ"):
        G.pair(a, [_row("v1", "2018", 21, 20, hidden=0.30)])
    assert len(G.pair(a, [_row("v1", "2018", 22, 20, hidden=0.25)])) == 1
    assert G.pair(a, [_row("v2", "2018", 22, 20)]) == []


def test_analyse_splits_model_and_mask_effects():
    full, loro, val = _world(full_bonus=0.5, mask_bonus=0.2)
    rep = G.analyse(full, loro, val, GROUPS, n_boot=200, seed=0)
    by = {r["name"]: r for r in rep["records"]}
    assert by["full vs LORO model, same pixels @ val [psnr]"]["mean_diff"] == pytest.approx(0.5)
    assert by["full vs LORO model, same pixels @ unseen (val + selection) [psnr]"]["effect"]["aoi_mean_diff"].keys() \
        == {"v1", "v2", "v3", "s1", "s2"}
    assert by["full vs LORO model, same pixels @ train (full model in sample) [psnr]"]["mean_diff"] == pytest.approx(0.5)
    assert by["full model gain over gaussian_fill: val masks vs LORO masks @ val [psnr]"]["mean_diff"] == \
        pytest.approx(0.2)
    assert by["LORO model vs gaussian_fill, LORO masks @ unseen (val + selection) [psnr]"]["mean_diff"] == \
        pytest.approx(0.2, abs=0.05)
    assert all("verdict" in r and r["family_size"] == len(rep["records"]) for r in rep["records"])
    assert rep["n_val_mask_pairs"] == 9  # 3 val AOIs x 3 dates; the high_60 rows are ignored
    v1 = rep["per_aoi"]["v1"]
    assert v1["group"] == "val" and v1["full_val_masks"] == pytest.approx(0.9, abs=0.05)
    assert rep["per_aoi"]["t1"]["full_val_masks"] is None
    assert G.markdown(rep, "fullX").startswith("# LORO vs val gap")


def test_analyse_refuses_mismatched_gaussian_fill():
    full, loro, val = _world()
    full[0]["gaussian_fill"]["psnr"] += 1.0
    with pytest.raises(ValueError, match="Gaussian fill differs"):
        G.analyse(full, loro, val, GROUPS, n_boot=50)


def test_groups_cover_train_and_val_only():
    g = G.groups_of()
    test = set(G.load(os.path.join(ROOT, "evaluation", "splits.json"))["test"])
    assert not test & set(g)
    assert sum(v == "val" for v in g.values()) == 6
    assert sum(v == "selection" for v in g.values()) == 4
    assert sum(v == "train" for v in g.values()) == 21


def test_run_reads_fold_files_and_excludes_aois(tmp_path, monkeypatch):
    full, loro, val = _world(full_bonus=0.5)
    loro_dir, post_dir = tmp_path / "stageD", tmp_path / "postP5"
    loro_dir.mkdir()
    post_dir.mkdir()
    for i, r in enumerate(G.REGIONS):  # spread the AOIs over the 6 fold files
        aois = sorted(GROUPS)[i::len(G.REGIONS)]
        for rows, d, name in ((full, post_dir, "fullX"), (loro, loro_dir, "fus")):
            sc = [dict(s, region=r) for s in rows if s["aoi"] in aois]
            (d / f"loro_{name}_{r}.json").write_text(G.json.dumps({"region": r, "scenes": sc}))
    (tmp_path / "val.json").write_text(G.json.dumps({"scenes": val}))
    monkeypatch.setattr(G, "groups_of", lambda: GROUPS)
    kw = dict(loro_dir=str(loro_dir), post_dir=str(post_dir), val_eval=str(tmp_path / "val.json"), n_boot=100)
    rep = G.run("fullX", **kw)
    assert rep["n_pairs"] == 18 and rep["excluded_aois"] == []
    assert (post_dir / "loro_gap_fullX.md").exists()
    rep2 = G.run("fullX", exclude=["v1"], **kw)
    assert rep2["n_pairs"] == 15 and "v1" not in rep2["per_aoi"] and rep2["excluded_aois"] == ["v1"]
    assert (post_dir / "loro_gap_fullX_without_v1.json").exists()


def test_run_uses_the_val_file_of_the_same_checkpoint(tmp_path, monkeypatch):
    """The mask effect compares one model with itself: the val file is found from the checkpoint the fold files name,
    and a val file from another checkpoint (e.g. seed 0's for a seed 1 run) is refused."""
    full, loro, val = _world(full_bonus=0.5)
    loro_dir, post_dir, logs = tmp_path / "stageD", tmp_path / "postP5", tmp_path / "logs"
    for d in (loro_dir, post_dir, logs):
        d.mkdir()
    for i, r in enumerate(G.REGIONS):
        aois = sorted(GROUPS)[i::len(G.REGIONS)]
        sc = lambda rows: [dict(s, region=r) for s in rows if s["aoi"] in aois]  # noqa: E731
        (post_dir / f"loro_fullX_{r}.json").write_text(G.json.dumps(
            {"region": r, "ckpt": "fusion\weights\stageA\m_s1.pt", "scenes": sc(full)}))
        (loro_dir / f"loro_fus_{r}.json").write_text(G.json.dumps({"region": r, "scenes": sc(loro)}))
    (logs / "eval_m_s1_val.json").write_text(G.json.dumps({"ckpt": "fusion/weights/stageA/m_s1.pt", "scenes": val}))
    (logs / "eval_m_s0_val.json").write_text(G.json.dumps({"ckpt": "fusion/weights/stageA/m_s0.pt", "scenes": val}))
    monkeypatch.setattr(G, "groups_of", lambda: GROUPS)
    monkeypatch.setattr(G, "LOGS", str(logs))
    kw = dict(loro_dir=str(loro_dir), post_dir=str(post_dir), n_boot=100)
    rep = G.run("fullX", **kw)
    assert rep["full_ckpt"] == "m_s1" and rep["val_eval"].endswith("eval_m_s1_val.json")
    with pytest.raises(ValueError, match="is from m_s0"):
        G.run("fullX", val_eval=str(logs / "eval_m_s0_val.json"), **kw)
    assert G.ckpt_key("a\b\c_s2.pt") == G.ckpt_key("a/b/c_s2.pt") == "c_s2"
    assert G.val_eval_for("c_s2", "L").replace("\\", "/") == "L/eval_c_s2_val.json"
    with pytest.raises(ValueError, match="do not name their checkpoint"):
        G.val_eval_for(None)
