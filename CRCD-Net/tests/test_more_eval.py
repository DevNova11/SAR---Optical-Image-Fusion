"""evaluation/more_eval.py: the fills on the squares drawn by lot. And evaluation/recipe_eval.py on the same squares."""
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from evaluation import more_eval as ME  # noqa: E402

SIDE = 160


def _scene(seed, shift=0.0):
    """Fields and a lake: what another day shows says most of what is hidden today."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[:SIDE, :SIDE]
    ground = 0.12 + 0.05 * np.sin(x / 9) + 0.05 * np.cos(y / 7)
    s2 = np.stack([ground * k + shift for k in (0.6, 0.8, 1.0, 1.9)], -1) + rng.normal(0, .003, (SIDE, SIDE, 4))
    s1 = np.stack([-9 - 20 * ground, -16 - 25 * ground], -1) + rng.normal(0, .4, (SIDE, SIDE, 2))
    valid = np.ones((SIDE, SIDE), bool)
    return s1.astype(np.float32), np.clip(s2, 0, 1).astype(np.float32), valid


@pytest.fixture
def squares(monkeypatch):
    from fusion import train_fusion as TF

    store = {("a", "2020-01-10"): _scene(1), ("a", "2022-07-10"): _scene(2, .03), ("b", "2021-02-01"): _scene(3)}
    monkeypatch.setattr(TF, "load_store", lambda folder, aois: {k: v for k, v in store.items() if k[0] in aois})
    return store


def test_a_square_gets_a_row_per_scene_and_fill(squares, monkeypatch):
    from fusion import train_fusion as TF

    monkeypatch.setattr(ME, "_net", lambda path: (path, None))
    monkeypatch.setattr(TF, "_predict_scene", lambda model, norm, s1, s2, valid, hide, device: s2 + (0.01 if model == "good" else 0.1))
    index = {"2020-01-10": 0, "2022-07-10": 1}
    rows = ME.site_rows(("a", index, "somewhere", {"study_s0": "good", "study_s1": "bad"}, 2))
    got = {(r["date"], r["fill"]): r for r in rows}
    assert set(got) == {(d, f) for d in index for f in ("gaussian", "study_s0", "study_s1", "multidate")}
    # with a peak of 0.5, an error of 0.01 everywhere is 34 dB
    assert got["2020-01-10", "study_s0"]["psnr"] == pytest.approx(33.98, abs=.02) and got["2020-01-10", "study_s1"]["psnr"] == pytest.approx(13.98, abs=.1)
    m = got["2022-07-10", "multidate"]
    assert m["psnr"] > got["2022-07-10", "gaussian"]["psnr"] + 3 and m["days"] == 912 and m["shown"] == 1 and abs(m["expected"] - m["psnr"]) < 2.5


def test_a_square_with_one_date_has_no_multi_date_fill(squares):
    rows = ME.site_rows(("b", {"2021-02-01": 5}, "somewhere", {}, 2))
    assert [r["fill"] for r in rows] == ["gaussian"]


def test_a_scene_with_little_ground_does_not_count(squares):
    s1, s2, valid = squares["b", "2021-02-01"]
    valid[:, 20:] = False
    assert ME.site_rows(("b", {"2021-02-01": 5}, "somewhere", {}, 2)) == []


def test_the_curved_fit_is_judged_on_the_fresh_squares_only(squares, monkeypatch, tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    from data_tools import more_sites as MS
    from fusion import train_fusion as TF

    monkeypatch.setattr(ME, "OUT", str(tmp_path))
    monkeypatch.setattr(ME, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(TF, "list_scenes", lambda folder: {"a": ["2020-01-10", "2022-07-10"], "b": ["2021-02-01"]})
    monkeypatch.setattr(MS, "read_list", lambda *a: {"a": {"role": "fresh"}, "b": {"role": "learn"}})
    ME.main(["curved", "--jobs", "1", "--threads", "2"])
    got = json.loads((tmp_path / "fills_curved.json").read_text(encoding="utf-8"))
    assert got["sites"] == 1 and got["scenes"] == 2 and got["nets"] == {}
    assert {(r["aoi"], r["fill"]) for r in got["rows"]} == {("a", f) for f in ("gaussian", "multidate", "curved")}
    assert not (tmp_path / "fills.json").exists()  # the scores of all squares stay as they are
    monkeypatch.setattr(TF, "list_scenes", lambda folder: {"a": ["2020-01-10", "2022-07-10"]})
    monkeypatch.setattr(MS, "names", lambda role: {"learn": ["a"], "fresh": ["b"]}[role])
    ME.main(["curved", "--places", "learn", "--jobs", "1", "--threads", "2"])
    assert json.loads((tmp_path / "fills_curved_learn.json").read_text(encoding="utf-8"))["rows"] == got["rows"]


def test_the_table_with_the_curved_fit_keeps_the_fresh_squares_apart(tmp_path, monkeypatch):
    from data_tools import more_sites as MS

    monkeypatch.setattr(ME, "OUT", str(tmp_path))
    monkeypatch.setattr(MS, "read_list", lambda *a: {f"s{i}": {"main": MS.CLASSES[i % 5], "lon": 50 + i * 3, "lat": 20, "role": "fresh" if i > 7 else "learn"} for i in range(12)})
    rows = _rows()
    (tmp_path / "fills.json").write_text(json.dumps({"rows": rows}))
    new = [{**r, "fill": "curved", "psnr": r["psnr"] + 1} for r in rows if r["fill"] == "multidate"]
    for name, takes in (("fills_curved", lambda r: int(r["aoi"][1:]) > 7), ("fills_curved_learn", lambda r: int(r["aoi"][1:]) <= 7)):
        (tmp_path / f"{name}.json").write_text(json.dumps({"rows": [r for r in rows if r["fill"] == "multidate" and takes(r)] + [r for r in new if takes(r)]}))
    ME.main(["claims"])
    ME.main(["claims", "--fill", "curved"])
    old, got = (json.loads((tmp_path / f"claims_fills{x}.json").read_text(encoding="utf-8")) for x in ("", "_curved"))
    by = lambda d: {c["id"]: c["mean_diff"] for c in d["claims"]}  # noqa: E731
    assert by(got)["multidate_gaussian"] == pytest.approx(by(old)["multidate_gaussian"] + 1) and by(got)["study_gaussian"] == by(old)["study_gaussian"]
    assert got["groups"][-1]["places"] == "set aside" and got["groups"][-1]["multidate"]["sites"] == 4 and "set aside" not in [g["places"] for g in old["groups"]]
    assert "AD.3" in (tmp_path / "claims_fills_curved.md").read_text(encoding="utf-8") and "AC.1" in (tmp_path / "claims_fills.md").read_text(encoding="utf-8")


def _rows():
    rng, rows = np.random.default_rng(0), []
    for i in range(12):
        for d in ("2020-01-10", "2022-07-10"):
            base = 20 + rng.normal(0, 1)
            add = lambda f, v, **k: rows.append({"aoi": f"s{i}", "date": d, "fill": f, "psnr": base + v, "hidden": 9000, **k})  # noqa: E731, B023
            add("gaussian", 0)
            for s in range(3):
                add(f"study_s{s}", .5 + .1 * s + rng.normal(0, .05))
                add(f"v2_s{s}", rng.normal(0, .02))
            if i:  # the first square has one date's fill missing
                add("multidate", 3.0, expected=base + (3.5 if i % 4 else 7), days=900, shown=1.0)
    return rows


def test_a_network_counts_with_the_mean_of_its_seeds():
    rows = _rows()
    a, b = ME.by_scene(rows, "study"), ME.by_scene(rows, "gaussian")
    assert len(a) == len(b) == 24 and np.mean([a[k] - b[k] for k in a]) == pytest.approx(.6, abs=.03)
    gone = [r for r in rows if not (r["aoi"] == "s3" and r["fill"] == "study_s1")]
    assert len(ME.by_scene(gone, "study")) == 22  # a scene one seed is missing for is left out


def test_seasons_count_the_time_of_year_and_not_the_year():
    got = ME.seasons({"a": ["2018-02-01", "2020-02-01", "2024-01-20"], "b": ["2019-12-28", "2021-01-05"], "c": ["2020-02-01", "2021-07-01"], "d": ["2020-02-01"],
                      "e": ["2018-02-01", "2020-02-01", "2021-08-01"]})
    assert got == {"scenes": 10, "same": 5, "none": 3}  # d has nothing to be filled from; the August date of e has no other of its season


def test_the_four_claims_are_one_family_and_are_written_down(tmp_path, monkeypatch, capsys):
    from data_tools import more_sites as MS

    monkeypatch.setattr(ME, "OUT", str(tmp_path))
    monkeypatch.setattr(MS, "read_list", lambda *a: {f"s{i}": {"main": MS.CLASSES[i % 5], "lon": 50 + i * 3, "lat": 20} for i in range(12)})
    (tmp_path / "fills.json").write_text(json.dumps({"rows": _rows()}))
    ME.main(["claims"])
    got = json.loads((tmp_path / "claims_fills.json").read_text(encoding="utf-8"))
    by = {c["id"]: c for c in got["claims"]}
    assert set(by) == {f"{a}_{b}" for a, b, _ in ME.PAIRS} and all(c["family_size"] == 4 for c in by.values())
    assert by["study_gaussian"]["verdict"] == "real" and by["v2_gaussian"]["verdict"] != "real" and by["multidate_gaussian"]["n_sites"] == 11
    assert got["said"]["scenes"] == 22 and got["said"]["within"] == pytest.approx(18 / 22)
    assert got["groups"][0]["places"] == "all" and got["groups"][0]["multidate"]["scenes"] == 22
    assert got["seasons"]["validation"] == {"scenes": 24, "same": 16, "none": 4}  # most of the study's dates are a 1 February
    assert got["split"] == "drawn" and got["groups"][0]["study"]["sites_ahead"] == 12
    for g in got["groups"][:6]:  # everywhere and each kind of place: 2 or 3 squares a kind here, and no interval over two
        few = g["study"]["sites"] < 3
        assert (g["study"]["ci"] is None) == few and (few or g["study"]["ci"][0] <= g["study"]["gain"] <= g["study"]["ci"][1])
    text = (tmp_path / "claims_fills.md").read_text(encoding="utf-8")
    assert "against the Gaussian fill" in text and "| all | " in text and "against the Gaussian fill" in capsys.readouterr().out


# ================================================================ the classifier's scores on them
def test_the_recipes_are_scored_where_the_split_says():
    from data_tools import more_sites as MS
    from evaluation import recipe_eval as RE

    sites, region, folder = RE.where("val")
    assert folder == RE.DATA and set(sites) <= set(region)
    if not os.path.exists(MS.LIST):
        pytest.skip("not drawn yet")
    learn, region, folder = RE.where("learn")
    fresh = RE.where("fresh")[0]
    assert folder == MS.OUT and (len(learn), len(fresh)) == (75, 25) and not set(learn) & set(fresh) and region[learn[0]] == ""


def test_a_square_read_by_a_recipe(squares, monkeypatch):
    pytest.importorskip("torch")
    from evaluation import classifier_benchmark as CB
    from evaluation import multidate_eval as MDE
    from evaluation import recipe_eval as RE
    from semantics import train_classifier as TC

    asked = []
    monkeypatch.setattr(CB, "load_classifier", lambda p: {"path": p, "model": None, "norm": None, "use_sar": True, "cfg": {"sites": ["elsewhere"]}})
    monkeypatch.setattr(MDE, "_labels", lambda aoi, d, valid, folder: asked.append(folder) or np.where(valid, 1, 255).astype(np.uint8))
    monkeypatch.setattr(TC, "predict_probs", lambda model, norm, s1, s2, valid, vis_opt=None, zero_sar=False: np.eye(5, dtype=np.float32)[np.ones(valid.shape, int)])
    a = {"threads": 2, "levels": ("headline_25",), "data": "drawn"}
    rows = RE.site_rows(("a", {"new": ["x.pt"]}, {"2020-01-10": 0, "2022-07-10": 1}, a))
    assert set(asked) == {"drawn"} and [r["on"] for r in rows] == ["clear", "nofill_headline_25", "filled_headline_25"] * 2
    fits, real = [], MDE.fills_of
    monkeypatch.setattr(MDE, "fills_of", lambda *a, **k: fits.append(k["curved"]) or real(*a, **k))
    for more in ({}, {"curved": True}):
        RE.site_rows(("a", {"new": ["x.pt"]}, {"2020-01-10": 0, "2022-07-10": 1}, {**a, **more}))
    assert fits == [False, False, True, True]  # the recipes were compared on the straight fit; the web app's is asked for by name
    squares["b", "2021-03-20"] = squares["b", "2021-02-01"]  # 47 days later: medians of 45 days to either side share photos
    near = RE.site_rows(("b", {"new": ["x.pt"]}, {"2021-02-01": 5, "2021-03-20": 6}, a))
    assert {r["on"] for r in near} == {"clear", "nofill_headline_25"}
    del squares["b", "2021-03-20"]
    alone = RE.site_rows(("b", {"new": ["x.pt"]}, {"2021-02-01": 5}, a))
    assert [r["on"] for r in alone] == ["clear", "nofill_headline_25"]  # nothing to fill it from
    with pytest.raises(SystemExit):
        monkeypatch.setattr(CB, "load_classifier", lambda p: {"path": p, "model": None, "norm": None, "use_sar": True, "cfg": {"sites": ["a"]}})
        RE.site_rows(("a", {"new": ["x.pt"]}, {"2020-01-10": 0, "2022-07-10": 1}, a))


def test_the_saved_rows_can_be_read_one_half_of_the_year_at_a_time(tmp_path, monkeypatch, capsys):
    from evaluation import recipe_eval as RE

    monkeypatch.setattr(RE, "OUT", str(tmp_path))
    cm = lambda right: (np.eye(5) * right + 1).tolist()  # noqa: E731
    rows = [{"aoi": s, "date": d, "on": "clear", "looks": n, "run": i, "cm": cm(right)}
            for s in ("a", "b", "c") for i in (0, 1) for d, by in (("2020-12-01", (50, 60)), ("2021-03-15", (50, 60)), ("2021-03-16", (5, 60)))
            for n, right in zip(("old", "new"), by)]
    (tmp_path / "compare_x_learn.json").write_text(json.dumps({"recipes": {"old": "o.pt", "new": "n.pt"}, "rows": rows + [{"on": "change", "looks": "old", "aoi": "a"}]}))
    RE.main(["seasons", "--split", "learn", "--name", "x"])
    got = json.loads((tmp_path / "seasons_x_learn.json").read_text(encoding="utf-8"))["seasons"]
    dry, rest = got["December to mid-March"], got["the rest of the year"]
    assert (dry["scenes"], rest["scenes"]) == (6, 3) and "change" not in dry
    assert rest["clear"]["new"]["miou"] == pytest.approx(dry["clear"]["new"]["miou"]) and rest["clear"]["old"]["miou"] < dry["clear"]["old"]["miou"] - .3
    assert "the rest of the year, 3 scenes" in capsys.readouterr().out
