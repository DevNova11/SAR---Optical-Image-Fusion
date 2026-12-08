# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: head:cc05_p2_storyholdout_s0, head:cc05_p2_storyholdout_s1, head:cc05_p2_storyholdout_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_cc05_p2_storyholdout.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.099±0.049 (0.06/0.33) [0.01, 0.19] ×7.76 | 0.174±0.045 (0.10/0.65) [0.05, 0.26] ×6.90 | 0.046±0.058 (0.05/0.13) [0.00, 0.18] ×14.13 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.132±0.069 (0.16/0.15) [0.00, 0.40] ×2.50 | 0.161±0.022 (0.16/0.17) [0.04, 0.23] ×1.13 | 0.122±0.008 (0.49/0.07) [0.00, 0.59] ×0.14 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.043±0.023 (0.03/0.06) [0.01, 0.08] ×1.81 | 0.127±0.012 (0.07/0.55) [0.02, 0.22] ×7.74 | 0.034±0.009 (0.02/0.34) [0.01, 0.06] ×20.48 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.012±0.015 (0.09/0.01) [0.00, 0.03] ×0.14 | 0.101±0.028 (0.15/0.15) [0.02, 0.20] ×1.71 | 0.046±0.004 (0.03/0.11) [0.01, 0.26] ×3.77 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.008±0.004 (0.01/0.03) [0.00, 0.02] ×5.17 | 0.103±0.001 (0.06/0.39) [0.03, 0.18] ×6.64 | 0.015±0.003 (0.01/0.14) [0.01, 0.04] ×17.60 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.005±0.006 (0.00/0.01) [0.00, 0.01] ×2.03 | 0.059±0.016 (0.06/0.07) [0.02, 0.11] ×1.17 | 0.016±0.014 (0.01/0.03) [0.00, 0.04] ×2.63 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.013±0.005 (0.01/0.03) [0.01, 0.02] ×4.59 | 0.116±0.012 (0.07/0.39) [0.04, 0.21] ×5.76 | 0.028±0.007 (0.01/0.35) [0.01, 0.04] ×22.94 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.005±0.005 (0.01/0.01) [0.00, 0.01] ×1.82 | 0.076±0.012 (0.10/0.07) [0.01, 0.13] ×0.97 | 0.034±0.008 (0.02/0.07) [0.00, 0.09] ×3.75 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.086±0.038 (0.06/0.22) [0.01, 0.18] ×5.23 | 0.157±0.036 (0.09/0.55) [0.04, 0.22] ×6.39 | 0.061±0.074 (0.04/0.26) [0.00, 0.18] ×19.76 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.101±0.047 (0.16/0.11) [0.01, 0.42] ×1.83 | 0.171±0.014 (0.19/0.16) [0.06, 0.21] ×0.86 | 0.220±0.031 (0.41/0.15) [0.01, 0.60] ×0.37 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.073±0.025 (0.05/0.16) [0.02, 0.17] ×3.93 | 0.141±0.023 (0.08/0.52) [0.03, 0.21] ×6.64 | 0.042±0.031 (0.02/0.35) [0.02, 0.13] ×22.54 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.085±0.034 (0.13/0.09) [0.01, 0.34] ×1.45 | 0.152±0.015 (0.17/0.16) [0.04, 0.20] ×1.07 | 0.111±0.007 (0.09/0.15) [0.02, 0.47] ×1.81 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.059±0.019 (0.04/0.15) [0.01, 0.16] ×4.61 | 0.133±0.021 (0.08/0.47) [0.04, 0.20] ×6.26 | 0.031±0.019 (0.02/0.27) [0.01, 0.11] ×21.25 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.074±0.032 (0.08/0.09) [0.01, 0.28] ×1.92 | 0.138±0.010 (0.15/0.13) [0.05, 0.17] ×0.86 | 0.117±0.033 (0.13/0.13) [0.00, 0.19] ×1.35 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.060±0.017 (0.04/0.15) [0.01, 0.16] ×4.48 | 0.137±0.018 (0.08/0.47) [0.04, 0.21] ×6.00 | 0.035±0.017 (0.02/0.35) [0.02, 0.11] ×23.52 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.074±0.028 (0.08/0.09) [0.01, 0.29] ×1.96 | 0.146±0.017 (0.16/0.14) [0.06, 0.18] ×0.87 | 0.102±0.021 (0.08/0.14) [0.01, 0.26] ×1.79 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.035 | [+0.008, +0.063] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.023 | [-0.015, +0.059] | 0.591 | 0.240 | 60% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.017 | [-0.004, +0.035] | 0.075 | 0.140 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.002 | [-0.000, +0.003] | 0.082 | 0.313 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.012 | [-0.009, +0.037] | 0.625 | 0.275 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.014 | [+0.001, +0.023] | 0.005 | 0.289 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.032 | [+0.007, +0.063] | 0.001 | 0.001 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.011 | [-0.045, +0.052] | 0.856 | 0.563 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.003 | [-0.011, +0.034] | 0.636 | 0.460 | 40% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.008 | [+0.001, +0.020] | 0.005 | 0.481 | 60% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.049 | [-0.007, +0.100] | 0.397 | 0.089 | 80% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.030 | [+0.011, +0.227] | 0.001 | 0.013 | 100% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.002 | [-0.002, +0.002] | 0.497 | 0.599 | 20% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.011 | [-0.008, +0.031] | 0.626 | 0.301 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.016 | [+0.000, +0.056] | 0.186 | 0.083 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.006 | [+0.000, +0.022] | 0.014 | 0.453 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.037 | [-0.015, +0.083] | 0.221 | 0.080 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.013 | [+0.007, +0.172] | 0.004 | 0.027 | 100% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | urban_gain | +0.008 | [-0.004, +0.136] | 0.378 | 0.337 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | forest_loss | +0.010 | [-0.024, +0.032] | 0.534 | 0.740 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | water_change | +0.069 | [-0.005, +0.180] | 0.136 | 0.014 | 60% of 5 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | urban_gain | +0.008 | [-0.004, +0.131] | 0.354 | 0.317 | 67% of 6 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | forest_loss | +0.007 | [-0.026, +0.037] | 0.622 | 0.860 | 67% of 6 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | water_change | +0.083 | [-0.002, +0.125] | 0.087 | 0.002 | 60% of 5 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | urban_gain | +0.007 | [-0.007, +0.165] | 0.611 | 0.536 | 67% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | forest_loss | +0.014 | [-0.011, +0.034] | 0.303 | 0.570 | 50% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | water_change | +0.080 | [+0.005, +0.355] | 0.001 | 0.001 | 100% of 4 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | urban_gain | +0.006 | [-0.011, +0.246] | 0.672 | 0.677 | 67% of 6 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | forest_loss | +0.021 | [-0.016, +0.074] | 0.345 | 0.458 | 50% of 6 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | water_change | +0.196 | [+0.003, +0.526] | 0.025 | 0.001 | 75% of 4 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.170±0.092 (0.10/0.68) [0.02, 0.28] ×10.35 | 0.236±0.044 (0.15/0.62) [0.04, 0.38] ×4.45 | 0.095±0.113 (0.13/0.18) [0.00, 0.37] ×8.04 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.278±0.150 (0.29/0.38) [0.02, 0.50] ×3.26 | 0.242±0.048 (0.31/0.20) [0.12, 0.27] ×0.64 | 0.224±0.030 (0.82/0.13) [0.00, 0.83] ×0.16 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.143±0.064 (0.09/0.46) [0.03, 0.26] ×7.07 | 0.205±0.019 (0.13/0.59) [0.04, 0.36] ×4.84 | 0.076±0.052 (0.05/0.34) [0.01, 0.27] ×11.00 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.234±0.115 (0.26/0.29) [0.03, 0.42] ×2.32 | 0.216±0.043 (0.26/0.20) [0.04, 0.28] ×0.95 | 0.145±0.005 (0.15/0.15) [0.03, 0.71] ×1.11 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.118±0.053 (0.07/0.42) [0.02, 0.25] ×8.19 | 0.202±0.016 (0.13/0.52) [0.04, 0.34] ×4.24 | 0.067±0.052 (0.05/0.20) [0.01, 0.30] ×7.96 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.202±0.109 (0.19/0.29) [0.02, 0.41] ×2.93 | 0.201±0.035 (0.28/0.16) [0.07, 0.23] ×0.59 | 0.189±0.013 (0.44/0.12) [0.00, 0.65] ×0.32 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.118±0.045 (0.07/0.43) [0.02, 0.25] ×8.05 | 0.212±0.011 (0.13/0.53) [0.04, 0.36] ×4.05 | 0.074±0.034 (0.04/0.35) [0.01, 0.29] ×10.49 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.199±0.099 (0.19/0.30) [0.02, 0.41] ×3.11 | 0.216±0.041 (0.29/0.17) [0.10, 0.24] ×0.61 | 0.144±0.016 (0.16/0.13) [0.02, 0.70] ×0.90 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.052±0.019 (0.04/0.11) [0.01, 0.13] ×4.12 | 0.128±0.031 (0.07/0.51) [0.04, 0.16] ×7.50 | 0.050±0.060 (0.03/0.36) [0.00, 0.11] ×34.77 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.048±0.021 (0.10/0.05) [0.00, 0.32] ×1.52 | 0.137±0.009 (0.14/0.14) [0.05, 0.17] ×0.99 | 0.216±0.032 (0.28/0.18) [0.01, 0.47] ×0.64 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.047±0.013 (0.04/0.09) [0.01, 0.12] ×3.25 | 0.115±0.021 (0.07/0.48) [0.03, 0.15] ×7.68 | 0.027±0.019 (0.01/0.36) [0.00, 0.08] ×37.32 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.044±0.017 (0.08/0.04) [0.01, 0.26] ×1.27 | 0.118±0.005 (0.12/0.13) [0.04, 0.15] ×1.14 | 0.086±0.008 (0.06/0.16) [0.01, 0.29] ×2.71 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.039±0.010 (0.03/0.09) [0.01, 0.11] ×3.83 | 0.109±0.021 (0.06/0.45) [0.03, 0.15] ×7.42 | 0.022±0.013 (0.01/0.35) [0.00, 0.06] ×38.27 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.040±0.017 (0.04/0.05) [0.01, 0.20] ×1.70 | 0.109±0.009 (0.11/0.11) [0.05, 0.14] ×1.02 | 0.081±0.027 (0.07/0.13) [0.01, 0.12] ×2.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.039±0.009 (0.03/0.09) [0.01, 0.11] ×3.71 | 0.110±0.018 (0.06/0.44) [0.03, 0.15] ×7.13 | 0.022±0.011 (0.01/0.36) [0.00, 0.06] ×40.22 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.040±0.014 (0.04/0.05) [0.01, 0.19] ×1.71 | 0.114±0.008 (0.12/0.11) [0.05, 0.15] ×1.02 | 0.076±0.021 (0.05/0.14) [0.00, 0.15] ×2.93 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.087±0.040 (0.06/0.20) [0.01, 0.21] ×4.78 | 0.177±0.050 (0.11/0.59) [0.04, 0.25] ×6.15 | 0.047±0.058 (0.04/0.14) [0.00, 0.16] ×14.52 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.092±0.044 (0.14/0.10) [0.00, 0.41] ×1.77 | 0.182±0.019 (0.19/0.17) [0.03, 0.24] ×0.92 | 0.112±0.014 (0.45/0.06) [0.00, 0.52] ×0.15 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.059±0.037 (0.04/0.15) [0.04, 0.13] ×4.73 | 0.120±0.001 (0.07/0.39) [0.02, 0.21] ×5.46 | 0.029±0.010 (0.02/0.35) [0.01, 0.07] ×24.44 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.039±0.039 (0.03/0.06) [0.03, 0.12] ×2.01 | 0.074±0.026 (0.07/0.08) [0.01, 0.12] ×1.10 | 0.039±0.010 (0.03/0.09) [0.02, 0.23] ×3.55 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.024±0.011 (0.01/0.14) [0.02, 0.06] ×9.68 | 0.075±0.012 (0.04/0.40) [0.02, 0.17] ×9.74 | 0.014±0.000 (0.01/0.15) [0.01, 0.05] ×21.13 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.023±0.007 (0.01/0.07) [0.01, 0.06] ×5.11 | 0.062±0.015 (0.05/0.10) [0.01, 0.12] ×2.12 | 0.035±0.019 (0.03/0.06) [0.00, 0.06] ×3.32 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.029±0.012 (0.02/0.16) [0.02, 0.07] ×10.00 | 0.071±0.010 (0.04/0.41) [0.02, 0.18] ×10.88 | 0.022±0.006 (0.01/0.24) [0.01, 0.05] ×21.71 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.026±0.009 (0.01/0.10) [0.02, 0.07] ×6.33 | 0.056±0.010 (0.04/0.11) [0.01, 0.12] ×2.98 | 0.041±0.007 (0.03/0.08) [0.02, 0.08] ×2.91 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.086±0.038 (0.06/0.22) [0.01, 0.18] ×5.23 | 0.157±0.036 (0.09/0.55) [0.04, 0.22] ×6.39 | 0.061±0.074 (0.04/0.26) [0.00, 0.18] ×19.76 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.101±0.047 (0.16/0.11) [0.01, 0.42] ×1.83 | 0.171±0.014 (0.19/0.16) [0.06, 0.21] ×0.86 | 0.220±0.031 (0.41/0.15) [0.01, 0.60] ×0.37 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.067±0.033 (0.04/0.18) [0.03, 0.13] ×5.19 | 0.130±0.013 (0.08/0.45) [0.03, 0.20] ×6.05 | 0.034±0.019 (0.02/0.40) [0.02, 0.14] ×26.81 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.060±0.030 (0.05/0.09) [0.02, 0.25] ×2.04 | 0.114±0.007 (0.12/0.11) [0.03, 0.15] ×0.98 | 0.090±0.008 (0.07/0.16) [0.02, 0.47] ×2.63 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.035±0.005 (0.02/0.17) [0.02, 0.08] ×8.51 | 0.101±0.012 (0.06/0.45) [0.03, 0.18] ×8.07 | 0.024±0.011 (0.01/0.27) [0.01, 0.11] ×24.33 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.037±0.005 (0.02/0.10) [0.01, 0.11] ×4.17 | 0.099±0.003 (0.08/0.12) [0.02, 0.14] ×1.43 | 0.092±0.036 (0.07/0.14) [0.01, 0.23] ×2.49 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.038±0.006 (0.02/0.19) [0.03, 0.09] ×8.71 | 0.097±0.009 (0.05/0.46) [0.03, 0.18] ×8.60 | 0.032±0.016 (0.02/0.33) [0.01, 0.12] ×24.74 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.038±0.004 (0.02/0.12) [0.02, 0.11] ×5.03 | 0.090±0.003 (0.07/0.13) [0.02, 0.14] ×1.89 | 0.094±0.013 (0.07/0.15) [0.02, 0.26] ×2.18 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.027 | [+0.017, +0.068] | 0.001 | 0.002 | 83% of 6 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.046 | [-0.003, +0.073] | 0.105 | 0.001 | 67% of 6 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.014 | [-0.011, +0.021] | 0.076 | 0.087 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.004 | [+0.001, +0.007] | 0.020 | 0.023 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | -0.004 | [-0.011, +0.017] | 0.556 | 0.342 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.008 | [+0.002, +0.011] | 0.005 | 0.217 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.023 | [+0.010, +0.066] | 0.001 | 0.002 | 83% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.050 | [+0.000, +0.081] | 0.050 | 0.001 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.006 | [-0.014, +0.016] | 0.116 | 0.062 | 60% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.014 | [-0.001, +0.091] | 0.070 | 0.220 | 60% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.011 | [-0.017, +0.024] | 0.764 | 0.428 | 33% of 6 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.013 | [+0.007, +0.167] | 0.001 | 0.351 | 100% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.003 | [-0.003, +0.007] | 0.451 | 0.297 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | -0.007 | [-0.015, +0.004] | 0.337 | 0.236 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.012 | [-0.001, +0.048] | 0.149 | 0.246 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.011 | [-0.007, +0.093] | 0.148 | 0.290 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.019 | [-0.011, +0.034] | 0.578 | 0.264 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.001 | [-0.017, +0.153] | 0.544 | 0.754 | 75% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | urban_gain | -0.001 | [-0.008, +0.025] | 0.929 | 0.896 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | forest_loss | -0.006 | [-0.040, +0.011] | 0.731 | 0.691 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | water_change | +0.066 | [+0.002, +0.169] | 0.005 | 0.002 | 80% of 5 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | urban_gain | +0.001 | [-0.008, +0.030] | 0.717 | 0.799 | 50% of 6 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | forest_loss | -0.001 | [-0.033, +0.019] | 0.946 | 0.912 | 50% of 6 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | water_change | +0.060 | [-0.000, +0.119] | 0.060 | 0.002 | 60% of 5 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | urban_gain | -0.003 | [-0.014, +0.145] | 0.925 | 0.823 | 67% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | forest_loss | -0.013 | [-0.053, +0.026] | 0.654 | 0.587 | 50% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | water_change | +0.059 | [+0.002, +0.329] | 0.001 | 0.002 | 100% of 4 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | urban_gain | +0.006 | [-0.011, +0.246] | 0.672 | 0.677 | 67% of 6 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | forest_loss | +0.021 | [-0.016, +0.074] | 0.345 | 0.458 | 50% of 6 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | water_change | +0.196 | [+0.003, +0.526] | 0.025 | 0.001 | 75% of 4 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.170±0.092 (0.10/0.68) [0.02, 0.28] ×10.35 | 0.236±0.044 (0.15/0.62) [0.04, 0.38] ×4.45 | 0.095±0.113 (0.13/0.18) [0.00, 0.37] ×8.04 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.278±0.150 (0.29/0.38) [0.02, 0.50] ×3.26 | 0.242±0.048 (0.31/0.20) [0.12, 0.27] ×0.64 | 0.224±0.030 (0.82/0.13) [0.00, 0.83] ×0.16 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.103±0.048 (0.07/0.39) [0.02, 0.21] ×8.12 | 0.198±0.021 (0.13/0.51) [0.04, 0.33] ×4.22 | 0.065±0.039 (0.04/0.41) [0.01, 0.28] ×13.65 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.124±0.036 (0.11/0.19) [0.02, 0.30] ×2.39 | 0.178±0.026 (0.25/0.15) [0.06, 0.21] ×0.67 | 0.129±0.009 (0.12/0.16) [0.03, 0.70] ×1.49 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.051±0.008 (0.03/0.41) [0.01, 0.13] ×15.74 | 0.151±0.018 (0.09/0.51) [0.03, 0.31] ×5.82 | 0.047±0.024 (0.03/0.21) [0.01, 0.33] ×9.75 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.073±0.005 (0.04/0.29) [0.02, 0.19] ×6.86 | 0.156±0.021 (0.16/0.16) [0.04, 0.21] ×1.03 | 0.134±0.052 (0.21/0.13) [0.00, 0.73] ×1.14 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.051±0.005 (0.03/0.42) [0.01, 0.13] ×15.64 | 0.146±0.014 (0.09/0.53) [0.03, 0.32] ×6.32 | 0.065±0.031 (0.04/0.32) [0.01, 0.35] ×11.03 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.066±0.005 (0.04/0.30) [0.02, 0.18] ×8.26 | 0.149±0.017 (0.13/0.17) [0.04, 0.23] ×1.35 | 0.148±0.014 (0.16/0.14) [0.03, 0.75] ×0.93 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.052±0.019 (0.04/0.11) [0.01, 0.13] ×4.12 | 0.128±0.031 (0.07/0.51) [0.04, 0.16] ×7.50 | 0.050±0.060 (0.03/0.36) [0.00, 0.11] ×34.77 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.048±0.021 (0.10/0.05) [0.00, 0.32] ×1.52 | 0.137±0.009 (0.14/0.14) [0.05, 0.17] ×0.99 | 0.216±0.032 (0.28/0.18) [0.01, 0.47] ×0.64 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.057±0.033 (0.04/0.14) [0.04, 0.10] ×4.55 | 0.103±0.009 (0.06/0.42) [0.03, 0.15] ×7.10 | 0.020±0.009 (0.01/0.40) [0.01, 0.08] ×43.66 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.045±0.034 (0.04/0.06) [0.02, 0.24] ×1.97 | 0.087±0.015 (0.08/0.09) [0.02, 0.12] ×1.16 | 0.065±0.009 (0.04/0.16) [0.01, 0.25] ×4.08 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.028±0.011 (0.02/0.12) [0.02, 0.05] ×6.94 | 0.082±0.009 (0.05/0.42) [0.02, 0.13] ×9.37 | 0.017±0.006 (0.01/0.34) [0.00, 0.06] ×43.01 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.024±0.005 (0.02/0.06) [0.01, 0.06] ×3.59 | 0.074±0.008 (0.06/0.10) [0.02, 0.11] ×1.66 | 0.070±0.028 (0.05/0.16) [0.01, 0.08] ×4.21 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.032±0.011 (0.02/0.14) [0.02, 0.06] ×7.20 | 0.078±0.006 (0.04/0.42) [0.02, 0.13] ×9.91 | 0.020±0.010 (0.01/0.34) [0.00, 0.06] ×42.28 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.027±0.006 (0.02/0.07) [0.02, 0.07] ×4.33 | 0.065±0.006 (0.05/0.10) [0.02, 0.10] ×2.20 | 0.066±0.013 (0.04/0.15) [0.01, 0.15] ×3.79 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.101±0.054 (0.07/0.29) [0.01, 0.23] ×6.64 | 0.165±0.044 (0.10/0.58) [0.04, 0.24] ×6.48 | 0.056±0.071 (0.04/0.21) [0.00, 0.17] ×21.24 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.118±0.068 (0.17/0.13) [0.00, 0.42] ×2.50 | 0.186±0.022 (0.21/0.17) [0.04, 0.24] ×0.85 | 0.153±0.032 (0.49/0.09) [0.01, 0.50] ×0.20 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.050±0.020 (0.05/0.05) [0.01, 0.10] ×1.17 | 0.126±0.030 (0.07/0.49) [0.02, 0.21] ×6.79 | 0.030±0.010 (0.02/0.40) [0.02, 0.05] ×27.86 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.017±0.017 (0.07/0.01) [0.00, 0.05] ×0.12 | 0.088±0.027 (0.15/0.11) [0.01, 0.15] ×1.38 | 0.052±0.004 (0.03/0.16) [0.03, 0.19] ×4.99 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.019±0.011 (0.01/0.04) [0.00, 0.04] ×2.88 | 0.091±0.006 (0.05/0.32) [0.03, 0.15] ×6.15 | 0.012±0.001 (0.01/0.20) [0.01, 0.02] ×32.18 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.010±0.008 (0.01/0.01) [0.00, 0.03] ×1.09 | 0.042±0.015 (0.04/0.06) [0.02, 0.06] ×1.52 | 0.014±0.002 (0.01/0.06) [0.00, 0.03] ×8.37 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.014±0.003 (0.01/0.02) [0.00, 0.02] ×2.21 | 0.110±0.014 (0.07/0.27) [0.03, 0.17] ×3.88 | 0.022±0.004 (0.01/0.35) [0.02, 0.03] ×31.57 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.006±0.003 (0.01/0.01) [0.00, 0.01] ×0.91 | 0.052±0.009 (0.09/0.04) [0.00, 0.07] ×0.52 | 0.047±0.008 (0.03/0.13) [0.02, 0.07] ×5.02 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.086±0.038 (0.06/0.22) [0.01, 0.18] ×5.23 | 0.157±0.036 (0.09/0.55) [0.04, 0.22] ×6.39 | 0.061±0.074 (0.04/0.26) [0.00, 0.18] ×19.76 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.101±0.047 (0.16/0.11) [0.01, 0.42] ×1.83 | 0.171±0.014 (0.19/0.16) [0.06, 0.21] ×0.86 | 0.220±0.031 (0.41/0.15) [0.01, 0.60] ×0.37 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.057±0.014 (0.04/0.08) [0.02, 0.12] ×2.03 | 0.131±0.022 (0.08/0.49) [0.03, 0.20] ×6.59 | 0.035±0.018 (0.02/0.37) [0.01, 0.10] ×23.78 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.054±0.006 (0.12/0.04) [0.01, 0.20] ×0.50 | 0.108±0.019 (0.13/0.12) [0.02, 0.15] ×1.21 | 0.089±0.008 (0.06/0.18) [0.03, 0.42] ×3.09 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.037±0.006 (0.02/0.07) [0.01, 0.08] ×2.95 | 0.109±0.011 (0.06/0.38) [0.04, 0.16] ×6.10 | 0.019±0.005 (0.01/0.25) [0.00, 0.07] ×26.23 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.041±0.007 (0.05/0.04) [0.01, 0.12] ×1.09 | 0.072±0.004 (0.07/0.08) [0.03, 0.09] ×1.26 | 0.046±0.013 (0.03/0.13) [0.00, 0.12] ×5.08 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.038±0.011 (0.03/0.06) [0.01, 0.07] ×2.55 | 0.124±0.013 (0.08/0.35) [0.04, 0.18] ×4.63 | 0.028±0.010 (0.01/0.34) [0.01, 0.08] ×25.85 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.041±0.011 (0.08/0.04) [0.01, 0.10] ×1.02 | 0.093±0.006 (0.13/0.08) [0.04, 0.10] ×0.65 | 0.084±0.015 (0.06/0.17) [0.02, 0.18] ×3.11 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.031 | [+0.006, +0.060] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.035 | [-0.014, +0.077] | 0.480 | 0.135 | 67% of 6 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.016 | [+0.004, +0.039] | 0.009 | 0.011 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | -0.006 | [-0.022, +0.001] | 0.247 | 0.222 | 20% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.018 | [-0.000, +0.046] | 0.057 | 0.094 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.010 | [+0.005, +0.014] | 0.005 | 0.045 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.037 | [+0.006, +0.081] | 0.001 | 0.001 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.016 | [-0.025, +0.057] | 0.837 | 0.416 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.006 | [-0.002, +0.031] | 0.179 | 0.032 | 60% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.007 | [-0.001, +0.027] | 0.162 | 0.112 | 40% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.049 | [-0.022, +0.092] | 0.605 | 0.222 | 60% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.038 | [+0.020, +0.156] | 0.001 | 0.005 | 100% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | -0.005 | [-0.015, -0.001] | 0.005 | 0.106 | 0% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.009 | [-0.024, +0.012] | 0.484 | 0.365 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.031 | [+0.011, +0.056] | 0.033 | 0.037 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.012 | [-0.000, +0.042] | 0.162 | 0.005 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.040 | [-0.013, +0.084] | 0.447 | 0.279 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.007 | [-0.005, +0.139] | 0.344 | 0.297 | 75% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | urban_gain | +0.002 | [-0.009, +0.029] | 0.771 | 0.754 | 17% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | forest_loss | -0.032 | [-0.083, +0.030] | 0.552 | 0.257 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | water_change | +0.055 | [+0.005, +0.118] | 0.033 | 0.001 | 60% of 5 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | urban_gain | +0.003 | [-0.009, +0.036] | 0.688 | 0.687 | 17% of 6 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | forest_loss | -0.036 | [-0.079, +0.018] | 0.363 | 0.087 | 17% of 6 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | water_change | +0.024 | [-0.001, +0.067] | 0.121 | 0.007 | 40% of 5 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | urban_gain | -0.003 | [-0.013, +0.085] | 0.804 | 0.881 | 17% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | forest_loss | -0.021 | [-0.054, +0.012] | 0.394 | 0.212 | 17% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | water_change | +0.058 | [+0.011, +0.320] | 0.001 | 0.001 | 100% of 4 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | urban_gain | +0.006 | [-0.011, +0.246] | 0.672 | 0.677 | 67% of 6 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | forest_loss | +0.021 | [-0.016, +0.074] | 0.345 | 0.458 | 50% of 6 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | water_change | +0.196 | [+0.003, +0.526] | 0.025 | 0.001 | 75% of 4 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.170±0.092 (0.10/0.68) [0.02, 0.28] ×10.35 | 0.236±0.044 (0.15/0.62) [0.04, 0.38] ×4.45 | 0.095±0.113 (0.13/0.18) [0.00, 0.37] ×8.04 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.278±0.150 (0.29/0.38) [0.02, 0.50] ×3.26 | 0.242±0.048 (0.31/0.20) [0.12, 0.27] ×0.64 | 0.224±0.030 (0.82/0.13) [0.00, 0.83] ×0.16 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.097±0.044 (0.07/0.22) [0.02, 0.18] ×4.41 | 0.197±0.029 (0.12/0.58) [0.03, 0.34] ×4.92 | 0.065±0.038 (0.04/0.34) [0.01, 0.23] ×11.68 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.129±0.054 (0.18/0.13) [0.02, 0.25] ×1.42 | 0.179±0.033 (0.22/0.18) [0.02, 0.23] ×1.00 | 0.134±0.005 (0.12/0.17) [0.01, 0.63] ×1.49 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.080±0.022 (0.05/0.21) [0.01, 0.18] ×5.06 | 0.144±0.016 (0.09/0.40) [0.03, 0.25] ×4.65 | 0.035±0.015 (0.02/0.19) [0.00, 0.16] ×11.00 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.113±0.043 (0.15/0.14) [0.01, 0.24] ×1.92 | 0.092±0.010 (0.09/0.10) [0.04, 0.12] ×1.08 | 0.074±0.012 (0.05/0.13) [0.00, 0.28] ×2.61 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.073±0.027 (0.05/0.17) [0.01, 0.14] ×4.68 | 0.187±0.016 (0.12/0.39) [0.02, 0.29] ×3.17 | 0.061±0.028 (0.03/0.32) [0.01, 0.20] ×11.41 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.111±0.046 (0.17/0.12) [0.01, 0.21] ×1.78 | 0.130±0.014 (0.21/0.09) [0.03, 0.17] ×0.45 | 0.136±0.007 (0.12/0.16) [0.01, 0.42] ×1.38 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.052±0.019 (0.04/0.11) [0.01, 0.13] ×4.12 | 0.128±0.031 (0.07/0.51) [0.04, 0.16] ×7.50 | 0.050±0.060 (0.03/0.36) [0.00, 0.11] ×34.77 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.048±0.021 (0.10/0.05) [0.00, 0.32] ×1.52 | 0.137±0.009 (0.14/0.14) [0.05, 0.17] ×0.99 | 0.216±0.032 (0.28/0.18) [0.01, 0.47] ×0.64 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.043±0.007 (0.04/0.05) [0.02, 0.09] ×1.52 | 0.104±0.019 (0.06/0.44) [0.02, 0.15] ×7.54 | 0.023±0.011 (0.01/0.40) [0.01, 0.06] ×39.28 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.032±0.005 (0.08/0.02) [0.01, 0.16] ×0.30 | 0.071±0.018 (0.08/0.09) [0.02, 0.10] ×1.33 | 0.065±0.010 (0.04/0.19) [0.02, 0.25] ×5.14 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.025±0.006 (0.02/0.04) [0.01, 0.05] ×2.50 | 0.096±0.017 (0.05/0.37) [0.04, 0.13] ×6.93 | 0.015±0.003 (0.01/0.33) [0.00, 0.04] ×45.75 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.023±0.005 (0.03/0.02) [0.01, 0.07] ×0.91 | 0.061±0.008 (0.05/0.07) [0.03, 0.08] ×1.36 | 0.030±0.007 (0.02/0.12) [0.01, 0.06] ×8.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.029±0.010 (0.02/0.04) [0.01, 0.05] ×2.09 | 0.102±0.020 (0.06/0.33) [0.05, 0.14] ×5.48 | 0.018±0.004 (0.01/0.37) [0.00, 0.04] ×44.34 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.024±0.007 (0.05/0.02) [0.01, 0.06] ×0.86 | 0.075±0.007 (0.09/0.07) [0.05, 0.08] ×0.77 | 0.058±0.015 (0.04/0.17) [0.00, 0.11] ×5.32 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.093±0.048 (0.07/0.24) [0.01, 0.20] ×6.10 | 0.166±0.041 (0.10/0.57) [0.04, 0.23] ×6.31 | 0.069±0.087 (0.05/0.25) [0.00, 0.29] ×17.95 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.107±0.057 (0.16/0.12) [0.01, 0.41] ×2.29 | 0.184±0.021 (0.21/0.17) [0.06, 0.23] ×0.83 | 0.236±0.022 (0.60/0.15) [0.01, 0.70] ×0.26 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.044±0.015 (0.03/0.08) [0.02, 0.06] ×2.77 | 0.115±0.025 (0.07/0.29) [0.02, 0.19] ×3.92 | 0.031±0.004 (0.02/0.45) [0.02, 0.17] ×28.60 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.034±0.016 (0.04/0.03) [0.01, 0.08] ×0.79 | 0.042±0.014 (0.06/0.03) [0.00, 0.06] ×0.60 | 0.070±0.014 (0.05/0.17) [0.01, 0.54] ×4.05 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.020±0.011 (0.01/0.09) [0.01, 0.02] ×7.74 | 0.058±0.015 (0.03/0.31) [0.02, 0.13] ×9.83 | 0.019±0.004 (0.01/0.27) [0.01, 0.08] ×28.02 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.020±0.012 (0.01/0.04) [0.01, 0.03] ×3.53 | 0.035±0.004 (0.02/0.07) [0.02, 0.05] ×2.64 | 0.042±0.013 (0.02/0.16) [0.00, 0.15] ×7.49 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.021±0.008 (0.01/0.09) [0.01, 0.03] ×7.17 | 0.066±0.016 (0.04/0.31) [0.02, 0.15] ×8.58 | 0.032±0.014 (0.02/0.35) [0.01, 0.13] ×24.84 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.020±0.007 (0.01/0.05) [0.01, 0.02] ×3.90 | 0.049±0.013 (0.04/0.08) [0.02, 0.08] ×1.98 | 0.080±0.007 (0.05/0.18) [0.01, 0.23] ×3.63 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.086±0.038 (0.06/0.22) [0.01, 0.18] ×5.23 | 0.157±0.036 (0.09/0.55) [0.04, 0.22] ×6.39 | 0.061±0.074 (0.04/0.26) [0.00, 0.18] ×19.76 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.101±0.047 (0.16/0.11) [0.01, 0.42] ×1.83 | 0.171±0.014 (0.19/0.16) [0.06, 0.21] ×0.86 | 0.220±0.031 (0.41/0.15) [0.01, 0.60] ×0.37 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.050±0.011 (0.04/0.09) [0.02, 0.08] ×2.64 | 0.117±0.019 (0.07/0.32) [0.02, 0.19] ×4.43 | 0.030±0.006 (0.02/0.44) [0.02, 0.13] ×29.25 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.049±0.014 (0.06/0.04) [0.02, 0.17] ×0.70 | 0.059±0.015 (0.08/0.05) [0.01, 0.08] ×0.67 | 0.072±0.014 (0.05/0.16) [0.01, 0.49] ×3.60 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.025±0.012 (0.01/0.10) [0.02, 0.03] ×6.46 | 0.067±0.013 (0.04/0.34) [0.02, 0.14] ×9.17 | 0.020±0.006 (0.01/0.28) [0.01, 0.08] ×28.60 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.028±0.014 (0.02/0.05) [0.01, 0.04] ×2.83 | 0.045±0.004 (0.03/0.07) [0.02, 0.06] ×2.30 | 0.045±0.014 (0.03/0.16) [0.00, 0.15] ×6.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.027±0.009 (0.02/0.09) [0.02, 0.03] ×6.01 | 0.075±0.014 (0.04/0.34) [0.02, 0.16] ×8.15 | 0.032±0.016 (0.02/0.35) [0.01, 0.11] ×25.80 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.028±0.009 (0.02/0.06) [0.01, 0.04] ×3.12 | 0.060±0.011 (0.05/0.09) [0.02, 0.09] ×1.79 | 0.083±0.007 (0.05/0.17) [0.01, 0.23] ×3.24 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.021 | [+0.006, +0.038] | 0.001 | 0.002 | 100% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.062 | [-0.005, +0.100] | 0.087 | 0.003 | 50% of 6 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.012 | [-0.006, +0.095] | 0.217 | 0.098 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.001 | [-0.002, +0.003] | 0.684 | 0.575 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.008 | [-0.002, +0.031] | 0.236 | 0.099 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.009 | [-0.000, +0.052] | 0.062 | 0.051 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.020 | [+0.006, +0.039] | 0.001 | 0.001 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.054 | [-0.002, +0.088] | 0.095 | 0.012 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.003 | [-0.007, +0.044] | 0.369 | 0.452 | 67% of 6 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.013 | [-0.004, +0.059] | 0.186 | 0.042 | 40% of 5 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.007 | [-0.018, +0.017] | 0.667 | 0.719 | 17% of 6 |
| nofill vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.027 | [-0.041, +0.406] | 0.313 | 0.178 | 100% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.001 | [-0.003, +0.004] | 0.816 | 0.687 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | +0.016 | [-0.001, +0.028] | 0.079 | 0.038 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | calibrated | hidden | water_change | +0.041 | [-0.016, +0.137] | 0.232 | 0.026 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | urban_gain | +0.012 | [-0.003, +0.061] | 0.184 | 0.068 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | forest_loss | -0.009 | [-0.026, -0.001] | 0.029 | 0.298 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | hidden | water_change | -0.014 | [-0.030, +0.322] | 0.824 | 0.426 | 75% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | urban_gain | +0.001 | [-0.008, +0.010] | 0.884 | 0.832 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | forest_loss | -0.013 | [-0.076, +0.017] | 0.573 | 0.435 | 17% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | whole | water_change | +0.056 | [-0.005, +0.159] | 0.164 | 0.006 | 40% of 5 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | urban_gain | +0.002 | [-0.009, +0.013] | 0.832 | 0.759 | 33% of 6 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | forest_loss | -0.021 | [-0.076, +0.013] | 0.420 | 0.136 | 33% of 6 |
| calibrated vs argmax | gaussian | head:cc05_p2_storyholdout | whole | water_change | +0.023 | [-0.007, +0.084] | 0.164 | 0.032 | 33% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | urban_gain | -0.001 | [-0.013, +0.099] | 0.876 | 0.997 | 17% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | forest_loss | -0.059 | [-0.112, -0.005] | 0.005 | 0.005 | 0% of 6 |
| calibrated vs argmax | nofill | head:cc05_p2_storyholdout | whole | water_change | +0.040 | [-0.006, +0.352] | 0.166 | 0.028 | 50% of 4 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | urban_gain | +0.006 | [-0.011, +0.246] | 0.672 | 0.677 | 67% of 6 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | forest_loss | +0.021 | [-0.016, +0.074] | 0.345 | 0.458 | 50% of 6 |
| calibrated vs argmax | true | head:cc05_p2_storyholdout | whole | water_change | +0.196 | [+0.003, +0.526] | 0.025 | 0.001 | 75% of 4 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.170±0.092 (0.10/0.68) [0.02, 0.28] ×10.35 | 0.236±0.044 (0.15/0.62) [0.04, 0.38] ×4.45 | 0.095±0.113 (0.13/0.18) [0.00, 0.37] ×8.04 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.278±0.150 (0.29/0.38) [0.02, 0.50] ×3.26 | 0.242±0.048 (0.31/0.20) [0.12, 0.27] ×0.64 | 0.224±0.030 (0.82/0.13) [0.00, 0.83] ×0.16 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.062±0.020 (0.04/0.18) [0.02, 0.10] ×5.32 | 0.171±0.026 (0.11/0.38) [0.02, 0.30] ×3.33 | 0.050±0.011 (0.03/0.39) [0.00, 0.26] ×14.76 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.106±0.043 (0.12/0.11) [0.03, 0.20] ×1.15 | 0.075±0.011 (0.13/0.06) [0.01, 0.09] ×0.54 | 0.097±0.022 (0.09/0.12) [0.00, 0.66] ×1.68 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.027±0.009 (0.01/0.20) [0.01, 0.04] ×13.38 | 0.079±0.024 (0.04/0.35) [0.02, 0.20] ×7.86 | 0.033±0.008 (0.02/0.21) [0.00, 0.16] ×12.68 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.044±0.021 (0.03/0.14) [0.01, 0.06] ×5.57 | 0.046±0.005 (0.03/0.08) [0.02, 0.06] ×2.34 | 0.054±0.011 (0.03/0.12) [0.00, 0.25] ×3.64 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.027±0.003 (0.01/0.18) [0.01, 0.04] ×12.26 | 0.097±0.028 (0.06/0.36) [0.01, 0.25] ×6.45 | 0.057±0.022 (0.03/0.34) [0.01, 0.23] ×12.54 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.039±0.008 (0.02/0.14) [0.01, 0.05] ×6.03 | 0.058±0.020 (0.05/0.08) [0.01, 0.10] ×1.68 | 0.098±0.009 (0.08/0.14) [0.02, 0.41] ×1.85 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.052±0.019 (0.04/0.11) [0.01, 0.13] ×4.12 | 0.128±0.031 (0.07/0.51) [0.04, 0.16] ×7.50 | 0.050±0.060 (0.03/0.36) [0.00, 0.11] ×34.77 |
| true | head:cc05_p2_storyholdout (upper bound) | calibrated | 0.048±0.021 (0.10/0.05) [0.00, 0.32] ×1.52 | 0.137±0.009 (0.14/0.14) [0.05, 0.17] ×0.99 | 0.216±0.032 (0.28/0.18) [0.01, 0.47] ×0.64 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.046±0.009 (0.04/0.07) [0.02, 0.07] ×2.05 | 0.095±0.017 (0.06/0.29) [0.03, 0.14] ×5.06 | 0.022±0.005 (0.01/0.50) [0.01, 0.08] ×47.80 |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.033±0.009 (0.05/0.03) [0.01, 0.14] ×0.60 | 0.050±0.016 (0.06/0.04) [0.01, 0.07] ×0.75 | 0.059±0.009 (0.04/0.20) [0.01, 0.31] ×6.06 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.024±0.013 (0.01/0.07) [0.01, 0.03] ×4.95 | 0.061±0.007 (0.03/0.33) [0.02, 0.11] ×9.93 | 0.016±0.005 (0.01/0.37) [0.00, 0.05] ×48.98 |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.021±0.011 (0.02/0.03) [0.01, 0.03] ×2.23 | 0.044±0.006 (0.03/0.07) [0.02, 0.06] ×2.28 | 0.040±0.015 (0.02/0.20) [0.00, 0.09] ×10.34 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.027±0.013 (0.02/0.08) [0.01, 0.03] ×4.65 | 0.065±0.007 (0.04/0.33) [0.03, 0.12] ×9.12 | 0.022±0.012 (0.01/0.38) [0.00, 0.06] ×42.79 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.023±0.010 (0.02/0.04) [0.01, 0.03] ×2.48 | 0.061±0.011 (0.05/0.09) [0.02, 0.08] ×1.85 | 0.074±0.006 (0.04/0.22) [0.00, 0.18] ×5.01 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | head:cc05_p2_storyholdout | 0.041 | 0.128 | 0.123 |
| nofill | head:cc05_p2_storyholdout | 0.022 | 0.083 | 0.027 |
| gaussian | head:cc05_p2_storyholdout | 0.015 | 0.055 | 0.015 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | 0.016 | 0.060 | 0.026 |
