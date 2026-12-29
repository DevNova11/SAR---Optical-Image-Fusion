"""tools/warm_web.py asks for exactly what each page opens with. No server, no data.

    python -I -m pytest -q tests/test_warm_web.py
"""
import io
import json
import os
import sys
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tools import warm_web as W  # noqa: E402

D = ["2018-02-01", "2020-02-01", "2022-02-01", "2024-02-01"]
AOIS = [{"aoi": "b_val", "split": "val", "dates": D, "dw_dates": D[1:]}, {"aoi": "a_val", "split": "val", "dates": D, "dw_dates": D},
        {"aoi": "one_date", "split": "val", "dates": D[:1], "dw_dates": []}, {"aoi": "c_train", "split": "train", "dates": D[:2], "dw_dates": D[:2]}]
PAIRS = {"a_val": [{"t": "2021-01-01"}, {"t": "2023-05-05"}], "c_train": [{"t": "2022-02-02"}]}
META = {"cloud": {"default": 0.25}, "methods": [{"id": "baseline"}, {"id": "fusion"}, {"id": "cloud_aware"}]}


def names(jobs):
    return [j[0] for j in jobs]


def test_the_validation_sites_with_the_opening_settings_and_the_opener_last():
    jobs = W.plan(AOIS, PAIRS, META, ("explorer", "real", "change", "provenance"), last="a_val")
    assert names(jobs) == ["explorer b_val 2024-02-01", "change b_val dw", "change b_val classifier", "provenance b_val", "ablation b_val",
                           "explorer one_date 2018-02-01",
                           "explorer a_val 2024-02-01", "real cloud a_val 2023-05-05", "change a_val dw", "change a_val classifier",
                           "provenance a_val", "ablation a_val"]
    by = {n: (p, b) for n, p, b in jobs}
    model = {"methods": ["baseline", "fusion", "cloud_aware"], "fusion_ckpt": "default", "classifier_ckpt": "default"}
    assert by["explorer a_val 2024-02-01"] == ("/api/web/compare", {"aoi": "a_val", "date": D[-1], "cloud": 0.25, "seed": 0, **model})
    assert by["real cloud a_val 2023-05-05"] == ("/api/web/realcompare", {"aoi": "a_val", "t": "2023-05-05", **model})
    assert by["change a_val dw"][0] == "/api/web/change?aoi=a_val&d1=2018-02-01&d2=2024-02-01&source=dw"
    assert by["provenance a_val"][0].endswith("dates=" + "%2C".join(D))


def test_map_pictures_cover_every_listed_site_and_skip_missing_labels():
    jobs = W.plan(AOIS, PAIRS, META, ("layers",))
    assert len(jobs) == (4 * 4 - 1) + 4 * 4 + 3 + 2 * 4  # b_val has no labels on its first date, one_date has none
    assert W.plan(AOIS, PAIRS, META, ("layers",), sites=["c_train"])[0][1] == "/api/web/layer/c_train/2018-02-01/s2_rgb.png"


def test_a_failed_run_is_reported_and_the_rest_still_runs(monkeypatch, capsys):
    asked = []

    def ask(api, path, body=None, timeout=0):
        asked.append(path)
        if path.endswith("/aois"):
            return json.dumps({"aois": AOIS[1:2]}).encode()
        if path.endswith("/realclouds"):
            return json.dumps({"pairs": {}}).encode()
        if path.endswith("/meta"):
            return json.dumps(META).encode()
        if "source=classifier" in path:
            raise urllib.error.HTTPError(path, 500, "boom", None, io.BytesIO(b"out of memory"))
        return b"{}"

    monkeypatch.setattr(W, "ask", ask)
    assert W.main(["--only", "change", "explorer"]) == 1
    out = capsys.readouterr().out
    assert "2 of 3 ready" in out and "out of memory" in out and len(asked) == 6


def test_no_server(monkeypatch, capsys):
    def ask(*a, **k):
        raise urllib.error.URLError("refused")

    monkeypatch.setattr(W, "ask", ask)
    assert W.main([]) == 2 and "python app.py" in capsys.readouterr().out
