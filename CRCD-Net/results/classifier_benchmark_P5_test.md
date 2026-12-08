# Classifier benchmark on test (mIoU vs Dynamic World, weak labels, NOT ground truth)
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

Per-pipeline temperatures (these are the ones applied):

| checkpoint | T fusion | T gaussian | T nofill | T true |
|---|---|---|---|---|
| c01_p2_saropt_s0 | 2.62 | 2.65 | 1.57 | 1.27 |
| c01_p2_saropt_s1 | 2.48 | 2.50 | 1.33 | 1.32 |
| c01_p2_saropt_s2 | 2.73 | 2.75 | 1.45 | 1.33 |
| c02_p2_optonly_s0 | 5.88 | 6.27 | 4.78 | 1.37 |
| c02_p2_optonly_s1 | 7.60 | 7.64 | 3.63 | 1.44 |
| c02_p2_optonly_s2 | 6.11 | 5.96 | 2.96 | 1.49 |
| c03_p2_focal_s0 | 3.09 | 3.22 | 1.27 | 0.76 |
| c03_p2_focal_s1 | 2.94 | 2.84 | 1.33 | 0.72 |
| c03_p2_focal_s2 | 1.21 | 1.18 | 1.01 | 0.60 |
| c04_p2_temporal_s0 | 1.87 | 1.89 | 1.26 | 1.39 |
| c04_p2_temporal_s1 | 1.72 | 1.77 | 1.09 | 1.33 |
| c04_p2_temporal_s2 | 1.85 | 1.87 | 1.16 | 1.30 |
| c06_p2_balanced_s0 | 5.44 | 5.60 | 1.14 | 1.14 |
| c06_p2_balanced_s1 | 4.12 | 4.24 | 1.50 | 1.21 |
| c06_p2_balanced_s2 | 6.41 | 6.60 | 1.44 | 1.20 |
| c07_p2_stack2_s0 | 1.40 | 1.40 | 1.23 | 1.33 |
| c07_p2_stack2_s1 | 1.39 | 1.40 | 1.12 | 1.25 |
| c07_p2_stack2_s2 | 1.30 | 1.29 | 1.10 | 1.22 |
| c08_p2_ftgauss_s0 | 1.43 | 1.44 | 2.60 | 0.98 |
| c08_p2_ftgauss_s1 | 1.50 | 1.48 | 1.20 | 1.05 |
| c08_p2_ftgauss_s2 | 1.57 | 1.59 | 1.68 | 1.22 |
| c09_p2_ftfusion_s0 | 1.49 | 1.54 | 2.62 | 1.04 |
| c09_p2_ftfusion_s1 | 1.52 | 1.52 | 1.21 | 1.08 |
| c09_p2_ftfusion_s2 | 1.59 | 1.64 | 1.77 | 1.24 |

