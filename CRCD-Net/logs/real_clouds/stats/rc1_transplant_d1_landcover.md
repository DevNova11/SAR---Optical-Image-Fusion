### realcloud_benchmark_transplant_rc1_val.json (transplant_d1)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt [mIoU] | +0.0317 | [-0.0222, +0.0766] | [-0.0167, +0.0823] | 0.285 | 1 | 0.312 | 67% | +0.48 | **noise** |
| nofill vs fusion:p2_crcdnet, trained:c01_p2_saropt [mIoU] | +0.0334 | [-0.0217, +0.0800] | [-0.0185, +0.0916] | 0.273 | 1 | 0.344 | 67% | +0.48 | **noise** |
| fusion:p2_crcdnet vs gaussian, trained:c01_p2_saropt [mIoU] | -0.0017 | [-0.0121, +0.0064] | [-0.0150, +0.0052] | 0.524 | 1 | 0.719 | 33% | -0.23 | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt [mIoU] | +0.0021 | [-0.0715, +0.0458] | [-0.0652, +0.0383] | 0.696 | 1 | 0.719 | 33% | -0.16 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt [mIoU] | +0.0296 | [+0.0118, +0.0642] | [+0.0049, +0.0799] | 0.0208 | 0.146 | 0.0625 | 83% | +1.08 | **suggestive** |
| fusion:p2_crcdnet vs gaussian, rule [mIoU] | +0.0049 | [-0.0051, +0.0150] | [-0.0059, +0.0221] | 0.518 | 1 | 0.125 | 83% | +0.65 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule [mIoU] | +0.0024 | [-0.0134, +0.0265] | [-0.0183, +0.0502] | 0.584 | 1 | 0.0625 | 83% | +0.96 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

