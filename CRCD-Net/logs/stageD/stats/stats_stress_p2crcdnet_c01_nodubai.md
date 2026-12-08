### stress_p2crcdnet_c01.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0008 | [+0.0002, +0.0013] | [+0.0002, +0.0015] | 0.0198 | 0.297 | 0.188 | 80% | +0.81 | **suggestive** |
| sar_noise_0.5 vs baseline @ model [mIoU] | +0.0016 | [-0.0006, +0.0040] | [-0.0005, +0.0036] | 0.603 | 1 | 0.312 | 80% | +0.51 | **noise** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | -0.0054 | [-0.0107, -0.0008] | [-0.0136, +0.0010] | 0.136 | 1 | 0.312 | 40% | -0.46 | **suggestive** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0025 | [+0.0012, +0.0038] | [+0.0013, +0.0037] | 0.0002 | 0.0048 | 0.0625 | 100% | +1.52 | **negligible** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0040 | [-0.0005, +0.0087] | [-0.0008, +0.0088] | 0.223 | 1 | 0.375 | 60% | +0.52 | **noise** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | -0.0186 | [-0.0346, -0.0045] | [-0.0437, +0.0000] | 0.0514 | 0.565 | 0.25 | 40% | -0.53 | **suggestive** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0070 | [+0.0040, +0.0096] | [+0.0035, +0.0104] | 0.0002 | 0.0048 | 0.0625 | 100% | +1.50 | **negligible** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0099 | [-0.0028, +0.0240] | [-0.0037, +0.0194] | 0.224 | 1 | 0.688 | 60% | +0.36 | **noise** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0474 | [-0.0775, -0.0196] | [-0.0954, -0.0063] | 0.0212 | 0.297 | 0.188 | 20% | -0.70 | **suggestive** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0101 | [+0.0049, +0.0148] | [+0.0043, +0.0142] | 0.0002 | 0.0048 | 0.0625 | 100% | +2.38 | **real** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0115 | [-0.0062, +0.0333] | [-0.0022, +0.0191] | 0.126 | 1 | 0.5 | 40% | +0.66 | **noise** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0655 | [-0.1049, -0.0260] | [-0.1168, -0.0038] | 0.028 | 0.336 | 0.188 | 20% | -0.70 | **suggestive** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.3448 | [-0.3658, -0.2970] | [-0.3475, -0.1309] | 0.0014 | 0.0238 | 0.125 | 20% | -1.14 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.1677 | [-0.2050, -0.1237] | [-0.1906, -0.0731] | 0.0002 | 0.0048 | 0.0625 | 0% | -2.62 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.3070 | [-0.4844, -0.1496] | [-0.6715, -0.1011] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.77 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0040 | [-0.0194, +0.0136] | [-0.0090, +0.0167] | 0.524 | 1 | 0.812 | 40% | -0.11 | **noise** |
| sar_shift_r1 vs baseline @ model [mIoU] | +0.0179 | [-0.0176, +0.0595] | [-0.0086, +0.0340] | 0.66 | 1 | 1 | 20% | +0.13 | **noise** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.0235 | [-0.0565, +0.0070] | [-0.0451, -0.0020] | 0.0238 | 0.309 | 0.188 | 20% | -0.31 | **suggestive** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0045 | [-0.0197, +0.0124] | [-0.0570, +0.0042] | 0.243 | 1 | 0.438 | 40% | -0.54 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | +0.0001 | [-0.0187, +0.0139] | [-0.0156, +0.0094] | 0.921 | 1 | 0.625 | 40% | -0.34 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0295 | [-0.0529, -0.0093] | [-0.0488, -0.0100] | 0.0006 | 0.0108 | 0.125 | 20% | -0.57 | **negligible** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0207 | [-0.0401, -0.0022] | [-0.0835, -0.0074] | 0.0024 | 0.0384 | 0.0625 | 0% | -0.80 | **real** |
| sar_shift_r3 vs baseline @ model [mIoU] | +0.0144 | [-0.0190, +0.0535] | [-0.0159, +0.0259] | 0.67 | 1 | 0.562 | 20% | -0.20 | **noise** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.0423 | [-0.0741, -0.0111] | [-0.0666, -0.0212] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.57 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

