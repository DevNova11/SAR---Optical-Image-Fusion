### classifier_benchmark_P5_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | +0.0028 | [-0.0311, +0.0327] | [-0.0217, +0.0510] | 0.649 | 1 | 0.188 | 80% | +0.89 | **noise** |
| c03_p2_focal vs c01_p2_saropt @ true | +0.0137 | [+0.0024, +0.0212] | [-0.0050, +0.0231] | 0.0724 | 1 | 0.125 | 80% | +1.14 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ true | -0.0283 | [-0.0618, +0.0042] | [-0.0634, +0.0456] | 0.137 | 1 | 0.875 | 60% | -0.10 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0353 | [+0.0022, +0.0790] | [+0.0210, +0.1016] | 0.0002 | 0.0104 | 0.0625 | 100% | +1.05 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0453 | [-0.0850, +0.0016] | [-0.1022, +0.0454] | 0.302 | 1 | 0.688 | 40% | -0.14 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0282 | [-0.0403, -0.0141] | [-0.0674, -0.0005] | 0.0446 | 1 | 0.188 | 20% | -0.61 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0377 | [-0.0493, -0.0242] | [-0.0730, -0.0105] | 0.017 | 0.544 | 0.125 | 20% | -0.68 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.3102 | [-0.3830, -0.1925] | [-0.3188, -0.1096] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.50 | **real** |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0377 | [-0.0692, +0.0036] | [-0.0593, +0.0200] | 0.652 | 1 | 0.688 | 40% | -0.32 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.0483 | [+0.0066, +0.1041] | [+0.0117, +0.1281] | 0.0014 | 0.0602 | 0.125 | 80% | +1.64 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0498 | [+0.0178, +0.0814] | [+0.0067, +0.0904] | 0.0014 | 0.0602 | 0.125 | 80% | +0.71 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.0825 | [+0.0424, +0.1376] | [+0.0388, +0.1706] | 0.0014 | 0.0602 | 0.125 | 80% | +1.60 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0624 | [-0.0990, -0.0247] | [-0.0785, -0.0226] | 0.0002 | 0.0104 | 0.0625 | 0% | -0.99 | **real** |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0813 | [-0.1210, -0.0394] | [-0.0959, -0.0276] | 0.0014 | 0.0602 | 0.125 | 0% | -1.12 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1865 | [-0.2323, -0.1352] | [-0.1930, -0.1008] | 0.0002 | 0.0104 | 0.0625 | 0% | -0.92 | **real** |
| c03_p2_focal vs c01_p2_saropt @ gaussian | -0.0123 | [-0.0362, +0.0019] | [-0.0212, +0.0062] | 0.396 | 1 | 0.938 | 60% | -0.05 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.0475 | [+0.0155, +0.0798] | [+0.0037, +0.0991] | 0.0204 | 0.612 | 0.125 | 80% | +1.01 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0892 | [-0.1249, -0.0476] | [-0.1219, -0.0207] | 0.0054 | 0.184 | 0.125 | 20% | -0.62 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0528 | [+0.0133, +0.0956] | [+0.0275, +0.1069] | 0.007 | 0.231 | 0.0625 | 100% | +1.37 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0186 | [-0.0184, +0.0558] | [-0.0212, +0.0752] | 0.438 | 1 | 0.125 | 80% | +1.23 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.0011 | [-0.0303, +0.0336] | [-0.0287, +0.0599] | 0.587 | 1 | 0.125 | 80% | +1.11 | **noise** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.1133 | [-0.1470, -0.0768] | [-0.1318, -0.0341] | 0.0002 | 0.0104 | 0.0625 | 0% | -0.77 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0157 | [-0.0365, -0.0020] | [-0.0235, +0.0015] | 0.178 | 1 | 0.812 | 60% | -0.22 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0316 | [+0.0047, +0.0638] | [-0.0053, +0.0864] | 0.114 | 1 | 0.188 | 80% | +1.04 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0749 | [-0.1093, -0.0384] | [-0.1070, -0.0166] | 0.002 | 0.076 | 0.125 | 20% | -0.66 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0413 | [+0.0025, +0.0849] | [+0.0174, +0.0961] | 0.0186 | 0.577 | 0.0625 | 100% | +1.32 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0150 | [-0.0180, +0.0480] | [-0.0283, +0.0656] | 0.443 | 1 | 0.125 | 80% | +1.02 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0004 | [-0.0321, +0.0343] | [-0.0380, +0.0515] | 0.738 | 1 | 0.125 | 80% | +0.85 | **noise** |
| nofill vs gaussian @ c01_p2_saropt | -0.0082 | [-0.0485, +0.0304] | [-0.0550, +0.0978] | 0.972 | 1 | 0.25 | 80% | +0.77 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0217 | [+0.0049, +0.0368] | [-0.0101, +0.0319] | 0.155 | 1 | 0.312 | 80% | +0.46 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | -0.0300 | [-0.0639, +0.0067] | [-0.0577, +0.0690] | 0.681 | 1 | 0.188 | 80% | +0.78 | **noise** |
| nofill vs gaussian @ c02_p2_optonly | -0.1319 | [-0.1966, -0.0375] | [-0.1981, +0.0742] | 0.385 | 1 | 0.75 | 40% | +0.30 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0949 | [+0.0590, +0.1261] | [+0.0381, +0.0984] | 0.0002 | 0.0104 | 0.0625 | 100% | +1.82 | **real** |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.2269 | [-0.2965, -0.1157] | [-0.2795, +0.0415] | 0.158 | 1 | 0.875 | 40% | +0.14 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.0337 | [-0.0958, +0.0365] | [-0.0933, +0.1142] | 0.672 | 1 | 0.375 | 80% | +0.41 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0184 | [+0.0027, +0.0331] | [-0.0120, +0.0302] | 0.269 | 1 | 0.375 | 60% | +0.41 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.0520 | [-0.1092, +0.0136] | [-0.0966, +0.0847] | 0.66 | 1 | 0.5 | 80% | +0.32 | **noise** |
| nofill vs gaussian @ c04_p2_temporal | -0.0075 | [-0.0412, +0.0399] | [-0.0282, +0.0777] | 0.844 | 1 | 0.0625 | 100% | +0.97 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0058 | [-0.0035, +0.0160] | [-0.0106, +0.0161] | 0.423 | 1 | 0.438 | 80% | +0.43 | **noise** |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | -0.0133 | [-0.0427, +0.0272] | [-0.0319, +0.0631] | 0.94 | 1 | 0.0625 | 100% | +1.06 | **noise** |
| nofill vs gaussian @ c06_p2_balanced | +0.1308 | [+0.0797, +0.1705] | [+0.0603, +0.2138] | 0.0002 | 0.0104 | 0.0625 | 100% | +1.22 | **real** |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | +0.0361 | [+0.0150, +0.0571] | [+0.0110, +0.0397] | 0.0002 | 0.0104 | 0.0625 | 100% | +0.91 | **real** |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.0947 | [+0.0495, +0.1327] | [+0.0416, +0.1896] | 0.0002 | 0.0104 | 0.0625 | 100% | +1.23 | **real** |
| nofill vs gaussian @ c07_p2_stack2 | +0.0215 | [-0.0047, +0.0585] | [-0.0093, +0.0922] | 0.454 | 1 | 0.0625 | 100% | +0.74 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0102 | [-0.0005, +0.0198] | [-0.0085, +0.0241] | 0.552 | 1 | 0.875 | 40% | -0.09 | **noise** |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | +0.0113 | [-0.0077, +0.0419] | [-0.0064, +0.0720] | 0.27 | 1 | 0.125 | 80% | +1.13 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.0892 | [-0.1496, -0.0393] | [-0.1177, -0.0094] | 0.0038 | 0.141 | 0.0625 | 0% | -1.57 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0182 | [+0.0011, +0.0323] | [-0.0159, +0.0246] | 0.29 | 1 | 0.938 | 60% | -0.02 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1074 | [-0.1670, -0.0579] | [-0.1399, -0.0153] | 0.0014 | 0.0602 | 0.125 | 20% | -1.31 | **suggestive** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.0906 | [-0.1516, -0.0380] | [-0.1218, -0.0087] | 0.005 | 0.18 | 0.125 | 0% | -1.70 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0202 | [+0.0020, +0.0345] | [-0.0175, +0.0314] | 0.271 | 1 | 1 | 60% | +0.03 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1108 | [-0.1738, -0.0572] | [-0.1467, -0.0128] | 0.005 | 0.18 | 0.125 | 20% | -1.31 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

