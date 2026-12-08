"""Models for Stage C change detection: one interface over classifier checkpoints, the rule classifier and change heads.

    ClassifierModel(path)   any semantics/train_classifier.py checkpoint, single-date or multi-date (temporal / stacked
                            dates); context channels are built by the caller from the AOI's other dates
    RuleModel()             semantics.land_cover_classifier.LandCoverClassifier (needs complete optical)
    ChangeHeadModel(path)   a semantics/train_change.py checkpoint: frozen base classifier + bi-temporal change head
torch is imported lazily (RuleModel and the head-input helpers need only numpy).
"""
from __future__ import annotations

import os
import re
import warnings
from typing import List, NamedTuple, Optional

import numpy as np

from change_detection.semantic_change import CHANGE_TYPES, FOREST, URBAN, WATER
from semantics.land_cover_classifier import CLASS_NAMES

NUM_CLASSES = len(CLASS_NAMES)
COMPACT = (FOREST, URBAN, WATER)  # the probability channels change scores need
COMPACT_CH = {c: i for i, c in enumerate(COMPACT)}
HEAD_IN = 2 * NUM_CLASSES + 2 * 2 + 2 * 4 + 2  # logits t1,t2 | S1 z t1,t2 | S2 z x vis t1,t2 | vis t1,t2


class Pred(NamedTuple):
    """One date's classifier output, kept small: argmax classes and the Forest/Urban/Water probabilities."""
    cls: np.ndarray  # (H, W) uint8
    p3: np.ndarray  # (H, W, 3) float32, channel order COMPACT

    @staticmethod
    def from_probs(probs: np.ndarray) -> "Pred":
        return Pred(probs.argmax(-1).astype(np.uint8), np.ascontiguousarray(probs[..., list(COMPACT)], dtype=np.float32))


def stem(path: str) -> str:
    """Checkpoint name without directory, extension and _s<seed> suffix (the seed-group name)."""
    return re.sub(r"_s\d+$", "", os.path.splitext(os.path.basename(path))[0])


def date_inputs(s1, s2, valid, vis, norm, use_sar=True):
    """z-scored S1, S2 and the optical validity of one date (vis None -> all valid optical observed)."""
    from fusion.train_fusion import normalize

    s1n, s2n = normalize(s1, s2, valid, norm)
    if not use_sar:
        s1n = np.zeros_like(s1n)
    v = valid if vis is None else (vis & valid)
    return s1n, s2n, v


def head_input(za, zb, da, db) -> np.ndarray:
    """(H,W,5) logits of both dates + date_inputs of both dates -> (HEAD_IN, H, W) float32."""
    (s1a, s2a, va), (s1b, s2b, vb) = da, db
    x = np.concatenate([za, zb, s1a, s1b, s2a * va[..., None], s2b * vb[..., None],
                        va[..., None].astype(np.float32), vb[..., None].astype(np.float32)], -1)
    return np.ascontiguousarray(np.transpose(x, (2, 0, 1)), dtype=np.float32)


def build_head(width: int = 32, in_ch: int = HEAD_IN, n_out: int = len(CHANGE_TYPES)):
    """Small dilated CNN (receptive field 17 px on top of the base classifier's own large field)."""
    import torch.nn as nn

    def cbr(i, o, d):
        return [nn.Conv2d(i, o, 3, padding=d, dilation=d), nn.BatchNorm2d(o), nn.ReLU(inplace=True)]

    class ChangeHeadNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.body = nn.Sequential(*cbr(in_ch, width, 1), *cbr(width, width, 2), *cbr(width, width, 4), *cbr(width, width, 1))
            self.out = nn.Conv2d(width, n_out, 1)

        def forward(self, x):
            return self.out(self.body(x))

    return ChangeHeadNet()


