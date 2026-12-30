"""The two diagrams of the documents: how the study works, and what its fill network looks like.

    python -I tools/make_diagrams.py --api http://127.0.0.1:5000

docs/workflow.png      a scene with a gap, four ways to handle it, a land-cover map from each, the check. The first way,
                       the fill from other clear dates, was added after the study (docs/experiments.md, section T)
docs/architecture.png  the study's fill network (fusion/flex_model.py, the Stage A winner)

The pictures in both are real. They come from the running web API, for one validation scene picked by rule, not by
looks: the 24 validation scenes are ranked by the fill's PSNR gain over the Gaussian fill at 25% cloud (mean of the
three training seeds); 24 is even, so two scenes share the middle, and of those two the one with the more even mix of
classes under the cloud is used, because its maps show more. Every size written in the network diagram is read from the
checkpoint. Nothing from the test split is read.
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "r2_d5_w64_early__l1_ssim__refine"
CKPT = f"fusion/weights/stageA/{RUN}_s0.pt"
CLASSIFIER = "semantics/weights/exp/c01_p2_saropt_s0.pt"
SEEDS = (0, 1, 2)
LEVEL = "headline_25"

INK, INK2, LINE, MODEL, DATES = "#171815", "#55574f", "#8d8f86", "#1d5cae", "#b23a78"
BLOCK, BLOCK2 = "#e7e8e4", "#d3d5cd"


# ---------------------------------------------------------------- facts
def load_gains(root: str = ROOT) -> list:
    """[{aoi, date, gain, mix}] of the validation scenes: mean gain over the seeds, evenness of the hidden classes."""
    out: dict = {}
    for s in SEEDS:
        with open(os.path.join(root, "logs", f"eval_{RUN}_s{s}_val.json"), encoding="utf-8") as f:
            d = json.load(f)
        if d["split"] != "val":
            raise SystemExit(f"eval_{RUN}_s{s}_val.json is not a validation file")
        for x in d["scenes"]:
            if x["level"] == LEVEL:
                r = out.setdefault((x["aoi"], x["date"]), {"gains": [], "shares": x["class_frac_hidden"]})
                r["gains"].append(x["model"]["psnr"] - x["gaussian_fill"]["psnr"])
    return [{"aoi": k[0], "date": k[1], "gain": sum(r["gains"]) / len(r["gains"]),
             "mix": -sum(p * math.log(p) for p in r["shares"] if p > 0)} for k, r in out.items()]


def pick(rows: list) -> dict:
    """The middle scene by gain; of two middle ones, the one with the more even mix of classes under the cloud."""
    rows = sorted(rows, key=lambda r: (r["gain"], r["aoi"], r["date"]))
    n = len(rows)
    return {**max(rows[(n - 1) // 2 : n // 2 + 1], key=lambda r: r["mix"]), "n": n}


def network_facts(path: str) -> dict:
    """Sizes of the fill network, from the checkpoint itself."""
    import torch

    from fusion.flex_model import FlexFusionNet, count_params

    c = torch.load(path, map_location="cpu", weights_only=False)["config"]
    net = FlexFusionNet(depth=c["depth"], base=c["base"], fusion=c["fusion"], sar_branch=c["sar_branch"], head=c["head"])
    if c["fusion"] != "early" or net.refine is None:
        raise SystemExit("the diagram draws an early-fusion network with a refinement head")
    return {"widths": net.widths, "in_ch": net.stem.body[0].in_channels, "steps": net.refine.steps, "params": count_params(net),
            "dilations": [b.body[0].dilation[0] for b in net.bott]}


def training_sites(root: str = ROOT) -> int:
    with open(os.path.join(root, "evaluation", "splits.json"), encoding="utf-8") as f:
        train = json.load(f)["train"]
    with open(os.path.join(root, "evaluation", "fusion_selection.json"), encoding="utf-8") as f:
        held = json.load(f)
    return len(set(train) - set(held.get("selection_aois") or held.get("aois") or held["selection"]))


# ---------------------------------------------------------------- pictures
def fetch(api: str, aoi: str, date: str) -> dict:
    """The scene and what became of it, as RGB arrays on white, from the web API."""
    import numpy as np
    from PIL import Image

    def get(path: str, body: dict | None = None) -> bytes:
        req = urllib.request.Request(api + path, headers={"Content-Type": "application/json"}, data=json.dumps(body).encode() if body else None)
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.read()

    m = json.loads(get("/api/web/compare", {"aoi": aoi, "date": date, "cloud": 0.25, "seed": 0, "methods": ["multidate", "fusion", "baseline", "cloud_aware"],
                                            "fusion_ckpt": CKPT, "classifier_ckpt": CLASSIFIER}))
    by = {x["method"]: x["images"] for x in m["methods"]}
    urls = {"radar": f"/api/web/layer/{aoi}/{date}/s1_false.png", "cloudy": m["reference"]["input_cloudy"], "clear": m["reference"]["true_optical"],
            "labels": m["reference"]["labels"], "mask": m["reference"]["cloud_mask"], "fusion": by["fusion"]["filled"], "gauss": by["baseline"]["filled"],
            "map_fusion": by["fusion"]["landcover"], "map_gauss": by["baseline"]["landcover"], "map_none": by["cloud_aware"]["landcover"],
            "dates": by["multidate"]["filled"], "map_dates": by["multidate"]["landcover"]}
    refs = next(x["refs"] for x in m["methods"] if x["method"] == "multidate")
    urls.update({f"other {d}": f"/api/web/layer/{aoi}/{d}/s2_rgb.png" for d in refs})
    out = {}
    for k, u in urls.items():
        im = Image.open(io.BytesIO(get(u))).convert("RGBA")
        if k == "mask":  # its alpha is the cloud: visible ground white, hidden ground black
            out[k] = np.repeat((255 - np.asarray(im)[..., 3:4]), 3, axis=2)
            continue
        paper = Image.new("RGBA", im.size, "white")
        paper.alpha_composite(im)
        out[k] = np.asarray(paper.convert("RGB"))
    out["others"] = [out.pop(f"other {d}") for d in refs]  # nearest first
    out["classes"] = [(c["name"], c["color"]) for c in json.loads(get("/api/web/meta"))["classes"]]
    return out


class Sheet:
    """A drawing sheet measured in units of 1/100 inch, y downwards."""

    def __init__(self, w: int, h: int):
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib import font_manager

        have = {f.name for f in font_manager.fontManager.ttflist}
        self.font = next((f for f in ("Segoe UI", "Arial") if f in have), "DejaVu Sans")
        self.w, self.h = w, h
        self.fig = plt.figure(figsize=(w / 100, h / 100), facecolor="white")
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.axis("off")
        self._limits()

    def _limits(self):
        self.ax.set_xlim(0, self.w)
        self.ax.set_ylim(self.h, 0)

    def text(self, x, y, s, size=13, bold=False, color=INK, ha="left", va="baseline"):
        self.ax.text(x, y, s, fontsize=size * 0.72, fontweight="bold" if bold else "normal", color=color, ha=ha, va=va, family=self.font, linespacing=1.32, zorder=5)

    def lines(self, x, y, s, size=11.5, color=INK2, step=16):
        """Lines of a note, the first with its baseline at y."""
        for i, t in enumerate(s.split("\n")):
            self.text(x, y + i * step, t, size, color=color)

    def picture(self, im, x, y, w, crisp=False, z=2):
        h = w * im.shape[0] / im.shape[1]
        self.ax.imshow(im, extent=(x, x + w, y + h, y), interpolation="nearest" if crisp else "lanczos", aspect="auto", zorder=z)
        self._limits()
        self.box(x, y, w, h, fill="none", edge=INK, lw=0.7, z=z + 0.05)
        return h

    def box(self, x, y, w, h, fill=BLOCK, edge="none", lw=0.0, z=2):
        from matplotlib.patches import Rectangle

        self.ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge, linewidth=lw, zorder=z))

    def line(self, pts, color=INK, head=True, lw=1.1, z=1):
        """A line through the points, with an arrow head at its end."""
        from matplotlib.patches import Polygon

        pts = [tuple(map(float, p)) for p in pts]
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        d = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        if head:
            bx, by = x1 - 8 * ux, y1 - 8 * uy
            self.ax.add_patch(Polygon([(x1, y1), (bx - 3.6 * uy, by + 3.6 * ux), (bx + 3.6 * uy, by - 3.6 * ux)], closed=True, facecolor=color, edgecolor="none", zorder=4))
            pts[-1] = (bx, by)
        self.ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, linewidth=lw, solid_capstyle="butt", solid_joinstyle="miter", zorder=z)

    def save(self, path: str, about: str):
        import matplotlib.pyplot as plt

        self.fig.savefig(path, dpi=170, facecolor="white", metadata={"Description": about, "Software": "tools/make_diagrams.py"})
        plt.close(self.fig)


# ---------------------------------------------------------------- the diagrams
def workflow(p: dict, path: str, about: str) -> None:
    s = Sheet(1000, 890)
    A, B, C, D, W = 24, 326, 598, 836, 140
    H = W * p["cloudy"].shape[0] / p["cloudy"].shape[1]
    rows = [62 + i * (H + 60) for i in range(4)]
    mid = [y + H / 2 for y in rows]
    for x, t in ((A, "1  A scene with a gap"), (B, "2  Four ways to handle it"), (C, "3  A land-cover map"), (D, "4  The check")):
        s.text(x, 38, t, 16, bold=True)

    def print_at(im, x, row, title="", note="", color=INK, crisp=False):
        s.picture(im, x, rows[row], W, crisp)
        s.text(x, rows[row] + H + 18, title, 13, bold=True, color=color)
        s.lines(x, rows[row] + H + 34, note)

    # the other dates as a small stack, the nearest one in front
    step, back = 11, p["others"][:3][::-1]
    w = W - step * (len(back) - 1)
    for i, im in enumerate(back):
        s.picture(im, A + step * (len(back) - 1 - i), rows[0] + step * i, w, z=2 + 0.1 * i)
    s.text(A, rows[0] + H + 18, "The same place, other dates", 13, bold=True)
    s.lines(A, rows[0] + H + 34, f"{len(p['others'])} clear Sentinel-2 images")
    print_at(p["radar"], A, 1, "Sentinel-1 radar", "sees through cloud")
    print_at(p["cloudy"], A, 2, "Sentinel-2 image", "a quarter hidden by a drawn cloud")
    print_at(p["dates"], B, 0, "Multi-date fill", "other dates and radar, fitted to\nthe visible ground. Added after the study.", DATES)
    print_at(p["fusion"], B, 1, "Fusion fill", "our network: radar and visible ground", MODEL)
    print_at(p["gauss"], B, 2, "Gaussian fill", "nearby pixels spread in, no radar")
    print_at(p["cloudy"], B, 3, "No fill", "the classifier is told where the gap is")
    for i, k in enumerate(("map_dates", "map_fusion", "map_gauss", "map_none")):
        print_at(p[k], C, i, crisp=True)
    print_at(p["clear"], D, 0, "Without the cloud", "How close is the fill?\n(PSNR)")
    print_at(p["labels"], D, 1, "Dynamic World's map", "How well do the maps\nagree? (mIoU)\nNot ground truth.", crisp=True)

    # today's image goes to all four, the radar image to the two upper ones, the other dates to the first
    bus, bus2 = A + W + 96, A + W + 48
    s.line([(A + W, mid[2]), (B - 4, mid[2])])
    s.line([(bus, mid[2]), (bus, mid[0] + 34), (B - 4, mid[0] + 34)])
    s.line([(bus, mid[1] + 22), (B - 4, mid[1] + 22)])
    s.line([(bus, mid[2]), (bus, mid[3]), (B - 4, mid[3])])
    s.line([(A + W, mid[0] - 34), (B - 4, mid[0] - 34)], DATES)
    s.line([(A + W, mid[1] - 40), (bus2, mid[1] - 40), (bus2, mid[0]), (B - 4, mid[0])], DATES)
    s.box(bus - 5, mid[1] - 26, 10, 8, fill="white", z=1.5)  # the radar line passes over today's, it does not join it
    s.line([(A + W, mid[1] - 22), (B - 4, mid[1] - 22)], MODEL, z=1.6)
    for y in mid:
        s.line([(B + W, y), (C - 4, y)])
        s.text((B + W + C - 4) / 2, y - 9, "classifier", 12, ha="center")
    s.text((B + W + C - 4) / 2, mid[2] + 20, "the same one,\nit also reads\nthe radar", 11.5, color=INK2, ha="center", va="top")
    # the maps to Dynamic World's
    bus = C + W + 44
    s.line([(C + W, mid[1]), (D - 4, mid[1])])
    for i in (0, 2, 3):
        s.line([(C + W, mid[i]), (bus, mid[i]), (bus, mid[1])], head=False)

    for i, (name, color) in enumerate(p["classes"]):
        y = rows[2] + 40 + i * 21
        s.box(D, y - 10, 13, 13, fill=color)
        s.text(D + 21, y, name, 12.5)
    s.text(A, rows[3] + 26, "Scores count the hidden pixels only.", 12.5)
    s.text(A, rows[3] + 52, "Change between two dates comes\nfrom comparing their maps.", 12.5, va="top")
    s.save(path, about)


def architecture(p: dict, f: dict, path: str, about: str) -> None:
    s = Sheet(1000, 590)
    w = f["widths"]
    # what goes in
    s.text(24, 38, "What goes in", 16, bold=True)
    pic, step = 96, 122
    visible = p["cloudy"].copy()
    visible[p["mask"][..., 0] == 0] = 0
    inputs = ((p["radar"], "Radar", "VV and VH", 2), (visible, "Visible ground", "blue, green, red,\nnear infrared", 4),
              (p["mask"], "Where it is visible", "1 or 0", 1), (p["gauss"], "Gaussian fill", "the same four bands", 4))
    if sum(i[3] for i in inputs) != f["in_ch"]:
        raise SystemExit(f"the checkpoint takes {f['in_ch']} channels, the diagram shows {sum(i[3] for i in inputs)}")
    ys = [58 + i * step for i in range(4)]
    h = pic * p["cloudy"].shape[0] / p["cloudy"].shape[1]
    for (im, title, note, ch), y in zip(inputs, ys):
        s.picture(im, 24, y, pic)
        s.text(130, y + 15, title, 13, bold=True)
        s.lines(130, y + 33, f"{note}\n{ch} channel{'s' if ch > 1 else ''}")
    # the U-Net
    L, IN, OUT, R = 322, 432, 580, 690
    top, gap, tall = 76, 66, 34
    level = [top + i * gap for i in range(len(w))]
    bus = 284
    s.line([(bus, level[0] + tall / 2 - 0.5), (bus, ys[3] + h / 2)], head=False)
    for y in ys:
        s.line([(262, y + h / 2), (bus, y + h / 2)], head=False)
    s.line([(bus, level[0] + tall / 2), (L - 4, level[0] + tall / 2)])
    s.text(L, 38, "One U-Net for all of it", 16, bold=True)
    s.text(L, 60, f"{f['in_ch']} channels together", 11.5, color=INK2)
    for i, c in enumerate(w[:-1]):
        y, cut = level[i], i * 22
        s.box(L + cut, y, IN - L - cut, tall)
        s.box(OUT, y, R - OUT - cut, tall)
        s.text((L + cut + IN) / 2, y + tall / 2 + 5, str(c), 13.5, bold=True, ha="center")
        s.text((OUT + R - cut) / 2, y + tall / 2 + 5, str(c), 13.5, bold=True, ha="center")
        s.line([(IN + 3, y + tall / 2), (OUT - 4, y + tall / 2)], LINE)
        s.text((IN + OUT) / 2, y + tall / 2 - 7, "full size" if i == 0 else f"1/{2 ** i}", 11.5, color=INK2, ha="center")
        if i < len(w) - 2:
            s.line([(IN - 16, y + tall), (IN - 16, level[i + 1] - 3)])
            s.line([(OUT + 16, level[i + 1]), (OUT + 16, y + tall + 3)])
    y = level[-1]
    s.box(IN - 34, y, OUT - IN + 68, tall + 16, fill=BLOCK2)
    s.text((IN + OUT) / 2, y + 20, str(w[-1]), 13.5, bold=True, ha="center")
    s.text((IN + OUT) / 2, y + 38, f"1/{2 ** (len(w) - 1)}, dilated by {' and '.join(map(str, f['dilations']))}", 11.5, color=INK2, ha="center")
    s.line([(IN - 16, level[-2] + tall), (IN - 16, y - 3)])
    s.line([(OUT + 16, y), (OUT + 16, level[-2] + tall + 3)])
    s.lines(L, y + 88, "Numbers are channels, fractions are picture sizes.\nGrey arrows carry fine detail across.")
    # what comes out
    X, XW = 742, 234
    s.text(X, 38, "What comes out", 16, bold=True)
    s.line([(R, level[0] + tall / 2), (X - 4, level[0] + tall / 2)])
    boxes = ((level[0], 78, "A correction", "added to the Gaussian fill, so an\nuntrained network returns that fill"),
             (level[0] + 112, 78, f"{'Two' if f['steps'] == 2 else f['steps']} refinement passes", "a small network sees the fill, the inputs\nand the features, and corrects the fill"))
    for y, bh, title, note in boxes:
        s.box(X, y, XW, bh)
        s.text(X + 14, y + 23, title, 13, bold=True)
        s.lines(X + 14, y + 43, note)
    s.line([(X + 40, level[0] + 78), (X + 40, level[0] + 109)])
    y = level[0] + 224
    s.line([(X + 40, level[0] + 190), (X + 40, y - 3)])
    ph = s.picture(p["fusion"], X, y, 168)
    s.text(X, y + ph + 18, "The filled image", 13, bold=True, color=MODEL)
    s.text(X, y + ph + 34, "Only the hidden pixels are replaced.", 11.5, color=INK2)
    s.text(24, 572, f"{f['params'] / 1e6:.1f} million weights, trained on clear scenes of {f['sites']} sites with clouds drawn over them.", 12.5)
    s.save(path, about)


def main() -> None:
    sys.path.insert(0, ROOT)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--api", default="http://127.0.0.1:5000", help="the running web API")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs"))
    a = ap.parse_args()
    p = pick(load_gains())
    print(f"picked {p['aoi']} {p['date']}: gain {p['gain']:+.2f} dB, in the middle of {p['n']}")
    ims = fetch(a.api, p["aoi"], p["date"])
    facts = {**network_facts(os.path.join(ROOT, CKPT)), "sites": training_sites()}
    print(facts)
    about = f"{p['aoi']} {p['date']} (validation site), 25% drawn cloud; contains modified Copernicus Sentinel data and Dynamic World labels"
    workflow(ims, os.path.join(a.out, "workflow.png"), about)
    architecture(ims, facts, os.path.join(a.out, "architecture.png"), f"{CKPT}; pictures: {about}")


if __name__ == "__main__":
    sys.exit(main())
