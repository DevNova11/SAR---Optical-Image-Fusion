### classifier_benchmark_stageB_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | +0.0001 | [-0.0290, +0.0272] | [-0.0344, +0.0251] | 0.868 | 1 | 0.875 | 40% | -0.11 | **noise** |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0010 | [-0.0153, +0.0128] | [-0.0642, +0.0123] | 0.965 | 1 | 0.625 | 40% | -0.37 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ true | +0.0007 | [-0.0130, +0.0122] | [-0.0439, +0.0075] | 0.593 | 1 | 0.0625 | 0% | -0.95 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0486 | [+0.0117, +0.0717] | [-0.0094, +0.0653] | 0.426 | 1 | 0.75 | 60% | +0.36 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0145 | [-0.0332, -0.0024] | [-0.0669, -0.0049] | 0.0006 | 0.0264 | 0.125 | 20% | -1.33 | **real** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0263 | [-0.0425, -0.0105] | [-0.0819, +0.0005] | 0.0916 | 1 | 0.125 | 20% | -0.71 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0288 | [-0.0434, -0.0157] | [-0.0791, -0.0037] | 0.0006 | 0.0264 | 0.125 | 20% | -0.92 | **real** |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2653 | [-0.2907, -0.2222] | [-0.2711, -0.0846] | 0.0014 | 0.0588 | 0.125 | 20% | -0.99 | **suggestive** |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0226 | [-0.0381, -0.0112] | [-0.0616, -0.0032] | 0.0104 | 0.291 | 0.125 | 20% | -0.82 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.0851 | [+0.0565, +0.1100] | [+0.0077, +0.1456] | 0.028 | 0.756 | 0.312 | 80% | +0.63 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0058 | [-0.0092, +0.0223] | [-0.0077, +0.0458] | 0.419 | 1 | 0.0625 | 100% | +0.99 | **noise** |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.1090 | [+0.0777, +0.1392] | [+0.0556, +0.1841] | 0.0042 | 0.122 | 0.125 | 80% | +0.93 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0306 | [-0.0492, -0.0116] | [-0.0516, +0.0052] | 0.107 | 1 | 0.125 | 20% | -1.09 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0398 | [-0.0599, -0.0193] | [-0.0709, -0.0011] | 0.0486 | 1 | 0.125 | 20% | -1.23 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1246 | [-0.1512, -0.0907] | [-0.1420, -0.0602] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.77 | **real** |
| c03_p2_focal vs c01_p2_saropt @ gaussian | +0.0108 | [-0.0065, +0.0292] | [-0.0103, +0.0175] | 0.185 | 1 | 0.938 | 40% | -0.01 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.1303 | [+0.1012, +0.1518] | [+0.0828, +0.1516] | 0.0014 | 0.0588 | 0.125 | 80% | +1.51 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0845 | [-0.1084, -0.0584] | [-0.1146, -0.0477] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.58 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.1868 | [+0.1456, +0.2204] | [+0.1182, +0.2780] | 0.0014 | 0.0588 | 0.125 | 80% | +1.24 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.1423 | [+0.1016, +0.1714] | [+0.0739, +0.2298] | 0.0014 | 0.0588 | 0.125 | 80% | +1.19 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.1358 | [+0.0913, +0.1694] | [+0.0610, +0.2202] | 0.0014 | 0.0588 | 0.125 | 80% | +1.10 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.1267 | [-0.1610, -0.0814] | [-0.1460, -0.0600] | 0.0002 | 0.0104 | 0.0625 | 0% | -2.03 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0013 | [-0.0094, +0.0143] | [-0.0051, +0.0028] | 0.804 | 1 | 0.312 | 20% | -0.48 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1067 | [+0.0855, +0.1224] | [+0.0781, +0.1334] | 0.0014 | 0.0588 | 0.125 | 80% | +1.44 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0885 | [-0.1090, -0.0629] | [-0.1101, -0.0468] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.68 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1692 | [+0.1322, +0.2044] | [+0.1006, +0.2933] | 0.0014 | 0.0588 | 0.125 | 80% | +1.17 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1183 | [+0.0841, +0.1431] | [+0.0516, +0.2109] | 0.0014 | 0.0588 | 0.125 | 80% | +1.11 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1183 | [+0.0815, +0.1459] | [+0.0507, +0.2150] | 0.0014 | 0.0588 | 0.125 | 80% | +1.04 | **suggestive** |
| nofill vs gaussian @ c01_p2_saropt | +0.0722 | [+0.0323, +0.1063] | [+0.0341, +0.1522] | 0.0014 | 0.0588 | 0.125 | 80% | +0.88 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0184 | [+0.0014, +0.0307] | [-0.0007, +0.0259] | 0.0866 | 1 | 0.312 | 60% | +0.71 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | +0.0538 | [+0.0202, +0.0845] | [+0.0175, +0.1435] | 0.0014 | 0.0588 | 0.125 | 80% | +0.85 | **suggestive** |
| nofill vs gaussian @ c02_p2_optonly | -0.0685 | [-0.1076, -0.0221] | [-0.1052, +0.0778] | 0.663 | 1 | 0.188 | 80% | +0.71 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0163 | [+0.0047, +0.0284] | [-0.0054, +0.0217] | 0.144 | 1 | 0.5 | 60% | +0.41 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.0849 | [-0.1268, -0.0342] | [-0.1167, +0.0581] | 0.66 | 1 | 0.188 | 80% | +0.67 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | +0.0388 | [-0.0006, +0.0697] | [-0.0214, +0.1309] | 0.124 | 1 | 0.5 | 80% | +0.43 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0089 | [+0.0009, +0.0155] | [-0.0007, +0.0118] | 0.0954 | 1 | 0.0625 | 100% | +2.45 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | +0.0299 | [-0.0086, +0.0611] | [-0.0291, +0.1287] | 0.21 | 1 | 0.5 | 80% | +0.39 | **noise** |
| nofill vs gaussian @ c04_p2_temporal | +0.0270 | [-0.0131, +0.0660] | [-0.0436, +0.1003] | 0.35 | 1 | 0.5 | 60% | +0.34 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | -0.0052 | [-0.0105, +0.0002] | [-0.0136, +0.0027] | 0.258 | 1 | 0.625 | 40% | -0.23 | **noise** |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | +0.0322 | [-0.0043, +0.0682] | [-0.0273, +0.0978] | 0.208 | 1 | 0.438 | 60% | +0.40 | **noise** |
| nofill vs gaussian @ c06_p2_balanced | +0.1625 | [+0.1084, +0.2114] | [+0.1150, +0.2966] | 0.0014 | 0.0588 | 0.125 | 80% | +1.31 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | +0.0144 | [+0.0030, +0.0217] | [-0.0003, +0.0164] | 0.0656 | 1 | 0.25 | 80% | +0.61 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.1482 | [+0.1005, +0.1922] | [+0.1030, +0.2817] | 0.0014 | 0.0588 | 0.125 | 80% | +1.34 | **suggestive** |
| nofill vs gaussian @ c07_p2_stack2 | -0.0057 | [-0.0188, +0.0082] | [-0.0177, +0.0205] | 0.879 | 1 | 0.562 | 80% | +0.22 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0007 | [-0.0032, +0.0077] | [-0.0050, +0.0219] | 0.745 | 1 | 0.438 | 60% | +0.47 | **noise** |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | -0.0064 | [-0.0182, +0.0048] | [-0.0184, +0.0086] | 0.331 | 1 | 0.938 | 60% | -0.06 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1007 | [-0.1307, -0.0718] | [-0.1132, -0.0497] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.60 | **real** |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | -0.0056 | [-0.0121, +0.0015] | [-0.0127, +0.0048] | 0.22 | 1 | 0.312 | 20% | -0.41 | **noise** |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.0951 | [-0.1252, -0.0672] | [-0.1135, -0.0409] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.46 | **real** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1034 | [-0.1364, -0.0728] | [-0.1146, -0.0555] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.70 | **real** |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0010 | [-0.0062, +0.0096] | [-0.0071, +0.0124] | 0.698 | 1 | 0.688 | 60% | +0.23 | **noise** |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1044 | [-0.1366, -0.0757] | [-0.1220, -0.0561] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.65 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

