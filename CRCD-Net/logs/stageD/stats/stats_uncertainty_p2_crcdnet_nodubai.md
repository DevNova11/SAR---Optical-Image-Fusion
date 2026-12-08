### uncertainty_p2_crcdnet.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ensemble mean vs mean member @ headline_25 [psnr] | +0.0422 | [+0.0249, +0.0645] | [+0.0223, +0.0797] | 0.0002 | 0.0004 | 0.0625 | 100% | +0.90 | **negligible** |
| ensemble mean vs mean member @ high_60 [psnr] | +0.0239 | [+0.0193, +0.0298] | [+0.0180, +0.0341] | 0.0002 | 0.0004 | 0.0625 | 100% | +1.91 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

