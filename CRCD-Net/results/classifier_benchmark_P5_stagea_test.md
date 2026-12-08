# Classifier benchmark on test (mIoU vs Dynamic World, weak labels, NOT ground truth)
classifiers: semantics/weights/exp/c01_p2_saropt_s0.pt, semantics/weights/exp/c01_p2_saropt_s1.pt, semantics/weights/exp/c01_p2_saropt_s2.pt, semantics/weights/exp/c02_p2_optonly_s0.pt, semantics/weights/exp/c02_p2_optonly_s1.pt, semantics/weights/exp/c02_p2_optonly_s2.pt, semantics/weights/exp/c03_p2_focal_s0.pt, semantics/weights/exp/c03_p2_focal_s1.pt, semantics/weights/exp/c03_p2_focal_s2.pt, semantics/weights/exp/c04_p2_temporal_s0.pt, semantics/weights/exp/c04_p2_temporal_s1.pt, semantics/weights/exp/c04_p2_temporal_s2.pt, semantics/weights/exp/c06_p2_balanced_s0.pt, semantics/weights/exp/c06_p2_balanced_s1.pt, semantics/weights/exp/c06_p2_balanced_s2.pt, semantics/weights/exp/c07_p2_stack2_s0.pt, semantics/weights/exp/c07_p2_stack2_s1.pt, semantics/weights/exp/c07_p2_stack2_s2.pt, semantics/weights/exp/c08_p2_ftgauss_s0.pt, semantics/weights/exp/c08_p2_ftgauss_s1.pt, semantics/weights/exp/c08_p2_ftgauss_s2.pt, semantics/weights/exp/c09_p2_ftfusion_s0.pt, semantics/weights/exp/c09_p2_ftfusion_s1.pt, semantics/weights/exp/c09_p2_ftfusion_s2.pt
fusion: fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt, fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt, fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt
temperatures fitted on: select
Rows = pipeline | family. mIoU mean ± std over members; CIs pool members and bootstrap AOIs.

| checkpoint | T | NLL T=1 | NLL T (fit split) | px |
|---|---|---|---|---|
| c01_p2_saropt_s0 | 2.16 | 1.364 | 1.104 | 750570 |
| c01_p2_saropt_s1 | 2.12 | 1.360 | 1.124 | 750570 |
| c01_p2_saropt_s2 | 2.21 | 1.387 | 1.112 | 750570 |
| c02_p2_optonly_s0 | 4.27 | 2.370 | 1.420 | 750570 |
| c02_p2_optonly_s1 | 4.58 | 2.475 | 1.444 | 750570 |
| c02_p2_optonly_s2 | 4.02 | 2.232 | 1.421 | 750570 |
| c03_p2_focal_s0 | 2.27 | 1.462 | 1.255 | 750570 |
| c03_p2_focal_s1 | 2.13 | 1.437 | 1.255 | 750570 |
| c03_p2_focal_s2 | 1.03 | 1.157 | 1.157 | 750570 |
| c04_p2_temporal_s0 | 1.69 | 1.011 | 0.893 | 750570 |
| c04_p2_temporal_s1 | 1.55 | 0.953 | 0.876 | 750570 |
| c04_p2_temporal_s2 | 1.63 | 1.002 | 0.914 | 750570 |
| c06_p2_balanced_s0 | 3.39 | 1.994 | 1.322 | 750570 |
| c06_p2_balanced_s1 | 3.08 | 1.834 | 1.258 | 750570 |
| c06_p2_balanced_s2 | 3.90 | 2.249 | 1.365 | 750570 |
| c07_p2_stack2_s0 | 1.36 | 0.736 | 0.701 | 750570 |
| c07_p2_stack2_s1 | 1.33 | 0.683 | 0.654 | 750570 |
| c07_p2_stack2_s2 | 1.26 | 0.699 | 0.679 | 750570 |
| c08_p2_ftgauss_s0 | 1.52 | 0.990 | 0.924 | 750570 |
| c08_p2_ftgauss_s1 | 1.39 | 0.920 | 0.880 | 750570 |
| c08_p2_ftgauss_s2 | 1.54 | 0.930 | 0.863 | 750570 |
| c09_p2_ftfusion_s0 | 1.58 | 1.025 | 0.946 | 750570 |
| c09_p2_ftfusion_s1 | 1.42 | 0.928 | 0.882 | 750570 |
| c09_p2_ftfusion_s2 | 1.57 | 0.938 | 0.862 | 750570 |

