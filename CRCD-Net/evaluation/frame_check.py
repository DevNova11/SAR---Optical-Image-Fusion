"""Does the empty frame around the exported scenes inflate the fill's gain? Post hoc, validation sites only.

Every exported pair carries a thin frame of exact zeros (reflectance 0 in all four optical bands and 0 dB in both radar
bands) where the resampled picture does not reach the edge of its grid. The study's valid mask only drops -9999, so the
frame counts as ground: about 1.2% of the valid pixels on validation. The radar shows where the frame is, so a model
that reads radar can learn to leave it black, while a Gaussian fill smears the ground next to it into the frame. This
script scores each saved fill three ways, on the same scenes and the same drawn clouds as fusion/eval_fusion.py:

    as_scored   the study's protocol; must reproduce logs/eval_<run>_val.json
    not_scored  the same fills, with the frame left out of the scored pixels
    no_data     the frame treated as missing everywhere: neither method sees it, and it is not scored

    python -I -u evaluation/frame_check.py --out logs/frame_check/frame_check_val.json

It never loads the test split and changes no saved score.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import Dict, List, Sequence

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from evaluation import stats as ST  # noqa: E402
from fusion import eval_fusion as EF  # noqa: E402
from fusion import train_fusion as TF  # noqa: E402
from utils.atomic_io import replace_with_retry  # noqa: E402
from utils.frame import empty_frame  # noqa: E402

STUDY = [f"fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s{s}.pt" for s in (0, 1, 2)]
WAYS = ("as_scored", "not_scored", "no_data")


def score(pred: np.ndarray, tgt: np.ndarray, where: np.ndarray) -> Dict[str, float]:
    err2 = ((np.clip(pred, 0, TF.S2_SCALE) - tgt) ** 2).mean(-1)[where].mean()
    return {"psnr": EF.psnr_from_mse(err2), "rmse": float(np.sqrt(err2))}


def scene_rows(fill, s1, s2, valid, hide) -> Dict[str, Dict]:
    """{way: {"model": .., "gaussian_fill": ..}} for one scene and one drawn cloud. ``fill(s1, s2, valid, hide)`` runs
    the model."""
    frame = empty_frame(s1, s2, valid)
    tgt = np.clip(s2, 0, TF.S2_SCALE)
    clean = valid & ~frame
    seen = {"model": fill(s1, s2, valid, hide), "gaussian_fill": TF._gaussian_fill(s2, ~hide & valid)}
    if frame.any():
        blind = {"model": fill(s1, s2, clean, hide), "gaussian_fill": TF._gaussian_fill(s2, ~hide & clean)}
    else:
        blind = seen
    out = {"as_scored": {m: score(p, tgt, hide & valid) for m, p in seen.items()},
           "not_scored": {m: score(p, tgt, hide & clean) for m, p in seen.items()},
           "no_data": {m: score(p, tgt, hide & clean) for m, p in blind.items()}}
    h = hide & valid
    out["frame_share_hidden"] = float((frame & h).sum() / max(1, h.sum()))
    out["frame_share_valid"] = float(frame.sum() / max(1, valid.sum()))
    return out


def summary(rows: List[Dict], level: str, way: str, metric: str = "psnr") -> Dict:
    """Mean gain over the Gaussian fill with the study's site-level interval, p and verdict (no multiplicity
    correction: this is a check of one saved claim)."""
    rs = [r for r in rows if r["level"] == level]
    a = [r[way]["model"][metric] for r in rs]
    b = [r[way]["gaussian_fill"][metric] for r in rs]
    rec = ST.compare_metric(a, b, [r["aoi"] for r in rs], f"model vs gaussian_fill | {level} | {way}", metric)
    return {"model": float(np.mean(a)), "gaussian_fill": float(np.mean(b)), "gain": rec["mean_diff"],
            "aoi_ci95": rec["aoi"]["ci"], "p_aoi": rec["aoi"]["p"], "verdict": ST.verdict(rec)[0], "n_scenes": len(rs)}


def run(ckpts: Sequence[str], levels: Sequence[str], data_dir: str, device: str = "cpu") -> Dict:
    store = EF.load_eval_store("val", data_dir)
    out = {"split": "val", "note": "post hoc check of the zero frame; no saved score is changed", "levels": list(levels),
           "runs": {}}
    for path in ckpts:
        model, ck = EF.load_fusion_model(os.path.join(PROJECT_ROOT, path), device)
        norm, rows, t0 = ck["norm"], [], time.time()

        def fill(s1, s2, valid, hide):
            return TF._predict_scene(model, norm, s1, s2, valid, hide, device)

        for i, key in enumerate(sorted(store)):  # the order fixes each scene's cloud, as in eval_fusion
            s1, s2, valid = store[key]
            for lv in levels:
                hide = EF.level_mask(valid.shape, i, lv)
                if (hide & valid).sum() < 100:
                    continue
                rows.append({"aoi": key[0], "date": key[1], "level": lv, **scene_rows(fill, s1, s2, valid, hide)})
        name = os.path.basename(path)[:-3]
        out["runs"][name] = {"ckpt": path, "seconds": round(time.time() - t0),
                             "summary": {lv: {w: summary(rows, lv, w) for w in WAYS} for lv in levels},
                             "frame_share_hidden": {lv: float(np.mean([r["frame_share_hidden"] for r in rows if r["level"] == lv]))
                                                    for lv in levels},
                             "frame_share_valid": float(np.mean([r["frame_share_valid"] for r in rows if r["level"] == levels[0]])),
                             "scenes": rows}
        for lv in levels:
            print(name, lv, {w: (round(s["gain"], 3), [round(x, 2) for x in s["aoi_ci95"]], s["verdict"])
                             for w, s in out["runs"][name]["summary"][lv].items()}, flush=True)
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ckpt", nargs="+", default=STUDY)
    ap.add_argument("--levels", nargs="+", default=["headline_25"], choices=list(EF.LEVELS))
    ap.add_argument("--data", default=os.path.join(PROJECT_ROOT, "data"))
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.threads:
        import torch

        torch.set_num_threads(a.threads)
    res = run(a.ckpt, a.levels, a.data)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out + ".tmp", "w", encoding="utf-8") as f:
        json.dump(res, f)
    replace_with_retry(a.out + ".tmp", a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
