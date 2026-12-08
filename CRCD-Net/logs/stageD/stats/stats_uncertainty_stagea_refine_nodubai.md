### uncertainty_stagea_refine.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ensemble mean vs mean member @ headline_25 [psnr] | +0.0443 | [+0.0350, +0.0547] | [+0.0313, +0.0560] | 0.0002 | 0.0004 | 0.0625 | 100% | +1.95 | **negligible** |
| ensemble mean vs mean member @ high_60 [psnr] | +0.0620 | [+0.0537, +0.0723] | [+0.0509, +0.0750] | 0.0002 | 0.0004 | 0.0625 | 100% | +2.86 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

