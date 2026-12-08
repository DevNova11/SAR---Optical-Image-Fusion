# Classifier benchmark on val (mIoU vs Dynamic World, weak labels, NOT ground truth)
classifiers: semantics/weights/exp/c01_p2_saropt_s0.pt, semantics/weights/exp/c01_p2_saropt_s1.pt, semantics/weights/exp/c01_p2_saropt_s2.pt, semantics/weights/exp/c02_p2_optonly_s0.pt, semantics/weights/exp/c02_p2_optonly_s1.pt, semantics/weights/exp/c02_p2_optonly_s2.pt, semantics/weights/exp/c03_p2_focal_s0.pt, semantics/weights/exp/c03_p2_focal_s1.pt, semantics/weights/exp/c03_p2_focal_s2.pt, semantics/weights/exp/c04_p2_temporal_s0.pt, semantics/weights/exp/c04_p2_temporal_s1.pt, semantics/weights/exp/c04_p2_temporal_s2.pt, semantics/weights/exp/c06_p2_balanced_s0.pt, semantics/weights/exp/c06_p2_balanced_s1.pt, semantics/weights/exp/c06_p2_balanced_s2.pt, semantics/weights/exp/c07_p2_stack2_s0.pt, semantics/weights/exp/c07_p2_stack2_s1.pt, semantics/weights/exp/c07_p2_stack2_s2.pt, semantics/weights/exp/c08_p2_ftgauss_s0.pt, semantics/weights/exp/c08_p2_ftgauss_s1.pt, semantics/weights/exp/c08_p2_ftgauss_s2.pt, semantics/weights/exp/c09_p2_ftfusion_s0.pt, semantics/weights/exp/c09_p2_ftfusion_s1.pt, semantics/weights/exp/c09_p2_ftfusion_s2.pt
fusion: fusion/weights/exp/p2_crcdnet_s0.pt, fusion/weights/exp/p2_crcdnet_s1.pt, fusion/weights/exp/p2_crcdnet_s2.pt, fusion/weights/exp/p2_crcdnet_s3.pt
temperatures fitted on: select
Rows = pipeline | family. mIoU mean ± std over members; CIs pool members and bootstrap AOIs.

| checkpoint | T | NLL T=1 | NLL T (fit split) | px |
|---|---|---|---|---|
| c01_p2_saropt_s0 | 2.25 | 1.425 | 1.135 | 875665 |
| c01_p2_saropt_s1 | 2.16 | 1.389 | 1.141 | 875665 |
| c01_p2_saropt_s2 | 2.30 | 1.448 | 1.141 | 875665 |
| c02_p2_optonly_s0 | 4.43 | 2.418 | 1.434 | 875665 |
| c02_p2_optonly_s1 | 5.00 | 2.594 | 1.469 | 875665 |
| c02_p2_optonly_s2 | 4.28 | 2.325 | 1.442 | 875665 |
| c03_p2_focal_s0 | 2.40 | 1.511 | 1.275 | 875665 |
| c03_p2_focal_s1 | 2.28 | 1.499 | 1.282 | 875665 |
| c03_p2_focal_s2 | 1.07 | 1.185 | 1.183 | 875665 |
| c04_p2_temporal_s0 | 1.71 | 1.023 | 0.898 | 875665 |
| c04_p2_temporal_s1 | 1.58 | 0.969 | 0.885 | 875665 |
| c04_p2_temporal_s2 | 1.65 | 1.025 | 0.932 | 875665 |
| c06_p2_balanced_s0 | 3.69 | 2.119 | 1.356 | 875665 |
| c06_p2_balanced_s1 | 3.13 | 1.864 | 1.273 | 875665 |
| c06_p2_balanced_s2 | 4.18 | 2.361 | 1.394 | 875665 |
| c07_p2_stack2_s0 | 1.37 | 0.741 | 0.706 | 875665 |
| c07_p2_stack2_s1 | 1.33 | 0.690 | 0.660 | 875665 |
| c07_p2_stack2_s2 | 1.26 | 0.704 | 0.684 | 875665 |
| c08_p2_ftgauss_s0 | 1.50 | 0.980 | 0.919 | 875665 |
| c08_p2_ftgauss_s1 | 1.40 | 0.925 | 0.884 | 875665 |
| c08_p2_ftgauss_s2 | 1.55 | 0.944 | 0.873 | 875665 |
| c09_p2_ftfusion_s0 | 1.55 | 1.010 | 0.937 | 875665 |
| c09_p2_ftfusion_s1 | 1.42 | 0.929 | 0.883 | 875665 |
| c09_p2_ftfusion_s2 | 1.59 | 0.950 | 0.871 | 875665 |

## low_10 (hidden pixels; reference family: c01_p2_saropt)
| pipeline | family | mIoU (mean ± std, n) | AOI 95% CI | Forest | Agriculture | Urban | Bare Land | Water | whole-scene mIoU | ECE raw → cal |
|---|---|---|---|---|---|---|---|---|---|---|
| fusion:p2_crcdnet | c01_p2_saropt | 0.411 ± 0.010 (n=12) | [0.253, 0.435] | 0.48 | 0.19 | 0.34 | 0.39 | 0.66 | 0.605 | 0.203 → 0.061 |
| fusion:p2_crcdnet | c02_p2_optonly | 0.326 ± 0.016 (n=12) | [0.177, 0.366] | 0.47 | 0.13 | 0.06 | 0.34 | 0.62 | 0.549 | 0.327 → 0.136 |
| fusion:p2_crcdnet | c03_p2_focal | 0.410 ± 0.046 (n=12) | [0.245, 0.428] | 0.45 | 0.20 | 0.33 | 0.43 | 0.66 | 0.562 | 0.065 → 0.071 |
| fusion:p2_crcdnet | c04_p2_temporal | 0.616 ± 0.020 (n=12) | [0.304, 0.619] | 0.56 | 0.29 | 0.63 | 0.76 | 0.84 | 0.658 | 0.050 → 0.072 |
| fusion:p2_crcdnet | c06_p2_balanced | 0.354 ± 0.006 (n=12) | [0.164, 0.392] | 0.40 | 0.16 | 0.11 | 0.44 | 0.67 | 0.670 | 0.328 → 0.081 |
| fusion:p2_crcdnet | c07_p2_stack2 | 0.687 ± 0.019 (n=12) | [0.395, 0.701] | 0.59 | 0.35 | 0.82 | 0.80 | 0.88 | 0.691 | 0.029 → 0.037 |
| fusion:p2_crcdnet | c08_p2_ftgauss | 0.520 ± 0.014 (n=12) | [0.358, 0.520] | 0.53 | 0.32 | 0.68 | 0.41 | 0.66 | 0.605 | 0.060 → 0.038 |
| fusion:p2_crcdnet | c09_p2_ftfusion | 0.526 ± 0.016 (n=12) | [0.360, 0.527] | 0.53 | 0.32 | 0.69 | 0.44 | 0.66 | 0.604 | 0.065 → 0.039 |
| gaussian | c01_p2_saropt | 0.387 ± 0.032 (n=3) | [0.243, 0.411] | 0.48 | 0.20 | 0.30 | 0.32 | 0.63 | 0.602 | 0.210 → 0.054 |
| gaussian | c02_p2_optonly | 0.302 ± 0.025 (n=3) | [0.165, 0.345] | 0.45 | 0.14 | 0.07 | 0.25 | 0.60 | 0.546 | 0.346 → 0.115 |
| gaussian | c03_p2_focal | 0.392 ± 0.058 (n=3) | [0.243, 0.411] | 0.45 | 0.19 | 0.32 | 0.36 | 0.65 | 0.559 | 0.066 → 0.064 |
| gaussian | c04_p2_temporal | 0.610 ± 0.026 (n=3) | [0.300, 0.615] | 0.56 | 0.30 | 0.62 | 0.74 | 0.83 | 0.658 | 0.052 → 0.070 |
| gaussian | c06_p2_balanced | 0.350 ± 0.007 (n=3) | [0.163, 0.392] | 0.39 | 0.16 | 0.10 | 0.46 | 0.63 | 0.669 | 0.332 → 0.085 |
| gaussian | c07_p2_stack2 | 0.683 ± 0.016 (n=3) | [0.391, 0.696] | 0.59 | 0.35 | 0.82 | 0.79 | 0.87 | 0.691 | 0.030 → 0.036 |
| gaussian | c08_p2_ftgauss | 0.510 ± 0.007 (n=3) | [0.363, 0.513] | 0.54 | 0.34 | 0.67 | 0.36 | 0.65 | 0.604 | 0.059 → 0.043 |
| gaussian | c09_p2_ftfusion | 0.515 ± 0.028 (n=3) | [0.356, 0.520] | 0.53 | 0.34 | 0.67 | 0.40 | 0.65 | 0.602 | 0.069 → 0.040 |
| nofill | c01_p2_saropt | 0.435 ± 0.015 (n=3) | [0.272, 0.440] | 0.38 | 0.25 | 0.62 | 0.34 | 0.60 | 0.612 | 0.101 → 0.136 |
| nofill | c02_p2_optonly | 0.205 ± 0.025 (n=3) | [0.152, 0.236] | 0.32 | 0.07 | 0.42 | 0.12 | 0.11 | 0.537 | 0.152 → 0.128 |
| nofill | c03_p2_focal | 0.391 ± 0.054 (n=3) | [0.251, 0.406] | 0.31 | 0.25 | 0.59 | 0.22 | 0.58 | 0.561 | 0.054 → 0.172 |
| nofill | c04_p2_temporal | 0.662 ± 0.017 (n=3) | [0.344, 0.678] | 0.51 | 0.31 | 0.87 | 0.74 | 0.89 | 0.666 | 0.042 → 0.102 |
| nofill | c06_p2_balanced | 0.479 ± 0.011 (n=3) | [0.303, 0.497] | 0.44 | 0.30 | 0.61 | 0.43 | 0.62 | 0.700 | 0.072 → 0.280 |
| nofill | c07_p2_stack2 | 0.694 ± 0.015 (n=3) | [0.392, 0.709] | 0.57 | 0.35 | 0.85 | 0.80 | 0.90 | 0.692 | 0.013 → 0.051 |
| nofill | c08_p2_ftgauss | 0.384 ± 0.049 (n=3) | [0.263, 0.416] | 0.30 | 0.27 | 0.61 | 0.16 | 0.58 | 0.583 | 0.172 → 0.074 |
| nofill | c09_p2_ftfusion | 0.378 ± 0.069 (n=3) | [0.254, 0.407] | 0.27 | 0.26 | 0.61 | 0.17 | 0.58 | 0.580 | 0.177 → 0.068 |
| true | c01_p2_saropt | 0.693 ± 0.063 (n=3) | [0.511, 0.708] | 0.69 | 0.42 | 0.82 | 0.59 | 0.94 | 0.654 | 0.027 → 0.171 |
| true | c02_p2_optonly | 0.638 ± 0.086 (n=3) | [0.493, 0.655] | 0.72 | 0.43 | 0.77 | 0.32 | 0.95 | 0.605 | 0.047 → 0.379 |
| true | c03_p2_focal | 0.615 ± 0.057 (n=3) | [0.469, 0.626] | 0.65 | 0.38 | 0.81 | 0.37 | 0.86 | 0.598 | 0.127 → 0.282 |
| true | c04_p2_temporal | 0.708 ± 0.039 (n=3) | [0.461, 0.724] | 0.65 | 0.40 | 0.84 | 0.70 | 0.95 | 0.673 | 0.030 → 0.072 |
| true | c06_p2_balanced | 0.786 ± 0.007 (n=3) | [0.516, 0.799] | 0.70 | 0.45 | 0.91 | 0.91 | 0.96 | 0.749 | 0.014 → 0.339 |
| true | c07_p2_stack2 | 0.742 ± 0.006 (n=3) | [0.446, 0.759] | 0.63 | 0.39 | 0.89 | 0.86 | 0.93 | 0.699 | 0.016 → 0.035 |
| true | c08_p2_ftgauss | 0.671 ± 0.043 (n=3) | [0.491, 0.683] | 0.69 | 0.38 | 0.80 | 0.58 | 0.90 | 0.627 | 0.026 → 0.089 |
| true | c09_p2_ftfusion | 0.676 ± 0.045 (n=3) | [0.495, 0.688] | 0.69 | 0.38 | 0.81 | 0.61 | 0.90 | 0.624 | 0.024 → 0.089 |

