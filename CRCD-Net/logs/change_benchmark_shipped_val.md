# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:classifier_dw, rule
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_shipped.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.151 (0.11/0.24) [0.03, 0.31] ×2.23 | 0.235 (0.16/0.44) [0.05, 0.33] ×2.75 | 0.745 (0.66/0.86) [0.50, 0.78] ×1.32 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.172 (0.24/0.13) [0.02, 0.37] ×0.57 | 0.210 (0.21/0.21) [0.04, 0.28] ×1.03 | 0.721 (0.61/0.88) [0.52, 0.74] ×1.43 |
| true | rule (upper bound) | argmax | 0.035 (0.02/0.13) [0.03, 0.04] ×6.35 | 0.146 (0.11/0.21) [0.05, 0.22] ×1.83 | 0.226 (0.14/0.55) [0.08, 0.25] ×3.83 |
| true | rule (upper bound) | calibrated | 0.051 (0.03/0.14) [0.04, 0.08] ×4.44 | 0.182 (0.23/0.15) [0.08, 0.22] ×0.66 | 0.245 (0.16/0.53) [0.09, 0.26] ×3.36 |
| nofill | trained:classifier_dw | argmax | 0.046 (0.03/0.12) [0.01, 0.11] ×4.17 | 0.157 (0.10/0.41) [0.03, 0.28] ×4.18 | 0.069 (0.04/0.65) [0.02, 0.36] ×17.95 |
| nofill | trained:classifier_dw | calibrated | 0.039 (0.03/0.07) [0.01, 0.11] ×2.70 | 0.094 (0.06/0.23) [0.01, 0.24] ×3.91 | 0.068 (0.04/0.69) [0.02, 0.35] ×19.41 |
| gaussian | trained:classifier_dw | argmax | 0.008 (0.01/0.01) [0.00, 0.03] ×1.45 | 0.155 (0.10/0.35) [0.02, 0.24] ×3.56 | 0.088 (0.05/0.48) [0.08, 0.13] ×9.78 |
| gaussian | trained:classifier_dw | calibrated | 0.006 (0.01/0.01) [0.00, 0.03] ×1.08 | 0.103 (0.09/0.12) [0.02, 0.17] ×1.38 | 0.108 (0.07/0.25) [0.04, 0.11] ×3.62 |
| gaussian | rule | argmax | 0.020 (0.01/0.09) [0.01, 0.03] ×8.51 | 0.076 (0.05/0.20) [0.01, 0.14] ×4.28 | 0.057 (0.03/0.44) [0.00, 0.08] ×14.62 |
| gaussian | rule | calibrated | 0.040 (0.03/0.09) [0.03, 0.06] ×3.48 | 0.089 (0.06/0.16) [0.02, 0.15] ×2.51 | 0.057 (0.03/0.50) [0.00, 0.18] ×16.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.013±0.001 (0.01/0.02) [0.00, 0.07] ×1.59 | 0.184±0.004 (0.13/0.32) [0.02, 0.27] ×2.51 | 0.084±0.001 (0.05/0.47) [0.07, 0.18] ×10.21 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.013±0.001 (0.01/0.02) [0.00, 0.06] ×1.38 | 0.130±0.000 (0.12/0.14) [0.02, 0.21] ×1.13 | 0.081±0.001 (0.04/0.50) [0.07, 0.18] ×11.40 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.027±0.001 (0.02/0.11) [0.02, 0.03] ×7.13 | 0.091±0.002 (0.06/0.20) [0.02, 0.15] ×3.47 | 0.076±0.005 (0.04/0.45) [0.00, 0.09] ×10.91 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.054±0.001 (0.04/0.09) [0.04, 0.09] ×2.32 | 0.116±0.005 (0.09/0.16) [0.03, 0.18] ×1.68 | 0.063±0.008 (0.03/0.52) [0.00, 0.14] ×15.59 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.152 (0.13/0.19) [0.05, 0.33] ×1.52 | 0.217 (0.15/0.38) [0.07, 0.28] ×2.54 | 0.571 (0.44/0.83) [0.41, 0.60] ×1.90 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.156 (0.30/0.11) [0.03, 0.41] ×0.36 | 0.195 (0.20/0.19) [0.06, 0.24] ×0.93 | 0.560 (0.42/0.84) [0.54, 0.63] ×2.00 |
| true | rule (upper bound) | argmax | 0.038 (0.02/0.09) [0.02, 0.07] ×3.86 | 0.137 (0.11/0.19) [0.04, 0.20] ×1.81 | 0.150 (0.09/0.48) [0.07, 0.16] ×5.40 |
| true | rule (upper bound) | calibrated | 0.045 (0.03/0.08) [0.03, 0.10] ×2.65 | 0.172 (0.22/0.14) [0.08, 0.20] ×0.63 | 0.156 (0.09/0.46) [0.07, 0.16] ×4.95 |
| nofill | trained:classifier_dw | argmax | 0.110 (0.08/0.16) [0.04, 0.27] ×1.97 | 0.190 (0.13/0.37) [0.06, 0.26] ×2.92 | 0.149 (0.08/0.74) [0.09, 0.42] ×8.89 |
| nofill | trained:classifier_dw | calibrated | 0.126 (0.12/0.14) [0.04, 0.33] ×1.19 | 0.149 (0.11/0.22) [0.04, 0.24] ×1.95 | 0.145 (0.08/0.76) [0.08, 0.51] ×9.52 |
| gaussian | trained:classifier_dw | argmax | 0.120 (0.10/0.14) [0.04, 0.30] ×1.34 | 0.191 (0.13/0.36) [0.07, 0.25] ×2.74 | 0.205 (0.12/0.67) [0.17, 0.32] ×5.47 |
| gaussian | trained:classifier_dw | calibrated | 0.136 (0.14/0.13) [0.04, 0.34] ×0.95 | 0.155 (0.16/0.15) [0.05, 0.20] ×0.97 | 0.304 (0.23/0.47) [0.26, 0.49] ×2.08 |
| gaussian | rule | argmax | 0.032 (0.02/0.09) [0.02, 0.06] ×4.32 | 0.110 (0.08/0.19) [0.02, 0.17] ×2.49 | 0.080 (0.04/0.44) [0.02, 0.10] ×9.93 |
| gaussian | rule | calibrated | 0.040 (0.03/0.06) [0.03, 0.10] ×1.87 | 0.132 (0.12/0.14) [0.05, 0.17] ×1.14 | 0.071 (0.04/0.51) [0.02, 0.18] ×13.18 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.120±0.002 (0.10/0.14) [0.04, 0.31] ×1.36 | 0.201±0.001 (0.14/0.35) [0.06, 0.26] ×2.45 | 0.200±0.002 (0.12/0.66) [0.17, 0.34] ×5.64 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.134±0.003 (0.13/0.14) [0.04, 0.34] ×1.02 | 0.173±0.007 (0.17/0.18) [0.05, 0.22] ×1.04 | 0.190±0.003 (0.11/0.69) [0.16, 0.39] ×6.21 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.035±0.000 (0.02/0.09) [0.02, 0.06] ×4.02 | 0.118±0.001 (0.08/0.19) [0.03, 0.18] ×2.26 | 0.094±0.003 (0.05/0.44) [0.05, 0.10] ×8.37 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.043±0.002 (0.04/0.05) [0.03, 0.11] ×1.49 | 0.149±0.002 (0.15/0.14) [0.06, 0.19] ×0.94 | 0.076±0.005 (0.04/0.51) [0.03, 0.17] ×12.46 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | urban_gain | +0.007 | [-0.002, +0.014] | 0.134 | 0.045 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | forest_loss | +0.015 | [+0.001, +0.024] | 0.001 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | water_change | +0.019 | [+0.002, +0.030] | 0.029 | 0.018 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | urban_gain | +0.014 | [+0.005, +0.030] | 0.001 | 0.033 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | forest_loss | +0.026 | [+0.002, +0.044] | 0.038 | 0.001 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | water_change | +0.006 | [-0.040, +0.007] | 0.172 | 0.063 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | urban_gain | +0.008 | [-0.003, +0.054] | 0.116 | 0.088 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | forest_loss | +0.031 | [+0.002, +0.053] | 0.021 | 0.036 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | water_change | -0.018 | [-0.028, +0.090] | 0.206 | 0.135 | 25% of 4 |
| calibrated vs argmax | gaussian | rule | whole | urban_gain | +0.008 | [-0.003, +0.048] | 0.129 | 0.060 | 83% of 6 |
| calibrated vs argmax | gaussian | rule | whole | forest_loss | +0.023 | [-0.004, +0.038] | 0.171 | 0.117 | 50% of 6 |
| calibrated vs argmax | gaussian | rule | whole | water_change | -0.009 | [-0.017, +0.105] | 0.710 | 0.395 | 50% of 4 |
| calibrated vs argmax | true | rule | whole | urban_gain | +0.007 | [-0.001, +0.041] | 0.094 | 0.041 | 50% of 6 |
| calibrated vs argmax | true | rule | whole | forest_loss | +0.035 | [-0.002, +0.063] | 0.072 | 0.043 | 67% of 6 |
| calibrated vs argmax | true | rule | whole | water_change | +0.006 | [-0.001, +0.031] | 0.137 | 0.627 | 50% of 4 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.038 | [+0.010, +0.084] | 0.005 | 0.001 | 80% of 5 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | +0.002 | [-0.056, +0.075] | 0.990 | 0.976 | 80% of 5 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | water_change | -0.020 | [-0.092, +0.238] | 0.256 | 0.072 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.006 | [-0.002, +0.039] | 0.162 | 0.150 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | +0.030 | [-0.011, +0.060] | 0.517 | 0.101 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | water_change | -0.004 | [-0.016, +0.060] | 0.659 | 0.602 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | urban_gain | +0.033 | [+0.002, +0.058] | 0.035 | 0.003 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | forest_loss | -0.028 | [-0.092, +0.045] | 0.785 | 0.336 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | water_change | -0.016 | [-0.090, +0.179] | 0.626 | 0.249 | 50% of 4 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | urban_gain | +0.032 | [+0.005, +0.084] | 0.032 | 0.003 | 60% of 5 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | forest_loss | -0.009 | [-0.055, +0.087] | 0.661 | 0.695 | 40% of 5 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | water_change | -0.040 | [-0.064, +0.284] | 0.179 | 0.087 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | urban_gain | +0.006 | [-0.000, +0.036] | 0.063 | 0.036 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | forest_loss | +0.027 | [-0.018, +0.048] | 0.605 | 0.122 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | water_change | -0.027 | [-0.037, +0.106] | 0.678 | 0.309 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | urban_gain | +0.026 | [+0.000, +0.059] | 0.049 | 0.007 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | forest_loss | -0.036 | [-0.095, +0.061] | 0.507 | 0.272 | 20% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | water_change | -0.013 | [-0.084, +0.178] | 0.626 | 0.297 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | urban_gain | +0.014 | [+0.004, +0.051] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | forest_loss | -0.028 | [-0.054, +0.018] | 0.212 | 0.114 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | water_change | -0.009 | [-0.014, +0.056] | 0.563 | 0.087 | 40% of 5 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | urban_gain | +0.016 | [+0.005, +0.060] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | forest_loss | -0.035 | [-0.056, +0.017] | 0.209 | 0.100 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | water_change | +0.099 | [+0.043, +0.166] | 0.029 | 0.012 | 75% of 4 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | urban_gain | +0.015 | [+0.001, +0.062] | 0.001 | 0.028 | 83% of 6 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | forest_loss | -0.040 | [-0.057, -0.004] | 0.027 | 0.003 | 17% of 6 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | water_change | -0.004 | [-0.006, +0.093] | 0.293 | 0.038 | 40% of 5 |
| calibrated vs argmax | true | trained:classifier_dw | whole | urban_gain | +0.004 | [-0.017, +0.115] | 0.757 | 0.780 | 50% of 6 |
| calibrated vs argmax | true | trained:classifier_dw | whole | forest_loss | -0.022 | [-0.053, +0.045] | 0.389 | 0.381 | 33% of 6 |
| calibrated vs argmax | true | trained:classifier_dw | whole | water_change | -0.011 | [-0.045, +0.127] | 0.883 | 0.677 | 60% of 5 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.309 (0.21/0.58) [0.13, 0.43] ×2.78 | 0.305 (0.22/0.50) [0.07, 0.39] ×2.26 | 0.793 (0.70/0.91) [0.25, 0.83] ×1.30 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.363 (0.37/0.36) [0.12, 0.47] ×0.97 | 0.295 (0.31/0.28) [0.15, 0.32] ×0.91 | 0.782 (0.68/0.92) [0.33, 0.80] ×1.35 |
| true | rule (upper bound) | argmax | 0.063 (0.04/0.24) [0.03, 0.11] ×6.74 | 0.091 (0.08/0.11) [0.05, 0.12] ×1.47 | 0.350 (0.25/0.56) [0.01, 0.40] ×2.22 |
| true | rule (upper bound) | calibrated | 0.067 (0.04/0.22) [0.04, 0.14] ×5.45 | 0.108 (0.16/0.08) [0.10, 0.14] ×0.52 | 0.385 (0.30/0.55) [0.00, 0.43] ×1.87 |
| nofill | trained:classifier_dw | argmax | 0.229 (0.15/0.49) [0.10, 0.37] ×3.28 | 0.260 (0.18/0.49) [0.06, 0.37] ×2.75 | 0.218 (0.13/0.77) [0.03, 0.66] ×6.07 |
| nofill | trained:classifier_dw | calibrated | 0.268 (0.19/0.43) [0.12, 0.41] ×2.21 | 0.221 (0.17/0.33) [0.06, 0.33] ×1.99 | 0.217 (0.13/0.80) [0.03, 0.73] ×6.38 |
| gaussian | trained:classifier_dw | argmax | 0.246 (0.18/0.40) [0.10, 0.39] ×2.28 | 0.265 (0.19/0.45) [0.05, 0.35] ×2.37 | 0.263 (0.17/0.63) [0.07, 0.68] ×3.80 |
| gaussian | trained:classifier_dw | calibrated | 0.272 (0.21/0.39) [0.12, 0.41] ×1.88 | 0.244 (0.27/0.23) [0.11, 0.27] ×0.85 | 0.382 (0.32/0.48) [0.08, 0.73] ×1.49 |
| gaussian | rule | argmax | 0.049 (0.03/0.21) [0.03, 0.10] ×7.81 | 0.066 (0.05/0.10) [0.03, 0.09] ×2.06 | 0.156 (0.09/0.50) [0.00, 0.18] ×5.48 |
| gaussian | rule | calibrated | 0.064 (0.04/0.15) [0.04, 0.13] ×3.57 | 0.076 (0.08/0.07) [0.06, 0.09] ×0.93 | 0.156 (0.09/0.59) [0.00, 0.36] ×6.51 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.241±0.007 (0.17/0.41) [0.09, 0.39] ×2.38 | 0.282±0.002 (0.21/0.44) [0.07, 0.36] ×2.10 | 0.246±0.001 (0.15/0.62) [0.07, 0.66] ×4.00 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.260±0.009 (0.19/0.40) [0.10, 0.41] ×2.07 | 0.265±0.007 (0.27/0.26) [0.11, 0.29] ×0.96 | 0.240±0.001 (0.15/0.64) [0.07, 0.73] ×4.32 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.058±0.001 (0.03/0.23) [0.03, 0.10] ×6.93 | 0.073±0.001 (0.06/0.10) [0.03, 0.10] ×1.81 | 0.169±0.006 (0.10/0.51) [0.00, 0.18] ×5.05 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.077±0.002 (0.05/0.15) [0.05, 0.14] ×2.80 | 0.091±0.003 (0.11/0.08) [0.08, 0.10] ×0.76 | 0.163±0.008 (0.09/0.60) [0.00, 0.36] ×6.32 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.095 (0.09/0.11) [0.03, 0.25] ×1.25 | 0.173 (0.12/0.32) [0.05, 0.22] ×2.70 | 0.392 (0.27/0.72) [0.28, 0.63] ×2.67 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.084 (0.23/0.05) [0.02, 0.35] ×0.23 | 0.138 (0.14/0.13) [0.04, 0.19] ×0.94 | 0.386 (0.26/0.74) [0.32, 0.68] ×2.84 |
| true | rule (upper bound) | argmax | 0.028 (0.02/0.06) [0.02, 0.05] ×3.23 | 0.159 (0.12/0.24) [0.03, 0.24] ×2.01 | 0.071 (0.04/0.37) [0.03, 0.11] ×9.47 |
| true | rule (upper bound) | calibrated | 0.035 (0.03/0.05) [0.02, 0.07] ×2.04 | 0.205 (0.25/0.17) [0.07, 0.26] ×0.69 | 0.071 (0.04/0.35) [0.03, 0.15] ×8.89 |
| nofill | trained:classifier_dw | argmax | 0.069 (0.06/0.09) [0.02, 0.20] ×1.69 | 0.152 (0.10/0.30) [0.04, 0.20] ×3.01 | 0.103 (0.06/0.69) [0.09, 0.27] ×12.51 |
| nofill | trained:classifier_dw | calibrated | 0.076 (0.08/0.07) [0.02, 0.26] ×0.97 | 0.107 (0.08/0.16) [0.03, 0.17] ×1.92 | 0.098 (0.05/0.71) [0.09, 0.35] ×13.55 |
| gaussian | trained:classifier_dw | argmax | 0.078 (0.07/0.08) [0.02, 0.24] ×1.13 | 0.154 (0.10/0.31) [0.05, 0.19] ×2.96 | 0.164 (0.09/0.71) [0.13, 0.33] ×7.62 |
| gaussian | trained:classifier_dw | calibrated | 0.087 (0.10/0.08) [0.03, 0.28] ×0.75 | 0.109 (0.11/0.11) [0.04, 0.15] ×1.04 | 0.240 (0.16/0.46) [0.12, 0.50] ×2.84 |
| gaussian | rule | argmax | 0.025 (0.02/0.06) [0.01, 0.05] ×3.56 | 0.130 (0.09/0.24) [0.02, 0.21] ×2.73 | 0.042 (0.02/0.35) [0.03, 0.05] ×15.62 |
| gaussian | rule | calibrated | 0.030 (0.03/0.04) [0.02, 0.06] ×1.50 | 0.160 (0.14/0.18) [0.04, 0.23] ×1.26 | 0.036 (0.02/0.40) [0.03, 0.07] ×21.73 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.078±0.001 (0.07/0.08) [0.02, 0.25] ×1.14 | 0.162±0.001 (0.11/0.30) [0.05, 0.21] ×2.66 | 0.166±0.003 (0.09/0.72) [0.13, 0.30] ×7.75 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.087±0.001 (0.10/0.08) [0.03, 0.29] ×0.79 | 0.123±0.006 (0.12/0.13) [0.04, 0.17] ×1.08 | 0.155±0.004 (0.09/0.75) [0.12, 0.29] ×8.62 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.026±0.000 (0.02/0.06) [0.01, 0.05] ×3.39 | 0.138±0.001 (0.10/0.24) [0.02, 0.22] ×2.53 | 0.052±0.002 (0.03/0.35) [0.03, 0.07] ×12.63 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.030±0.001 (0.03/0.03) [0.02, 0.07] ×1.20 | 0.178±0.003 (0.18/0.18) [0.05, 0.24] ×1.04 | 0.038±0.002 (0.02/0.40) [0.03, 0.06] ×20.33 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.135 (0.12/0.16) [0.02, 0.36] ×1.32 | 0.234 (0.16/0.41) [0.05, 0.32] ×2.48 | 0.743 (0.66/0.85) [0.41, 0.78] ×1.28 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.128 (0.25/0.09) [0.01, 0.40] ×0.34 | 0.215 (0.21/0.22) [0.05, 0.29] ×1.04 | 0.722 (0.62/0.86) [0.45, 0.75] ×1.39 |
| true | rule (upper bound) | argmax | 0.037 (0.02/0.08) [0.02, 0.07] ×3.16 | 0.148 (0.12/0.20) [0.05, 0.21] ×1.67 | 0.207 (0.13/0.55) [0.06, 0.23] ×4.31 |
| true | rule (upper bound) | calibrated | 0.040 (0.03/0.07) [0.02, 0.09] ×2.40 | 0.190 (0.25/0.15) [0.09, 0.22] ×0.61 | 0.209 (0.13/0.53) [0.06, 0.22] ×4.10 |
| nofill | trained:classifier_dw | argmax | 0.111 (0.07/0.34) [0.03, 0.21] ×5.20 | 0.103 (0.06/0.38) [0.02, 0.23] ×6.43 | 0.034 (0.02/0.37) [0.02, 0.25] ×20.63 |
| nofill | trained:classifier_dw | calibrated | 0.115 (0.07/0.33) [0.03, 0.23] ×4.76 | 0.063 (0.04/0.21) [0.01, 0.16] ×5.58 | 0.032 (0.02/0.37) [0.02, 0.25] ×21.98 |
| gaussian | trained:classifier_dw | argmax | 0.036 (0.02/0.16) [0.02, 0.10] ×7.71 | 0.117 (0.07/0.42) [0.02, 0.23] ×6.07 | 0.080 (0.04/0.47) [0.07, 0.11] ×10.67 |
| gaussian | trained:classifier_dw | calibrated | 0.042 (0.02/0.18) [0.01, 0.11] ×7.78 | 0.075 (0.05/0.18) [0.01, 0.17] ×3.80 | 0.048 (0.03/0.11) [0.00, 0.14] ×3.54 |
| gaussian | rule | argmax | 0.021 (0.01/0.06) [0.01, 0.05] ×4.28 | 0.062 (0.04/0.11) [0.01, 0.12] ×2.65 | 0.013 (0.01/0.12) [0.00, 0.02] ×16.77 |
| gaussian | rule | calibrated | 0.025 (0.02/0.04) [0.02, 0.06] ×2.21 | 0.060 (0.05/0.08) [0.02, 0.11] ×1.62 | 0.016 (0.01/0.15) [0.00, 0.02] ×18.67 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.040±0.004 (0.02/0.17) [0.02, 0.10] ×7.18 | 0.108±0.006 (0.06/0.39) [0.02, 0.24] ×6.30 | 0.079±0.008 (0.04/0.49) [0.07, 0.11] ×11.49 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.043±0.005 (0.02/0.18) [0.02, 0.11] ×7.28 | 0.077±0.005 (0.05/0.22) [0.01, 0.19] ×4.74 | 0.075±0.009 (0.04/0.51) [0.07, 0.10] ×12.63 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.025±0.002 (0.02/0.06) [0.01, 0.05] ×4.01 | 0.062±0.003 (0.04/0.11) [0.01, 0.12] ×2.59 | 0.032±0.007 (0.02/0.17) [0.02, 0.13] ×9.72 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.028±0.000 (0.02/0.04) [0.02, 0.06] ×1.87 | 0.067±0.003 (0.06/0.08) [0.02, 0.11] ×1.42 | 0.024±0.010 (0.01/0.21) [0.01, 0.12] ×16.99 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.152 (0.13/0.19) [0.05, 0.33] ×1.52 | 0.217 (0.15/0.38) [0.07, 0.28] ×2.54 | 0.571 (0.44/0.83) [0.41, 0.60] ×1.90 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.156 (0.30/0.11) [0.03, 0.41] ×0.36 | 0.195 (0.20/0.19) [0.06, 0.24] ×0.93 | 0.560 (0.42/0.84) [0.54, 0.63] ×2.00 |
| true | rule (upper bound) | argmax | 0.038 (0.02/0.09) [0.02, 0.07] ×3.86 | 0.137 (0.11/0.19) [0.04, 0.20] ×1.81 | 0.150 (0.09/0.48) [0.07, 0.16] ×5.40 |
| true | rule (upper bound) | calibrated | 0.045 (0.03/0.08) [0.03, 0.10] ×2.65 | 0.172 (0.22/0.14) [0.08, 0.20] ×0.63 | 0.156 (0.09/0.46) [0.07, 0.16] ×4.95 |
| nofill | trained:classifier_dw | argmax | 0.123 (0.08/0.32) [0.05, 0.19] ×4.13 | 0.136 (0.08/0.37) [0.03, 0.23] ×4.46 | 0.062 (0.03/0.50) [0.03, 0.39] ×15.11 |
| nofill | trained:classifier_dw | calibrated | 0.132 (0.08/0.30) [0.05, 0.22] ×3.53 | 0.095 (0.06/0.20) [0.02, 0.18] ×3.31 | 0.060 (0.03/0.51) [0.03, 0.47] ×16.01 |
| gaussian | trained:classifier_dw | argmax | 0.057 (0.03/0.19) [0.03, 0.12] ×5.79 | 0.146 (0.09/0.39) [0.04, 0.23] ×4.29 | 0.122 (0.07/0.57) [0.10, 0.25] ×8.33 |
| gaussian | trained:classifier_dw | calibrated | 0.062 (0.04/0.20) [0.03, 0.13] ×5.61 | 0.102 (0.07/0.16) [0.03, 0.17] ×2.24 | 0.141 (0.10/0.27) [0.10, 0.34] ×2.79 |
| gaussian | rule | argmax | 0.028 (0.02/0.08) [0.02, 0.06] ×4.60 | 0.093 (0.07/0.15) [0.02, 0.15] ×2.28 | 0.025 (0.01/0.18) [0.01, 0.07] ×13.89 |
| gaussian | rule | calibrated | 0.036 (0.03/0.06) [0.02, 0.09] ×2.15 | 0.099 (0.09/0.10) [0.03, 0.14] ×1.12 | 0.027 (0.01/0.24) [0.01, 0.16] ×16.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.061±0.003 (0.04/0.20) [0.04, 0.12] ×5.44 | 0.139±0.005 (0.09/0.37) [0.03, 0.23] ×4.40 | 0.119±0.007 (0.07/0.58) [0.10, 0.26] ×8.88 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.065±0.004 (0.04/0.20) [0.03, 0.13] ×5.29 | 0.104±0.006 (0.07/0.20) [0.03, 0.19] ×2.80 | 0.112±0.007 (0.06/0.60) [0.09, 0.29] ×9.67 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.030±0.001 (0.02/0.08) [0.02, 0.06] ×4.42 | 0.093±0.002 (0.07/0.15) [0.02, 0.15] ×2.25 | 0.044±0.006 (0.02/0.22) [0.04, 0.10] ×9.08 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.038±0.000 (0.03/0.05) [0.03, 0.09] ×1.85 | 0.106±0.001 (0.10/0.11) [0.04, 0.14] ×1.04 | 0.035±0.008 (0.02/0.28) [0.01, 0.18] ×15.25 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | urban_gain | +0.003 | [-0.002, +0.011] | 0.196 | 0.196 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | forest_loss | +0.000 | [-0.009, +0.004] | 0.912 | 0.984 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | water_change | +0.018 | [+0.009, +0.125] | 0.029 | 0.006 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | urban_gain | +0.003 | [-0.003, +0.009] | 0.352 | 0.243 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | forest_loss | +0.007 | [+0.002, +0.016] | 0.001 | 0.185 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | water_change | +0.008 | [+0.002, +0.121] | 0.029 | 0.050 | 75% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | urban_gain | +0.007 | [-0.001, +0.039] | 0.097 | 0.057 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | forest_loss | +0.013 | [-0.009, +0.027] | 0.286 | 0.203 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | water_change | -0.009 | [-0.032, +0.073] | 0.424 | 0.196 | 25% of 4 |
| calibrated vs argmax | gaussian | rule | whole | urban_gain | +0.007 | [-0.000, +0.041] | 0.068 | 0.037 | 67% of 6 |
| calibrated vs argmax | gaussian | rule | whole | forest_loss | +0.006 | [-0.018, +0.017] | 0.625 | 0.554 | 50% of 6 |
| calibrated vs argmax | gaussian | rule | whole | water_change | +0.003 | [-0.001, +0.092] | 0.216 | 0.180 | 50% of 4 |
| calibrated vs argmax | true | rule | whole | urban_gain | +0.007 | [-0.001, +0.041] | 0.094 | 0.041 | 50% of 6 |
| calibrated vs argmax | true | rule | whole | forest_loss | +0.035 | [-0.002, +0.063] | 0.072 | 0.043 | 67% of 6 |
| calibrated vs argmax | true | rule | whole | water_change | +0.006 | [-0.001, +0.031] | 0.137 | 0.627 | 50% of 4 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.074 | [+0.014, +0.131] | 0.001 | 0.001 | 83% of 6 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | -0.015 | [-0.048, +0.011] | 0.426 | 0.377 | 50% of 6 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | water_change | -0.046 | [-0.084, +0.149] | 0.172 | 0.002 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.004 | [+0.001, +0.007] | 0.001 | 0.004 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | -0.010 | [-0.027, +0.013] | 0.402 | 0.166 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | water_change | -0.001 | [-0.015, +0.008] | 0.404 | 0.719 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | urban_gain | +0.070 | [+0.012, +0.129] | 0.001 | 0.001 | 83% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | forest_loss | -0.005 | [-0.046, +0.016] | 0.918 | 0.786 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | water_change | -0.044 | [-0.089, +0.164] | 0.172 | 0.001 | 50% of 4 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | urban_gain | +0.074 | [+0.010, +0.132] | 0.001 | 0.001 | 83% of 6 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | forest_loss | -0.012 | [-0.043, +0.012] | 0.349 | 0.304 | 60% of 5 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | water_change | -0.016 | [-0.126, +0.250] | 0.478 | 0.181 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | urban_gain | +0.002 | [-0.008, +0.006] | 0.580 | 0.347 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | forest_loss | +0.002 | [-0.018, +0.028] | 0.964 | 0.836 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | water_change | +0.027 | [-0.046, +0.087] | 0.255 | 0.114 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | urban_gain | +0.072 | [+0.009, +0.139] | 0.001 | 0.001 | 83% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | forest_loss | -0.013 | [-0.056, +0.003] | 0.280 | 0.303 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | water_change | -0.042 | [-0.080, +0.163] | 0.172 | 0.001 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | urban_gain | +0.003 | [-0.003, +0.015] | 0.560 | 0.553 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | forest_loss | -0.035 | [-0.050, -0.001] | 0.023 | 0.002 | 17% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | water_change | -0.006 | [-0.012, +0.038] | 0.447 | 0.037 | 40% of 5 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | urban_gain | +0.005 | [-0.003, +0.023] | 0.531 | 0.509 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | forest_loss | -0.045 | [-0.062, -0.002] | 0.020 | 0.005 | 17% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | water_change | +0.019 | [-0.001, +0.117] | 0.078 | 0.466 | 75% of 4 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | urban_gain | +0.009 | [-0.010, +0.028] | 0.597 | 0.469 | 33% of 6 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | forest_loss | -0.041 | [-0.054, -0.005] | 0.001 | 0.001 | 0% of 6 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | water_change | -0.003 | [-0.003, +0.082] | 0.182 | 0.005 | 40% of 5 |
| calibrated vs argmax | true | trained:classifier_dw | whole | urban_gain | +0.004 | [-0.017, +0.115] | 0.757 | 0.780 | 50% of 6 |
| calibrated vs argmax | true | trained:classifier_dw | whole | forest_loss | -0.022 | [-0.053, +0.045] | 0.389 | 0.381 | 33% of 6 |
| calibrated vs argmax | true | trained:classifier_dw | whole | water_change | -0.011 | [-0.045, +0.127] | 0.883 | 0.677 | 60% of 5 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.309 (0.21/0.58) [0.13, 0.43] ×2.78 | 0.305 (0.22/0.50) [0.07, 0.39] ×2.26 | 0.793 (0.70/0.91) [0.25, 0.83] ×1.30 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.363 (0.37/0.36) [0.12, 0.47] ×0.97 | 0.295 (0.31/0.28) [0.15, 0.32] ×0.91 | 0.782 (0.68/0.92) [0.33, 0.80] ×1.35 |
| true | rule (upper bound) | argmax | 0.063 (0.04/0.24) [0.03, 0.11] ×6.74 | 0.091 (0.08/0.11) [0.05, 0.12] ×1.47 | 0.350 (0.25/0.56) [0.01, 0.40] ×2.22 |
| true | rule (upper bound) | calibrated | 0.067 (0.04/0.22) [0.04, 0.14] ×5.45 | 0.108 (0.16/0.08) [0.10, 0.14] ×0.52 | 0.385 (0.30/0.55) [0.00, 0.43] ×1.87 |
| nofill | trained:classifier_dw | argmax | 0.128 (0.07/0.51) [0.06, 0.25] ×6.98 | 0.180 (0.11/0.45) [0.04, 0.32] ×3.99 | 0.107 (0.06/0.57) [0.01, 0.65] ×9.75 |
| nofill | trained:classifier_dw | calibrated | 0.126 (0.07/0.44) [0.05, 0.26] ×5.99 | 0.144 (0.10/0.29) [0.04, 0.26] ×3.08 | 0.104 (0.06/0.58) [0.01, 0.73] ×10.10 |
| gaussian | trained:classifier_dw | argmax | 0.079 (0.04/0.44) [0.05, 0.20] ×10.14 | 0.194 (0.12/0.47) [0.04, 0.32] ×3.87 | 0.196 (0.12/0.59) [0.05, 0.65] ×5.06 |
| gaussian | trained:classifier_dw | calibrated | 0.077 (0.04/0.43) [0.05, 0.22] ×10.06 | 0.157 (0.12/0.24) [0.04, 0.25] ×2.09 | 0.270 (0.22/0.34) [0.06, 0.69] ×1.52 |
| gaussian | rule | argmax | 0.046 (0.03/0.21) [0.02, 0.09] ×8.02 | 0.059 (0.05/0.08) [0.02, 0.09] ×1.82 | 0.059 (0.03/0.27) [0.00, 0.16] ×8.02 |
| gaussian | rule | calibrated | 0.057 (0.04/0.15) [0.04, 0.13] ×4.36 | 0.063 (0.07/0.06) [0.04, 0.08] ×0.85 | 0.071 (0.04/0.35) [0.00, 0.36] ×8.90 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.086±0.001 (0.05/0.44) [0.05, 0.20] ×9.40 | 0.191±0.005 (0.12/0.46) [0.04, 0.32] ×3.85 | 0.181±0.018 (0.11/0.60) [0.06, 0.65] ×5.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.084±0.000 (0.05/0.44) [0.05, 0.21] ×9.42 | 0.160±0.006 (0.11/0.29) [0.05, 0.27] ×2.57 | 0.178±0.013 (0.10/0.62) [0.06, 0.73] ×5.98 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.054±0.002 (0.03/0.23) [0.03, 0.10] ×7.63 | 0.065±0.001 (0.05/0.09) [0.02, 0.10] ×1.76 | 0.099±0.017 (0.06/0.32) [0.00, 0.16] ×5.47 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.063±0.000 (0.04/0.15) [0.04, 0.13] ×3.79 | 0.073±0.001 (0.08/0.07) [0.05, 0.09] ×0.82 | 0.085±0.019 (0.05/0.40) [0.00, 0.36] ×8.50 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.095 (0.09/0.11) [0.03, 0.25] ×1.25 | 0.173 (0.12/0.32) [0.05, 0.22] ×2.70 | 0.392 (0.27/0.72) [0.28, 0.63] ×2.67 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.084 (0.23/0.05) [0.02, 0.35] ×0.23 | 0.138 (0.14/0.13) [0.04, 0.19] ×0.94 | 0.386 (0.26/0.74) [0.32, 0.68] ×2.84 |
| true | rule (upper bound) | argmax | 0.028 (0.02/0.06) [0.02, 0.05] ×3.23 | 0.159 (0.12/0.24) [0.03, 0.24] ×2.01 | 0.071 (0.04/0.37) [0.03, 0.11] ×9.47 |
| true | rule (upper bound) | calibrated | 0.035 (0.03/0.05) [0.02, 0.07] ×2.04 | 0.205 (0.25/0.17) [0.07, 0.26] ×0.69 | 0.071 (0.04/0.35) [0.03, 0.15] ×8.89 |
| nofill | trained:classifier_dw | argmax | 0.121 (0.08/0.27) [0.04, 0.19] ×3.51 | 0.114 (0.07/0.33) [0.03, 0.18] ×4.73 | 0.036 (0.02/0.41) [0.02, 0.23] ×21.98 |
| nofill | trained:classifier_dw | calibrated | 0.134 (0.09/0.27) [0.04, 0.21] ×2.99 | 0.068 (0.04/0.15) [0.02, 0.13] ×3.44 | 0.034 (0.02/0.41) [0.02, 0.28] ×23.59 |
| gaussian | trained:classifier_dw | argmax | 0.048 (0.03/0.14) [0.02, 0.09] ×4.84 | 0.122 (0.07/0.34) [0.03, 0.18] ×4.53 | 0.079 (0.04/0.54) [0.05, 0.20] ×12.53 |
| gaussian | trained:classifier_dw | calibrated | 0.055 (0.03/0.16) [0.02, 0.11] ×4.65 | 0.072 (0.05/0.12) [0.02, 0.12] ×2.33 | 0.063 (0.04/0.17) [0.02, 0.31] ×4.42 |
| gaussian | rule | argmax | 0.021 (0.01/0.05) [0.01, 0.05] ×3.85 | 0.108 (0.08/0.19) [0.02, 0.19] ×2.55 | 0.007 (0.00/0.08) [0.00, 0.01] ×21.40 |
| gaussian | rule | calibrated | 0.026 (0.02/0.04) [0.01, 0.05] ×1.67 | 0.115 (0.10/0.13) [0.02, 0.18] ×1.27 | 0.007 (0.00/0.10) [0.00, 0.01] ×26.41 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.052±0.004 (0.03/0.14) [0.03, 0.09] ×4.58 | 0.113±0.005 (0.07/0.32) [0.03, 0.18] ×4.72 | 0.081±0.009 (0.04/0.57) [0.06, 0.21] ×13.02 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.057±0.006 (0.03/0.15) [0.03, 0.10] ×4.39 | 0.074±0.005 (0.05/0.15) [0.02, 0.14] ×2.93 | 0.075±0.009 (0.04/0.58) [0.05, 0.19] ×14.40 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.021±0.001 (0.01/0.05) [0.01, 0.04] ×3.72 | 0.106±0.002 (0.07/0.19) [0.02, 0.18] ×2.54 | 0.013±0.002 (0.01/0.09) [0.00, 0.07] ×13.71 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.027±0.000 (0.02/0.03) [0.01, 0.06] ×1.43 | 0.122±0.002 (0.11/0.13) [0.03, 0.18] ×1.16 | 0.009±0.002 (0.00/0.12) [0.00, 0.07] ×23.89 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.166 (0.13/0.23) [0.03, 0.39] ×1.82 | 0.224 (0.16/0.38) [0.07, 0.29] ×2.38 | 0.669 (0.57/0.82) [0.45, 0.69] ×1.44 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.195 (0.32/0.14) [0.02, 0.47] ×0.43 | 0.208 (0.22/0.20) [0.06, 0.26] ×0.89 | 0.637 (0.52/0.83) [0.49, 0.68] ×1.61 |
| true | rule (upper bound) | argmax | 0.042 (0.03/0.12) [0.02, 0.09] ×4.69 | 0.138 (0.11/0.18) [0.05, 0.19] ×1.65 | 0.145 (0.09/0.49) [0.03, 0.16] ×5.77 |
| true | rule (upper bound) | calibrated | 0.043 (0.03/0.10) [0.02, 0.12] ×3.44 | 0.164 (0.23/0.13) [0.09, 0.19] ×0.58 | 0.148 (0.09/0.48) [0.01, 0.15] ×5.43 |
| nofill | trained:classifier_dw | argmax | 0.036 (0.02/0.07) [0.01, 0.09] ×2.96 | 0.159 (0.10/0.35) [0.02, 0.27] ×3.46 | 0.036 (0.02/0.65) [0.01, 0.34] ×35.34 |
| nofill | trained:classifier_dw | calibrated | 0.034 (0.03/0.05) [0.00, 0.10] ×1.90 | 0.095 (0.06/0.21) [0.02, 0.23] ×3.42 | 0.035 (0.02/0.67) [0.01, 0.36] ×37.07 |
| gaussian | trained:classifier_dw | argmax | 0.007 (0.01/0.01) [0.00, 0.03] ×1.23 | 0.165 (0.11/0.34) [0.04, 0.24] ×3.10 | 0.035 (0.02/0.46) [0.02, 0.06] ×24.81 |
| gaussian | trained:classifier_dw | calibrated | 0.005 (0.01/0.01) [0.00, 0.03] ×0.97 | 0.075 (0.06/0.09) [0.02, 0.11] ×1.41 | 0.051 (0.03/0.23) [0.02, 0.10] ×8.00 |
| gaussian | rule | argmax | 0.027 (0.02/0.10) [0.01, 0.05] ×6.32 | 0.086 (0.05/0.20) [0.01, 0.15] ×3.63 | 0.029 (0.02/0.41) [0.00, 0.05] ×27.12 |
| gaussian | rule | calibrated | 0.035 (0.02/0.07) [0.02, 0.08] ×3.06 | 0.097 (0.07/0.15) [0.02, 0.15] ×2.18 | 0.029 (0.02/0.46) [0.00, 0.08] ×30.30 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.009±0.000 (0.01/0.01) [0.00, 0.04] ×1.32 | 0.189±0.018 (0.15/0.27) [0.06, 0.25] ×1.86 | 0.042±0.007 (0.02/0.46) [0.03, 0.11] ×20.95 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.008±0.000 (0.01/0.01) [0.00, 0.04] ×1.15 | 0.104±0.013 (0.12/0.09) [0.04, 0.13] ×0.73 | 0.043±0.006 (0.02/0.51) [0.03, 0.11] ×22.80 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.026±0.000 (0.02/0.08) [0.01, 0.04] ×5.06 | 0.099±0.001 (0.07/0.19) [0.02, 0.16] ×2.90 | 0.047±0.001 (0.03/0.42) [0.02, 0.05] ×16.56 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.033±0.000 (0.03/0.05) [0.02, 0.07] ×1.83 | 0.113±0.002 (0.10/0.13) [0.03, 0.16] ×1.38 | 0.033±0.002 (0.02/0.46) [0.01, 0.07] ×26.85 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.152 (0.13/0.19) [0.05, 0.33] ×1.52 | 0.217 (0.15/0.38) [0.07, 0.28] ×2.54 | 0.571 (0.44/0.83) [0.41, 0.60] ×1.90 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.156 (0.30/0.11) [0.03, 0.41] ×0.36 | 0.195 (0.20/0.19) [0.06, 0.24] ×0.93 | 0.560 (0.42/0.84) [0.54, 0.63] ×2.00 |
| true | rule (upper bound) | argmax | 0.038 (0.02/0.09) [0.02, 0.07] ×3.86 | 0.137 (0.11/0.19) [0.04, 0.20] ×1.81 | 0.150 (0.09/0.48) [0.07, 0.16] ×5.40 |
| true | rule (upper bound) | calibrated | 0.045 (0.03/0.08) [0.03, 0.10] ×2.65 | 0.172 (0.22/0.14) [0.08, 0.20] ×0.63 | 0.156 (0.09/0.46) [0.07, 0.16] ×4.95 |
| nofill | trained:classifier_dw | argmax | 0.062 (0.05/0.10) [0.02, 0.14] ×2.20 | 0.175 (0.11/0.37) [0.04, 0.26] ×3.19 | 0.065 (0.03/0.73) [0.02, 0.40] ×21.62 |
| nofill | trained:classifier_dw | calibrated | 0.065 (0.06/0.08) [0.03, 0.16] ×1.37 | 0.116 (0.08/0.21) [0.03, 0.22] ×2.65 | 0.063 (0.03/0.75) [0.02, 0.49] ×22.60 |
| gaussian | trained:classifier_dw | argmax | 0.057 (0.05/0.06) [0.03, 0.18] ×1.15 | 0.178 (0.12/0.35) [0.06, 0.24] ×2.98 | 0.075 (0.04/0.62) [0.03, 0.17] ×15.51 |
| gaussian | trained:classifier_dw | calibrated | 0.061 (0.07/0.06) [0.03, 0.19] ×0.86 | 0.101 (0.09/0.11) [0.04, 0.14] ×1.22 | 0.138 (0.08/0.42) [0.03, 0.29] ×5.11 |
| gaussian | rule | argmax | 0.029 (0.02/0.08) [0.02, 0.04] ×4.78 | 0.100 (0.07/0.20) [0.02, 0.17] ×3.07 | 0.046 (0.02/0.43) [0.01, 0.08] ×17.80 |
| gaussian | rule | calibrated | 0.039 (0.03/0.06) [0.03, 0.07] ×2.17 | 0.117 (0.09/0.16) [0.02, 0.17] ×1.66 | 0.046 (0.02/0.50) [0.01, 0.19] ×20.82 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.058±0.001 (0.05/0.06) [0.02, 0.19] ×1.19 | 0.197±0.010 (0.14/0.31) [0.07, 0.25] ×2.17 | 0.087±0.007 (0.05/0.62) [0.07, 0.23] ×13.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.060±0.000 (0.06/0.06) [0.03, 0.20] ×0.96 | 0.132±0.010 (0.14/0.12) [0.05, 0.16] ×0.85 | 0.085±0.006 (0.05/0.65) [0.07, 0.24] ×14.34 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.028±0.000 (0.02/0.07) [0.02, 0.04] ×4.06 | 0.110±0.000 (0.08/0.20) [0.02, 0.17] ×2.61 | 0.069±0.001 (0.04/0.43) [0.03, 0.08] ×11.66 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.038±0.001 (0.03/0.05) [0.03, 0.07] ×1.42 | 0.135±0.001 (0.13/0.14) [0.03, 0.18] ×1.15 | 0.051±0.002 (0.03/0.50) [0.01, 0.19] ×18.67 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | urban_gain | -0.002 | [-0.012, +0.007] | 0.685 | 0.719 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | forest_loss | +0.013 | [+0.003, +0.019] | 0.001 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | water_change | +0.018 | [-0.001, +0.024] | 0.172 | 0.005 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | urban_gain | -0.002 | [-0.010, +0.016] | 0.815 | 0.790 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | forest_loss | +0.017 | [+0.000, +0.029] | 0.034 | 0.122 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | water_change | +0.004 | [-0.009, +0.004] | 0.172 | 0.037 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | urban_gain | +0.010 | [+0.003, +0.045] | 0.002 | 0.031 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | forest_loss | +0.024 | [-0.002, +0.044] | 0.097 | 0.143 | 17% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | water_change | -0.018 | [-0.027, +0.104] | 0.288 | 0.120 | 25% of 4 |
| calibrated vs argmax | gaussian | rule | whole | urban_gain | +0.010 | [+0.001, +0.038] | 0.027 | 0.005 | 67% of 6 |
| calibrated vs argmax | gaussian | rule | whole | forest_loss | +0.017 | [-0.006, +0.031] | 0.216 | 0.099 | 33% of 6 |
| calibrated vs argmax | gaussian | rule | whole | water_change | +0.000 | [-0.004, +0.108] | 0.865 | 0.890 | 50% of 4 |
| calibrated vs argmax | true | rule | whole | urban_gain | +0.007 | [-0.001, +0.041] | 0.094 | 0.041 | 50% of 6 |
| calibrated vs argmax | true | rule | whole | forest_loss | +0.035 | [-0.002, +0.063] | 0.072 | 0.043 | 67% of 6 |
| calibrated vs argmax | true | rule | whole | water_change | +0.006 | [-0.001, +0.031] | 0.137 | 0.627 | 50% of 4 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.029 | [+0.004, +0.068] | 0.013 | 0.001 | 60% of 5 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | -0.006 | [-0.051, +0.060] | 0.731 | 0.825 | 33% of 6 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | water_change | +0.000 | [-0.013, +0.279] | 0.895 | 0.984 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.002 | [-0.001, +0.016] | 0.216 | 0.201 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | +0.025 | [-0.003, +0.051] | 0.112 | 0.045 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | water_change | +0.007 | [-0.006, +0.085] | 0.535 | 0.355 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | urban_gain | +0.027 | [+0.001, +0.059] | 0.015 | 0.002 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | forest_loss | -0.031 | [-0.077, +0.035] | 0.512 | 0.261 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | water_change | -0.006 | [-0.097, +0.245] | 0.874 | 0.529 | 60% of 5 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | urban_gain | +0.029 | [+0.003, +0.077] | 0.032 | 0.001 | 60% of 5 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | forest_loss | +0.020 | [-0.016, +0.124] | 0.659 | 0.376 | 60% of 5 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | water_change | -0.015 | [-0.057, +0.267] | 0.279 | 0.346 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | urban_gain | +0.003 | [+0.000, +0.018] | 0.019 | 0.021 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | forest_loss | +0.029 | [+0.010, +0.042] | 0.001 | 0.002 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | water_change | -0.008 | [-0.022, +0.072] | 0.774 | 0.686 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | urban_gain | +0.026 | [+0.002, +0.069] | 0.037 | 0.003 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | forest_loss | -0.009 | [-0.044, +0.099] | 0.767 | 0.760 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | water_change | -0.007 | [-0.092, +0.261] | 0.874 | 0.469 | 60% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | urban_gain | +0.002 | [+0.001, +0.018] | 0.016 | 0.198 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | forest_loss | -0.065 | [-0.089, +0.003] | 0.087 | 0.011 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | water_change | -0.002 | [-0.004, +0.020] | 0.473 | 0.108 | 40% of 5 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | urban_gain | +0.003 | [+0.001, +0.024] | 0.012 | 0.199 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | forest_loss | -0.077 | [-0.109, -0.003] | 0.027 | 0.001 | 17% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | water_change | +0.063 | [+0.006, +0.164] | 0.032 | 0.010 | 75% of 4 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | urban_gain | +0.003 | [-0.000, +0.024] | 0.125 | 0.432 | 50% of 6 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | forest_loss | -0.059 | [-0.073, -0.006] | 0.027 | 0.001 | 17% of 6 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | water_change | -0.001 | [-0.002, +0.088] | 0.198 | 0.036 | 40% of 5 |
| calibrated vs argmax | true | trained:classifier_dw | whole | urban_gain | +0.004 | [-0.017, +0.115] | 0.757 | 0.780 | 50% of 6 |
| calibrated vs argmax | true | trained:classifier_dw | whole | forest_loss | -0.022 | [-0.053, +0.045] | 0.389 | 0.381 | 33% of 6 |
| calibrated vs argmax | true | trained:classifier_dw | whole | water_change | -0.011 | [-0.045, +0.127] | 0.883 | 0.677 | 60% of 5 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.309 (0.21/0.58) [0.13, 0.43] ×2.78 | 0.305 (0.22/0.50) [0.07, 0.39] ×2.26 | 0.793 (0.70/0.91) [0.25, 0.83] ×1.30 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.363 (0.37/0.36) [0.12, 0.47] ×0.97 | 0.295 (0.31/0.28) [0.15, 0.32] ×0.91 | 0.782 (0.68/0.92) [0.33, 0.80] ×1.35 |
| true | rule (upper bound) | argmax | 0.063 (0.04/0.24) [0.03, 0.11] ×6.74 | 0.091 (0.08/0.11) [0.05, 0.12] ×1.47 | 0.350 (0.25/0.56) [0.01, 0.40] ×2.22 |
| true | rule (upper bound) | calibrated | 0.067 (0.04/0.22) [0.04, 0.14] ×5.45 | 0.108 (0.16/0.08) [0.10, 0.14] ×0.52 | 0.385 (0.30/0.55) [0.00, 0.43] ×1.87 |
| nofill | trained:classifier_dw | argmax | 0.120 (0.08/0.27) [0.05, 0.22] ×3.58 | 0.256 (0.17/0.52) [0.04, 0.37] ×3.06 | 0.123 (0.07/0.77) [0.00, 0.64] ×11.49 |
| nofill | trained:classifier_dw | calibrated | 0.131 (0.09/0.22) [0.05, 0.24] ×2.40 | 0.194 (0.13/0.35) [0.03, 0.33] ×2.62 | 0.122 (0.07/0.79) [0.00, 0.71] ×11.90 |
| gaussian | trained:classifier_dw | argmax | 0.116 (0.09/0.16) [0.05, 0.21] ×1.77 | 0.259 (0.17/0.50) [0.03, 0.37] ×2.84 | 0.118 (0.07/0.62) [0.01, 0.27] ×9.45 |
| gaussian | trained:classifier_dw | calibrated | 0.127 (0.11/0.15) [0.06, 0.22] ×1.39 | 0.175 (0.17/0.19) [0.03, 0.23] ×1.12 | 0.210 (0.14/0.45) [0.02, 0.44] ×3.24 |
| gaussian | rule | argmax | 0.049 (0.03/0.22) [0.02, 0.08] ×8.20 | 0.067 (0.05/0.11) [0.02, 0.10] ×2.31 | 0.097 (0.05/0.52) [0.00, 0.16] ×9.68 |
| gaussian | rule | calibrated | 0.069 (0.04/0.18) [0.04, 0.10] ×4.18 | 0.076 (0.07/0.09) [0.04, 0.09] ×1.29 | 0.101 (0.05/0.61) [0.00, 0.36] ×11.11 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.124±0.003 (0.10/0.16) [0.06, 0.21] ×1.65 | 0.288±0.019 (0.21/0.44) [0.03, 0.37] ×2.05 | 0.141±0.002 (0.08/0.60) [0.01, 0.36] ×7.57 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.131±0.001 (0.11/0.16) [0.07, 0.23] ×1.44 | 0.223±0.012 (0.25/0.20) [0.05, 0.25] ×0.83 | 0.141±0.002 (0.08/0.64) [0.01, 0.37] ×8.05 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.043±0.000 (0.02/0.17) [0.03, 0.06] ×6.83 | 0.072±0.001 (0.05/0.11) [0.03, 0.10] ×2.02 | 0.112±0.001 (0.06/0.52) [0.00, 0.16] ×8.24 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.064±0.001 (0.04/0.12) [0.05, 0.11] ×2.68 | 0.084±0.002 (0.09/0.08) [0.05, 0.09] ×0.96 | 0.109±0.002 (0.06/0.60) [0.00, 0.36] ×10.06 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.095 (0.09/0.11) [0.03, 0.25] ×1.25 | 0.173 (0.12/0.32) [0.05, 0.22] ×2.70 | 0.392 (0.27/0.72) [0.28, 0.63] ×2.67 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.084 (0.23/0.05) [0.02, 0.35] ×0.23 | 0.138 (0.14/0.13) [0.04, 0.19] ×0.94 | 0.386 (0.26/0.74) [0.32, 0.68] ×2.84 |
| true | rule (upper bound) | argmax | 0.028 (0.02/0.06) [0.02, 0.05] ×3.23 | 0.159 (0.12/0.24) [0.03, 0.24] ×2.01 | 0.071 (0.04/0.37) [0.03, 0.11] ×9.47 |
| true | rule (upper bound) | calibrated | 0.035 (0.03/0.05) [0.02, 0.07] ×2.04 | 0.205 (0.25/0.17) [0.07, 0.26] ×0.69 | 0.071 (0.04/0.35) [0.03, 0.15] ×8.89 |
| nofill | trained:classifier_dw | argmax | 0.042 (0.03/0.06) [0.02, 0.10] ×1.90 | 0.130 (0.08/0.28) [0.03, 0.19] ×3.26 | 0.038 (0.02/0.68) [0.02, 0.25] ×34.59 |
| nofill | trained:classifier_dw | calibrated | 0.042 (0.04/0.05) [0.02, 0.12] ×1.14 | 0.072 (0.05/0.13) [0.02, 0.14] ×2.66 | 0.037 (0.02/0.69) [0.02, 0.33] ×36.31 |
| gaussian | trained:classifier_dw | argmax | 0.040 (0.04/0.04) [0.02, 0.15] ×1.02 | 0.135 (0.09/0.27) [0.05, 0.17] ×3.06 | 0.051 (0.03/0.62) [0.03, 0.10] ×23.27 |
| gaussian | trained:classifier_dw | calibrated | 0.041 (0.05/0.04) [0.02, 0.17] ×0.74 | 0.062 (0.06/0.07) [0.03, 0.08] ×1.27 | 0.092 (0.05/0.39) [0.03, 0.17] ×7.50 |
| gaussian | rule | argmax | 0.020 (0.01/0.05) [0.01, 0.03] ×4.04 | 0.114 (0.07/0.26) [0.01, 0.20] ×3.52 | 0.022 (0.01/0.32) [0.01, 0.04] ×28.21 |
| gaussian | rule | calibrated | 0.026 (0.02/0.04) [0.01, 0.03] ×1.73 | 0.136 (0.10/0.20) [0.02, 0.21] ×1.87 | 0.021 (0.01/0.37) [0.01, 0.08] ×33.27 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.039±0.001 (0.04/0.04) [0.02, 0.16] ×1.09 | 0.147±0.006 (0.11/0.24) [0.06, 0.20] ×2.23 | 0.060±0.010 (0.03/0.65) [0.04, 0.17] ×20.54 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.040±0.000 (0.04/0.04) [0.02, 0.18] ×0.85 | 0.081±0.009 (0.09/0.08) [0.04, 0.10] ×0.86 | 0.058±0.008 (0.03/0.67) [0.04, 0.18] ×22.39 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.022±0.000 (0.01/0.05) [0.01, 0.03] ×3.46 | 0.127±0.000 (0.09/0.25) [0.02, 0.21] ×2.95 | 0.039±0.001 (0.02/0.33) [0.03, 0.04] ×16.04 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.028±0.000 (0.03/0.03) [0.02, 0.04] ×1.14 | 0.160±0.001 (0.14/0.18) [0.03, 0.23] ×1.26 | 0.024±0.002 (0.01/0.37) [0.01, 0.07] ×29.68 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.158 (0.13/0.21) [0.04, 0.36] ×1.65 | 0.221 (0.16/0.38) [0.08, 0.28] ×2.41 | 0.690 (0.58/0.84) [0.57, 0.70] ×1.44 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.172 (0.31/0.12) [0.03, 0.44] ×0.39 | 0.209 (0.22/0.20) [0.07, 0.25] ×0.90 | 0.655 (0.53/0.86) [0.59, 0.70] ×1.62 |
| true | rule (upper bound) | argmax | 0.040 (0.02/0.10) [0.02, 0.08] ×4.18 | 0.145 (0.12/0.19) [0.04, 0.20] ×1.67 | 0.158 (0.09/0.48) [0.08, 0.17] ×5.15 |
| true | rule (upper bound) | calibrated | 0.045 (0.03/0.09) [0.03, 0.11] ×3.03 | 0.178 (0.24/0.14) [0.10, 0.20] ×0.57 | 0.163 (0.10/0.47) [0.09, 0.17] ×4.75 |
| nofill | trained:classifier_dw | argmax | 0.064 (0.04/0.26) [0.02, 0.15] ×7.00 | 0.084 (0.05/0.33) [0.02, 0.19] ×6.78 | 0.040 (0.02/0.48) [0.01, 0.49] ×22.94 |
| nofill | trained:classifier_dw | calibrated | 0.064 (0.04/0.19) [0.02, 0.14] ×5.06 | 0.054 (0.03/0.16) [0.01, 0.12] ×4.99 | 0.040 (0.02/0.49) [0.01, 0.50] ×23.69 |
| gaussian | trained:classifier_dw | argmax | 0.025 (0.01/0.10) [0.01, 0.06] ×7.33 | 0.106 (0.06/0.43) [0.02, 0.19] ×7.16 | 0.046 (0.02/0.55) [0.02, 0.13] ×22.71 |
| gaussian | trained:classifier_dw | calibrated | 0.030 (0.02/0.12) [0.01, 0.08] ×6.73 | 0.048 (0.03/0.13) [0.02, 0.09] ×4.51 | 0.058 (0.03/0.24) [0.01, 0.17] ×7.32 |
| gaussian | rule | argmax | 0.021 (0.01/0.08) [0.01, 0.04] ×6.04 | 0.037 (0.03/0.06) [0.02, 0.06] ×2.19 | 0.031 (0.02/0.27) [0.00, 0.06] ×16.52 |
| gaussian | rule | calibrated | 0.028 (0.02/0.06) [0.02, 0.05] ×3.07 | 0.032 (0.03/0.04) [0.02, 0.05] ×1.33 | 0.033 (0.02/0.32) [0.00, 0.13] ×18.55 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.025±0.003 (0.01/0.09) [0.01, 0.05] ×6.49 | 0.113±0.011 (0.07/0.40) [0.03, 0.21] ×6.04 | 0.057±0.003 (0.03/0.51) [0.04, 0.20] ×17.04 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.029±0.003 (0.02/0.10) [0.01, 0.06] ×5.99 | 0.089±0.006 (0.06/0.23) [0.03, 0.17] ×4.05 | 0.058±0.002 (0.03/0.55) [0.04, 0.19] ×18.11 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.022±0.000 (0.01/0.07) [0.01, 0.04] ×4.87 | 0.052±0.003 (0.04/0.09) [0.02, 0.08] ×2.37 | 0.059±0.002 (0.03/0.32) [0.02, 0.36] ×9.71 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.029±0.001 (0.02/0.05) [0.02, 0.05] ×2.08 | 0.047±0.004 (0.05/0.05) [0.03, 0.07] ×0.98 | 0.038±0.005 (0.02/0.36) [0.00, 0.36] ×18.22 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.152 (0.13/0.19) [0.05, 0.33] ×1.52 | 0.217 (0.15/0.38) [0.07, 0.28] ×2.54 | 0.571 (0.44/0.83) [0.41, 0.60] ×1.90 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.156 (0.30/0.11) [0.03, 0.41] ×0.36 | 0.195 (0.20/0.19) [0.06, 0.24] ×0.93 | 0.560 (0.42/0.84) [0.54, 0.63] ×2.00 |
| true | rule (upper bound) | argmax | 0.038 (0.02/0.09) [0.02, 0.07] ×3.86 | 0.137 (0.11/0.19) [0.04, 0.20] ×1.81 | 0.150 (0.09/0.48) [0.07, 0.16] ×5.40 |
| true | rule (upper bound) | calibrated | 0.045 (0.03/0.08) [0.03, 0.10] ×2.65 | 0.172 (0.22/0.14) [0.08, 0.20] ×0.63 | 0.156 (0.09/0.46) [0.07, 0.16] ×4.95 |
| nofill | trained:classifier_dw | argmax | 0.069 (0.04/0.23) [0.02, 0.13] ×5.61 | 0.097 (0.06/0.34) [0.02, 0.20] ×6.06 | 0.048 (0.03/0.52) [0.01, 0.36] ×20.45 |
| nofill | trained:classifier_dw | calibrated | 0.070 (0.04/0.18) [0.03, 0.13] ×4.00 | 0.063 (0.04/0.17) [0.02, 0.14] ×4.30 | 0.048 (0.03/0.53) [0.01, 0.43] ×21.02 |
| gaussian | trained:classifier_dw | argmax | 0.033 (0.02/0.11) [0.02, 0.06] ×5.89 | 0.116 (0.07/0.43) [0.03, 0.20] ×6.39 | 0.054 (0.03/0.57) [0.02, 0.13] ×20.27 |
| gaussian | trained:classifier_dw | calibrated | 0.038 (0.02/0.12) [0.02, 0.08] ×5.34 | 0.056 (0.04/0.14) [0.03, 0.10] ×3.85 | 0.076 (0.04/0.28) [0.02, 0.19] ×6.53 |
| gaussian | rule | argmax | 0.022 (0.01/0.07) [0.01, 0.04] ×5.28 | 0.052 (0.04/0.08) [0.02, 0.09] ×2.23 | 0.036 (0.02/0.29) [0.00, 0.07] ×15.19 |
| gaussian | rule | calibrated | 0.031 (0.02/0.05) [0.02, 0.05] ×2.56 | 0.051 (0.05/0.06) [0.02, 0.08] ×1.24 | 0.037 (0.02/0.34) [0.00, 0.09] ×17.43 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.034±0.002 (0.02/0.11) [0.02, 0.05] ×5.23 | 0.124±0.010 (0.07/0.40) [0.03, 0.22] ×5.48 | 0.066±0.002 (0.04/0.54) [0.05, 0.20] ×15.38 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.039±0.003 (0.02/0.11) [0.02, 0.06] ×4.77 | 0.095±0.006 (0.06/0.22) [0.04, 0.17] ×3.51 | 0.067±0.002 (0.04/0.58) [0.05, 0.20] ×16.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.023±0.000 (0.01/0.06) [0.02, 0.03] ×4.38 | 0.064±0.002 (0.05/0.11) [0.02, 0.09] ×2.37 | 0.065±0.002 (0.04/0.33) [0.02, 0.25] ×9.33 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.032±0.001 (0.03/0.04) [0.03, 0.06] ×1.78 | 0.066±0.003 (0.07/0.07) [0.03, 0.09] ×0.97 | 0.042±0.005 (0.02/0.38) [0.01, 0.25] ×17.07 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | urban_gain | +0.001 | [-0.005, +0.010] | 0.810 | 0.739 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | forest_loss | +0.015 | [+0.003, +0.020] | 0.007 | 0.004 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | argmax | hidden | water_change | +0.028 | [-0.001, +0.343] | 0.160 | 0.005 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | urban_gain | +0.001 | [-0.003, +0.016] | 0.609 | 0.637 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | forest_loss | +0.015 | [+0.008, +0.024] | 0.001 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | calibrated | hidden | water_change | +0.005 | [-0.002, +0.231] | 0.216 | 0.158 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | urban_gain | +0.009 | [+0.004, +0.029] | 0.007 | 0.017 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | forest_loss | +0.002 | [-0.018, +0.018] | 0.794 | 0.761 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | rule | whole | water_change | -0.023 | [-0.066, +0.003] | 0.172 | 0.004 | 25% of 4 |
| calibrated vs argmax | gaussian | rule | whole | urban_gain | +0.008 | [+0.003, +0.019] | 0.001 | 0.005 | 83% of 6 |
| calibrated vs argmax | gaussian | rule | whole | forest_loss | -0.002 | [-0.018, +0.008] | 0.776 | 0.708 | 33% of 6 |
| calibrated vs argmax | gaussian | rule | whole | water_change | +0.001 | [-0.004, +0.076] | 0.787 | 0.640 | 50% of 4 |
| calibrated vs argmax | true | rule | whole | urban_gain | +0.007 | [-0.001, +0.041] | 0.094 | 0.041 | 50% of 6 |
| calibrated vs argmax | true | rule | whole | forest_loss | +0.035 | [-0.002, +0.063] | 0.072 | 0.043 | 67% of 6 |
| calibrated vs argmax | true | rule | whole | water_change | +0.006 | [-0.001, +0.031] | 0.137 | 0.627 | 50% of 4 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.039 | [+0.006, +0.091] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | -0.022 | [-0.054, +0.014] | 0.218 | 0.144 | 67% of 6 |
| nofill vs gaussian | trained:classifier_dw | argmax | hidden | water_change | -0.006 | [-0.022, +0.360] | 0.618 | 0.326 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | urban_gain | +0.000 | [-0.008, +0.004] | 0.808 | 0.820 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | forest_loss | +0.007 | [-0.010, +0.034] | 0.359 | 0.380 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | argmax | hidden | water_change | +0.011 | [-0.001, +0.098] | 0.224 | 0.087 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | urban_gain | +0.039 | [+0.004, +0.099] | 0.001 | 0.003 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | forest_loss | -0.029 | [-0.068, +0.002] | 0.066 | 0.013 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | hidden | water_change | -0.017 | [-0.121, +0.305] | 0.654 | 0.067 | 75% of 4 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | urban_gain | +0.034 | [+0.008, +0.068] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | forest_loss | +0.005 | [-0.018, +0.045] | 0.784 | 0.643 | 50% of 6 |
| nofill vs gaussian | trained:classifier_dw | calibrated | hidden | water_change | -0.018 | [-0.074, +0.331] | 0.276 | 0.140 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | urban_gain | -0.001 | [-0.014, +0.004] | 0.939 | 0.916 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | forest_loss | +0.041 | [+0.004, +0.088] | 0.012 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:classifier_dw | calibrated | hidden | water_change | -0.000 | [-0.015, +0.063] | 0.941 | 0.904 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | urban_gain | +0.035 | [+0.007, +0.080] | 0.001 | 0.001 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | forest_loss | -0.036 | [-0.074, -0.010] | 0.001 | 0.014 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | hidden | water_change | -0.018 | [-0.114, +0.321] | 0.578 | 0.036 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | urban_gain | +0.005 | [+0.001, +0.011] | 0.021 | 0.001 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | forest_loss | -0.028 | [-0.045, +0.004] | 0.175 | 0.007 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | whole | water_change | +0.001 | [-0.005, +0.010] | 0.471 | 0.797 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | urban_gain | +0.006 | [+0.000, +0.017] | 0.021 | 0.029 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | forest_loss | -0.060 | [-0.106, +0.004] | 0.156 | 0.005 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:classifier_dw | whole | water_change | +0.022 | [-0.002, +0.080] | 0.111 | 0.034 | 75% of 4 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | urban_gain | +0.002 | [-0.008, +0.008] | 0.832 | 0.679 | 33% of 6 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | forest_loss | -0.034 | [-0.063, -0.001] | 0.004 | 0.001 | 0% of 6 |
| calibrated vs argmax | nofill | trained:classifier_dw | whole | water_change | -0.000 | [-0.001, +0.077] | 0.608 | 0.494 | 50% of 4 |
| calibrated vs argmax | true | trained:classifier_dw | whole | urban_gain | +0.004 | [-0.017, +0.115] | 0.757 | 0.780 | 50% of 6 |
| calibrated vs argmax | true | trained:classifier_dw | whole | forest_loss | -0.022 | [-0.053, +0.045] | 0.389 | 0.381 | 33% of 6 |
| calibrated vs argmax | true | trained:classifier_dw | whole | water_change | -0.011 | [-0.045, +0.127] | 0.883 | 0.677 | 60% of 5 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.309 (0.21/0.58) [0.13, 0.43] ×2.78 | 0.305 (0.22/0.50) [0.07, 0.39] ×2.26 | 0.793 (0.70/0.91) [0.25, 0.83] ×1.30 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.363 (0.37/0.36) [0.12, 0.47] ×0.97 | 0.295 (0.31/0.28) [0.15, 0.32] ×0.91 | 0.782 (0.68/0.92) [0.33, 0.80] ×1.35 |
| true | rule (upper bound) | argmax | 0.063 (0.04/0.24) [0.03, 0.11] ×6.74 | 0.091 (0.08/0.11) [0.05, 0.12] ×1.47 | 0.350 (0.25/0.56) [0.01, 0.40] ×2.22 |
| true | rule (upper bound) | calibrated | 0.067 (0.04/0.22) [0.04, 0.14] ×5.45 | 0.108 (0.16/0.08) [0.10, 0.14] ×0.52 | 0.385 (0.30/0.55) [0.00, 0.43] ×1.87 |
| nofill | trained:classifier_dw | argmax | 0.049 (0.03/0.29) [0.03, 0.07] ×10.58 | 0.131 (0.08/0.43) [0.02, 0.28] ×5.59 | 0.086 (0.05/0.56) [0.00, 0.56] ×12.09 |
| nofill | trained:classifier_dw | calibrated | 0.048 (0.03/0.23) [0.03, 0.06] ×8.35 | 0.087 (0.05/0.23) [0.02, 0.20] ×4.27 | 0.085 (0.05/0.58) [0.00, 0.63] ×12.59 |
| gaussian | trained:classifier_dw | argmax | 0.030 (0.02/0.18) [0.02, 0.06] ×11.09 | 0.158 (0.09/0.58) [0.02, 0.30] ×6.38 | 0.083 (0.05/0.52) [0.01, 0.23] ×11.57 |
| gaussian | trained:classifier_dw | calibrated | 0.030 (0.02/0.18) [0.02, 0.06] ×10.57 | 0.072 (0.04/0.18) [0.02, 0.14] ×4.05 | 0.092 (0.06/0.27) [0.02, 0.29] ×4.79 |
| gaussian | rule | argmax | 0.039 (0.02/0.21) [0.02, 0.06] ×9.67 | 0.034 (0.03/0.05) [0.02, 0.06] ×2.02 | 0.074 (0.04/0.36) [0.00, 0.09] ×8.91 |
| gaussian | rule | calibrated | 0.049 (0.03/0.16) [0.03, 0.07] ×5.72 | 0.035 (0.03/0.04) [0.02, 0.07] ×1.28 | 0.076 (0.04/0.43) [0.00, 0.19] ×10.31 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.035±0.001 (0.02/0.19) [0.03, 0.07] ×9.80 | 0.169±0.018 (0.10/0.53) [0.02, 0.33] ×5.25 | 0.092±0.003 (0.05/0.48) [0.01, 0.32] ×9.52 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.036±0.001 (0.02/0.19) [0.03, 0.07] ×9.37 | 0.131±0.009 (0.08/0.31) [0.02, 0.27] ×3.68 | 0.096±0.002 (0.05/0.54) [0.01, 0.33] ×10.12 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.038±0.001 (0.02/0.17) [0.03, 0.05] ×8.14 | 0.043±0.004 (0.03/0.07) [0.03, 0.08] ×2.10 | 0.097±0.001 (0.05/0.43) [0.00, 0.42] ×7.86 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.050±0.001 (0.03/0.12) [0.04, 0.08] ×3.95 | 0.044±0.005 (0.04/0.04) [0.02, 0.10] ×1.05 | 0.085±0.008 (0.05/0.49) [0.00, 0.44] ×10.60 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:classifier_dw (upper bound) | argmax | 0.095 (0.09/0.11) [0.03, 0.25] ×1.25 | 0.173 (0.12/0.32) [0.05, 0.22] ×2.70 | 0.392 (0.27/0.72) [0.28, 0.63] ×2.67 |
| true | trained:classifier_dw (upper bound) | calibrated | 0.084 (0.23/0.05) [0.02, 0.35] ×0.23 | 0.138 (0.14/0.13) [0.04, 0.19] ×0.94 | 0.386 (0.26/0.74) [0.32, 0.68] ×2.84 |
| true | rule (upper bound) | argmax | 0.028 (0.02/0.06) [0.02, 0.05] ×3.23 | 0.159 (0.12/0.24) [0.03, 0.24] ×2.01 | 0.071 (0.04/0.37) [0.03, 0.11] ×9.47 |
| true | rule (upper bound) | calibrated | 0.035 (0.03/0.05) [0.02, 0.07] ×2.04 | 0.205 (0.25/0.17) [0.07, 0.26] ×0.69 | 0.071 (0.04/0.35) [0.03, 0.15] ×8.89 |
| nofill | trained:classifier_dw | argmax | 0.077 (0.05/0.21) [0.02, 0.15] ×4.53 | 0.080 (0.05/0.29) [0.02, 0.15] ×6.34 | 0.029 (0.01/0.46) [0.02, 0.22] ×31.15 |
| nofill | trained:classifier_dw | calibrated | 0.081 (0.05/0.16) [0.02, 0.14] ×3.06 | 0.050 (0.03/0.13) [0.01, 0.10] ×4.32 | 0.028 (0.01/0.46) [0.02, 0.29] ×31.81 |
| gaussian | trained:classifier_dw | argmax | 0.034 (0.02/0.10) [0.01, 0.06] ×4.75 | 0.092 (0.05/0.34) [0.03, 0.14] ×6.40 | 0.040 (0.02/0.64) [0.03, 0.08] ×31.41 |
| gaussian | trained:classifier_dw | calibrated | 0.042 (0.03/0.11) [0.02, 0.08] ×4.20 | 0.046 (0.03/0.11) [0.03, 0.07] ×3.73 | 0.063 (0.04/0.31) [0.02, 0.13] ×8.76 |
| gaussian | rule | argmax | 0.015 (0.01/0.04) [0.01, 0.02] ×4.32 | 0.062 (0.04/0.10) [0.01, 0.11] ×2.35 | 0.017 (0.01/0.20) [0.01, 0.04] ×23.25 |
| gaussian | rule | calibrated | 0.022 (0.02/0.03) [0.01, 0.03] ×1.88 | 0.060 (0.05/0.07) [0.02, 0.09] ×1.22 | 0.017 (0.01/0.23) [0.01, 0.03] ×26.55 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.033±0.004 (0.02/0.09) [0.02, 0.05] ×4.24 | 0.100±0.007 (0.06/0.33) [0.04, 0.15] ×5.61 | 0.052±0.004 (0.03/0.62) [0.03, 0.15] ×22.88 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.040±0.004 (0.03/0.09) [0.02, 0.06] ×3.77 | 0.074±0.004 (0.05/0.16) [0.04, 0.11] ×3.41 | 0.050±0.003 (0.03/0.63) [0.03, 0.15] ×24.11 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.017±0.000 (0.01/0.04) [0.01, 0.03] ×3.57 | 0.074±0.001 (0.05/0.13) [0.02, 0.12] ×2.53 | 0.035±0.002 (0.02/0.21) [0.03, 0.12] ×11.20 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.024±0.001 (0.02/0.03) [0.01, 0.03] ×1.30 | 0.080±0.002 (0.08/0.08) [0.02, 0.11] ×0.92 | 0.018±0.002 (0.01/0.24) [0.01, 0.12] ×25.36 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:classifier_dw | 0.081 | 0.138 | 0.755 |
| true | rule | 0.016 | 0.087 | 0.165 |
| nofill | trained:classifier_dw | 0.035 | 0.048 | 0.090 |
| gaussian | trained:classifier_dw | 0.021 | 0.052 | 0.116 |
| gaussian | rule | 0.014 | 0.043 | 0.033 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | 0.021 | 0.059 | 0.125 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | 0.014 | 0.053 | 0.045 |
