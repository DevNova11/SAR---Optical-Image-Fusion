"""A network that corrects the multi-date regression fill (fusion/multidate.py).

The regression knows one scene at a time. This U-Net has seen many: it learns what a change in the radar image between two
dates usually means for the optical one, field by field. It starts from the regression fill (its last layer is zero at the
start, so an untrained network returns exactly that fill) and adds a correction in reflectance.

Post hoc (December 2026), like the regression: not part of the pre-registered study, never scored on its test sites.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from fusion import multidate as MD
from fusion.flex_model import Body, Decoder, bottleneck
from fusion.unet_model import DoubleConv

S2_SCALE = 0.5  # reflectance -> [0, 1], as in fusion/train_fusion.py
CHANNELS = ("visible optical (4), visible mask, regression fill (4), nearest other date (4), mean of the other dates (4), "
            "their spread (4), radar today (2), radar on the nearest date (2), mean radar of the other dates (2), "
            "covered by another date")
IN_CH = 4 + 1 + 4 + 4 + 4 + 4 + 2 + 2 + 2 + 1


class MultiDateNet(nn.Module):
    def __init__(self, base: int = 32, depth: int = 4, in_ch: int = IN_CH, norm: Optional[Dict[str, List[float]]] = None):
        super().__init__()
        widths = [base * 2**i for i in range(depth)]
        self.depth = depth
        self.stem = DoubleConv(in_ch, widths[0])
        self.body = Body(widths)
        self.bott = bottleneck(widths[-1])
        self.dec = Decoder(widths)
        self.head = nn.Conv2d(widths[0], 4, 1)
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)
        std = torch.tensor(norm["s2_std"] if norm else [0.1] * 4, dtype=torch.float32)
        self.register_buffer("step", (std / S2_SCALE).view(1, 4, 1, 1))

    def forward(self, x: torch.Tensor, prior01: torch.Tensor) -> torch.Tensor:
        """x (B, IN_CH, H, W), prior01 (B, 4, H, W) = regression fill / S2_SCALE -> the corrected fill on the same scale."""
        h, w = x.shape[-2:]
        m = 2 ** (self.depth - 1)
        pad = (0, -w % m, 0, -h % m)
        if any(pad):
            x = F.pad(x, pad, mode="replicate")
        skips = self.body(self.stem(x))
        d = self.head(self.dec(self.bott(skips[-1]), skips))[..., :h, :w]
        return prior01 + d * self.step


def net_input(s1: np.ndarray, s2: np.ndarray, valid: np.ndarray, visible: np.ndarray, prior: np.ndarray,
              refs: List[Dict[str, np.ndarray]], ref_s1: List[np.ndarray], norm: Dict[str, List[float]]) -> np.ndarray:
    """(H, W, IN_CH) float32, in the order of CHANNELS. `refs` are multidate.date_layers of the other dates (nearest
    first), `ref_s1` their raw radar images. A date's pixels without data count for neither the mean nor the spread."""
    m1, d1 = np.float32(norm["s1_mean"]), np.float32(norm["s1_std"])
    m2, d2 = np.float32(norm["s2_mean"]), np.float32(norm["s2_std"])
    opt = np.stack([(r["s2"] - m2) / d2 for r in refs])
    sar = np.stack([(np.where(r["valid"][..., None], a, m1) - m1) / d1 for r, a in zip(refs, ref_s1)])
    ok = np.stack([r["valid"] for r in refs])[..., None].astype(np.float32)
    n = np.maximum(ok.sum(0), 1)
    mean = (opt * ok).sum(0) / n
    spread = np.sqrt((((opt - mean) ** 2) * ok).sum(0) / n)
    vis = visible[..., None].astype(np.float32)
    now1 = np.where(valid[..., None], (s1 - m1) / d1, 0)
    return np.concatenate([(np.where(visible[..., None], s2, m2) - m2) / d2, vis, (prior - m2) / d2, opt[0] * ok[0], mean,
                           spread, now1, sar[0] * ok[0], (sar * ok).sum(0) / n, (ok.sum(0) > 0)], -1).astype(np.float32)


def net_fill(model: MultiDateNet, norm: Dict[str, List[float]], s1, s2, valid, visible, prior, refs, ref_s1,
             flips: bool = False) -> np.ndarray:
    """The corrected fill of a whole scene, (H, W, 4) reflectance. `flips` averages the four mirror images."""
    x = torch.from_numpy(net_input(s1, s2, valid, visible, prior, refs, ref_s1, norm).transpose(2, 0, 1))[None]
    p = torch.from_numpy((np.asarray(prior, np.float32) / S2_SCALE).transpose(2, 0, 1))[None]
    out = 0
    views = [(), (3,), (2,), (2, 3)] if flips else [()]
    with torch.no_grad():
        for dims in views:
            y = model(torch.flip(x, dims), torch.flip(p, dims)) if dims else model(x, p)
            out = out + (torch.flip(y, dims) if dims else y)
    return np.clip((out / len(views))[0].numpy().transpose(1, 2, 0) * S2_SCALE, 0, None)


def load_net(path: str) -> Tuple[MultiDateNet, dict]:
    ck = torch.load(path, map_location="cpu")
    c = ck["config"]
    model = MultiDateNet(c["base"], c["depth"], c["in_ch"], ck["norm"])
    model.load_state_dict(ck["state_dict"])
    return model.eval(), ck


def fill_scene(scene: MD.Scene, others: List[MD.Scene], hide: np.ndarray, model=None, norm=None, flips: bool = False):
    """Raw arrays in, (fill, regression fill, covered) out: the regression, then the network when there is one."""
    s1, s2, valid = scene
    visible = ~np.asarray(hide, bool) & valid
    refs = [MD.date_layers(*o) for o in others]
    prior, done = MD.regression_fill(s2, visible, MD.date_layers(s1, np.zeros_like(s2), valid), refs)
    if model is None or not refs:
        return prior, prior, done
    return net_fill(model, norm, s1, s2, valid, visible, prior, refs, [o[0] for o in others], flips), prior, done