| contrast (mIoU, hidden) | diff | scene 95% CI | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0559 | [-0.0959, +0.0037] | [-0.0956, +0.0460] | 1.000 | noise |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0782 | [-0.1059, -0.0563] | [-0.1010, +0.0014] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true | +0.0153 | [-0.0180, +0.0279] | [-0.0622, +0.0299] | 1.000 | noise |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0931 | [+0.0632, +0.1198] | [-0.0007, +0.1319] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true | +0.0492 | [+0.0057, +0.0743] | [-0.0776, +0.0784] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0215 | [-0.0379, -0.0078] | [-0.0532, -0.0010] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0169 | [-0.0329, -0.0043] | [-0.0492, -0.0013] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2303 | [-0.2819, -0.1629] | [-0.2493, -0.0527] | 0.039 | real |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0461 | [-0.0765, -0.0186] | [-0.0705, -0.0072] | 0.270 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.2240 | [+0.1388, +0.2724] | [+0.0707, +0.2735] | 0.026 | real |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0403 | [+0.0079, +0.0775] | [+0.0032, +0.0641] | 0.841 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.2552 | [+0.1888, +0.3040] | [+0.1054, +0.3016] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0538 | [-0.0868, -0.0180] | [-0.0799, +0.0140] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0587 | [-0.0939, -0.0216] | [-0.0849, +0.0083] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.0841 | [-0.1170, -0.0541] | [-0.1089, -0.0352] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ gaussian | +0.0068 | [-0.0258, +0.0253] | [-0.0151, +0.0315] | 1.000 | noise |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.2229 | [+0.1368, +0.2617] | [+0.0590, +0.2430] | 0.026 | real |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0376 | [-0.0799, -0.0103] | [-0.1011, +0.0086] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.2960 | [+0.2226, +0.3433] | [+0.1365, +0.3241] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.1242 | [+0.0774, +0.1582] | [+0.0317, +0.1540] | 0.266 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.1301 | [+0.0813, +0.1667] | [+0.0400, +0.1585] | 0.026 | real |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0848 | [-0.1128, -0.0563] | [-0.1134, -0.0318] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0009 | [-0.0259, +0.0169] | [-0.0143, +0.0103] | 1.000 | noise |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.2047 | [+0.1196, +0.2485] | [+0.0408, +0.2283] | 0.416 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0572 | [-0.0861, -0.0307] | [-0.1048, -0.0153] | 0.340 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.2757 | [+0.1981, +0.3268] | [+0.1191, +0.3167] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1091 | [+0.0707, +0.1354] | [+0.0202, +0.1325] | 0.416 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1158 | [+0.0755, +0.1433] | [+0.0269, +0.1404] | 0.266 | suggestive |
| nofill vs gaussian @ c01_p2_saropt | +0.0512 | [+0.0046, +0.0900] | [-0.0141, +0.0623] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0240 | [+0.0084, +0.0421] | [+0.0057, +0.0408] | 0.952 | suggestive |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | +0.0273 | [-0.0242, +0.0632] | [-0.0349, +0.0406] | 1.000 | noise |
| nofill vs gaussian @ c02_p2_optonly | -0.0950 | [-0.1382, -0.0449] | [-0.1549, +0.0579] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0233 | [+0.0105, +0.0376] | [+0.0117, +0.0342] | 0.280 | suggestive |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.1182 | [-0.1651, -0.0643] | [-0.1747, +0.0413] | 1.000 | suggestive |
| nofill vs gaussian @ c03_p2_focal | -0.0016 | [-0.0380, +0.0316] | [-0.0772, +0.0354] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0181 | [+0.0079, +0.0312] | [+0.0019, +0.0225] | 0.026 | real |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.0197 | [-0.0553, +0.0087] | [-0.0942, +0.0248] | 1.000 | noise |
| nofill vs gaussian @ c04_p2_temporal | +0.0524 | [-0.0067, +0.1120] | [-0.0389, +0.1192] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0057 | [-0.0029, +0.0150] | [-0.0059, +0.0184] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | +0.0466 | [-0.0083, +0.1005] | [-0.0330, +0.1050] | 1.000 | noise |
| nofill vs gaussian @ c06_p2_balanced | +0.1292 | [+0.0636, +0.2119] | [+0.0431, +0.1680] | 0.450 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | +0.0044 | [-0.0136, +0.0262] | [-0.0130, +0.0309] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.1248 | [+0.0540, +0.1972] | [+0.0482, +0.1484] | 0.363 | suggestive |
| nofill vs gaussian @ c07_p2_stack2 | +0.0105 | [-0.0154, +0.0317] | [-0.0512, +0.0288] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0037 | [-0.0039, +0.0150] | [-0.0170, +0.0089] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | +0.0068 | [-0.0183, +0.0234] | [-0.0352, +0.0207] | 1.000 | noise |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1267 | [-0.1668, -0.0883] | [-0.1297, -0.0776] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0089 | [-0.0057, +0.0215] | [-0.0116, +0.0199] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1356 | [-0.1805, -0.0941] | [-0.1461, -0.0716] | 0.026 | real |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1376 | [-0.1777, -0.0954] | [-0.1415, -0.0751] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0096 | [-0.0052, +0.0255] | [-0.0076, +0.0215] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1472 | [-0.1909, -0.1036] | [-0.1569, -0.0767] | 0.026 | real |

