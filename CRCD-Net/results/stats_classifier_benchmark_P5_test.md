### classifier_benchmark_P5_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0301 | [-0.0693, +0.0075] | [-0.0648, +0.0169] | 0.28 | 1 | 0.578 | 57% | +0.21 | **noise** |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0026 | [-0.0172, +0.0096] | [-0.0442, +0.0161] | 0.803 | 1 | 0.641 | 57% | -0.19 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ true | -0.0302 | [-0.0572, +0.0011] | [-0.0583, +0.0151] | 0.242 | 1 | 1 | 57% | -0.00 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0571 | [+0.0165, +0.1145] | [+0.0188, +0.1526] | 0.0002 | 0.0104 | 0.0156 | 100% | +1.11 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0363 | [-0.0716, +0.0079] | [-0.0763, +0.0302] | 0.376 | 1 | 0.984 | 57% | +0.04 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0321 | [-0.0460, -0.0174] | [-0.0532, -0.0057] | 0.0102 | 0.39 | 0.172 | 29% | -0.65 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0390 | [-0.0546, -0.0213] | [-0.0619, -0.0103] | 0.001 | 0.041 | 0.0938 | 29% | -0.71 | **real** |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2810 | [-0.3511, -0.1797] | [-0.3091, -0.0813] | 0.0006 | 0.0252 | 0.0156 | 0% | -1.38 | **real** |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0865 | [-0.1411, -0.0272] | [-0.1716, +0.0348] | 0.198 | 1 | 0.484 | 43% | -0.32 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.0079 | [-0.0269, +0.0567] | [-0.0388, +0.0904] | 0.618 | 1 | 0.0625 | 71% | +0.90 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0409 | [+0.0112, +0.0689] | [-0.0049, +0.0670] | 0.094 | 1 | 0.219 | 71% | +0.55 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.0515 | [+0.0072, +0.1050] | [-0.0065, +0.1498] | 0.0784 | 1 | 0.0312 | 86% | +1.47 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.1076 | [-0.1556, -0.0617] | [-0.1791, -0.0378] | 0.0002 | 0.0104 | 0.0156 | 0% | -1.22 | **real** |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.1296 | [-0.1781, -0.0807] | [-0.2014, -0.0481] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.31 | **real** |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1743 | [-0.2187, -0.1257] | [-0.1897, -0.0895] | 0.0002 | 0.0104 | 0.0156 | 0% | -0.80 | **real** |
| c03_p2_focal vs c01_p2_saropt @ gaussian | -0.0158 | [-0.0309, -0.0040] | [-0.0338, +0.0000] | 0.0518 | 1 | 0.438 | 43% | -0.37 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.0261 | [-0.0025, +0.0608] | [-0.0092, +0.0884] | 0.153 | 1 | 0.0312 | 86% | +1.20 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0575 | [-0.1013, +0.0005] | [-0.1024, +0.0375] | 0.326 | 1 | 0.578 | 43% | -0.33 | **noise** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0424 | [+0.0039, +0.0879] | [+0.0094, +0.1061] | 0.0192 | 0.691 | 0.0156 | 100% | +1.68 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0025 | [-0.0352, +0.0391] | [-0.0571, +0.0561] | 0.713 | 1 | 0.188 | 57% | +0.61 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | -0.0101 | [-0.0467, +0.0239] | [-0.0643, +0.0389] | 0.988 | 1 | 0.234 | 57% | +0.53 | **noise** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.1166 | [-0.1579, -0.0775] | [-0.1342, -0.0520] | 0.0002 | 0.0104 | 0.0156 | 0% | -0.74 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0167 | [-0.0338, -0.0032] | [-0.0279, -0.0021] | 0.017 | 0.629 | 0.438 | 57% | -0.39 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0090 | [-0.0163, +0.0426] | [-0.0219, +0.0737] | 0.394 | 1 | 0.0469 | 86% | +1.22 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0561 | [-0.0932, -0.0094] | [-0.0941, +0.0120] | 0.143 | 1 | 0.344 | 29% | -0.43 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0219 | [-0.0184, +0.0661] | [-0.0116, +0.0800] | 0.163 | 1 | 0.0156 | 100% | +1.35 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0049 | [-0.0445, +0.0316] | [-0.0678, +0.0511] | 0.884 | 1 | 0.234 | 71% | +0.50 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0141 | [-0.0552, +0.0243] | [-0.0744, +0.0413] | 0.932 | 1 | 0.25 | 71% | +0.48 | **noise** |
| nofill vs gaussian @ c01_p2_saropt | -0.0231 | [-0.0716, +0.0271] | [-0.0919, +0.0719] | 0.761 | 1 | 0.156 | 71% | +0.65 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0268 | [+0.0124, +0.0432] | [+0.0071, +0.0509] | 0.01 | 0.39 | 0.156 | 71% | +0.58 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | -0.0499 | [-0.0930, -0.0075] | [-0.1085, +0.0332] | 0.239 | 1 | 0.469 | 71% | +0.28 | **suggestive** |
| nofill vs gaussian @ c02_p2_optonly | -0.1297 | [-0.2033, -0.0386] | [-0.1947, +0.0501] | 0.278 | 1 | 0.812 | 43% | +0.17 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0845 | [+0.0558, +0.1105] | [+0.0292, +0.0950] | 0.0002 | 0.0104 | 0.0312 | 86% | +1.46 | **real** |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.2143 | [-0.2935, -0.1083] | [-0.2734, +0.0080] | 0.0654 | 1 | 0.984 | 43% | +0.02 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.0938 | [-0.1877, +0.0063] | [-0.2236, +0.1076] | 0.464 | 1 | 0.5 | 71% | +0.26 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0260 | [+0.0097, +0.0462] | [+0.0025, +0.0641] | 0.0238 | 0.833 | 0.172 | 71% | +0.54 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.1197 | [-0.2054, -0.0308] | [-0.2419, +0.0532] | 0.217 | 1 | 0.984 | 71% | -0.01 | **suggestive** |
| nofill vs gaussian @ c04_p2_temporal | -0.0413 | [-0.0879, +0.0102] | [-0.0918, +0.0377] | 0.37 | 1 | 0.516 | 86% | +0.23 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0097 | [-0.0009, +0.0242] | [-0.0035, +0.0350] | 0.175 | 1 | 0.281 | 71% | +0.56 | **noise** |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | -0.0510 | [-0.0957, -0.0054] | [-0.1122, +0.0262] | 0.211 | 1 | 1 | 86% | -0.05 | **suggestive** |
| nofill vs gaussian @ c06_p2_balanced | +0.0753 | [+0.0137, +0.1250] | [-0.0464, +0.1546] | 0.205 | 1 | 0.141 | 86% | +0.62 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | +0.0282 | [+0.0116, +0.0456] | [+0.0072, +0.0376] | 0.0052 | 0.208 | 0.203 | 86% | +0.60 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.0471 | [-0.0083, +0.0923] | [-0.0581, +0.1279] | 0.381 | 1 | 0.172 | 86% | +0.60 | **noise** |
| nofill vs gaussian @ c07_p2_stack2 | -0.0141 | [-0.0496, +0.0260] | [-0.0691, +0.0680] | 0.863 | 1 | 0.609 | 71% | +0.12 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0063 | [-0.0024, +0.0142] | [-0.0077, +0.0185] | 0.619 | 1 | 0.578 | 29% | -0.19 | **noise** |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | -0.0203 | [-0.0496, +0.0138] | [-0.0631, +0.0514] | 0.699 | 1 | 0.594 | 57% | +0.19 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1333 | [-0.2077, -0.0638] | [-0.2086, -0.0248] | 0.0002 | 0.0104 | 0.0156 | 0% | -1.59 | **real** |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0194 | [+0.0052, +0.0355] | [-0.0015, +0.0501] | 0.0676 | 1 | 0.562 | 57% | +0.30 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1527 | [-0.2226, -0.0891] | [-0.2222, -0.0557] | 0.0002 | 0.0104 | 0.0312 | 14% | -1.09 | **real** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1426 | [-0.2192, -0.0694] | [-0.2200, -0.0249] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.56 | **real** |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0228 | [+0.0076, +0.0411] | [-0.0015, +0.0587] | 0.0714 | 1 | 0.531 | 57% | +0.33 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1654 | [-0.2380, -0.0982] | [-0.2378, -0.0590] | 0.0002 | 0.0104 | 0.0312 | 14% | -1.06 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

