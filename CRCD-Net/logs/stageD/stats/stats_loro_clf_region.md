### loro_clf_summary.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| no_fill vs true_optical [mIoU] | -0.2692 | [-0.3260, -0.2129] | [-0.3643, -0.1107] | 0.0002 | 0.0012 | 0.0312 | 0% | -2.10 | **real** |
| no_fill vs true_optical [IoU Forest] | -0.1943 | [-0.2660, -0.1275] | [-0.2839, -0.0867] | 0.012 | 0.024 | 0.125 | 17% | -1.00 | **real** |
| no_fill vs true_optical [IoU Agriculture] | +0.0278 | [-0.1000, +0.1337] | [-0.3153, +0.2009] | 0.766 | 0.766 | 0.875 | 33% | -0.07 | **noise** |
| no_fill vs true_optical [IoU Urban] | -0.2701 | [-0.3251, -0.2153] | [-0.4026, -0.1800] | 0.0002 | 0.0012 | 0.0312 | 0% | -1.90 | **real** |
| no_fill vs true_optical [IoU Bare Land] | -0.5472 | [-0.6511, -0.4361] | [-0.6572, -0.0817] | 0.0032 | 0.0096 | 0.125 | 0% | -0.78 | **real** |
| no_fill vs true_optical [IoU Water] | -0.3618 | [-0.5168, -0.2308] | [-0.6985, -0.0962] | 0.0002 | 0.0012 | 0.0312 | 0% | -1.54 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

