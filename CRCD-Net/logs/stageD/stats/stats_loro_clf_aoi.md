### loro_clf_summary.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| no_fill vs true_optical [mIoU] | -0.2692 | [-0.3260, -0.2129] | [-0.3683, -0.1360] | 0.0002 | 0.0012 | 1e-05 | 10% | -1.30 | **real** |
| no_fill vs true_optical [IoU Forest] | -0.1943 | [-0.2660, -0.1275] | [-0.3274, -0.0749] | 0.0012 | 0.0024 | 8e-05 | 25% | -0.78 | **suggestive** |
| no_fill vs true_optical [IoU Agriculture] | +0.0278 | [-0.1000, +0.1337] | [-0.1984, +0.1867] | 0.797 | 0.797 | 0.395 | 33% | -0.17 | **noise** |
| no_fill vs true_optical [IoU Urban] | -0.2701 | [-0.3251, -0.2153] | [-0.3603, -0.1785] | 0.0002 | 0.0012 | 2e-05 | 0% | -1.17 | **real** |
| no_fill vs true_optical [IoU Bare Land] | -0.5472 | [-0.6511, -0.4361] | [-0.6886, -0.0613] | 0.0002 | 0.0012 | 0.00182 | 4% | -0.62 | **suggestive** |
| no_fill vs true_optical [IoU Water] | -0.3618 | [-0.5168, -0.2308] | [-0.6542, -0.1297] | 0.0002 | 0.0012 | 1e-05 | 0% | -1.39 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