# ---------------------------------------------------------------- classifiers
class ClassifierModel:
    """A train_classifier.py checkpoint. output='pred' -> Pred per date; output='logits' -> (H,W,5) logits."""

    full_optical_only = False
    kind = "trained"

    def __init__(self, path: Optional[str] = None, device: str = "cpu", ck: Optional[dict] = None, name: str = "",
                 output: str = "pred"):
        import torch

        from semantics.train_classifier import IN_CH, build_model

        if ck is None:
            ck = torch.load(path, map_location=device)
        self.path = path or ""
        self.name = name or os.path.splitext(os.path.basename(path))[0]
        self.cfg, self.norm, self.device, self.output = ck["config"], ck["norm"], device, output
        if self.cfg.get("kind") == "change_head":
            raise ValueError(f"{path} is a change head; pass it with --head")
        self.model = build_model(self.cfg["base"], self.cfg.get("in_ch", IN_CH)).to(device)
        self.model.load_state_dict(ck["state_dict"])
        self.model.eval()
        self.use_sar = self.cfg.get("use_sar", True)
        self.stack = int(self.cfg.get("stack_dates") or 0)
        self.temporal = bool(self.cfg.get("temporal"))
        self.key = f"trained:{self.name}"

    @property
    def multi_date(self) -> bool:
        return bool(self.stack or self.temporal)

    def excluded_aois(self) -> List[str]:
        return list(self.cfg.get("excluded_aois") or [])

    def context_dates(self, key, aoi_keys) -> List:
        """Other dates whose optical enters this date's context channels."""
        if self.stack:
            from semantics.train_classifier import date_neighbours

            return list(date_neighbours(sorted(aoi_keys), self.stack)[key])
        if self.temporal:
            return [k for k in aoi_keys if k != key]
        return []

    def context(self, aoi_store, key, views):
        """Context channels for `key` with each other date seen as the pipeline delivers it.

        aoi_store: (aoi, date) -> (s1, s2, valid) for ALL dates of the AOI; views: date -> (s2_view, vis) for the
        dates that are cloudy in the scenario (others are clean). With no views this equals
        semantics.train_classifier.context_for(store, norm, cfg)[key] (tested)."""
        if self.stack:
            from fusion.train_fusion import normalize
            from semantics.train_classifier import STACK_CH, date_neighbours

            nb = date_neighbours(sorted(aoi_store), self.stack)[key]
            h, w = aoi_store[key][2].shape
            parts = []
            for o in nb:  # mirrors StackedDates.block (no training-time random hiding)
                s1, s2, valid = aoi_store[o][:3]
                s2v, vis = views.get(o, (s2, valid))
                s1n, s2n = normalize(s1, s2v, valid, self.norm)
                if not self.use_sar:
                    s1n = np.zeros_like(s1n)
                parts += [s1n, s2n * vis[..., None], vis[..., None].astype(np.float32)]
            missing = self.stack - len(nb)
            if missing:
                parts.append(np.zeros((h, w, STACK_CH * missing), np.float32))
            return np.concatenate(parts, -1).astype(np.float32)
        if self.temporal:
            return self.temporal_all(aoi_store, views)[key]
        return None

    def temporal_all(self, aoi_store, views):
        """Leave-one-date-out temporal features for every date of the AOI; hidden optical of a no-fill view is NaN, so
        it drops out of the NDVI statistics while its SAR is kept."""
        from semantics.train_classifier import normalize_temporal, raw_temporal_features

        s3 = {}
        for k, v in aoi_store.items():
            s1, s2, valid = v[:3]
            if k in views:
                s2v, vis = views[k]
                s2 = np.where(vis[..., None], s2v, np.nan).astype(np.float32)
            s3[k] = (s1, s2, valid)
        return normalize_temporal(raw_temporal_features(s3), self.norm)

    def logits(self, s1, s2x, valid, vis_opt=None, extra=None) -> np.ndarray:
        from semantics.train_classifier import predict_logits

        return predict_logits(self.model, self.norm, s1, s2x, valid, vis_opt=vis_opt, zero_sar=not self.use_sar,
                              device=self.device, extra=extra)

    def predict_date(self, s1, s2x, valid, vis_opt=None, extra=None):
        from semantics.train_classifier import softmax_np

        z = self.logits(s1, s2x, valid, vis_opt, extra)
        return z.astype(np.float32) if self.output == "logits" else Pred.from_probs(softmax_np(z))


class RuleModel:
    """The rule classifier. It needs complete optical, so it has no no-fill row (as in landcover_benchmark)."""

    full_optical_only = True
    multi_date = False
    kind = "rule"
    key = "rule"
    name = "rule"
    cfg = {"protocol": "none (not trained)", "excluded_aois": []}

    def __init__(self):
        from semantics.land_cover_classifier import LandCoverClassifier

        self.rule = LandCoverClassifier()

    def excluded_aois(self):
        return []

    def context_dates(self, key, aoi_keys):
        return []

    def context(self, aoi_store, key, views):
        return None

    def predict_date(self, s1, s2x, valid, vis_opt=None, extra=None):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = self.rule.predict(np.where(valid[..., None], s1, -20.0), np.where(valid[..., None], s2x, 0.0))
        return Pred(r.class_map.astype(np.uint8), np.ascontiguousarray(r.probabilities[..., list(COMPACT)], dtype=np.float32))


# ---------------------------------------------------------------- change heads
class ChangeHeadModel:
    """Frozen base classifier (embedded in the checkpoint) + bi-temporal change head -> per-type change probability."""

    full_optical_only = False
    multi_date = False
    kind = "head"

    def __init__(self, path: str, device: str = "cpu"):
        import torch

        ck = torch.load(path, map_location=device)
        cfg = ck["config"]
        if cfg.get("kind") != "change_head":
            raise ValueError(f"{path} is not a change-head checkpoint (semantics/train_change.py)")
        self.path, self.cfg, self.device = path, cfg, device
        self.name = os.path.splitext(os.path.basename(path))[0]
        self.key = f"head:{self.name}"
        self.base = ClassifierModel(ck=ck["base"], name=f"{self.name}/base", device=device, output="logits")
        self.base.key = f"{self.key}/base"
        self.norm = self.base.norm
        self.head = build_head(cfg["width"], cfg["in_ch"]).to(device)
        self.head.load_state_dict(ck["state_dict"])
        self.head.eval()
        self.thresholds = ck.get("meta", {}).get("thresholds", {})

    def excluded_aois(self):
        return sorted(set(self.cfg.get("excluded_aois") or []) | set(self.base.excluded_aois()))

    def pair_probs(self, za, zb, da, db) -> np.ndarray:
        """(H, W, 3) change probabilities in CHANGE_TYPES order."""
        import torch

        x = torch.from_numpy(head_input(za, zb, da, db))[None].to(self.device)
        with torch.no_grad():
            p = torch.sigmoid(self.head(x))[0].cpu().numpy()
        return np.transpose(p, (1, 2, 0))
