### classifier_benchmark_P5_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0066 | [-0.0393, +0.0238] | [-0.0337, +0.0406] | 0.707 | 1 | 0.469 | 67% | +0.35 | **noise** |
| c03_p2_focal vs c01_p2_saropt @ true | +0.0078 | [-0.0063, +0.0174] | [-0.0341, +0.0196] | 0.811 | 1 | 0.969 | 67% | -0.03 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ true | -0.0144 | [-0.0492, +0.0219] | [-0.0525, +0.0248] | 0.421 | 1 | 0.969 | 67% | +0.01 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0662 | [+0.0194, +0.1315] | [+0.0267, +0.1573] | 0.0002 | 0.0104 | 0.0312 | 100% | +0.99 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0298 | [-0.0729, +0.0217] | [-0.0856, +0.0453] | 0.524 | 1 | 0.875 | 50% | -0.03 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0206 | [-0.0344, -0.0053] | [-0.0405, -0.0005] | 0.0328 | 1 | 0.344 | 33% | -0.51 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0282 | [-0.0431, -0.0115] | [-0.0519, -0.0039] | 0.0188 | 0.677 | 0.188 | 33% | -0.55 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.3035 | [-0.3760, -0.1864] | [-0.3160, -0.1236] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.72 | **real** |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0256 | [-0.0599, +0.0178] | [-0.0557, +0.0462] | 0.68 | 1 | 0.969 | 50% | -0.02 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.0453 | [+0.0043, +0.0956] | [-0.0095, +0.1169] | 0.124 | 1 | 0.125 | 67% | +0.78 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0417 | [+0.0087, +0.0734] | [-0.0076, +0.0816] | 0.169 | 1 | 0.438 | 67% | +0.45 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.0677 | [+0.0201, +0.1250] | [+0.0159, +0.1576] | 0.0152 | 0.562 | 0.0625 | 83% | +1.36 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0660 | [-0.0968, -0.0340] | [-0.0822, -0.0305] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.14 | **real** |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0834 | [-0.1185, -0.0473] | [-0.1014, -0.0375] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.29 | **real** |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1752 | [-0.2183, -0.1233] | [-0.1925, -0.0796] | 0.0002 | 0.0104 | 0.0312 | 0% | -0.85 | **real** |
| c03_p2_focal vs c01_p2_saropt @ gaussian | -0.0135 | [-0.0301, -0.0015] | [-0.0298, +0.0024] | 0.108 | 1 | 0.469 | 50% | -0.39 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.0594 | [+0.0267, +0.0932] | [+0.0182, +0.1011] | 0.0038 | 0.144 | 0.0625 | 83% | +1.20 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0628 | [-0.1082, -0.0024] | [-0.1092, +0.0342] | 0.303 | 1 | 0.562 | 33% | -0.37 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0629 | [+0.0224, +0.1091] | [+0.0314, +0.1150] | 0.0016 | 0.064 | 0.0312 | 100% | +1.55 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0213 | [-0.0116, +0.0548] | [-0.0191, +0.0682] | 0.388 | 1 | 0.125 | 67% | +0.95 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.0057 | [-0.0225, +0.0347] | [-0.0220, +0.0500] | 0.589 | 1 | 0.125 | 67% | +0.86 | **noise** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.1121 | [-0.1445, -0.0761] | [-0.1355, -0.0367] | 0.0002 | 0.0104 | 0.0312 | 0% | -0.77 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0124 | [-0.0293, -0.0000] | [-0.0251, +0.0006] | 0.0556 | 1 | 0.406 | 50% | -0.47 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0434 | [+0.0148, +0.0768] | [+0.0107, +0.0880] | 0.0242 | 0.847 | 0.0938 | 83% | +1.23 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0572 | [-0.0970, -0.0081] | [-0.0977, +0.0100] | 0.185 | 1 | 0.375 | 33% | -0.46 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0428 | [-0.0010, +0.0906] | [+0.0197, +0.0928] | 0.0036 | 0.14 | 0.0312 | 100% | +1.20 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0177 | [-0.0123, +0.0485] | [-0.0230, +0.0624] | 0.394 | 1 | 0.0625 | 83% | +0.92 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0054 | [-0.0237, +0.0378] | [-0.0273, +0.0499] | 0.598 | 1 | 0.0625 | 83% | +0.97 | **noise** |
| nofill vs gaussian @ c01_p2_saropt | +0.0056 | [-0.0364, +0.0494] | [-0.0596, +0.0918] | 0.832 | 1 | 0.25 | 67% | +0.66 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0288 | [+0.0107, +0.0475] | [-0.0007, +0.0543] | 0.0516 | 1 | 0.156 | 83% | +0.65 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | -0.0232 | [-0.0581, +0.0119] | [-0.0746, +0.0431] | 0.452 | 1 | 0.562 | 67% | +0.25 | **noise** |
| nofill vs gaussian @ c02_p2_optonly | -0.1227 | [-0.1877, -0.0337] | [-0.1895, +0.0532] | 0.311 | 1 | 0.875 | 33% | +0.16 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0920 | [+0.0578, +0.1215] | [+0.0354, +0.0974] | 0.0002 | 0.0104 | 0.0312 | 100% | +2.07 | **real** |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.2146 | [-0.2836, -0.1088] | [-0.2680, +0.0017] | 0.0504 | 1 | 1 | 33% | -0.00 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.0065 | [-0.0753, +0.0742] | [-0.0920, +0.1334] | 0.894 | 1 | 0.188 | 83% | +0.59 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0300 | [+0.0097, +0.0530] | [-0.0022, +0.0708] | 0.0794 | 1 | 0.188 | 67% | +0.58 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.0365 | [-0.0951, +0.0280] | [-0.1070, +0.0750] | 0.664 | 1 | 0.469 | 83% | +0.31 | **noise** |
| nofill vs gaussian @ c04_p2_temporal | -0.0085 | [-0.0484, +0.0374] | [-0.0472, +0.0565] | 0.794 | 1 | 0.656 | 83% | +0.18 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0128 | [+0.0007, +0.0285] | [-0.0044, +0.0391] | 0.143 | 1 | 0.219 | 83% | +0.63 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | -0.0214 | [-0.0611, +0.0195] | [-0.0770, +0.0461] | 0.443 | 1 | 1 | 83% | -0.12 | **noise** |
| nofill vs gaussian @ c06_p2_balanced | +0.1101 | [+0.0518, +0.1537] | [-0.0105, +0.1752] | 0.0796 | 1 | 0.156 | 83% | +0.63 | **suggestive** |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | +0.0344 | [+0.0138, +0.0555] | [+0.0100, +0.0392] | 0.0002 | 0.0104 | 0.0312 | 100% | +0.94 | **real** |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.0757 | [+0.0245, +0.1170] | [-0.0223, +0.1458] | 0.122 | 1 | 0.219 | 83% | +0.59 | **suggestive** |
| nofill vs gaussian @ c07_p2_stack2 | +0.0103 | [-0.0230, +0.0466] | [-0.0474, +0.0862] | 0.752 | 1 | 0.531 | 83% | +0.16 | **noise** |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0087 | [-0.0024, +0.0183] | [-0.0105, +0.0217] | 0.646 | 1 | 0.625 | 33% | -0.19 | **noise** |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | +0.0016 | [-0.0238, +0.0310] | [-0.0403, +0.0674] | 0.821 | 1 | 0.562 | 67% | +0.25 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.0817 | [-0.1393, -0.0332] | [-0.1230, -0.0166] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.44 | **real** |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0252 | [+0.0065, +0.0442] | [-0.0070, +0.0560] | 0.125 | 1 | 0.562 | 67% | +0.34 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1070 | [-0.1635, -0.0623] | [-0.1516, -0.0317] | 0.0002 | 0.0104 | 0.0625 | 17% | -0.96 | **real** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.0836 | [-0.1424, -0.0327] | [-0.1255, -0.0153] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.53 | **real** |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0285 | [+0.0088, +0.0489] | [-0.0064, +0.0665] | 0.116 | 1 | 0.5 | 67% | +0.38 | **suggestive** |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1121 | [-0.1714, -0.0645] | [-0.1607, -0.0334] | 0.0002 | 0.0104 | 0.0625 | 17% | -0.92 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

