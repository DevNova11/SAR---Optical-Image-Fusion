"""Why does Bare Land get worse under fusion fill? Spectral-drift diagnosis on hidden pixels.

    python -I -u evaluation/diagnose_bare_land.py --name e01 --fusion fusion/weights/exp/e01_crcdnet_v2.pt

For hidden (synthetic-cloud) pixels that Dynamic World labels Bare Land, at the 25% headline masks:
1. Mean true vs filled reflectance per band, NDVI and brightness (bias = fill - true).
2. Class centroids from TRAIN-split true spectra (DW labels); nearest-centroid assignment with the pooled
   within-class covariance (LDA / Mahalanobis) for true, Gaussian-filled and fusion-filled spectra.
3. Drift direction: displacement (fill - true) projected onto the unit vector from the Bare centroid towards
   each other class centroid, as a fraction of that centroid distance. Positive = moved towards that class.
4. Where the trained classifier sends those pixels (true / Gaussian / fusion / no-fill).
5. Bias vs true brightness (regression-to-the-mean check), per-AOI breakdown, and SAR backscatter per class.
Val/select only.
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

from fusion import train_fusion as TF  # noqa: E402
from fusion.eval_fusion import CLASS_NAMES, level_mask, load_eval_store, load_fusion_model  # noqa: E402

BARE = 3
BANDS = ["B2", "B3", "B4", "B8"]


def ndvi(x):
    return (x[..., 3] - x[..., 2]) / (x[..., 3] + x[..., 2] + 1e-6)


def train_centroids(data_dir, per_class=60_000, seed=0):
    from semantics.dw_labels import load_dw_labels

    rng = np.random.default_rng(seed)
    store = TF.load_store(data_dir, TF.load_splits()["train"])
    pix = {c: [] for c in range(5)}
    sar = {c: [] for c in range(5)}
    for key, (s1, s2, valid) in sorted(store.items()):
        lab = load_dw_labels(key[0], key[1], data_dir, valid=valid)
        if lab is None:
            continue
        for c in range(5):
            m = lab[0] == c
            if m.any():
                idx = np.flatnonzero(m.ravel())
                idx = rng.choice(idx, min(len(idx), 4000), replace=False)
                pix[c].append(s2.reshape(-1, 4)[idx])
                sar[c].append(s1.reshape(-1, 2)[idx])
    X = {c: np.concatenate(v)[:per_class] for c, v in pix.items() if v}
    S = {c: np.concatenate(v)[:per_class] for c, v in sar.items() if v}
    mu = {c: x.mean(0) for c, x in X.items()}
    within = sum(np.cov((x - mu[c]).T) * (len(x) - 1) for c, x in X.items()) / (sum(len(x) for x in X.values()) - len(X))
    return mu, np.linalg.inv(within), {c: s.mean(0) for c, s in S.items()}, {c: len(x) for c, x in X.items()}


def nearest(x, mu, icov):
    d = np.stack([np.einsum("ni,ij,nj->n", x - mu[c], icov, x - mu[c]) for c in range(5)], -1)
    return d.argmin(-1)


def run(fusion_paths, clf_path, split, data_dir):
    from semantics.dw_labels import load_dw_labels
    from semantics.train_classifier import predict_probs
    from semantics.trained_classifier import TrainedLandCoverClassifier

    mu, icov, sar_train, n_train = train_centroids(data_dir)
    fusions = {os.path.splitext(os.path.basename(p))[0]: load_fusion_model(p) for p in fusion_paths}
    clf = TrainedLandCoverClassifier(clf_path)
    store = load_eval_store(split, data_dir)
    keep = {"true": [], "gaussian": [], **{f: [] for f in fusions}}
    pred = {"true": [], "gaussian": [], "nofill": [], **{f: [] for f in fusions}}
    aoi_of, sar_val, lab_all, s1_bare = [], {c: [] for c in range(5)}, [], []
    for i, key in enumerate(sorted(store)):
        s1, s2, valid = store[key]
        lab = load_dw_labels(key[0], key[1], data_dir, valid=valid)
        if lab is None:
            continue
        lab = lab[0]
        hide = level_mask(valid.shape, i, "headline_25")
        hm = hide & valid
        vis = ~hide & valid
        fills = {"gaussian": np.clip(TF._gaussian_fill(s2, vis), 0, TF.S2_SCALE)}
        for f, (model, ck) in fusions.items():
            fills[f] = np.clip(TF._predict_scene(model, ck["norm"], s1, s2, valid, hide, "cpu"), 0, TF.S2_SCALE)
        for c in range(5):
            sar_val[c].append(s1[hm & (lab == c)])
        mb = hm & (lab == BARE)
        if not mb.any():
            continue
        keep["true"].append(np.clip(s2[mb], 0, TF.S2_SCALE))
        for f, x in fills.items():
            keep[f].append(x[mb])
        P = lambda s2x, vis_opt=None: predict_probs(clf.model, clf.norm, s1, s2x, valid, vis_opt=vis_opt).argmax(-1)[mb]  # noqa: E731
        pred["true"].append(P(s2))
        pred["nofill"].append(P(s2, ~hide))
        for f, x in fills.items():
            pred[f].append(P(np.where(hm[..., None], x, s2).astype(np.float32)))
        aoi_of += [key[0]] * int(mb.sum())
    K = {k: np.concatenate(v) for k, v in keep.items()}
    Pd = {k: np.concatenate(v) for k, v in pred.items()}
    aoi_of = np.array(aoi_of)
    t = K["true"]
    out = {"n_bare_hidden_px": int(len(t)), "train_px_per_class": {CLASS_NAMES[c]: n for c, n in n_train.items()},
           "train_centroids": {CLASS_NAMES[c]: m.tolist() for c, m in mu.items()}, "methods": {}}
    for k, x in K.items():
        r = {"mean": x.mean(0).tolist(), "bias": (x - t).mean(0).tolist(), "ndvi": float(ndvi(x).mean()),
             "brightness": float(x.mean()), "rmse": float(np.sqrt(((x - t) ** 2).mean())),
             "nearest_centroid": {CLASS_NAMES[c]: float((nearest(x, mu, icov) == c).mean()) for c in range(5)}}
        if k != "true":
            d = x - t
            r["drift_towards"] = {}
            for c in range(5):
                if c == BARE:
                    continue
                v = mu[c] - mu[BARE]
                r["drift_towards"][CLASS_NAMES[c]] = float((d @ v).mean() / (v @ v))  # fraction of the Bare->class distance
        out["methods"][k] = r
    out["classifier_on_bare_px"] = {k: {CLASS_NAMES[c]: float((p == c).mean()) for c in range(5)} for k, p in Pd.items()}
    bright = t.mean(1)
    qs = np.quantile(bright, [0, 0.25, 0.5, 0.75, 1.0])
    out["bias_vs_true_brightness"] = []
    for lo, hi in zip(qs[:-1], qs[1:]):
        m = (bright >= lo) & (bright <= hi)
        out["bias_vs_true_brightness"].append({"true_brightness": [float(lo), float(hi)],
                                                **{k: float((K[k][m] - t[m]).mean()) for k in K if k != "true"}})
    out["by_aoi"] = {}
    for a in sorted(set(aoi_of)):
        m = aoi_of == a
        out["by_aoi"][a] = {"n_px": int(m.sum()), "true_brightness": float(t[m].mean()), "true_ndvi": float(ndvi(t[m]).mean()),
                            **{f"{k}_rmse": float(np.sqrt(((K[k][m] - t[m]) ** 2).mean())) for k in K if k != "true"}}
    out["sar_mean_dB"] = {"train": {CLASS_NAMES[c]: v.tolist() for c, v in sar_train.items()},
                          "val_hidden": {CLASS_NAMES[c]: np.concatenate(v).mean(0).tolist() for c, v in sar_val.items() if sum(len(a) for a in v)}}
    return out


def to_markdown(r, name):
    L = [f"# Bare-land diagnosis ({name}): {r['n_bare_hidden_px']} hidden pixels labelled Bare Land by DW, 25% masks"]
    L.append("\n| spectra | B2 | B3 | B4 | B8 | NDVI | brightness | RMSE vs true |\n|---|---|---|---|---|---|---|---|")
    for k, m in r["methods"].items():
        L.append(f"| {k} | " + " | ".join(f"{v:.3f}" for v in m["mean"]) + f" | {m['ndvi']:.3f} | {m['brightness']:.3f} | {m['rmse']:.4f} |")
    L.append("\n| nearest train centroid (LDA) | " + " | ".join(CLASS_NAMES) + " |\n|---|" + "---|" * 5)
    for k, m in r["methods"].items():
        L.append(f"| {k} | " + " | ".join(f"{m['nearest_centroid'][c]:.2f}" for c in CLASS_NAMES) + " |")
    L.append("\n| drift (fill - true) towards class, fraction of Bare->class centroid distance | "
             + " | ".join(c for c in CLASS_NAMES if c != "Bare Land") + " |\n|---|" + "---|" * 4)
    for k, m in r["methods"].items():
        if "drift_towards" in m:
            L.append(f"| {k} | " + " | ".join(f"{v:+.3f}" for v in m["drift_towards"].values()) + " |")
    L.append("\n| trained classifier on these pixels | " + " | ".join(CLASS_NAMES) + " |\n|---|" + "---|" * 5)
    for k, m in r["classifier_on_bare_px"].items():
        L.append(f"| {k} | " + " | ".join(f"{m[c]:.2f}" for c in CLASS_NAMES) + " |")
    L.append("\n| true brightness quartile | " + " | ".join(k for k in r["methods"] if k != "true") + " (mean bias) |\n|---|" + "---|" * (len(r["methods"]) - 1))
    for b in r["bias_vs_true_brightness"]:
        L.append(f"| {b['true_brightness'][0]:.3f}-{b['true_brightness'][1]:.3f} | "
                 + " | ".join(f"{b[k]:+.4f}" for k in r["methods"] if k != "true") + " |")
    L.append("\n| AOI | bare px | true brightness | true NDVI | " + " | ".join(f"{k} RMSE" for k in r["methods"] if k != "true") + " |\n|---|---|---|---|" + "---|" * (len(r["methods"]) - 1))
    for a, m in r["by_aoi"].items():
        L.append(f"| {a} | {m['n_px']} | {m['true_brightness']:.3f} | {m['true_ndvi']:.3f} | "
                 + " | ".join(f"{m[k + '_rmse']:.4f}" for k in r["methods"] if k != "true") + " |")
    L.append("\n| SAR mean (VV, VH dB) | " + " | ".join(CLASS_NAMES) + " |\n|---|" + "---|" * 5)
    for where, d in r["sar_mean_dB"].items():
        L.append(f"| {where} | " + " | ".join(f"{d[c][0]:.1f}, {d[c][1]:.1f}" if c in d else "-" for c in CLASS_NAMES) + " |")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--fusion", nargs="+", required=True)
    ap.add_argument("--clf", default=os.path.join(PROJECT_ROOT, "semantics", "weights", "classifier_dw.pt"))
    ap.add_argument("--split", default="val", choices=["val", "select"])
    ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args()
    if a.threads:
        import torch

        torch.set_num_threads(a.threads)
    r = run(a.fusion, a.clf, a.split, os.path.join(PROJECT_ROOT, "data"))
    base = os.path.join(PROJECT_ROOT, "logs", f"bare_land_{a.name}_{a.split}")
    with open(base + ".json", "w") as f:
        json.dump(r, f, indent=1)
    md = to_markdown(r, a.name)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(md + "\n")
    print(md)


if __name__ == "__main__":
    main()
