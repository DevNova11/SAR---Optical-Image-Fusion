"""Descriptive facts about the 7 test AOIs, asked for by the user on 2026-12-05, after the one Phase 5 run.

For each test AOI, the same quantities evaluation/loro.py's compute_meta gives for train+val:
  - footprint (bbox, centre) from the first S2 GeoTIFF header;
  - Dynamic World merged class mix and labelled pixels over all dates (top merged probability >= 0.5);
  - plus the ignored-pixel share (not stored for train/val).
Then, against every train/val footprint in evaluation/folds/aoi_meta.json:
  - overlap, as the share of the test footprint inside the other footprint;
  - centre-to-centre distance (haversine) to the nearest train AOI and to the nearest val AOI.

No model and no prediction. It reads test GeoTIFF headers and DW labels only, so it refuses to run without
--allow-test. Nothing here feeds back into any model, threshold or claim; the test split was spent in Phase 5.

    python -I tools/phase5_aoi_meta.py --allow-test       # -> results/test_meta.json, table on stdout
"""
import argparse
import json
import math
import os
import sys
from typing import Dict, List, Optional, Sequence

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from evaluation import loro as L  # noqa: E402

C = L.C
OUT = os.path.join(ROOT, "results", "test_meta.json")


def bbox_area(b: Sequence[float]) -> float:
    """Approximate area of a [west, south, east, north] box in km^2 (fine for boxes a few km wide)."""
    w, s, e, n = b
    if e <= w or n <= s:
        return 0.0
    return (e - w) * 111.32 * math.cos(math.radians((s + n) / 2)) * (n - s) * 110.57


def overlap_share(a: Sequence[float], b: Sequence[float]) -> float:
    """Share of box a's area that lies inside box b (0..1)."""
    inter = [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]
    area_a = bbox_area(a)
    return bbox_area(inter) / area_a if area_a > 0 else 0.0


def relations(entry: Dict, meta: Dict[str, Dict], near_km: float = L.BUFFER_KM) -> Dict:
    """Overlaps, AOIs within `near_km` (buffered bbox, as LORO's spatial check) and nearest train / val centres."""
    c = (entry["lat"], entry["lon"])
    dists = {a: L.haversine_km(c, (m["lat"], m["lon"])) for a, m in meta.items()}
    out = {"overlaps": [], "near": []}
    for a in sorted(meta, key=dists.get):
        m = meta[a]
        sh = overlap_share(entry["bbox"], m["bbox"])
        if sh > 0:
            out["overlaps"].append({"aoi": a, "split": m["split"], "share_of_test_footprint": round(sh, 3),
                                    "centre_km": round(dists[a], 2)})
        if L.bbox_near(entry["bbox"], m["bbox"], near_km):
            out["near"].append({"aoi": a, "split": m["split"], "centre_km": round(dists[a], 2)})
    for split in ("train", "val"):
        cand = [a for a in meta if meta[a]["split"] == split]
        if cand:
            a = min(cand, key=dists.get)
            out[f"nearest_{split}"] = {"aoi": a, "centre_km": round(dists[a], 2)}
    return out


def read_test_aois(aois: Sequence[str], data_dir: str) -> Dict[str, Dict]:
    """Header footprint + DW class mix for each AOI, over all dates with both S1 and S2 (as compute_meta)."""
    import rasterio
    from rasterio.warp import transform_bounds

    from fusion.train_fusion import list_scenes
    from semantics.dw_labels import load_dw_labels

    avail = list_scenes(data_dir)
    out = {}
    for aoi in aois:
        dates = avail.get(aoi, [])
        if not dates:
            raise SystemExit(f"no S1+S2 scenes for {aoi} in {data_dir}")
        with rasterio.open(os.path.join(data_dir, f"{aoi}_{dates[0]}_S2.tif")) as src:
            w, so, e, n = transform_bounds(src.crs, "EPSG:4326", *src.bounds)
            shape = (src.height, src.width)
        cnt = np.zeros(C.NUM_CLASSES)
        total = ignored = 0
        no_label_dates = []
        for d in dates:
            lab = load_dw_labels(aoi, d, data_dir)
            if lab is None:
                no_label_dates.append(d)
                continue
            y = lab[0]
            total += y.size
            ignored += int((y == C.IGNORE).sum())
            cnt += np.bincount(y[y != C.IGNORE].ravel(), minlength=C.NUM_CLASSES)[: C.NUM_CLASSES]
        out[aoi] = {"split": "test", "lat": round((so + n) / 2, 4), "lon": round((w + e) / 2, 4),
                    "bbox": [round(w, 4), round(so, 4), round(e, 4), round(n, 4)], "shape_px": list(shape),
                    "dates": dates, "n_dates": len(dates), "no_label_dates": no_label_dates,
                    "class_counts": [int(x) for x in cnt],
                    "class_mix": [round(float(x), 4) for x in cnt / max(cnt.sum(), 1)],
                    "n_labelled_px": int(cnt.sum()), "n_px": int(total),
                    "ignored_frac": round(ignored / total, 4) if total else None}
        nc = L.name_coords(aoi)
        if nc:  # custom_<lat>_<lon> names encode the centre: check the header agrees
            out[aoi]["name_centre_km"] = round(L.haversine_km(nc, (out[aoi]["lat"], out[aoi]["lon"])), 2)
    return out


