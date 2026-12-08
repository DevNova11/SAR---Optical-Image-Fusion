# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:classifier_dw, rule
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.199 (0.14/0.37) [0.04, 0.29] ×2.72 | 0.166 (0.11/0.33) [0.00, 0.21] ×3.02 | 0.392 (0.67/0.28) [0.09, 0.77] ×0.42 |
| true | rule (upper bound) | argmax | 0.049 (0.03/0.14) [0.00, 0.07] ×4.59 | 0.082 (0.05/0.20) [0.00, 0.12] ×3.88 | 0.246 (0.25/0.24) [0.00, 0.33] ×0.95 |
| nofill | trained:classifier_dw | argmax | 0.090 (0.06/0.20) [0.06, 0.13] ×3.53 | 0.097 (0.06/0.27) [0.00, 0.11] ×4.53 | 0.196 (0.13/0.37) [0.07, 0.42] ×2.83 |
| gaussian | trained:classifier_dw | argmax | 0.104 (0.16/0.08) [0.03, 0.22] ×0.49 | 0.092 (0.06/0.28) [0.00, 0.11] ×4.99 | 0.090 (0.05/0.38) [0.05, 0.18] ×7.42 |
| gaussian | rule | argmax | 0.028 (0.02/0.10) [0.00, 0.05] ×6.15 | 0.060 (0.03/0.22) [0.00, 0.10] ×6.42 | 0.159 (0.15/0.18) [0.00, 0.21] ×1.20 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.100±0.002 (0.14/0.08) [0.04, 0.20] ×0.54 | 0.098±0.001 (0.06/0.26) [0.00, 0.12] ×4.39 | 0.123±0.005 (0.07/0.38) [0.06, 0.18] ×5.23 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.029±0.001 (0.02/0.09) [0.00, 0.04] ×4.86 | 0.061±0.001 (0.04/0.22) [0.00, 0.11] ×6.32 | 0.160±0.002 (0.15/0.17) [0.00, 0.22] ×1.15 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.180 (0.12/0.34) [0.05, 0.27] ×2.82 | 0.142 (0.10/0.27) [0.00, 0.16] ×2.86 | 0.474 (0.47/0.48) [0.27, 0.68] ×1.02 |
| true | rule (upper bound) | argmax | 0.037 (0.02/0.13) [0.01, 0.06] ×6.38 | 0.085 (0.05/0.22) [0.00, 0.13] ×4.07 | 0.222 (0.20/0.25) [0.02, 0.35] ×1.24 |
| nofill | trained:classifier_dw | argmax | 0.140 (0.09/0.28) [0.06, 0.18] ×3.06 | 0.122 (0.08/0.26) [0.00, 0.15] ×3.21 | 0.356 (0.27/0.51) [0.21, 0.56] ×1.88 |
| gaussian | trained:classifier_dw | argmax | 0.161 (0.12/0.24) [0.06, 0.23] ×1.96 | 0.120 (0.08/0.26) [0.00, 0.14] ×3.30 | 0.234 (0.15/0.51) [0.16, 0.28] ×3.39 |
| gaussian | rule | argmax | 0.031 (0.02/0.12) [0.01, 0.05] ×6.91 | 0.078 (0.05/0.22) [0.00, 0.13] ×4.68 | 0.195 (0.17/0.23) [0.01, 0.34] ×1.33 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.160±0.000 (0.12/0.24) [0.06, 0.23] ×1.99 | 0.123±0.000 (0.08/0.26) [0.00, 0.15] ×3.16 | 0.278±0.005 (0.19/0.51) [0.18, 0.37] ×2.70 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.032±0.000 (0.02/0.12) [0.01, 0.06] ×6.47 | 0.078±0.000 (0.05/0.22) [0.00, 0.13] ×4.65 | 0.196±0.000 (0.17/0.23) [0.01, 0.35] ×1.31 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | urban_gain | +0.001 | [-0.004, +0.005] | 0.786 | 0.691 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | forest_loss | +0.001 | [-0.003, +0.007] | 0.830 | 0.660 | 33% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | water_change | +0.001 | [-0.001, +0.010] | 0.636 | 0.891 | 0% of 4 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | -0.014 | [-0.092, +0.026] | 0.834 | 0.949 | 50% of 4 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | +0.005 | [-0.001, +0.030] | 0.218 | 0.566 | 67% of 3 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | water_change | +0.105 | [-0.013, +0.354] | 0.070 | 0.027 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | -0.004 | [-0.028, +0.008] | 0.647 | 0.737 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | +0.006 | [-0.001, +0.027] | 0.233 | 0.200 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | water_change | +0.032 | [-0.019, +0.060] | 0.255 | 0.075 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | urban_gain | -0.010 | [-0.072, +0.021] | 0.834 | 0.970 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | forest_loss | -0.001 | [-0.014, +0.025] | 1.000 | 0.945 | 0% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | water_change | +0.073 | [+0.005, +0.298] | 0.036 | 0.009 | 50% of 4 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.263 (0.20/0.40) [0.11, 0.40] ×2.06 | 0.196 (0.13/0.39) [0.00, 0.23] ×2.93 | 0.322 (0.38/0.28) [0.18, 0.49] ×0.72 |
| true | rule (upper bound) | argmax | 0.068 (0.04/0.16) [0.02, 0.09] ×3.85 | 0.139 (0.09/0.31) [0.00, 0.19] ×3.50 | 0.100 (0.08/0.13) [0.00, 0.20] ×1.68 |
| nofill | trained:classifier_dw | argmax | 0.205 (0.14/0.35) [0.11, 0.24] ×2.43 | 0.163 (0.11/0.34) [0.00, 0.22] ×3.20 | 0.189 (0.13/0.34) [0.11, 0.32] ×2.62 |
| gaussian | trained:classifier_dw | argmax | 0.207 (0.17/0.27) [0.12, 0.31] ×1.58 | 0.158 (0.10/0.33) [0.00, 0.20] ×3.21 | 0.131 (0.08/0.34) [0.08, 0.28] ×4.24 |
| gaussian | rule | argmax | 0.054 (0.03/0.14) [0.02, 0.09] ×4.37 | 0.125 (0.08/0.32) [0.00, 0.18] ×4.15 | 0.069 (0.05/0.09) [0.00, 0.20] ×1.75 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.205±0.001 (0.17/0.27) [0.12, 0.29] ×1.61 | 0.163±0.001 (0.11/0.33) [0.00, 0.21] ×3.06 | 0.150±0.005 (0.10/0.35) [0.09, 0.22] ×3.61 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.056±0.001 (0.04/0.14) [0.02, 0.10] ×3.98 | 0.125±0.001 (0.08/0.32) [0.00, 0.19] ×4.12 | 0.073±0.003 (0.06/0.10) [0.00, 0.20] ×1.74 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.146 (0.10/0.31) [0.03, 0.27] ×3.29 | 0.114 (0.08/0.22) [0.00, 0.13] ×2.83 | 0.519 (0.49/0.55) [0.30, 0.70] ×1.11 |
| true | rule (upper bound) | argmax | 0.027 (0.02/0.13) [0.01, 0.06] ×8.45 | 0.063 (0.04/0.17) [0.00, 0.10] ×4.35 | 0.240 (0.22/0.27) [0.02, 0.37] ×1.22 |
| nofill | trained:classifier_dw | argmax | 0.110 (0.07/0.26) [0.03, 0.18] ×3.70 | 0.102 (0.07/0.22) [0.00, 0.12] ×3.21 | 0.402 (0.31/0.59) [0.21, 0.60] ×1.93 |
| gaussian | trained:classifier_dw | argmax | 0.150 (0.11/0.25) [0.04, 0.25] ×2.33 | 0.102 (0.07/0.22) [0.00, 0.12] ×3.35 | 0.289 (0.19/0.59) [0.17, 0.35] ×3.08 |
| gaussian | rule | argmax | 0.025 (0.01/0.12) [0.01, 0.06] ×8.94 | 0.058 (0.03/0.17) [0.00, 0.10] ×4.94 | 0.216 (0.19/0.25) [0.01, 0.36] ×1.35 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.148±0.000 (0.11/0.25) [0.04, 0.24] ×2.37 | 0.104±0.001 (0.07/0.22) [0.00, 0.12] ×3.21 | 0.331±0.004 (0.23/0.59) [0.20, 0.44] ×2.57 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.025±0.000 (0.01/0.12) [0.01, 0.06] ×8.43 | 0.058±0.000 (0.04/0.17) [0.00, 0.10] ×4.92 | 0.215±0.002 (0.19/0.25) [0.01, 0.37] ×1.33 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.219 (0.14/0.46) [0.07, 0.31] ×3.24 | 0.146 (0.09/0.34) [0.00, 0.19] ×3.64 | 0.515 (0.65/0.43) [0.21, 0.83] ×0.65 |
| true | rule (upper bound) | argmax | 0.045 (0.03/0.14) [0.00, 0.06] ×5.28 | 0.095 (0.06/0.22) [0.00, 0.15] ×3.72 | 0.250 (0.25/0.25) [0.00, 0.33] ×1.02 |
| nofill | trained:classifier_dw | argmax | 0.042 (0.02/0.30) [0.02, 0.07] ×13.34 | 0.061 (0.03/0.36) [0.00, 0.09] ×10.86 | 0.186 (0.13/0.35) [0.08, 0.41] ×2.81 |
| gaussian | trained:classifier_dw | argmax | 0.031 (0.02/0.28) [0.01, 0.07] ×17.24 | 0.034 (0.02/0.12) [0.00, 0.05] ×6.05 | 0.094 (0.05/0.34) [0.05, 0.14] ×6.24 |
| gaussian | rule | argmax | 0.027 (0.02/0.10) [0.00, 0.04] ×6.66 | 0.031 (0.02/0.08) [0.00, 0.06] ×4.44 | 0.111 (0.09/0.16) [0.00, 0.16] ×1.79 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.032±0.001 (0.02/0.28) [0.01, 0.07] ×16.88 | 0.045±0.001 (0.03/0.19) [0.00, 0.06] ×7.26 | 0.113±0.005 (0.07/0.32) [0.07, 0.14] ×4.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.025±0.000 (0.01/0.10) [0.00, 0.03] ×6.88 | 0.035±0.002 (0.02/0.10) [0.00, 0.07] ×4.92 | 0.132±0.013 (0.11/0.16) [0.00, 0.18] ×1.50 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.180 (0.12/0.34) [0.05, 0.27] ×2.82 | 0.142 (0.10/0.27) [0.00, 0.16] ×2.86 | 0.474 (0.47/0.48) [0.27, 0.68] ×1.02 |
| true | rule (upper bound) | argmax | 0.037 (0.02/0.13) [0.01, 0.06] ×6.38 | 0.085 (0.05/0.22) [0.00, 0.13] ×4.07 | 0.222 (0.20/0.25) [0.02, 0.35] ×1.24 |
| nofill | trained:classifier_dw | argmax | 0.060 (0.03/0.26) [0.02, 0.10] ×7.85 | 0.082 (0.05/0.28) [0.00, 0.11] ×5.92 | 0.262 (0.19/0.44) [0.11, 0.45] ×2.34 |
| gaussian | trained:classifier_dw | argmax | 0.048 (0.03/0.26) [0.01, 0.09] ×9.82 | 0.074 (0.05/0.18) [0.00, 0.09] ×3.89 | 0.161 (0.10/0.43) [0.11, 0.19] ×4.32 |
| gaussian | rule | argmax | 0.029 (0.02/0.12) [0.01, 0.05] ×7.07 | 0.058 (0.04/0.16) [0.00, 0.10] ×4.38 | 0.143 (0.11/0.19) [0.01, 0.26] ×1.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.048±0.001 (0.03/0.26) [0.01, 0.09] ×9.64 | 0.078±0.002 (0.05/0.21) [0.00, 0.09] ×4.40 | 0.187±0.006 (0.12/0.42) [0.10, 0.24] ×3.45 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.028±0.000 (0.02/0.11) [0.01, 0.05] ×7.18 | 0.059±0.001 (0.04/0.17) [0.00, 0.11] ×4.58 | 0.157±0.008 (0.13/0.20) [0.01, 0.26] ×1.52 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | urban_gain | -0.001 | [-0.005, +0.005] | 0.666 | 0.790 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | forest_loss | +0.005 | [-0.001, +0.011] | 0.629 | 0.460 | 33% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | water_change | +0.020 | [+0.000, +0.027] | 0.113 | 0.216 | 25% of 4 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.011 | [+0.001, +0.014] | 0.037 | 0.153 | 75% of 4 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | +0.027 | [-0.002, +0.041] | 0.221 | 0.031 | 67% of 3 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | water_change | +0.092 | [-0.035, +0.328] | 0.205 | 0.039 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.001 | [-0.005, +0.002] | 0.566 | 0.430 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | +0.011 | [+0.000, +0.014] | 0.105 | 0.070 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | water_change | +0.018 | [-0.045, +0.047] | 0.313 | 0.296 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | urban_gain | +0.010 | [+0.002, +0.012] | 0.037 | 0.160 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | forest_loss | +0.016 | [-0.004, +0.027] | 0.368 | 0.337 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | water_change | +0.073 | [+0.010, +0.281] | 0.010 | 0.001 | 75% of 4 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.263 (0.20/0.40) [0.11, 0.40] ×2.06 | 0.196 (0.13/0.39) [0.00, 0.23] ×2.93 | 0.322 (0.38/0.28) [0.18, 0.49] ×0.72 |
| true | rule (upper bound) | argmax | 0.068 (0.04/0.16) [0.02, 0.09] ×3.85 | 0.139 (0.09/0.31) [0.00, 0.19] ×3.50 | 0.100 (0.08/0.13) [0.00, 0.20] ×1.68 |
| nofill | trained:classifier_dw | argmax | 0.118 (0.07/0.34) [0.05, 0.18] ×4.79 | 0.100 (0.06/0.33) [0.00, 0.15] ×5.52 | 0.115 (0.08/0.23) [0.08, 0.14] ×3.06 |
| gaussian | trained:classifier_dw | argmax | 0.086 (0.05/0.29) [0.03, 0.18] ×5.80 | 0.094 (0.06/0.23) [0.00, 0.14] ×3.81 | 0.080 (0.05/0.23) [0.01, 0.22] ×4.78 |
| gaussian | rule | argmax | 0.053 (0.03/0.15) [0.03, 0.09] ×4.47 | 0.093 (0.06/0.24) [0.00, 0.16] ×4.25 | 0.048 (0.03/0.09) [0.00, 0.15] ×2.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.085±0.001 (0.05/0.29) [0.03, 0.18] ×5.81 | 0.095±0.002 (0.06/0.26) [0.00, 0.13] ×4.39 | 0.074±0.005 (0.05/0.20) [0.03, 0.10] ×4.35 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.053±0.001 (0.03/0.14) [0.03, 0.09] ×4.45 | 0.089±0.001 (0.05/0.25) [0.00, 0.15] ×4.52 | 0.049±0.003 (0.04/0.08) [0.00, 0.15] ×2.28 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.146 (0.10/0.31) [0.03, 0.27] ×3.29 | 0.114 (0.08/0.22) [0.00, 0.13] ×2.83 | 0.519 (0.49/0.55) [0.30, 0.70] ×1.11 |
| true | rule (upper bound) | argmax | 0.027 (0.02/0.13) [0.01, 0.06] ×8.45 | 0.063 (0.04/0.17) [0.00, 0.10] ×4.35 | 0.240 (0.22/0.27) [0.02, 0.37] ×1.22 |
| nofill | trained:classifier_dw | argmax | 0.040 (0.02/0.22) [0.01, 0.09] ×10.11 | 0.074 (0.04/0.26) [0.00, 0.09] ×6.12 | 0.291 (0.20/0.51) [0.11, 0.51] ×2.49 |
| gaussian | trained:classifier_dw | argmax | 0.038 (0.02/0.26) [0.01, 0.08] ×12.74 | 0.065 (0.04/0.16) [0.00, 0.07] ×3.93 | 0.201 (0.13/0.51) [0.11, 0.26] ×4.07 |
| gaussian | rule | argmax | 0.022 (0.01/0.11) [0.01, 0.06] ×9.11 | 0.042 (0.03/0.11) [0.00, 0.08] ×4.44 | 0.156 (0.12/0.21) [0.01, 0.27] ×1.71 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.039±0.000 (0.02/0.26) [0.01, 0.08] ×12.41 | 0.069±0.002 (0.04/0.19) [0.00, 0.08] ×4.40 | 0.223±0.006 (0.14/0.49) [0.10, 0.30] ×3.43 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.022±0.000 (0.01/0.11) [0.01, 0.05] ×9.37 | 0.045±0.001 (0.03/0.13) [0.00, 0.08] ×4.61 | 0.174±0.008 (0.14/0.22) [0.01, 0.27] ×1.55 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:classifier_dw | 0.211 | 0.100 | 0.485 |
| true | rule | 0.032 | 0.043 | 0.145 |
| nofill | trained:classifier_dw | 0.030 | 0.040 | 0.213 |
| gaussian | trained:classifier_dw | 0.022 | 0.041 | 0.149 |
| gaussian | rule | 0.030 | 0.033 | 0.075 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | 0.023 | 0.043 | 0.140 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | 0.029 | 0.034 | 0.084 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|rule | 0.29 (0.040, 0.029) | 0.30 (0.090, 0.034) | 0.27 (0.194, 0.084) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:classifier_dw | 0.42 (0.073, 0.023) | 0.36 (0.097, 0.042) | 0.35 (0.262, 0.144) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|rule | 0.33 (0.042, 0.029) | 0.29 (0.091, 0.034) | 0.27 (0.198, 0.090) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:classifier_dw | 0.41 (0.074, 0.023) | 0.42 (0.100, 0.043) | 0.35 (0.253, 0.140) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|rule | 0.29 (0.040, 0.029) | 0.29 (0.091, 0.034) | 0.25 (0.191, 0.079) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:classifier_dw | 0.42 (0.073, 0.023) | 0.42 (0.098, 0.043) | 0.34 (0.249, 0.135) |
| gaussian|rule | 0.28 (0.044, 0.030) | 0.30 (0.087, 0.033) | 0.25 (0.186, 0.075) |
| gaussian|trained:classifier_dw | 0.42 (0.072, 0.022) | 0.43 (0.098, 0.041) | 0.84 (0.214, 0.149) |
| nofill|trained:classifier_dw | 0.48 (0.084, 0.030) | 0.37 (0.096, 0.040) | 0.36 (0.330, 0.213) |
| true|rule | 0.22 (0.050, 0.032) | 0.30 (0.119, 0.043) | 0.43 (0.253, 0.145) |
| true|trained:classifier_dw | 0.70 (0.265, 0.211) | 0.42 (0.166, 0.100) | 0.35 (0.550, 0.485) |
- WARNING: trained on the selection slice (thresholds are in-sample for them): ['trained:classifier_dw']
