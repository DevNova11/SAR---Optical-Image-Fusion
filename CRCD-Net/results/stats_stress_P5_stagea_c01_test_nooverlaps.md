### stress_P5_stagea_c01_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| sar_noise_0.5 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0001 | [-0.0007, +0.0010] | [-0.0011, +0.0003] | 0.679 | 1 | 0.625 | 60% | +0.21 | **noise** |
| sar_noise_0.5 vs baseline @ model [mIoU] | -0.0003 | [-0.0011, +0.0005] | [-0.0008, +0.0003] | 0.303 | 1 | 0.938 | 40% | -0.02 | **noise** |
| sar_noise_0.5 vs baseline @ fusion fill [psnr] | +0.0013 | [-0.0020, +0.0049] | [-0.0035, +0.0070] | 0.686 | 1 | 0.688 | 60% | +0.16 | **noise** |
| sar_noise_1 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0001 | [-0.0020, +0.0024] | [-0.0019, +0.0011] | 0.748 | 1 | 0.875 | 40% | -0.27 | **noise** |
| sar_noise_1 vs baseline @ model [mIoU] | +0.0009 | [-0.0011, +0.0024] | [-0.0014, +0.0022] | 0.348 | 1 | 0.438 | 80% | +0.30 | **noise** |
| sar_noise_1 vs baseline @ fusion fill [psnr] | +0.0077 | [-0.0004, +0.0156] | [-0.0061, +0.0212] | 0.288 | 1 | 0.312 | 80% | +0.41 | **noise** |
| sar_noise_2 vs baseline @ cloud_masked_sar_fallback [mIoU] | +0.0023 | [-0.0050, +0.0101] | [-0.0053, +0.0076] | 0.522 | 1 | 1 | 60% | -0.04 | **noise** |
| sar_noise_2 vs baseline @ model [mIoU] | +0.0019 | [-0.0035, +0.0068] | [+0.0009, +0.0038] | 0.0028 | 0.0448 | 0.0625 | 100% | +1.07 | **negligible** |
| sar_noise_2 vs baseline @ fusion fill [psnr] | +0.0061 | [-0.0125, +0.0257] | [-0.0248, +0.0371] | 0.709 | 1 | 0.75 | 60% | +0.13 | **noise** |
| sar_noise_3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0007 | [-0.0126, +0.0109] | [-0.0119, +0.0048] | 0.946 | 1 | 0.875 | 40% | -0.29 | **noise** |
| sar_noise_3 vs baseline @ model [mIoU] | +0.0033 | [-0.0080, +0.0131] | [-0.0068, +0.0082] | 0.551 | 1 | 0.438 | 60% | +0.43 | **noise** |
| sar_noise_3 vs baseline @ fusion fill [psnr] | -0.0112 | [-0.0408, +0.0193] | [-0.0628, +0.0404] | 0.689 | 1 | 0.75 | 60% | -0.16 | **noise** |
| sar_missing_current vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.3624 | [-0.4276, -0.2472] | [-0.3718, -0.1676] | 0.0002 | 0.0048 | 0.0625 | 0% | -1.67 | **real** |
| sar_missing_current vs baseline @ model [mIoU] | -0.4281 | [-0.4801, -0.3536] | [-0.4431, -0.1914] | 0.0002 | 0.0048 | 0.0625 | 0% | -1.40 | **real** |
| sar_missing_current vs baseline @ fusion fill [psnr] | -1.0050 | [-1.6440, -0.4350] | [-2.3626, -0.1359] | 0.0004 | 0.0076 | 0.125 | 20% | -0.70 | **real** |
| sar_shift_r1 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0320 | [-0.0684, +0.0020] | [-0.0665, -0.0133] | 0.0014 | 0.0252 | 0.125 | 0% | -1.04 | **real** |
| sar_shift_r1 vs baseline @ model [mIoU] | -0.0156 | [-0.0357, +0.0077] | [-0.0285, -0.0074] | 0.0002 | 0.0048 | 0.0625 | 0% | -1.64 | **real** |
| sar_shift_r1 vs baseline @ fusion fill [psnr] | -0.1123 | [-0.2743, +0.0261] | [-0.2779, -0.0133] | 0.0014 | 0.0252 | 0.125 | 20% | -0.33 | **real** |
| sar_shift_r2 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0176 | [-0.0884, +0.0504] | [-0.0764, +0.0054] | 0.186 | 1 | 0.625 | 20% | -0.41 | **noise** |
| sar_shift_r2 vs baseline @ model [mIoU] | -0.0070 | [-0.0536, +0.0321] | [-0.0418, +0.0082] | 0.369 | 1 | 0.75 | 60% | -0.35 | **noise** |
| sar_shift_r2 vs baseline @ fusion fill [psnr] | -0.0629 | [-0.1191, -0.0114] | [-0.0969, -0.0289] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.50 | **negligible** |
| sar_shift_r3 vs baseline @ cloud_masked_sar_fallback [mIoU] | -0.0205 | [-0.0616, +0.0201] | [-0.0487, -0.0005] | 0.0472 | 0.661 | 0.625 | 20% | -0.16 | **suggestive** |
| sar_shift_r3 vs baseline @ model [mIoU] | -0.0182 | [-0.0673, +0.0256] | [-0.0409, -0.0004] | 0.0422 | 0.633 | 0.188 | 20% | -0.72 | **suggestive** |
| sar_shift_r3 vs baseline @ fusion fill [psnr] | -0.1501 | [-0.3091, -0.0284] | [-0.2522, -0.0635] | 0.0002 | 0.0048 | 0.0625 | 0% | -0.45 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

