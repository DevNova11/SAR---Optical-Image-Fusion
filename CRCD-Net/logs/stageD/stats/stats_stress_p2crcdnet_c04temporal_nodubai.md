### stress_p2crcdnet_c04temporal.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0002 | [-0.0006, +0.0001] | [-0.0011, +0.0002] | 0.249 | 1 | 0.312 | 20% | -0.54 | **noise** |
| sar_noise_0.5 vs baseline @ model [mIoU] | -0.0028 | [-0.0038, -0.0015] | [-0.0041, -0.0011] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.54 | **negligible** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | -0.0054 | [-0.0107, -0.0008] | [-0.0136, +0.0010] | 0.136 | 0.818 | 0.312 | 40% | -0.46 | **suggestive** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0000 | [-0.0007, +0.0005] | [-0.0009, +0.0001] | 0.222 | 1 | 0.0625 | 0% | -2.21 | **noise** |
| sar_noise_1 vs baseline @ model [mIoU] | -0.0065 | [-0.0089, -0.0033] | [-0.0092, -0.0020] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.47 | **negligible** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | -0.0186 | [-0.0346, -0.0045] | [-0.0437, +0.0000] | 0.0514 | 0.565 | 0.25 | 40% | -0.53 | **suggestive** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0021 | [-0.0035, -0.0011] | [-0.0056, -0.0012] | 0.0014 | 0.0252 | 0.125 | 20% | -1.13 | **negligible** |
| sar_noise_2 vs baseline @ model [mIoU] | -0.0099 | [-0.0131, -0.0052] | [-0.0135, -0.0032] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.35 | **negligible** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0474 | [-0.0775, -0.0196] | [-0.0954, -0.0063] | 0.0212 | 0.318 | 0.188 | 20% | -0.70 | **suggestive** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0051 | [-0.0085, -0.0019] | [-0.0122, +0.0002] | 0.0774 | 0.744 | 0.25 | 40% | -0.76 | **suggestive** |
| sar_noise_3 vs baseline @ model [mIoU] | -0.0057 | [-0.0097, -0.0017] | [-0.0090, -0.0012] | 0.024 | 0.333 | 0.125 | 20% | -0.93 | **suggestive** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0655 | [-0.1049, -0.0260] | [-0.1168, -0.0038] | 0.028 | 0.336 | 0.188 | 20% | -0.70 | **suggestive** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.1392 | [-0.1652, -0.1041] | [-0.2090, -0.0720] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.79 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.1630 | [-0.1998, -0.1285] | [-0.2280, -0.1081] | 0.0002 | 0.0058 | 0.0625 | 0% | -2.33 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.3070 | [-0.4844, -0.1496] | [-0.6715, -0.1011] | 0.0002 | 0.0058 | 0.0625 | 0% | -0.77 | **real** |
| sar_missing_context vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0451 | [-0.0636, -0.0191] | [-0.0735, -0.0042] | 0.0164 | 0.262 | 0.125 | 20% | -0.68 | **suggestive** |
| sar_missing_context vs baseline @ model [mIoU] | -0.0215 | [-0.0321, -0.0107] | [-0.0314, -0.0030] | 0.005 | 0.085 | 0.125 | 20% | -1.30 | **suggestive** |
| sar_missing_all vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.1453 | [-0.1700, -0.1145] | [-0.2101, -0.0835] | 0.0002 | 0.0058 | 0.0625 | 0% | -1.90 | **real** |
| sar_missing_all vs baseline @ model [mIoU] | -0.2092 | [-0.2512, -0.1637] | [-0.2975, -0.1313] | 0.0002 | 0.0058 | 0.0625 | 0% | -2.15 | **real** |
| sar_missing_all vs baseline @ fusion fill [psnr] | -0.3070 | [-0.4844, -0.1496] | [-0.6715, -0.1011] | 0.0002 | 0.0058 | 0.0625 | 0% | -0.77 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0018 | [-0.0148, +0.0111] | [-0.0102, +0.0084] | 0.577 | 1 | 0.812 | 20% | -0.06 | **noise** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0027 | [-0.0128, +0.0071] | [-0.0133, +0.0038] | 0.277 | 1 | 0.375 | 40% | -0.45 | **noise** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.0235 | [-0.0565, +0.0070] | [-0.0451, -0.0020] | 0.0238 | 0.333 | 0.188 | 20% | -0.31 | **suggestive** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0078 | [-0.0202, +0.0056] | [-0.0321, +0.0008] | 0.0744 | 0.744 | 0.312 | 20% | -0.60 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0059 | [-0.0182, +0.0072] | [-0.0220, +0.0028] | 0.277 | 1 | 0.375 | 40% | -0.55 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0295 | [-0.0529, -0.0093] | [-0.0488, -0.0100] | 0.0006 | 0.0114 | 0.125 | 20% | -0.57 | **negligible** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0092 | [-0.0255, +0.0052] | [-0.0367, +0.0009] | 0.09 | 0.744 | 0.188 | 20% | -0.73 | **noise** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0113 | [-0.0274, +0.0060] | [-0.0354, +0.0007] | 0.0782 | 0.744 | 0.188 | 20% | -0.89 | **noise** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.0423 | [-0.0741, -0.0111] | [-0.0666, -0.0212] | 0.0002 | 0.0058 | 0.0625 | 0% | -0.57 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