Per-class contrasts that are real or suggestive (Holm over the per-class family):
| contrast | IoU diff | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true : Bare Land | -0.2716 | [-0.2827, +0.0999] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Forest | -0.0388 | [-0.0693, +0.0128] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Agriculture | -0.0407 | [-0.0458, -0.0172] | 0.580 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Bare Land | -0.2212 | [-0.2266, +0.0085] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true : Forest | -0.0457 | [-0.0978, -0.0170] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true : Agriculture | -0.0268 | [-0.0900, -0.0125] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true : Water | +0.0169 | [-0.2151, +0.0263] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Agriculture | +0.0265 | [+0.0076, +0.0333] | 0.070 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Urban | +0.0952 | [+0.0047, +0.2878] | 0.526 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Bare Land | +0.3122 | [+0.0000, +0.3142] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Water | +0.0224 | [-0.0439, +0.0313] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Forest | -0.0600 | [-0.1066, -0.0098] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Agriculture | -0.0304 | [-0.0561, -0.0116] | 0.297 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Urban | +0.0699 | [-0.0043, +0.2283] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Bare Land | +0.2714 | [+0.0000, +0.2822] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Agriculture | -0.0431 | [-0.1598, -0.0242] | 0.070 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Urban | -0.0148 | [-0.0545, -0.0008] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Water | -0.0391 | [-0.0646, +0.0392] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Agriculture | -0.0456 | [-0.1594, -0.0279] | 0.070 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Water | -0.0399 | [-0.0655, +0.0534] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Agriculture | -0.1814 | [-0.2310, -0.0084] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Urban | -0.2002 | [-0.2237, -0.1179] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Bare Land | -0.2200 | [-0.2383, +0.0091] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Water | -0.4914 | [-0.7267, +0.0053] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Forest | -0.0664 | [-0.1364, -0.0112] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Urban | -0.0305 | [-0.0840, -0.0140] | 0.070 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Bare Land | -0.1223 | [-0.1343, +0.0000] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Forest | +0.1269 | [+0.0232, +0.2458] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Agriculture | +0.0550 | [+0.0102, +0.0799] | 0.413 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Urban | +0.2472 | [+0.1757, +0.3350] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Bare Land | +0.3988 | [+0.0000, +0.4590] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Water | +0.2922 | [-0.0561, +0.4146] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Forest | +0.0623 | [-0.0081, +0.1283] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Agriculture | +0.0503 | [+0.0040, +0.0563] | 0.896 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Water | +0.0213 | [+0.0020, +0.1047] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Forest | +0.1940 | [+0.0655, +0.3419] | 0.678 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Agriculture | +0.0985 | [+0.0265, +0.1392] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Urban | +0.2296 | [+0.0747, +0.3261] | 0.580 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Bare Land | +0.4544 | [+0.0000, +0.4713] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Water | +0.2996 | [+0.0727, +0.4112] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Forest | -0.0802 | [-0.1568, +0.0129] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Bare Land | -0.1780 | [-0.1949, +0.0000] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Forest | -0.1054 | [-0.1892, +0.0011] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Bare Land | -0.1718 | [-0.1886, +0.0000] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Agriculture | -0.0564 | [-0.0883, +0.0001] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Urban | -0.2359 | [-0.3053, -0.0912] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Bare Land | -0.0685 | [-0.0691, +0.0000] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ gaussian : Water | +0.0156 | [+0.0127, +0.0977] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Forest | +0.0891 | [+0.0222, +0.1244] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Agriculture | +0.0964 | [+0.0066, +0.1161] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Urban | +0.3177 | [+0.1730, +0.3948] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Bare Land | +0.4151 | [+0.0000, +0.4351] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Water | +0.1961 | [-0.2216, +0.2510] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Forest | -0.0829 | [-0.1911, -0.0201] | 0.070 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Agriculture | -0.0356 | [-0.0498, -0.0011] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Urban | -0.2064 | [-0.2777, -0.0000] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Bare Land | +0.1410 | [+0.0000, +0.1475] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Forest | +0.1095 | [-0.0368, +0.2736] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Agriculture | +0.1497 | [+0.0111, +0.1793] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Urban | +0.5196 | [+0.2980, +0.5800] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Bare Land | +0.4669 | [+0.0000, +0.4790] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Water | +0.2341 | [-0.0751, +0.3047] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Forest | +0.0644 | [+0.0264, +0.0983] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Agriculture | +0.1415 | [+0.0027, +0.1736] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Urban | +0.3631 | [+0.0596, +0.5004] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Forest | +0.0572 | [+0.0179, +0.0852] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Agriculture | +0.1407 | [-0.0063, +0.1800] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Urban | +0.3622 | [+0.0748, +0.5069] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | -0.0579 | [-0.0835, +0.0074] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2735 | [-0.3450, -0.1421] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | -0.0499 | [-0.0510, +0.0000] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0321 | [-0.0831, +0.0046] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.0105 | [-0.0287, -0.0003] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0797 | [-0.0372, +0.1086] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.0969 | [+0.0104, +0.1194] | 0.580 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2941 | [+0.1851, +0.3404] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.3729 | [+0.0000, +0.3927] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.1797 | [-0.2761, +0.2723] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0853 | [-0.1812, -0.0325] | 0.070 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | -0.0286 | [-0.0440, +0.0014] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2301 | [-0.2945, -0.0964] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.0495 | [+0.0000, +0.0621] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.1088 | [-0.0343, +0.2689] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1571 | [+0.0285, +0.1821] | 0.240 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.4849 | [+0.2134, +0.5855] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.4096 | [+0.0000, +0.4254] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.2183 | [-0.1246, +0.3302] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0451 | [-0.0098, +0.0850] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1250 | [+0.0011, +0.1563] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.3454 | [+0.0191, +0.4620] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.0280 | [-0.0417, +0.0306] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0450 | [-0.0140, +0.0778] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1334 | [+0.0028, +0.1696] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.3478 | [+0.0280, +0.4703] | 1.000 | suggestive |

## headline_25 (hidden pixels; reference family: c01_p2_saropt)
| pipeline | family | mIoU (mean ± std, n) | AOI 95% CI | Forest | Agriculture | Urban | Bare Land | Water | whole-scene mIoU | ECE raw → cal |
|---|---|---|---|---|---|---|---|---|---|---|
| fusion:p2_crcdnet | c01_p2_saropt | 0.420 ± 0.013 (n=12) | [0.248, 0.443] | 0.52 | 0.20 | 0.34 | 0.32 | 0.71 | 0.571 | 0.184 → 0.050 |
| fusion:p2_crcdnet | c02_p2_optonly | 0.348 ± 0.016 (n=12) | [0.163, 0.398] | 0.48 | 0.13 | 0.08 | 0.42 | 0.63 | 0.517 | 0.293 → 0.137 |
| fusion:p2_crcdnet | c03_p2_focal | 0.420 ± 0.038 (n=12) | [0.248, 0.443] | 0.51 | 0.22 | 0.34 | 0.34 | 0.70 | 0.540 | 0.037 → 0.106 |
| fusion:p2_crcdnet | c04_p2_temporal | 0.593 ± 0.019 (n=12) | [0.352, 0.594] | 0.59 | 0.33 | 0.59 | 0.60 | 0.85 | 0.653 | 0.047 → 0.071 |
| fusion:p2_crcdnet | c06_p2_balanced | 0.384 ± 0.011 (n=12) | [0.171, 0.433] | 0.43 | 0.18 | 0.13 | 0.46 | 0.70 | 0.618 | 0.260 → 0.098 |
| fusion:p2_crcdnet | c07_p2_stack2 | 0.643 ± 0.022 (n=12) | [0.455, 0.662] | 0.62 | 0.39 | 0.73 | 0.58 | 0.88 | 0.686 | 0.047 → 0.027 |
| fusion:p2_crcdnet | c08_p2_ftgauss | 0.513 ± 0.013 (n=12) | [0.392, 0.524] | 0.57 | 0.34 | 0.61 | 0.32 | 0.73 | 0.590 | 0.081 → 0.075 |
| fusion:p2_crcdnet | c09_p2_ftfusion | 0.514 ± 0.016 (n=12) | [0.390, 0.525] | 0.57 | 0.34 | 0.61 | 0.33 | 0.72 | 0.590 | 0.087 → 0.073 |
| gaussian | c01_p2_saropt | 0.397 ± 0.034 (n=3) | [0.245, 0.427] | 0.51 | 0.21 | 0.32 | 0.27 | 0.67 | 0.562 | 0.194 → 0.038 |
| gaussian | c02_p2_optonly | 0.318 ± 0.035 (n=3) | [0.146, 0.380] | 0.47 | 0.14 | 0.08 | 0.31 | 0.58 | 0.504 | 0.316 → 0.105 |
| gaussian | c03_p2_focal | 0.398 ± 0.037 (n=3) | [0.244, 0.422] | 0.51 | 0.21 | 0.33 | 0.27 | 0.68 | 0.531 | 0.050 → 0.089 |
| gaussian | c04_p2_temporal | 0.582 ± 0.021 (n=3) | [0.353, 0.582] | 0.60 | 0.33 | 0.58 | 0.55 | 0.85 | 0.649 | 0.055 → 0.065 |
| gaussian | c06_p2_balanced | 0.389 ± 0.008 (n=3) | [0.161, 0.454] | 0.44 | 0.19 | 0.13 | 0.51 | 0.67 | 0.620 | 0.257 → 0.103 |
| gaussian | c07_p2_stack2 | 0.641 ± 0.026 (n=3) | [0.438, 0.658] | 0.62 | 0.39 | 0.73 | 0.59 | 0.87 | 0.686 | 0.046 → 0.026 |
| gaussian | c08_p2_ftgauss | 0.508 ± 0.021 (n=3) | [0.393, 0.529] | 0.58 | 0.37 | 0.59 | 0.29 | 0.71 | 0.588 | 0.085 → 0.083 |
| gaussian | c09_p2_ftfusion | 0.501 ± 0.027 (n=3) | [0.383, 0.524] | 0.57 | 0.36 | 0.59 | 0.31 | 0.69 | 0.584 | 0.099 → 0.073 |
| nofill | c01_p2_saropt | 0.439 ± 0.003 (n=3) | [0.323, 0.461] | 0.42 | 0.29 | 0.57 | 0.25 | 0.68 | 0.579 | 0.106 → 0.134 |
| nofill | c02_p2_optonly | 0.185 ± 0.026 (n=3) | [0.141, 0.219] | 0.28 | 0.06 | 0.37 | 0.13 | 0.10 | 0.460 | 0.200 → 0.074 |
| nofill | c03_p2_focal | 0.396 ± 0.056 (n=3) | [0.289, 0.437] | 0.35 | 0.29 | 0.53 | 0.15 | 0.66 | 0.531 | 0.044 → 0.179 |
| nofill | c04_p2_temporal | 0.633 ± 0.017 (n=3) | [0.403, 0.648] | 0.51 | 0.36 | 0.80 | 0.61 | 0.89 | 0.667 | 0.032 → 0.099 |
| nofill | c06_p2_balanced | 0.472 ± 0.016 (n=3) | [0.349, 0.480] | 0.45 | 0.34 | 0.54 | 0.35 | 0.69 | 0.652 | 0.086 → 0.271 |
| nofill | c07_p2_stack2 | 0.640 ± 0.025 (n=3) | [0.443, 0.657] | 0.60 | 0.38 | 0.75 | 0.57 | 0.89 | 0.685 | 0.039 → 0.050 |
| nofill | c08_p2_ftgauss | 0.383 ± 0.053 (n=3) | [0.284, 0.435] | 0.31 | 0.28 | 0.54 | 0.12 | 0.66 | 0.544 | 0.191 → 0.090 |
| nofill | c09_p2_ftfusion | 0.373 ± 0.066 (n=3) | [0.273, 0.426] | 0.28 | 0.28 | 0.54 | 0.12 | 0.66 | 0.541 | 0.200 → 0.093 |
| true | c01_p2_saropt | 0.647 ± 0.047 (n=3) | [0.517, 0.671] | 0.69 | 0.43 | 0.71 | 0.44 | 0.96 | 0.654 | 0.068 → 0.148 |
| true | c02_p2_optonly | 0.600 ± 0.078 (n=3) | [0.478, 0.635] | 0.67 | 0.38 | 0.68 | 0.30 | 0.97 | 0.605 | 0.090 → 0.335 |
| true | c03_p2_focal | 0.591 ± 0.038 (n=3) | [0.468, 0.616] | 0.67 | 0.40 | 0.70 | 0.29 | 0.89 | 0.598 | 0.094 → 0.246 |
| true | c04_p2_temporal | 0.661 ± 0.025 (n=3) | [0.496, 0.686] | 0.66 | 0.45 | 0.73 | 0.50 | 0.96 | 0.673 | 0.059 → 0.042 |
| true | c06_p2_balanced | 0.730 ± 0.012 (n=3) | [0.533, 0.747] | 0.69 | 0.46 | 0.81 | 0.71 | 0.97 | 0.749 | 0.036 → 0.316 |
| true | c07_p2_stack2 | 0.682 ± 0.007 (n=3) | [0.477, 0.706] | 0.64 | 0.42 | 0.78 | 0.64 | 0.93 | 0.699 | 0.044 → 0.026 |
| true | c08_p2_ftgauss | 0.623 ± 0.032 (n=3) | [0.483, 0.640] | 0.68 | 0.37 | 0.69 | 0.44 | 0.94 | 0.627 | 0.071 → 0.112 |
| true | c09_p2_ftfusion | 0.619 ± 0.033 (n=3) | [0.479, 0.638] | 0.67 | 0.37 | 0.69 | 0.43 | 0.93 | 0.624 | 0.070 → 0.107 |