Per-pipeline temperatures (these are the ones applied):

| checkpoint | T fusion | T gaussian | T nofill | T true |
|---|---|---|---|---|
| c01_p2_saropt_s0 | 2.54 | 2.65 | 1.57 | 1.27 |
| c01_p2_saropt_s1 | 2.49 | 2.50 | 1.33 | 1.32 |
| c01_p2_saropt_s2 | 2.65 | 2.75 | 1.45 | 1.33 |
| c02_p2_optonly_s0 | 5.94 | 6.27 | 4.78 | 1.37 |
| c02_p2_optonly_s1 | 7.05 | 7.64 | 3.63 | 1.44 |
| c02_p2_optonly_s2 | 5.91 | 5.96 | 2.96 | 1.49 |
| c03_p2_focal_s0 | 3.03 | 3.22 | 1.27 | 0.76 |
| c03_p2_focal_s1 | 2.84 | 2.84 | 1.33 | 0.72 |
| c03_p2_focal_s2 | 1.17 | 1.18 | 1.01 | 0.60 |
| c04_p2_temporal_s0 | 1.88 | 1.89 | 1.26 | 1.39 |
| c04_p2_temporal_s1 | 1.72 | 1.77 | 1.09 | 1.33 |
| c04_p2_temporal_s2 | 1.86 | 1.87 | 1.16 | 1.30 |
| c06_p2_balanced_s0 | 5.20 | 5.60 | 1.14 | 1.14 |
| c06_p2_balanced_s1 | 4.32 | 4.24 | 1.50 | 1.21 |
| c06_p2_balanced_s2 | 6.28 | 6.60 | 1.44 | 1.20 |
| c07_p2_stack2_s0 | 1.40 | 1.40 | 1.23 | 1.33 |
| c07_p2_stack2_s1 | 1.39 | 1.40 | 1.12 | 1.25 |
| c07_p2_stack2_s2 | 1.31 | 1.29 | 1.10 | 1.22 |
| c08_p2_ftgauss_s0 | 1.45 | 1.44 | 2.60 | 0.98 |
| c08_p2_ftgauss_s1 | 1.53 | 1.48 | 1.20 | 1.05 |
| c08_p2_ftgauss_s2 | 1.56 | 1.59 | 1.68 | 1.22 |
| c09_p2_ftfusion_s0 | 1.52 | 1.54 | 2.62 | 1.04 |
| c09_p2_ftfusion_s1 | 1.55 | 1.52 | 1.21 | 1.08 |
| c09_p2_ftfusion_s2 | 1.57 | 1.64 | 1.77 | 1.24 |

