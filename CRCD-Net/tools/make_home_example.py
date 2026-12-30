"""Pictures for the web app's Home page: one real cloudy scene with its fills, and one real change on the same site.

    python -I tools/make_home_example.py --api http://127.0.0.1:5000

The scene is picked by rule, not by looks. Over the 24 real cloudy/clear pairs of the validation sites (claims R1),
each pair's PSNR gain over the Gaussian fill is averaged over the three seeds of the study's fill (the Stage A
winner), and the pairs are ranked. 24 is even, so two pairs share the middle; of those two, the one whose clear image
agrees best with the cloudy one on the pixels no cloud covered is used, because its clear image is the fairer
reference. Nothing from the test split is read.

The multi-date fill (fusion/multidate.py, made after the study) is shown on the scene that rule picks, not on one of its
own; `rank_dates` says where the scene stands among the 24 by that fill's gain (logs/multidate/real_T5_val.json).

The change is picked by rule too: the first hotspot of the Provenance page's list, with the page's own settings, on the
site of that scene. It is cropped out of every date with SIDE pixels a side, and every hotspot that lies wholly inside
the crop is outlined.

The pictures come from the running web API (the same renders the Explorer and Provenance show), are saved as WebP under
web/src/assets/home/ at their native size, and carry their origin in the file's own metadata (EXIF ImageDescription).
example.json and change.json beside them hold the numbers printed with the pictures and how they were picked.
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
DATES_LOG = os.path.join("logs", "multidate", "real_T5_val.json")
BAR = "balanced"  # the Provenance page's default setting
SIDE = 72  # pixels of 10 m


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


def rank_dates(aoi: str, date: str, root: str = ROOT) -> int:
    """Where a scene stands among the real pairs by the multi-date fill's gain over the Gaussian fill (1 = largest)."""
    with open(os.path.join(root, DATES_LOG), encoding="utf-8") as f:
        d = json.load(f)
    if d["split"] != "val":
        raise SystemExit(f"{DATES_LOG} is not a validation file")
    gain = {(r["aoi"], r["date"]): r["model"]["psnr"] - r["gaussian_fill"]["psnr"] for r in d["rows"] if r["fill"] == "regression"}
    return 1 + sum(g > gain[(aoi, date)] for g in gain.values())


def crop_around(box, shape, side: int = SIDE) -> tuple[int, int]:
    """(top, left) of the square of `side` pixels around a hotspot's box (first and last row and column), kept on the image."""
    r0, c0, r1, c1 = box
    fit = lambda a, b, n: max(0, min(n - side, round((a + b + 1) / 2 - side / 2)))  # noqa: E731
    return fit(r0, r1, shape[0]), fit(c0, c1, shape[1])


def outline(mask) -> str:
    """The border of the True pixels as an SVG path in pixels: closed loops along the pixel edges, holes included."""
    h, w = len(mask), len(mask[0])
    on = lambda r, c: 0 <= r < h and 0 <= c < w and bool(mask[r][c])  # noqa: E731
    ways: dict = {}  # corner (x, y) -> the corners its edges lead to, with the ground always on the right
    for r in range(h):
        for c in range(w):
            if on(r, c):
                for inside, a, b in ((on(r - 1, c), (c, r), (c + 1, r)), (on(r, c + 1), (c + 1, r), (c + 1, r + 1)),
                                     (on(r + 1, c), (c + 1, r + 1), (c, r + 1)), (on(r, c - 1), (c, r + 1), (c, r))):
                    if not inside:
                        ways.setdefault(a, []).append(b)
    loops = []
    while ways:
        start = at = min(ways, key=lambda p: (p[1], p[0]))
        path = [start]
        while True:
            to = ways[at].pop()
            if not ways[at]:
                del ways[at]
            if to == start:
                break
            path.append(to)
            at = to
        turns = [p for i, p in enumerate(path) if (path[i - 1][0] == p[0]) != (p[0] == path[(i + 1) % len(path)][0])]
        loops.append("M" + "L".join(f"{x} {y}" for x, y in turns) + "Z")
    return "".join(loops)


