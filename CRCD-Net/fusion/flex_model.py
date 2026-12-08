"""Configurable SAR/optical fusion network for the Stage A architecture search.

    FlexFusionNet(depth, base, fusion, sar_branch, head, ...)(x_sar, x_opt) -> (B, 4, H, W) in [0, 1]

Same inputs/outputs as CRCDNet and DualEncoderUNet (x_opt = 4 masked bands + validity + 4-band Gaussian
context prior, see fusion/train_fusion.build_example), and the same residual-on-prior output: the head is
zero-initialised, so every config starts exactly at the no-SAR Gaussian fill.

fusion (where SAR meets optical):
    early   concatenate SAR and optical inputs; one U-Net            (sar_branch not applicable)
    mid     two encoders, features merged (concat + 1x1) at every level -> skips and bottleneck
    late    two full U-Nets (encoder + decoder), merged only before the output head
    xattn   two encoders, concat-merged skips, but at the deepest level optical features QUERY SAR features
            with multi-head cross-attention (keys/values pooled to <= 24x24 tokens to bound memory)
sar_branch:
    separate  independent weights per modality
    shared    modality-specific stem, then one weight-shared (siamese) encoder body (and decoder for late)
head:
    plain     one 1x1 conv on the decoder features
    refine    NEW IDEA: residual-refinement head. After the plain prediction y0, a small full-resolution CNN
              sees [y_t, optical input, SAR, decoder features] and adds a logit correction, iterated
              `refine_steps` times with shared weights. Targets the over-smoothing of the first stage.
"""
from __future__ import annotations

from typing import Dict, List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from fusion.unet_model import DoubleConv, _gn

FUSIONS = ("early", "mid", "late", "xattn")
BRANCHES = ("separate", "shared")
HEADS = ("plain", "refine")


class Body(nn.Module):
    """Encoder levels 1..depth-1 (level 0 is the stem)."""

    def __init__(self, widths: List[int]):
        super().__init__()
        self.levels = nn.ModuleList(DoubleConv(widths[i - 1], widths[i]) for i in range(1, len(widths)))

    def forward(self, x0) -> List[torch.Tensor]:
        feats, x = [x0], x0
        for lvl in self.levels:
            x = lvl(F.max_pool2d(x, 2))
            feats.append(x)
        return feats


class Decoder(nn.Module):
    def __init__(self, widths: List[int]):
        super().__init__()
        d = len(widths)
        self.ups = nn.ModuleList(nn.Conv2d(widths[i], widths[i - 1], 1) for i in range(d - 1, 0, -1))
        self.decs = nn.ModuleList(DoubleConv(2 * widths[i - 1], widths[i - 1]) for i in range(d - 1, 0, -1))

    def forward(self, x, skips):
        for j, (up, dec) in enumerate(zip(self.ups, self.decs)):
            s = skips[-2 - j]
            x = dec(torch.cat([F.interpolate(up(x), size=s.shape[-2:], mode="bilinear", align_corners=False), s], 1))
        return x


def bottleneck(w):
    return nn.Sequential(DoubleConv(w, w, dilation=2), DoubleConv(w, w, dilation=4))


class CrossAttention(nn.Module):
    def __init__(self, c: int, heads: int = 4, kv_tokens: int = 24):
        super().__init__()
        self.h, self.kv = heads, kv_tokens
        self.nq, self.nkv = _gn(c), _gn(c)
        self.q, self.k, self.v, self.proj = (nn.Conv2d(c, c, 1) for _ in range(4))
        self.ffn = nn.Sequential(nn.Conv2d(c, 2 * c, 1), nn.GELU(), nn.Conv2d(2 * c, c, 1))
        nn.init.zeros_(self.proj.weight)
        nn.init.zeros_(self.proj.bias)

    def forward(self, fo, fs):
        b, c, hh, ww = fo.shape
        kv = F.adaptive_avg_pool2d(self.nkv(fs), (min(hh, self.kv), min(ww, self.kv)))
        split = lambda t: t.flatten(2).transpose(1, 2).reshape(b, -1, self.h, c // self.h).transpose(1, 2)  # noqa: E731
        q, k, v = split(self.q(self.nq(fo))), split(self.k(kv)), split(self.v(kv))
        att = F.scaled_dot_product_attention(q, k, v)  # (b, h, HW, c/h)
        att = att.transpose(1, 2).reshape(b, hh * ww, c).transpose(1, 2).reshape(b, c, hh, ww)
        fo = fo + self.proj(att)
        return fo + self.ffn(fo)


class RefineHead(nn.Module):
    def __init__(self, feat_ch: int, width: int = 32, steps: int = 2):
        super().__init__()
        self.steps = steps
        self.net = nn.Sequential(DoubleConv(4 + 9 + 2 + feat_ch, width), nn.Conv2d(width, 4, 1))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)

    def forward(self, y, x_opt, x_sar, feats):
        outs = []
        for _ in range(self.steps):
            y = torch.sigmoid(torch.logit(y.clamp(1e-4, 1 - 1e-4)) + self.net(torch.cat([y, x_opt, x_sar, feats], 1)))
            outs.append(y)
        return outs


