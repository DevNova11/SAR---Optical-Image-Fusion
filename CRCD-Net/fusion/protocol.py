"""Fusion evaluation protocols.

P1 (original): train on splits.json v2 train, pick the checkpoint on val, report val.
P2 (from 2026-11-23): carve a fixed selection slice out of TRAIN
    (evaluation/fusion_selection.json), train on the rest, pick checkpoints and
    configs on the slice, and evaluate val once, post hoc. Val then stays a fair
    estimate. Test is untouched by both (Phase 5 only).
"""
from __future__ import annotations

import json
import os
from typing import Dict, List

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SELECTION_PATH = os.path.join(PROJECT_ROOT, "evaluation", "fusion_selection.json")


def load_selection(path: str = SELECTION_PATH) -> List[str]:
    with open(path) as f:
        return list(json.load(f)["selection"])


def p2_splits(splits: Dict[str, List[str]], path: str = SELECTION_PATH) -> Dict[str, List[str]]:
    """{'train': train minus selection, 'select': selection, 'val': val}. Never returns test."""
    sel = load_selection(path)
    missing = [a for a in sel if a not in splits["train"]]
    if missing:
        raise ValueError(f"selection AOIs must come from the train split, not found there: {missing}")
    return {"train": [a for a in splits["train"] if a not in sel], "select": sel, "val": list(splits["val"])}


def load_fold_splits(path: str) -> Dict[str, List[str]]:
    """Custom split file for cross-validation folds (e.g. leave-one-region-out): {"train": [...], "val": [...]}.
    Any overlap with the official test split, or a non-empty "test" list, is refused, so CV never touches the
    frozen test AOIs. Returned with test = [] so callers that index splits["test"] get nothing."""
    from fusion.train_fusion import load_splits

    with open(path) as f:
        s = json.load(f)
    test = set(load_splits()["test"])
    bad = (set(s.get("train", [])) | set(s.get("val", [])) | set(s.get("test") or [])) & test
    if bad or s.get("test"):
        raise ValueError(f"{path}: fold splits must not contain test AOIs or a 'test' list (found {sorted(bad)})")
    return {"train": list(s["train"]), "val": list(s["val"]), "test": []}
