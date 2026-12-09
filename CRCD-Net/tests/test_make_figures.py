"""make_figures.py on the result files already in logs/ (written to a temp dir) and on synthetic files for the
formats that do not exist yet (Stage A, B, C, D). No training, inference, torch or data/ access.

The synthetic files are produced by each stage's OWN code on fake inputs, so their format is the real one:
    Stage B  evaluation/classifier_benchmark.run + aggregate     (loaders / logits / fills replaced by stubs)
    Stage A  program/stage_a.promote1 / promote_loss / promote2  (ROOT -> temp dir, job queueing replaced by no-ops)
    Stage C  evaluation/change_benchmark.run + aggregate + fit_thresholds, change_stories.run  (stores, models injected)
    Stage D  evaluation/loro.run_*_eval + aggregate, stress_test.run_stress, uncertainty.run_*  (stage_d_common's
             fusion_predict / clf_probs replaced by deterministic stubs)
The "world" is a few small fake scenes per AOI: a smooth class map with urban gain / forest loss over the dates,
reflectance and backscatter drawn from per-class means. The stub classifier scores classes by distance to those
means (optical + weaker SAR evidence + noise); the stub fusion fill guesses hidden pixels from SAR.

    python -I -m pytest -q tests/test_make_figures.py
"""
import csv
import glob
import json
import math
import os
import re
import shutil
import sys
import types
import zlib

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import make_figures as MF  # noqa: E402
from dashboard import charts  # noqa: E402

LOGS = os.path.join(ROOT, "logs")
S = MF.S  # evaluation/stats.py, loaded by path


def _has(pattern):
    return bool(glob.glob(os.path.join(LOGS, pattern)))


def _rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def real_run(tmp_path_factory):
    if not os.path.isdir(LOGS):
        pytest.skip("no logs/ folder")
    out = tmp_path_factory.mktemp("figs")
    return MF.run(LOGS, str(out), n_boot=300), out


def test_runs_on_existing_logs_without_errors(real_run):
    rep, out = real_run
    errors = {k: v["status"] for k, v in rep["sources"].items() if v["status"].startswith("error")}
    assert not errors, errors
    assert os.path.exists(os.path.join(out, "manifest.json")) and os.path.exists(os.path.join(out, "README.md"))
    for w in rep["figures"]:
        for f in w["files"]:
            p = f if os.path.isabs(f) else os.path.join(ROOT, f)
            assert os.path.exists(p), f
    readme = open(os.path.join(out, "README.md"), encoding="utf-8").read()
    assert "provisional" in readme and "Dynamic World" in readme


def test_expected_figures_for_existing_inputs(real_run):
    rep, out = real_run
    names = {w["name"] for w in rep["figures"]}
    if _has("eval_*_val.json"):
        assert {"fusion_gain_psnr", "fusion_gain_ssim", "fusion_gain_by_level", "fusion_gain_by_aoi"} <= names
        assert any(n.startswith("downstream_miou_") for n in names)
    if _has("landcover_benchmark_*_val.json"):
        assert any(n.endswith("_contrasts") for n in names) and any("_cm_" in n for n in names)
    if _has("bare_land_*_val.json"):
        assert any(n.startswith("bare_land_") for n in names)
    if _has("story_*.json"):
        assert any(n.startswith("story_") for n in names)
    # every PNG has its table view next to it
    for w in rep["figures"]:
        if any(f.endswith(".png") for f in w["files"]):
            assert any(f.endswith(".csv") for f in w["files"]), w["name"]


def test_fusion_gain_csv_matches_logged_bootstrap(real_run):
    rep, out = real_run
    p = os.path.join(out, "fusion_gain_psnr.csv")
    if not os.path.exists(p):
        pytest.skip("no fusion evals")
    rows = {r["run"]: r for r in _rows(p)}
    for f in glob.glob(os.path.join(LOGS, "eval_*_val.json")):
        name = MF.stem_of(f, "eval_", "_val")
        logged = json.load(open(f))["levels"]["headline_25"]["bootstrap_model_vs_gaussian"]["psnr"]["mean_gain"]
        assert float(rows[name]["gain_vs_gaussian"]) == pytest.approx(logged, abs=1e-5)


def test_missing_sources_are_skipped_not_errors(tmp_path):
    logs = tmp_path / "logs"
    logs.mkdir()
    rep = MF.run(str(logs), str(tmp_path / "out"), n_boot=100)
    assert all(v["status"].startswith("skipped") for v in rep["sources"].values())
    assert rep["figures"] == []
    assert {"stageA", "classifier_benchmark", "change_benchmark", "change_stories", "stageD_loro", "stageD_stress",
            "stageD_uncertainty"} <= set(rep["sources"])


def _copy_some_logs(dst):
    os.makedirs(dst, exist_ok=True)
    copied = []
    for pat in ("eval_*_val.json", "landcover_benchmark_*_val.json"):
        for f in sorted(glob.glob(os.path.join(LOGS, pat)))[:1]:
            shutil.copy(f, dst)
            copied.append(os.path.join(dst, os.path.basename(f)))
    return copied


def test_test_split_results_are_refused(tmp_path):
    logs = tmp_path / "logs"
    copied = _copy_some_logs(str(logs))
    if not copied:
        pytest.skip("nothing to copy")
    for f in copied:
        d = json.load(open(f))
        if "raw" in d:
            d["raw"]["split"] = "test"
        else:
            d["split"] = "test"
        json.dump(d, open(f, "w"))
    rep = MF.run(str(logs), str(tmp_path / "out"), n_boot=100)
    for src in ("fusion_eval", "landcover_benchmark"):
        if rep["sources"][src]["inputs"]:
            assert "TEST-split" in rep["sources"][src]["status"], rep["sources"][src]
    rep2 = MF.run(str(logs), str(tmp_path / "out2"), n_boot=100, allow_test=True)
    assert any(v["status"] == "ok" for v in rep2["sources"].values())


def test_split_test_discovers_phase5_files_only(tmp_path):
    """--split test looks for *_test.json (stress files also at the top level, as Phase 5 writes them to results/)
    and turns the training catch-all (*.json) off, so stats_* and other files in results/ are never plotted."""
    r = tmp_path / "results"
    r.mkdir()
    for n in ("eval_P5_a_test.json", "eval_x_val.json", "stress_P5_b_test.json", "stats_eval_P5_a_test.json",
              "classifier_benchmark_P5_test.json", "change_benchmark_P5_c_test.json"):
        (r / n).write_text("{}")
    src = {s.name: s for s in MF.SOURCES}

    def names(s, split):
        return [os.path.basename(p) for p in MF.discover(src[s], str(r), split)]

    assert names("fusion_eval", "test") == ["eval_P5_a_test.json"]
    assert names("fusion_eval", "val") == ["eval_x_val.json"]
    assert names("stageD_stress", "test") == ["stress_P5_b_test.json"]
    assert names("classifier_benchmark", "test") == ["classifier_benchmark_P5_test.json"]
    assert names("change_benchmark", "test") == ["change_benchmark_P5_c_test.json"]
    for s in MF.VAL_ONLY_SOURCES:
        assert names(s, "test") == [], s
    assert MF.patterns_for(src["fusion_eval"]) == list(src["fusion_eval"].patterns)  # val is unchanged


def test_split_test_still_refuses_without_allow_test(tmp_path):
    res = tmp_path / "results"
    copied = [f for f in _copy_some_logs(str(res)) if os.path.basename(f).startswith("eval_")]
    if not copied:
        pytest.skip("nothing to copy")
    for f in copied:
        d = json.load(open(f))
        if "raw" in d:
            d["raw"]["split"] = "test"
        else:
            d["split"] = "test"
        json.dump(d, open(f.replace("_val.json", "_test.json"), "w"))
        os.remove(f)
    rep = MF.run(str(res), str(tmp_path / "out"), n_boot=100, split="test")
    assert rep["sources"]["fusion_eval"]["inputs"] and "TEST-split" in rep["sources"]["fusion_eval"]["status"]
    assert rep["sources"]["training"]["status"].startswith("skipped: no input")
    rep2 = MF.run(str(res), str(tmp_path / "out2"), n_boot=100, allow_test=True, split="test")
    assert rep2["split"] == "test" and rep2["sources"]["fusion_eval"]["status"] == "ok"
    assert "Test split (Phase 5)" in open(tmp_path / "out2" / "README.md", encoding="utf-8").read()


