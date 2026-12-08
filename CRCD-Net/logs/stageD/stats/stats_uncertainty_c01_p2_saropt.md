### uncertainty_c01_p2_saropt.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ensemble vs single @ clean [mIoU] | +0.0720 | [+0.0584, +0.0860] | [+0.0071, +0.0788] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.88 | **real** |
| ensemble vs single @ headline_25 [mIoU] | +0.0085 | [-0.0207, +0.0515] | [-0.0183, +0.0195] | 0.572 | 1 | 0.594 | 33% | -0.24 | **noise** |
| ensemble vs single @ high_60 [mIoU] | +0.0043 | [-0.0169, +0.0226] | [-0.0272, +0.0161] | 0.762 | 1 | 0.188 | 17% | -0.66 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

