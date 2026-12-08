### classifier_benchmark_P5_stagea_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0209 | [-0.0629, +0.0174] | [-0.0489, +0.0411] | 0.685 | 1 | 0.281 | 67% | +0.51 | **noise** |
| c03_p2_focal vs c01_p2_saropt @ true | +0.0032 | [-0.0084, +0.0139] | [-0.0109, +0.0196] | 0.479 | 1 | 0.75 | 67% | +0.16 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ true | -0.0436 | [-0.0671, -0.0150] | [-0.0642, +0.0330] | 0.153 | 1 | 0.812 | 50% | -0.11 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0269 | [+0.0053, +0.0622] | [+0.0164, +0.0976] | 0.0002 | 0.0104 | 0.0312 | 100% | +1.24 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0512 | [-0.0815, -0.0131] | [-0.0870, +0.0405] | 0.236 | 1 | 0.844 | 50% | -0.05 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0396 | [-0.0521, -0.0261] | [-0.0668, -0.0080] | 0.0092 | 0.331 | 0.0938 | 17% | -0.77 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0483 | [-0.0613, -0.0345] | [-0.0749, -0.0148] | 0.002 | 0.078 | 0.0625 | 17% | -0.86 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2871 | [-0.3557, -0.1848] | [-0.3124, -0.0786] | 0.0036 | 0.137 | 0.0312 | 0% | -1.21 | **suggestive** |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0995 | [-0.1548, -0.0406] | [-0.1848, +0.0104] | 0.172 | 1 | 0.344 | 33% | -0.53 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.0111 | [-0.0231, +0.0664] | [-0.0219, +0.1169] | 0.442 | 1 | 0.0625 | 83% | +1.85 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0491 | [+0.0199, +0.0763] | [+0.0162, +0.0707] | 0.0002 | 0.0104 | 0.0625 | 83% | +0.82 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.0664 | [+0.0332, +0.1173] | [+0.0194, +0.1591] | 0.0038 | 0.141 | 0.0625 | 83% | +1.71 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.1051 | [-0.1578, -0.0543] | [-0.1811, -0.0343] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.06 | **real** |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.1285 | [-0.1815, -0.0750] | [-0.2036, -0.0456] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.15 | **real** |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1853 | [-0.2311, -0.1377] | [-0.1949, -0.0993] | 0.0002 | 0.0104 | 0.0312 | 0% | -0.85 | **real** |
| c03_p2_focal vs c01_p2_saropt @ gaussian | -0.0147 | [-0.0355, -0.0010] | [-0.0225, +0.0031] | 0.189 | 1 | 0.875 | 50% | -0.07 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.0148 | [-0.0109, +0.0485] | [-0.0179, +0.0851] | 0.284 | 1 | 0.0625 | 83% | +1.04 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0835 | [-0.1165, -0.0466] | [-0.1141, -0.0141] | 0.0128 | 0.435 | 0.156 | 33% | -0.55 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0328 | [-0.0034, +0.0751] | [-0.0023, +0.0970] | 0.0746 | 1 | 0.0312 | 100% | +1.52 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | -0.0007 | [-0.0434, +0.0403] | [-0.0650, +0.0647] | 0.749 | 1 | 0.188 | 67% | +0.70 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | -0.0152 | [-0.0565, +0.0231] | [-0.0770, +0.0451] | 0.981 | 1 | 0.219 | 67% | +0.61 | **noise** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.1070 | [-0.1452, -0.0718] | [-0.1295, -0.0347] | 0.0002 | 0.0104 | 0.0312 | 0% | -0.71 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0058 | [-0.0215, +0.0057] | [-0.0147, +0.0069] | 0.596 | 1 | 0.844 | 50% | -0.11 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0105 | [-0.0301, +0.0176] | [-0.0311, +0.0485] | 0.728 | 1 | 0.0625 | 83% | +0.98 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0631 | [-0.0913, -0.0324] | [-0.0976, -0.0002] | 0.047 | 1 | 0.125 | 17% | -0.57 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0209 | [-0.0113, +0.0588] | [-0.0131, +0.0803] | 0.151 | 1 | 0.0312 | 100% | +1.60 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0100 | [-0.0472, +0.0222] | [-0.0682, +0.0430] | 0.959 | 1 | 0.156 | 67% | +0.73 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0245 | [-0.0621, +0.0079] | [-0.0818, +0.0247] | 0.615 | 1 | 0.25 | 67% | +0.56 | **noise** |
| nofill vs gaussian @ c01_p2_saropt | -0.0367 | [-0.0836, +0.0108] | [-0.0877, +0.0805] | 0.667 | 1 | 0.156 | 83% | +0.74 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c01_p2_saropt | +0.0284 | [+0.0158, +0.0437] | [+0.0040, +0.0592] | 0.0174 | 0.574 | 0.188 | 67% | +0.75 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c01_p2_saropt | -0.0651 | [-0.1070, -0.0240] | [-0.1021, +0.0325] | 0.348 | 1 | 0.375 | 67% | +0.40 | **suggestive** |
| nofill vs gaussian @ c02_p2_optonly | -0.1385 | [-0.2118, -0.0423] | [-0.2016, +0.0671] | 0.372 | 1 | 0.656 | 50% | +0.31 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c02_p2_optonly | +0.1067 | [+0.0752, +0.1359] | [+0.0419, +0.1282] | 0.0002 | 0.0104 | 0.0312 | 100% | +1.10 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c02_p2_optonly | -0.2452 | [-0.3231, -0.1393] | [-0.3048, +0.0257] | 0.119 | 1 | 0.875 | 50% | +0.06 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.1215 | [-0.2128, -0.0256] | [-0.2375, +0.0673] | 0.23 | 1 | 0.844 | 67% | +0.09 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c03_p2_focal | +0.0373 | [+0.0204, +0.0564] | [-0.0010, +0.0660] | 0.053 | 1 | 0.219 | 67% | +0.61 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c03_p2_focal | -0.1588 | [-0.2417, -0.0722] | [-0.2580, +0.0219] | 0.144 | 1 | 0.625 | 50% | -0.19 | **suggestive** |
| nofill vs gaussian @ c04_p2_temporal | -0.0405 | [-0.0830, +0.0140] | [-0.0784, +0.0565] | 0.681 | 1 | 0.0312 | 100% | +1.04 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c04_p2_temporal | +0.0031 | [-0.0029, +0.0108] | [-0.0023, +0.0162] | 0.252 | 1 | 0.156 | 83% | +0.55 | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c04_p2_temporal | -0.0436 | [-0.0831, +0.0074] | [-0.0776, +0.0460] | 0.499 | 1 | 0.156 | 83% | +0.69 | **noise** |
| nofill vs gaussian @ c06_p2_balanced | +0.0958 | [+0.0432, +0.1429] | [+0.0179, +0.1790] | 0.0002 | 0.0104 | 0.0312 | 100% | +1.11 | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c06_p2_balanced | +0.0487 | [+0.0275, +0.0689] | [+0.0069, +0.0716] | 0.0308 | 0.986 | 0.0938 | 83% | +0.85 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c06_p2_balanced | +0.0471 | [+0.0053, +0.0845] | [-0.0213, +0.1433] | 0.121 | 1 | 0.0312 | 100% | +0.95 | **suggestive** |
| nofill vs gaussian @ c07_p2_stack2 | -0.0031 | [-0.0315, +0.0376] | [-0.0357, +0.0862] | 0.884 | 1 | 0.156 | 83% | +0.56 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c07_p2_stack2 | +0.0165 | [+0.0047, +0.0272] | [-0.0039, +0.0405] | 0.119 | 1 | 0.375 | 50% | +0.49 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c07_p2_stack2 | -0.0196 | [-0.0428, +0.0146] | [-0.0374, +0.0479] | 0.7 | 1 | 0.281 | 67% | +0.51 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1411 | [-0.2199, -0.0688] | [-0.1961, -0.0225] | 0.0006 | 0.0252 | 0.0312 | 0% | -1.58 | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c08_p2_ftgauss | +0.0190 | [+0.0098, +0.0293] | [+0.0043, +0.0391] | 0.0002 | 0.0104 | 0.0938 | 83% | +0.90 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c08_p2_ftgauss | -0.1601 | [-0.2358, -0.0911] | [-0.2118, -0.0436] | 0.0002 | 0.0104 | 0.0625 | 17% | -1.77 | **real** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1500 | [-0.2304, -0.0753] | [-0.2076, -0.0227] | 0.0006 | 0.0252 | 0.0625 | 0% | -1.44 | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c09_p2_ftfusion | +0.0191 | [+0.0092, +0.0302] | [+0.0018, +0.0420] | 0.012 | 0.42 | 0.125 | 67% | +0.85 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c09_p2_ftfusion | -0.1691 | [-0.2469, -0.0970] | [-0.2209, -0.0444] | 0.0006 | 0.0252 | 0.0625 | 17% | -1.72 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