def test_stage_a_minimal_runs_and_unknown_classifier_benchmark(tmp_path):
    logs = tmp_path / "logs"
    (logs / "stageA").mkdir(parents=True)
    for i, (rung, params, psnr) in enumerate([("r0", 2e6, 21.0), ("r0", 5e6, 21.2), ("r1", 5e6, 21.4), ("r2", 5e6, 21.6)]):
        name = f"{rung}_d4_w{32 + 16 * i}_mid_shared" + ("__l1_ssim_s0" if rung == "r2" else "")
        json.dump({"name": name, "config": {"depth": 4, "base": 32, "fusion": "mid", "sar_branch": "shared",
                                            "loss": "l1_ssim", "patch": 96},
                   "params": params, "sec_per_it": 1.0, "iters_done": 150, "seconds": 200, "final": True,
                   "select": {"psnr": psnr, "ssim": 0.5, "iter": 150}, "history": []},
                  open(logs / "stageA" / f"{name}.json", "w"))
    json.dump({"promoted": []}, open(logs / "stageA" / "promote1.json", "w"))  # decider marker, not a run
    json.dump({"some_future_format": {}}, open(logs / "classifier_benchmark_c01_val.json", "w"))
    rep = MF.run(str(logs), str(tmp_path / "out"), n_boot=100)
    assert rep["sources"]["stageA"]["status"] == "ok" and "stageA_rungs" in rep["sources"]["stageA"]["figures"]
    assert rep["sources"]["classifier_benchmark"]["status"].startswith("skipped")
    assert any("classifier benchmark format not recognised" in n for n in rep["notes"])
    rows = _rows(tmp_path / "out" / "stageA_rungs.csv")
    assert len(rows) == 4 and {r["rung"] for r in rows} == {"r0", "r1", "r2"}


def test_benchmark_shaped_classifier_file_is_drawn(tmp_path):
    src = sorted(glob.glob(os.path.join(LOGS, "landcover_benchmark_*_val.json")))
    if not src:
        pytest.skip("no benchmark file to use as a template")
    logs = tmp_path / "logs"
    logs.mkdir()
    shutil.copy(src[0], logs / "classifier_benchmark_tmpl_val.json")
    rep = MF.run(str(logs), str(tmp_path / "out"), only=["classifier_benchmark"], n_boot=100)
    assert rep["sources"]["classifier_benchmark"]["status"] == "ok"
    assert any(n.startswith("classifier_benchmark_tmpl") for n in rep["sources"]["classifier_benchmark"]["figures"])


def test_training_summaries_detected(tmp_path):
    logs = tmp_path / "logs"
    logs.mkdir()
    json.dump({"name": "p2_crcdnet_s0", "config": {"arch": "crcdnet", "protocol": "P2"}, "best_select_psnr": 21.1,
               "seconds": 100}, open(logs / "train_p2_crcdnet_s0.json", "w"))
    json.dump({"name": "c01_p2_saropt_s0", "config": {"protocol": "P2"}, "best_iter": 2000, "seconds": 50,
               "history": [{"iter": 500, "mIoU": 0.4}, {"iter": 1000, "mIoU": 0.45}]}, open(logs / "c01_p2_saropt_s0.json", "w"))
    rep = MF.run(str(logs), str(tmp_path / "out"), only=["training"], n_boot=100)
    assert rep["sources"]["training"]["status"] == "ok"
    assert "training_P2_mIoU" in rep["sources"]["training"]["figures"]
    assert (tmp_path / "out" / "training_summary.csv").exists()


# ================================================================ colour rules used by every figure
def test_runs_never_take_reserved_method_colours():
    reserved = {charts.SLOTS["light"][i] for i in (1, 2, 3)}  # orange, aqua, yellow
    cols = charts.series_colors([f"run{i}" for i in range(5)])
    assert not set(cols.values()) & reserved
    with pytest.raises(ValueError):
        charts.series_colors([f"run{i}" for i in range(6)])
    mixed = charts.series_colors(["true", "gaussian", "fusion:a", "fusion:b", "nofill", "mean_fill"])
    assert mixed["gaussian"] == charts.SLOTS["light"][1] and mixed["nofill"] == charts.SLOTS["light"][2]
    assert mixed["fusion:a"] == charts.SLOTS["light"][0] and mixed["fusion:b"] not in reserved
    assert mixed["true"] == charts.THEMES["light"]["reference"]


def test_canonical_order_keeps_orange_away_from_yellow():
    order = charts.order_series(["mean_fill", "model", "gaussian_fill", "cloud_masked_sar_fallback", "true_optical"])
    assert order == ["true_optical", "gaussian_fill", "model", "cloud_masked_sar_fallback", "mean_fill"]
    order = charts.order_series(["mean_fill", "gaussian_fill", "model"])
    assert order.index("model") == 1  # blue between orange and yellow


# ================================================================ synthetic world (numpy only)
FOREST, AGRI, URBAN, BARE, WATER = range(5)
SPEC = np.array([[0.03, 0.05, 0.03, 0.30], [0.06, 0.09, 0.08, 0.27], [0.12, 0.13, 0.14, 0.20],
                 [0.20, 0.22, 0.26, 0.30], [0.04, 0.05, 0.03, 0.01]], np.float32)  # B2 B3 B4 B8 per class
BACK = np.array([[-8.0, -14.0], [-11.0, -18.0], [-5.0, -11.0], [-16.0, -24.0], [-20.0, -27.0]], np.float32)  # VV VH dB
DATES = ["2019-02-01", "2020-06-01", "2021-10-01", "2023-02-01"]
SPLITS = json.load(open(os.path.join(ROOT, "evaluation", "splits.json")))
VAL = list(SPLITS["val"])
SELECT = list(json.load(open(os.path.join(ROOT, "evaluation", "fusion_selection.json")))["selection"])


def _seed(*parts):
    return zlib.crc32("|".join(map(str, parts)).encode())


