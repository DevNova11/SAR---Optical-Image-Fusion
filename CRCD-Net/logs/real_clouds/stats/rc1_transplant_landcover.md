### realcloud_benchmark_transplant_rc1_val.json (transplant)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt [mIoU] | +0.0929 | [+0.0393, +0.1483] | [+0.0190, +0.1377] | 0.0102 | 0.0714 | 0.0938 | 83% | +0.91 | **suggestive** |
| nofill vs fusion:p2_crcdnet, trained:c01_p2_saropt [mIoU] | +0.0852 | [+0.0349, +0.1394] | [+0.0157, +0.1354] | 0.013 | 0.078 | 0.125 | 83% | +0.89 | **suggestive** |
| fusion:p2_crcdnet vs gaussian, trained:c01_p2_saropt [mIoU] | +0.0077 | [-0.0014, +0.0152] | [-0.0058, +0.0132] | 0.265 | 0.796 | 0.469 | 50% | +0.36 | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt [mIoU] | +0.0486 | [+0.0080, +0.0899] | [+0.0019, +0.0586] | 0.0402 | 0.167 | 0.25 | 67% | +0.56 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt [mIoU] | +0.0443 | [+0.0152, +0.0799] | [+0.0037, +0.0935] | 0.0334 | 0.167 | 0.125 | 67% | +0.97 | **suggestive** |
| fusion:p2_crcdnet vs gaussian, rule [mIoU] | +0.0061 | [-0.0020, +0.0145] | [-0.0045, +0.0151] | 0.319 | 0.796 | 0.438 | 67% | +0.38 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule [mIoU] | +0.0022 | [-0.0140, +0.0162] | [-0.0190, +0.0728] | 0.781 | 0.796 | 0.125 | 67% | +0.80 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

