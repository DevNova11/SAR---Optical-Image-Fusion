"""The empty frame around an exported scene.

Where the resampled picture does not reach the edge of its grid, Earth Engine wrote exact zeros instead of nodata:
reflectance 0 in all four optical bands and 0 dB in both radar bands, a few pixels wide. The study's valid mask only
drops -9999, so it counts that frame as ground (``evaluation/frame_check.py`` measures what that does to the scores).
The apps leave it out (``dashboard/methods.py`` ``valid_mask``): seen as ground it bleeds black into a filled gap, and
drawn it is a black line around the optical image and a yellow one around the radar image.
"""
from __future__ import annotations

import numpy as np


def empty_frame(s1: np.ndarray, s2: np.ndarray, valid: np.ndarray) -> np.ndarray:
    """True on valid pixels that hold exact zeros in every band of both sensors ((H, W, C) arrays) and hang together
    with the edge of the picture, or with nodata that does. Dark ground inside the picture is never part of it."""
    from scipy import ndimage as ndi

    valid = np.asarray(valid, bool)
    zero = (np.asarray(s1) == 0).all(-1) & (np.asarray(s2) == 0).all(-1)
    if not (zero & valid).any():
        return np.zeros(valid.shape, bool)
    lab, n = ndi.label(zero | ~valid, structure=np.ones((3, 3), int))
    edge = np.zeros(n + 1, bool)
    for side in (lab[0], lab[-1], lab[:, 0], lab[:, -1]):
        edge[side] = True
    edge[0] = False
    return zero & valid & edge[lab]
