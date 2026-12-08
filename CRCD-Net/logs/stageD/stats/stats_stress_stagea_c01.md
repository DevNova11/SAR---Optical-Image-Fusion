### stress_stagea_c01.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0005 | [+0.0001, +0.0009] | [+0.0001, +0.0012] | 0.0278 | 0.389 | 0.188 | 67% | +0.70 | **suggestive** |
| sar_noise_0.5 vs baseline @ model [mIoU] | +0.0006 | [+0.0002, +0.0010] | [-0.0001, +0.0008] | 0.067 | 0.737 | 0.594 | 50% | +0.23 | **suggestive** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | +0.0011 | [-0.0026, +0.0046] | [-0.0046, +0.0065] | 0.69 | 1 | 0.812 | 50% | +0.12 | **noise** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0017 | [+0.0005, +0.0029] | [+0.0002, +0.0032] | 0.018 | 0.27 | 0.0938 | 83% | +1.01 | **suggestive** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0017 | [+0.0001, +0.0030] | [-0.0006, +0.0029] | 0.14 | 1 | 0.562 | 67% | +0.25 | **suggestive** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | +0.0028 | [-0.0049, +0.0103] | [-0.0084, +0.0145] | 0.65 | 1 | 0.688 | 50% | +0.15 | **noise** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0052 | [+0.0024, +0.0077] | [+0.0012, +0.0091] | 0.0006 | 0.0102 | 0.0625 | 83% | +1.01 | **negligible** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0048 | [+0.0021, +0.0073] | [+0.0002, +0.0077] | 0.0366 | 0.476 | 0.469 | 83% | +0.33 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0047 | [-0.0259, +0.0136] | [-0.0310, +0.0212] | 0.751 | 1 | 0.75 | 50% | -0.09 | **noise** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0085 | [+0.0038, +0.0128] | [+0.0026, +0.0135] | 0.0002 | 0.0048 | 0.0625 | 83% | +1.38 | **negligible** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0115 | [+0.0059, +0.0161] | [+0.0026, +0.0172] | 0.0002 | 0.0048 | 0.0312 | 100% | +1.18 | **real** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0272 | [-0.0608, +0.0017] | [-0.0691, +0.0119] | 0.194 | 1 | 0.375 | 50% | -0.34 | **noise** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.3255 | [-0.3657, -0.2740] | [-0.3474, -0.1827] | 0.0002 | 0.0048 | 0.0625 | 17% | -1.31 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.2230 | [-0.2708, -0.1783] | [-0.2580, -0.1211] | 0.0002 | 0.0048 | 0.0312 | 0% | -1.92 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.8191 | [-1.2845, -0.4236] | [-1.7721, -0.2459] | 0.0002 | 0.0048 | 0.0312 | 0% | -0.74 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0020 | [-0.0143, +0.0094] | [-0.0071, +0.0141] | 0.56 | 1 | 0.875 | 50% | -0.06 | **noise** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0122 | [-0.0224, -0.0041] | [-0.0227, -0.0045] | 0.0002 | 0.0048 | 0.0312 | 0% | -0.82 | **real** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.1160 | [-0.2001, -0.0395] | [-0.2160, -0.0355] | 0.0002 | 0.0048 | 0.0312 | 0% | -0.56 | **real** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0006 | [-0.0154, +0.0125] | [-0.0233, +0.0043] | 0.836 | 1 | 0.469 | 50% | -0.44 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0073 | [-0.0224, +0.0063] | [-0.0257, +0.0039] | 0.393 | 1 | 0.219 | 33% | -0.64 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0581 | [-0.1368, +0.0158] | [-0.1217, +0.0018] | 0.0576 | 0.691 | 0.188 | 33% | -0.30 | **noise** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0076 | [-0.0270, +0.0106] | [-0.0533, +0.0048] | 0.279 | 1 | 0.125 | 17% | -0.64 | **noise** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0097 | [-0.0289, +0.0086] | [-0.0316, -0.0014] | 0.0058 | 0.0928 | 0.0312 | 0% | -0.97 | **suggestive** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.1126 | [-0.2382, +0.0110] | [-0.2566, +0.0323] | 0.131 | 1 | 0.219 | 33% | -0.36 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

