### classifier_benchmark_P5_stagea_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | +0.0028 | [-0.0311, +0.0327] | [-0.0217, +0.0510] | 0.649 | 1 | 0.188 | 80% | +0.89 | **noise** |
| c03_p2_focal vs c01_p2_saropt @ true | +0.0137 | [+0.0024, +0.0212] | [-0.0050, +0.0231] | 0.0724 | 1 | 0.125 | 80% | +1.14 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ true | -0.0283 | [-0.0618, +0.0042] | [-0.0634, +0.0456] | 0.137 | 1 | 0.875 | 60% | -0.10 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0353 | [+0.0022, +0.0790] | [+0.0210, +0.1016] | 0.0002 | 0.0104 | 0.0625 | 100% | +1.05 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0453 | [-0.0850, +0.0016] | [-0.1022, +0.0454] | 0.302 | 1 | 0.688 | 40% | -0.14 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0282 | [-0.0403, -0.0141] | [-0.0674, -0.0005] | 0.0446 | 1 | 0.188 | 20% | -0.61 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0377 | [-0.0493, -0.0242] | [-0.0730, -0.0105] | 0.017 | 0.493 | 0.125 | 20% | -0.68 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.3102 | [-0.3830, -0.1925] | [-0.3188, -0.1096] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.50 | **real** |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0377 | [-0.0692, +0.0036] | [-0.0593, +0.0200] | 0.652 | 1 | 0.688 | 40% | -0.32 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.0483 | [+0.0066, +0.1041] | [+0.0117, +0.1281] | 0.0014 | 0.0616 | 0.125 | 80% | +1.64 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0498 | [+0.0178, +0.0814] | [+0.0067, +0.0904] | 0.0014 | 0.0616 | 0.125 | 80% | +0.71 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.0825 | [+0.0424, +0.1376] | [+0.0388, +0.1706] | 0.0014 | 0.0616 | 0.125 | 80% | +1.60 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0624 | [-0.0990, -0.0247] | [-0.0785, -0.0226] | 0.0002 | 0.0104 | 0.0625 | 0% | -0.99 | **real** |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0813 | [-0.1210, -0.0394] | [-0.0959, -0.0276] | 0.0014 | 0.0616 | 0.125 | 0% | -1.12 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1865 | [-0.2323, -0.1352] | [-0.1930, -0.1008] | 0.0002 | 0.0104 | 0.0625 | 0% | -0.92 | **real** |
| c03_p2_focal vs c01_p2_saropt @ gaussian | -0.0123 | [-0.0362, +0.0019] | [-0.0212, +0.0062] | 0.396 | 1 | 0.938 | 60% | -0.05 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.0475 | [+0.0155, +0.0798] | [+0.0037, +0.0991] | 0.0204 | 0.51 | 0.125 | 80% | +1.01 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0892 | [-0.1249, -0.0476] | [-0.1219, -0.0207] | 0.0054 | 0.167 | 0.125 | 20% | -0.62 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0528 | [+0.0133, +0.0956] | [+0.0275, +0.1069] | 0.007 | 0.21 | 0.0625 | 100% | +1.37 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0186 | [-0.0184, +0.0558] | [-0.0212, +0.0752] | 0.438 | 1 | 0.125 | 80% | +1.23 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.0011 | [-0.0303, +0.0336] | [-0.0287, +0.0599] | 0.587 | 1 | 0.125 | 80% | +1.11 | **noise** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.1033 | [-0.1327, -0.0716] | [-0.1293, -0.0223] | 0.0002 | 0.0104 | 0.0625 | 0% | -0.76 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0010 | [-0.0150, +0.0106] | [-0.0037, +0.0107] | 0.45 | 1 | 0.938 | 60% | -0.03 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0165 | [-0.0084, +0.0418] | [-0.0028, +0.0533] | 0.114 | 1 | 0.125 | 80% | +0.90 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0640 | [-0.0953, -0.0308] | [-0.1058, -0.0008] | 0.0336 | 0.806 | 0.188 | 20% | -0.61 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0398 | [+0.0029, +0.0786] | [+0.0183, +0.0924] | 0.0186 | 0.493 | 0.0625 | 100% | +1.43 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0085 | [-0.0195, +0.0353] | [-0.0297, +0.0519] | 0.454 | 1 | 0.125 | 80% | +1.41 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0075 | [-0.0332, +0.0185] | [-0.0400, +0.0342] | 0.812 | 1 | 0.125 | 80% | +1.14 | **noise** |
| nofill vs gaussian @ c01_p2_saropt | -0.0082 | [-0.0485, +0.0304] | [-0.0550, +0.0978] | 0.972 | 1 | 0.25 | 80% | +0.77 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c01_p2_saropt | +0.0362 | [+0.0221, +0.0514] | [+0.0110, +0.0646] | 0.0014 | 0.0616 | 0.188 | 80% | +0.90 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c01_p2_saropt | -0.0444 | [-0.0806, -0.0092] | [-0.0869, +0.0364] | 0.505 | 1 | 0.438 | 60% | +0.35 | **suggestive** |
| nofill vs gaussian @ c02_p2_optonly | -0.1319 | [-0.1966, -0.0375] | [-0.1981, +0.0742] | 0.385 | 1 | 0.75 | 40% | +0.30 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c02_p2_optonly | +0.1194 | [+0.0811, +0.1546] | [+0.0486, +0.1297] | 0.0002 | 0.0104 | 0.0625 | 100% | +1.36 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c02_p2_optonly | -0.2513 | [-0.3249, -0.1405] | [-0.3064, +0.0147] | 0.0688 | 1 | 0.938 | 40% | +0.04 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.0337 | [-0.0958, +0.0365] | [-0.0933, +0.1142] | 0.672 | 1 | 0.375 | 80% | +0.41 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c03_p2_focal | +0.0495 | [+0.0299, +0.0705] | [+0.0113, +0.0703] | 0.0014 | 0.0616 | 0.188 | 80% | +0.79 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c03_p2_focal | -0.0832 | [-0.1383, -0.0206] | [-0.1282, +0.0547] | 0.538 | 1 | 1 | 60% | +0.05 | **suggestive** |
| nofill vs gaussian @ c04_p2_temporal | -0.0075 | [-0.0412, +0.0399] | [-0.0282, +0.0777] | 0.844 | 1 | 0.0625 | 100% | +0.97 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c04_p2_temporal | +0.0051 | [-0.0006, +0.0129] | [+0.0013, +0.0173] | 0.0182 | 0.493 | 0.188 | 80% | +0.60 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c04_p2_temporal | -0.0126 | [-0.0458, +0.0339] | [-0.0348, +0.0613] | 0.91 | 1 | 0.312 | 80% | +0.55 | **noise** |
| nofill vs gaussian @ c06_p2_balanced | +0.1308 | [+0.0797, +0.1705] | [+0.0603, +0.2138] | 0.0002 | 0.0104 | 0.0625 | 100% | +1.22 | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c06_p2_balanced | +0.0614 | [+0.0365, +0.0842] | [+0.0231, +0.0762] | 0.0002 | 0.0104 | 0.0625 | 100% | +1.49 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c06_p2_balanced | +0.0694 | [+0.0304, +0.0996] | [+0.0156, +0.1594] | 0.0176 | 0.493 | 0.0625 | 100% | +0.96 | **suggestive** |
| nofill vs gaussian @ c07_p2_stack2 | +0.0215 | [-0.0047, +0.0585] | [-0.0093, +0.0922] | 0.454 | 1 | 0.0625 | 100% | +0.74 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c07_p2_stack2 | +0.0232 | [+0.0089, +0.0351] | [+0.0030, +0.0458] | 0.0032 | 0.109 | 0.25 | 60% | +0.70 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c07_p2_stack2 | -0.0017 | [-0.0215, +0.0304] | [-0.0186, +0.0510] | 0.989 | 1 | 0.188 | 80% | +0.58 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.0892 | [-0.1496, -0.0393] | [-0.1177, -0.0094] | 0.0038 | 0.125 | 0.0625 | 0% | -1.57 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c08_p2_ftgauss | +0.0261 | [+0.0150, +0.0374] | [+0.0096, +0.0439] | 0.0014 | 0.0616 | 0.125 | 80% | +1.03 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c08_p2_ftgauss | -0.1154 | [-0.1753, -0.0636] | [-0.1560, -0.0270] | 0.0014 | 0.0616 | 0.125 | 20% | -1.55 | **suggestive** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.0906 | [-0.1516, -0.0380] | [-0.1218, -0.0087] | 0.005 | 0.16 | 0.125 | 0% | -1.70 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c09_p2_ftfusion | +0.0276 | [+0.0155, +0.0379] | [+0.0099, +0.0454] | 0.0014 | 0.0616 | 0.125 | 80% | +1.04 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c09_p2_ftfusion | -0.1182 | [-0.1821, -0.0628] | [-0.1615, -0.0252] | 0.0014 | 0.0616 | 0.125 | 20% | -1.54 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

