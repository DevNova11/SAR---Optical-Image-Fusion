### stress_stagea_c04temporal.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0002 | [-0.0005, +0.0002] | [-0.0006, +0.0001] | 0.125 | 1 | 0.281 | 17% | -0.49 | **noise** |
| sar_noise_0.5 vs baseline @ model [mIoU] | +0.0002 | [-0.0002, +0.0006] | [-0.0006, +0.0005] | 0.606 | 1 | 0.781 | 67% | -0.13 | **noise** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | +0.0011 | [-0.0026, +0.0046] | [-0.0046, +0.0065] | 0.69 | 1 | 0.812 | 50% | +0.12 | **noise** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0002 | [-0.0010, +0.0006] | [-0.0008, +0.0000] | 0.0958 | 1 | 0.0312 | 0% | -2.15 | **noise** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0010 | [-0.0000, +0.0020] | [-0.0007, +0.0018] | 0.217 | 1 | 0.562 | 67% | +0.19 | **noise** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | +0.0028 | [-0.0049, +0.0103] | [-0.0084, +0.0145] | 0.65 | 1 | 0.688 | 50% | +0.15 | **noise** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0021 | [-0.0042, +0.0001] | [-0.0047, -0.0011] | 0.0002 | 0.0058 | 0.0625 | 17% | -1.05 | **negligible** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0031 | [+0.0004, +0.0058] | [-0.0015, +0.0064] | 0.195 | 1 | 0.375 | 67% | +0.43 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | -0.0047 | [-0.0259, +0.0136] | [-0.0310, +0.0212] | 0.751 | 1 | 0.75 | 50% | -0.09 | **noise** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0061 | [-0.0105, -0.0011] | [-0.0104, -0.0011] | 0.0196 | 0.333 | 0.188 | 33% | -0.78 | **suggestive** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0046 | [-0.0003, +0.0095] | [-0.0029, +0.0104] | 0.399 | 1 | 0.344 | 67% | +0.51 | **noise** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0272 | [-0.0608, +0.0017] | [-0.0691, +0.0119] | 0.194 | 1 | 0.375 | 50% | -0.34 | **noise** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.1280 | [-0.1906, -0.0513] | [-0.1708, -0.0659] | 0.0002 | 0.0058 | 0.0312 | 0% | -1.61 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.1646 | [-0.2217, -0.1104] | [-0.2238, -0.0933] | 0.0002 | 0.0058 | 0.0312 | 0% | -2.04 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.8191 | [-1.2845, -0.4236] | [-1.7721, -0.2459] | 0.0002 | 0.0058 | 0.0312 | 0% | -0.74 | **real** |
| sar_missing_context vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0516 | [-0.0977, -0.0018] | [-0.0771, -0.0063] | 0.0102 | 0.194 | 0.0625 | 17% | -0.78 | **suggestive** |
| sar_missing_context vs baseline @ model [mIoU] | -0.0341 | [-0.0596, -0.0202] | [-0.0396, -0.0037] | 0.003 | 0.063 | 0.125 | 33% | -1.07 | **suggestive** |
| sar_missing_all vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.1301 | [-0.1951, -0.0514] | [-0.1834, -0.0695] | 0.0002 | 0.0058 | 0.0312 | 0% | -1.65 | **real** |
| sar_missing_all vs baseline @ model [mIoU] | -0.2531 | [-0.3193, -0.1840] | [-0.3005, -0.1183] | 0.0002 | 0.0058 | 0.0312 | 0% | -2.23 | **real** |
| sar_missing_all vs baseline @ fusion fill [psnr] | -0.8191 | [-1.2845, -0.4236] | [-1.7721, -0.2459] | 0.0002 | 0.0058 | 0.0312 | 0% | -0.74 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0100 | [-0.0275, +0.0075] | [-0.0171, +0.0043] | 0.24 | 1 | 0.531 | 17% | -0.22 | **noise** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0136 | [-0.0300, +0.0002] | [-0.0185, -0.0038] | 0.0036 | 0.072 | 0.125 | 33% | -0.85 | **suggestive** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.1160 | [-0.2001, -0.0395] | [-0.2160, -0.0355] | 0.0002 | 0.0058 | 0.0312 | 0% | -0.56 | **real** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0216 | [-0.0426, -0.0013] | [-0.0311, -0.0022] | 0.0172 | 0.31 | 0.156 | 17% | -0.74 | **suggestive** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0129 | [-0.0530, +0.0217] | [-0.0238, -0.0005] | 0.0422 | 0.633 | 0.188 | 33% | -0.69 | **suggestive** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0581 | [-0.1368, +0.0158] | [-0.1217, +0.0018] | 0.0576 | 0.806 | 0.188 | 33% | -0.30 | **noise** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0116 | [-0.0338, +0.0081] | [-0.0287, -0.0003] | 0.0296 | 0.474 | 0.0938 | 17% | -0.74 | **suggestive** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0077 | [-0.0417, +0.0296] | [-0.0391, +0.0005] | 0.072 | 0.936 | 0.0938 | 17% | -0.84 | **noise** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.1126 | [-0.2382, +0.0110] | [-0.2566, +0.0323] | 0.131 | 1 | 0.219 | 33% | -0.36 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

