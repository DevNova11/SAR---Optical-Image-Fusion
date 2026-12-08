### realcloud_benchmark_pairs_rc1_val.json (real)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt [mIoU] | +0.0801 | [+0.0266, +0.1352] | [+0.0127, +0.1175] | 0.0346 | 0.208 | 0.156 | 83% | +0.73 | **suggestive** |
| nofill vs fusion:p2_crcdnet, trained:c01_p2_saropt [mIoU] | +0.0870 | [+0.0315, +0.1424] | [+0.0109, +0.1372] | 0.0356 | 0.208 | 0.125 | 83% | +0.78 | **suggestive** |
| fusion:p2_crcdnet vs gaussian, trained:c01_p2_saropt [mIoU] | -0.0069 | [-0.0174, +0.0032] | [-0.0252, +0.0059] | 0.419 | 1 | 0.469 | 50% | -0.33 | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt [mIoU] | +0.0569 | [+0.0071, +0.1070] | [-0.0117, +0.0921] | 0.117 | 0.468 | 0.281 | 83% | +0.48 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt [mIoU] | +0.0232 | [+0.0053, +0.0491] | [+0.0051, +0.0491] | 0.0084 | 0.0588 | 0.0625 | 83% | +1.59 | **suggestive** |
| fusion:p2_crcdnet vs gaussian, rule [mIoU] | +0.0002 | [-0.0199, +0.0201] | [-0.0142, +0.0184] | 0.812 | 1 | 0.875 | 50% | +0.21 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule [mIoU] | -0.0160 | [-0.0432, +0.0055] | [-0.0327, +0.0197] | 0.683 | 1 | 0.375 | 83% | +0.37 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

