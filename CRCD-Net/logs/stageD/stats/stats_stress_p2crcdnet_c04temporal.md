### stress_p2crcdnet_c04temporal.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0002 | [-0.0005, +0.0002] | [-0.0006, +0.0001] | 0.125 | 0.878 | 0.281 | 17% | -0.49 | **noise** |
| sar_noise_0.5 vs baseline @ model [mIoU] | -0.0017 | [-0.0028, -0.0004] | [-0.0036, +0.0003] | 0.176 | 0.878 | 0.0938 | 17% | -1.01 | **suggestive** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | -0.0059 | [-0.0104, -0.0019] | [-0.0130, -0.0000] | 0.0444 | 0.444 | 0.156 | 33% | -0.54 | **suggestive** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0002 | [-0.0010, +0.0006] | [-0.0008, +0.0000] | 0.0958 | 0.817 | 0.0312 | 0% | -2.15 | **noise** |
| sar_noise_1 vs baseline @ model [mIoU] | -0.0042 | [-0.0071, -0.0007] | [-0.0084, +0.0013] | 0.236 | 0.878 | 0.0938 | 17% | -0.93 | **suggestive** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | -0.0206 | [-0.0345, -0.0085] | [-0.0415, -0.0029] | 0.018 | 0.272 | 0.125 | 33% | -0.62 | **suggestive** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0021 | [-0.0042, +0.0001] | [-0.0047, -0.0011] | 0.0002 | 0.0058 | 0.0625 | 17% | -1.05 | **negligible** |
| sar_noise_2 vs baseline @ model [mIoU] | -0.0058 | [-0.0104, -0.0010] | [-0.0123, +0.0014] | 0.195 | 0.878 | 0.125 | 17% | -0.84 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0539 | [-0.0813, -0.0280] | [-0.0943, -0.0147] | 0.0058 | 0.116 | 0.0938 | 17% | -0.79 | **suggestive** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0061 | [-0.0105, -0.0011] | [-0.0104, -0.0011] | 0.0196 | 0.272 | 0.188 | 33% | -0.78 | **suggestive** |
| sar_noise_3 vs baseline @ model [mIoU] | -0.0027 | [-0.0072, +0.0006] | [-0.0084, +0.0007] | 0.0908 | 0.817 | 0.156 | 33% | -0.64 | **noise** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0764 | [-0.1147, -0.0378] | [-0.1214, -0.0193] | 0.0096 | 0.173 | 0.0938 | 17% | -0.78 | **suggestive** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.1280 | [-0.1906, -0.0513] | [-0.1708, -0.0659] | 0.0002 | 0.0058 | 0.0312 | 0% | -1.61 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.2273 | [-0.3021, -0.1576] | [-0.2709, -0.1231] | 0.0002 | 0.0058 | 0.0312 | 0% | -2.63 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.2539 | [-0.4142, -0.1130] | [-0.5763, -0.0596] | 0.0002 | 0.0058 | 0.0625 | 17% | -0.65 | **real** |
| sar_missing_context vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0516 | [-0.0977, -0.0018] | [-0.0771, -0.0063] | 0.0102 | 0.173 | 0.0625 | 17% | -0.78 | **suggestive** |
| sar_missing_context vs baseline @ model [mIoU] | -0.0398 | [-0.0683, -0.0253] | [-0.0424, -0.0091] | 0.0004 | 0.0088 | 0.0625 | 17% | -1.49 | **real** |
| sar_missing_all vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.1301 | [-0.1951, -0.0514] | [-0.1834, -0.0695] | 0.0002 | 0.0058 | 0.0312 | 0% | -1.65 | **real** |
| sar_missing_all vs baseline @ model [mIoU] | -0.3316 | [-0.4082, -0.2238] | [-0.3648, -0.1603] | 0.0002 | 0.0058 | 0.0312 | 0% | -2.42 | **real** |
| sar_missing_all vs baseline @ fusion fill [psnr] | -0.2539 | [-0.4142, -0.1130] | [-0.5763, -0.0596] | 0.0002 | 0.0058 | 0.0625 | 17% | -0.65 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0100 | [-0.0275, +0.0075] | [-0.0171, +0.0043] | 0.24 | 0.878 | 0.531 | 17% | -0.22 | **noise** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0061 | [-0.0160, +0.0033] | [-0.0118, +0.0019] | 0.137 | 0.878 | 0.281 | 33% | -0.51 | **noise** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.0197 | [-0.0483, +0.0072] | [-0.0381, -0.0015] | 0.0238 | 0.286 | 0.156 | 17% | -0.28 | **suggestive** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0216 | [-0.0426, -0.0013] | [-0.0311, -0.0022] | 0.0172 | 0.272 | 0.156 | 17% | -0.74 | **suggestive** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0052 | [-0.0183, +0.0100] | [-0.0177, +0.0019] | 0.193 | 0.878 | 0.344 | 33% | -0.51 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0251 | [-0.0457, -0.0069] | [-0.0440, -0.0082] | 0.001 | 0.021 | 0.0625 | 17% | -0.51 | **negligible** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0116 | [-0.0338, +0.0081] | [-0.0287, -0.0003] | 0.0296 | 0.326 | 0.0938 | 17% | -0.74 | **suggestive** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0130 | [-0.0282, +0.0035] | [-0.0286, -0.0016] | 0.017 | 0.272 | 0.0938 | 17% | -0.87 | **suggestive** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.0322 | [-0.0620, -0.0038] | [-0.0583, -0.0067] | 0.0072 | 0.137 | 0.0938 | 17% | -0.44 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

