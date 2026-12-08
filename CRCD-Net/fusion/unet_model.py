"""Dual-encoder U-Net for mask-and-reconstruct SAR/optical fusion.

Same call signature as CRCDNet, so it drops into the existing evaluation code:

    out = model(x_sar, x_opt)   # (B,2,H,W), (B,9,H,W) -> (B,4,H,W) in [0, 1]

x_opt channel layout (built by fusion.train_fusion.build_example):
    0..3  optical B2,B3,B4,B8, z-scored, hidden/nodata pixels set to 0
    4     validity mask (1 = optical visible)
    5..8  context-fill prior (Gaussian fill of the visible optical), z-scored

Design:
- Separate SAR and optical encoders, `depth` levels each, fused per level by
  concat + 1x1 conv, and passed to the decoder as skip connections.
- A dilated bottleneck widens the receptive field (about 150 px at depth 4,
  versus about 13 px for CRCDNet), because clouds are far larger than 13 px.
- Residual output: the network predicts a correction on top of the context
  prior in logit space. At initialisation it reproduces the no-SAR Gaussian
  fill, so training starts from the strong baseline instead of from scratch.
  The prior is de-normalised inside the model from frozen train-set stats
  stored as buffers (saved with the weights).
- `use_sar=False` builds the same network with no SAR encoder. That is the
  fair optical-only ablation (trained without SAR, not SAR zeroed at test time).
"""
from __future__ import annotations

from typing import Dict, List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F


def _gn(c: int) -> nn.GroupNorm:
    return nn.GroupNorm(min(8, c), c)


class DoubleConv(nn.Module):
    def __init__(self, cin: int, cout: int, dilation: int = 1):
        super().__init__()
        self.body = nn.Sequential(
            nn.Conv2d(cin, cout, 3, padding=dilation, dilation=dilation),
            _gn(cout),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(cout, cout, 3, padding=dilation, dilation=dilation),
            _gn(cout),
            nn.LeakyReLU(0.2, inplace=True),
        )

    def forward(self, x):
        return self.body(x)


class Encoder(nn.Module):
    def __init__(self, cin: int, widths: List[int]):
        super().__init__()
        self.levels = nn.ModuleList()
        c = cin
        for w in widths:
            self.levels.append(DoubleConv(c, w))
            c = w

    def forward(self, x) -> List[torch.Tensor]:
        feats = []
        for i, lvl in enumerate(self.levels):
            if i > 0:
                x = F.max_pool2d(x, 2)
            x = lvl(x)
            feats.append(x)
        return feats


class DualEncoderUNet(nn.Module):
    def __init__(
        self,
        sar_channels: int = 2,
        optical_channels: int = 9,
        output_channels: int = 4,
        base: int = 24,
        depth: int = 4,
        use_sar: bool = True,
        norm: Optional[Dict[str, List[float]]] = None,
        s2_scale: float = 0.5,
        use_optical: bool = True,
    ):
        super().__init__()
        if optical_channels != 9 or output_channels != 4:
            raise ValueError("DualEncoderUNet expects the 9-channel optical input layout and 4 output bands")
        if not (use_sar or use_optical):
            raise ValueError("need at least one of SAR / optical")
        # use_optical=False is the SAR-only ablation: the whole optical input (bands, validity mask, context
        # prior) is zeroed, so the hidden region must be predicted from SAR alone (residual on the train mean).
        self.depth, self.use_sar, self.use_optical, self.s2_scale = depth, use_sar, use_optical, s2_scale
        widths = [base * 2**i for i in range(depth)]
        self.opt_enc = Encoder(optical_channels, widths)
        self.sar_enc = Encoder(sar_channels, widths) if use_sar else None
        k = 2 if use_sar else 1
        self.merge = nn.ModuleList(nn.Conv2d(k * w, w, 1) for w in widths)
        wb = widths[-1]
        self.bottleneck = nn.Sequential(DoubleConv(wb, wb, dilation=2), DoubleConv(wb, wb, dilation=4))
        self.ups = nn.ModuleList()
        self.decs = nn.ModuleList()
        for i in range(depth - 1, 0, -1):
            self.ups.append(nn.Conv2d(widths[i], widths[i - 1], 1))
            self.decs.append(DoubleConv(2 * widths[i - 1], widths[i - 1]))
        self.head = nn.Conv2d(widths[0], output_channels, 1)
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)

        mean = torch.tensor(norm["s2_mean"] if norm else [0.0] * 4, dtype=torch.float32)
        std = torch.tensor(norm["s2_std"] if norm else [1.0] * 4, dtype=torch.float32)
        self.register_buffer("s2_mean", mean.view(1, 4, 1, 1))
        self.register_buffer("s2_std", std.view(1, 4, 1, 1))

    def _prior01(self, x_opt):
        prior_refl = x_opt[:, 5:9] * self.s2_std + self.s2_mean
        return (prior_refl / self.s2_scale).clamp(1e-3, 1 - 1e-3)

    def forward(self, x_sar: torch.Tensor, x_opt: torch.Tensor) -> torch.Tensor:
        if not self.use_optical:
            x_opt = torch.zeros_like(x_opt)
        h, w = x_opt.shape[-2:]
        m = 2 ** (self.depth - 1)
        ph, pw = (-h) % m, (-w) % m
        if ph or pw:
            pad = (0, pw, 0, ph)
            x_opt = F.pad(x_opt, pad, mode="replicate")
            x_sar = F.pad(x_sar, pad, mode="replicate")

        fo = self.opt_enc(x_opt)
        if self.use_sar:
            fs = self.sar_enc(x_sar)
            skips = [mg(torch.cat([a, b], 1)) for mg, a, b in zip(self.merge, fs, fo)]
        else:
            skips = [mg(a) for mg, a in zip(self.merge, fo)]

        x = self.bottleneck(skips[-1])
        for j, (up, dec) in enumerate(zip(self.ups, self.decs)):
            skip = skips[-2 - j]
            x = F.interpolate(up(x), size=skip.shape[-2:], mode="bilinear", align_corners=False)
            x = dec(torch.cat([x, skip], 1))

        out = torch.sigmoid(torch.logit(self._prior01(x_opt)) + self.head(x))
        return out[..., :h, :w]


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
