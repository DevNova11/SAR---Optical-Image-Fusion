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
| fusion:p2_crcdnet | c01_p2_saropt | 0.420 ± 0.013 (n=12) | [0.248, 0.443] | 0.52 | 0.20 | 0.34 | 0.32 | 0.71 | 0.571 | 0.184 → 0.076 |
| fusion:p2_crcdnet | c02_p2_optonly | 0.348 ± 0.016 (n=12) | [0.163, 0.398] | 0.48 | 0.13 | 0.08 | 0.42 | 0.63 | 0.517 | 0.293 → 0.168 |
| fusion:p2_crcdnet | c03_p2_focal | 0.420 ± 0.038 (n=12) | [0.248, 0.443] | 0.51 | 0.22 | 0.34 | 0.34 | 0.70 | 0.540 | 0.037 → 0.149 |
| fusion:p2_crcdnet | c04_p2_temporal | 0.593 ± 0.019 (n=12) | [0.352, 0.594] | 0.59 | 0.33 | 0.59 | 0.60 | 0.85 | 0.653 | 0.047 → 0.098 |
| fusion:p2_crcdnet | c06_p2_balanced | 0.384 ± 0.011 (n=12) | [0.171, 0.433] | 0.43 | 0.18 | 0.13 | 0.46 | 0.70 | 0.618 | 0.260 → 0.155 |
| fusion:p2_crcdnet | c07_p2_stack2 | 0.643 ± 0.022 (n=12) | [0.455, 0.662] | 0.62 | 0.39 | 0.73 | 0.58 | 0.88 | 0.686 | 0.047 → 0.033 |
| fusion:p2_crcdnet | c08_p2_ftgauss | 0.513 ± 0.013 (n=12) | [0.392, 0.524] | 0.57 | 0.34 | 0.61 | 0.32 | 0.73 | 0.590 | 0.081 → 0.077 |
| fusion:p2_crcdnet | c09_p2_ftfusion | 0.514 ± 0.016 (n=12) | [0.390, 0.525] | 0.57 | 0.34 | 0.61 | 0.33 | 0.72 | 0.590 | 0.087 → 0.074 |
| gaussian | c01_p2_saropt | 0.397 ± 0.034 (n=3) | [0.245, 0.427] | 0.51 | 0.21 | 0.32 | 0.27 | 0.67 | 0.562 | 0.194 → 0.063 |
| gaussian | c02_p2_optonly | 0.318 ± 0.035 (n=3) | [0.146, 0.380] | 0.47 | 0.14 | 0.08 | 0.31 | 0.58 | 0.504 | 0.316 → 0.149 |
| gaussian | c03_p2_focal | 0.398 ± 0.037 (n=3) | [0.244, 0.422] | 0.51 | 0.21 | 0.33 | 0.27 | 0.68 | 0.531 | 0.050 → 0.130 |
| gaussian | c04_p2_temporal | 0.582 ± 0.021 (n=3) | [0.353, 0.582] | 0.60 | 0.33 | 0.58 | 0.55 | 0.85 | 0.649 | 0.055 → 0.097 |
| gaussian | c06_p2_balanced | 0.389 ± 0.008 (n=3) | [0.161, 0.454] | 0.44 | 0.19 | 0.13 | 0.51 | 0.67 | 0.620 | 0.257 → 0.164 |
| gaussian | c07_p2_stack2 | 0.641 ± 0.026 (n=3) | [0.438, 0.658] | 0.62 | 0.39 | 0.73 | 0.59 | 0.87 | 0.686 | 0.046 → 0.032 |
| gaussian | c08_p2_ftgauss | 0.508 ± 0.021 (n=3) | [0.393, 0.529] | 0.58 | 0.37 | 0.59 | 0.29 | 0.71 | 0.588 | 0.085 → 0.087 |
| gaussian | c09_p2_ftfusion | 0.501 ± 0.027 (n=3) | [0.383, 0.524] | 0.57 | 0.36 | 0.59 | 0.31 | 0.69 | 0.584 | 0.099 → 0.079 |
| nofill | c01_p2_saropt | 0.439 ± 0.003 (n=3) | [0.323, 0.461] | 0.42 | 0.29 | 0.57 | 0.25 | 0.68 | 0.579 | 0.106 → 0.021 |
| nofill | c02_p2_optonly | 0.185 ± 0.026 (n=3) | [0.141, 0.219] | 0.28 | 0.06 | 0.37 | 0.13 | 0.10 | 0.460 | 0.200 → 0.061 |
| nofill | c03_p2_focal | 0.396 ± 0.056 (n=3) | [0.289, 0.437] | 0.35 | 0.29 | 0.53 | 0.15 | 0.66 | 0.531 | 0.044 → 0.081 |
| nofill | c04_p2_temporal | 0.633 ± 0.017 (n=3) | [0.403, 0.648] | 0.51 | 0.36 | 0.80 | 0.61 | 0.89 | 0.667 | 0.032 → 0.024 |
| nofill | c06_p2_balanced | 0.472 ± 0.016 (n=3) | [0.349, 0.480] | 0.45 | 0.34 | 0.54 | 0.35 | 0.69 | 0.652 | 0.086 → 0.014 |
| nofill | c07_p2_stack2 | 0.640 ± 0.025 (n=3) | [0.443, 0.657] | 0.60 | 0.38 | 0.75 | 0.57 | 0.89 | 0.685 | 0.039 → 0.035 |
| nofill | c08_p2_ftgauss | 0.383 ± 0.053 (n=3) | [0.284, 0.435] | 0.31 | 0.28 | 0.54 | 0.12 | 0.66 | 0.544 | 0.191 → 0.054 |
| nofill | c09_p2_ftfusion | 0.373 ± 0.066 (n=3) | [0.273, 0.426] | 0.28 | 0.28 | 0.54 | 0.12 | 0.66 | 0.541 | 0.200 → 0.060 |
| true | c01_p2_saropt | 0.647 ± 0.047 (n=3) | [0.517, 0.671] | 0.69 | 0.43 | 0.71 | 0.44 | 0.96 | 0.654 | 0.068 → 0.033 |
| true | c02_p2_optonly | 0.600 ± 0.078 (n=3) | [0.478, 0.635] | 0.67 | 0.38 | 0.68 | 0.30 | 0.97 | 0.605 | 0.090 → 0.049 |
| true | c03_p2_focal | 0.591 ± 0.038 (n=3) | [0.468, 0.616] | 0.67 | 0.40 | 0.70 | 0.29 | 0.89 | 0.598 | 0.094 → 0.047 |
| true | c04_p2_temporal | 0.661 ± 0.025 (n=3) | [0.496, 0.686] | 0.66 | 0.45 | 0.73 | 0.50 | 0.96 | 0.673 | 0.059 → 0.009 |
| true | c06_p2_balanced | 0.730 ± 0.012 (n=3) | [0.533, 0.747] | 0.69 | 0.46 | 0.81 | 0.71 | 0.97 | 0.749 | 0.036 → 0.015 |
| true | c07_p2_stack2 | 0.682 ± 0.007 (n=3) | [0.477, 0.706] | 0.64 | 0.42 | 0.78 | 0.64 | 0.93 | 0.699 | 0.044 → 0.022 |
| true | c08_p2_ftgauss | 0.623 ± 0.032 (n=3) | [0.483, 0.640] | 0.68 | 0.37 | 0.69 | 0.44 | 0.94 | 0.627 | 0.071 → 0.077 |
| true | c09_p2_ftfusion | 0.619 ± 0.033 (n=3) | [0.479, 0.638] | 0.67 | 0.37 | 0.69 | 0.43 | 0.93 | 0.624 | 0.070 → 0.073 |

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