def pooled(entries: Dict[str, Dict]) -> Dict:
    cnt = np.sum([e["class_counts"] for e in entries.values()], axis=0)
    px = sum(e["n_px"] for e in entries.values())
    lab = int(cnt.sum())
    return {"n_aois": len(entries), "n_scenes": sum(e["n_dates"] for e in entries.values()), "n_labelled_px": lab,
            "class_mix": [round(float(x), 4) for x in cnt / max(lab, 1)],
            "ignored_frac": round(1 - lab / px, 4) if px else None}


def table(rep: Dict) -> str:
    names = C.CLASS_NAMES
    lines = ["| test AOI | dates | labelled px | " + " | ".join(names) + " | ignored | overlaps | nearest train (km) "
             "| nearest val (km) |", "|---" * (7 + len(names)) + "|"]
    for a, e in rep["aois"].items():
        r = e["relations"]
        ov = "; ".join(f"{o['aoi']} ({o['split']}, {o['share_of_test_footprint']:.0%})" for o in r["overlaps"]) or "none"
        lines.append(f"| {a} | {e['n_dates']} | {e['n_labelled_px'] / 1e6:.2f} M | "
                     + " | ".join(f"{x:.2f}" for x in e["class_mix"])
                     + f" | {e['ignored_frac']:.2f} | {ov} | {r['nearest_train']['aoi']} ({r['nearest_train']['centre_km']:.0f})"
                     f" | {r['nearest_val']['aoi']} ({r['nearest_val']['centre_km']:.0f}) |")
    p = rep["pooled"]
    lines.append(f"| **all test** | {p['n_scenes']} | {p['n_labelled_px'] / 1e6:.2f} M | "
                 + " | ".join(f"{x:.2f}" for x in p["class_mix"]) + f" | {p['ignored_frac']:.2f} | | | |")
    return "\n".join(lines)


def run(data_dir: Optional[str] = None, out: str = OUT, meta_path: str = L.META_PATH) -> Dict:
    splits = L.official_splits()
    meta = L.load_json(meta_path)["aois"]
    entries = read_test_aois(splits["test"], data_dir or C.DATA_DIR)
    for e in entries.values():
        e["relations"] = relations(e, meta)
    rep = {"_note": "Test-split descriptive facts, computed once on user request after Phase 5 (2026-12-05). Same "
                    "rules as evaluation/folds/aoi_meta.json: bbox from the first S2 header, DW merged classes "
                    + "/".join(C.CLASS_NAMES) + " over all dates, min_prob 0.5. Overlap = share of the test "
                    "footprint inside the other AOI's bbox; distances are centre-to-centre haversine.",
           "aois": entries, "pooled": pooled(entries)}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    os.replace(tmp, out)
    return rep


def main(argv: Optional[List[str]] = None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--allow-test", action="store_true", help="required: this reads test-split files")
    ap.add_argument("--data-dir", default=None)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    if not a.allow_test:
        raise SystemExit("refusing: this reads test-split GeoTIFF headers and DW labels; pass --allow-test")
    rep = run(a.data_dir, a.out)
    print(table(rep))
    print(f"\nwrote {os.path.relpath(a.out, ROOT)}")


if __name__ == "__main__":
    main()
