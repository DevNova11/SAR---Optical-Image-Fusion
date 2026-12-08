### stress_P5_stagea_c01_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0003 | [-0.0004, +0.0010] | [-0.0004, +0.0005] | 0.502 | 1 | 0.812 | 43% | -0.12 | **noise** |
| sar_noise_0.5 vs baseline @ model [mIoU] | -0.0001 | [-0.0008, +0.0006] | [-0.0006, +0.0007] | 0.892 | 1 | 0.703 | 43% | +0.19 | **noise** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | +0.0000 | [-0.0033, +0.0032] | [-0.0041, +0.0049] | 0.963 | 1 | 0.953 | 57% | +0.00 | **noise** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0007 | [-0.0011, +0.0024] | [-0.0015, +0.0015] | 0.663 | 1 | 0.469 | 29% | -0.36 | **noise** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0010 | [-0.0002, +0.0021] | [-0.0002, +0.0022] | 0.0708 | 0.991 | 0.188 | 86% | +0.52 | **noise** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | +0.0026 | [-0.0056, +0.0102] | [-0.0109, +0.0156] | 0.733 | 1 | 0.688 | 57% | +0.12 | **noise** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0037 | [-0.0024, +0.0098] | [-0.0030, +0.0068] | 0.328 | 1 | 0.875 | 57% | +0.08 | **noise** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0023 | [-0.0016, +0.0059] | [+0.0006, +0.0049] | 0.0248 | 0.372 | 0.0156 | 100% | +1.04 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0035 | [-0.0209, +0.0139] | [-0.0313, +0.0245] | 0.799 | 1 | 0.828 | 43% | -0.08 | **noise** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0011 | [-0.0094, +0.0104] | [-0.0119, +0.0054] | 0.971 | 1 | 0.531 | 29% | -0.35 | **noise** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0036 | [-0.0040, +0.0105] | [-0.0019, +0.0083] | 0.136 | 1 | 0.188 | 71% | +0.57 | **noise** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0274 | [-0.0558, -0.0003] | [-0.0752, +0.0197] | 0.269 | 1 | 0.297 | 43% | -0.37 | **suggestive** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.3558 | [-0.4261, -0.2490] | [-0.4215, -0.1491] | 0.0006 | 0.0126 | 0.0312 | 14% | -0.97 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.3808 | [-0.4390, -0.3087] | [-0.4284, -0.2050] | 0.0002 | 0.0048 | 0.0156 | 0% | -1.28 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.8884 | [-1.4093, -0.4449] | [-1.9293, -0.1900] | 0.001 | 0.02 | 0.0625 | 29% | -0.69 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0256 | [-0.0593, +0.0035] | [-0.0442, -0.0081] | 0.0038 | 0.0722 | 0.0625 | 14% | -0.84 | **suggestive** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0177 | [-0.0358, +0.0030] | [-0.0274, -0.0036] | 0.0066 | 0.112 | 0.0156 | 0% | -1.68 | **suggestive** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.0705 | [-0.2033, +0.0532] | [-0.2100, +0.0571] | 0.297 | 1 | 0.531 | 29% | -0.21 | **noise** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0193 | [-0.0710, +0.0280] | [-0.0601, +0.0025] | 0.084 | 1 | 0.5 | 17% | -0.41 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0127 | [-0.0467, +0.0192] | [-0.0334, +0.0023] | 0.0994 | 1 | 0.5 | 50% | -0.40 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0539 | [-0.1035, -0.0081] | [-0.0877, -0.0209] | 0.0002 | 0.0048 | 0.0312 | 0% | -0.44 | **negligible** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0268 | [-0.0549, +0.0051] | [-0.0425, -0.0039] | 0.02 | 0.32 | 0.562 | 17% | -0.16 | **suggestive** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0250 | [-0.0604, +0.0109] | [-0.0341, -0.0058] | 0.0054 | 0.0972 | 0.0938 | 17% | -0.79 | **suggestive** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.1276 | [-0.2582, -0.0197] | [-0.2295, -0.0505] | 0.0002 | 0.0048 | 0.0312 | 0% | -0.41 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

