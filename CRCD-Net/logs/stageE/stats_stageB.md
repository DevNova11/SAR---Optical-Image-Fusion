### classifier_benchmark_stageB_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0477 | [-0.0885, -0.0019] | [-0.0725, +0.0168] | 0.35 | 1 | 0.5 | 33% | -0.31 | **suggestive** |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0565 | [-0.0759, -0.0202] | [-0.0721, +0.0079] | 0.325 | 1 | 0.312 | 33% | -0.58 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ true | +0.0141 | [-0.0029, +0.0285] | [-0.0326, +0.0235] | 0.546 | 1 | 0.156 | 17% | -0.61 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0832 | [+0.0629, +0.1006] | [-0.0021, +0.0974] | 0.107 | 1 | 0.375 | 67% | +0.58 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ true | +0.0349 | [+0.0131, +0.0482] | [-0.0555, +0.0468] | 0.682 | 1 | 0.312 | 33% | -0.47 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0234 | [-0.0389, -0.0072] | [-0.0478, -0.0008] | 0.0358 | 1 | 0.0625 | 17% | -0.75 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0274 | [-0.0427, -0.0142] | [-0.0489, -0.0113] | 0.0006 | 0.0252 | 0.0625 | 17% | -0.96 | **real** |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2526 | [-0.3136, -0.1922] | [-0.2676, -0.1332] | 0.0002 | 0.0104 | 0.0625 | 17% | -1.16 | **real** |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0438 | [-0.0766, -0.0196] | [-0.0632, -0.0091] | 0.0016 | 0.0624 | 0.0625 | 17% | -0.91 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.1922 | [+0.1300, +0.2295] | [+0.0403, +0.2356] | 0.0064 | 0.243 | 0.156 | 83% | +0.81 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0313 | [+0.0071, +0.0467] | [-0.0039, +0.0482] | 0.131 | 1 | 0.0312 | 100% | +1.17 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.1990 | [+0.1339, +0.2555] | [+0.0717, +0.2460] | 0.0004 | 0.0172 | 0.0625 | 83% | +1.12 | **real** |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0565 | [-0.0861, -0.0298] | [-0.0713, -0.0068] | 0.0234 | 0.736 | 0.0625 | 17% | -1.21 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0651 | [-0.0947, -0.0379] | [-0.0814, -0.0136] | 0.0088 | 0.326 | 0.0625 | 17% | -1.31 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.0783 | [-0.1312, -0.0402] | [-0.1358, -0.0322] | 0.0006 | 0.0252 | 0.0312 | 0% | -1.50 | **real** |
| c03_p2_focal vs c01_p2_saropt @ gaussian | +0.0024 | [-0.0225, +0.0250] | [-0.0093, +0.0146] | 0.675 | 1 | 0.906 | 33% | -0.01 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.1846 | [+0.1255, +0.2469] | [+0.1009, +0.1958] | 0.0002 | 0.0104 | 0.0625 | 83% | +1.73 | **real** |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0085 | [-0.0754, +0.0433] | [-0.1022, +0.0381] | 0.769 | 1 | 0.281 | 17% | -0.56 | **noise** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.2443 | [+0.1814, +0.3004] | [+0.1392, +0.2739] | 0.0002 | 0.0104 | 0.0625 | 83% | +1.38 | **real** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.1126 | [+0.0644, +0.1537] | [+0.0287, +0.1799] | 0.01 | 0.36 | 0.0938 | 83% | +0.98 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.1069 | [+0.0551, +0.1533] | [+0.0189, +0.1721] | 0.0206 | 0.721 | 0.125 | 67% | +0.91 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0716 | [-0.1327, -0.0134] | [-0.1413, -0.0277] | 0.0006 | 0.0252 | 0.0312 | 0% | -1.58 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0016 | [-0.0147, +0.0139] | [-0.0054, +0.0042] | 0.997 | 1 | 0.219 | 17% | -0.53 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1721 | [+0.1239, +0.2206] | [+0.0850, +0.1852] | 0.0002 | 0.0104 | 0.0625 | 83% | +1.66 | **real** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0365 | [-0.0932, +0.0198] | [-0.1033, -0.0014] | 0.0378 | 1 | 0.0938 | 17% | -0.91 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.2224 | [+0.1619, +0.2745] | [+0.1143, +0.2701] | 0.0002 | 0.0104 | 0.0625 | 83% | +1.25 | **real** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0934 | [+0.0527, +0.1265] | [+0.0155, +0.1657] | 0.023 | 0.736 | 0.125 | 67% | +0.89 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0947 | [+0.0513, +0.1315] | [+0.0145, +0.1689] | 0.0274 | 0.822 | 0.125 | 67% | +0.85 | **suggestive** |
| nofill vs gaussian @ c01_p2_saropt | +0.0436 | [-0.0230, +0.1134] | [-0.0374, +0.1231] | 0.266 | 1 | 0.0938 | 83% | +0.77 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0232 | [+0.0108, +0.0349] | [+0.0041, +0.0311] | 0.0222 | 0.733 | 0.156 | 67% | +0.85 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | +0.0204 | [-0.0389, +0.0840] | [-0.0517, +0.1152] | 0.564 | 1 | 0.188 | 67% | +0.64 | **noise** |
| nofill vs gaussian @ c02_p2_optonly | -0.1307 | [-0.1712, -0.0879] | [-0.2056, +0.0604] | 0.176 | 1 | 0.594 | 67% | +0.21 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0298 | [+0.0092, +0.0602] | [+0.0087, +0.0355] | 0.0338 | 0.98 | 0.25 | 67% | +0.61 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.1605 | [-0.2043, -0.1092] | [-0.2225, +0.0447] | 0.176 | 1 | 0.812 | 67% | +0.08 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.0027 | [-0.0514, +0.0416] | [-0.0799, +0.0972] | 0.96 | 1 | 0.5 | 67% | +0.35 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0224 | [+0.0094, +0.0362] | [+0.0014, +0.0233] | 0.021 | 0.721 | 0.0312 | 100% | +0.90 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.0251 | [-0.0695, +0.0164] | [-0.1002, +0.0953] | 0.672 | 1 | 0.594 | 67% | +0.26 | **noise** |
| nofill vs gaussian @ c04_p2_temporal | +0.0513 | [+0.0038, +0.0895] | [-0.0145, +0.0928] | 0.178 | 1 | 0.312 | 67% | +0.45 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0108 | [-0.0053, +0.0239] | [-0.0108, +0.0183] | 0.617 | 1 | 0.75 | 50% | +0.15 | **noise** |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | +0.0405 | [+0.0019, +0.0731] | [-0.0169, +0.0812] | 0.213 | 1 | 0.312 | 67% | +0.47 | **suggestive** |
| nofill vs gaussian @ c06_p2_balanced | +0.0833 | [-0.0032, +0.1772] | [-0.0324, +0.2388] | 0.158 | 1 | 0.125 | 67% | +0.93 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | -0.0048 | [-0.0166, +0.0092] | [-0.0298, +0.0153] | 0.694 | 1 | 0.625 | 67% | +0.20 | **noise** |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.0881 | [+0.0039, +0.1810] | [-0.0101, +0.2276] | 0.0728 | 1 | 0.125 | 67% | +0.98 | **suggestive** |
| nofill vs gaussian @ c07_p2_stack2 | -0.0017 | [-0.0197, +0.0152] | [-0.0195, +0.0155] | 0.766 | 1 | 0.562 | 67% | +0.20 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0012 | [-0.0024, +0.0060] | [-0.0034, +0.0171] | 0.602 | 1 | 0.406 | 67% | +0.44 | **noise** |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | -0.0030 | [-0.0200, +0.0125] | [-0.0191, +0.0099] | 0.468 | 1 | 0.906 | 50% | -0.07 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1255 | [-0.1623, -0.0906] | [-0.1381, -0.0659] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.56 | **real** |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0040 | [-0.0044, +0.0119] | [-0.0111, +0.0135] | 0.751 | 1 | 1 | 33% | +0.06 | **noise** |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1295 | [-0.1665, -0.0939] | [-0.1462, -0.0576] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.59 | **real** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1284 | [-0.1640, -0.0937] | [-0.1375, -0.0667] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.61 | **real** |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0110 | [+0.0024, +0.0202] | [-0.0050, +0.0208] | 0.231 | 1 | 0.344 | 67% | +0.46 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1394 | [-0.1763, -0.1035] | [-0.1538, -0.0687] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.76 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