class FlexFusionNet(nn.Module):
    def __init__(self, depth: int = 4, base: int = 32, fusion: str = "mid", sar_branch: str = "separate",
                 head: str = "plain", use_sar: bool = True, use_optical: bool = True,
                 norm: Optional[Dict[str, List[float]]] = None, s2_scale: float = 0.5, refine_steps: int = 2):
        super().__init__()
        if fusion not in FUSIONS or sar_branch not in BRANCHES or head not in HEADS:
            raise ValueError(f"bad config fusion={fusion} sar_branch={sar_branch} head={head}")
        if not use_sar and fusion != "early":
            raise ValueError("SAR-off ablations use fusion='early' with use_sar=False")
        self.depth, self.fusion, self.sar_branch, self.head_kind = depth, fusion, sar_branch, head
        self.use_sar, self.use_optical, self.s2_scale = use_sar, use_optical, s2_scale
        widths = [base * 2**i for i in range(depth)]
        self.widths = widths
        if fusion == "early":
            self.stem = DoubleConv((2 if use_sar else 0) + 9, widths[0])
            self.body = Body(widths)
            self.bott = bottleneck(widths[-1])
            self.dec = Decoder(widths)
        else:
            self.stem_o, self.stem_s = DoubleConv(9, widths[0]), DoubleConv(2, widths[0])
            self.body_o = Body(widths)
            self.body_s = self.body_o if sar_branch == "shared" else Body(widths)
            if fusion in ("mid", "xattn"):
                self.merge = nn.ModuleList(nn.Conv2d(2 * w, w, 1) for w in widths)
                if fusion == "xattn":
                    self.xatt = CrossAttention(widths[-1])
                self.bott = bottleneck(widths[-1])
                self.dec = Decoder(widths)
            else:  # late: one full U-Net per modality
                self.bott_o, self.dec_o = bottleneck(widths[-1]), Decoder(widths)
                if sar_branch == "shared":
                    self.bott_s, self.dec_s = self.bott_o, self.dec_o
                else:
                    self.bott_s, self.dec_s = bottleneck(widths[-1]), Decoder(widths)
                self.late_merge = nn.Conv2d(2 * widths[0], widths[0], 1)
        self.head = nn.Conv2d(widths[0], 4, 1)
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)
        self.refine = RefineHead(widths[0], steps=refine_steps) if head == "refine" else None
        mean = torch.tensor(norm["s2_mean"] if norm else [0.0] * 4, dtype=torch.float32)
        std = torch.tensor(norm["s2_std"] if norm else [1.0] * 4, dtype=torch.float32)
        self.register_buffer("s2_mean", mean.view(1, 4, 1, 1))
        self.register_buffer("s2_std", std.view(1, 4, 1, 1))
        self.return_all = False  # training-time switch: also return the intermediate (pre-refinement) output

    def _prior01(self, x_opt):
        return ((x_opt[:, 5:9] * self.s2_std + self.s2_mean) / self.s2_scale).clamp(1e-3, 1 - 1e-3)

    def _features(self, x_sar, x_opt):
        if self.fusion == "early":
            x = torch.cat([x_sar, x_opt], 1) if self.use_sar else x_opt
            skips = self.body(self.stem(x))
            return self.dec(self.bott(skips[-1]), skips)
        fo, fs = self.body_o(self.stem_o(x_opt)), self.body_s(self.stem_s(x_sar))
        if self.fusion == "late":
            do = self.dec_o(self.bott_o(fo[-1]), fo)
            ds = self.dec_s(self.bott_s(fs[-1]), fs)
            return self.late_merge(torch.cat([do, ds], 1))
        skips = [m(torch.cat([a, b], 1)) for m, a, b in zip(self.merge, fo, fs)]
        if self.fusion == "xattn":
            skips[-1] = self.xatt(fo[-1], fs[-1]) + skips[-1]
        return self.dec(self.bott(skips[-1]), skips)

    def forward(self, x_sar: torch.Tensor, x_opt: torch.Tensor):
        if not self.use_optical:
            x_opt = torch.zeros_like(x_opt)
        h, w = x_opt.shape[-2:]
        m = 2 ** (self.depth - 1)
        ph, pw = (-h) % m, (-w) % m
        if ph or pw:
            x_opt = F.pad(x_opt, (0, pw, 0, ph), mode="replicate")
            x_sar = F.pad(x_sar, (0, pw, 0, ph), mode="replicate")
        feats = self._features(x_sar, x_opt)
        y0 = torch.sigmoid(torch.logit(self._prior01(x_opt)) + self.head(feats))
        if self.refine is None:
            return y0[..., :h, :w]
        outs = self.refine(y0, x_opt, x_sar, feats)
        if self.return_all:
            return [o[..., :h, :w] for o in [y0] + outs]
        return outs[-1][..., :h, :w]


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
