### classifier_benchmark_P5_stagea_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0301 | [-0.0693, +0.0075] | [-0.0648, +0.0169] | 0.28 | 1 | 0.578 | 57% | +0.21 | **noise** |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0026 | [-0.0172, +0.0096] | [-0.0442, +0.0161] | 0.803 | 1 | 0.641 | 57% | -0.19 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ true | -0.0302 | [-0.0572, +0.0011] | [-0.0583, +0.0151] | 0.242 | 1 | 1 | 57% | -0.00 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0571 | [+0.0165, +0.1145] | [+0.0188, +0.1526] | 0.0002 | 0.0104 | 0.0156 | 100% | +1.11 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0363 | [-0.0716, +0.0079] | [-0.0763, +0.0302] | 0.376 | 1 | 0.984 | 57% | +0.04 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0321 | [-0.0460, -0.0174] | [-0.0532, -0.0057] | 0.0102 | 0.367 | 0.172 | 29% | -0.65 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0390 | [-0.0546, -0.0213] | [-0.0619, -0.0103] | 0.001 | 0.04 | 0.0938 | 29% | -0.71 | **real** |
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
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0424 | [+0.0039, +0.0879] | [+0.0094, +0.1061] | 0.0192 | 0.653 | 0.0156 | 100% | +1.68 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0025 | [-0.0352, +0.0391] | [-0.0571, +0.0561] | 0.713 | 1 | 0.188 | 57% | +0.61 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | -0.0101 | [-0.0467, +0.0239] | [-0.0643, +0.0389] | 0.988 | 1 | 0.234 | 57% | +0.53 | **noise** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.1097 | [-0.1481, -0.0740] | [-0.1398, -0.0400] | 0.0002 | 0.0104 | 0.0156 | 0% | -0.75 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0057 | [-0.0186, +0.0045] | [-0.0192, +0.0070] | 0.438 | 1 | 0.562 | 43% | -0.25 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0003 | [-0.0235, +0.0278] | [-0.0263, +0.0509] | 0.611 | 1 | 0.0312 | 86% | +1.13 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0478 | [-0.0811, -0.0070] | [-0.0871, +0.0118] | 0.187 | 1 | 0.328 | 29% | -0.42 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0216 | [-0.0162, +0.0606] | [-0.0134, +0.0728] | 0.163 | 1 | 0.0156 | 100% | +1.40 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0082 | [-0.0417, +0.0212] | [-0.0635, +0.0372] | 0.955 | 1 | 0.203 | 57% | +0.56 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0192 | [-0.0536, +0.0109] | [-0.0728, +0.0260] | 0.663 | 1 | 0.188 | 71% | +0.57 | **noise** |
| nofill vs gaussian @ c01_p2_saropt | -0.0231 | [-0.0716, +0.0271] | [-0.0919, +0.0719] | 0.761 | 1 | 0.156 | 71% | +0.65 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c01_p2_saropt | +0.0359 | [+0.0217, +0.0540] | [+0.0110, +0.0753] | 0.0028 | 0.109 | 0.0938 | 71% | +0.88 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c01_p2_saropt | -0.0590 | [-0.1014, -0.0198] | [-0.1161, +0.0109] | 0.101 | 1 | 0.984 | 57% | +0.00 | **suggestive** |
| nofill vs gaussian @ c02_p2_optonly | -0.1297 | [-0.2033, -0.0386] | [-0.1947, +0.0501] | 0.278 | 1 | 0.812 | 43% | +0.17 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c02_p2_optonly | +0.1005 | [+0.0711, +0.1288] | [+0.0429, +0.1237] | 0.0002 | 0.0104 | 0.0156 | 100% | +1.16 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c02_p2_optonly | -0.2303 | [-0.3117, -0.1266] | [-0.2933, -0.0112] | 0.0278 | 0.917 | 0.922 | 43% | -0.06 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.0938 | [-0.1877, +0.0063] | [-0.2236, +0.1076] | 0.464 | 1 | 0.5 | 71% | +0.26 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c03_p2_focal | +0.0460 | [+0.0283, +0.0676] | [+0.0121, +0.0914] | 0.0122 | 0.427 | 0.109 | 71% | +0.71 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c03_p2_focal | -0.1398 | [-0.2231, -0.0546] | [-0.2572, +0.0228] | 0.153 | 1 | 0.594 | 43% | -0.20 | **suggestive** |
| nofill vs gaussian @ c04_p2_temporal | -0.0413 | [-0.0879, +0.0102] | [-0.0918, +0.0377] | 0.37 | 1 | 0.516 | 86% | +0.23 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c04_p2_temporal | +0.0101 | [+0.0000, +0.0250] | [-0.0006, +0.0396] | 0.0772 | 1 | 0.0781 | 86% | +0.71 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c04_p2_temporal | -0.0514 | [-0.0982, -0.0022] | [-0.1158, +0.0223] | 0.18 | 1 | 0.938 | 71% | -0.13 | **suggestive** |
| nofill vs gaussian @ c06_p2_balanced | +0.0753 | [+0.0137, +0.1250] | [-0.0464, +0.1546] | 0.205 | 1 | 0.141 | 86% | +0.62 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c06_p2_balanced | +0.0455 | [+0.0259, +0.0655] | [+0.0150, +0.0691] | 0.0058 | 0.215 | 0.0781 | 86% | +0.84 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c06_p2_balanced | +0.0298 | [-0.0200, +0.0684] | [-0.0699, +0.1043] | 0.576 | 1 | 0.234 | 86% | +0.51 | **noise** |
| nofill vs gaussian @ c07_p2_stack2 | -0.0141 | [-0.0496, +0.0260] | [-0.0691, +0.0680] | 0.863 | 1 | 0.609 | 71% | +0.12 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c07_p2_stack2 | +0.0150 | [+0.0034, +0.0258] | [-0.0007, +0.0372] | 0.0768 | 1 | 0.391 | 43% | +0.43 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c07_p2_stack2 | -0.0291 | [-0.0582, +0.0044] | [-0.0683, +0.0335] | 0.385 | 1 | 0.875 | 57% | -0.07 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1333 | [-0.2077, -0.0638] | [-0.2086, -0.0248] | 0.0002 | 0.0104 | 0.0156 | 0% | -1.59 | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c08_p2_ftgauss | +0.0251 | [+0.0138, +0.0400] | [+0.0078, +0.0593] | 0.0008 | 0.0328 | 0.0469 | 86% | +0.91 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c08_p2_ftgauss | -0.1584 | [-0.2287, -0.0951] | [-0.2331, -0.0693] | 0.0002 | 0.0104 | 0.0312 | 14% | -1.47 | **real** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1426 | [-0.2192, -0.0694] | [-0.2200, -0.0249] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.56 | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c09_p2_ftfusion | +0.0268 | [+0.0138, +0.0448] | [+0.0066, +0.0676] | 0.0052 | 0.198 | 0.0625 | 71% | +0.82 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c09_p2_ftfusion | -0.1694 | [-0.2427, -0.1033] | [-0.2495, -0.0741] | 0.0002 | 0.0104 | 0.0312 | 14% | -1.42 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

