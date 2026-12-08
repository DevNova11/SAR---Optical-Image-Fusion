# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c07_p2_stack2_s0, trained:c07_p2_stack2_s1, trained:c07_p2_stack2_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_c07_p2_stack2.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.091±0.007 (0.08/0.10) [0.02, 0.24] ×1.24 | 0.134±0.025 (0.13/0.14) [0.02, 0.20] ×1.08 | 0.195±0.163 (0.18/0.21) [0.17, 0.39] ×1.11 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.114±0.012 (0.09/0.15) [0.03, 0.29] ×1.66 | 0.193±0.012 (0.20/0.19) [0.02, 0.27] ×0.98 | 0.161±0.087 (0.11/0.36) [0.13, 0.33] ×3.69 |
| nofill | trained:c07_p2_stack2 | argmax | 0.037±0.014 (0.03/0.05) [0.01, 0.09] ×1.71 | 0.103±0.029 (0.08/0.14) [0.01, 0.15] ×1.82 | 0.122±0.042 (0.09/0.19) [0.07, 0.40] ×2.16 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.068±0.034 (0.05/0.14) [0.04, 0.14] ×3.31 | 0.106±0.012 (0.08/0.16) [0.01, 0.20] ×2.15 | 0.092±0.051 (0.06/0.29) [0.05, 0.30] ×6.79 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.022±0.017 (0.02/0.03) [0.02, 0.03] ×1.78 | 0.097±0.018 (0.09/0.11) [0.01, 0.15] ×1.29 | 0.108±0.028 (0.08/0.19) [0.06, 0.39] ×2.42 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.034±0.025 (0.02/0.07) [0.02, 0.03] ×3.28 | 0.125±0.004 (0.11/0.15) [0.01, 0.20] ×1.33 | 0.077±0.040 (0.04/0.31) [0.05, 0.27] ×8.14 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.021±0.010 (0.02/0.03) [0.02, 0.04] ×1.67 | 0.116±0.025 (0.12/0.12) [0.01, 0.17] ×0.99 | 0.099±0.013 (0.07/0.18) [0.06, 0.39] ×2.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.038±0.020 (0.03/0.08) [0.03, 0.06] ×3.62 | 0.150±0.004 (0.15/0.16) [0.01, 0.22] ×1.08 | 0.073±0.033 (0.04/0.31) [0.05, 0.28] ×9.17 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.082±0.016 (0.10/0.07) [0.02, 0.22] ×0.74 | 0.113±0.008 (0.12/0.11) [0.03, 0.15] ×0.91 | 0.161±0.073 (0.13/0.23) [0.11, 0.34] ×1.78 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.110±0.024 (0.11/0.11) [0.03, 0.29] ×0.93 | 0.162±0.015 (0.17/0.16) [0.04, 0.21] ×0.94 | 0.134±0.068 (0.09/0.40) [0.07, 0.33] ×6.40 |
| nofill | trained:c07_p2_stack2 | argmax | 0.065±0.015 (0.07/0.06) [0.02, 0.19] ×0.84 | 0.103±0.012 (0.10/0.11) [0.02, 0.14] ×1.12 | 0.137±0.042 (0.10/0.22) [0.08, 0.33] ×2.23 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.095±0.031 (0.08/0.12) [0.04, 0.24] ×1.50 | 0.126±0.013 (0.12/0.13) [0.02, 0.18] ×1.12 | 0.115±0.063 (0.07/0.36) [0.05, 0.34] ×7.32 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.060±0.018 (0.07/0.06) [0.02, 0.19] ×0.85 | 0.102±0.007 (0.10/0.10) [0.03, 0.13] ×0.96 | 0.129±0.033 (0.09/0.22) [0.08, 0.33] ×2.34 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.084±0.029 (0.07/0.11) [0.04, 0.23] ×1.53 | 0.145±0.017 (0.14/0.15) [0.03, 0.20] ×1.10 | 0.101±0.054 (0.06/0.39) [0.05, 0.31] ×9.24 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.060±0.015 (0.07/0.05) [0.02, 0.20] ×0.82 | 0.107±0.007 (0.11/0.10) [0.03, 0.14] ×0.88 | 0.125±0.026 (0.09/0.21) [0.07, 0.33] ×2.40 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.088±0.024 (0.07/0.12) [0.04, 0.23] ×1.80 | 0.155±0.011 (0.15/0.16) [0.03, 0.21] ×1.07 | 0.100±0.050 (0.06/0.39) [0.05, 0.31] ×10.17 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.014 | [-0.007, +0.067] | 0.357 | 0.275 | 67% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.004 | [-0.016, +0.024] | 0.526 | 0.766 | 67% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.010 | [-0.032, +0.018] | 0.479 | 0.453 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.000 | [-0.004, +0.018] | 0.872 | 0.932 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.019 | [+0.003, +0.027] | 0.005 | 0.001 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | -0.012 | [-0.016, +0.008] | 0.252 | 0.064 | 0% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.014 | [-0.003, +0.056] | 0.236 | 0.166 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | forest_loss | -0.015 | [-0.032, +0.007] | 0.459 | 0.273 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.022 | [-0.035, +0.032] | 0.437 | 0.116 | 75% of 4 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | +0.030 | [+0.008, +0.104] | 0.001 | 0.045 | 83% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | -0.021 | [-0.050, +0.031] | 0.606 | 0.346 | 50% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.007 | [+0.003, +0.047] | 0.001 | 0.213 | 100% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | +0.003 | [-0.002, +0.029] | 0.387 | 0.343 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | +0.025 | [+0.004, +0.036] | 0.015 | 0.012 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | water_change | -0.009 | [-0.034, +0.014] | 0.149 | 0.044 | 20% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | +0.027 | [-0.007, +0.087] | 0.098 | 0.047 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | -0.046 | [-0.079, +0.000] | 0.053 | 0.065 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.015 | [-0.002, +0.079] | 0.072 | 0.050 | 75% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | urban_gain | +0.026 | [+0.017, +0.048] | 0.001 | 0.009 | 83% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | forest_loss | +0.048 | [+0.003, +0.070] | 0.027 | 0.018 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | water_change | -0.056 | [-0.227, +0.008] | 0.099 | 0.004 | 40% of 5 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | urban_gain | +0.025 | [+0.014, +0.051] | 0.001 | 0.002 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | forest_loss | +0.044 | [+0.002, +0.065] | 0.034 | 0.014 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | water_change | -0.055 | [-0.200, +0.009] | 0.075 | 0.006 | 40% of 5 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | urban_gain | +0.028 | [+0.016, +0.065] | 0.001 | 0.004 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | forest_loss | +0.023 | [-0.002, +0.046] | 0.120 | 0.184 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | water_change | -0.049 | [-0.121, +0.022] | 0.161 | 0.028 | 40% of 5 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | urban_gain | +0.030 | [+0.009, +0.086] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | forest_loss | +0.050 | [+0.003, +0.069] | 0.037 | 0.015 | 67% of 6 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | water_change | -0.056 | [-0.119, +0.037] | 0.182 | 0.115 | 40% of 5 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.228±0.034 (0.19/0.28) [0.07, 0.35] ×1.44 | 0.160±0.010 (0.17/0.16) [0.05, 0.20] ×0.95 | 0.179±0.081 (0.15/0.25) [0.07, 0.44] ×1.71 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.276±0.028 (0.21/0.42) [0.10, 0.42] ×2.03 | 0.233±0.012 (0.22/0.26) [0.08, 0.28] ×1.21 | 0.140±0.078 (0.09/0.42) [0.03, 0.45] ×7.01 |
| nofill | trained:c07_p2_stack2 | argmax | 0.174±0.037 (0.14/0.22) [0.06, 0.30] ×1.61 | 0.144±0.015 (0.14/0.15) [0.04, 0.18] ×1.11 | 0.143±0.046 (0.12/0.22) [0.06, 0.43] ×2.08 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.191±0.043 (0.13/0.41) [0.06, 0.35] ×3.29 | 0.165±0.010 (0.14/0.21) [0.04, 0.24] ×1.58 | 0.121±0.075 (0.08/0.36) [0.02, 0.46] ×7.65 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.159±0.054 (0.14/0.20) [0.05, 0.31] ×1.49 | 0.145±0.006 (0.15/0.14) [0.04, 0.18] ×0.93 | 0.131±0.033 (0.10/0.21) [0.05, 0.44] ×2.21 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.175±0.036 (0.12/0.35) [0.06, 0.35] ×2.97 | 0.200±0.015 (0.18/0.23) [0.05, 0.25] ×1.32 | 0.104±0.062 (0.07/0.38) [0.01, 0.44] ×9.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.159±0.040 (0.13/0.20) [0.05, 0.32] ×1.49 | 0.154±0.008 (0.17/0.14) [0.05, 0.18] ×0.84 | 0.130±0.028 (0.10/0.21) [0.05, 0.44] ×2.30 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.178±0.034 (0.12/0.39) [0.06, 0.35] ×3.43 | 0.218±0.010 (0.20/0.25) [0.06, 0.27] ×1.28 | 0.104±0.058 (0.07/0.38) [0.01, 0.43] ×10.48 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.033±0.010 (0.04/0.03) [0.01, 0.12] ×0.59 | 0.085±0.005 (0.09/0.08) [0.02, 0.12] ×0.89 | 0.138±0.059 (0.11/0.20) [0.06, 0.38] ×1.88 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.046±0.024 (0.05/0.04) [0.02, 0.16] ×0.69 | 0.112±0.021 (0.13/0.10) [0.02, 0.16] ×0.78 | 0.130±0.057 (0.08/0.38) [0.05, 0.37] ×5.63 |
| nofill | trained:c07_p2_stack2 | argmax | 0.028±0.008 (0.04/0.02) [0.01, 0.10] ×0.67 | 0.079±0.009 (0.08/0.08) [0.02, 0.11] ×1.12 | 0.132±0.040 (0.09/0.22) [0.05, 0.34] ×2.41 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.052±0.025 (0.05/0.05) [0.03, 0.13] ×1.11 | 0.095±0.018 (0.10/0.09) [0.01, 0.14] ×0.86 | 0.110±0.050 (0.07/0.36) [0.04, 0.31] ×6.89 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.029±0.009 (0.03/0.02) [0.01, 0.09] ×0.71 | 0.077±0.007 (0.08/0.08) [0.02, 0.11] ×0.99 | 0.130±0.040 (0.09/0.23) [0.05, 0.36] ×2.49 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.049±0.026 (0.04/0.05) [0.03, 0.12] ×1.22 | 0.108±0.017 (0.11/0.11) [0.02, 0.16] ×0.97 | 0.101±0.048 (0.06/0.40) [0.04, 0.22] ×8.81 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.028±0.008 (0.04/0.02) [0.01, 0.10] ×0.68 | 0.081±0.007 (0.09/0.08) [0.02, 0.11] ×0.91 | 0.123±0.029 (0.09/0.22) [0.05, 0.36] ×2.54 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.052±0.021 (0.04/0.06) [0.03, 0.13] ×1.45 | 0.112±0.016 (0.12/0.11) [0.02, 0.16] ×0.95 | 0.097±0.042 (0.06/0.41) [0.04, 0.21] ×9.76 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.078±0.014 (0.10/0.06) [0.01, 0.24] ×0.63 | 0.127±0.017 (0.13/0.12) [0.02, 0.17] ×0.92 | 0.164±0.122 (0.15/0.19) [0.15, 0.34] ×1.19 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.107±0.023 (0.12/0.10) [0.02, 0.32] ×0.86 | 0.194±0.019 (0.20/0.19) [0.03, 0.27] ×0.95 | 0.145±0.070 (0.10/0.35) [0.11, 0.27] ×4.39 |
| nofill | trained:c07_p2_stack2 | argmax | 0.043±0.002 (0.04/0.04) [0.01, 0.15] ×1.03 | 0.092±0.027 (0.08/0.10) [0.02, 0.12] ×1.26 | 0.083±0.021 (0.06/0.15) [0.06, 0.29] ×2.44 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.064±0.002 (0.05/0.09) [0.02, 0.17] ×1.96 | 0.095±0.011 (0.09/0.10) [0.02, 0.13] ×1.21 | 0.068±0.024 (0.04/0.25) [0.05, 0.24] ×7.26 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.050±0.025 (0.04/0.06) [0.03, 0.12] ×1.44 | 0.086±0.020 (0.08/0.10) [0.02, 0.13] ×1.30 | 0.067±0.015 (0.05/0.14) [0.05, 0.26] ×3.03 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.066±0.037 (0.04/0.14) [0.04, 0.12] ×3.08 | 0.104±0.011 (0.08/0.14) [0.02, 0.17] ×1.72 | 0.058±0.028 (0.03/0.30) [0.03, 0.20] ×10.90 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.047±0.013 (0.04/0.06) [0.02, 0.12] ×1.48 | 0.099±0.022 (0.09/0.11) [0.02, 0.14] ×1.24 | 0.070±0.007 (0.05/0.15) [0.05, 0.27] ×3.15 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.065±0.026 (0.04/0.15) [0.04, 0.13] ×3.56 | 0.126±0.010 (0.10/0.18) [0.03, 0.20] ×1.82 | 0.062±0.023 (0.04/0.31) [0.04, 0.21] ×10.60 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.082±0.016 (0.10/0.07) [0.02, 0.22] ×0.74 | 0.113±0.008 (0.12/0.11) [0.03, 0.15] ×0.91 | 0.161±0.073 (0.13/0.23) [0.11, 0.34] ×1.78 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.110±0.024 (0.11/0.11) [0.03, 0.29] ×0.93 | 0.162±0.015 (0.17/0.16) [0.04, 0.21] ×0.94 | 0.134±0.068 (0.09/0.40) [0.07, 0.33] ×6.40 |
| nofill | trained:c07_p2_stack2 | argmax | 0.058±0.007 (0.06/0.06) [0.02, 0.17] ×1.00 | 0.095±0.016 (0.09/0.10) [0.03, 0.12] ×1.08 | 0.111±0.024 (0.08/0.20) [0.07, 0.31] ×2.63 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.078±0.008 (0.06/0.11) [0.03, 0.19] ×1.81 | 0.108±0.015 (0.11/0.11) [0.03, 0.14] ×0.96 | 0.091±0.046 (0.06/0.33) [0.04, 0.32] ×8.09 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.061±0.023 (0.05/0.07) [0.03, 0.14] ×1.28 | 0.093±0.010 (0.09/0.10) [0.03, 0.13] ×1.10 | 0.097±0.021 (0.07/0.19) [0.06, 0.29] ×3.03 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.079±0.034 (0.06/0.14) [0.06, 0.14] ×2.58 | 0.118±0.015 (0.10/0.14) [0.03, 0.17] ×1.36 | 0.080±0.043 (0.05/0.37) [0.04, 0.29] ×11.44 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.059±0.014 (0.05/0.07) [0.02, 0.15] ×1.30 | 0.099±0.011 (0.10/0.10) [0.03, 0.13] ×1.07 | 0.099±0.017 (0.07/0.20) [0.05, 0.30] ×3.12 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.078±0.024 (0.05/0.16) [0.05, 0.15] ×3.04 | 0.131±0.005 (0.11/0.16) [0.03, 0.19] ×1.44 | 0.082±0.039 (0.05/0.38) [0.04, 0.30] ×11.56 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.006 | [-0.021, +0.047] | 0.760 | 0.804 | 50% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.004 | [-0.011, +0.017] | 0.697 | 0.427 | 33% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.017 | [+0.013, +0.053] | 0.008 | 0.005 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.003 | [-0.011, +0.015] | 0.906 | 0.813 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.013 | [+0.006, +0.016] | 0.001 | 0.008 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.001 | [-0.007, +0.075] | 0.755 | 0.931 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.004 | [-0.010, +0.037] | 0.771 | 0.789 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | forest_loss | -0.008 | [-0.024, +0.008] | 0.277 | 0.214 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.016 | [-0.045, +0.028] | 0.443 | 0.121 | 60% of 5 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | -0.005 | [-0.043, +0.075] | 0.941 | 0.945 | 33% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | -0.010 | [-0.041, +0.015] | 0.532 | 0.394 | 50% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.011 | [-0.004, +0.121] | 0.122 | 0.059 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | -0.003 | [-0.012, +0.007] | 0.712 | 0.669 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | +0.022 | [+0.008, +0.033] | 0.002 | 0.003 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.003 | [-0.004, +0.035] | 0.538 | 0.371 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | -0.002 | [-0.031, +0.067] | 0.985 | 0.977 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | -0.032 | [-0.072, +0.001] | 0.064 | 0.005 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.008 | [-0.023, +0.087] | 0.105 | 0.044 | 60% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | urban_gain | +0.019 | [-0.009, +0.030] | 0.521 | 0.205 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | forest_loss | +0.032 | [+0.003, +0.053] | 0.019 | 0.050 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | water_change | -0.036 | [-0.166, +0.010] | 0.133 | 0.024 | 40% of 5 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | urban_gain | +0.020 | [-0.006, +0.030] | 0.212 | 0.102 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | forest_loss | +0.025 | [+0.002, +0.044] | 0.025 | 0.085 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | water_change | -0.036 | [-0.144, +0.011] | 0.104 | 0.025 | 40% of 5 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | urban_gain | +0.020 | [+0.002, +0.040] | 0.024 | 0.011 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | forest_loss | +0.013 | [-0.001, +0.028] | 0.083 | 0.339 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | water_change | -0.039 | [-0.061, +0.023] | 0.167 | 0.007 | 40% of 5 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | urban_gain | +0.030 | [+0.009, +0.086] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | forest_loss | +0.050 | [+0.003, +0.069] | 0.037 | 0.015 | 67% of 6 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | water_change | -0.056 | [-0.119, +0.037] | 0.182 | 0.115 | 40% of 5 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.228±0.034 (0.19/0.28) [0.07, 0.35] ×1.44 | 0.160±0.010 (0.17/0.16) [0.05, 0.20] ×0.95 | 0.179±0.081 (0.15/0.25) [0.07, 0.44] ×1.71 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.276±0.028 (0.21/0.42) [0.10, 0.42] ×2.03 | 0.233±0.012 (0.22/0.26) [0.08, 0.28] ×1.21 | 0.140±0.078 (0.09/0.42) [0.03, 0.45] ×7.01 |
| nofill | trained:c07_p2_stack2 | argmax | 0.168±0.029 (0.14/0.21) [0.06, 0.29] ×1.52 | 0.140±0.027 (0.14/0.14) [0.04, 0.17] ×0.94 | 0.127±0.037 (0.11/0.20) [0.06, 0.43] ×2.27 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.192±0.024 (0.13/0.37) [0.07, 0.31] ×2.94 | 0.172±0.019 (0.17/0.18) [0.05, 0.21] ×1.12 | 0.109±0.068 (0.07/0.33) [0.04, 0.46] ×7.65 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.131±0.032 (0.10/0.21) [0.05, 0.24] ×2.17 | 0.131±0.011 (0.13/0.13) [0.03, 0.17] ×1.04 | 0.119±0.029 (0.10/0.21) [0.05, 0.43] ×2.60 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.137±0.019 (0.08/0.38) [0.06, 0.25] ×4.60 | 0.167±0.015 (0.14/0.22) [0.04, 0.23] ×1.63 | 0.096±0.059 (0.06/0.38) [0.01, 0.44] ×10.57 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.138±0.021 (0.10/0.23) [0.05, 0.25] ×2.27 | 0.142±0.016 (0.14/0.15) [0.04, 0.18] ×1.03 | 0.117±0.027 (0.10/0.21) [0.05, 0.43] ×2.72 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.138±0.016 (0.08/0.44) [0.06, 0.26] ×5.46 | 0.187±0.007 (0.15/0.26) [0.05, 0.26] ×1.77 | 0.097±0.053 (0.06/0.38) [0.01, 0.44] ×10.69 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.033±0.010 (0.04/0.03) [0.01, 0.12] ×0.59 | 0.085±0.005 (0.09/0.08) [0.02, 0.12] ×0.89 | 0.138±0.059 (0.11/0.20) [0.06, 0.38] ×1.88 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.046±0.024 (0.05/0.04) [0.02, 0.16] ×0.69 | 0.112±0.021 (0.13/0.10) [0.02, 0.16] ×0.78 | 0.130±0.057 (0.08/0.38) [0.05, 0.37] ×5.63 |
| nofill | trained:c07_p2_stack2 | argmax | 0.026±0.004 (0.03/0.02) [0.01, 0.09] ×0.89 | 0.072±0.010 (0.07/0.08) [0.02, 0.10] ×1.16 | 0.097±0.017 (0.06/0.20) [0.04, 0.25] ×3.09 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.041±0.005 (0.03/0.05) [0.02, 0.10] ×1.57 | 0.066±0.013 (0.07/0.06) [0.02, 0.09] ×0.87 | 0.076±0.028 (0.04/0.33) [0.03, 0.23] ×8.66 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.038±0.021 (0.04/0.04) [0.03, 0.07] ×1.08 | 0.071±0.011 (0.07/0.08) [0.02, 0.10] ×1.12 | 0.077±0.018 (0.05/0.18) [0.02, 0.22] ×3.59 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.056±0.042 (0.04/0.09) [0.04, 0.07] ×2.14 | 0.084±0.014 (0.08/0.09) [0.02, 0.12] ×1.20 | 0.066±0.030 (0.04/0.36) [0.03, 0.18] ×12.55 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.032±0.012 (0.03/0.03) [0.02, 0.07] ×1.09 | 0.075±0.009 (0.07/0.08) [0.02, 0.10] ×1.09 | 0.082±0.011 (0.05/0.19) [0.02, 0.28] ×3.63 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.054±0.030 (0.04/0.10) [0.04, 0.08] ×2.51 | 0.091±0.010 (0.08/0.10) [0.03, 0.13] ×1.25 | 0.069±0.029 (0.04/0.38) [0.03, 0.19] ×12.68 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.097±0.018 (0.10/0.09) [0.02, 0.26] ×0.91 | 0.117±0.004 (0.13/0.11) [0.03, 0.16] ×0.85 | 0.144±0.095 (0.12/0.20) [0.11, 0.36] ×1.64 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.125±0.025 (0.11/0.14) [0.03, 0.33] ×1.20 | 0.167±0.011 (0.19/0.15) [0.03, 0.22] ×0.82 | 0.128±0.066 (0.09/0.39) [0.07, 0.29] ×6.49 |
| nofill | trained:c07_p2_stack2 | argmax | 0.034±0.010 (0.03/0.04) [0.01, 0.08] ×1.36 | 0.105±0.015 (0.08/0.14) [0.02, 0.15] ×1.65 | 0.093±0.037 (0.07/0.18) [0.05, 0.31] ×2.84 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.061±0.038 (0.05/0.10) [0.04, 0.12] ×2.63 | 0.100±0.008 (0.08/0.15) [0.01, 0.18] ×2.00 | 0.071±0.043 (0.04/0.31) [0.03, 0.25] ×10.75 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.025±0.017 (0.02/0.03) [0.02, 0.06] ×1.32 | 0.092±0.014 (0.09/0.09) [0.01, 0.13] ×1.04 | 0.058±0.011 (0.04/0.15) [0.03, 0.16] ×4.22 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.049±0.050 (0.04/0.08) [0.02, 0.07] ×2.56 | 0.117±0.015 (0.11/0.13) [0.01, 0.17] ×1.23 | 0.052±0.024 (0.03/0.32) [0.03, 0.11] ×13.45 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.020±0.008 (0.02/0.02) [0.01, 0.05] ×1.22 | 0.103±0.015 (0.12/0.09) [0.02, 0.14] ×0.77 | 0.072±0.023 (0.05/0.17) [0.03, 0.24] ×4.27 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.034±0.022 (0.03/0.06) [0.02, 0.07] ×2.96 | 0.137±0.010 (0.15/0.13) [0.01, 0.18] ×0.91 | 0.055±0.028 (0.03/0.32) [0.03, 0.13] ×14.63 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.082±0.016 (0.10/0.07) [0.02, 0.22] ×0.74 | 0.113±0.008 (0.12/0.11) [0.03, 0.15] ×0.91 | 0.161±0.073 (0.13/0.23) [0.11, 0.34] ×1.78 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.110±0.024 (0.11/0.11) [0.03, 0.29] ×0.93 | 0.162±0.015 (0.17/0.16) [0.04, 0.21] ×0.94 | 0.134±0.068 (0.09/0.40) [0.07, 0.33] ×6.40 |
| nofill | trained:c07_p2_stack2 | argmax | 0.041±0.009 (0.04/0.04) [0.02, 0.10] ×0.99 | 0.106±0.015 (0.09/0.13) [0.02, 0.15] ×1.42 | 0.124±0.039 (0.09/0.21) [0.07, 0.32] ×2.49 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.067±0.033 (0.06/0.09) [0.04, 0.15] ×1.84 | 0.113±0.011 (0.09/0.15) [0.02, 0.18] ×1.61 | 0.095±0.055 (0.06/0.35) [0.04, 0.33] ×8.66 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.035±0.016 (0.04/0.03) [0.02, 0.09] ×0.96 | 0.097±0.013 (0.10/0.10) [0.02, 0.13] ×1.03 | 0.094±0.018 (0.06/0.20) [0.05, 0.24] ×3.28 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.060±0.045 (0.05/0.08) [0.04, 0.12] ×1.82 | 0.132±0.017 (0.12/0.15) [0.02, 0.18] ×1.24 | 0.076±0.038 (0.04/0.37) [0.04, 0.21] ×10.99 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.033±0.010 (0.04/0.03) [0.02, 0.10] ×0.90 | 0.105±0.013 (0.11/0.10) [0.03, 0.13] ×0.86 | 0.103±0.024 (0.07/0.21) [0.05, 0.27] ×3.31 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.052±0.026 (0.04/0.07) [0.03, 0.13] ×2.13 | 0.146±0.011 (0.14/0.15) [0.02, 0.19] ×1.06 | 0.078±0.041 (0.05/0.38) [0.04, 0.24] ×11.97 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.008 | [-0.002, +0.029] | 0.163 | 0.167 | 67% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.013 | [-0.006, +0.040] | 0.153 | 0.554 | 67% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.035 | [+0.020, +0.157] | 0.005 | 0.001 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.004 | [-0.012, +0.011] | 0.332 | 0.274 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.011 | [+0.004, +0.017] | 0.004 | 0.043 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.008 | [-0.001, +0.083] | 0.158 | 0.517 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.012 | [+0.001, +0.038] | 0.017 | 0.080 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.002 | [-0.019, +0.029] | 0.675 | 0.941 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.027 | [+0.015, +0.129] | 0.005 | 0.002 | 80% of 5 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | +0.012 | [+0.002, +0.042] | 0.010 | 0.067 | 83% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | -0.018 | [-0.035, +0.029] | 0.579 | 0.526 | 67% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.008 | [+0.003, +0.145] | 0.005 | 0.009 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | -0.014 | [-0.018, +0.014] | 0.293 | 0.157 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | +0.020 | [+0.004, +0.029] | 0.007 | 0.012 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | water_change | -0.003 | [-0.006, +0.029] | 0.479 | 0.393 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | +0.026 | [+0.009, +0.053] | 0.005 | 0.032 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | -0.038 | [-0.061, +0.010] | 0.251 | 0.195 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.011 | [+0.006, +0.116] | 0.005 | 0.001 | 80% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | urban_gain | +0.016 | [+0.002, +0.042] | 0.029 | 0.035 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | forest_loss | +0.041 | [-0.005, +0.061] | 0.138 | 0.038 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | water_change | -0.039 | [-0.164, -0.011] | 0.032 | 0.002 | 20% of 5 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | urban_gain | +0.022 | [+0.004, +0.041] | 0.015 | 0.010 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | forest_loss | +0.035 | [-0.006, +0.054] | 0.158 | 0.054 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | water_change | -0.030 | [-0.091, -0.014] | 0.005 | 0.015 | 0% of 5 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | urban_gain | +0.023 | [+0.003, +0.051] | 0.026 | 0.008 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | forest_loss | +0.007 | [-0.008, +0.039] | 0.715 | 0.695 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | water_change | -0.050 | [-0.137, +0.020] | 0.133 | 0.003 | 40% of 5 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | urban_gain | +0.030 | [+0.009, +0.086] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | forest_loss | +0.050 | [+0.003, +0.069] | 0.037 | 0.015 | 67% of 6 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | water_change | -0.056 | [-0.119, +0.037] | 0.182 | 0.115 | 40% of 5 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.228±0.034 (0.19/0.28) [0.07, 0.35] ×1.44 | 0.160±0.010 (0.17/0.16) [0.05, 0.20] ×0.95 | 0.179±0.081 (0.15/0.25) [0.07, 0.44] ×1.71 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.276±0.028 (0.21/0.42) [0.10, 0.42] ×2.03 | 0.233±0.012 (0.22/0.26) [0.08, 0.28] ×1.21 | 0.140±0.078 (0.09/0.42) [0.03, 0.45] ×7.01 |
| nofill | trained:c07_p2_stack2 | argmax | 0.101±0.028 (0.08/0.14) [0.04, 0.16] ×1.78 | 0.135±0.015 (0.12/0.16) [0.03, 0.18] ×1.31 | 0.144±0.046 (0.12/0.21) [0.04, 0.43] ×1.86 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.113±0.037 (0.07/0.27) [0.05, 0.22] ×3.81 | 0.126±0.001 (0.09/0.20) [0.02, 0.22] ×2.14 | 0.118±0.074 (0.08/0.35) [0.01, 0.46] ×7.43 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.086±0.043 (0.08/0.09) [0.04, 0.14] ×1.25 | 0.146±0.021 (0.15/0.15) [0.03, 0.18] ×0.99 | 0.119±0.028 (0.09/0.20) [0.04, 0.31] ×2.44 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.107±0.048 (0.07/0.19) [0.04, 0.23] ×2.58 | 0.182±0.027 (0.15/0.23) [0.03, 0.24] ×1.46 | 0.094±0.048 (0.06/0.38) [0.01, 0.29] ×9.46 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.076±0.026 (0.07/0.08) [0.04, 0.13] ×1.24 | 0.157±0.019 (0.18/0.14) [0.04, 0.19] ×0.79 | 0.122±0.025 (0.10/0.21) [0.04, 0.36] ×2.42 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.095±0.039 (0.07/0.18) [0.04, 0.20] ×3.12 | 0.208±0.018 (0.19/0.23) [0.04, 0.26] ×1.19 | 0.094±0.051 (0.06/0.37) [0.01, 0.33] ×10.48 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.033±0.010 (0.04/0.03) [0.01, 0.12] ×0.59 | 0.085±0.005 (0.09/0.08) [0.02, 0.12] ×0.89 | 0.138±0.059 (0.11/0.20) [0.06, 0.38] ×1.88 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.046±0.024 (0.05/0.04) [0.02, 0.16] ×0.69 | 0.112±0.021 (0.13/0.10) [0.02, 0.16] ×0.78 | 0.130±0.057 (0.08/0.38) [0.05, 0.37] ×5.63 |
| nofill | trained:c07_p2_stack2 | argmax | 0.020±0.007 (0.02/0.02) [0.01, 0.05] ×0.81 | 0.091±0.015 (0.08/0.11) [0.02, 0.13] ×1.49 | 0.106±0.033 (0.07/0.22) [0.04, 0.32] ×3.29 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.046±0.034 (0.05/0.05) [0.03, 0.08] ×1.41 | 0.103±0.020 (0.09/0.12) [0.01, 0.16] ×1.30 | 0.077±0.043 (0.05/0.35) [0.02, 0.27] ×10.23 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.022±0.009 (0.02/0.02) [0.02, 0.06] ×0.90 | 0.070±0.011 (0.07/0.07) [0.02, 0.10] ×1.06 | 0.073±0.015 (0.05/0.19) [0.02, 0.23] ×4.37 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.046±0.043 (0.04/0.06) [0.03, 0.07] ×1.65 | 0.098±0.011 (0.09/0.10) [0.01, 0.14] ×1.12 | 0.062±0.032 (0.03/0.36) [0.02, 0.17] ×12.94 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.021±0.006 (0.03/0.02) [0.01, 0.08] ×0.83 | 0.076±0.011 (0.08/0.07) [0.02, 0.10] ×0.90 | 0.087±0.027 (0.06/0.21) [0.02, 0.31] ×4.45 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.038±0.021 (0.03/0.05) [0.03, 0.08] ×1.92 | 0.106±0.012 (0.11/0.11) [0.02, 0.14] ×0.99 | 0.066±0.033 (0.04/0.38) [0.02, 0.18] ×13.89 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.088±0.018 (0.10/0.08) [0.02, 0.24] ×0.81 | 0.120±0.009 (0.13/0.11) [0.04, 0.15] ×0.83 | 0.175±0.077 (0.15/0.23) [0.12, 0.45] ×1.54 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.115±0.025 (0.11/0.12) [0.03, 0.31] ×1.05 | 0.178±0.011 (0.20/0.16) [0.04, 0.23] ×0.83 | 0.147±0.073 (0.10/0.41) [0.08, 0.46] ×5.79 |
| nofill | trained:c07_p2_stack2 | argmax | 0.025±0.006 (0.02/0.03) [0.01, 0.07] ×1.61 | 0.080±0.011 (0.07/0.09) [0.03, 0.10] ×1.36 | 0.085±0.007 (0.06/0.16) [0.05, 0.42] ×2.79 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.036±0.011 (0.02/0.07) [0.02, 0.08] ×2.96 | 0.068±0.001 (0.06/0.08) [0.02, 0.09] ×1.32 | 0.074±0.031 (0.04/0.29) [0.04, 0.44] ×8.01 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.052±0.051 (0.04/0.08) [0.03, 0.06] ×2.16 | 0.067±0.020 (0.06/0.08) [0.04, 0.09] ×1.37 | 0.064±0.021 (0.04/0.17) [0.03, 0.26] ×4.57 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.052±0.047 (0.03/0.15) [0.03, 0.08] ×4.42 | 0.073±0.007 (0.06/0.11) [0.03, 0.10] ×1.99 | 0.060±0.032 (0.03/0.36) [0.03, 0.24] ×14.13 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.038±0.030 (0.03/0.06) [0.03, 0.05] ×1.94 | 0.103±0.019 (0.09/0.12) [0.04, 0.14] ×1.34 | 0.089±0.028 (0.06/0.20) [0.04, 0.32] ×4.02 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.046±0.034 (0.03/0.13) [0.03, 0.05] ×4.46 | 0.119±0.013 (0.09/0.17) [0.04, 0.17] ×1.88 | 0.069±0.034 (0.04/0.36) [0.03, 0.30] ×12.60 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.082±0.016 (0.10/0.07) [0.02, 0.22] ×0.74 | 0.113±0.008 (0.12/0.11) [0.03, 0.15] ×0.91 | 0.161±0.073 (0.13/0.23) [0.11, 0.34] ×1.78 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.110±0.024 (0.11/0.11) [0.03, 0.29] ×0.93 | 0.162±0.015 (0.17/0.16) [0.04, 0.21] ×0.94 | 0.134±0.068 (0.09/0.40) [0.07, 0.33] ×6.40 |
| nofill | trained:c07_p2_stack2 | argmax | 0.030±0.005 (0.03/0.04) [0.01, 0.08] ×1.35 | 0.081±0.010 (0.07/0.10) [0.02, 0.10] ×1.34 | 0.088±0.013 (0.06/0.17) [0.06, 0.29] ×2.86 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.042±0.011 (0.03/0.07) [0.02, 0.09] ×2.45 | 0.075±0.004 (0.07/0.09) [0.02, 0.10] ×1.28 | 0.076±0.035 (0.05/0.30) [0.04, 0.32] ×8.22 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.053±0.045 (0.04/0.07) [0.03, 0.06] ×1.78 | 0.071±0.016 (0.06/0.08) [0.03, 0.09] ×1.35 | 0.067±0.018 (0.04/0.18) [0.04, 0.21] ×4.38 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.056±0.045 (0.04/0.13) [0.03, 0.07] ×3.58 | 0.080±0.006 (0.06/0.12) [0.03, 0.11] ×1.91 | 0.063±0.034 (0.04/0.36) [0.03, 0.21] ×13.88 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.041±0.026 (0.03/0.05) [0.03, 0.06] ×1.61 | 0.100±0.016 (0.09/0.12) [0.04, 0.13] ×1.32 | 0.088±0.019 (0.06/0.20) [0.04, 0.26] ×3.91 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.052±0.032 (0.03/0.12) [0.04, 0.06] ×3.67 | 0.118±0.008 (0.09/0.17) [0.03, 0.17] ×1.84 | 0.070±0.034 (0.04/0.36) [0.03, 0.24] ×12.74 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.025 | [-0.052, +0.026] | 0.709 | 0.451 | 50% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.011 | [-0.011, +0.021] | 0.227 | 0.077 | 50% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.026 | [+0.014, +0.164] | 0.005 | 0.005 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.011 | [-0.025, +0.009] | 0.713 | 0.342 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.036 | [+0.007, +0.050] | 0.002 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.018 | [+0.004, +0.120] | 0.005 | 0.003 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.014 | [-0.028, +0.020] | 0.661 | 0.485 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | forest_loss | -0.025 | [-0.040, +0.000] | 0.052 | 0.072 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.007 | [-0.053, +0.112] | 0.487 | 0.439 | 60% of 5 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | -0.018 | [-0.060, +0.037] | 0.743 | 0.722 | 67% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | -0.004 | [-0.025, +0.003] | 0.499 | 0.611 | 33% of 6 |
| nofill vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.018 | [+0.004, +0.197] | 0.005 | 0.047 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | -0.008 | [-0.023, +0.007] | 0.713 | 0.550 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | +0.045 | [+0.005, +0.067] | 0.012 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.006 | [-0.001, +0.058] | 0.260 | 0.096 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | urban_gain | -0.010 | [-0.037, +0.036] | 0.783 | 0.762 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | forest_loss | -0.049 | [-0.079, -0.013] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | hidden | water_change | +0.012 | [+0.004, +0.139] | 0.005 | 0.025 | 80% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | urban_gain | +0.010 | [-0.009, +0.021] | 0.551 | 0.316 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | forest_loss | +0.016 | [-0.008, +0.037] | 0.186 | 0.397 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | whole | water_change | -0.030 | [-0.128, +0.001] | 0.071 | 0.002 | 20% of 5 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | urban_gain | +0.008 | [-0.004, +0.020] | 0.399 | 0.478 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | forest_loss | +0.008 | [-0.008, +0.025] | 0.277 | 0.366 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c07_p2_stack2 | whole | water_change | -0.018 | [-0.065, +0.005] | 0.075 | 0.006 | 40% of 5 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | urban_gain | +0.013 | [+0.002, +0.018] | 0.014 | 0.020 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | forest_loss | -0.006 | [-0.013, +0.003] | 0.174 | 0.294 | 17% of 6 |
| calibrated vs argmax | nofill | trained:c07_p2_stack2 | whole | water_change | -0.025 | [-0.034, +0.027] | 0.159 | 0.124 | 20% of 5 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | urban_gain | +0.030 | [+0.009, +0.086] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | forest_loss | +0.050 | [+0.003, +0.069] | 0.037 | 0.015 | 67% of 6 |
| calibrated vs argmax | true | trained:c07_p2_stack2 | whole | water_change | -0.056 | [-0.119, +0.037] | 0.182 | 0.115 | 40% of 5 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.228±0.034 (0.19/0.28) [0.07, 0.35] ×1.44 | 0.160±0.010 (0.17/0.16) [0.05, 0.20] ×0.95 | 0.179±0.081 (0.15/0.25) [0.07, 0.44] ×1.71 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.276±0.028 (0.21/0.42) [0.10, 0.42] ×2.03 | 0.233±0.012 (0.22/0.26) [0.08, 0.28] ×1.21 | 0.140±0.078 (0.09/0.42) [0.03, 0.45] ×7.01 |
| nofill | trained:c07_p2_stack2 | argmax | 0.096±0.021 (0.08/0.11) [0.04, 0.14] ×1.38 | 0.114±0.037 (0.12/0.11) [0.04, 0.14] ×0.92 | 0.095±0.026 (0.08/0.16) [0.05, 0.39] ×2.14 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.117±0.027 (0.08/0.22) [0.05, 0.20] ×2.68 | 0.118±0.018 (0.12/0.12) [0.03, 0.16] ×1.08 | 0.089±0.054 (0.06/0.27) [0.02, 0.45] ×7.57 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.072±0.012 (0.05/0.13) [0.04, 0.10] ×2.44 | 0.103±0.033 (0.09/0.12) [0.03, 0.13] ×1.29 | 0.091±0.035 (0.07/0.19) [0.03, 0.30] ×3.15 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.076±0.012 (0.05/0.25) [0.04, 0.12] ×5.55 | 0.115±0.010 (0.08/0.19) [0.03, 0.17] ×2.24 | 0.080±0.045 (0.05/0.37) [0.01, 0.32] ×11.10 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.074±0.009 (0.05/0.12) [0.04, 0.09] ×2.24 | 0.153±0.035 (0.14/0.17) [0.04, 0.21] ×1.26 | 0.095±0.028 (0.08/0.18) [0.04, 0.34] ×3.05 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.074±0.012 (0.04/0.26) [0.05, 0.10] ×5.96 | 0.177±0.014 (0.13/0.29) [0.03, 0.28] ×2.26 | 0.083±0.042 (0.05/0.35) [0.01, 0.37] ×10.96 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.033±0.010 (0.04/0.03) [0.01, 0.12] ×0.59 | 0.085±0.005 (0.09/0.08) [0.02, 0.12] ×0.89 | 0.138±0.059 (0.11/0.20) [0.06, 0.38] ×1.88 |
| true | trained:c07_p2_stack2 (upper bound) | calibrated | 0.046±0.024 (0.05/0.04) [0.02, 0.16] ×0.69 | 0.112±0.021 (0.13/0.10) [0.02, 0.16] ×0.78 | 0.130±0.057 (0.08/0.38) [0.05, 0.37] ×5.63 |
| nofill | trained:c07_p2_stack2 | argmax | 0.016±0.002 (0.01/0.02) [0.01, 0.05] ×1.35 | 0.067±0.004 (0.05/0.09) [0.02, 0.09] ×1.58 | 0.080±0.001 (0.05/0.19) [0.04, 0.22] ×3.79 |
| nofill | trained:c07_p2_stack2 | calibrated | 0.025±0.009 (0.02/0.04) [0.02, 0.05] ×2.40 | 0.054±0.001 (0.05/0.07) [0.01, 0.08] ×1.40 | 0.071±0.017 (0.04/0.34) [0.03, 0.23] ×9.05 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.048±0.055 (0.04/0.06) [0.02, 0.06] ×1.63 | 0.054±0.009 (0.05/0.07) [0.03, 0.07] ×1.39 | 0.050±0.006 (0.03/0.17) [0.02, 0.16] ×5.96 |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.049±0.057 (0.03/0.11) [0.02, 0.08] ×3.15 | 0.057±0.003 (0.04/0.08) [0.02, 0.08] ×1.72 | 0.049±0.027 (0.03/0.35) [0.02, 0.13] ×17.43 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.032±0.032 (0.03/0.04) [0.02, 0.04] ×1.47 | 0.072±0.009 (0.06/0.09) [0.03, 0.09] ×1.36 | 0.082±0.016 (0.05/0.23) [0.03, 0.25] ×5.01 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.044±0.041 (0.03/0.09) [0.02, 0.06] ×3.17 | 0.076±0.006 (0.06/0.10) [0.03, 0.10] ×1.59 | 0.060±0.029 (0.03/0.38) [0.02, 0.16] ×15.01 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c07_p2_stack2 | 0.046 | 0.092 | 0.107 |
| nofill | trained:c07_p2_stack2 | 0.026 | 0.052 | 0.056 |
| gaussian | trained:c07_p2_stack2 | 0.028 | 0.056 | 0.046 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | 0.027 | 0.064 | 0.046 |