def class_map(aoi, j, h, w):
    """Smooth class map (AOI-specific class mix) with urban gain, forest loss and water change over the dates."""
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng(_seed(aoi))
    bias = rng.normal(0, 0.5, 5)
    if aoi.startswith("dubai") or aoi.startswith("custom_25p"):
        bias[[BARE, URBAN, WATER]] += [1.2, 0.8, 0.6]
    f = gaussian_filter(rng.normal(size=(5, h, w)), sigma=(0, 4, 4)) * 6 + bias[:, None, None]
    cls = f.argmax(0).astype(np.uint8)
    if j >= 1:
        cls[3:3 + 4 * j, w // 3:w // 3 + 12] = URBAN
    if j >= 2:
        cls[(cls == FOREST) & (np.arange(w)[None, :] < w // 3)] = AGRI
    if j >= 3:
        cls[-5:, :10][cls[-5:, :10] == WATER] = AGRI
    return cls


def scene(aoi, date, h=40, w=40):
    j = DATES.index(date) if date in DATES else 0
    cls = class_map(aoi, j, h, w)
    rng = np.random.default_rng(_seed(aoi, date))
    s2 = np.clip(SPEC[cls] + rng.normal(0, 0.012, (h, w, 4)), 0.001, 0.5).astype(np.float32)
    s1 = (BACK[cls] + rng.normal(0, 1.5, (h, w, 2))).astype(np.float32)
    valid = np.ones((h, w), bool)
    valid[:2, :2] = False
    lab = cls.copy()
    lab[rng.random((h, w)) < 0.04] = 255
    lab[~valid] = 255
    return (s1, s2, valid), lab


def world(aois, dates=DATES, h=40, w=40):
    store, labels = {}, {}
    for a in aois:
        for d in dates:
            store[(a, d)], labels[(a, d)] = scene(a, d, h, w)
    return store, labels


def _noise(seed, s1, shape, scale):
    key = int(abs(float(np.nansum(np.where(np.isfinite(s1), s1, 0)))) * 10) % (2**31)
    return np.random.default_rng((seed * 7919 + key) % (2**32)).normal(0, scale, shape)


def stub_logits(s1, s2, vis_opt=None, zero_sar=False, sharp=1.5, seed=0, noise=1.0):
    lo = -((s2[..., None, :] - SPEC) ** 2).sum(-1) / (2 * 0.04**2)
    ls = -((s1[..., None, :] - BACK) ** 2).sum(-1) / (2 * 3.0**2)
    if vis_opt is not None:
        lo = np.where(vis_opt[..., None], lo, 0.0)
    if zero_sar:
        ls = np.zeros_like(ls)
    return (sharp * (np.clip(lo, -12, 0) + ls + _noise(seed, s1, lo.shape, noise))).astype(np.float32)


def softmax(z):
    z = z - z.max(-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(-1, keepdims=True)


def stub_fill(s1, s2, valid, hide, zero_sar=False, seed=0):
    """Fusion-like fill: hidden pixels from the SAR-nearest class mean, blended with the visible mean; member noise
    grows where the SAR evidence is ambiguous (so the seed-ensemble spread tracks the error)."""
    vis = valid & ~hide
    mean = s2[vis].mean(0) if vis.any() else SPEC.mean(0)
    if zero_sar:
        guess = np.broadcast_to(mean, s2.shape)
        amb = np.ones(s2.shape[:2])
    else:
        ll = -((s1[..., None, :] - BACK) ** 2).sum(-1)
        top2 = np.sort(ll, -1)[..., -2:]
        amb = np.exp(-(top2[..., 1] - top2[..., 0]) / 8.0)
        guess = 0.45 * SPEC[ll.argmax(-1)] + 0.55 * _gauss_fill(s2, vis)
    out = guess + _noise(seed, s1, s2.shape, 1.0) * (0.004 + 0.03 * amb)[..., None]
    return np.clip(np.where(hide[..., None], out, s2), 0, 0.5).astype(np.float32)


def _gauss_fill(s2, vis):
    from fusion import train_fusion as TF

    return np.clip(TF._gaussian_fill(s2, vis), 0, TF.S2_SCALE).astype(np.float32)


def _load_eval(stem):
    import importlib.util

    name = f"_crcd_eval_{stem}"  # same module names as tests/test_stage_d.py, so stage_d_common is shared
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "evaluation", f"{stem}.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def _dump(path, obj, default=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, default=default)
    return path


# ---------------------------------------------------------------- Stage B
CLF_FAMILIES = {"c01_p2_saropt": dict(seeds=(0, 1, 2), use_sar=True, sharp=1.8, noise=1.0),
                "c02_p2_optonly": dict(seeds=(0, 1, 2), use_sar=False, sharp=1.6, noise=1.0),
                "c04_p2_temporal": dict(seeds=(0,), use_sar=True, sharp=2.2, noise=0.8)}


def make_stage_b(logs, name="stageB", n_boot=200):
    CB = _load_eval("classifier_benchmark")
    val_store, val_lab = world(VAL)
    sel_store, sel_lab = world(SELECT, DATES[:2])
    labels = {**val_lab, **sel_lab}

    def load_classifier(path, device="cpu"):
        n = os.path.splitext(os.path.basename(path))[0]
        fam, seed = re.sub(r"_s\d+$", "", n), int(n.rsplit("_s", 1)[1])
        p = CLF_FAMILIES[fam]
        return {"model": {"seed": 100 * len(fam) + seed, "sharp": p["sharp"], "noise": p["noise"]}, "norm": None,
                "cfg": {"use_sar": p["use_sar"], "seed": seed, "protocol": "P2"}, "use_sar": p["use_sar"], "path": path}

    def scene_fills(fusions, s1, s2, valid, hide):
        hm, vis = hide & valid, ~hide & valid
        out = {"gaussian": _gauss_fill(s2, vis)}
        for fname, (model, _) in fusions.items():
            out[f"fusion:{fname}"] = stub_fill(s1, s2, valid, hide, seed=model["seed"])
        return {k: np.where(hm[..., None], f, s2).astype(np.float32) for k, f in out.items()}

    def pipeline_logits(c, ctx, key, s1, s2, valid, hide, fills):
        m = c["model"]
        L = lambda s2x, vis=None: stub_logits(s1, s2x, vis, not c["use_sar"], m["sharp"], m["seed"], m["noise"])  # noqa: E731
        return {"true": L(s2), "nofill": L(s2, ~hide), **{p: L(f) for p, f in fills.items()}}

    clfs = [f"semantics/weights/exp/{f}_s{s}.pt" for f, p in CLF_FAMILIES.items() for s in p["seeds"]]
    fus = ["fusion/weights/exp/p2_crcdnet_s0.pt", "fusion/weights/exp/p2_crcdnet_s1.pt"]
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(CB, "load_classifier", load_classifier)
        mp.setattr(CB, "load_fusion_model", lambda p, device="cpu": ({"seed": int(p[-4])}, {"norm": None}))
        mp.setattr(CB, "load_eval_store", lambda split, data_dir: dict(sel_store) if split == "select" else dict(val_store))
        mp.setattr(CB, "load_store_for", lambda split, data_dir, phase5=False: dict(val_store))
        mp.setattr(CB, "labels_for", lambda key, valid, data_dir: labels[key])
        mp.setattr(CB, "scene_fills", scene_fills)
        mp.setattr(CB, "pipeline_logits", pipeline_logits)
        res = CB.run(clfs, fus, "val", log=lambda s: None)
    agg = CB.aggregate(res, "c01_p2_saropt", n_boot)
    return _dump(os.path.join(logs, f"classifier_benchmark_{name}_val.json"), {"raw": res, "aggregate": agg},
                 default=CB._jsonable)


# ---------------------------------------------------------------- Stage A
def _loss_presets():
    src = open(os.path.join(ROOT, "fusion", "train_flex.py"), encoding="utf-8").read()
    block = src[src.index("LOSS_PRESETS = {"):]
    block = block[:block.index("\n}")]
    return re.findall(r'^\s+"(\w+)": dict\(', block, re.M)


def _sa_run(name, cfg, rung_iters, patch, psnr, sec_per_it=None):
    params = int(1e5 * (cfg["base"] / 32) ** 2 * 2 ** (cfg["depth"] - 3) * (1.6 if cfg["sar_branch"] == "separate" else 1.0)
                 * (1.3 if cfg["fusion"] == "xattn" else 1.0))
    spi = sec_per_it if sec_per_it is not None else 0.2 + params / 1e6
    hist = [{"iter": it, "psnr": psnr - 0.15 * (k == 0), "ssim": 0.55 + 0.02 * (psnr - 21), "rmse": 0.02, "sam_deg": 4.0}
            for k, it in enumerate(sorted({rung_iters // 2, rung_iters}))]
    best = max(hist, key=lambda h: h["psnr"])
    return {"name": name, "config": {**cfg, "patch": patch, "iters": rung_iters, "protocol": "P2"}, "params": params,
            "sec_per_it": spi, "iters_done": rung_iters, "seconds": int(spi * rung_iters + 60 * len(hist)),
            "select": best, "history": hist, "final": True, "weights": None}


def make_stage_a(logs):
    """Synthetic Stage A search driven by program/stage_a's own deciders (they write the promote*.json markers)."""
    import program.stage_a as SA

    root = os.path.dirname(os.path.abspath(logs))
    assert os.path.basename(os.path.abspath(logs)) == "logs"
    d = os.path.join(logs, "stageA")
    os.makedirs(d, exist_ok=True)
    losses = _loss_presets()
    l_eff = {"l1": -0.05, "l1_ssim": 0.0, "l1_ssim_sam": 0.06, "l1_nomask": -0.3, "l1_ssim_nomask": -0.25,
             "l1_ssim_sam_nomask": -0.2}
    f_eff = {"early": 0.0, "mid": 0.2, "late": 0.1, "xattn": 0.25}

    def base_psnr(c):
        rng = np.random.default_rng(_seed(c["depth"], c["base"], c["fusion"], c["sar_branch"]))
        return (21.0 + {3: 0.0, 4: 0.15, 5: 0.1}[c["depth"]] + 0.05 * (c["base"] // 16 - 2) + f_eff[c["fusion"]]
                - 0.05 * (c["sar_branch"] == "shared") + rng.normal(0, 0.08))

    def write(run):
        _dump(os.path.join(d, run["name"] + ".json"), run)

    grid = {a["arch"]: a for a in SA.grid()}
    fake_flex = types.ModuleType("fusion.train_flex")
    fake_flex.LOSS_PRESETS = dict.fromkeys(losses)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(SA, "ROOT", root)
        mp.setattr(SA, "add", lambda *a, **k: True)
        mp.setattr(SA, "add_eval", lambda *a, **k: True)
        mp.setitem(sys.modules, "fusion.train_flex", fake_flex)
        for arch, a in grid.items():
            cfg = {k: a[k] for k in ("depth", "base", "fusion", "sar_branch")} | {"loss": "l1_ssim", "head": "plain", "seed": 0}
            slow = 20.0 if arch == "d5_w64_xattn_separate" else None  # projected over the 5.5 h cap at rung 1
            write(_sa_run(f"r0_{arch}", cfg, 150, 96, base_psnr(a), slow))
        SA.promote1()
        for r0 in json.load(open(os.path.join(d, "promote1.json")))["promoted"]:
            arch = r0[3:]
            if os.path.exists(os.path.join(d, f"r1_{arch}.json")) or f"r1_{arch}" in _skipped(d):
                continue
            cfg = {k: grid[arch][k] for k in ("depth", "base", "fusion", "sar_branch")} | {"loss": "l1_ssim", "head": "plain"}
            write(_sa_run(f"r1_{arch}", cfg, 600, 128, base_psnr(grid[arch]) + 0.4))
        SA.promote_loss()
        for r1 in json.load(open(os.path.join(d, "promote_loss.json")))["top_archs"]:
            arch = r1[3:]
            for loss in losses:
                if loss != "l1_ssim":
                    cfg = {k: grid[arch][k] for k in ("depth", "base", "fusion", "sar_branch")} | {"loss": loss, "head": "plain"}
                    write(_sa_run(f"rl_{arch}__{loss}", cfg, 600, 128, base_psnr(grid[arch]) + 0.4 + l_eff.get(loss, 0)))
        SA.promote2()
        for n in json.load(open(os.path.join(d, "promote2.json")))["runs"]:
            m = re.match(r"^r2_(.+?)__(.+?)(__refine)?_s(\d+)$", n)
            arch, loss, refine, seed = m.group(1), m.group(2), bool(m.group(3)), int(m.group(4))
            cfg = {k: grid[arch][k] for k in ("depth", "base", "fusion", "sar_branch")} | {
                "loss": loss, "head": "refine" if refine else "plain", "seed": seed}
            noise = np.random.default_rng(_seed(n)).normal(0, 0.05)
            write(_sa_run(n, cfg, 1500, 128, base_psnr(grid[arch]) + 0.9 + l_eff.get(loss, 0) + 0.05 * refine + noise))
    return d


def _skipped(d):
    p = os.path.join(d, "skipped_over_cap.json")
    return json.load(open(p)) if os.path.exists(p) else {}


# ---------------------------------------------------------------- Stage D
def _stage_d_stubs(mp, C):
    mp.setattr(C, "fusion_predict", lambda model, norm, s1, s2, valid, hide, zero_sar=False, device="cpu":
               stub_fill(s1, s2, valid, hide, zero_sar, model["seed"]))
    mp.setattr(C, "clf_probs", lambda model, norm, cfg, s1, s2, valid, vis_opt=None, zero_sar=False, extra=None, device="cpu":
               softmax(stub_logits(s1, s2, vis_opt, zero_sar or not cfg.get("use_sar", True), model.get("sharp", 1.5),
                                   model["seed"], model.get("noise", 1.0))))


def make_stage_d(logs):
    C, L, ST, U = (_load_eval(s) for s in ("stage_d_common", "loro", "stress_test", "uncertainty"))
    out = os.path.join(logs, "stageD")
    os.makedirs(out, exist_ok=True)
    clf_cfg = {"use_sar": True, "min_prob": 0.5}
    with pytest.MonkeyPatch.context() as mp:
        _stage_d_stubs(mp, C)
        # LORO: one fold file per region (eval_fold's output dict), then the module's own aggregate
        for region, aois in L.REGIONS.items():
            store, labels = world(aois, DATES[:2])
            clf = ({"seed": 7, "sharp": 1.5}, None, clf_cfg, None)
            fus = L.run_fusion_eval({"seed": 3}, None, store, ["headline_25", "high_60"], labels, clf)
            cls = L.run_classifier_eval(clf[0], None, clf_cfg, store, labels, None, ["headline_25", "high_60"])
            common = {"region": region, "held_out": list(aois), "n_train_aois": 31 - len(aois), "n_scenes": len(store),
                      "levels_order": ["headline_25", "high_60"], "note": "synthetic (tests/test_make_figures.py)"}
            C.write_json(os.path.join(out, f"loro_fus_{region}.json"),
                         {"kind": "fusion", "name": "fus", "ckpt": f"fusion/weights/stageD/loro_fus_{region}.pt",
                          "clf_ckpt": f"semantics/weights/stageD/loro_clf_{region}.pt", "config": {}, **common, **fus})
            C.write_json(os.path.join(out, f"loro_clf_{region}.json"),
                         {"kind": "classifier", "name": "clf", "ckpt": f"semantics/weights/stageD/loro_clf_{region}.pt",
                          "config": clf_cfg, **common, **cls})
        L.aggregate("fus", out)
        L.aggregate("clf", out)
        # stress: a single-date classifier with fusion, and a stacked-date classifier alone
        store, labels = world(VAL)
        for name, fusion, cfg in (("p2crcdnet_c01", ({"seed": 3}, None), clf_cfg),
                                  ("c07stack", None, {**clf_cfg, "stack_dates": 2})):
            res = ST.run_stress(store, labels, fusion, ({"seed": 11, "sharp": 1.5}, None, cfg), log_every=0)
            C.write_json(os.path.join(out, f"stress_{name}.json"), {
                "name": name, "split": "val", "fusion_ckpt": "fusion/weights/exp/p2_crcdnet_s0.pt" if fusion else None,
                "clf_ckpt": "semantics/weights/exp/x.pt", "clf_config": cfg, "clf_multi_date": ST.multi_date_kind(cfg),
                **res, "n_scenes": len({(r["aoi"], r["date"]) for r in res["scenes"]}),
                "seeds": {"rect": ST.SEED_RECT, "blob": ST.SEED_BLOB, "noise": ST.SEED_NOISE}})
        # uncertainty: 4-member fusion ensemble, 3-member classifier ensemble
        fu = U.run_fusion_uncertainty([({"seed": s}, None) for s in range(4)], store, ["headline_25", "high_60"], max_px=3000)
        C.write_json(os.path.join(out, "uncertainty_p2_crcdnet.json"), {
            "kind": "fusion", "name": "p2_crcdnet", "split": "val", "members": [f"m{s}" for s in range(4)],
            "members_missing": [], "levels_order": ["headline_25", "high_60"], "config": {}, **fu})
        cu = U.run_classifier_uncertainty([({"seed": 20 + s, "sharp": 2.0}, None, clf_cfg, None) for s in range(3)], store,
                                          labels, ["headline_25", "high_60"], max_px=3000)
        C.write_json(os.path.join(out, "uncertainty_c01_p2_saropt.json"), {
            "kind": "classifier", "name": "c01_p2_saropt", "split": "val", "members": [f"m{s}" for s in range(3)],
            "members_missing": [], "levels_order": ["headline_25", "high_60"], "config": clf_cfg, **cu})
    return out


# ---------------------------------------------------------------- Stage C
class StubChangeModel:
    """semantics.change_models-like model: the stub classifier on one date."""
    full_optical_only, multi_date, temporal = False, False, False

    def __init__(self, name, kind="trained", sharp=1.5, noise=1.0, excluded=(), use_sar=True):
        self.name, self.kind = name, kind
        self.key = f"{kind}:{name}" if kind != "rule" else "rule"
        self.full_optical_only = kind == "rule"
        self.sharp, self.noise, self.excluded, self.use_sar = sharp, noise, list(excluded), use_sar
        self.cfg = {"protocol": "P2", "excluded_aois": self.excluded}

    def excluded_aois(self):
        return list(self.excluded)

    def context_dates(self, k, keys):
        return []

    def predict_date(self, s1, s2x, valid, vis_opt=None, extra=None):
        from semantics.change_models import Pred

        z = stub_logits(s1, s2x, vis_opt, not self.use_sar, self.sharp, _seed(self.name) % 1000, self.noise)
        return Pred.from_probs(softmax(z).astype(np.float32))


def make_stage_c(logs, name="c01", n_boot=200):
    import importlib.util

    def load(stem):
        mod_name = f"_crcd_fig_{stem}"
        if mod_name not in sys.modules:
            spec = importlib.util.spec_from_file_location(mod_name, os.path.join(ROOT, "evaluation", f"{stem}.py"))
            mod = importlib.util.module_from_spec(spec)
            sys.modules[mod_name] = mod
            spec.loader.exec_module(mod)
        return sys.modules[mod_name]

    CBm, CS = load("change_benchmark"), load("change_stories")
    models = [StubChangeModel("c01_p2_saropt_s0"), StubChangeModel("c01_p2_saropt_s1"),
              StubChangeModel("c05_p2_storyholdout_s0", excluded=("bengaluru_sarjapur", "chimakurthy_quarry")),
              StubChangeModel("rule", kind="rule", sharp=1.0, noise=1.6, use_sar=False)]
    fills = {"gaussian": lambda s1, s2, valid, hide: _gauss_fill(s2, valid & ~hide),
             "fusion:p2_crcdnet_s0": lambda s1, s2, valid, hide: stub_fill(s1, s2, valid, hide, seed=0),
             "fusion:p2_crcdnet_s1": lambda s1, s2, valid, hide: stub_fill(s1, s2, valid, hide, seed=1)}
    info = {m.key: {"protocol": "P2"} for m in models}
    info.update({k: {"protocol": "P2"} for k in fills if k.startswith("fusion:")})
    sel_store, sel_lab = world(SELECT)
    res_sel = CBm.run(split="select", store=sel_store, label_fn=lambda k, v: sel_lab[k], models=models, fills=fills, info=info)
    th = CBm.fit_thresholds(res_sel)
    _dump(os.path.join(logs, f"change_thresholds_{name}.json"), th)
    th["_path"] = f"logs/change_thresholds_{name}.json"
    val_store, val_lab = world(VAL)
    res = CBm.run(split="val", store=val_store, label_fn=lambda k, v: val_lab[k], models=models, fills=fills, info=info,
                  thresholds=th, scenarios=["t2", "both"])
    agg = CBm.aggregate(res, n_boot)
    _dump(os.path.join(logs, f"change_benchmark_{name}_val.json"), {"raw": res, "aggregate": agg})

    def store_fn(aoi):
        return world([aoi])[0]

    def foot(aoi, date):
        m = np.zeros((40, 40), bool)
        m[:, 30:] = True
        return m, ["custom_25p2900_55p3400"]

    stories = CS.run(models=models, fills=fills, info=info, thresholds=th, store_fn=store_fn,
                     label_fn=lambda k, v: scene(k[0], k[1])[1], splits=SPLITS, footprint_fn=foot,
                     nodata_fn=lambda k, valid: np.zeros(valid.shape, bool))
    stories.update(clf=[], head=[], fusion=[])
    return _dump(os.path.join(logs, f"change_stories_{name}.json"), stories)


def make_all(logs, n_boot=200):
    """Every synthetic Stage A-D file under `logs` (a folder named 'logs'). Used by the tests and for previews."""
    os.makedirs(logs, exist_ok=True)
    make_stage_b(logs, n_boot=n_boot)
    make_stage_a(logs)
    make_stage_d(logs)
    make_stage_c(logs, n_boot=n_boot)
    return logs


@pytest.fixture(scope="module")
def synth(tmp_path_factory):
    logs = str(tmp_path_factory.mktemp("synth") / "logs")
    make_all(logs)
    out = str(tmp_path_factory.mktemp("synth_figs"))
    rep = MF.run(logs, out, n_boot=200)
    return logs, out, rep


def _figs(rep, src):
    return rep["sources"][src]["figures"]


# ================================================================ new formats: every source draws, no errors
def test_synthetic_sources_all_ok(synth):
    logs, out, rep = synth
    for src in ("classifier_benchmark", "stageA", "stageD_loro", "stageD_stress", "stageD_uncertainty",
                "change_benchmark", "change_stories"):
        assert rep["sources"][src]["status"] == "ok", (src, rep["sources"][src])
        assert _figs(rep, src), src
    for w in rep["figures"]:
        assert all(os.path.exists(os.path.join(ROOT, f)) or os.path.exists(f) for f in w["files"]), w
        if any(f.endswith(".png") for f in w["files"]):
            assert any(f.endswith(".csv") for f in w["files"]), w["name"]
    assert not any(v["status"].startswith("error") for v in rep["sources"].values())


def test_stage_b_figures_and_numbers(synth):
    logs, out, rep = synth
    names = set(_figs(rep, "classifier_benchmark"))
    n = "classifier_benchmark_stageB"
    assert {f"{n}_reliability", f"{n}_ece", f"{n}_per_class", f"{n}_verdicts", f"{n}_class_verdicts",
            f"{n}_miou_by_cloud", f"{n}_contrasts_family", f"{n}_contrasts_pipeline"} <= names
    d = json.load(open(os.path.join(logs, f"{n}_val.json")))
    L = d["aggregate"]["headline_25"]
    ece = {(r["pipeline"], r["family"]): r for r in _rows(os.path.join(out, f"{n}_ece.csv"))}
    for key, r in L["rows"].items():
        e = ece[(r["pipeline"], r["family"])]
        assert float(e["ece_before"]) == pytest.approx(r["calibration"]["raw"]["ece"], rel=1e-4)
        assert float(e["ece_after"]) == pytest.approx(r["calibration"]["cal"]["ece"], rel=1e-4)
    # stub classifiers are over-confident on the filled / no-fill rows: temperature scaling helps on average
    assert np.mean([float(e["ece_after"]) for e in ece.values()]) < np.mean([float(e["ece_before"]) for e in ece.values()])
    temps = _rows(os.path.join(out, f"{n}_temperature.csv"))
    assert all(1.0 < float(r["T"]) < 8.0 for r in temps)  # fitted inside the grid, not at its edge
    pc = _rows(os.path.join(out, f"{n}_per_class.csv"))
    r0 = next(r for r in pc if r["pipeline"] == "nofill" and r["family"] == "c01_p2_saropt")
    h = L["rows"]["nofill | c01_p2_saropt"]["hidden"]
    assert float(r0["mIoU"]) == pytest.approx(h["mIoU"], rel=1e-5)
    assert float(r0["Urban_aoi_ci_lo"]) == pytest.approx(h["aoi_ci"]["iou"][2][0], rel=1e-5)
    assert len(_rows(os.path.join(out, f"{n}_temperature.csv"))) == 7  # one temperature per checkpoint
    by = _rows(os.path.join(out, f"{n}_miou_by_cloud.csv"))
    assert {r["level"] for r in by} == {"low_10", "headline_25", "medium_30", "high_60"}
    v = _rows(os.path.join(out, f"{n}_verdicts.csv"))
    assert {r["verdict"] for r in v} <= {"real", "suggestive", "noise", "negligible", "insufficient"}
    assert len(v) == len(L["contrasts"])


def test_stats_adapter_reproduces_the_classifier_benchmark_contrasts(synth):
    logs, _, _ = synth
    d = json.load(open(os.path.join(logs, "classifier_benchmark_stageB_val.json")))
    L = d["aggregate"]["headline_25"]
    recs = S.analyze_classifier_benchmark(d, "headline_25", per_class=True, n_boot=200)
    mi = [r for r in recs if r["claim_family"] == "mIoU"]
    pc = [r for r in recs if r["claim_family"] == "per_class"]
    assert [r["name"] for r in mi] == [c["name"] for c in L["contrasts"]]
    assert [r["name"] for r in pc] == [c["name"] for c in L["class_contrasts"]]
    for a, b in zip(mi + pc, L["contrasts"] + L["class_contrasts"]):
        assert a["mean_diff"] == pytest.approx(b["mean_diff"], abs=1e-12)
        assert a["aoi"]["ci"] == pytest.approx(b["aoi"]["ci"], abs=1e-12)
        assert a["scene"]["ci"] == pytest.approx(b["scene"]["ci"], abs=1e-12)
        assert a["verdict"] == b["verdict"]
    two = {**d, "raw": {**d["raw"], "scenes": [s for s in d["raw"]["scenes"] if s["aoi"] in VAL[:2]]}}
    assert {r["verdict"] for r in S.analyze_classifier_benchmark(two, n_boot=100)} == {"insufficient"}


def test_stage_a_figures_follow_the_deciders(synth):
    logs, out, rep = synth
    names = set(_figs(rep, "stageA"))
    assert {"stageA_rungs", "stageA_halving", "stageA_leaderboard", "stageA_loss_sweep", "stageA_seeds"} <= names
    d = os.path.join(logs, "stageA")
    lb = _rows(os.path.join(out, "stageA_leaderboard.csv"))
    assert len(lb) == 63 and [int(r["rank_r0"]) for r in lb] == list(range(1, 64))
    promoted = set(json.load(open(os.path.join(d, "promote1.json")))["promoted"])
    assert {r["run"] for r in lb if r["promoted_r1"] == "True"} == promoted
    assert any(r["skipped_over_cap"] == "True" for r in lb)  # the slow d5_w64_xattn_separate config
    top3 = json.load(open(os.path.join(d, "promote2.json")))["top3"]
    seeds = _rows(os.path.join(out, "stageA_seeds.csv"))
    assert {(r["arch"], r["loss"]) for r in seeds} == {(a, l) for a, l, _ in top3}
    assert {r["head"] for r in seeds} == {"plain", "refine"}
    # make_figures' own ranking (used when the markers are missing) agrees with the deciders
    runs = [json.load(open(p)) for p in glob.glob(os.path.join(d, "r*_*.json"))]
    assert [(a, l) for a, l, _ in MF.sa_top3(runs)] == [(a, l) for a, l, _ in top3]
    k = math.ceil(0.25 * sum(r["name"].startswith("r0_") for r in runs))
    assert {r["name"] for r in MF.sa_ranked(runs, "r0_")[:k]} == promoted
    ls = _rows(os.path.join(out, "stageA_loss_sweep.csv"))
    assert {r["loss"] for r in ls} == set(_loss_presets())
    assert all(float(r["delta_vs_l1_ssim"]) == 0 for r in ls if r["loss"] == "l1_ssim")


def test_stage_d_figures_and_adapters(synth):
    logs, out, rep = synth
    names = set(_figs(rep, "stageD_loro")) | set(_figs(rep, "stageD_stress")) | set(_figs(rep, "stageD_uncertainty"))
    assert {"loro_fus_regions", "loro_fus_downstream", "loro_fus_by_level", "loro_fus_claims", "loro_clf_regions",
            "loro_clf_per_class", "loro_clf_claims", "stress_p2crcdnet_c01_landcover", "stress_p2crcdnet_c01_fusion",
            "stress_p2crcdnet_c01_deltas", "stress_c07stack_landcover", "uncertainty_p2_crcdnet_binned",
            "uncertainty_p2_crcdnet_controls", "uncertainty_c01_p2_saropt_risk_coverage", "uncertainty_auroc_fusion",
            "uncertainty_auroc_classifier"} <= names
    summ = json.load(open(os.path.join(logs, "stageD", "loro_fus_summary.json")))
    tab = [r for r in _rows(os.path.join(out, "loro_fus_table.csv")) if r["level"] == "headline_25"]
    for r in tab:
        if r["region"] in summ["per_region"]["headline_25"]:
            assert float(r["gain_psnr"]) == pytest.approx(summ["per_region"]["headline_25"][r["region"]]["gain_psnr"], rel=1e-5)
    assert len([r for r in tab if r["region"] in summ["per_region"]["headline_25"]]) == 6
    recs = S.analyze_loro(summ, "headline_25", "region", n_boot=200)
    assert {r["aoi"]["n_aois"] for r in recs} == {6}  # six region clusters
    assert {r["aoi"]["n_aois"] for r in S.analyze_loro(summ, "headline_25", "aoi", n_boot=200)} == {31}
    st = json.load(open(os.path.join(logs, "stageD", "stress_p2crcdnet_c01.json")))
    sr = S.analyze_stress(st, n_boot=200)
    assert {r["condition"] for r in sr} == set(S.stress_paired_conditions(st)) and "cloud_rect_10" not in {r["condition"] for r in sr}
    miss = next(r for r in sr if r["condition"] == "sar_missing_current" and r["pipeline"] == "model" and r["kind"] == "scalar")
    assert miss["mean_diff"] < 0  # no SAR -> the stub fusion fill falls back to the visible mean
    rc = _rows(os.path.join(out, "uncertainty_c01_p2_saropt_risk_coverage.csv"))
    ent = [r for r in rc if r["score"] == "entropy" and r["condition"] == "headline_25"]
    assert len(ent) == 20 and float(ent[-1]["coverage"]) == 1.0
    un = json.load(open(os.path.join(logs, "stageD", "uncertainty_c01_p2_saropt.json")))
    assert float(ent[-1]["risk"]) == pytest.approx(un["levels"]["headline_25"]["error_rate"], rel=1e-5)
    ua = S.analyze_uncertainty(un, n_boot=200)
    assert [r["level"] for r in ua] == list(un["levels"]) and all("verdict" in r for r in ua)


def test_stage_c_figures_and_adapter(synth):
    logs, out, rep = synth
    names = set(_figs(rep, "change_benchmark")) | set(_figs(rep, "change_stories"))
    n = "change_benchmark_c01"
    assert {f"{n}_f1", f"{n}_precision_recall", f"{n}_area_ratio", f"{n}_verdicts", f"{n}_ap", "change_stories_c01",
            "change_stories_c01_gross", "change_stories_c01_timeline"} <= names
    d = json.load(open(os.path.join(logs, f"{n}_val.json")))
    B = d["aggregate"]["blocks"]["headline_25|t2|all"]
    f1 = _rows(os.path.join(out, f"{n}_f1.csv"))
    row = next(r for r in f1 if r["row"] == "nofill | trained:c01_p2_saropt" and r["type"] == "urban_gain"
               and r["mode"] == "argmax")
    e = B["rows"]["nofill | trained:c01_p2_saropt"]["argmax"]["hidden"]["urban_gain"]
    assert float(row["pooled_f1"]) == pytest.approx(e["pooled_f1"], rel=1e-5)
    assert float(row["aoi_ci_lo"]) == pytest.approx(e["aoi_ci"][0], rel=1e-5)
    assert len(_rows(os.path.join(out, f"{n}_table.csv"))) > len(f1)  # every block, mode and region
    recs = S.analyze_change_benchmark(d)
    assert recs and all(r["region"] == ("whole" if r["name"].startswith("calibrated") else "hidden") for r in recs)
    assert all(r["verdict"] in {"real", "negligible", "suggestive", "noise", "insufficient"} for r in recs)
    assert "verdict" not in B["contrasts"][0]  # the adapter works on copies
    v = _rows(os.path.join(out, f"{n}_verdicts.csv"))
    assert len(v) == len(recs)
    assert _rows(os.path.join(out, "change_thresholds_c01.csv"))
    st = _rows(os.path.join(out, "change_stories_c01.csv"))
    assert {r["story"] for r in st} == {"dubai_islands_v2", "bengaluru_sarjapur", "chimakurthy_quarry"}
    # train-AOI stories are scored only with the checkpoint that held them out
    assert {r["model"] for r in st if r["story"] == "bengaluru_sarjapur"} <= {"trained:c05_p2_storyholdout_s0", "rule"}


def test_new_sources_refuse_test_split_files(synth, tmp_path):
    logs, _, _ = synth
    t = tmp_path / "logs"
    (t / "stageD").mkdir(parents=True)
    d = json.load(open(os.path.join(logs, "classifier_benchmark_stageB_val.json")))
    d["raw"]["split"] = "test"
    json.dump(d, open(t / "classifier_benchmark_stageB_val.json", "w"))
    d = json.load(open(os.path.join(logs, "stageD", "stress_p2crcdnet_c01.json")))
    d["split"] = "test"
    json.dump(d, open(t / "stageD" / "stress_p2crcdnet_c01_test.json", "w"))
    d = json.load(open(os.path.join(logs, "stageD", "uncertainty_p2_crcdnet.json")))
    d["split"] = "test"
    json.dump(d, open(t / "stageD" / "uncertainty_p2_crcdnet_test.json", "w"))
    d = json.load(open(os.path.join(logs, "stageD", "loro_fus_summary.json")))
    d["scenes"][0]["aoi"] = SPLITS["test"][0]  # a LORO file must never contain a test AOI
    json.dump(d, open(t / "stageD" / "loro_fus_summary.json", "w"))
    d = json.load(open(os.path.join(logs, "change_benchmark_c01_val.json")))
    d["raw"]["split"] = "test"
    json.dump(d, open(t / "change_benchmark_c01_test.json", "w"))
    d = json.load(open(os.path.join(logs, "change_stories_c01.json")))
    d["stories"][SPLITS["test"][0]] = d["stories"].pop("dubai_islands_v2")
    json.dump(d, open(t / "change_stories_c01.json", "w"))
    rep = MF.run(str(t), str(tmp_path / "out"), n_boot=100)
    for src in ("classifier_benchmark", "stageD_stress", "stageD_uncertainty", "stageD_loro", "change_benchmark",
                "change_stories"):
        assert "TEST-split" in rep["sources"][src]["status"], (src, rep["sources"][src]["status"])
        assert rep["sources"][src]["figures"] == []


def test_missing_pieces_are_skipped_gracefully(synth, tmp_path):
    """Partial outputs (fold files before the aggregate, a stress run without a classifier, an old-style
    classifier benchmark without calibration) draw what they can and never error."""
    logs, _, _ = synth
    t = tmp_path / "logs"
    (t / "stageD").mkdir(parents=True)
    for f in glob.glob(os.path.join(logs, "stageD", "loro_clf_*.json")):
        if not f.endswith("_summary.json"):
            shutil.copy(f, t / "stageD")
    d = json.load(open(os.path.join(logs, "stageD", "stress_p2crcdnet_c01.json")))
    for s in d["scenes"]:
        s.pop("downstream_cm", None)
    for v in d["levels"].values():
        v.pop("landcover", None)
        v.pop("mIoU_delta_vs_baseline", None)
    json.dump(d, open(t / "stageD" / "stress_fusiononly.json", "w"))
    d = json.load(open(os.path.join(logs, "classifier_benchmark_stageB_val.json")))
    d["raw"]["reliability"], d["raw"]["temperature"] = {}, {}
    for L in d["aggregate"].values():
        for r in L["rows"].values():
            r.pop("calibration", None)
    json.dump(d, open(t / "classifier_benchmark_nocal_val.json", "w"))
    rep = MF.run(str(t), str(tmp_path / "out"), n_boot=100)
    assert not any(v["status"].startswith("error") for v in rep["sources"].values()), rep["sources"]
    assert rep["sources"]["stageD_loro"]["status"].startswith("skipped")
    assert any("loro.py aggregate --name clf" in n for n in rep["notes"])
    assert "stress_fusiononly_fusion" in _figs(rep, "stageD_stress")
    assert "stress_fusiononly_landcover" not in _figs(rep, "stageD_stress")
    cb = _figs(rep, "classifier_benchmark")
    assert "classifier_benchmark_nocal_per_class" in cb and "classifier_benchmark_nocal_reliability" not in cb


# ================================================================ post-Phase 5 LORO-gap analysis (train + val only)
def _loro_gap_report():
    """A real evaluation/loro_gap.py report (analyse) on synthetic rows: 2 val AOIs, 1 selection AOI, 1 train AOI."""
    G = _load_eval("loro_gap")
    groups = {"v1": "val", "v2": "val", "s1": "selection", "t1": "train"}
    cm = [[10, 0, 0, 0, 0], [0, 10, 0, 0, 0], [0, 0, 10, 0, 0], [0, 0, 0, 10, 0], [0, 0, 0, 0, 10]]

    def row(a, d, m, g, hidden=0.25):
        return {"aoi": a, "date": d, "level": "headline_25", "hidden_frac": hidden, "region": "r",
                "model": {"psnr": m, "ssim_composite": 0.5 + m / 100},
                "gaussian_fill": {"psnr": g, "ssim_composite": 0.5 + g / 100}, "downstream_cm": {"model": cm}}

    full, loro, val = [], [], []
    for i, a in enumerate(sorted(groups)):
        for d in ("2018", "2020", "2022"):
            gp, bump = 20.0 + i, 0.01 * (zlib.crc32(f"{a}{d}".encode()) % 5)
            loro.append(row(a, d, gp + 0.2 + bump, gp))
            full.append(row(a, d, gp + 0.6 + bump, gp))
            if groups[a] == "val":
                val.append(row(a, d, gp + 1.7 + bump, gp + 1.0, hidden=0.26))
    rep = G.analyse(full, loro, val, groups, n_boot=100, seed=0)
    for a, r in rep["per_aoi"].items():
        r.update(nearest_train_km_full=50.0 + len(a), nearest_train_km_loro=80.0 + len(a))
    return rep


def test_loro_gap_figures_replot_the_saved_records(tmp_path):
    rep = _loro_gap_report()
    post = tmp_path / "logs" / "postP5"
    post.mkdir(parents=True)
    _dump(post / "loro_gap_fullX.json", rep, default=float)
    _dump(post / "loro_gap_fullX_without_v1.json", rep, default=float)  # sensitivity reruns are not drawn
    out = tmp_path / "out"
    res = MF.run(str(tmp_path / "logs"), str(out), only=["loro_gap"], n_boot=100)
    src = res["sources"]["loro_gap"]
    assert src["status"] == "ok" and len(src["inputs"]) == 1, src
    assert _figs(res, "loro_gap") == ["loro_gap_fullX", "loro_gap_fullX_by_aoi"]
    by = {r["name"]: r for r in rep["records"]}
    rows = _rows(out / "loro_gap_fullX.csv")
    assert {r["claim"] for r in rows} == set(by)
    for r in rows:
        assert float(r["diff"]) == pytest.approx(by[r["claim"]]["mean_diff"])
        assert r["verdict"] == by[r["claim"]]["verdict"]
    aoi_rows = _rows(out / "loro_gap_fullX_by_aoi.csv")
    assert [r["aoi"] for r in aoi_rows] == ["v1", "v2", "s1"]  # val first, then selection; train AOIs are not drawn
    assert aoi_rows[2]["full_val_masks"] == ""  # selection AOIs have no val-protocol run: a gap, not a zero
    assert float(aoi_rows[0]["loro"]) == pytest.approx(rep["per_aoi"]["v1"]["loro"])


def test_loro_gap_is_val_only(tmp_path):
    src = {s.name: s for s in MF.SOURCES}["loro_gap"]
    (tmp_path / "postP5").mkdir()
    (tmp_path / "postP5" / "loro_gap_fullX.json").write_text("{}")
    assert "loro_gap" in MF.VAL_ONLY_SOURCES and MF.discover(src, str(tmp_path), "test") == []


# ================================================================ post-Phase 5 LORO seed checks (train + val only)
def _loro_seed_check_report(three=True):
    """A real evaluation/loro_seed_check.py report on synthetic rows: 2 val AOIs, 1 selection AOI, 1 train AOI."""
    K = _load_eval("loro_seed_check")
    groups = {"v1": "val", "v2": "val", "s1": "selection", "t1": "train"}

    def rows(shift):
        out = []
        for i, a in enumerate(sorted(groups)):
            for d in ("2018", "2020", "2022"):
                gp, bump = 20.0 + i, 0.01 * (zlib.crc32(f"{a}{d}{shift}".encode()) % 5)
                out.append({"aoi": a, "date": d, "level": "headline_25", "hidden_frac": 0.25, "region": "r",
                            "model": {"psnr": gp + shift + bump}, "gaussian_fill": {"psnr": gp}})
        return out

    fulls = {n: rows(0.6 + 0.05 * k) for k, n in enumerate(K.FULL_NAMES)}
    if three:
        rep = K.analyse_seeds({"loro_s0": rows(0.2), "loro_s1": rows(0.3), "loro_s2": rows(0.5)}, fulls, groups,
                              n_boot=100, seed=0)
    else:
        rep = K.analyse(rows(0.2), rows(0.3), fulls, groups, n_boot=100, seed=0)
    rep["regions"] = ["r"]
    return rep


def test_loro_seed_check_figures_replot_the_saved_records(tmp_path):
    rep3, rep2 = _loro_seed_check_report(), _loro_seed_check_report(three=False)
    post = tmp_path / "logs" / "postP5"
    _dump(post / "loro_seed_check_3seeds.json", rep3, default=float)
    _dump(post / "loro_seed_check.json", rep2, default=float)
    out = tmp_path / "out"
    res = MF.run(str(tmp_path / "logs"), str(out), only=["loro_seed_check"], n_boot=100)
    src = res["sources"]["loro_seed_check"]
    assert src["status"] == "ok" and len(src["inputs"]) == 2, src
    # the two-seed file has no per-seed report, so only its forest plot is drawn
    assert sorted(_figs(res, "loro_seed_check")) == ["loro_seed_check", "loro_seed_check_3seeds",
                                                     "loro_seed_check_3seeds_by_aoi"]
    by = {r["name"]: r for r in rep3["records"]}
    rows = _rows(out / "loro_seed_check_3seeds.csv")
    assert {r["claim"] for r in rows} == set(by)
    for r in rows:
        assert float(r["diff"]) == pytest.approx(by[r["claim"]]["mean_diff"], abs=1e-5)  # the CSV keeps 6 decimals
        assert r["verdict"] == by[r["claim"]]["verdict"]
    aoi_rows = _rows(out / "loro_seed_check_3seeds_by_aoi.csv")
    assert [r["aoi"] for r in aoi_rows] == ["v1", "v2", "s1"]  # val first, then selection; train AOIs are not drawn
    v1 = rep3["per_aoi"]["v1"]
    assert float(aoi_rows[0]["loro_s2"]) == pytest.approx(v1["loro_s2"], abs=1e-5)
    assert float(aoi_rows[0]["loro_range"]) == pytest.approx(v1["loro_spread"]["range"], abs=1e-5)


def test_loro_seed_check_is_val_only(tmp_path):
    src = {s.name: s for s in MF.SOURCES}["loro_seed_check"]
    (tmp_path / "postP5").mkdir()
    (tmp_path / "postP5" / "loro_seed_check_3seeds.json").write_text("{}")
    assert "loro_seed_check" in MF.VAL_ONLY_SOURCES and MF.discover(src, str(tmp_path), "test") == []
    assert [os.path.basename(p) for p in MF.discover(src, str(tmp_path))] == ["loro_seed_check_3seeds.json"]


def test_only_keeps_the_other_sources_in_the_manifest_and_index(tmp_path):
    post = tmp_path / "logs" / "postP5"
    _dump(post / "loro_gap_fullX.json", _loro_gap_report(), default=float)
    _dump(post / "loro_seed_check_3seeds.json", _loro_seed_check_report(), default=float)
    logs, out = str(tmp_path / "logs"), tmp_path / "out"
    full = MF.run(logs, str(out), n_boot=100)
    assert full["sources"]["loro_gap"]["status"] == "ok" and "merged" not in full
    part = MF.run(logs, str(out), only=["loro_seed_check"], n_boot=50)
    man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert man["sources"]["loro_gap"]["figures"] == ["loro_gap_fullX", "loro_gap_fullX_by_aoi"]  # kept, not dropped
    assert man["sources"]["loro_gap"]["n_boot"] == 100 and man["sources"]["loro_seed_check"]["n_boot"] == 50
    assert {w["name"] for w in man["figures"]} == {w["name"] for w in full["figures"]}
    assert man["merged"]["redrawn_sources"] == ["loro_seed_check"] and "loro_gap" in man["merged"]["kept_sources"]
    assert part["merged"] == man["merged"]
    index = (out / "README.md").read_text(encoding="utf-8")
    assert "## loro_gap_fullX_by_aoi" in index and "## loro_seed_check_3seeds_by_aoi" in index
    assert "only loro_seed_check redrawn" in index
    # a manifest of another split is not merged into
    m = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    (out / "manifest.json").write_text(json.dumps(dict(m, split="test")), encoding="utf-8")
    again = MF.run(logs, str(out), only=["loro_seed_check"], n_boot=50)
    assert "merged" not in again and list(again["sources"]) == ["loro_seed_check"]


def test_merge_with_an_older_manifest_keeps_its_notes_once(tmp_path):
    old = {"created": "2026-12-05T08:50:04", "logs": "logs", "split": "val", "n_boot": 2000, "seed": 0,
           "sources": {"loro_gap": {"inputs": ["a"], "status": "ok", "figures": ["g1"]},
                       "loro_seed_check": {"inputs": ["b"], "status": "ok", "figures": ["old_s"]}},
           "figures": [{"name": "g1", "files": [], "caption": ""}, {"name": "old_s", "files": [], "caption": ""}],
           "notes": ["old note", "shared note"]}
    p = tmp_path / "manifest.json"
    p.write_text(json.dumps(old), encoding="utf-8")
    new = {"created": "2026-12-09T07:30:00", "logs": "logs", "split": "val", "n_boot": 100, "seed": 0,
           "sources": {"loro_seed_check": {"inputs": ["b"], "status": "ok", "figures": ["new_s"], "notes": ["shared note"]}},
           "figures": [{"name": "new_s", "files": [], "caption": ""}], "notes": ["shared note"]}
    m = MF.merge_manifest(new, str(p))
    assert [w["name"] for w in m["figures"]] == ["g1", "new_s"]  # SOURCES order: loro_gap, then loro_seed_check
    assert m["sources"]["loro_gap"]["n_boot"] == 2000 and m["sources"]["loro_gap"]["created"] == old["created"]
    assert m["notes"] == ["shared note", "old note"]
    assert MF.merge_manifest(new, str(tmp_path / "missing.json")) is new


# ================================================================ post-Phase 5 LOLO (train + val only)
def _lolo_gap_report():
    """A real evaluation/lolo.py report (analyse) on synthetic rows with the real target counts per landscape type
    (forest 3, water 3, agriculture 1, urban 3), 3 scenes each."""
    LO = _load_eval("lolo")
    rows = []
    for i, t in enumerate(LO.FOLD_TYPES):
        for j in range(1 if t == "agriculture" else 3):
            a = f"{t}_{j}"
            for d in ("2018", "2020", "2022"):
                g, bump = 20.0 + i + j, 0.01 * (zlib.crc32(f"{a}{d}".encode()) % 5)
                rows.append({"type": t, "region": f"r{j}", "aoi": a, "date": d, "gauss": g, "full": g + 0.6 + bump,
                             "loro": g + 0.3 + bump, "lolo": g + 0.1 + 2 * bump,
                             "n_seeds": {"full": 3, "loro": 3, "lolo": 1}})
    return LO.analyse(rows, n_boot=100, seed=0)


def test_lolo_gap_figures_replot_the_saved_records(tmp_path):
    rep = _lolo_gap_report()
    post = tmp_path / "logs" / "postP5"
    post.mkdir(parents=True)
    _dump(post / "lolo_gap.json", rep, default=float)
    out = tmp_path / "out"
    res = MF.run(str(tmp_path / "logs"), str(out), only=["lolo_gap"], n_boot=100)
    src = res["sources"]["lolo_gap"]
    assert src["status"] == "ok" and len(src["inputs"]) == 1, src
    assert _figs(res, "lolo_gap") == ["lolo_gap", "lolo_gap_by_aoi"]
    recs = rep["primary"] + rep["by_type"]
    rows = _rows(out / "lolo_gap.csv")
    assert [r["claim"] for r in rows] == [r["name"] for r in recs]
    assert [r["family"] for r in rows] == ["primary"] * len(rep["primary"]) + ["by type"] * len(rep["by_type"])
    for r, rec in zip(rows, recs):
        assert float(r["diff"]) == pytest.approx(rec["mean_diff"], abs=1e-5)
        assert r["verdict"] == rec["verdict"]
    aoi_rows = _rows(out / "lolo_gap_by_aoi.csv")
    assert {r["aoi"] for r in aoi_rows} == set(rep["per_aoi"])
    a = next(r for r in aoi_rows if r["aoi"] == "urban_1")
    want = rep["per_aoi"]["urban_1"]
    assert a["type"] == "urban" and float(a["lolo"]) == pytest.approx(want["lolo"], abs=1e-5)
    assert float(a["loro_minus_lolo"]) == pytest.approx(want["loro_minus_lolo"], abs=1e-5)
    assert a["n_seeds_lolo"] == "1" and a["n_seeds_full"] == "3"
    assert MF._lolo_label(rep["by_type"][0]["name"]) == "LORO − LOLO, forest"
    agri = next(r for r in rows if r["family"] == "by type" and "agriculture" in r["claim"])
    assert agri["verdict"] == "insufficient" and agri["n_aois"] == "1"  # one AOI: described, not tested
    assert MF._lolo_label(rep["by_type"][-1]["name"]) == "LORO − LOLO, urban (13 training AOIs, not size-matched)"


def test_lolo_gap_is_val_only_and_skips_without_files(tmp_path):
    src = {s.name: s for s in MF.SOURCES}["lolo_gap"]
    (tmp_path / "postP5").mkdir()
    assert MF.discover(src, str(tmp_path)) == []
    (tmp_path / "postP5" / "lolo_gap.json").write_text("{}")
    assert "lolo_gap" in MF.VAL_ONLY_SOURCES and MF.discover(src, str(tmp_path), "test") == []
    assert [os.path.basename(p) for p in MF.discover(src, str(tmp_path))] == ["lolo_gap.json"]