| contrast (mIoU, hidden) | diff | scene 95% CI | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0477 | [-0.0879, -0.0019] | [-0.0725, +0.0168] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0565 | [-0.0759, -0.0201] | [-0.0721, +0.0079] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true | +0.0141 | [-0.0027, +0.0283] | [-0.0326, +0.0235] | 1.000 | noise |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0832 | [+0.0633, +0.1011] | [-0.0021, +0.0975] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true | +0.0349 | [+0.0130, +0.0483] | [-0.0560, +0.0471] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0234 | [-0.0388, -0.0066] | [-0.0478, -0.0007] | 0.999 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0274 | [-0.0425, -0.0135] | [-0.0489, -0.0105] | 0.026 | real |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2526 | [-0.3136, -0.1926] | [-0.2684, -0.1332] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0438 | [-0.0773, -0.0198] | [-0.0629, -0.0091] | 0.117 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.1922 | [+0.1289, +0.2308] | [+0.0403, +0.2356] | 0.247 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0313 | [+0.0074, +0.0467] | [-0.0039, +0.0482] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.1990 | [+0.1334, +0.2565] | [+0.0717, +0.2443] | 0.040 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0565 | [-0.0864, -0.0297] | [-0.0713, -0.0072] | 0.768 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0651 | [-0.0948, -0.0381] | [-0.0812, -0.0136] | 0.388 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.0783 | [-0.1299, -0.0407] | [-0.1366, -0.0323] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ gaussian | +0.0024 | [-0.0220, +0.0253] | [-0.0093, +0.0146] | 1.000 | noise |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.1846 | [+0.1253, +0.2470] | [+0.1006, +0.1958] | 0.026 | real |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0085 | [-0.0747, +0.0434] | [-0.1022, +0.0380] | 1.000 | noise |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.2443 | [+0.1811, +0.3012] | [+0.1383, +0.2739] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.1126 | [+0.0659, +0.1543] | [+0.0287, +0.1791] | 0.432 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.1069 | [+0.0557, +0.1541] | [+0.0189, +0.1721] | 0.735 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0716 | [-0.1318, -0.0148] | [-0.1413, -0.0279] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0016 | [-0.0144, +0.0139] | [-0.0053, +0.0042] | 1.000 | noise |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1721 | [+0.1236, +0.2213] | [+0.0847, +0.1851] | 0.026 | real |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0365 | [-0.0924, +0.0199] | [-0.1033, -0.0017] | 0.957 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.2224 | [+0.1616, +0.2758] | [+0.1137, +0.2640] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0934 | [+0.0535, +0.1268] | [+0.0155, +0.1642] | 0.759 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0947 | [+0.0519, +0.1323] | [+0.0145, +0.1670] | 0.810 | suggestive |
| nofill vs gaussian @ c01_p2_saropt | +0.0436 | [-0.0208, +0.1158] | [-0.0347, +0.1252] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0232 | [+0.0108, +0.0348] | [+0.0043, +0.0311] | 0.775 | suggestive |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | +0.0204 | [-0.0365, +0.0857] | [-0.0509, +0.1157] | 1.000 | noise |
| nofill vs gaussian @ c02_p2_optonly | -0.1307 | [-0.1715, -0.0877] | [-0.2056, +0.0607] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0298 | [+0.0088, +0.0607] | [+0.0088, +0.0355] | 0.957 | suggestive |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.1605 | [-0.2035, -0.1081] | [-0.2225, +0.0448] | 1.000 | suggestive |
| nofill vs gaussian @ c03_p2_focal | -0.0027 | [-0.0500, +0.0409] | [-0.0783, +0.0972] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0224 | [+0.0091, +0.0361] | [+0.0011, +0.0232] | 0.735 | suggestive |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.0251 | [-0.0683, +0.0151] | [-0.0983, +0.0953] | 1.000 | noise |
| nofill vs gaussian @ c04_p2_temporal | +0.0513 | [+0.0038, +0.0891] | [-0.0145, +0.0923] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0108 | [-0.0054, +0.0239] | [-0.0105, +0.0183] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | +0.0405 | [+0.0028, +0.0734] | [-0.0169, +0.0801] | 1.000 | suggestive |
| nofill vs gaussian @ c06_p2_balanced | +0.0833 | [-0.0032, +0.1801] | [-0.0298, +0.2388] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | -0.0048 | [-0.0168, +0.0092] | [-0.0300, +0.0153] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.0881 | [+0.0042, +0.1824] | [-0.0075, +0.2276] | 1.000 | suggestive |
| nofill vs gaussian @ c07_p2_stack2 | -0.0017 | [-0.0196, +0.0153] | [-0.0190, +0.0155] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0012 | [-0.0023, +0.0060] | [-0.0035, +0.0169] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | -0.0030 | [-0.0196, +0.0124] | [-0.0186, +0.0093] | 1.000 | noise |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1255 | [-0.1621, -0.0899] | [-0.1381, -0.0632] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0040 | [-0.0044, +0.0118] | [-0.0111, +0.0135] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1295 | [-0.1667, -0.0936] | [-0.1462, -0.0562] | 0.026 | real |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1284 | [-0.1645, -0.0937] | [-0.1375, -0.0652] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0110 | [+0.0024, +0.0199] | [-0.0048, +0.0208] | 1.000 | suggestive |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1394 | [-0.1766, -0.1033] | [-0.1546, -0.0679] | 0.026 | real |

Per-class contrasts that are real or suggestive (Holm over the per-class family):
| contrast | IoU diff | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true : Agriculture | -0.0512 | [-0.0851, -0.0097] | 0.430 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Forest | -0.0208 | [-0.0377, +0.0020] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Agriculture | -0.0324 | [-0.0371, -0.0102] | 0.056 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true : Forest | -0.0294 | [-0.0775, -0.0110] | 0.056 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Agriculture | +0.0294 | [+0.0016, +0.0350] | 0.182 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Urban | +0.0999 | [+0.0007, +0.1595] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Water | +0.0131 | [-0.0337, +0.0161] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Forest | -0.0506 | [-0.1145, -0.0097] | 0.779 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Urban | +0.0664 | [-0.0237, +0.1158] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Agriculture | -0.0604 | [-0.1035, -0.0035] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Urban | -0.0209 | [-0.1034, -0.0024] | 0.391 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Water | -0.0252 | [-0.0608, +0.0433] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Agriculture | -0.0639 | [-0.1041, -0.0136] | 0.546 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Urban | -0.0219 | [-0.1138, +0.0000] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Water | -0.0276 | [-0.0592, +0.0352] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Forest | -0.1397 | [-0.2719, +0.0649] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Agriculture | -0.2260 | [-0.3427, -0.0063] | 0.430 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Urban | -0.1946 | [-0.2742, -0.0479] | 0.056 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Water | -0.5771 | [-0.7858, -0.1549] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Forest | -0.0671 | [-0.1406, +0.0033] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Urban | -0.0330 | [-0.0842, -0.0058] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Forest | +0.0932 | [-0.0661, +0.1945] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Agriculture | +0.0692 | [-0.0013, +0.1189] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Urban | +0.2333 | [+0.1687, +0.2903] | 0.056 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Water | +0.2125 | [-0.1660, +0.3102] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Forest | +0.0300 | [-0.0067, +0.0706] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Agriculture | +0.0490 | [+0.0030, +0.0544] | 0.056 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Forest | +0.1861 | [+0.0100, +0.3484] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Agriculture | +0.0939 | [+0.0058, +0.1570] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Urban | +0.1882 | [+0.0726, +0.3114] | 0.056 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Water | +0.2101 | [+0.0084, +0.2906] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Forest | -0.1055 | [-0.1691, -0.0179] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Forest | -0.1354 | [-0.2064, -0.0343] | 0.182 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Agriculture | -0.0688 | [-0.1017, +0.0003] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Urban | -0.2347 | [-0.3149, -0.1220] | 0.056 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Water | -0.0895 | [-0.1854, -0.0170] | 0.056 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Forest | +0.0857 | [+0.0138, +0.1589] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Agriculture | +0.1186 | [+0.0011, +0.1364] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Urban | +0.2601 | [+0.0844, +0.3758] | 0.056 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Water | +0.1758 | [+0.0055, +0.2140] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Forest | -0.0735 | [-0.1621, -0.0319] | 0.056 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Urban | -0.1860 | [-0.2691, -0.0144] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Forest | +0.1092 | [-0.0428, +0.2292] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Agriculture | +0.1747 | [+0.0127, +0.2122] | 0.352 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Urban | +0.4153 | [+0.1373, +0.5863] | 0.056 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Water | +0.2027 | [+0.1027, +0.2590] | 0.056 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Forest | +0.0724 | [+0.0180, +0.1355] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Agriculture | +0.1535 | [-0.0054, +0.1980] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Urban | +0.2751 | [+0.0143, +0.4672] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Water | +0.0403 | [+0.0089, +0.2088] | 0.056 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Forest | +0.0564 | [+0.0064, +0.0976] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Agriculture | +0.1503 | [-0.0131, +0.2004] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Urban | +0.2721 | [+0.0203, +0.4682] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | -0.0692 | [-0.1137, +0.0036] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2650 | [-0.3376, -0.1573] | 0.056 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Water | -0.0799 | [-0.1528, -0.0181] | 0.056 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0144 | [-0.0463, +0.0008] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.0165 | [-0.0014, +0.0392] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.0046 | [-0.0108, -0.0010] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0716 | [-0.0042, +0.1194] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1261 | [+0.0039, +0.1521] | 0.664 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2490 | [+0.0807, +0.3315] | 0.056 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.1378 | [-0.0091, +0.1962] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0873 | [-0.1622, -0.0483] | 0.056 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2096 | [-0.2800, -0.0751] | 0.056 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.1038 | [-0.0482, +0.2257] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1857 | [+0.0146, +0.2330] | 0.267 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.3921 | [+0.0964, +0.5901] | 0.056 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.1678 | [+0.0440, +0.2696] | 0.056 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0522 | [-0.0030, +0.0902] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1341 | [-0.0045, +0.1775] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2663 | [-0.0011, +0.4409] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0188 | [+0.0077, +0.1849] | 0.056 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0457 | [-0.0066, +0.0823] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1388 | [-0.0052, +0.1840] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2686 | [+0.0037, +0.4452] | 1.000 | suggestive |