def change_example(api: str, aoi: str) -> dict:
    """Cut the first hotspot of a site out of every date; what change.json holds. The picture files are written here."""
    import numpy as np
    from PIL import Image
    from skimage import measure

    site = next(a for a in json.loads(get(api, "/api/web/aois"))["aois"] if a["aoi"] == aoi)
    if site["split"] != "val":
        raise SystemExit(f"{aoi} is not a validation site")
    r = json.loads(get(api, f"/api/web/provenance?aoi={aoi}&dates={','.join(site['dates'])}"))
    bar, shape = r["bars"][BAR], r["shape"]
    top, left = crop_around(bar["hotspots"][0]["bounding_box"], shape)
    inside = lambda b: top <= b[0] and left <= b[1] and b[2] < top + SIDE and b[3] < left + SIDE  # noqa: E731
    shown = np.asarray(Image.open(io.BytesIO(get(api, bar["maps"]["likelihood"]))).convert("RGBA"))[..., 3] > 0
    label = measure.label(shown, connectivity=2)
    boxes = {tuple(int(v) for v in (*p.bbox[:2], p.bbox[2] - 1, p.bbox[3] - 1)): p for p in measure.regionprops(label)}
    dates, spots = r["settings"]["dates"], []
    for h in bar["hotspots"]:
        if not inside(h["bounding_box"]):
            continue
        p = boxes[tuple(h["bounding_box"])]
        if int(p.area) != h["area_pixels"]:
            raise SystemExit(f"hotspot {h['rank']}: the map shows {int(p.area)} pixels, the list {h['area_pixels']}")
        spots.append({"rank": h["rank"], "step": dates.index(h["first_seen"]), "from": h["previous_class"], "to": h["current_class"],
                      "likelihood": h["likelihood"], "hectares": h["area_hectares"], "dw_changed": h["dw"]["changed"], "dw_sure": h["dw"]["sure"],
                      "classes": [t["class"] for t in h["trajectory"]], "path": outline((label == p.label)[top : top + SIDE, left : left + SIDE])})
    for f in r["frames"]:
        im = Image.open(io.BytesIO(get(api, f["images"]["optical"]))).convert("RGB").crop((left, top, left + SIDE, top + SIDE))
        exif = Image.Exif()
        exif[0x010E] = (f"CRCD-Net web app, Home example of a change: {aoi}, {f['date']}, rows {top} to {top + SIDE - 1}, columns {left} to "
                        f"{left + SIDE - 1}. Rendered by the web API from Copernicus Sentinel-2 data. Made by tools/make_home_example.py.")
        im.save(os.path.join(OUT, f"change_{f['date']}.webp"), "WEBP", quality=92, method=6, exif=exif.tobytes())
    s, w, n, e = site["bounds"]
    at = lambda a, b, k, size: round(a + (b - a) * k / size, 6)  # noqa: E731
    return {"aoi": aoi, "dates": dates, "bar": BAR, "at_least": bar["from"], "classifier": r["classifier"], "runs": r["runs"], "listed": bar["hotspots_total"],
            "side": SIDE, "top": top, "left": left,
            "bounds": [at(n, s, top + SIDE, shape[0]), at(w, e, left, shape[1]), at(n, s, top, shape[0]), at(w, e, left + SIDE, shape[1])], "spots": spots}


def get(api: str, path: str, body: dict | None = None) -> bytes:
    req = urllib.request.Request(api + path, headers={"Content-Type": "application/json"}, data=json.dumps(body).encode() if body else None)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--api", default="http://127.0.0.1:5000", help="the running web API")
    ap.add_argument("--only", choices=["fill", "change"], help="make one of the two (default: both)")
    a = ap.parse_args()
    p = pick(load_pairs())
    print(f"picked {p['aoi']} {p['t']}: rank {p['rank']} of {p['n']}, mean gain {p['gain']:+.2f} dB")
    os.makedirs(OUT, exist_ok=True)
    if a.only != "fill":
        save("change.json", change_example(a.api, p["aoi"]))
    if a.only != "change":
        save("example.json", fill_example(a.api, p))


def save(name: str, info: dict) -> None:
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=2)
        f.write("\n")
    print(json.dumps(info, indent=2))


def fill_example(api: str, p: dict) -> dict:
    """The cloudy scene, its radar, the two fills and the clear day; what example.json holds. The files are written here."""
    from PIL import Image

    m = json.loads(get(api, "/api/web/realcompare", {"aoi": p["aoi"], "t": p["t"], "methods": ["baseline", "fusion", "multidate"], "fusion_ckpt": CKPT}))
    by = {x["method"]: x for x in m["methods"]}
    layer = f"/api/web/realclouds/{p['aoi']}/{p['t']}/"
    pics = {"cloudy": layer + "cloudy.png", "radar": layer + "radar.png", "fill": by["fusion"]["images"]["filled"],
            "dates": by["multidate"]["images"]["filled"], "clear": layer + "clear.png"}
    for name, url in pics.items():
        im = Image.open(io.BytesIO(get(api, url))).convert("RGB")
        exif = Image.Exif()
        how = {"fill": f" Fill by {CKPT}.", "dates": f" Fill by fusion/multidate.py from {', '.join(by['multidate']['refs'])}."}.get(name, "")
        exif[0x010E] = (f"CRCD-Net web app, Home example '{name}': {p['aoi']}, cloudy {p['t']}, clear {m['real']['t_ref']}. "
                        f"Rendered by the web API from Copernicus Sentinel-1/2 data ({url.split('?')[0]}).{how} "
                        "Made by tools/make_home_example.py.")
        im.save(os.path.join(OUT, f"{name}.webp"), "WEBP", quality=88, method=6, exif=exif.tobytes())
    return {
        "aoi": p["aoi"], "t": p["t"], "t_ref": m["real"]["t_ref"], "gap_days": m["real"]["gap_days"], "bounds": m["scene"]["bounds"],
        "width": m["scene"]["width"], "height": m["scene"]["height"], "hidden": round(m["scene"]["hidden_fraction"], 4),
        "psnr_model": round(by["fusion"]["scores"]["psnr_hidden"], 2), "psnr_blur": round(by["baseline"]["scores"]["psnr_hidden"], 2),
        "psnr_dates": round(by["multidate"]["scores"]["psnr_hidden"], 2), "refs": sorted(by["multidate"]["refs"]),
        "rank_dates": rank_dates(p["aoi"], p["t"]), "ckpt": CKPT, "pairs": p["n"], "rank": p["rank"], "middle_ranks": p["middle_ranks"], "gain_mean_3_seeds": round(p["gain"], 2),
    }


if __name__ == "__main__":
    sys.exit(main())
