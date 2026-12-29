"""Pictures for the web app's first screen: one real cloudy scene, its radar, the model's fill and a clear day.

    python -I tools/make_home_example.py --api http://127.0.0.1:5000

The scene is picked by rule, not by looks. Over the 24 real cloudy/clear pairs of the validation sites (claims R1),
each pair's PSNR gain over the Gaussian fill is averaged over the three seeds of the study's fill (the Stage A
winner), and the pairs are ranked. 24 is even, so two pairs share the middle; of those two, the one whose clear image
agrees best with the cloudy one on the pixels no cloud covered is used, because its clear image is the fairer
reference. Nothing from the test split is read.

The pictures come from the running web API (the same renders the Explorer shows), are saved as WebP under
web/src/assets/home/ at their native size, and carry their origin in the file's own metadata (EXIF ImageDescription).
example.json beside them holds the numbers printed under the picture and how the scene was picked.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "web", "src", "assets", "home")
RUN = "r2_d5_w64_early__l1_ssim__refine"
CKPT = f"fusion/weights/stageA/{RUN}_s0.pt"
SEEDS = (0, 1, 2)


def load_pairs(root: str = ROOT) -> dict:
    """{(aoi, date): {seed: scene}} from the saved real-cloud evaluations (validation sites only)."""
    out: dict = {}
    for s in SEEDS:
        p = os.path.join(root, "logs", "real_clouds", f"realcloud_eval_pairs_rc1_{RUN}_s{s}_val.json")
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        if d["split"] != "val":
            raise SystemExit(f"{p} is not a validation file")
        for x in d["scenes"]:
            out.setdefault((x["aoi"], x["date"]), {})[s] = x
    return out


def pick(pairs: dict) -> dict:
    """The middle-ranked pair by mean gain over the seeds; of two middle ones, the better-matched clear image."""
    rows = []
    for (aoi, date), by_seed in pairs.items():
        gains = [by_seed[s]["model"]["psnr"] - by_seed[s]["gaussian_fill"]["psnr"] for s in SEEDS]
        rows.append({"aoi": aoi, "t": date, "gain": sum(gains) / len(gains), "floor": by_seed[0]["visible_floor"]["psnr"]})
    rows.sort(key=lambda r: (r["gain"], r["aoi"], r["t"]))
    n = len(rows)
    for i, r in enumerate(rows):
        r["rank"] = n - i  # 1 = the largest gain
    middle = rows[(n - 1) // 2 : n // 2 + 1]
    best = max(middle, key=lambda r: r["floor"])
    return {**best, "n": n, "middle_ranks": sorted(r["rank"] for r in middle)}


def get(api: str, path: str, body: dict | None = None) -> bytes:
    req = urllib.request.Request(api + path, headers={"Content-Type": "application/json"}, data=json.dumps(body).encode() if body else None)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def main() -> None:
    from PIL import Image

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--api", default="http://127.0.0.1:5000", help="the running web API")
    a = ap.parse_args()
    p = pick(load_pairs())
    print(f"picked {p['aoi']} {p['t']}: rank {p['rank']} of {p['n']}, mean gain {p['gain']:+.2f} dB")
    m = json.loads(get(a.api, "/api/web/realcompare", {"aoi": p["aoi"], "t": p["t"], "methods": ["baseline", "fusion"], "fusion_ckpt": CKPT}))
    by = {x["method"]: x for x in m["methods"]}
    layer = f"/api/web/realclouds/{p['aoi']}/{p['t']}/"
    pics = {"cloudy": layer + "cloudy.png", "radar": layer + "radar.png", "fill": by["fusion"]["images"]["filled"], "clear": layer + "clear.png"}
    os.makedirs(OUT, exist_ok=True)
    for name, url in pics.items():
        im = Image.open(io.BytesIO(get(a.api, url))).convert("RGB")
        exif = Image.Exif()
        exif[0x010E] = (f"CRCD-Net web app, Home example '{name}': {p['aoi']}, cloudy {p['t']}, clear {m['real']['t_ref']}. "
                        f"Rendered by the web API from Copernicus Sentinel-1/2 data ({url.split('?')[0]}); fill by {CKPT}. "
                        "Made by tools/make_home_example.py.")
        im.save(os.path.join(OUT, f"{name}.webp"), "WEBP", quality=88, method=6, exif=exif.tobytes())
    info = {
        "aoi": p["aoi"], "t": p["t"], "t_ref": m["real"]["t_ref"], "gap_days": m["real"]["gap_days"], "bounds": m["scene"]["bounds"],
        "width": m["scene"]["width"], "height": m["scene"]["height"], "hidden": round(m["scene"]["hidden_fraction"], 4),
        "psnr_model": round(by["fusion"]["scores"]["psnr_hidden"], 2), "psnr_blur": round(by["baseline"]["scores"]["psnr_hidden"], 2),
        "ckpt": CKPT, "pairs": p["n"], "rank": p["rank"], "middle_ranks": p["middle_ranks"], "gain_mean_3_seeds": round(p["gain"], 2),
    }
    with open(os.path.join(OUT, "example.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=2)
        f.write("\n")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    sys.exit(main())
