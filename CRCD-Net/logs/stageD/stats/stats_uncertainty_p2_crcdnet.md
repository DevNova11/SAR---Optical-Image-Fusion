### uncertainty_p2_crcdnet.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ensemble mean vs mean member @ headline_25 [psnr] | +0.0395 | [+0.0249, +0.0590] | [+0.0228, +0.0707] | 0.0002 | 0.0004 | 0.0312 | 100% | +0.91 | **negligible** |
| ensemble mean vs mean member @ high_60 [psnr] | +0.0226 | [+0.0185, +0.0279] | [+0.0172, +0.0314] | 0.0002 | 0.0004 | 0.0312 | 100% | +1.88 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

