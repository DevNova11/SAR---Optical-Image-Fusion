# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c05_p2_storyholdout_s0, trained:c05_p2_storyholdout_s1, trained:c05_p2_storyholdout_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_c05_p2_storyholdout.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.119±0.012 (0.08/0.25) [0.02, 0.30] ×3.22 | 0.172±0.001 (0.12/0.30) [0.03, 0.25] ×2.47 | 0.514±0.051 (0.40/0.75) [0.40, 0.52] ×1.93 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.147±0.008 (0.14/0.15) [0.02, 0.36] ×1.10 | 0.162±0.005 (0.11/0.34) [0.04, 0.25] ×3.26 | 0.617±0.031 (0.56/0.70) [0.53, 0.62] ×1.25 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.024±0.005 (0.02/0.05) [0.01, 0.06] ×3.16 | 0.086±0.028 (0.05/0.24) [0.01, 0.19] ×4.25 | 0.067±0.011 (0.04/0.55) [0.02, 0.32] ×15.37 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.015±0.008 (0.01/0.03) [0.01, 0.06] ×2.34 | 0.076±0.008 (0.04/0.29) [0.01, 0.19] ×6.38 | 0.063±0.009 (0.03/0.41) [0.02, 0.35] ×12.33 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.006±0.006 (0.00/0.01) [0.00, 0.03] ×2.32 | 0.098±0.041 (0.07/0.18) [0.01, 0.16] ×2.29 | 0.079±0.013 (0.04/0.45) [0.05, 0.10] ×10.45 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.004±0.004 (0.00/0.01) [0.00, 0.02] ×2.23 | 0.093±0.036 (0.06/0.21) [0.02, 0.17] ×3.00 | 0.073±0.026 (0.04/0.29) [0.05, 0.10] ×6.48 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.012±0.005 (0.01/0.01) [0.00, 0.05] ×1.31 | 0.114±0.040 (0.09/0.18) [0.01, 0.18] ×1.88 | 0.086±0.006 (0.05/0.46) [0.08, 0.18] ×9.61 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.009±0.003 (0.01/0.01) [0.00, 0.04] ×1.34 | 0.113±0.029 (0.08/0.25) [0.02, 0.20] ×3.07 | 0.084±0.009 (0.05/0.36) [0.07, 0.18] ×7.67 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.101±0.006 (0.07/0.17) [0.02, 0.29] ×2.30 | 0.160±0.006 (0.12/0.26) [0.05, 0.22] ×2.24 | 0.411±0.065 (0.29/0.73) [0.38, 0.47] ×2.65 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.117±0.007 (0.14/0.10) [0.02, 0.38] ×0.76 | 0.165±0.004 (0.12/0.31) [0.05, 0.23] ×2.85 | 0.523±0.023 (0.42/0.68) [0.49, 0.63] ×1.61 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.075±0.008 (0.05/0.12) [0.02, 0.22] ×2.28 | 0.129±0.001 (0.09/0.24) [0.04, 0.19] ×2.71 | 0.143±0.021 (0.08/0.65) [0.11, 0.43] ×8.30 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.087±0.010 (0.07/0.11) [0.02, 0.26] ×1.56 | 0.129±0.004 (0.08/0.33) [0.03, 0.21] ×4.10 | 0.152±0.024 (0.09/0.53) [0.11, 0.53] ×6.17 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.073±0.005 (0.05/0.11) [0.01, 0.25] ×2.05 | 0.141±0.004 (0.10/0.22) [0.05, 0.19] ×2.14 | 0.170±0.013 (0.10/0.61) [0.15, 0.30] ×6.24 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.082±0.006 (0.06/0.11) [0.02, 0.28] ×1.75 | 0.145±0.004 (0.10/0.30) [0.04, 0.21] ×3.11 | 0.205±0.004 (0.13/0.47) [0.17, 0.37] ×3.60 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.079±0.003 (0.06/0.11) [0.01, 0.26] ×1.83 | 0.146±0.002 (0.11/0.22) [0.05, 0.19] ×2.02 | 0.180±0.016 (0.11/0.61) [0.15, 0.35] ×5.88 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.088±0.002 (0.07/0.12) [0.02, 0.28] ×1.63 | 0.152±0.007 (0.10/0.35) [0.05, 0.22] ×3.62 | 0.202±0.010 (0.13/0.53) [0.16, 0.42] ×4.22 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.019 | [+0.001, +0.041] | 0.022 | 0.001 | 67% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.016 | [-0.048, +0.035] | 0.736 | 0.373 | 60% of 5 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | -0.013 | [-0.033, +0.226] | 0.403 | 0.073 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.006 | [+0.000, +0.029] | 0.022 | 0.012 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.017 | [-0.002, +0.026] | 0.291 | 0.019 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.007 | [-0.004, +0.082] | 0.342 | 0.369 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.013 | [-0.016, +0.029] | 0.479 | 0.059 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.033 | [-0.069, +0.020] | 0.724 | 0.114 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | water_change | -0.019 | [-0.090, +0.145] | 0.172 | 0.031 | 50% of 4 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.015 | [-0.001, +0.040] | 0.092 | 0.002 | 80% of 5 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | -0.025 | [-0.053, +0.031] | 0.521 | 0.180 | 33% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | water_change | -0.017 | [-0.079, +0.292] | 0.403 | 0.096 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.005 | [-0.000, +0.023] | 0.096 | 0.053 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | +0.018 | [-0.007, +0.028] | 0.316 | 0.027 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | water_change | +0.006 | [-0.003, +0.125] | 0.491 | 0.485 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.010 | [-0.016, +0.027] | 0.432 | 0.063 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | -0.043 | [-0.076, +0.007] | 0.245 | 0.039 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | water_change | -0.023 | [-0.098, +0.167] | 0.144 | 0.005 | 25% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | urban_gain | +0.009 | [+0.005, +0.038] | 0.001 | 0.019 | 83% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | forest_loss | +0.007 | [-0.009, +0.028] | 0.323 | 0.344 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | water_change | +0.023 | [+0.014, +0.072] | 0.033 | 0.002 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | urban_gain | +0.009 | [+0.004, +0.046] | 0.001 | 0.009 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | forest_loss | +0.005 | [-0.008, +0.024] | 0.359 | 0.393 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | water_change | +0.035 | [+0.019, +0.151] | 0.029 | 0.005 | 75% of 4 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | urban_gain | +0.011 | [+0.003, +0.045] | 0.003 | 0.009 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | forest_loss | +0.000 | [-0.008, +0.024] | 0.672 | 0.852 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | water_change | +0.008 | [+0.004, +0.109] | 0.033 | 0.016 | 60% of 5 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | urban_gain | +0.017 | [-0.001, +0.121] | 0.112 | 0.198 | 67% of 6 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | forest_loss | +0.003 | [-0.010, +0.022] | 0.498 | 0.595 | 67% of 6 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | water_change | +0.119 | [+0.107, +0.164] | 0.001 | 0.001 | 100% of 4 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.195±0.021 (0.12/0.56) [0.05, 0.40] ×4.79 | 0.246±0.017 (0.19/0.34) [0.06, 0.31] ×1.80 | 0.552±0.115 (0.44/0.79) [0.17, 0.75] ×1.94 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.266±0.008 (0.20/0.38) [0.06, 0.47] ×1.87 | 0.251±0.020 (0.20/0.41) [0.07, 0.34] ×2.39 | 0.674±0.041 (0.62/0.74) [0.29, 0.80] ×1.21 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.149±0.023 (0.09/0.39) [0.04, 0.30] ×4.26 | 0.190±0.011 (0.14/0.32) [0.04, 0.29] ×2.34 | 0.190±0.007 (0.11/0.67) [0.03, 0.70] ×6.03 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.188±0.039 (0.13/0.36) [0.06, 0.33] ×3.06 | 0.183±0.015 (0.12/0.43) [0.03, 0.31] ×3.72 | 0.198±0.017 (0.12/0.53) [0.03, 0.72] ×4.44 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.145±0.011 (0.09/0.36) [0.03, 0.33] ×4.00 | 0.212±0.013 (0.17/0.28) [0.05, 0.27] ×1.64 | 0.221±0.036 (0.14/0.59) [0.06, 0.71] ×4.41 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.167±0.023 (0.11/0.37) [0.05, 0.34] ×3.47 | 0.214±0.002 (0.16/0.37) [0.05, 0.30] ×2.49 | 0.252±0.023 (0.18/0.46) [0.08, 0.74] ×2.61 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.161±0.011 (0.10/0.36) [0.04, 0.34] ×3.51 | 0.220±0.008 (0.18/0.28) [0.06, 0.28] ×1.56 | 0.218±0.027 (0.14/0.57) [0.06, 0.71] ×4.30 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.183±0.013 (0.12/0.38) [0.06, 0.34] ×3.16 | 0.223±0.006 (0.16/0.43) [0.05, 0.31] ×2.91 | 0.243±0.020 (0.16/0.49) [0.07, 0.74] ×3.06 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.058±0.002 (0.05/0.08) [0.01, 0.20] ×1.76 | 0.121±0.002 (0.09/0.21) [0.03, 0.16] ×2.49 | 0.298±0.033 (0.19/0.67) [0.24, 0.48] ×3.54 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.057±0.004 (0.08/0.04) [0.01, 0.28] ×0.52 | 0.124±0.005 (0.09/0.26) [0.04, 0.18] ×3.11 | 0.386±0.012 (0.28/0.60) [0.31, 0.61] ×2.13 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.045±0.004 (0.04/0.06) [0.01, 0.16] ×1.85 | 0.098±0.005 (0.07/0.19) [0.03, 0.14] ×2.93 | 0.108±0.028 (0.06/0.63) [0.08, 0.26] ×11.20 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.048±0.002 (0.05/0.05) [0.01, 0.20] ×1.24 | 0.102±0.003 (0.06/0.27) [0.03, 0.16] ×4.32 | 0.118±0.029 (0.07/0.53) [0.09, 0.36] ×8.37 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.043±0.005 (0.04/0.06) [0.01, 0.19] ×1.63 | 0.109±0.003 (0.08/0.19) [0.03, 0.15] ×2.42 | 0.134±0.013 (0.07/0.64) [0.11, 0.22] ×8.58 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.047±0.005 (0.04/0.06) [0.01, 0.22] ×1.37 | 0.114±0.006 (0.08/0.26) [0.03, 0.16] ×3.46 | 0.167±0.020 (0.10/0.49) [0.13, 0.39] ×4.88 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.047±0.003 (0.04/0.06) [0.01, 0.19] ×1.46 | 0.113±0.004 (0.08/0.19) [0.03, 0.15] ×2.29 | 0.151±0.011 (0.08/0.67) [0.11, 0.30] ×7.90 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.051±0.003 (0.05/0.06) [0.01, 0.22] ×1.29 | 0.120±0.010 (0.08/0.31) [0.04, 0.17] ×4.03 | 0.171±0.008 (0.10/0.57) [0.13, 0.34] ×5.71 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.096±0.009 (0.07/0.15) [0.01, 0.32] ×2.14 | 0.175±0.012 (0.13/0.27) [0.03, 0.25] ×2.15 | 0.500±0.083 (0.38/0.74) [0.37, 0.50] ×2.03 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.103±0.010 (0.12/0.09) [0.01, 0.38] ×0.81 | 0.175±0.008 (0.13/0.33) [0.04, 0.26] ×2.80 | 0.612±0.034 (0.55/0.69) [0.46, 0.62] ×1.26 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.077±0.006 (0.04/0.35) [0.02, 0.16] ×8.08 | 0.062±0.019 (0.03/0.29) [0.01, 0.16] ×8.45 | 0.052±0.024 (0.03/0.41) [0.03, 0.19] ×15.83 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.080±0.008 (0.04/0.36) [0.02, 0.17] ×8.02 | 0.057±0.020 (0.03/0.38) [0.01, 0.16] ×11.75 | 0.049±0.024 (0.03/0.30) [0.03, 0.23] ×11.46 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.022±0.005 (0.01/0.10) [0.01, 0.06] ×8.43 | 0.082±0.010 (0.05/0.31) [0.01, 0.18] ×6.70 | 0.061±0.019 (0.03/0.37) [0.05, 0.10] ×11.71 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.024±0.005 (0.01/0.12) [0.02, 0.06] ×9.02 | 0.067±0.008 (0.04/0.39) [0.01, 0.18] ×10.30 | 0.050±0.019 (0.03/0.18) [0.04, 0.11] ×6.69 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.025±0.005 (0.01/0.11) [0.01, 0.06] ×8.13 | 0.084±0.010 (0.05/0.33) [0.01, 0.20] ×6.93 | 0.079±0.008 (0.04/0.46) [0.07, 0.11] ×10.69 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.027±0.007 (0.02/0.13) [0.02, 0.06] ×8.80 | 0.070±0.008 (0.04/0.45) [0.01, 0.18] ×12.09 | 0.067±0.013 (0.04/0.30) [0.06, 0.12] ×7.65 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.101±0.006 (0.07/0.17) [0.02, 0.29] ×2.30 | 0.160±0.006 (0.12/0.26) [0.05, 0.22] ×2.24 | 0.411±0.065 (0.29/0.73) [0.38, 0.47] ×2.65 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.117±0.007 (0.14/0.10) [0.02, 0.38] ×0.76 | 0.165±0.004 (0.12/0.31) [0.05, 0.23] ×2.85 | 0.523±0.023 (0.42/0.68) [0.49, 0.63] ×1.61 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.082±0.007 (0.05/0.30) [0.03, 0.13] ×6.27 | 0.084±0.016 (0.05/0.26) [0.02, 0.17] ×5.28 | 0.081±0.026 (0.04/0.51) [0.06, 0.38] ×12.06 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.087±0.008 (0.05/0.30) [0.03, 0.15] ×5.87 | 0.082±0.017 (0.05/0.36) [0.02, 0.17] ×7.51 | 0.086±0.026 (0.05/0.40) [0.07, 0.49] ×8.50 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.036±0.004 (0.02/0.13) [0.01, 0.08] ×6.52 | 0.103±0.013 (0.06/0.28) [0.02, 0.18] ×4.44 | 0.096±0.019 (0.05/0.48) [0.07, 0.25] ×9.25 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.038±0.005 (0.02/0.14) [0.02, 0.08] ×6.69 | 0.091±0.009 (0.05/0.36) [0.02, 0.18] ×6.83 | 0.104±0.027 (0.06/0.31) [0.07, 0.27] ×5.17 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.039±0.005 (0.02/0.14) [0.02, 0.09] ×6.31 | 0.104±0.011 (0.06/0.29) [0.02, 0.19] ×4.55 | 0.114±0.008 (0.06/0.55) [0.09, 0.27] ×8.55 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.041±0.006 (0.02/0.16) [0.03, 0.09] ×6.59 | 0.094±0.009 (0.05/0.43) [0.02, 0.18] ×8.09 | 0.117±0.009 (0.07/0.40) [0.08, 0.30] ×5.91 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.056 | [-0.000, +0.131] | 0.058 | 0.008 | 67% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.020 | [-0.048, -0.001] | 0.024 | 0.069 | 33% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | -0.009 | [-0.035, +0.092] | 0.172 | 0.019 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.003 | [+0.001, +0.006] | 0.001 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.002 | [-0.004, +0.013] | 0.546 | 0.472 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.021 | [-0.016, +0.052] | 0.144 | 0.060 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.052 | [-0.002, +0.124] | 0.107 | 0.017 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.022 | [-0.052, -0.002] | 0.007 | 0.050 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | water_change | -0.030 | [-0.084, +0.108] | 0.172 | 0.001 | 50% of 4 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.057 | [-0.001, +0.133] | 0.092 | 0.012 | 67% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | -0.009 | [-0.044, +0.005] | 0.294 | 0.127 | 67% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | water_change | +0.001 | [-0.081, +0.171] | 0.889 | 0.968 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.004 | [+0.001, +0.007] | 0.005 | 0.001 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | +0.001 | [-0.010, +0.010] | 0.866 | 0.794 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | water_change | +0.022 | [+0.001, +0.023] | 0.001 | 0.036 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.053 | [-0.003, +0.127] | 0.181 | 0.031 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | -0.010 | [-0.036, +0.001] | 0.167 | 0.109 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | water_change | -0.020 | [-0.084, +0.151] | 0.144 | 0.005 | 25% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | urban_gain | +0.003 | [-0.003, +0.010] | 0.566 | 0.421 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | forest_loss | -0.009 | [-0.014, +0.002] | 0.126 | 0.087 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | water_change | +0.003 | [-0.006, +0.038] | 0.713 | 0.681 | 40% of 5 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | urban_gain | +0.002 | [-0.004, +0.009] | 0.620 | 0.511 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | forest_loss | -0.009 | [-0.013, +0.003] | 0.136 | 0.043 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | water_change | +0.006 | [-0.007, +0.101] | 0.554 | 0.458 | 50% of 4 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | urban_gain | +0.005 | [-0.005, +0.018] | 0.595 | 0.406 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | forest_loss | +0.001 | [-0.004, +0.008] | 0.420 | 0.782 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | water_change | +0.005 | [-0.001, +0.105] | 0.164 | 0.232 | 40% of 5 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | urban_gain | +0.017 | [-0.001, +0.121] | 0.112 | 0.198 | 67% of 6 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | forest_loss | +0.003 | [-0.010, +0.022] | 0.498 | 0.595 | 67% of 6 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | water_change | +0.119 | [+0.107, +0.164] | 0.001 | 0.001 | 100% of 4 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.195±0.021 (0.12/0.56) [0.05, 0.40] ×4.79 | 0.246±0.017 (0.19/0.34) [0.06, 0.31] ×1.80 | 0.552±0.115 (0.44/0.79) [0.17, 0.75] ×1.94 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.266±0.008 (0.20/0.38) [0.06, 0.47] ×1.87 | 0.251±0.020 (0.20/0.41) [0.07, 0.34] ×2.39 | 0.674±0.041 (0.62/0.74) [0.29, 0.80] ×1.21 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.072±0.006 (0.04/0.40) [0.03, 0.16] ×10.16 | 0.127±0.028 (0.08/0.33) [0.03, 0.25] ×4.22 | 0.129±0.028 (0.07/0.57) [0.02, 0.69] ×7.83 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.073±0.002 (0.04/0.39) [0.03, 0.17] ×9.61 | 0.121±0.020 (0.07/0.44) [0.03, 0.26] ×6.12 | 0.151±0.032 (0.09/0.45) [0.02, 0.71] ×5.12 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.062±0.006 (0.03/0.39) [0.02, 0.14] ×11.80 | 0.151±0.018 (0.10/0.35) [0.03, 0.27] ×3.72 | 0.153±0.013 (0.09/0.51) [0.05, 0.71] ×5.77 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.062±0.004 (0.03/0.41) [0.03, 0.14] ×12.18 | 0.129±0.007 (0.08/0.44) [0.03, 0.27] ×5.73 | 0.177±0.036 (0.12/0.34) [0.06, 0.71] ×3.05 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.066±0.006 (0.04/0.40) [0.03, 0.15] ×11.10 | 0.156±0.017 (0.10/0.37) [0.03, 0.28] ×3.76 | 0.174±0.017 (0.10/0.56) [0.05, 0.71] ×5.50 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.067±0.004 (0.04/0.42) [0.03, 0.15] ×11.68 | 0.133±0.013 (0.08/0.51) [0.02, 0.27] ×6.78 | 0.198±0.023 (0.13/0.44) [0.06, 0.74] ×3.51 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.058±0.002 (0.05/0.08) [0.01, 0.20] ×1.76 | 0.121±0.002 (0.09/0.21) [0.03, 0.16] ×2.49 | 0.298±0.033 (0.19/0.67) [0.24, 0.48] ×3.54 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.057±0.004 (0.08/0.04) [0.01, 0.28] ×0.52 | 0.124±0.005 (0.09/0.26) [0.04, 0.18] ×3.11 | 0.386±0.012 (0.28/0.60) [0.31, 0.61] ×2.13 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.085±0.012 (0.05/0.28) [0.02, 0.14] ×5.43 | 0.065±0.011 (0.04/0.22) [0.02, 0.12] ×5.89 | 0.051±0.022 (0.03/0.44) [0.03, 0.20] ×17.47 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.093±0.012 (0.06/0.28) [0.02, 0.16] ×5.06 | 0.065±0.016 (0.04/0.31) [0.02, 0.13] ×8.32 | 0.050±0.021 (0.03/0.33) [0.03, 0.29] ×12.83 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.024±0.004 (0.01/0.08) [0.01, 0.06] ×5.37 | 0.080±0.010 (0.05/0.23) [0.02, 0.14] ×4.86 | 0.062±0.022 (0.03/0.44) [0.03, 0.13] ×13.71 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.027±0.006 (0.02/0.09) [0.02, 0.05] ×5.50 | 0.074±0.009 (0.04/0.32) [0.02, 0.15] ×7.46 | 0.063±0.028 (0.04/0.27) [0.03, 0.24] ×7.89 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.027±0.005 (0.02/0.08) [0.01, 0.06] ×5.27 | 0.080±0.009 (0.05/0.24) [0.02, 0.14] ×5.01 | 0.078±0.010 (0.04/0.52) [0.05, 0.21] ×12.47 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.030±0.008 (0.02/0.10) [0.02, 0.06] ×5.49 | 0.076±0.009 (0.04/0.38) [0.02, 0.14] ×8.84 | 0.072±0.010 (0.04/0.36) [0.04, 0.23] ×8.98 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.113±0.008 (0.08/0.22) [0.02, 0.33] ×2.83 | 0.171±0.008 (0.13/0.26) [0.05, 0.23] ×2.08 | 0.435±0.078 (0.32/0.72) [0.40, 0.51] ×2.39 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.140±0.008 (0.14/0.14) [0.02, 0.40] ×0.99 | 0.173±0.002 (0.13/0.32) [0.06, 0.24] ×2.67 | 0.550±0.028 (0.47/0.67) [0.48, 0.62] ×1.43 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.019±0.005 (0.01/0.03) [0.00, 0.05] ×2.33 | 0.084±0.028 (0.06/0.19) [0.01, 0.17] ×3.28 | 0.038±0.008 (0.02/0.52) [0.03, 0.35] ×27.47 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.012±0.007 (0.01/0.02) [0.00, 0.04] ×1.78 | 0.076±0.015 (0.05/0.24) [0.01, 0.18] ×5.18 | 0.039±0.011 (0.02/0.41) [0.03, 0.36] ×22.00 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.007±0.004 (0.01/0.01) [0.00, 0.04] ×1.62 | 0.100±0.061 (0.07/0.17) [0.02, 0.15] ×2.12 | 0.033±0.007 (0.02/0.43) [0.02, 0.06] ×25.03 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.005±0.004 (0.00/0.01) [0.00, 0.03] ×1.59 | 0.087±0.056 (0.06/0.20) [0.02, 0.15] ×2.84 | 0.032±0.010 (0.02/0.28) [0.02, 0.06] ×15.44 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.008±0.003 (0.01/0.01) [0.00, 0.04] ×1.01 | 0.104±0.059 (0.09/0.13) [0.02, 0.15] ×1.28 | 0.048±0.007 (0.02/0.49) [0.04, 0.12] ×19.85 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.007±0.003 (0.01/0.01) [0.00, 0.04] ×1.04 | 0.108±0.054 (0.08/0.19) [0.03, 0.17] ×2.09 | 0.047±0.008 (0.03/0.39) [0.04, 0.11] ×15.45 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.101±0.006 (0.07/0.17) [0.02, 0.29] ×2.30 | 0.160±0.006 (0.12/0.26) [0.05, 0.22] ×2.24 | 0.411±0.065 (0.29/0.73) [0.38, 0.47] ×2.65 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.117±0.007 (0.14/0.10) [0.02, 0.38] ×0.76 | 0.165±0.004 (0.12/0.31) [0.05, 0.23] ×2.85 | 0.523±0.023 (0.42/0.68) [0.49, 0.63] ×1.61 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.042±0.006 (0.03/0.06) [0.01, 0.11] ×1.98 | 0.105±0.009 (0.07/0.21) [0.02, 0.17] ×2.97 | 0.070±0.015 (0.04/0.62) [0.03, 0.42] ×17.23 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.042±0.005 (0.04/0.05) [0.01, 0.11] ×1.43 | 0.098±0.011 (0.06/0.28) [0.02, 0.19] ×4.62 | 0.077±0.024 (0.04/0.51) [0.03, 0.53] ×13.50 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.038±0.005 (0.03/0.05) [0.01, 0.16] ×1.52 | 0.119±0.028 (0.09/0.20) [0.04, 0.17] ×2.19 | 0.068±0.006 (0.04/0.57) [0.03, 0.15] ×15.81 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.039±0.008 (0.03/0.05) [0.01, 0.17] ×1.38 | 0.113±0.031 (0.08/0.25) [0.03, 0.17] ×3.05 | 0.080±0.000 (0.04/0.43) [0.03, 0.17] ×9.62 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.043±0.005 (0.04/0.05) [0.01, 0.17] ×1.17 | 0.125±0.022 (0.10/0.17) [0.04, 0.17] ×1.65 | 0.088±0.007 (0.05/0.60) [0.07, 0.22] ×12.80 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.045±0.006 (0.04/0.05) [0.01, 0.17] ×1.09 | 0.132±0.025 (0.09/0.27) [0.04, 0.19] ×2.84 | 0.096±0.011 (0.05/0.51) [0.07, 0.25] ×9.71 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.012 | [-0.006, +0.026] | 0.376 | 0.020 | 80% of 5 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.022 | [-0.043, +0.027] | 0.585 | 0.156 | 50% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.004 | [+0.001, +0.291] | 0.005 | 0.627 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.001 | [-0.004, +0.002] | 0.727 | 0.395 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.005 | [-0.012, +0.030] | 0.586 | 0.619 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.014 | [+0.002, +0.093] | 0.005 | 0.001 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.011 | [-0.005, +0.025] | 0.308 | 0.027 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.027 | [-0.056, +0.019] | 0.517 | 0.157 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | water_change | -0.011 | [-0.087, +0.258] | 0.452 | 0.099 | 40% of 5 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.009 | [-0.005, +0.018] | 0.426 | 0.024 | 60% of 5 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | -0.025 | [-0.041, +0.039] | 0.538 | 0.182 | 50% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | water_change | +0.002 | [-0.005, +0.302] | 0.287 | 0.805 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.002 | [+0.000, +0.005] | 0.018 | 0.021 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | +0.021 | [+0.007, +0.037] | 0.001 | 0.007 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | water_change | +0.013 | [+0.004, +0.082] | 0.005 | 0.007 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.007 | [-0.009, +0.015] | 0.530 | 0.071 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | -0.045 | [-0.065, +0.015] | 0.304 | 0.030 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | water_change | -0.011 | [-0.083, +0.270] | 0.326 | 0.094 | 40% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | urban_gain | +0.002 | [-0.000, +0.012] | 0.061 | 0.386 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | forest_loss | +0.010 | [-0.010, +0.029] | 0.262 | 0.186 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | water_change | +0.007 | [-0.004, +0.031] | 0.141 | 0.046 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | urban_gain | +0.001 | [-0.001, +0.014] | 0.225 | 0.676 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | forest_loss | -0.001 | [-0.012, +0.014] | 0.833 | 0.953 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | water_change | +0.013 | [+0.003, +0.048] | 0.036 | 0.034 | 60% of 5 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | urban_gain | -0.000 | [-0.002, +0.006] | 0.820 | 0.990 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | forest_loss | -0.007 | [-0.014, +0.024] | 0.636 | 0.378 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | water_change | +0.002 | [+0.000, +0.107] | 0.043 | 0.168 | 60% of 5 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | urban_gain | +0.017 | [-0.001, +0.121] | 0.112 | 0.198 | 67% of 6 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | forest_loss | +0.003 | [-0.010, +0.022] | 0.498 | 0.595 | 67% of 6 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | water_change | +0.119 | [+0.107, +0.164] | 0.001 | 0.001 | 100% of 4 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.195±0.021 (0.12/0.56) [0.05, 0.40] ×4.79 | 0.246±0.017 (0.19/0.34) [0.06, 0.31] ×1.80 | 0.552±0.115 (0.44/0.79) [0.17, 0.75] ×1.94 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.266±0.008 (0.20/0.38) [0.06, 0.47] ×1.87 | 0.251±0.020 (0.20/0.41) [0.07, 0.34] ×2.39 | 0.674±0.041 (0.62/0.74) [0.29, 0.80] ×1.21 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.087±0.019 (0.06/0.19) [0.03, 0.18] ×3.53 | 0.163±0.014 (0.12/0.28) [0.03, 0.25] ×2.46 | 0.118±0.015 (0.07/0.67) [0.00, 0.69] ×10.45 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.098±0.019 (0.07/0.17) [0.04, 0.18] ×2.58 | 0.144±0.014 (0.09/0.37) [0.02, 0.28] ×4.13 | 0.134±0.038 (0.08/0.55) [0.00, 0.71] ×7.87 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.086±0.006 (0.06/0.15) [0.02, 0.22] ×2.61 | 0.181±0.047 (0.14/0.26) [0.03, 0.24] ×1.82 | 0.111±0.004 (0.06/0.59) [0.01, 0.25] ×9.63 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.095±0.007 (0.07/0.15) [0.03, 0.22] ×2.23 | 0.166±0.044 (0.12/0.32) [0.03, 0.26] ×2.55 | 0.133±0.017 (0.08/0.46) [0.01, 0.28] ×6.01 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.096±0.012 (0.07/0.15) [0.03, 0.22] ×2.15 | 0.198±0.043 (0.18/0.24) [0.04, 0.25] ×1.36 | 0.134±0.008 (0.08/0.59) [0.02, 0.35] ×7.75 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.105±0.009 (0.08/0.15) [0.04, 0.22] ×1.95 | 0.195±0.033 (0.15/0.34) [0.02, 0.28] ×2.31 | 0.149±0.020 (0.09/0.50) [0.01, 0.37] ×5.88 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.058±0.002 (0.05/0.08) [0.01, 0.20] ×1.76 | 0.121±0.002 (0.09/0.21) [0.03, 0.16] ×2.49 | 0.298±0.033 (0.19/0.67) [0.24, 0.48] ×3.54 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.057±0.004 (0.08/0.04) [0.01, 0.28] ×0.52 | 0.124±0.005 (0.09/0.26) [0.04, 0.18] ×3.11 | 0.386±0.012 (0.28/0.60) [0.31, 0.61] ×2.13 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.025±0.003 (0.02/0.03) [0.01, 0.08] ×1.64 | 0.078±0.009 (0.05/0.17) [0.01, 0.13] ×3.26 | 0.044±0.012 (0.02/0.56) [0.03, 0.25] ×25.92 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.022±0.002 (0.02/0.02) [0.01, 0.08] ×1.18 | 0.075±0.011 (0.05/0.23) [0.01, 0.14] ×4.90 | 0.046±0.014 (0.02/0.45) [0.03, 0.35] ×20.72 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.022±0.007 (0.02/0.02) [0.00, 0.12] ×1.29 | 0.090±0.020 (0.06/0.16) [0.03, 0.12] ×2.40 | 0.044±0.005 (0.02/0.53) [0.03, 0.09] ×23.73 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.021±0.008 (0.02/0.02) [0.00, 0.13] ×1.19 | 0.089±0.024 (0.06/0.21) [0.03, 0.13] ×3.34 | 0.050±0.003 (0.03/0.38) [0.03, 0.11] ×14.24 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.025±0.006 (0.03/0.02) [0.00, 0.12] ×0.95 | 0.090±0.015 (0.07/0.13) [0.03, 0.12] ×1.82 | 0.062±0.007 (0.03/0.63) [0.04, 0.17] ×19.26 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.025±0.006 (0.03/0.02) [0.01, 0.13] ×0.91 | 0.103±0.023 (0.07/0.23) [0.03, 0.15] ×3.14 | 0.066±0.009 (0.04/0.51) [0.04, 0.19] ×14.60 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.104±0.007 (0.07/0.19) [0.02, 0.31] ×2.56 | 0.168±0.007 (0.13/0.26) [0.06, 0.22] ×2.08 | 0.460±0.077 (0.34/0.74) [0.41, 0.67] ×2.31 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.124±0.007 (0.13/0.12) [0.02, 0.39] ×0.89 | 0.172±0.003 (0.13/0.31) [0.06, 0.23] ×2.66 | 0.578±0.032 (0.50/0.69) [0.52, 0.72] ×1.40 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.050±0.002 (0.03/0.24) [0.01, 0.12] ×8.74 | 0.055±0.021 (0.03/0.25) [0.01, 0.13] ×8.05 | 0.048±0.013 (0.03/0.45) [0.02, 0.45] ×18.42 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.053±0.003 (0.03/0.24) [0.01, 0.13] ×7.92 | 0.050±0.021 (0.03/0.30) [0.01, 0.13] ×10.33 | 0.057±0.020 (0.03/0.33) [0.03, 0.47] ×11.92 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.016±0.004 (0.01/0.07) [0.01, 0.02] ×7.86 | 0.074±0.022 (0.04/0.32) [0.01, 0.16] ×7.70 | 0.046±0.009 (0.02/0.52) [0.02, 0.12] ×21.75 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.017±0.005 (0.01/0.08) [0.01, 0.02] ×8.07 | 0.059±0.021 (0.03/0.36) [0.02, 0.14] ×10.19 | 0.051±0.010 (0.03/0.33) [0.01, 0.10] ×11.69 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.018±0.003 (0.01/0.07) [0.01, 0.03] ×7.07 | 0.084±0.025 (0.05/0.31) [0.02, 0.17] ×6.26 | 0.059±0.004 (0.03/0.53) [0.04, 0.19] ×17.02 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.022±0.005 (0.01/0.09) [0.01, 0.03] ×7.35 | 0.076±0.016 (0.04/0.44) [0.02, 0.17] ×10.39 | 0.063±0.006 (0.03/0.42) [0.04, 0.19] ×12.20 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.101±0.006 (0.07/0.17) [0.02, 0.29] ×2.30 | 0.160±0.006 (0.12/0.26) [0.05, 0.22] ×2.24 | 0.411±0.065 (0.29/0.73) [0.38, 0.47] ×2.65 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.117±0.007 (0.14/0.10) [0.02, 0.38] ×0.76 | 0.165±0.004 (0.12/0.31) [0.05, 0.23] ×2.85 | 0.523±0.023 (0.42/0.68) [0.49, 0.63] ×1.61 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.052±0.002 (0.03/0.21) [0.02, 0.11] ×7.02 | 0.062±0.017 (0.04/0.25) [0.01, 0.14] ×7.06 | 0.057±0.014 (0.03/0.48) [0.03, 0.34] ×16.53 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.056±0.003 (0.03/0.20) [0.02, 0.12] ×6.25 | 0.059±0.019 (0.03/0.32) [0.01, 0.14] ×9.21 | 0.069±0.024 (0.04/0.37) [0.04, 0.43] ×10.64 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.021±0.004 (0.01/0.08) [0.02, 0.03] ×6.36 | 0.080±0.018 (0.05/0.31) [0.02, 0.16] ×6.77 | 0.054±0.009 (0.03/0.54) [0.02, 0.12] ×19.40 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.023±0.005 (0.01/0.09) [0.02, 0.03] ×6.44 | 0.068±0.018 (0.04/0.36) [0.02, 0.15] ×9.10 | 0.063±0.008 (0.03/0.36) [0.02, 0.11] ×10.41 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.024±0.003 (0.01/0.08) [0.02, 0.03] ×5.75 | 0.089±0.021 (0.05/0.30) [0.02, 0.17] ×5.61 | 0.068±0.003 (0.04/0.55) [0.05, 0.19] ×15.32 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.028±0.005 (0.02/0.10) [0.02, 0.04] ×5.91 | 0.083±0.014 (0.05/0.44) [0.02, 0.17] ×9.43 | 0.075±0.006 (0.04/0.44) [0.05, 0.21] ×10.88 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.034 | [-0.000, +0.104] | 0.063 | 0.018 | 67% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.020 | [-0.051, +0.002] | 0.068 | 0.029 | 33% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.001 | [-0.003, +0.335] | 0.709 | 0.959 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.003 | [-0.000, +0.007] | 0.072 | 0.027 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.010 | [+0.003, +0.021] | 0.010 | 0.007 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.014 | [+0.002, +0.095] | 0.005 | 0.003 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.031 | [-0.001, +0.097] | 0.064 | 0.087 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.030 | [-0.065, -0.006] | 0.005 | 0.001 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | water_change | -0.013 | [-0.085, +0.273] | 0.211 | 0.014 | 40% of 5 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.035 | [-0.002, +0.109] | 0.141 | 0.071 | 67% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | -0.010 | [-0.038, +0.012] | 0.305 | 0.106 | 33% of 6 |
| nofill vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | water_change | +0.000 | [-0.007, +0.368] | 0.851 | 0.953 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.004 | [-0.001, +0.011] | 0.153 | 0.003 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | +0.014 | [+0.001, +0.032] | 0.035 | 0.002 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | calibrated | hidden | water_change | +0.012 | [+0.001, +0.089] | 0.016 | 0.007 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | urban_gain | +0.031 | [-0.001, +0.099] | 0.529 | 0.226 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | forest_loss | -0.024 | [-0.052, -0.006] | 0.002 | 0.001 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | hidden | water_change | -0.012 | [-0.068, +0.288] | 0.219 | 0.132 | 40% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | urban_gain | +0.003 | [-0.000, +0.009] | 0.337 | 0.079 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | forest_loss | -0.004 | [-0.016, +0.005] | 0.751 | 0.502 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | whole | water_change | +0.006 | [-0.002, +0.017] | 0.153 | 0.014 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | urban_gain | +0.002 | [-0.000, +0.005] | 0.320 | 0.108 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | forest_loss | -0.009 | [-0.019, +0.005] | 0.534 | 0.253 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c05_p2_storyholdout | whole | water_change | +0.010 | [-0.015, +0.024] | 0.186 | 0.044 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | urban_gain | +0.003 | [-0.002, +0.011] | 0.671 | 0.495 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | forest_loss | +0.000 | [-0.004, +0.005] | 0.783 | 0.887 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c05_p2_storyholdout | whole | water_change | +0.008 | [+0.003, +0.095] | 0.033 | 0.076 | 60% of 5 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | urban_gain | +0.017 | [-0.001, +0.121] | 0.112 | 0.198 | 67% of 6 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | forest_loss | +0.003 | [-0.010, +0.022] | 0.498 | 0.595 | 67% of 6 |
| calibrated vs argmax | true | trained:c05_p2_storyholdout | whole | water_change | +0.119 | [+0.107, +0.164] | 0.001 | 0.001 | 100% of 4 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.195±0.021 (0.12/0.56) [0.05, 0.40] ×4.79 | 0.246±0.017 (0.19/0.34) [0.06, 0.31] ×1.80 | 0.552±0.115 (0.44/0.79) [0.17, 0.75] ×1.94 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.266±0.008 (0.20/0.38) [0.06, 0.47] ×1.87 | 0.251±0.020 (0.20/0.41) [0.07, 0.34] ×2.39 | 0.674±0.041 (0.62/0.74) [0.29, 0.80] ×1.21 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.032±0.006 (0.02/0.22) [0.02, 0.04] ×12.76 | 0.084±0.031 (0.05/0.29) [0.01, 0.21] ×5.90 | 0.089±0.016 (0.05/0.52) [0.00, 0.57] ×10.87 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.029±0.005 (0.02/0.19) [0.02, 0.04] ×11.80 | 0.077±0.032 (0.04/0.38) [0.01, 0.21] ×8.13 | 0.111±0.036 (0.07/0.41) [0.00, 0.58] ×6.94 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.029±0.002 (0.02/0.19) [0.03, 0.04] ×12.18 | 0.104±0.031 (0.06/0.40) [0.01, 0.23] ×6.55 | 0.084±0.006 (0.05/0.53) [0.01, 0.21] ×11.61 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.031±0.001 (0.02/0.20) [0.03, 0.04] ×12.42 | 0.078±0.031 (0.04/0.40) [0.02, 0.20] ×8.63 | 0.086±0.019 (0.05/0.36) [0.01, 0.18] ×7.02 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.032±0.001 (0.02/0.19) [0.03, 0.04] ×11.10 | 0.122±0.036 (0.07/0.38) [0.01, 0.26] ×5.12 | 0.099±0.006 (0.05/0.52) [0.01, 0.32] ×9.56 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.033±0.001 (0.02/0.20) [0.03, 0.05] ×11.44 | 0.104±0.022 (0.06/0.52) [0.02, 0.25] ×8.59 | 0.100±0.006 (0.06/0.42) [0.01, 0.32] ×7.43 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.058±0.002 (0.05/0.08) [0.01, 0.20] ×1.76 | 0.121±0.002 (0.09/0.21) [0.03, 0.16] ×2.49 | 0.298±0.033 (0.19/0.67) [0.24, 0.48] ×3.54 |
| true | trained:c05_p2_storyholdout (upper bound) | calibrated | 0.057±0.004 (0.08/0.04) [0.01, 0.28] ×0.52 | 0.124±0.005 (0.09/0.26) [0.04, 0.18] ×3.11 | 0.386±0.012 (0.28/0.60) [0.31, 0.61] ×2.13 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.061±0.003 (0.04/0.21) [0.02, 0.13] ×5.77 | 0.052±0.013 (0.03/0.23) [0.01, 0.11] ×7.72 | 0.037±0.012 (0.02/0.44) [0.03, 0.20] ×23.79 |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.068±0.005 (0.04/0.20) [0.02, 0.14] ×5.05 | 0.050±0.013 (0.03/0.28) [0.01, 0.11] ×9.82 | 0.042±0.014 (0.02/0.31) [0.03, 0.30] ×15.39 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.018±0.007 (0.01/0.05) [0.01, 0.02] ×5.09 | 0.066±0.011 (0.04/0.26) [0.02, 0.12] ×6.90 | 0.038±0.007 (0.02/0.55) [0.02, 0.08] ×29.37 |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.020±0.007 (0.01/0.06) [0.02, 0.02] ×5.14 | 0.062±0.011 (0.03/0.34) [0.02, 0.12] ×9.37 | 0.048±0.010 (0.03/0.36) [0.02, 0.09] ×14.75 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.021±0.004 (0.01/0.06) [0.02, 0.02] ×4.59 | 0.072±0.013 (0.04/0.25) [0.02, 0.12] ×5.89 | 0.050±0.004 (0.03/0.60) [0.03, 0.14] ×22.70 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.025±0.007 (0.02/0.07) [0.02, 0.03] ×4.70 | 0.072±0.010 (0.04/0.40) [0.02, 0.13] ×9.91 | 0.058±0.007 (0.03/0.46) [0.03, 0.16] ×15.31 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c05_p2_storyholdout | 0.039 | 0.097 | 0.502 |
| nofill | trained:c05_p2_storyholdout | 0.024 | 0.035 | 0.073 |
| gaussian | trained:c05_p2_storyholdout | 0.014 | 0.040 | 0.063 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | 0.015 | 0.043 | 0.074 |
