### uncertainty_stagea_refine.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ensemble mean vs mean member @ headline_25 [psnr] | +0.0450 | [+0.0371, +0.0537] | [+0.0342, +0.0547] | 0.0002 | 0.0004 | 0.0312 | 100% | +2.12 | **negligible** |
| ensemble mean vs mean member @ high_60 [psnr] | +0.0557 | [+0.0468, +0.0658] | [+0.0409, +0.0706] | 0.0002 | 0.0004 | 0.0312 | 100% | +2.26 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