## headline_25 (hidden pixels; reference family: c01_p2_saropt)
| pipeline | family | mIoU (mean ± std, n) | AOI 95% CI | Forest | Agriculture | Urban | Bare Land | Water | whole-scene mIoU | ECE raw → cal |
|---|---|---|---|---|---|---|---|---|---|---|
| fusion:p2_crcdnet | c01_p2_saropt | 0.601 ± 0.008 (n=12) | [0.378, 0.672] | 0.65 | 0.32 | 0.55 | 0.64 | 0.84 | 0.644 | 0.087 → 0.162 |
| fusion:p2_crcdnet | c02_p2_optonly | 0.484 ± 0.011 (n=12) | [0.272, 0.561] | 0.53 | 0.24 | 0.27 | 0.59 | 0.79 | 0.596 | 0.155 → 0.280 |
| fusion:p2_crcdnet | c03_p2_focal | 0.584 ± 0.023 (n=12) | [0.371, 0.652] | 0.62 | 0.32 | 0.53 | 0.60 | 0.85 | 0.638 | 0.073 → 0.241 |
| fusion:p2_crcdnet | c04_p2_temporal | 0.610 ± 0.005 (n=12) | [0.426, 0.660] | 0.62 | 0.35 | 0.60 | 0.57 | 0.91 | 0.633 | 0.096 → 0.050 |
| fusion:p2_crcdnet | c06_p2_balanced | 0.545 ± 0.024 (n=12) | [0.326, 0.614] | 0.59 | 0.31 | 0.31 | 0.69 | 0.83 | 0.669 | 0.146 → 0.274 |
| fusion:p2_crcdnet | c07_p2_stack2 | 0.623 ± 0.009 (n=12) | [0.439, 0.668] | 0.59 | 0.33 | 0.63 | 0.63 | 0.93 | 0.639 | 0.082 → 0.042 |
| fusion:p2_crcdnet | c08_p2_ftgauss | 0.598 ± 0.014 (n=12) | [0.399, 0.617] | 0.60 | 0.36 | 0.53 | 0.62 | 0.88 | 0.626 | 0.059 → 0.037 |
| fusion:p2_crcdnet | c09_p2_ftfusion | 0.589 ± 0.012 (n=12) | [0.391, 0.615] | 0.58 | 0.35 | 0.51 | 0.61 | 0.88 | 0.620 | 0.067 → 0.041 |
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
| c08_p2_ftgauss vs c01_p2_saropt @ true | -0.0321 | [-0.0457, -0.0174] | [-0.0532, -0.0062] | 0.292 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true | -0.0390 | [-0.0548, -0.0212] | [-0.0619, -0.0104] | 0.042 | real |
| c02_p2_optonly vs c01_p2_saropt @ nofill | -0.2810 | [-0.3512, -0.1784] | [-0.3059, -0.0813] | 0.061 | suggestive |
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
| c07_p2_stack2 vs c01_p2_saropt @ gaussian | +0.0424 | [+0.0042, +0.0891] | [+0.0098, +0.1049] | 0.666 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian | +0.0025 | [-0.0345, +0.0386] | [-0.0575, +0.0561] | 1.000 | noise |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian | -0.0101 | [-0.0464, +0.0233] | [-0.0643, +0.0389] | 1.000 | noise |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet | -0.1166 | [-0.1596, -0.0780] | [-0.1342, -0.0517] | 0.026 | real |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0167 | [-0.0333, -0.0034] | [-0.0279, -0.0021] | 0.684 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0090 | [-0.0159, +0.0424] | [-0.0217, +0.0752] | 1.000 | noise |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0561 | [-0.0930, -0.0097] | [-0.0941, +0.0119] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet | +0.0219 | [-0.0187, +0.0663] | [-0.0108, +0.0788] | 1.000 | noise |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0049 | [-0.0441, +0.0308] | [-0.0678, +0.0510] | 1.000 | noise |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet | -0.0141 | [-0.0548, +0.0240] | [-0.0743, +0.0402] | 1.000 | noise |
| nofill vs gaussian @ c01_p2_saropt | -0.0231 | [-0.0708, +0.0281] | [-0.0912, +0.0719] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c01_p2_saropt | +0.0268 | [+0.0126, +0.0434] | [+0.0063, +0.0507] | 0.361 | suggestive |
| nofill vs fusion:p2_crcdnet @ c01_p2_saropt | -0.0499 | [-0.0922, -0.0066] | [-0.1083, +0.0356] | 1.000 | suggestive |
| nofill vs gaussian @ c02_p2_optonly | -0.1297 | [-0.2034, -0.0371] | [-0.1943, +0.0521] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c02_p2_optonly | +0.0845 | [+0.0562, +0.1108] | [+0.0295, +0.0947] | 0.026 | real |
| nofill vs fusion:p2_crcdnet @ c02_p2_optonly | -0.2143 | [-0.2926, -0.1069] | [-0.2718, +0.0133] | 1.000 | suggestive |
| nofill vs gaussian @ c03_p2_focal | -0.0938 | [-0.1886, +0.0080] | [-0.2226, +0.1076] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c03_p2_focal | +0.0260 | [+0.0100, +0.0462] | [+0.0025, +0.0638] | 0.805 | suggestive |
| nofill vs fusion:p2_crcdnet @ c03_p2_focal | -0.1197 | [-0.2049, -0.0300] | [-0.2397, +0.0530] | 1.000 | suggestive |
| nofill vs gaussian @ c04_p2_temporal | -0.0413 | [-0.0879, +0.0104] | [-0.0896, +0.0344] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c04_p2_temporal | +0.0097 | [-0.0007, +0.0245] | [-0.0035, +0.0350] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c04_p2_temporal | -0.0510 | [-0.0955, -0.0049] | [-0.1115, +0.0247] | 1.000 | suggestive |
| nofill vs gaussian @ c06_p2_balanced | +0.0753 | [+0.0153, +0.1239] | [-0.0407, +0.1562] | 1.000 | suggestive |
| fusion:p2_crcdnet vs gaussian @ c06_p2_balanced | +0.0282 | [+0.0117, +0.0448] | [+0.0073, +0.0379] | 0.220 | suggestive |
| nofill vs fusion:p2_crcdnet @ c06_p2_balanced | +0.0471 | [-0.0062, +0.0917] | [-0.0563, +0.1326] | 1.000 | noise |
| nofill vs gaussian @ c07_p2_stack2 | -0.0141 | [-0.0501, +0.0271] | [-0.0691, +0.0675] | 1.000 | noise |
| fusion:p2_crcdnet vs gaussian @ c07_p2_stack2 | +0.0063 | [-0.0024, +0.0145] | [-0.0077, +0.0185] | 1.000 | noise |
| nofill vs fusion:p2_crcdnet @ c07_p2_stack2 | -0.0203 | [-0.0500, +0.0142] | [-0.0632, +0.0514] | 1.000 | noise |
| nofill vs gaussian @ c08_p2_ftgauss | -0.1333 | [-0.2079, -0.0633] | [-0.2086, -0.0244] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c08_p2_ftgauss | +0.0194 | [+0.0057, +0.0354] | [-0.0015, +0.0500] | 1.000 | suggestive |
| nofill vs fusion:p2_crcdnet @ c08_p2_ftgauss | -0.1527 | [-0.2229, -0.0881] | [-0.2222, -0.0546] | 0.026 | real |
| nofill vs gaussian @ c09_p2_ftfusion | -0.1426 | [-0.2192, -0.0690] | [-0.2202, -0.0249] | 0.026 | real |
| fusion:p2_crcdnet vs gaussian @ c09_p2_ftfusion | +0.0228 | [+0.0079, +0.0409] | [-0.0018, +0.0587] | 1.000 | suggestive |
| nofill vs fusion:p2_crcdnet @ c09_p2_ftfusion | -0.1654 | [-0.2380, -0.0982] | [-0.2378, -0.0582] | 0.026 | real |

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
| c08_p2_ftgauss vs c01_p2_saropt @ true : Water | -0.0165 | [-0.0983, -0.0137] | 0.595 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Forest | -0.0466 | [-0.0591, +0.0060] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Agriculture | -0.0322 | [-0.0616, +0.0127] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Urban | -0.0872 | [-0.1383, +0.0010] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ true : Water | -0.0153 | [-0.1282, -0.0118] | 0.544 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Urban | -0.1123 | [-0.1993, +0.0406] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Bare Land | -0.2933 | [-0.3798, -0.0320] | 0.070 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ nofill : Water | -0.7310 | [-0.8270, -0.0313] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Forest | -0.1153 | [-0.1878, +0.0262] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ nofill : Urban | -0.1932 | [-0.5203, +0.0124] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Forest | -0.0898 | [-0.1523, +0.0785] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ nofill : Water | +0.1012 | [+0.0135, +0.4743] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Forest | +0.0731 | [+0.0373, +0.1483] | 0.131 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ nofill : Agriculture | +0.0369 | [+0.0058, +0.0435] | 0.826 | suggestive |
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
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Forest | -0.0630 | [-0.1356, -0.0274] | 0.544 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Urban | -0.2261 | [-0.3712, -0.0072] | 0.256 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ gaussian : Water | -0.0659 | [-0.0894, -0.0213] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Urban | +0.1036 | [+0.0331, +0.2127] | 0.070 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ gaussian : Water | +0.0901 | [+0.0597, +0.2810] | 0.504 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ gaussian : Water | +0.0398 | [+0.0000, +0.1746] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Forest | -0.0577 | [-0.0754, -0.0030] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Bare Land | -0.0396 | [-0.0580, +0.0369] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ gaussian : Water | +0.0373 | [+0.0006, +0.1548] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.1126 | [-0.1541, +0.0031] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Agriculture | -0.0812 | [-0.1077, -0.0035] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2826 | [-0.3610, -0.0589] | 0.131 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Bare Land | -0.0544 | [-0.0751, +0.0173] | 1.000 | suggestive |
| c02_p2_optonly vs c01_p2_saropt @ fusion:p2_crcdnet : Water | -0.0522 | [-0.0850, -0.0068] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0221 | [-0.0316, +0.0076] | 1.000 | suggestive |
| c03_p2_focal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.0165 | [-0.0475, +0.0050] | 1.000 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.0511 | [+0.0258, +0.0814] | 0.070 | suggestive |
| c04_p2_temporal vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0635 | [+0.0347, +0.2370] | 0.504 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0523 | [-0.0893, -0.0322] | 1.000 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | -0.2419 | [-0.3529, -0.0266] | 0.070 | suggestive |
| c06_p2_balanced vs c01_p2_saropt @ fusion:p2_crcdnet : Water | -0.0173 | [-0.0760, -0.0026] | 1.000 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Urban | +0.0853 | [+0.0084, +0.1954] | 0.317 | suggestive |
| c07_p2_stack2 vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0836 | [+0.0466, +0.2968] | 0.504 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0494 | [-0.0772, +0.0093] | 1.000 | suggestive |
| c08_p2_ftgauss vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0330 | [+0.0000, +0.1551] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Forest | -0.0661 | [-0.0866, -0.0008] | 1.000 | suggestive |
| c09_p2_ftfusion vs c01_p2_saropt @ fusion:p2_crcdnet : Water | +0.0336 | [+0.0000, +0.1543] | 1.000 | suggestive |
