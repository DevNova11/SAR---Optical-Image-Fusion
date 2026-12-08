### stress_P5_stagea_c01_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0003 | [-0.0004, +0.0010] | [-0.0003, +0.0005] | 0.351 | 1 | 0.812 | 50% | +0.08 | **noise** |
| sar_noise_0.5 vs baseline @ model [mIoU] | -0.0003 | [-0.0010, +0.0004] | [-0.0006, +0.0002] | 0.188 | 1 | 0.656 | 33% | -0.16 | **noise** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | -0.0001 | [-0.0036, +0.0034] | [-0.0046, +0.0052] | 0.926 | 1 | 1 | 50% | -0.01 | **noise** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0009 | [-0.0010, +0.0026] | [-0.0013, +0.0020] | 0.449 | 1 | 0.688 | 33% | -0.32 | **noise** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0008 | [-0.0006, +0.0019] | [-0.0005, +0.0015] | 0.118 | 1 | 0.344 | 83% | +0.38 | **noise** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | +0.0028 | [-0.0060, +0.0112] | [-0.0118, +0.0169] | 0.718 | 1 | 0.688 | 67% | +0.13 | **noise** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0035 | [-0.0027, +0.0096] | [-0.0036, +0.0075] | 0.429 | 1 | 0.938 | 50% | -0.04 | **noise** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0018 | [-0.0023, +0.0053] | [+0.0001, +0.0032] | 0.0488 | 0.683 | 0.0312 | 100% | +0.93 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0033 | [-0.0222, +0.0157] | [-0.0330, +0.0272] | 0.821 | 1 | 0.844 | 50% | -0.07 | **noise** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0018 | [-0.0089, +0.0111] | [-0.0107, +0.0060] | 0.769 | 1 | 0.812 | 33% | -0.28 | **noise** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0030 | [-0.0051, +0.0098] | [-0.0046, +0.0075] | 0.463 | 1 | 0.375 | 67% | +0.43 | **noise** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0275 | [-0.0580, +0.0025] | [-0.0774, +0.0239] | 0.304 | 1 | 0.375 | 50% | -0.36 | **noise** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.3370 | [-0.4028, -0.2255] | [-0.3668, -0.1085] | 0.0038 | 0.0684 | 0.0625 | 17% | -1.11 | **suggestive** |
| sar_missing_current vs baseline @ model [mIoU] | -0.3969 | [-0.4520, -0.3185] | [-0.4390, -0.1555] | 0.0002 | 0.0048 | 0.0312 | 0% | -1.14 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.9691 | [-1.5177, -0.4952] | [-2.1049, -0.2261] | 0.0002 | 0.0048 | 0.0625 | 17% | -0.74 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0233 | [-0.0567, +0.0057] | [-0.0429, -0.0056] | 0.0038 | 0.0684 | 0.125 | 17% | -0.80 | **suggestive** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0191 | [-0.0369, +0.0016] | [-0.0266, -0.0108] | 0.0002 | 0.0048 | 0.0312 | 0% | -1.78 | **real** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.1044 | [-0.2376, +0.0115] | [-0.2431, -0.0209] | 0.0002 | 0.0048 | 0.0625 | 17% | -0.32 | **real** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0193 | [-0.0710, +0.0280] | [-0.0601, +0.0025] | 0.084 | 1 | 0.5 | 17% | -0.41 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0127 | [-0.0467, +0.0192] | [-0.0334, +0.0023] | 0.0994 | 1 | 0.5 | 50% | -0.40 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0539 | [-0.1035, -0.0081] | [-0.0877, -0.0209] | 0.0002 | 0.0048 | 0.0312 | 0% | -0.44 | **negligible** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0268 | [-0.0549, +0.0051] | [-0.0425, -0.0039] | 0.02 | 0.3 | 0.562 | 17% | -0.16 | **suggestive** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0250 | [-0.0604, +0.0109] | [-0.0341, -0.0058] | 0.0054 | 0.0864 | 0.0938 | 17% | -0.79 | **suggestive** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.1276 | [-0.2582, -0.0197] | [-0.2295, -0.0505] | 0.0002 | 0.0048 | 0.0312 | 0% | -0.41 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

