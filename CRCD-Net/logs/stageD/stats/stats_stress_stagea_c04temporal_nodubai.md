### stress_stagea_c04temporal.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0002 | [-0.0006, +0.0001] | [-0.0011, +0.0002] | 0.249 | 1 | 0.312 | 20% | -0.54 | **noise** |
| sar_noise_0.5 vs baseline @ model [mIoU] | +0.0002 | [-0.0003, +0.0006] | [-0.0009, +0.0005] | 0.797 | 1 | 0.75 | 60% | -0.17 | **noise** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | +0.0018 | [-0.0027, +0.0058] | [-0.0047, +0.0082] | 0.628 | 1 | 0.688 | 60% | +0.18 | **noise** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0000 | [-0.0007, +0.0005] | [-0.0009, +0.0001] | 0.222 | 1 | 0.0625 | 0% | -2.21 | **noise** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0008 | [-0.0003, +0.0016] | [-0.0017, +0.0014] | 0.313 | 1 | 0.625 | 60% | +0.13 | **noise** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | +0.0050 | [-0.0041, +0.0133] | [-0.0079, +0.0175] | 0.483 | 1 | 0.562 | 60% | +0.24 | **noise** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0021 | [-0.0035, -0.0011] | [-0.0056, -0.0012] | 0.0014 | 0.0294 | 0.125 | 20% | -1.13 | **negligible** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0031 | [+0.0008, +0.0052] | [-0.0013, +0.0064] | 0.138 | 1 | 0.438 | 60% | +0.39 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0011 | [-0.0264, +0.0201] | [-0.0326, +0.0288] | 0.925 | 1 | 1 | 60% | -0.02 | **noise** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0051 | [-0.0085, -0.0019] | [-0.0122, +0.0002] | 0.0774 | 1 | 0.25 | 40% | -0.76 | **suggestive** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0041 | [-0.0002, +0.0079] | [-0.0022, +0.0098] | 0.365 | 1 | 0.438 | 60% | +0.43 | **noise** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0249 | [-0.0651, +0.0092] | [-0.0755, +0.0216] | 0.306 | 1 | 0.5 | 60% | -0.29 | **noise** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.1392 | [-0.1652, -0.1041] | [-0.2090, -0.0720] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.79 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.1453 | [-0.1852, -0.1104] | [-0.2391, -0.0807] | 0.0002 | 0.0058 | 0.0625 | 0% | -2.00 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.8387 | [-1.3788, -0.3886] | [-1.9823, -0.2069] | 0.0002 | 0.0058 | 0.0625 | 0% | -0.70 | **real** |
| sar_missing_context vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0451 | [-0.0636, -0.0191] | [-0.0735, -0.0042] | 0.0164 | 0.312 | 0.125 | 20% | -0.68 | **suggestive** |
| sar_missing_context vs baseline @ model [mIoU] | -0.0135 | [-0.0248, -0.0006] | [-0.0192, -0.0014] | 0.0048 | 0.096 | 0.25 | 40% | -0.90 | **suggestive** |
| sar_missing_all vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.1453 | [-0.1700, -0.1145] | [-0.2101, -0.0835] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.90 | **real** |
| sar_missing_all vs baseline @ model [mIoU] | -0.1730 | [-0.2263, -0.1240] | [-0.3064, -0.0892] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.98 | **real** |
| sar_missing_all vs baseline @ fusion fill [psnr] | -0.8387 | [-1.3788, -0.3886] | [-1.9823, -0.2069] | 0.0002 | 0.0058 | 0.0625 | 0% | -0.70 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0018 | [-0.0148, +0.0111] | [-0.0102, +0.0084] | 0.577 | 1 | 0.812 | 20% | -0.06 | **noise** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0072 | [-0.0187, +0.0037] | [-0.0167, -0.0021] | 0.0216 | 0.389 | 0.25 | 40% | -0.72 | **suggestive** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.1203 | [-0.2207, -0.0325] | [-0.2411, -0.0217] | 0.0002 | 0.0058 | 0.0625 | 0% | -0.55 | **real** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0078 | [-0.0202, +0.0056] | [-0.0321, +0.0008] | 0.0744 | 1 | 0.312 | 20% | -0.60 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0060 | [-0.0194, +0.0069] | [-0.0300, +0.0020] | 0.166 | 1 | 0.375 | 40% | -0.60 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0653 | [-0.1435, +0.0089] | [-0.1372, +0.0066] | 0.087 | 1 | 0.25 | 40% | -0.37 | **noise** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0092 | [-0.0255, +0.0052] | [-0.0367, +0.0009] | 0.09 | 1 | 0.188 | 20% | -0.73 | **noise** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0145 | [-0.0336, +0.0049] | [-0.0471, -0.0048] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.07 | **real** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.1498 | [-0.2749, -0.0310] | [-0.2991, +0.0145] | 0.0576 | 0.979 | 0.188 | 20% | -0.52 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

