### stress_stagea_c01.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0008 | [+0.0002, +0.0013] | [+0.0002, +0.0015] | 0.0198 | 0.257 | 0.188 | 80% | +0.81 | **suggestive** |
| sar_noise_0.5 vs baseline @ model [mIoU] | +0.0006 | [+0.0002, +0.0010] | [-0.0007, +0.0008] | 0.164 | 1 | 0.688 | 40% | +0.21 | **suggestive** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | +0.0018 | [-0.0027, +0.0058] | [-0.0047, +0.0082] | 0.628 | 1 | 0.688 | 60% | +0.18 | **noise** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0025 | [+0.0012, +0.0038] | [+0.0013, +0.0037] | 0.0002 | 0.0048 | 0.0625 | 100% | +1.52 | **negligible** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0019 | [+0.0004, +0.0031] | [-0.0012, +0.0032] | 0.15 | 1 | 0.75 | 60% | +0.23 | **suggestive** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | +0.0050 | [-0.0041, +0.0133] | [-0.0079, +0.0175] | 0.483 | 1 | 0.562 | 60% | +0.24 | **noise** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0070 | [+0.0040, +0.0096] | [+0.0035, +0.0104] | 0.0002 | 0.0048 | 0.0625 | 100% | +1.50 | **negligible** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0056 | [+0.0026, +0.0078] | [-0.0043, +0.0086] | 0.131 | 1 | 0.5 | 80% | +0.32 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0011 | [-0.0264, +0.0201] | [-0.0326, +0.0288] | 0.925 | 1 | 1 | 60% | -0.02 | **noise** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0101 | [+0.0049, +0.0148] | [+0.0043, +0.0142] | 0.0002 | 0.0048 | 0.0625 | 100% | +2.38 | **real** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0131 | [+0.0077, +0.0169] | [+0.0026, +0.0182] | 0.0002 | 0.0048 | 0.0625 | 100% | +1.30 | **real** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0249 | [-0.0651, +0.0092] | [-0.0755, +0.0216] | 0.306 | 1 | 0.5 | 60% | -0.29 | **noise** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.3448 | [-0.3658, -0.2970] | [-0.3475, -0.1309] | 0.0014 | 0.0224 | 0.125 | 20% | -1.14 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.1834 | [-0.2157, -0.1470] | [-0.2175, -0.0837] | 0.0002 | 0.0048 | 0.0625 | 0% | -1.78 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.8387 | [-1.3788, -0.3886] | [-1.9823, -0.2069] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.70 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0040 | [-0.0194, +0.0136] | [-0.0090, +0.0167] | 0.524 | 1 | 0.812 | 40% | -0.11 | **noise** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0107 | [-0.0232, +0.0000] | [-0.0259, -0.0044] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.83 | **real** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.1203 | [-0.2207, -0.0325] | [-0.2411, -0.0217] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.55 | **real** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0045 | [-0.0197, +0.0124] | [-0.0570, +0.0042] | 0.243 | 1 | 0.438 | 40% | -0.54 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0100 | [-0.0256, +0.0045] | [-0.0304, +0.0095] | 0.302 | 1 | 0.188 | 20% | -0.78 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0653 | [-0.1435, +0.0089] | [-0.1372, +0.0066] | 0.087 | 0.957 | 0.25 | 40% | -0.37 | **noise** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0207 | [-0.0401, -0.0022] | [-0.0835, -0.0074] | 0.0024 | 0.036 | 0.0625 | 0% | -0.80 | **real** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0135 | [-0.0347, +0.0069] | [-0.0377, -0.0016] | 0.013 | 0.182 | 0.0625 | 0% | -1.17 | **suggestive** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.1498 | [-0.2749, -0.0310] | [-0.2991, +0.0145] | 0.0576 | 0.691 | 0.188 | 20% | -0.52 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

