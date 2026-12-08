### classifier_benchmark_P5_test.json (headline_25) without custom_25p2986_55p3123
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
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0835 | [-0.1165, -0.0466] | [-0.1141, -0.0141] | 0.0128 | 0.448 | 0.156 | 33% | -0.55 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0328 | [-0.0034, +0.0751] | [-0.0023, +0.0970] | 0.0746 | 1 | 0.0312 | 100% | +1.52 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | -0.0007 | [-0.0434, +0.0403] | [-0.0650, +0.0647] | 0.749 | 1 | 0.188 | 67% | +0.70 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | -0.0152 | [-0.0565, +0.0231] | [-0.0770, +0.0451] | 0.981 | 1 | 0.219 | 67% | +0.61 | **noise** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.1177 | [-0.1600, -0.0791] | [-0.1343, -0.0494] | 0.0002 | 0.0104 | 0.0312 | 0% | -0.72 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0199 | [-0.0397, -0.0053] | [-0.0287, -0.0001] | 0.0456 | 1 | 0.875 | 67% | -0.14 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0022 | [-0.0235, +0.0320] | [-0.0310, +0.0694] | 0.523 | 1 | 0.0938 | 83% | +1.06 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0735 | [-0.1044, -0.0402] | [-0.1012, -0.0146] | 0.0002 | 0.0104 | 0.0625 | 17% | -0.59 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0208 | [-0.0132, +0.0632] | [-0.0131, +0.0872] | 0.158 | 1 | 0.0312 | 100% | +1.49 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0080 | [-0.0522, +0.0314] | [-0.0758, +0.0546] | 0.911 | 1 | 0.281 | 67% | +0.52 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0202 | [-0.0653, +0.0208] | [-0.0867, +0.0406] | 0.724 | 1 | 0.406 | 67% | +0.39 | **noise** |
| nofill vs gaussian @ c01_p2_saropt | -0.0367 | [-0.0836, +0.0108] | [-0.0877, +0.0805] | 0.667 | 1 | 0.156 | 83% | +0.74 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0197 | [+0.0073, +0.0320] | [+0.0014, +0.0300] | 0.0336 | 1 | 0.312 | 67% | +0.41 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | -0.0564 | [-0.0986, -0.0116] | [-0.0979, +0.0573] | 0.421 | 1 | 0.125 | 83% | +0.79 | **suggestive** |
| nofill vs gaussian @ c02_p2_optonly | -0.1385 | [-0.2118, -0.0423] | [-0.2016, +0.0671] | 0.372 | 1 | 0.656 | 50% | +0.31 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0873 | [+0.0570, +0.1139] | [+0.0233, +0.0974] | 0.0002 | 0.0104 | 0.0625 | 83% | +1.29 | **real** |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.2258 | [-0.3028, -0.1148] | [-0.2831, +0.0440] | 0.174 | 1 | 0.844 | 50% | +0.16 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.1215 | [-0.2128, -0.0256] | [-0.2375, +0.0673] | 0.23 | 1 | 0.844 | 67% | +0.09 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0145 | [+0.0049, +0.0251] | [-0.0013, +0.0266] | 0.0878 | 1 | 0.344 | 67% | +0.40 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.1360 | [-0.2227, -0.0454] | [-0.2439, +0.0462] | 0.203 | 1 | 0.969 | 67% | -0.02 | **suggestive** |
| nofill vs gaussian @ c04_p2_temporal | -0.0405 | [-0.0830, +0.0140] | [-0.0784, +0.0565] | 0.681 | 1 | 0.0312 | 100% | +1.04 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0028 | [-0.0046, +0.0117] | [-0.0066, +0.0151] | 0.519 | 1 | 0.562 | 67% | +0.39 | **noise** |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | -0.0432 | [-0.0800, +0.0045] | [-0.0759, +0.0477] | 0.544 | 1 | 0.0312 | 100% | +1.23 | **noise** |
| nofill vs gaussian @ c06_p2_balanced | +0.0958 | [+0.0432, +0.1429] | [+0.0179, +0.1790] | 0.0002 | 0.0104 | 0.0312 | 100% | +1.11 | **real** |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | +0.0296 | [+0.0128, +0.0471] | [+0.0055, +0.0387] | 0.0236 | 0.802 | 0.281 | 83% | +0.56 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.0662 | [+0.0182, +0.1105] | [-0.0007, +0.1626] | 0.0568 | 1 | 0.0312 | 100% | +1.16 | **suggestive** |
| nofill vs gaussian @ c07_p2_stack2 | -0.0031 | [-0.0315, +0.0376] | [-0.0357, +0.0862] | 0.884 | 1 | 0.156 | 83% | +0.56 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0077 | [+0.0001, +0.0154] | [-0.0061, +0.0209] | 0.49 | 1 | 0.812 | 33% | -0.09 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | -0.0109 | [-0.0343, +0.0242] | [-0.0342, +0.0674] | 0.966 | 1 | 0.125 | 67% | +0.79 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1411 | [-0.2199, -0.0688] | [-0.1961, -0.0225] | 0.0006 | 0.0258 | 0.0312 | 0% | -1.58 | **real** |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0124 | [+0.0007, +0.0237] | [-0.0058, +0.0233] | 0.22 | 1 | 0.906 | 50% | -0.05 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1535 | [-0.2277, -0.0842] | [-0.1976, -0.0326] | 0.0006 | 0.0258 | 0.0625 | 17% | -1.44 | **real** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1500 | [-0.2304, -0.0753] | [-0.2076, -0.0227] | 0.0006 | 0.0258 | 0.0625 | 0% | -1.44 | **real** |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0147 | [+0.0021, +0.0266] | [-0.0065, +0.0281] | 0.219 | 1 | 0.969 | 50% | -0.01 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1647 | [-0.2404, -0.0921] | [-0.2146, -0.0334] | 0.0006 | 0.0258 | 0.0625 | 17% | -1.34 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

