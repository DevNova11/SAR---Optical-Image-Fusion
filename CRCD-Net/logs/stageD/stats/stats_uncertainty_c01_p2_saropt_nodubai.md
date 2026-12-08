### uncertainty_c01_p2_saropt.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ensemble vs single @ clean [mIoU] | +0.0120 | [+0.0064, +0.0165] | [+0.0035, +0.0218] | 0.0002 | 0.0006 | 0.0625 | 100% | +1.86 | **real** |
| ensemble vs single @ headline_25 [mIoU] | -0.0169 | [-0.0222, -0.0074] | [-0.0192, +0.0094] | 0.354 | 0.354 | 0.125 | 20% | -1.19 | **suggestive** |
| ensemble vs single @ high_60 [mIoU] | -0.0245 | [-0.0328, -0.0105] | [-0.0323, -0.0057] | 0.0002 | 0.0006 | 0.0625 | 0% | -2.04 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

