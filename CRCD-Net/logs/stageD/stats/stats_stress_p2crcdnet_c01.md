### stress_p2crcdnet_c01.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0005 | [+0.0001, +0.0009] | [+0.0001, +0.0012] | 0.0278 | 0.334 | 0.188 | 67% | +0.70 | **suggestive** |
| sar_noise_0.5 vs baseline @ model [mIoU] | +0.0009 | [-0.0003, +0.0028] | [-0.0004, +0.0031] | 0.536 | 1 | 0.281 | 83% | +0.49 | **noise** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | -0.0059 | [-0.0104, -0.0019] | [-0.0130, -0.0000] | 0.0444 | 0.488 | 0.156 | 33% | -0.54 | **suggestive** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0017 | [+0.0005, +0.0029] | [+0.0002, +0.0032] | 0.018 | 0.27 | 0.0938 | 83% | +1.01 | **suggestive** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0028 | [-0.0000, +0.0069] | [-0.0003, +0.0080] | 0.12 | 1 | 0.312 | 67% | +0.51 | **noise** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | -0.0206 | [-0.0345, -0.0085] | [-0.0415, -0.0029] | 0.018 | 0.27 | 0.125 | 33% | -0.62 | **suggestive** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0052 | [+0.0024, +0.0077] | [+0.0012, +0.0091] | 0.0006 | 0.012 | 0.0625 | 83% | +1.01 | **negligible** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0064 | [+0.0001, +0.0174] | [-0.0015, +0.0173] | 0.278 | 1 | 0.594 | 67% | +0.37 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0539 | [-0.0813, -0.0280] | [-0.0943, -0.0147] | 0.0058 | 0.104 | 0.0938 | 17% | -0.79 | **suggestive** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0085 | [+0.0038, +0.0128] | [+0.0026, +0.0135] | 0.0002 | 0.0048 | 0.0625 | 83% | +1.38 | **negligible** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0123 | [+0.0037, +0.0262] | [+0.0001, +0.0191] | 0.0482 | 0.488 | 0.25 | 50% | +0.69 | **suggestive** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0764 | [-0.1147, -0.0378] | [-0.1214, -0.0193] | 0.0096 | 0.154 | 0.0938 | 17% | -0.78 | **suggestive** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.3255 | [-0.3657, -0.2740] | [-0.3474, -0.1827] | 0.0002 | 0.0048 | 0.0625 | 17% | -1.31 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.1828 | [-0.2283, -0.1351] | [-0.2141, -0.0887] | 0.0002 | 0.0048 | 0.0312 | 0% | -2.49 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.2539 | [-0.4142, -0.1130] | [-0.5763, -0.0596] | 0.0002 | 0.0048 | 0.0625 | 17% | -0.65 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0020 | [-0.0143, +0.0094] | [-0.0071, +0.0141] | 0.56 | 1 | 0.875 | 50% | -0.06 | **noise** |
| sar_shift_r1 vs baseline @ model [mIoU] | +0.0030 | [-0.0159, +0.0314] | [-0.0138, +0.0288] | 0.827 | 1 | 1 | 17% | +0.04 | **noise** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.0197 | [-0.0483, +0.0072] | [-0.0381, -0.0015] | 0.0238 | 0.309 | 0.156 | 17% | -0.28 | **suggestive** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0006 | [-0.0154, +0.0125] | [-0.0233, +0.0043] | 0.836 | 1 | 0.469 | 50% | -0.44 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | +0.0002 | [-0.0116, +0.0126] | [-0.0124, +0.0081] | 0.986 | 1 | 0.688 | 50% | -0.30 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0251 | [-0.0457, -0.0069] | [-0.0440, -0.0082] | 0.001 | 0.019 | 0.0625 | 17% | -0.51 | **negligible** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0076 | [-0.0270, +0.0106] | [-0.0533, +0.0048] | 0.279 | 1 | 0.125 | 17% | -0.64 | **noise** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0000 | [-0.0222, +0.0303] | [-0.0181, +0.0217] | 0.974 | 1 | 0.531 | 17% | -0.25 | **noise** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.0322 | [-0.0620, -0.0038] | [-0.0583, -0.0067] | 0.0072 | 0.122 | 0.0938 | 17% | -0.44 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

