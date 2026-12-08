### classifier_benchmark_P5_stagea_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0066 | [-0.0393, +0.0238] | [-0.0337, +0.0406] | 0.707 | 1 | 0.469 | 67% | +0.35 | **noise** |
| c03_p2_focal vs c01_p2_saropt @ true | +0.0078 | [-0.0063, +0.0174] | [-0.0341, +0.0196] | 0.811 | 1 | 0.969 | 67% | -0.03 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ true | -0.0144 | [-0.0492, +0.0219] | [-0.0525, +0.0248] | 0.421 | 1 | 0.969 | 67% | +0.01 | **noise** |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0662 | [+0.0194, +0.1315] | [+0.0267, +0.1573] | 0.0002 | 0.0104 | 0.0312 | 100% | +0.99 | **real** |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0298 | [-0.0729, +0.0217] | [-0.0856, +0.0453] | 0.524 | 1 | 0.875 | 50% | -0.03 | **noise** |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0206 | [-0.0344, -0.0053] | [-0.0405, -0.0005] | 0.0328 | 0.886 | 0.344 | 33% | -0.51 | **suggestive** |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0282 | [-0.0431, -0.0115] | [-0.0519, -0.0039] | 0.0188 | 0.545 | 0.188 | 33% | -0.55 | **suggestive** |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.3035 | [-0.3760, -0.1864] | [-0.3160, -0.1236] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.72 | **real** |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0256 | [-0.0599, +0.0178] | [-0.0557, +0.0462] | 0.68 | 1 | 0.969 | 50% | -0.02 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.0453 | [+0.0043, +0.0956] | [-0.0095, +0.1169] | 0.124 | 1 | 0.125 | 67% | +0.78 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0417 | [+0.0087, +0.0734] | [-0.0076, +0.0816] | 0.169 | 1 | 0.438 | 67% | +0.45 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.0677 | [+0.0201, +0.1250] | [+0.0159, +0.1576] | 0.0152 | 0.459 | 0.0625 | 83% | +1.36 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0660 | [-0.0968, -0.0340] | [-0.0822, -0.0305] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.14 | **real** |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0834 | [-0.1185, -0.0473] | [-0.1014, -0.0375] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.29 | **real** |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1752 | [-0.2183, -0.1233] | [-0.1925, -0.0796] | 0.0002 | 0.0104 | 0.0312 | 0% | -0.85 | **real** |
| c03_p2_focal vs c01_p2_saropt @ gaussian | -0.0135 | [-0.0301, -0.0015] | [-0.0298, +0.0024] | 0.108 | 1 | 0.469 | 50% | -0.39 | **suggestive** |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.0594 | [+0.0267, +0.0932] | [+0.0182, +0.1011] | 0.0038 | 0.125 | 0.0625 | 83% | +1.20 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0628 | [-0.1082, -0.0024] | [-0.1092, +0.0342] | 0.303 | 1 | 0.562 | 33% | -0.37 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0629 | [+0.0224, +0.1091] | [+0.0314, +0.1150] | 0.0016 | 0.0576 | 0.0312 | 100% | +1.55 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0213 | [-0.0116, +0.0548] | [-0.0191, +0.0682] | 0.388 | 1 | 0.125 | 67% | +0.95 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.0057 | [-0.0225, +0.0347] | [-0.0220, +0.0500] | 0.589 | 1 | 0.125 | 67% | +0.86 | **noise** |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.1061 | [-0.1360, -0.0740] | [-0.1431, -0.0279] | 0.0002 | 0.0104 | 0.0312 | 0% | -0.79 | **real** |
| c03_p2_focal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0009 | [-0.0106, +0.0093] | [-0.0119, +0.0097] | 0.924 | 1 | 0.688 | 50% | -0.19 | **noise** |
| c04_p2_temporal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0278 | [+0.0014, +0.0558] | [+0.0041, +0.0578] | 0.0262 | 0.734 | 0.0625 | 83% | +1.08 | **suggestive** |
| c06_p2_balanced vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0486 | [-0.0837, -0.0060] | [-0.0894, +0.0117] | 0.171 | 1 | 0.375 | 33% | -0.44 | **suggestive** |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0408 | [+0.0008, +0.0823] | [+0.0173, +0.0814] | 0.0024 | 0.084 | 0.0312 | 100% | +1.25 | **suggestive** |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0099 | [-0.0152, +0.0344] | [-0.0253, +0.0474] | 0.521 | 1 | 0.125 | 67% | +0.91 | **noise** |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0025 | [-0.0261, +0.0212] | [-0.0315, +0.0325] | 0.788 | 1 | 0.0938 | 83% | +1.07 | **noise** |
| nofill vs gaussian @ c01_p2_saropt | +0.0056 | [-0.0364, +0.0494] | [-0.0596, +0.0918] | 0.832 | 1 | 0.25 | 67% | +0.66 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c01_p2_saropt | +0.0438 | [+0.0286, +0.0624] | [+0.0156, +0.0858] | 0.0002 | 0.0104 | 0.0938 | 83% | +1.05 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c01_p2_saropt | -0.0382 | [-0.0737, -0.0044] | [-0.0894, +0.0190] | 0.216 | 1 | 0.969 | 50% | -0.05 | **suggestive** |
| nofill vs gaussian @ c02_p2_optonly | -0.1227 | [-0.1877, -0.0337] | [-0.1895, +0.0532] | 0.311 | 1 | 0.875 | 33% | +0.16 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c02_p2_optonly | +0.1129 | [+0.0762, +0.1458] | [+0.0418, +0.1278] | 0.0002 | 0.0104 | 0.0312 | 100% | +1.39 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c02_p2_optonly | -0.2356 | [-0.3105, -0.1278] | [-0.2893, -0.0149] | 0.014 | 0.448 | 0.875 | 33% | -0.09 | **suggestive** |
| nofill vs gaussian @ c03_p2_focal | -0.0065 | [-0.0753, +0.0742] | [-0.0920, +0.1334] | 0.894 | 1 | 0.188 | 83% | +0.59 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c03_p2_focal | +0.0582 | [+0.0378, +0.0819] | [+0.0221, +0.1023] | 0.0002 | 0.0104 | 0.0938 | 83% | +0.86 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c03_p2_focal | -0.0647 | [-0.1236, +0.0002] | [-0.1315, +0.0441] | 0.506 | 1 | 1 | 50% | +0.01 | **noise** |
| nofill vs gaussian @ c04_p2_temporal | -0.0085 | [-0.0484, +0.0374] | [-0.0472, +0.0565] | 0.794 | 1 | 0.656 | 83% | +0.18 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c04_p2_temporal | +0.0123 | [+0.0024, +0.0273] | [+0.0026, +0.0458] | 0.0024 | 0.084 | 0.0938 | 83% | +0.78 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c04_p2_temporal | -0.0208 | [-0.0626, +0.0253] | [-0.0803, +0.0437] | 0.385 | 1 | 0.875 | 67% | -0.20 | **noise** |
| nofill vs gaussian @ c06_p2_balanced | +0.1101 | [+0.0518, +0.1537] | [-0.0105, +0.1752] | 0.0796 | 1 | 0.156 | 83% | +0.63 | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c06_p2_balanced | +0.0580 | [+0.0340, +0.0806] | [+0.0217, +0.0730] | 0.0002 | 0.0104 | 0.0312 | 100% | +1.34 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c06_p2_balanced | +0.0521 | [+0.0069, +0.0852] | [-0.0382, +0.1151] | 0.304 | 1 | 0.312 | 83% | +0.48 | **suggestive** |
| nofill vs gaussian @ c07_p2_stack2 | +0.0103 | [-0.0230, +0.0466] | [-0.0474, +0.0862] | 0.752 | 1 | 0.531 | 83% | +0.16 | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c07_p2_stack2 | +0.0217 | [+0.0074, +0.0336] | [+0.0020, +0.0427] | 0.0148 | 0.459 | 0.281 | 50% | +0.59 | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c07_p2_stack2 | -0.0113 | [-0.0376, +0.0200] | [-0.0546, +0.0479] | 0.584 | 1 | 0.938 | 67% | -0.07 | **noise** |
| nofill vs gaussian @ c08_p2_ftgauss | -0.0817 | [-0.1393, -0.0332] | [-0.1230, -0.0166] | 0.0002 | 0.0104 | 0.0312 | 0% | -1.44 | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c08_p2_ftgauss | +0.0324 | [+0.0192, +0.0486] | [+0.0127, +0.0669] | 0.0002 | 0.0104 | 0.0625 | 83% | +1.04 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c08_p2_ftgauss | -0.1141 | [-0.1703, -0.0691] | [-0.1644, -0.0432] | 0.0002 | 0.0104 | 0.0625 | 17% | -1.33 | **real** |
| nofill vs gaussian @ c09_p2_ftfusion | -0.0836 | [-0.1424, -0.0327] | [-0.1255, -0.0153] | 0.0002 | 0.0104 | 0.0625 | 0% | -1.53 | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c09_p2_ftfusion | +0.0356 | [+0.0209, +0.0538] | [+0.0124, +0.0776] | 0.0002 | 0.0104 | 0.0625 | 83% | +0.95 | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c09_p2_ftfusion | -0.1191 | [-0.1788, -0.0717] | [-0.1728, -0.0426] | 0.0002 | 0.0104 | 0.0625 | 17% | -1.26 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

