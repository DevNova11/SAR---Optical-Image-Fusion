"""Known-story checks: does the classifier recover documented land-cover changes on AOIs it never trained on?

    python -I semantics/story_check.py --ckpt semantics/weights/exp/c05_p2_storyholdout_s0.pt --name c05

Stories (direction of change between the first and last cached date):
    bengaluru_sarjapur  Urban up      (train AOI: held out only by a model trained with --exclude-aois)
    chimakurthy_quarry  Forest down   (train AOI: same)
    dubai_islands_v2    Urban up      (val AOI: held out from every classifier)
For each AOI/date it reports the classifier's class fractions over valid pixels and Dynamic World's fractions
over its confidently labelled pixels, and whether the classifier's first->last change has the expected sign.
DW is itself a model, so agreement with DW is reported, not accuracy.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fusion.train_fusion import load_splits, load_store  # noqa: E402
from semantics.dw_labels import load_dw_labels  # noqa: E402
from semantics.land_cover_classifier import CLASS_NAMES  # noqa: E402

STORIES = {"bengaluru_sarjapur": ("Urban", +1), "chimakurthy_quarry": ("Forest", -1), "dubai_islands_v2": ("Urban", +1)}


def run(ckpt, data_dir):
    import torch

    from semantics.trained_classifier import TrainedLandCoverClassifier

    cfg = torch.load(ckpt, map_location="cpu")["config"]
    test = set(load_splits()["test"])
    clf = TrainedLandCoverClassifier(ckpt)
    out = {"ckpt": os.path.relpath(ckpt, PROJECT_ROOT), "excluded_aois": cfg.get("excluded_aois", []), "stories": {}}
    for aoi, (cls, sign) in STORIES.items():
        assert aoi not in test, "story AOIs must not be test AOIs"
        store = load_store(data_dir, [aoi])
        held_out = aoi in cfg.get("excluded_aois", []) or aoi in load_splits()["val"]
        rows = []
        for key in sorted(store):
            s1, s2, valid = store[key]
            cm = clf.predict(s1, s2).class_map
            lab, _ = load_dw_labels(key[0], key[1], data_dir, valid=valid)
            labelled = lab != 255
            rows.append({"date": key[1],
                         "clf": {n: float((cm[valid] == i).mean()) for i, n in enumerate(CLASS_NAMES)},
                         "dw": {n: float((lab[labelled] == i).mean()) for i, n in enumerate(CLASS_NAMES)}})
        c_delta = rows[-1]["clf"][cls] - rows[0]["clf"][cls]
        d_delta = rows[-1]["dw"][cls] - rows[0]["dw"][cls]
        out["stories"][aoi] = {"class": cls, "expected_sign": sign, "held_out_for_this_model": held_out,
                               "first": rows[0]["date"], "last": rows[-1]["date"], "clf_delta": c_delta,
                               "dw_delta": d_delta, "pass": bool(np.sign(c_delta) == sign), "dates": rows}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--data-dir", default=os.path.join(PROJECT_ROOT, "data"))
    a = ap.parse_args()
    res = run(a.ckpt, a.data_dir)
    with open(os.path.join(PROJECT_ROOT, "logs", f"story_{a.name}.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(f"{res['ckpt']} (excluded from training: {res['excluded_aois']})")
    print(f"{'AOI':22s} {'class':7s} {'held out':8s} {'first->last':23s} {'clf delta':>9s} {'DW delta':>9s}  pass")
    for aoi, s in res["stories"].items():
        print(f"{aoi:22s} {s['class']:7s} {str(s['held_out_for_this_model']):8s} {s['first']}->{s['last']} "
              f"{s['clf_delta']:+9.3f} {s['dw_delta']:+9.3f}  {'PASS' if s['pass'] else 'FAIL'}")


if __name__ == "__main__":
    main()