## medium_30 (hidden pixels; reference family: c01_p2_saropt)
| pipeline | family | mIoU (mean ± std, n) | AOI 95% CI | Forest | Agriculture | Urban | Bare Land | Water | whole-scene mIoU | ECE raw → cal |
|---|---|---|---|---|---|---|---|---|---|---|
| fusion:p2_crcdnet | c01_p2_saropt | 0.417 ± 0.015 (n=12) | [0.256, 0.442] | 0.55 | 0.22 | 0.39 | 0.29 | 0.64 | 0.548 | 0.190 → 0.041 |
| fusion:p2_crcdnet | c02_p2_optonly | 0.315 ± 0.011 (n=12) | [0.183, 0.346] | 0.52 | 0.15 | 0.07 | 0.30 | 0.55 | 0.479 | 0.315 → 0.122 |
| fusion:p2_crcdnet | c03_p2_focal | 0.426 ± 0.045 (n=12) | [0.250, 0.454] | 0.53 | 0.23 | 0.38 | 0.33 | 0.66 | 0.522 | 0.026 → 0.114 |
| fusion:p2_crcdnet | c04_p2_temporal | 0.595 ± 0.016 (n=12) | [0.325, 0.601] | 0.60 | 0.31 | 0.59 | 0.64 | 0.83 | 0.640 | 0.051 → 0.066 |
| fusion:p2_crcdnet | c06_p2_balanced | 0.351 ± 0.011 (n=12) | [0.178, 0.384] | 0.45 | 0.19 | 0.15 | 0.34 | 0.62 | 0.578 | 0.293 → 0.077 |
| fusion:p2_crcdnet | c07_p2_stack2 | 0.658 ± 0.026 (n=12) | [0.417, 0.675] | 0.64 | 0.38 | 0.78 | 0.63 | 0.86 | 0.681 | 0.035 → 0.027 |
| fusion:p2_crcdnet | c08_p2_ftgauss | 0.508 ± 0.017 (n=12) | [0.358, 0.512] | 0.59 | 0.34 | 0.65 | 0.30 | 0.66 | 0.570 | 0.079 → 0.047 |
| fusion:p2_crcdnet | c09_p2_ftfusion | 0.510 ± 0.021 (n=12) | [0.359, 0.511] | 0.58 | 0.34 | 0.65 | 0.32 | 0.66 | 0.569 | 0.082 → 0.049 |
| gaussian | c01_p2_saropt | 0.411 ± 0.036 (n=3) | [0.256, 0.448] | 0.55 | 0.23 | 0.38 | 0.27 | 0.62 | 0.546 | 0.176 → 0.031 |
| gaussian | c02_p2_optonly | 0.290 ± 0.022 (n=3) | [0.175, 0.337] | 0.50 | 0.16 | 0.07 | 0.21 | 0.51 | 0.468 | 0.334 → 0.104 |
| gaussian | c03_p2_focal | 0.407 ± 0.053 (n=3) | [0.250, 0.440] | 0.53 | 0.23 | 0.38 | 0.28 | 0.63 | 0.514 | 0.037 → 0.103 |
| gaussian | c04_p2_temporal | 0.588 ± 0.018 (n=3) | [0.326, 0.596] | 0.61 | 0.31 | 0.58 | 0.61 | 0.83 | 0.637 | 0.057 → 0.061 |
| gaussian | c06_p2_balanced | 0.350 ± 0.016 (n=3) | [0.169, 0.395] | 0.45 | 0.20 | 0.15 | 0.36 | 0.59 | 0.577 | 0.294 → 0.078 |
| gaussian | c07_p2_stack2 | 0.658 ± 0.029 (n=3) | [0.416, 0.674] | 0.64 | 0.38 | 0.77 | 0.63 | 0.86 | 0.681 | 0.034 → 0.025 |
| gaussian | c08_p2_ftgauss | 0.510 ± 0.025 (n=3) | [0.373, 0.517] | 0.60 | 0.37 | 0.63 | 0.29 | 0.67 | 0.572 | 0.073 → 0.065 |
| gaussian | c09_p2_ftfusion | 0.508 ± 0.034 (n=3) | [0.369, 0.511] | 0.59 | 0.36 | 0.62 | 0.32 | 0.67 | 0.569 | 0.080 → 0.057 |
| nofill | c01_p2_saropt | 0.437 ± 0.011 (n=3) | [0.316, 0.454] | 0.41 | 0.29 | 0.57 | 0.28 | 0.65 | 0.556 | 0.108 → 0.128 |
| nofill | c02_p2_optonly | 0.179 ± 0.017 (n=3) | [0.128, 0.216] | 0.29 | 0.06 | 0.38 | 0.10 | 0.08 | 0.432 | 0.195 → 0.079 |
| nofill | c03_p2_focal | 0.387 ± 0.052 (n=3) | [0.290, 0.427] | 0.35 | 0.29 | 0.54 | 0.13 | 0.63 | 0.505 | 0.043 → 0.168 |
| nofill | c04_p2_temporal | 0.644 ± 0.018 (n=3) | [0.379, 0.658] | 0.53 | 0.34 | 0.81 | 0.65 | 0.89 | 0.657 | 0.032 → 0.106 |
| nofill | c06_p2_balanced | 0.470 ± 0.010 (n=3) | [0.350, 0.471] | 0.44 | 0.32 | 0.53 | 0.39 | 0.67 | 0.633 | 0.082 → 0.269 |
| nofill | c07_p2_stack2 | 0.665 ± 0.017 (n=3) | [0.444, 0.680] | 0.61 | 0.37 | 0.80 | 0.66 | 0.88 | 0.684 | 0.022 → 0.049 |
| nofill | c08_p2_ftgauss | 0.380 ± 0.054 (n=3) | [0.294, 0.428] | 0.30 | 0.28 | 0.55 | 0.13 | 0.64 | 0.520 | 0.195 → 0.096 |
| nofill | c09_p2_ftfusion | 0.371 ± 0.067 (n=3) | [0.284, 0.418] | 0.28 | 0.27 | 0.55 | 0.13 | 0.64 | 0.515 | 0.207 → 0.101 |
| true | c01_p2_saropt | 0.684 ± 0.047 (n=3) | [0.521, 0.699] | 0.72 | 0.44 | 0.76 | 0.54 | 0.95 | 0.654 | 0.042 → 0.161 |
| true | c02_p2_optonly | 0.634 ± 0.080 (n=3) | [0.496, 0.654] | 0.70 | 0.40 | 0.73 | 0.37 | 0.96 | 0.605 | 0.066 → 0.356 |
| true | c03_p2_focal | 0.627 ± 0.038 (n=3) | [0.484, 0.639] | 0.69 | 0.41 | 0.75 | 0.39 | 0.89 | 0.598 | 0.108 → 0.269 |
| true | c04_p2_temporal | 0.687 ± 0.026 (n=3) | [0.481, 0.705] | 0.68 | 0.44 | 0.78 | 0.59 | 0.96 | 0.673 | 0.040 → 0.058 |
| true | c06_p2_balanced | 0.757 ± 0.005 (n=3) | [0.517, 0.770] | 0.72 | 0.47 | 0.84 | 0.78 | 0.97 | 0.749 | 0.023 → 0.324 |
| true | c07_p2_stack2 | 0.707 ± 0.001 (n=3) | [0.474, 0.728] | 0.66 | 0.42 | 0.82 | 0.71 | 0.92 | 0.699 | 0.028 → 0.025 |
| true | c08_p2_ftgauss | 0.660 ± 0.034 (n=3) | [0.485, 0.675] | 0.70 | 0.38 | 0.75 | 0.56 | 0.92 | 0.627 | 0.048 → 0.098 |
| true | c09_p2_ftfusion | 0.661 ± 0.044 (n=3) | [0.483, 0.677] | 0.69 | 0.37 | 0.75 | 0.57 | 0.92 | 0.624 | 0.043 → 0.095 |

