"""How sure a land-cover map is, pixel by pixel.

The classifier gives each of its five classes a probability and the map takes the largest. How often is such a pixel right?
That depends on what the network was shown: after the multi-date fill its own number is close to the truth, from radar alone
it is too sure of itself. So the number is translated once per way of handling the gap:

    likelihood that Dynamic World agrees = sigmoid(a + b x logit(largest probability))

Two numbers per way, fitted on the 25 training sites, each read by a classifier that had never seen its region
(evaluation/sure_eval.py fit). They belong to one recipe of the classifier (`RECIPE`); for any other `likelihood` gives None.
The validation sites then decided which ways may use them, under drawn and under real clouds (`HOLDS`): only where what is said
lies within ten points of what is true, in every tenth of likelihood that matters. For the others `likelihood` gives None too.

What to keep in mind: "right" means what Dynamic World says, where it says anything with at least 50%, and that is a model
too. The likelihood is a statement about many pixels: of those at 70%, seven in ten agree. The mean over one scene is no
forecast for that scene. Post hoc (December 2026), never scored on the study's test sites. Numbers: docs/experiments.md Z, and AD.3
for the fill from other dates as it is now.
"""
from __future__ import annotations

import os
import re
from typing import Dict, List, Optional

import numpy as np

RECIPE = "c06_p2_balanced"  # the web app's classifier (backend/web/compare.py WEB_DEFAULT_CLASSIFIER)
WEIGHTS = {  # way -> (a, b); logs/sure/training.json. The ways are the methods of dashboard/methods.py
    "multidate": (-0.0269, 0.7024),
    "baseline": (-0.7411, 0.4588),
    "cloud_aware": (-0.1856, 0.775),
    "updated": (1.175, 2.4088),
}
SAME = {"fusion": "baseline"}  # both fill the gap from the same day, and the network has seen the sites the numbers come from
HOLDS = {  # clouds -> the ways that kept their word on the validation sites; logs/sure/val.json, evaluation/sure_eval.py kept
    "drawn": ("multidate", "cloud_aware", "updated"),
    "real": ("updated",),
}
SURE = 0.9  # what `summary` calls sure
MIN_JUDGED = 100  # labelled pixels; no share is given for fewer


def logit(p) -> np.ndarray:
    p = np.clip(np.asarray(p, np.float64), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def translate(p, numbers) -> np.ndarray:
    """The network's probability of the class it puts down -> how often Dynamic World agrees with such a pixel."""
    a, b = numbers
    return 1 / (1 + np.exp(-(a + b * logit(p))))


def numbers_for(way: str, classifier: Optional[str], clouds: str) -> Optional[List[float]]:
    recipe = re.sub(r"(_s\d+)?\.pt$", "", os.path.basename(classifier or ""))
    return list(WEIGHTS[SAME.get(way, way)]) if recipe == RECIPE and way in HOLDS[clouds] else None


def likelihood(probs: Optional[np.ndarray], way: str, classifier: Optional[str], clouds: str) -> Optional[np.ndarray]:
    """(H, W) in 0..1 for the class probabilities (H, W, 5) of a map made under "drawn" or "real" clouds; None where the
    numbers were not made for the classifier or did not hold."""
    numbers = numbers_for(way, classifier, clouds)
    if probs is None or numbers is None:
        return None
    return translate(np.asarray(probs).max(-1), numbers).astype(np.float32)


def summary(sure: np.ndarray, hidden: np.ndarray, class_map: np.ndarray, labels: Optional[np.ndarray] = None) -> Dict:
    """How much of the gap the map is sure of and, where there are labels, how often it agrees there and on the rest."""
    is_sure = hidden & (sure >= SURE)
    judged = None if labels is None else hidden & (labels != 255)

    def agrees(m):
        return None if judged is None or (m & judged).sum() < MIN_JUDGED else float((class_map == labels)[m & judged].mean())

    return {"from": SURE, "share": float(is_sure.sum() / max(hidden.sum(), 1)), "agrees": agrees(is_sure), "rest_agrees": agrees(hidden & ~is_sure)}