## headline_25 (hidden pixels; reference family: c01_p2_saropt)
| pipeline | family | mIoU (mean ± std, n) | AOI 95% CI | Forest | Agriculture | Urban | Bare Land | Water | whole-scene mIoU | ECE raw → cal |
|---|---|---|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | c01_p2_saropt | 0.610 ± 0.005 (n=9) | [0.402, 0.674] | 0.66 | 0.33 | 0.55 | 0.66 | 0.86 | 0.647 | 0.089 → 0.152 |
| fusion:r2_d5_w64_early__l1_ssim__refine | c02_p2_optonly | 0.500 ± 0.005 (n=9) | [0.292, 0.577] | 0.56 | 0.25 | 0.26 | 0.60 | 0.83 | 0.602 | 0.155 → 0.284 |
| fusion:r2_d5_w64_early__l1_ssim__refine | c03_p2_focal | 0.604 ± 0.012 (n=9) | [0.396, 0.664] | 0.65 | 0.32 | 0.53 | 0.67 | 0.86 | 0.645 | 0.075 → 0.242 |
| fusion:r2_d5_w64_early__l1_ssim__refine | c04_p2_temporal | 0.610 ± 0.002 (n=9) | [0.429, 0.662] | 0.64 | 0.34 | 0.60 | 0.57 | 0.90 | 0.633 | 0.097 → 0.049 |
| fusion:r2_d5_w64_early__l1_ssim__refine | c06_p2_balanced | 0.562 ± 0.013 (n=9) | [0.346, 0.624] | 0.62 | 0.32 | 0.31 | 0.72 | 0.84 | 0.675 | 0.135 → 0.284 |
| fusion:r2_d5_w64_early__l1_ssim__refine | c07_p2_stack2 | 0.632 ± 0.009 (n=9) | [0.454, 0.673] | 0.61 | 0.34 | 0.65 | 0.63 | 0.93 | 0.642 | 0.078 → 0.035 |
| fusion:r2_d5_w64_early__l1_ssim__refine | c08_p2_ftgauss | 0.604 ± 0.009 (n=9) | [0.416, 0.626] | 0.62 | 0.35 | 0.54 | 0.62 | 0.88 | 0.628 | 0.057 → 0.036 |
| fusion:r2_d5_w64_early__l1_ssim__refine | c09_p2_ftfusion | 0.593 ± 0.011 (n=9) | [0.404, 0.620] | 0.60 | 0.35 | 0.52 | 0.61 | 0.88 | 0.622 | 0.067 → 0.038 |
| gaussian | c01_p2_saropt | 0.574 ± 0.011 (n=3) | [0.348, 0.653] | 0.63 | 0.31 | 0.51 | 0.59 | 0.83 | 0.635 | 0.090 → 0.157 |
| gaussian | c02_p2_optonly | 0.398 ± 0.028 (n=3) | [0.218, 0.477] | 0.50 | 0.21 | 0.25 | 0.44 | 0.60 | 0.566 | 0.204 → 0.220 |
| gaussian | c03_p2_focal | 0.559 ± 0.018 (n=3) | [0.336, 0.639] | 0.61 | 0.30 | 0.51 | 0.55 | 0.83 | 0.630 | 0.074 → 0.228 |
| gaussian | c04_p2_temporal | 0.600 ± 0.009 (n=3) | [0.407, 0.654] | 0.64 | 0.35 | 0.58 | 0.54 | 0.90 | 0.630 | 0.092 → 0.049 |
| gaussian | c06_p2_balanced | 0.517 ± 0.019 (n=3) | [0.302, 0.589] | 0.57 | 0.30 | 0.29 | 0.66 | 0.77 | 0.659 | 0.156 → 0.261 |
| gaussian | c07_p2_stack2 | 0.617 ± 0.010 (n=3) | [0.431, 0.670] | 0.59 | 0.33 | 0.62 | 0.62 | 0.92 | 0.637 | 0.080 → 0.038 |
| gaussian | c08_p2_ftgauss | 0.579 ± 0.016 (n=3) | [0.382, 0.611] | 0.59 | 0.36 | 0.50 | 0.56 | 0.87 | 0.620 | 0.064 → 0.039 |
| gaussian | c09_p2_ftfusion | 0.566 ± 0.018 (n=3) | [0.372, 0.601] | 0.57 | 0.35 | 0.48 | 0.55 | 0.87 | 0.613 | 0.076 → 0.049 |
| nofill | c01_p2_saropt | 0.550 ± 0.010 (n=3) | [0.371, 0.589] | 0.57 | 0.31 | 0.59 | 0.48 | 0.79 | 0.625 | 0.071 → 0.084 |
| nofill | c02_p2_optonly | 0.266 ± 0.015 (n=3) | [0.144, 0.385] | 0.55 | 0.06 | 0.48 | 0.19 | 0.06 | 0.514 | 0.080 → 0.235 |
| nofill | c03_p2_focal | 0.479 ± 0.108 (n=3) | [0.269, 0.541] | 0.46 | 0.32 | 0.40 | 0.39 | 0.75 | 0.599 | 0.097 → 0.086 |
| nofill | c04_p2_temporal | 0.559 ± 0.025 (n=3) | [0.388, 0.607] | 0.48 | 0.31 | 0.58 | 0.52 | 0.89 | 0.614 | 0.119 → 0.090 |
| nofill | c06_p2_balanced | 0.594 ± 0.009 (n=3) | [0.405, 0.628] | 0.65 | 0.35 | 0.61 | 0.55 | 0.81 | 0.677 | 0.028 → 0.086 |
| nofill | c07_p2_stack2 | 0.603 ± 0.007 (n=3) | [0.445, 0.642] | 0.54 | 0.32 | 0.63 | 0.58 | 0.95 | 0.632 | 0.097 → 0.074 |
| nofill | c08_p2_ftgauss | 0.456 ± 0.082 (n=3) | [0.263, 0.481] | 0.43 | 0.30 | 0.38 | 0.36 | 0.75 | 0.577 | 0.148 → 0.044 |
| nofill | c09_p2_ftfusion | 0.438 ± 0.105 (n=3) | [0.244, 0.470] | 0.38 | 0.30 | 0.34 | 0.35 | 0.75 | 0.567 | 0.187 → 0.071 |
| true | c01_p2_saropt | 0.672 ± 0.015 (n=3) | [0.504, 0.704] | 0.66 | 0.35 | 0.72 | 0.65 | 0.98 | 0.664 | 0.065 → 0.040 |
| true | c02_p2_optonly | 0.642 ± 0.027 (n=3) | [0.467, 0.684] | 0.62 | 0.30 | 0.70 | 0.60 | 0.98 | 0.639 | 0.074 → 0.053 |
| true | c03_p2_focal | 0.670 ± 0.020 (n=3) | [0.483, 0.709] | 0.64 | 0.34 | 0.72 | 0.66 | 0.98 | 0.663 | 0.088 → 0.043 |
| true | c04_p2_temporal | 0.641 ± 0.009 (n=3) | [0.496, 0.670] | 0.61 | 0.36 | 0.68 | 0.58 | 0.97 | 0.642 | 0.095 → 0.052 |
| true | c06_p2_balanced | 0.729 ± 0.008 (n=3) | [0.595, 0.748] | 0.66 | 0.41 | 0.77 | 0.82 | 0.99 | 0.721 | 0.059 → 0.049 |
| true | c07_p2_stack2 | 0.635 ± 0.011 (n=3) | [0.491, 0.677] | 0.58 | 0.34 | 0.63 | 0.66 | 0.97 | 0.643 | 0.091 → 0.052 |
| true | c08_p2_ftgauss | 0.641 ± 0.033 (n=3) | [0.481, 0.666] | 0.63 | 0.32 | 0.64 | 0.64 | 0.96 | 0.640 | 0.055 → 0.044 |
| true | c09_p2_ftfusion | 0.634 ± 0.022 (n=3) | [0.478, 0.662] | 0.62 | 0.32 | 0.63 | 0.64 | 0.96 | 0.634 | 0.059 → 0.042 |