| contrast (mIoU, hidden) | diff | scene 95% CI | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0514 | [-0.0886, +0.0005] | [-0.0782, +0.0410] | 1.000 | noise |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0577 | [-0.0727, -0.0315] | [-0.0767, +0.0091] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true | +0.0029 | [-0.0128, +0.0142] | [-0.0440, +0.0110] | 1.000 | noise |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0726 | [+0.0446, +0.0881] | [-0.0114, +0.0899] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true | +0.0228 | [-0.0177, +0.0459] | [-0.0523, +0.0328] | 1.000 | noise |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0241 | [-0.0403, -0.0083] | [-0.0434, -0.0067] | 0.496 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0234 | [-0.0390, -0.0098] | [-0.0449, -0.0100] | 0.026 | real |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2570 | [-0.2957, -0.2118] | [-0.2623, -0.1093] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0502 | [-0.0754, -0.0184] | [-0.0665, -0.0067] | 0.111 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.2056 | [+0.1310, +0.2504] | [+0.0325, +0.2559] | 0.180 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0323 | [+0.0012, +0.0584] | [-0.0059, +0.0451] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.2261 | [+0.1521, +0.2847] | [+0.0769, +0.2736] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0565 | [-0.0743, -0.0307] | [-0.0693, -0.0056] | 0.522 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0652 | [-0.0866, -0.0383] | [-0.0805, -0.0110] | 0.374 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1201 | [-0.1586, -0.0754] | [-0.1459, -0.0765] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ gaussian | -0.0015 | [-0.0213, +0.0134] | [-0.0144, +0.0060] | 1.000 | noise |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.1770 | [+0.1257, +0.2133] | [+0.0617, +0.1855] | 0.026 | real |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0618 | [-0.1147, +0.0035] | [-0.1175, -0.0320] | 0.026 | real |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.2465 | [+0.1898, +0.2976] | [+0.1384, +0.2769] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.1001 | [+0.0601, +0.1394] | [+0.0245, +0.1462] | 0.522 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.0994 | [+0.0579, +0.1392] | [+0.0194, +0.1413] | 0.496 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.1005 | [-0.1475, -0.0457] | [-0.1319, -0.0660] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0111 | [-0.0104, +0.0228] | [-0.0055, +0.0150] | 1.000 | noise |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1778 | [+0.1176, +0.2096] | [+0.0636, +0.1868] | 0.026 | real |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0658 | [-0.1085, -0.0100] | [-0.1066, -0.0397] | 0.026 | real |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.2412 | [+0.1763, +0.2965] | [+0.1324, +0.2763] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0914 | [+0.0560, +0.1265] | [+0.0214, +0.1318] | 0.412 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0944 | [+0.0576, +0.1310] | [+0.0238, +0.1308] | 0.412 | suggestive |
| nofill vs gaussian @ c01_p2_saropt | +0.0270 | [-0.0190, +0.0630] | [-0.0596, +0.0826] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0053 | [-0.0064, +0.0221] | [-0.0077, +0.0130] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | +0.0218 | [-0.0197, +0.0559] | [-0.0551, +0.0794] | 1.000 | noise |
| nofill vs gaussian @ c02_p2_optonly | -0.1099 | [-0.1518, -0.0643] | [-0.1767, +0.0390] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0249 | [+0.0058, +0.0534] | [+0.0051, +0.0318] | 0.737 | suggestive |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.1347 | [-0.1788, -0.0818] | [-0.1901, +0.0273] | 1.000 | suggestive |
| nofill vs gaussian @ c03_p2_focal | -0.0216 | [-0.0685, +0.0325] | [-0.1071, +0.0703] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0179 | [+0.0079, +0.0319] | [+0.0007, +0.0197] | 0.522 | suggestive |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.0395 | [-0.0802, +0.0058] | [-0.1204, +0.0652] | 1.000 | noise |
| nofill vs gaussian @ c04_p2_temporal | +0.0556 | [+0.0068, +0.0942] | [-0.0204, +0.0983] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0061 | [-0.0065, +0.0195] | [-0.0101, +0.0130] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | +0.0496 | [+0.0092, +0.0824] | [-0.0103, +0.0879] | 1.000 | suggestive |
| nofill vs gaussian @ c06_p2_balanced | +0.1211 | [+0.0409, +0.1953] | [+0.0234, +0.2036] | 0.522 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | +0.0013 | [-0.0107, +0.0200] | [-0.0214, +0.0238] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.1198 | [+0.0392, +0.1895] | [+0.0396, +0.1918] | 0.315 | suggestive |
| nofill vs gaussian @ c07_p2_stack2 | +0.0066 | [-0.0135, +0.0221] | [-0.0241, +0.0346] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | -0.0000 | [-0.0036, +0.0033] | [-0.0064, +0.0027] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | +0.0067 | [-0.0112, +0.0208] | [-0.0187, +0.0330] | 1.000 | noise |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1296 | [-0.1655, -0.0900] | [-0.1503, -0.0592] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | -0.0034 | [-0.0158, +0.0113] | [-0.0145, +0.0055] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1262 | [-0.1572, -0.0939] | [-0.1492, -0.0471] | 0.026 | real |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1376 | [-0.1750, -0.0917] | [-0.1529, -0.0620] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0003 | [-0.0132, +0.0179] | [-0.0107, +0.0111] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1379 | [-0.1719, -0.1020] | [-0.1591, -0.0568] | 0.026 | real |

Per-class contrasts that are real or suggestive (Holm over the per-class family):
| contrast | IoU diff | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|
| c03_p2_focal vs c01_p2_saropt @ true : Forest | -0.0222 | [-0.0504, +0.0132] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Agriculture | -0.0350 | [-0.0471, -0.0133] | 0.059 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true : Forest | -0.0383 | [-0.0837, -0.0173] | 0.059 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Agriculture | +0.0324 | [+0.0041, +0.0391] | 0.180 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Urban | +0.0817 | [-0.0086, +0.1596] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Water | +0.0175 | [-0.0823, +0.0197] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Forest | -0.0581 | [-0.1446, -0.0125] | 0.092 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Agriculture | -0.0267 | [-0.0814, -0.0052] | 0.059 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Urban | +0.0593 | [-0.0268, +0.1245] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Agriculture | -0.0649 | [-0.0995, -0.0013] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Water | -0.0312 | [-0.0454, +0.0336] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Forest | -0.0266 | [-0.0608, +0.0096] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Agriculture | -0.0690 | [-0.1014, -0.0105] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Water | -0.0323 | [-0.0470, +0.0247] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Agriculture | -0.2256 | [-0.3011, -0.0114] | 0.059 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Urban | -0.1894 | [-0.2416, -0.0923] | 0.059 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Water | -0.5705 | [-0.7677, -0.1758] | 0.059 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Forest | -0.0541 | [-0.1288, +0.0083] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Forest | +0.1231 | [-0.0229, +0.2269] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Agriculture | +0.0481 | [+0.0021, +0.0816] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Urban | +0.2469 | [+0.1754, +0.3474] | 0.059 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Water | +0.2349 | [-0.1916, +0.3357] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Forest | +0.0355 | [-0.0053, +0.0769] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Agriculture | +0.0339 | [+0.0038, +0.0385] | 0.092 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Urban | -0.0332 | [-0.0589, +0.0173] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Forest | +0.2048 | [+0.0287, +0.3605] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Agriculture | +0.0823 | [+0.0122, +0.1256] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Urban | +0.2331 | [+0.1640, +0.3615] | 0.059 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Water | +0.2305 | [+0.0870, +0.3014] | 0.059 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Forest | -0.1031 | [-0.1728, -0.0071] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Forest | -0.1306 | [-0.2110, -0.0184] | 0.696 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Forest | -0.0517 | [-0.1742, +0.0042] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Agriculture | -0.0728 | [-0.1017, -0.0050] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Urban | -0.3034 | [-0.3666, -0.1474] | 0.059 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Water | -0.1114 | [-0.1944, -0.0424] | 0.059 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Forest | +0.0577 | [-0.0014, +0.1157] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Agriculture | +0.0785 | [-0.0059, +0.1050] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Urban | +0.2058 | [+0.0652, +0.3198] | 0.059 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Water | +0.2031 | [-0.0480, +0.2432] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Forest | -0.0981 | [-0.2303, -0.0338] | 0.059 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Agriculture | -0.0353 | [-0.0438, -0.0029] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Urban | -0.2316 | [-0.2944, -0.1273] | 0.059 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Forest | +0.0932 | [-0.0489, +0.2089] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Agriculture | +0.1508 | [+0.0236, +0.1769] | 0.396 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Urban | +0.3977 | [+0.1339, +0.6172] | 0.059 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Water | +0.2313 | [+0.1088, +0.2842] | 0.059 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Forest | +0.0532 | [+0.0018, +0.0974] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Agriculture | +0.1332 | [-0.0108, +0.1869] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Urban | +0.2507 | [+0.0024, +0.4343] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Water | +0.0458 | [+0.0277, +0.1068] | 0.059 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Forest | +0.0379 | [-0.0034, +0.0644] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Agriculture | +0.1239 | [-0.0225, +0.1887] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Urban | +0.2420 | [+0.0121, +0.4328] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Water | +0.0422 | [+0.0149, +0.1086] | 0.059 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | -0.0743 | [-0.1064, +0.0013] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.3210 | [-0.4032, -0.1478] | 0.059 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Water | -0.0919 | [-0.1565, -0.0230] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.0117 | [-0.0036, +0.0299] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.0033 | [-0.0099, -0.0000] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0198 | [+0.0052, +0.0217] | 0.059 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0551 | [-0.0195, +0.1003] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.0867 | [+0.0052, +0.1061] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2054 | [+0.0667, +0.2896] | 0.059 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.3488 | [+0.0000, +0.3639] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.1929 | [-0.0659, +0.2554] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0967 | [-0.2191, -0.0371] | 0.059 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | -0.0304 | [-0.0403, -0.0007] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2412 | [-0.2969, -0.1240] | 0.059 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0942 | [-0.0425, +0.2097] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1597 | [+0.0268, +0.1902] | 0.267 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.3882 | [+0.1064, +0.6248] | 0.059 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.3418 | [+0.0000, +0.3533] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.2221 | [+0.0740, +0.2952] | 0.059 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0397 | [-0.0157, +0.0704] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1214 | [-0.0087, +0.1744] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2606 | [+0.0103, +0.4236] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0246 | [+0.0189, +0.0633] | 0.059 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0333 | [-0.0215, +0.0603] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1213 | [-0.0058, +0.1796] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2570 | [+0.0161, +0.4211] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0274 | [+0.0180, +0.0612] | 0.059 | suggestive |

