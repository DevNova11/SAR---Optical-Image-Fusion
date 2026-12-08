# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c04_p2_temporal_s0, trained:c04_p2_temporal_s1, trained:c04_p2_temporal_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.128±0.021 (0.10/0.19) [0.01, 0.19] ×2.04 | 0.132±0.019 (0.11/0.18) [0.00, 0.31] ×1.80 | 0.224±0.035 (0.38/0.17) [0.00, 0.79] ×0.51 |
| nofill | trained:c04_p2_temporal | argmax | 0.065±0.031 (0.06/0.08) [0.01, 0.09] ×1.39 | 0.089±0.021 (0.06/0.17) [0.00, 0.14] ×2.89 | 0.066±0.025 (0.07/0.07) [0.01, 0.17] ×1.16 |
| gaussian | trained:c04_p2_temporal | argmax | 0.031±0.010 (0.04/0.02) [0.00, 0.04] ×0.55 | 0.066±0.010 (0.05/0.10) [0.00, 0.09] ×2.10 | 0.102±0.035 (0.07/0.21) [0.00, 0.15] ×3.38 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.021±0.010 (0.03/0.02) [0.00, 0.03] ×0.46 | 0.089±0.009 (0.07/0.13) [0.00, 0.12] ×1.96 | 0.127±0.023 (0.09/0.21) [0.00, 0.22] ×2.44 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.124±0.025 (0.09/0.19) [0.02, 0.17] ×2.04 | 0.112±0.005 (0.09/0.16) [0.00, 0.15] ×1.88 | 0.367±0.036 (0.44/0.32) [0.07, 0.68] ×0.78 |
| nofill | trained:c04_p2_temporal | argmax | 0.106±0.030 (0.08/0.15) [0.02, 0.13] ×1.80 | 0.101±0.006 (0.07/0.16) [0.00, 0.13] ×2.15 | 0.293±0.044 (0.31/0.29) [0.05, 0.54] ×1.00 |
| gaussian | trained:c04_p2_temporal | argmax | 0.101±0.020 (0.09/0.12) [0.02, 0.12] ×1.43 | 0.096±0.002 (0.07/0.14) [0.00, 0.12] ×1.94 | 0.253±0.054 (0.21/0.34) [0.04, 0.39] ×1.73 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.100±0.018 (0.09/0.12) [0.02, 0.12] ×1.41 | 0.101±0.004 (0.08/0.15) [0.00, 0.13] ×1.91 | 0.283±0.034 (0.25/0.34) [0.05, 0.47] ×1.41 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.032 | [-0.004, +0.055] | 0.079 | 0.070 | 100% of 4 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.022 | [+0.000, +0.061] | 0.105 | 0.358 | 67% of 3 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | -0.033 | [-0.039, +0.022] | 0.199 | 0.152 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | -0.010 | [-0.025, -0.000] | 0.010 | 0.008 | 0% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.021 | [+0.000, +0.030] | 0.105 | 0.006 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.028 | [+0.000, +0.070] | 0.010 | 0.001 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.042 | [+0.010, +0.065] | 0.001 | 0.009 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.002 | [-0.017, +0.046] | 0.993 | 0.975 | 33% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | water_change | -0.061 | [-0.082, +0.009] | 0.113 | 0.013 | 50% of 4 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.137±0.034 (0.11/0.17) [0.02, 0.19] ×1.58 | 0.149±0.010 (0.12/0.21) [0.01, 0.22] ×1.81 | 0.148±0.019 (0.16/0.14) [0.01, 0.75] ×0.97 |
| nofill | trained:c04_p2_temporal | argmax | 0.112±0.038 (0.10/0.13) [0.02, 0.15] ×1.47 | 0.134±0.014 (0.10/0.21) [0.00, 0.18] ×2.12 | 0.078±0.008 (0.07/0.09) [0.01, 0.31] ×1.45 |
| gaussian | trained:c04_p2_temporal | argmax | 0.094±0.015 (0.09/0.10) [0.02, 0.12] ×1.21 | 0.110±0.014 (0.09/0.16) [0.00, 0.12] ×1.81 | 0.091±0.015 (0.07/0.15) [0.01, 0.22] ×2.27 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.091±0.014 (0.09/0.10) [0.02, 0.12] ×1.17 | 0.120±0.014 (0.10/0.17) [0.00, 0.13] ×1.75 | 0.102±0.008 (0.08/0.15) [0.01, 0.30] ×1.88 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.109±0.023 (0.08/0.19) [0.02, 0.15] ×2.45 | 0.094±0.009 (0.07/0.14) [0.00, 0.13] ×1.92 | 0.385±0.043 (0.43/0.36) [0.06, 0.67] ×0.88 |
| nofill | trained:c04_p2_temporal | argmax | 0.094±0.029 (0.07/0.15) [0.02, 0.12] ×2.21 | 0.084±0.007 (0.06/0.13) [0.00, 0.11] ×2.17 | 0.318±0.053 (0.31/0.34) [0.05, 0.56] ×1.14 |
| gaussian | trained:c04_p2_temporal | argmax | 0.097±0.026 (0.08/0.13) [0.02, 0.12] ×1.74 | 0.089±0.008 (0.07/0.13) [0.00, 0.12] ×2.01 | 0.280±0.058 (0.23/0.37) [0.04, 0.43] ×1.73 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.099±0.023 (0.08/0.13) [0.02, 0.12] ×1.70 | 0.092±0.011 (0.07/0.14) [0.00, 0.12] ×1.99 | 0.314±0.038 (0.27/0.38) [0.05, 0.51] ×1.42 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.146±0.031 (0.11/0.24) [0.01, 0.22] ×2.38 | 0.117±0.019 (0.09/0.18) [0.00, 0.14] ×2.17 | 0.345±0.036 (0.48/0.28) [0.00, 0.78] ×0.62 |
| nofill | trained:c04_p2_temporal | argmax | 0.070±0.011 (0.05/0.15) [0.00, 0.10] ×3.45 | 0.057±0.010 (0.04/0.09) [0.00, 0.08] ×2.26 | 0.190±0.008 (0.18/0.20) [0.00, 0.40] ×1.10 |
| gaussian | trained:c04_p2_temporal | argmax | 0.025±0.002 (0.01/0.11) [0.00, 0.04] ×7.58 | 0.031±0.004 (0.02/0.09) [0.00, 0.03] ×4.69 | 0.110±0.024 (0.08/0.21) [0.00, 0.15] ×3.06 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.021±0.002 (0.01/0.10) [0.00, 0.03] ×8.69 | 0.043±0.005 (0.03/0.13) [0.00, 0.06] ×5.21 | 0.140±0.013 (0.10/0.23) [0.00, 0.21] ×2.31 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.124±0.025 (0.09/0.19) [0.02, 0.17] ×2.04 | 0.112±0.005 (0.09/0.16) [0.00, 0.15] ×1.88 | 0.367±0.036 (0.44/0.32) [0.07, 0.68] ×0.78 |
| nofill | trained:c04_p2_temporal | argmax | 0.080±0.003 (0.06/0.14) [0.01, 0.10] ×2.58 | 0.083±0.010 (0.06/0.12) [0.00, 0.12] ×1.93 | 0.271±0.018 (0.27/0.28) [0.04, 0.49] ×1.06 |
| gaussian | trained:c04_p2_temporal | argmax | 0.042±0.007 (0.03/0.12) [0.01, 0.07] ×4.74 | 0.061±0.009 (0.04/0.12) [0.00, 0.07] ×2.96 | 0.186±0.042 (0.14/0.29) [0.03, 0.26] ×2.20 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.037±0.004 (0.02/0.12) [0.01, 0.07] ×5.28 | 0.067±0.007 (0.04/0.14) [0.00, 0.07] ×3.18 | 0.217±0.024 (0.18/0.30) [0.04, 0.32] ×1.76 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.045 | [+0.001, +0.057] | 0.040 | 0.005 | 75% of 4 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.026 | [+0.003, +0.045] | 0.001 | 0.080 | 100% of 3 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.084 | [-0.000, +0.255] | 0.138 | 0.061 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | -0.004 | [-0.009, +0.002] | 0.226 | 0.013 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.012 | [-0.002, +0.022] | 0.629 | 0.023 | 33% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.033 | [-0.000, +0.063] | 0.107 | 0.001 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.049 | [+0.001, +0.065] | 0.040 | 0.003 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.014 | [-0.005, +0.047] | 0.539 | 0.436 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | water_change | +0.052 | [-0.010, +0.192] | 0.527 | 0.282 | 75% of 4 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.137±0.034 (0.11/0.17) [0.02, 0.19] ×1.58 | 0.149±0.010 (0.12/0.21) [0.01, 0.22] ×1.81 | 0.148±0.019 (0.16/0.14) [0.01, 0.75] ×0.97 |
| nofill | trained:c04_p2_temporal | argmax | 0.099±0.013 (0.08/0.14) [0.02, 0.13] ×1.92 | 0.114±0.027 (0.09/0.16) [0.01, 0.16] ×1.73 | 0.069±0.005 (0.06/0.09) [0.01, 0.21] ×1.50 |
| gaussian | trained:c04_p2_temporal | argmax | 0.052±0.003 (0.04/0.10) [0.01, 0.07] ×2.86 | 0.067±0.016 (0.05/0.12) [0.00, 0.07] ×2.79 | 0.047±0.005 (0.03/0.08) [0.00, 0.11] ×2.63 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.046±0.003 (0.03/0.10) [0.01, 0.06] ×3.32 | 0.075±0.018 (0.05/0.15) [0.00, 0.08] ×3.03 | 0.057±0.005 (0.04/0.09) [0.00, 0.11] ×2.16 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.109±0.023 (0.08/0.19) [0.02, 0.15] ×2.45 | 0.094±0.009 (0.07/0.14) [0.00, 0.13] ×1.92 | 0.385±0.043 (0.43/0.36) [0.06, 0.67] ×0.88 |
| nofill | trained:c04_p2_temporal | argmax | 0.065±0.005 (0.04/0.14) [0.01, 0.09] ×3.18 | 0.069±0.003 (0.05/0.11) [0.00, 0.11] ×2.04 | 0.293±0.021 (0.27/0.32) [0.04, 0.52] ×1.22 |
| gaussian | trained:c04_p2_temporal | argmax | 0.037±0.009 (0.02/0.13) [0.00, 0.07] ×6.19 | 0.059±0.007 (0.04/0.12) [0.00, 0.08] ×3.05 | 0.210±0.042 (0.16/0.33) [0.03, 0.31] ×2.26 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.033±0.006 (0.02/0.13) [0.01, 0.07] ×6.81 | 0.063±0.003 (0.04/0.13) [0.00, 0.07] ×3.26 | 0.246±0.024 (0.20/0.34) [0.04, 0.38] ×1.81 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c04_p2_temporal | 0.096 | 0.071 | 0.351 |
| nofill | trained:c04_p2_temporal | 0.038 | 0.052 | 0.214 |
| gaussian | trained:c04_p2_temporal | 0.020 | 0.039 | 0.131 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | 0.019 | 0.040 | 0.176 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c04_p2_temporal_s0 | 0.28 (0.065, 0.021) | 0.14 (0.102, 0.045) | 0.35 (0.262, 0.135) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c04_p2_temporal_s1 | 0.11 (0.051, 0.018) | 0.21 (0.085, 0.037) | 0.40 (0.295, 0.181) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c04_p2_temporal_s2 | 0.29 (0.057, 0.019) | 0.15 (0.085, 0.034) | 0.36 (0.307, 0.238) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c04_p2_temporal_s0 | 0.29 (0.068, 0.022) | 0.15 (0.106, 0.047) | 0.34 (0.254, 0.131) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c04_p2_temporal_s1 | 0.12 (0.051, 0.018) | 0.16 (0.089, 0.039) | 0.40 (0.285, 0.172) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c04_p2_temporal_s2 | 0.29 (0.057, 0.019) | 0.14 (0.087, 0.035) | 0.36 (0.308, 0.220) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c04_p2_temporal_s0 | 0.27 (0.064, 0.021) | 0.17 (0.104, 0.046) | 0.34 (0.245, 0.128) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c04_p2_temporal_s1 | 0.10 (0.051, 0.018) | 0.17 (0.089, 0.039) | 0.40 (0.288, 0.162) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c04_p2_temporal_s2 | 0.29 (0.057, 0.019) | 0.16 (0.088, 0.035) | 0.44 (0.301, 0.217) |
| gaussian|trained:c04_p2_temporal_s0 | 0.33 (0.070, 0.023) | 0.15 (0.103, 0.048) | 0.35 (0.198, 0.096) |
| gaussian|trained:c04_p2_temporal_s1 | 0.11 (0.052, 0.018) | 0.17 (0.084, 0.038) | 0.41 (0.255, 0.126) |
| gaussian|trained:c04_p2_temporal_s2 | 0.23 (0.057, 0.019) | 0.14 (0.081, 0.032) | 0.45 (0.278, 0.172) |
| nofill|trained:c04_p2_temporal_s0 | 0.37 (0.105, 0.047) | 0.17 (0.110, 0.059) | 0.34 (0.299, 0.193) |
| nofill|trained:c04_p2_temporal_s1 | 0.30 (0.084, 0.029) | 0.21 (0.102, 0.047) | 0.35 (0.336, 0.182) |
| nofill|trained:c04_p2_temporal_s2 | 0.29 (0.114, 0.039) | 0.12 (0.096, 0.049) | 0.18 (0.343, 0.266) |
| true|trained:c04_p2_temporal_s0 | 0.52 (0.184, 0.112) | 0.20 (0.147, 0.081) | 0.30 (0.435, 0.307) |
| true|trained:c04_p2_temporal_s1 | 0.36 (0.124, 0.054) | 0.21 (0.120, 0.055) | 0.39 (0.433, 0.302) |
| true|trained:c04_p2_temporal_s2 | 0.40 (0.202, 0.122) | 0.20 (0.133, 0.076) | 0.24 (0.458, 0.443) |