| contrast (mIoU, hidden) | diff | scene 95% CI | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|---|
| c02_p2_optonly vs c01_p2_saropt @ true | -0.0301 | [-0.0694, +0.0068] | [-0.0638, +0.0185] | 1.000 | noise |
| c03_p2_focal vs c01_p2_saropt @ true | -0.0026 | [-0.0170, +0.0095] | [-0.0430, +0.0161] | 1.000 | noise |
| c04_p2_temporal vs c01_p2_saropt @ true | -0.0302 | [-0.0562, +0.0016] | [-0.0590, +0.0160] | 1.000 | noise |
| c06_p2_balanced vs c01_p2_saropt @ true | +0.0571 | [+0.0168, +0.1148] | [+0.0186, +0.1528] | 0.026 | real |
| c07_p2_stack2 vs c01_p2_saropt @ true | -0.0363 | [-0.0708, +0.0076] | [-0.0772, +0.0323] | 1.000 | noise |
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0321 | [-0.0457, -0.0174] | [-0.0532, -0.0062] | 0.277 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0390 | [-0.0548, -0.0212] | [-0.0619, -0.0104] | 0.041 | real |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2810 | [-0.3512, -0.1784] | [-0.3059, -0.0813] | 0.060 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill | -0.0865 | [-0.1422, -0.0272] | [-0.1695, +0.0345] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill | +0.0079 | [-0.0267, +0.0562] | [-0.0388, +0.0897] | 1.000 | noise |
| c06_p2_balanced vs c01_p2_saropt @ nofill | +0.0409 | [+0.0107, +0.0680] | [-0.0040, +0.0665] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill | +0.0515 | [+0.0085, +0.1051] | [-0.0065, +0.1479] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill | -0.1076 | [-0.1569, -0.0613] | [-0.1791, -0.0372] | 0.026 | real |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill | -0.1296 | [-0.1789, -0.0802] | [-0.2004, -0.0485] | 0.026 | real |
| c02_p2_optonly vs c01_p2_saropt @ gaussian | -0.1743 | [-0.2193, -0.1253] | [-0.1916, -0.0944] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ gaussian | -0.0158 | [-0.0308, -0.0042] | [-0.0333, +0.0002] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian | +0.0261 | [-0.0018, +0.0601] | [-0.0095, +0.0888] | 1.000 | noise |
| c06_p2_balanced vs c01_p2_saropt @ gaussian | -0.0575 | [-0.1001, +0.0004] | [-0.1035, +0.0368] | 1.000 | noise |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0424 | [+0.0042, +0.0891] | [+0.0098, +0.1049] | 0.612 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0025 | [-0.0345, +0.0386] | [-0.0575, +0.0561] | 1.000 | noise |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | -0.0101 | [-0.0464, +0.0233] | [-0.0643, +0.0389] | 1.000 | noise |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.1097 | [-0.1485, -0.0743] | [-0.1389, -0.0400] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0057 | [-0.0184, +0.0044] | [-0.0192, +0.0070] | 1.000 | noise |
| c04_p2_temporal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0003 | [-0.0229, +0.0276] | [-0.0267, +0.0517] | 1.000 | noise |
| c06_p2_balanced vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0478 | [-0.0806, -0.0064] | [-0.0873, +0.0117] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | +0.0216 | [-0.0168, +0.0607] | [-0.0125, +0.0712] | 1.000 | noise |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0082 | [-0.0411, +0.0206] | [-0.0619, +0.0370] | 1.000 | noise |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine | -0.0192 | [-0.0535, +0.0107] | [-0.0723, +0.0245] | 1.000 | noise |
| nofill vs gaussian @ c01_p2_saropt | -0.0231 | [-0.0708, +0.0281] | [-0.0912, +0.0719] | 1.000 | noise |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c01_p2_saropt | +0.0359 | [+0.0217, +0.0543] | [+0.0108, +0.0753] | 0.156 | suggestive |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c01_p2_saropt | -0.0590 | [-0.1009, -0.0195] | [-0.1145, +0.0127] | 1.000 | suggestive |
| nofill vs gaussian @ c02_p2_optonly | -0.1297 | [-0.2034, -0.0371] | [-0.1943, +0.0521] | 1.000 | suggestive |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c02_p2_optonly | +0.1005 | [+0.0710, +0.1288] | [+0.0443, +0.1233] | 0.026 | real |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c02_p2_optonly | -0.2303 | [-0.3103, -0.1255] | [-0.2933, -0.0059] | 1.000 | suggestive |
| nofill vs gaussian @ c03_p2_focal | -0.0938 | [-0.1886, +0.0080] | [-0.2226, +0.1076] | 1.000 | noise |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c03_p2_focal | +0.0460 | [+0.0281, +0.0676] | [+0.0117, +0.0914] | 0.455 | suggestive |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c03_p2_focal | -0.1398 | [-0.2228, -0.0532] | [-0.2546, +0.0242] | 1.000 | suggestive |
| nofill vs gaussian @ c04_p2_temporal | -0.0413 | [-0.0879, +0.0104] | [-0.0896, +0.0344] | 1.000 | noise |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c04_p2_temporal | +0.0101 | [-0.0000, +0.0252] | [-0.0004, +0.0396] | 1.000 | noise |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c04_p2_temporal | -0.0514 | [-0.0981, -0.0018] | [-0.1153, +0.0204] | 1.000 | suggestive |
| nofill vs gaussian @ c06_p2_balanced | +0.0753 | [+0.0153, +0.1239] | [-0.0407, +0.1562] | 1.000 | suggestive |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c06_p2_balanced | +0.0455 | [+0.0255, +0.0650] | [+0.0149, +0.0691] | 0.288 | suggestive |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c06_p2_balanced | +0.0298 | [-0.0195, +0.0677] | [-0.0694, +0.1106] | 1.000 | noise |
| nofill vs gaussian @ c07_p2_stack2 | -0.0141 | [-0.0501, +0.0271] | [-0.0691, +0.0675] | 1.000 | noise |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c07_p2_stack2 | +0.0150 | [+0.0035, +0.0259] | [-0.0007, +0.0370] | 1.000 | suggestive |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c07_p2_stack2 | -0.0291 | [-0.0590, +0.0050] | [-0.0683, +0.0335] | 1.000 | noise |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1333 | [-0.2079, -0.0633] | [-0.2086, -0.0244] | 0.026 | real |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c08_p2_ftgauss | +0.0251 | [+0.0140, +0.0397] | [+0.0077, +0.0585] | 0.026 | real |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c08_p2_ftgauss | -0.1584 | [-0.2292, -0.0946] | [-0.2327, -0.0657] | 0.026 | real |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1426 | [-0.2192, -0.0690] | [-0.2202, -0.0249] | 0.026 | real |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian @ c09_p2_ftfusion | +0.0268 | [+0.0136, +0.0442] | [+0.0063, +0.0674] | 0.190 | suggestive |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine @ c09_p2_ftfusion | -0.1694 | [-0.2429, -0.1027] | [-0.2491, -0.0698] | 0.026 | real |