## high_60 (hidden pixels; reference family: c01_p2_saropt)
| pipeline | family | mIoU (mean ± std, n) | AOI 95% CI | Forest | Agriculture | Urban | Bare Land | Water | whole-scene mIoU | ECE raw → cal |
|---|---|---|---|---|---|---|---|---|---|---|
| fusion:p2_crcdnet | c01_p2_saropt | 0.387 ± 0.012 (n=12) | [0.225, 0.417] | 0.53 | 0.22 | 0.32 | 0.25 | 0.61 | 0.464 | 0.208 → 0.027 |
| fusion:p2_crcdnet | c02_p2_optonly | 0.291 ± 0.016 (n=12) | [0.159, 0.316] | 0.50 | 0.13 | 0.04 | 0.28 | 0.51 | 0.388 | 0.326 → 0.112 |
| fusion:p2_crcdnet | c03_p2_focal | 0.396 ± 0.040 (n=12) | [0.230, 0.430] | 0.52 | 0.26 | 0.32 | 0.28 | 0.61 | 0.461 | 0.046 → 0.091 |
| fusion:p2_crcdnet | c04_p2_temporal | 0.577 ± 0.007 (n=12) | [0.300, 0.583] | 0.58 | 0.34 | 0.52 | 0.64 | 0.81 | 0.605 | 0.057 → 0.061 |
| fusion:p2_crcdnet | c06_p2_balanced | 0.340 ± 0.014 (n=12) | [0.169, 0.380] | 0.46 | 0.22 | 0.11 | 0.31 | 0.60 | 0.457 | 0.286 → 0.072 |
| fusion:p2_crcdnet | c07_p2_stack2 | 0.665 ± 0.030 (n=12) | [0.419, 0.679] | 0.65 | 0.43 | 0.75 | 0.64 | 0.86 | 0.666 | 0.027 → 0.036 |
| fusion:p2_crcdnet | c08_p2_ftgauss | 0.477 ± 0.011 (n=12) | [0.343, 0.501] | 0.58 | 0.35 | 0.59 | 0.24 | 0.63 | 0.521 | 0.100 → 0.051 |
| fusion:p2_crcdnet | c09_p2_ftfusion | 0.474 ± 0.013 (n=12) | [0.337, 0.499] | 0.57 | 0.34 | 0.59 | 0.25 | 0.62 | 0.518 | 0.109 → 0.044 |
| gaussian | c01_p2_saropt | 0.367 ± 0.025 (n=3) | [0.214, 0.406] | 0.52 | 0.22 | 0.29 | 0.22 | 0.59 | 0.450 | 0.211 → 0.027 |
| gaussian | c02_p2_optonly | 0.257 ± 0.009 (n=3) | [0.151, 0.299] | 0.47 | 0.14 | 0.05 | 0.17 | 0.46 | 0.362 | 0.359 → 0.092 |
| gaussian | c03_p2_focal | 0.378 ± 0.047 (n=3) | [0.223, 0.417] | 0.51 | 0.25 | 0.30 | 0.25 | 0.58 | 0.448 | 0.058 → 0.079 |
| gaussian | c04_p2_temporal | 0.569 ± 0.011 (n=3) | [0.290, 0.576] | 0.57 | 0.33 | 0.49 | 0.64 | 0.81 | 0.599 | 0.068 → 0.051 |
| gaussian | c06_p2_balanced | 0.355 ± 0.027 (n=3) | [0.164, 0.422] | 0.47 | 0.23 | 0.12 | 0.41 | 0.55 | 0.469 | 0.279 → 0.083 |
| gaussian | c07_p2_stack2 | 0.662 ± 0.033 (n=3) | [0.409, 0.674] | 0.64 | 0.42 | 0.74 | 0.65 | 0.86 | 0.665 | 0.027 → 0.034 |
| gaussian | c08_p2_ftgauss | 0.465 ± 0.019 (n=3) | [0.338, 0.502] | 0.58 | 0.36 | 0.56 | 0.20 | 0.63 | 0.512 | 0.111 → 0.057 |
| gaussian | c09_p2_ftfusion | 0.455 ± 0.027 (n=3) | [0.323, 0.495] | 0.56 | 0.34 | 0.54 | 0.22 | 0.61 | 0.505 | 0.126 → 0.051 |
| nofill | c01_p2_saropt | 0.417 ± 0.013 (n=3) | [0.295, 0.449] | 0.40 | 0.33 | 0.49 | 0.25 | 0.63 | 0.487 | 0.126 → 0.109 |
| nofill | c02_p2_optonly | 0.135 ± 0.013 (n=3) | [0.099, 0.169] | 0.26 | 0.04 | 0.25 | 0.06 | 0.07 | 0.292 | 0.253 → 0.032 |
| nofill | c03_p2_focal | 0.375 ± 0.053 (n=3) | [0.271, 0.431] | 0.35 | 0.33 | 0.48 | 0.11 | 0.61 | 0.445 | 0.046 → 0.150 |
| nofill | c04_p2_temporal | 0.654 ± 0.018 (n=3) | [0.385, 0.675] | 0.52 | 0.40 | 0.80 | 0.66 | 0.89 | 0.656 | 0.022 → 0.113 |
| nofill | c06_p2_balanced | 0.438 ± 0.035 (n=3) | [0.321, 0.445] | 0.42 | 0.36 | 0.43 | 0.36 | 0.62 | 0.529 | 0.108 → 0.238 |
| nofill | c07_p2_stack2 | 0.677 ± 0.023 (n=3) | [0.458, 0.699] | 0.62 | 0.44 | 0.78 | 0.66 | 0.89 | 0.675 | 0.025 → 0.055 |
| nofill | c08_p2_ftgauss | 0.363 ± 0.062 (n=3) | [0.263, 0.426] | 0.31 | 0.32 | 0.49 | 0.10 | 0.62 | 0.445 | 0.214 → 0.112 |
| nofill | c09_p2_ftfusion | 0.352 ± 0.071 (n=3) | [0.253, 0.419] | 0.28 | 0.31 | 0.49 | 0.10 | 0.62 | 0.438 | 0.227 → 0.119 |
| true | c01_p2_saropt | 0.668 ± 0.056 (n=3) | [0.519, 0.689] | 0.70 | 0.46 | 0.73 | 0.50 | 0.95 | 0.654 | 0.054 → 0.147 |
| true | c02_p2_optonly | 0.618 ± 0.085 (n=3) | [0.482, 0.641] | 0.67 | 0.41 | 0.70 | 0.35 | 0.96 | 0.605 | 0.078 → 0.342 |
| true | c03_p2_focal | 0.606 ± 0.037 (n=3) | [0.474, 0.624] | 0.68 | 0.43 | 0.71 | 0.32 | 0.88 | 0.598 | 0.094 → 0.252 |
| true | c04_p2_temporal | 0.688 ± 0.025 (n=3) | [0.492, 0.710] | 0.67 | 0.49 | 0.75 | 0.57 | 0.96 | 0.673 | 0.041 → 0.059 |
| true | c06_p2_balanced | 0.762 ± 0.012 (n=3) | [0.528, 0.784] | 0.71 | 0.50 | 0.84 | 0.79 | 0.97 | 0.749 | 0.020 → 0.329 |
| true | c07_p2_stack2 | 0.716 ± 0.008 (n=3) | [0.484, 0.744] | 0.65 | 0.47 | 0.80 | 0.72 | 0.93 | 0.699 | 0.023 → 0.029 |
| true | c08_p2_ftgauss | 0.637 ± 0.041 (n=3) | [0.477, 0.654] | 0.67 | 0.39 | 0.70 | 0.50 | 0.92 | 0.627 | 0.051 → 0.094 |
| true | c09_p2_ftfusion | 0.635 ± 0.049 (n=3) | [0.479, 0.654] | 0.67 | 0.39 | 0.70 | 0.51 | 0.91 | 0.624 | 0.052 → 0.088 |

