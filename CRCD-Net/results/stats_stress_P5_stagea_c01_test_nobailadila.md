### stress_P5_stagea_c01_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0001 | [-0.0007, +0.0010] | [-0.0009, +0.0003] | 0.874 | 1 | 1 | 50% | -0.04 | **noise** |
| sar_noise_0.5 vs baseline @ model [mIoU] | -0.0001 | [-0.0009, +0.0007] | [-0.0006, +0.0008] | 0.973 | 1 | 0.562 | 50% | +0.31 | **noise** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | +0.0013 | [-0.0017, +0.0046] | [-0.0029, +0.0062] | 0.609 | 1 | 0.656 | 67% | +0.17 | **noise** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0000 | [-0.0021, +0.0022] | [-0.0021, +0.0008] | 0.946 | 1 | 0.688 | 33% | -0.32 | **noise** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0011 | [-0.0007, +0.0026] | [-0.0011, +0.0026] | 0.221 | 1 | 0.25 | 83% | +0.46 | **noise** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | +0.0070 | [-0.0005, +0.0142] | [-0.0066, +0.0188] | 0.319 | 1 | 0.312 | 67% | +0.38 | **noise** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0025 | [-0.0046, +0.0100] | [-0.0041, +0.0068] | 0.447 | 1 | 0.875 | 67% | +0.08 | **noise** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0025 | [-0.0028, +0.0075] | [+0.0011, +0.0055] | 0.0072 | 0.13 | 0.0312 | 100% | +1.20 | **suggestive** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | +0.0050 | [-0.0124, +0.0229] | [-0.0230, +0.0325] | 0.751 | 1 | 0.75 | 50% | +0.12 | **noise** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0014 | [-0.0130, +0.0099] | [-0.0144, +0.0044] | 0.752 | 1 | 0.562 | 33% | -0.36 | **noise** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0039 | [-0.0067, +0.0137] | [-0.0046, +0.0095] | 0.165 | 1 | 0.219 | 67% | +0.58 | **noise** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0127 | [-0.0401, +0.0148] | [-0.0599, +0.0338] | 0.605 | 1 | 0.594 | 50% | -0.19 | **noise** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.3809 | [-0.4516, -0.2712] | [-0.4427, -0.1888] | 0.0002 | 0.0048 | 0.0312 | 0% | -1.23 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.4110 | [-0.4633, -0.3406] | [-0.4390, -0.2297] | 0.0002 | 0.0048 | 0.0312 | 0% | -1.56 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -0.9064 | [-1.5210, -0.3731] | [-2.1346, -0.0895] | 0.0062 | 0.118 | 0.125 | 33% | -0.64 | **suggestive** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0343 | [-0.0717, -0.0005] | [-0.0509, -0.0149] | 0.0002 | 0.0048 | 0.0625 | 0% | -1.03 | **real** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0142 | [-0.0338, +0.0077] | [-0.0279, -0.0005] | 0.0368 | 0.626 | 0.0312 | 0% | -1.55 | **suggestive** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.0716 | [-0.2226, +0.0658] | [-0.2352, +0.0864] | 0.412 | 1 | 0.562 | 33% | -0.20 | **noise** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0176 | [-0.0884, +0.0504] | [-0.0764, +0.0054] | 0.186 | 1 | 0.625 | 20% | -0.41 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0070 | [-0.0536, +0.0321] | [-0.0418, +0.0082] | 0.369 | 1 | 0.75 | 60% | -0.35 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0629 | [-0.1191, -0.0114] | [-0.0969, -0.0289] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.50 | **negligible** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0205 | [-0.0616, +0.0201] | [-0.0487, -0.0005] | 0.0472 | 0.708 | 0.625 | 20% | -0.16 | **suggestive** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0182 | [-0.0673, +0.0256] | [-0.0409, -0.0004] | 0.0422 | 0.675 | 0.188 | 20% | -0.72 | **suggestive** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.1501 | [-0.3091, -0.0284] | [-0.2522, -0.0635] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.45 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