Per-class contrasts that are real or suggestive (Holm over the per-class family):
| contrast | IoU diff | AOI 95% CI | AOI p (Holm) | verdict |
|---|---|---|---|---|
| c06_p2_balanced vs c01_p2_saropt @ true : Agriculture | +0.0560 | [+0.0005, +0.0959] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Bare Land | +0.1698 | [+0.0496, +0.5579] | 0.070 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ true : Water | +0.0082 | [-0.0042, +0.0668] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Forest | -0.0843 | [-0.1743, -0.0118] | 0.131 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ true : Water | -0.0107 | [-0.0740, -0.0052] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Forest | -0.0370 | [-0.0532, +0.0146] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Urban | -0.0729 | [-0.1202, +0.0034] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ true : Water | -0.0165 | [-0.0983, -0.0137] | 0.605 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Forest | -0.0466 | [-0.0591, +0.0060] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Agriculture | -0.0322 | [-0.0616, +0.0127] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Urban | -0.0872 | [-0.1383, +0.0010] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Water | -0.0153 | [-0.1282, -0.0118] | 0.553 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Urban | -0.1123 | [-0.1993, +0.0406] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Bare Land | -0.2933 | [-0.3798, -0.0320] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Water | -0.7310 | [-0.8270, -0.0313] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Forest | -0.1153 | [-0.1878, +0.0262] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Urban | -0.1932 | [-0.5203, +0.0124] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Forest | -0.0898 | [-0.1523, +0.0785] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Water | +0.1012 | [+0.0135, +0.4743] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Forest | +0.0731 | [+0.0373, +0.1483] | 0.131 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Agriculture | +0.0369 | [+0.0058, +0.0435] | 0.833 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ nofill : Water | +0.1566 | [+0.0719, +0.6348] | 0.504 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Forest | -0.1433 | [-0.1858, +0.0050] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Urban | -0.2193 | [-0.5318, -0.0454] | 0.070 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Bare Land | -0.1251 | [-0.1695, -0.0065] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ nofill : Water | -0.0413 | [-0.0847, +0.0084] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Forest | -0.1952 | [-0.2469, -0.0032] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Urban | -0.2588 | [-0.5750, -0.0672] | 0.070 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Bare Land | -0.1354 | [-0.1827, -0.0054] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ nofill : Water | -0.0458 | [-0.0839, +0.0090] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Forest | -0.1318 | [-0.2212, -0.0006] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Agriculture | -0.0978 | [-0.1316, -0.0061] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Urban | -0.2636 | [-0.3659, -0.0282] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Bare Land | -0.1469 | [-0.1923, +0.0066] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ gaussian : Water | -0.2316 | [-0.2412, -0.0151] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ gaussian : Forest | -0.0242 | [-0.0431, +0.0065] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Urban | +0.0638 | [+0.0312, +0.0853] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ gaussian : Water | +0.0667 | [+0.0390, +0.2081] | 0.504 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Forest | -0.0630 | [-0.1356, -0.0274] | 0.553 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Urban | -0.2261 | [-0.3712, -0.0072] | 0.254 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Water | -0.0659 | [-0.0894, -0.0213] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Urban | +0.1036 | [+0.0331, +0.2127] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Water | +0.0901 | [+0.0597, +0.2810] | 0.504 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Water | +0.0398 | [+0.0000, +0.1746] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Forest | -0.0577 | [-0.0754, -0.0030] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Bare Land | -0.0396 | [-0.0580, +0.0369] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Water | +0.0373 | [+0.0006, +0.1548] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Forest | -0.1058 | [-0.1291, -0.0214] | 0.131 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Agriculture | -0.0749 | [-0.1005, -0.0035] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Urban | -0.2820 | [-0.3463, -0.0354] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Bare Land | -0.0534 | [-0.1281, +0.0128] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Water | -0.0322 | [-0.1113, -0.0162] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Urban | -0.0178 | [-0.0463, +0.0054] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Urban | +0.0508 | [+0.0358, +0.1054] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Bare Land | -0.0846 | [-0.1798, +0.1197] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Water | +0.0347 | [+0.0167, +0.1236] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Forest | -0.0418 | [-0.0921, -0.0261] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Urban | -0.2378 | [-0.3444, -0.0025] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Water | -0.0166 | [-0.0960, +0.0004] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Urban | +0.1072 | [+0.0168, +0.2198] | 0.192 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Water | +0.0694 | [+0.0447, +0.2273] | 0.720 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Forest | -0.0446 | [-0.0648, -0.0065] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Bare Land | -0.0356 | [-0.0441, +0.0228] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Forest | -0.0614 | [-0.0784, -0.0120] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Bare Land | -0.0439 | [-0.0659, +0.0189] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:r2_d5_w64_early__l1_ssim__refine : Water | +0.0154 | [-0.0161, +0.0979] | 1.000 | suggestive |