| contrast (mIoU, hidden) | diff | scene 95% CI | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0507 | [-0.0831, -0.0116] | [-0.0673, +0.0165] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0614 | [-0.0718, -0.0445] | [-0.0776, +0.0091] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true | +0.0208 | [+0.0029, +0.0335] | [-0.0461, +0.0343] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0951 | [+0.0624, +0.1164] | [-0.0064, +0.1175] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true | +0.0486 | [+0.0030, +0.0728] | [-0.0527, +0.0650] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0302 | [-0.0429, -0.0151] | [-0.0552, -0.0042] | 0.688 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0321 | [-0.0449, -0.0184] | [-0.0567, -0.0090] | 0.039 | real |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2832 | [-0.3147, -0.2468] | [-0.2947, -0.1697] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0431 | [-0.0612, -0.0241] | [-0.0546, -0.0022] | 0.972 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.2340 | [+0.1644, +0.2754] | [+0.0413, +0.2847] | 0.057 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0192 | [-0.0109, +0.0448] | [-0.0180, +0.0384] | 1.000 | noise |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.2573 | [+0.1955, +0.3058] | [+0.1010, +0.3059] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.0538 | [-0.0700, -0.0346] | [-0.0658, -0.0014] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.0627 | [-0.0806, -0.0427] | [-0.0760, -0.0084] | 0.643 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1085 | [-0.1412, -0.0725] | [-0.1359, -0.0591] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ gaussian | +0.0137 | [-0.0025, +0.0329] | [+0.0034, +0.0138] | 0.227 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.2023 | [+0.1497, +0.2407] | [+0.0674, +0.2144] | 0.026 | real |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0122 | [-0.0696, +0.0356] | [-0.0911, +0.0278] | 1.000 | noise |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.2956 | [+0.2453, +0.3353] | [+0.1826, +0.3238] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0990 | [+0.0502, +0.1501] | [+0.0091, +0.1774] | 0.775 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | +0.0902 | [+0.0381, +0.1445] | [-0.0015, +0.1719] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0954 | [-0.1340, -0.0532] | [-0.1279, -0.0565] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0102 | [+0.0004, +0.0174] | [-0.0014, +0.0181] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.1903 | [+0.1368, +0.2228] | [+0.0669, +0.2036] | 0.026 | real |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0476 | [-0.0841, -0.0068] | [-0.0870, -0.0142] | 0.026 | real |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.2777 | [+0.2204, +0.3229] | [+0.1565, +0.3142] | 0.026 | real |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0905 | [+0.0492, +0.1310] | [+0.0126, +0.1589] | 0.840 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0883 | [+0.0441, +0.1304] | [+0.0080, +0.1584] | 0.910 | suggestive |
| nofill vs gaussian @ c01_p2_saropt | +0.0531 | [-0.0054, +0.1114] | [-0.0457, +0.1307] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0202 | [+0.0085, +0.0351] | [+0.0051, +0.0260] | 0.578 | suggestive |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | +0.0330 | [-0.0206, +0.0919] | [-0.0569, +0.1174] | 1.000 | noise |
| nofill vs gaussian @ c02_p2_optonly | -0.1215 | [-0.1570, -0.0795] | [-0.1791, +0.0138] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0334 | [+0.0103, +0.0632] | [+0.0062, +0.0410] | 0.026 | real |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.1548 | [-0.1935, -0.1112] | [-0.1961, +0.0039] | 1.000 | suggestive |
| nofill vs gaussian @ c03_p2_focal | -0.0037 | [-0.0530, +0.0507] | [-0.0967, +0.1081] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0166 | [-0.0012, +0.0345] | [+0.0039, +0.0189] | 0.057 | suggestive |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.0203 | [-0.0683, +0.0385] | [-0.1104, +0.1019] | 1.000 | noise |
| nofill vs gaussian @ c04_p2_temporal | +0.0848 | [+0.0432, +0.1187] | [-0.0011, +0.1367] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0082 | [-0.0038, +0.0195] | [+0.0002, +0.0149] | 1.000 | suggestive |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | +0.0766 | [+0.0358, +0.1120] | [-0.0016, +0.1226] | 1.000 | suggestive |
| nofill vs gaussian @ c06_p2_balanced | +0.0846 | [+0.0151, +0.1811] | [-0.0322, +0.1997] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | -0.0152 | [-0.0429, +0.0141] | [-0.0501, +0.0319] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.0997 | [+0.0383, +0.1745] | [+0.0155, +0.1932] | 0.840 | suggestive |
| nofill vs gaussian @ c07_p2_stack2 | +0.0149 | [-0.0028, +0.0294] | [-0.0204, +0.0578] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0023 | [-0.0026, +0.0065] | [-0.0071, +0.0131] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | +0.0126 | [-0.0021, +0.0247] | [-0.0142, +0.0480] | 1.000 | noise |
| nofill vs gaussian @ c08_p2_ftgauss | -0.0997 | [-0.1324, -0.0683] | [-0.1273, -0.0176] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0116 | [-0.0014, +0.0243] | [-0.0041, +0.0173] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1113 | [-0.1393, -0.0781] | [-0.1374, -0.0208] | 0.026 | real |
| nofill vs gaussian @ c09_p2_ftfusion | -0.0998 | [-0.1324, -0.0668] | [-0.1306, -0.0150] | 0.162 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0183 | [+0.0043, +0.0320] | [-0.0009, +0.0274] | 1.000 | suggestive |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1181 | [-0.1469, -0.0845] | [-0.1448, -0.0270] | 0.026 | real |

Per-class contrasts that are real or suggestive (Holm over the per-class family):
| contrast | IoU diff | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true : Agriculture | -0.0597 | [-0.0916, -0.0028] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ true : Bare Land | -0.1463 | [-0.1491, +0.0781] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ true : Water | +0.0123 | [-0.0927, +0.0156] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Forest | -0.0186 | [-0.0412, +0.0095] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Agriculture | -0.0303 | [-0.0397, -0.0074] | 0.070 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Bare Land | -0.1761 | [-0.1793, +0.0587] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ true : Water | -0.0671 | [-0.1164, +0.0087] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true : Forest | -0.0258 | [-0.0761, -0.0043] | 0.590 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ true : Bare Land | +0.0729 | [+0.0000, +0.0808] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Agriculture | +0.0389 | [-0.0012, +0.0508] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Urban | +0.1122 | [-0.0051, +0.2008] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Bare Land | +0.2940 | [+0.0174, +0.2946] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Water | +0.0223 | [-0.1006, +0.0304] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Forest | -0.0427 | [-0.1179, -0.0025] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Urban | +0.0773 | [-0.0349, +0.1532] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Bare Land | +0.2222 | [+0.0000, +0.2284] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Forest | -0.0232 | [-0.0505, +0.0266] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Agriculture | -0.0736 | [-0.1283, +0.0169] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Urban | -0.0265 | [-0.1192, -0.0019] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Water | -0.0327 | [-0.0572, +0.0218] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Forest | -0.0307 | [-0.0519, +0.0001] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Agriculture | -0.0793 | [-0.1316, +0.0057] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Urban | -0.0249 | [-0.1302, +0.0052] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Water | -0.0343 | [-0.0512, +0.0311] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Forest | -0.1427 | [-0.2295, +0.0246] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Agriculture | -0.2877 | [-0.4325, -0.0089] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Urban | -0.2364 | [-0.3216, -0.0929] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Bare Land | -0.1889 | [-0.1992, +0.0183] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Water | -0.5601 | [-0.8002, -0.2017] | 0.070 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Forest | -0.0487 | [-0.1244, +0.0137] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Bare Land | -0.1439 | [-0.1540, +0.0032] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Forest | +0.1173 | [-0.0281, +0.2108] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Agriculture | +0.0700 | [-0.0004, +0.1271] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Urban | +0.3107 | [+0.2521, +0.4147] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Bare Land | +0.4107 | [-0.0005, +0.4416] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Water | +0.2612 | [-0.2439, +0.3616] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Forest | +0.0206 | [-0.0049, +0.0624] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Agriculture | +0.0286 | [-0.0077, +0.0410] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Urban | -0.0513 | [-0.0920, +0.0264] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Bare Land | +0.1078 | [-0.0004, +0.1446] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Forest | +0.2205 | [+0.0435, +0.3804] | 0.840 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Agriculture | +0.1088 | [+0.0098, +0.1767] | 0.696 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Urban | +0.2891 | [+0.2050, +0.4434] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Bare Land | +0.4058 | [-0.0005, +0.4120] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Water | +0.2624 | [+0.0853, +0.3443] | 0.070 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Forest | -0.0964 | [-0.1770, -0.0045] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Bare Land | -0.1526 | [-0.1639, -0.0003] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Forest | -0.1272 | [-0.2102, -0.0211] | 0.696 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Agriculture | -0.0233 | [-0.0434, +0.0011] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Bare Land | -0.1515 | [-0.1628, -0.0003] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Agriculture | -0.0823 | [-0.1091, -0.0039] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Urban | -0.2412 | [-0.3006, -0.0674] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Bare Land | -0.0480 | [-0.0491, +0.0000] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Water | -0.1287 | [-0.2357, -0.0234] | 0.741 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Forest | +0.0564 | [+0.0004, +0.1044] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Agriculture | +0.1067 | [-0.0039, +0.1299] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Urban | +0.2004 | [+0.0578, +0.3404] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Bare Land | +0.4223 | [+0.0000, +0.4359] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Water | +0.2258 | [-0.0221, +0.2640] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Forest | -0.0480 | [-0.1586, +0.0070] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Urban | -0.1756 | [-0.2256, -0.0591] | 0.070 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Bare Land | +0.1903 | [-0.0172, +0.1924] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Forest | +0.1268 | [-0.0199, +0.2187] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Agriculture | +0.1998 | [+0.0075, +0.2383] | 0.535 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Urban | +0.4520 | [+0.1636, +0.6586] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Bare Land | +0.4297 | [+0.0000, +0.4389] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Water | +0.2696 | [+0.0987, +0.3106] | 0.070 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Forest | +0.0642 | [+0.0101, +0.1395] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Agriculture | +0.1348 | [+0.0043, +0.1806] | 0.643 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Urban | +0.2644 | [-0.0050, +0.5304] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Water | +0.0437 | [+0.0049, +0.1233] | 0.070 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Forest | +0.0448 | [-0.0068, +0.1159] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Agriculture | +0.1195 | [-0.0041, +0.1780] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Urban | +0.2529 | [-0.0036, +0.5293] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | -0.0916 | [-0.1457, +0.0024] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2779 | [-0.3599, -0.0783] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Water | -0.0990 | [-0.1554, -0.0079] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0145 | [-0.0488, -0.0002] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.0370 | [-0.0028, +0.0742] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.0304 | [+0.0002, +0.0354] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0433 | [-0.0306, +0.0756] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1164 | [+0.0031, +0.1552] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.1985 | [+0.0580, +0.3067] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.3935 | [-0.0005, +0.4082] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.2001 | [-0.0190, +0.2637] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0741 | [-0.1879, -0.0264] | 0.070 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2164 | [-0.2637, -0.0695] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.1140 | [-0.0407, +0.2183] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.2060 | [+0.0146, +0.2646] | 0.300 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.4264 | [+0.1114, +0.6672] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | +0.3898 | [-0.0005, +0.3988] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.2523 | [+0.1069, +0.3239] | 0.070 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0486 | [-0.0053, +0.1018] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1256 | [-0.0006, +0.1686] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2652 | [-0.0148, +0.4957] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | -0.0129 | [-0.0156, -0.0002] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0259 | [+0.0123, +0.0890] | 0.741 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | +0.0377 | [-0.0148, +0.0854] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | +0.1230 | [-0.0048, +0.1722] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.2633 | [-0.0120, +0.5007] | 1.000 | suggestive |
