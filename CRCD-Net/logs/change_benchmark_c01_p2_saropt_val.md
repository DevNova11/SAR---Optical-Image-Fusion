# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c01_p2_saropt_s0, trained:c01_p2_saropt_s1, trained:c01_p2_saropt_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_c01_p2_saropt.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.129±0.022 (0.09/0.27) [0.02, 0.33] ×3.14 | 0.203±0.021 (0.14/0.36) [0.04, 0.30] ×2.58 | 0.520±0.101 (0.40/0.76) [0.40, 0.52] ×1.98 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.171±0.041 (0.17/0.18) [0.02, 0.42] ×1.09 | 0.205±0.023 (0.22/0.20) [0.03, 0.28] ×0.90 | 0.594±0.106 (0.51/0.72) [0.51, 0.60] ×1.48 |
| nofill | trained:c01_p2_saropt | argmax | 0.043±0.015 (0.03/0.10) [0.01, 0.11] ×3.61 | 0.133±0.018 (0.08/0.44) [0.02, 0.25] ×5.77 | 0.060±0.014 (0.03/0.43) [0.03, 0.30] ×13.15 |
| nofill | trained:c01_p2_saropt | calibrated | 0.035±0.013 (0.03/0.06) [0.01, 0.11] ×2.67 | 0.114±0.004 (0.07/0.36) [0.01, 0.26] ×5.36 | 0.060±0.004 (0.03/0.34) [0.03, 0.42] ×10.29 |
| gaussian | trained:c01_p2_saropt | argmax | 0.006±0.002 (0.00/0.01) [0.00, 0.04] ×3.32 | 0.152±0.014 (0.10/0.32) [0.02, 0.23] ×3.16 | 0.074±0.013 (0.04/0.43) [0.04, 0.12] ×10.59 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.006±0.002 (0.00/0.01) [0.00, 0.05] ×3.08 | 0.131±0.029 (0.10/0.18) [0.01, 0.21] ×1.72 | 0.079±0.014 (0.05/0.32) [0.04, 0.08] ×7.37 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.016±0.003 (0.01/0.02) [0.00, 0.08] ×1.61 | 0.184±0.014 (0.13/0.31) [0.02, 0.27] ×2.40 | 0.087±0.003 (0.05/0.45) [0.08, 0.20] ×9.49 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.014±0.002 (0.01/0.02) [0.00, 0.07] ×1.56 | 0.165±0.015 (0.13/0.24) [0.02, 0.26] ×1.87 | 0.089±0.004 (0.05/0.41) [0.08, 0.21] ×8.18 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.111±0.017 (0.08/0.18) [0.02, 0.31] ×2.20 | 0.180±0.015 (0.13/0.30) [0.06, 0.24] ×2.32 | 0.406±0.096 (0.28/0.74) [0.36, 0.49] ×2.75 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.136±0.031 (0.17/0.12) [0.02, 0.42] ×0.74 | 0.179±0.018 (0.20/0.17) [0.05, 0.22] ×0.84 | 0.479±0.108 (0.37/0.69) [0.43, 0.60] ×1.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.084±0.008 (0.06/0.14) [0.02, 0.24] ×2.33 | 0.152±0.004 (0.10/0.32) [0.04, 0.23] ×3.21 | 0.142±0.018 (0.08/0.60) [0.12, 0.43] ×7.45 |
| nofill | trained:c01_p2_saropt | calibrated | 0.096±0.009 (0.08/0.13) [0.02, 0.30] ×1.66 | 0.145±0.004 (0.10/0.25) [0.03, 0.24] ×2.42 | 0.164±0.020 (0.10/0.51) [0.13, 0.57] ×5.35 |
| gaussian | trained:c01_p2_saropt | argmax | 0.075±0.006 (0.05/0.12) [0.01, 0.27] ×2.21 | 0.163±0.013 (0.11/0.28) [0.06, 0.22] ×2.46 | 0.164±0.025 (0.10/0.60) [0.14, 0.33] ×6.38 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.085±0.013 (0.06/0.13) [0.02, 0.28] ×2.18 | 0.163±0.011 (0.14/0.19) [0.04, 0.22] ×1.34 | 0.201±0.045 (0.13/0.50) [0.17, 0.36] ×4.17 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.086±0.009 (0.07/0.12) [0.01, 0.27] ×1.83 | 0.173±0.011 (0.13/0.28) [0.06, 0.23] ×2.25 | 0.178±0.019 (0.10/0.61) [0.15, 0.38] ×5.90 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.099±0.012 (0.08/0.13) [0.02, 0.31] ×1.59 | 0.177±0.009 (0.14/0.25) [0.05, 0.24] ×1.78 | 0.195±0.014 (0.12/0.55) [0.16, 0.43] ×4.66 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.036 | [+0.007, +0.076] | 0.025 | 0.001 | 100% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.021 | [-0.075, +0.045] | 0.522 | 0.432 | 33% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | -0.014 | [-0.020, +0.184] | 0.557 | 0.177 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.010 | [+0.001, +0.038] | 0.005 | 0.001 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.032 | [-0.001, +0.056] | 0.122 | 0.010 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.012 | [+0.003, +0.085] | 0.001 | 0.006 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.026 | [-0.023, +0.048] | 0.290 | 0.023 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.054 | [-0.116, +0.017] | 0.298 | 0.048 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | -0.026 | [-0.059, +0.102] | 0.135 | 0.004 | 25% of 4 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.028 | [+0.003, +0.063] | 0.030 | 0.002 | 80% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.019 | [-0.072, +0.074] | 0.643 | 0.550 | 60% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.016 | [-0.027, +0.351] | 0.593 | 0.341 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.008 | [+0.000, +0.027] | 0.054 | 0.012 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.033 | [-0.002, +0.055] | 0.106 | 0.001 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.012 | [-0.001, +0.140] | 0.132 | 0.184 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.020 | [-0.019, +0.042] | 0.298 | 0.020 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.051 | [-0.117, +0.039] | 0.542 | 0.145 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.028 | [-0.060, +0.211] | 0.206 | 0.013 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | urban_gain | +0.012 | [+0.004, +0.054] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | forest_loss | +0.003 | [-0.012, +0.017] | 0.569 | 0.649 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | water_change | +0.018 | [+0.014, +0.056] | 0.033 | 0.002 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | urban_gain | +0.009 | [+0.003, +0.041] | 0.001 | 0.002 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | forest_loss | +0.000 | [-0.018, +0.017] | 0.954 | 0.936 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | water_change | +0.030 | [+0.022, +0.044] | 0.029 | 0.014 | 75% of 4 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | urban_gain | +0.012 | [+0.001, +0.062] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | forest_loss | -0.007 | [-0.018, +0.016] | 0.618 | 0.371 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | water_change | +0.018 | [+0.013, +0.139] | 0.001 | 0.002 | 100% of 4 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | urban_gain | +0.024 | [-0.000, +0.152] | 0.057 | 0.076 | 83% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | forest_loss | +0.001 | [-0.025, +0.040] | 0.993 | 0.996 | 33% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | water_change | +0.071 | [+0.062, +0.118] | 0.005 | 0.001 | 80% of 5 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.228±0.060 (0.14/0.59) [0.05, 0.43] ×4.35 | 0.266±0.022 (0.21/0.38) [0.09, 0.33] ×1.87 | 0.658±0.040 (0.55/0.83) [0.18, 0.73] ×1.51 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.311±0.122 (0.26/0.42) [0.06, 0.51] ×1.86 | 0.275±0.033 (0.31/0.25) [0.18, 0.29] ×0.80 | 0.711±0.052 (0.65/0.79) [0.29, 0.77] ×1.22 |
| nofill | trained:c01_p2_saropt | argmax | 0.176±0.031 (0.11/0.46) [0.05, 0.34] ×4.33 | 0.214±0.004 (0.15/0.41) [0.05, 0.32] ×2.84 | 0.190±0.016 (0.11/0.61) [0.05, 0.66] ×5.43 |
| nofill | trained:c01_p2_saropt | calibrated | 0.203±0.038 (0.13/0.43) [0.06, 0.39] ×3.26 | 0.208±0.012 (0.15/0.35) [0.05, 0.33] ×2.38 | 0.202±0.015 (0.13/0.53) [0.05, 0.73] ×4.36 |
| gaussian | trained:c01_p2_saropt | argmax | 0.150±0.023 (0.09/0.39) [0.03, 0.36] ×4.30 | 0.244±0.017 (0.19/0.35) [0.07, 0.31] ×1.86 | 0.231±0.022 (0.14/0.60) [0.06, 0.69] ×4.15 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.168±0.041 (0.11/0.43) [0.04, 0.35] ×4.32 | 0.253±0.015 (0.24/0.27) [0.11, 0.29] ×1.12 | 0.278±0.034 (0.20/0.51) [0.08, 0.72] ×2.75 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.183±0.038 (0.12/0.40) [0.04, 0.36] ×3.48 | 0.253±0.017 (0.20/0.35) [0.08, 0.31] ×1.75 | 0.238±0.009 (0.15/0.59) [0.08, 0.69] ×3.95 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.206±0.053 (0.14/0.42) [0.05, 0.38] ×3.19 | 0.268±0.020 (0.23/0.33) [0.10, 0.32] ×1.49 | 0.248±0.017 (0.16/0.55) [0.08, 0.72] ×3.41 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.063±0.007 (0.05/0.09) [0.01, 0.22] ×1.74 | 0.140±0.013 (0.10/0.25) [0.04, 0.19] ×2.58 | 0.254±0.094 (0.16/0.63) [0.17, 0.48] ×4.33 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.069±0.012 (0.11/0.05) [0.01, 0.32] ×0.49 | 0.126±0.011 (0.14/0.12) [0.03, 0.18] ×0.86 | 0.311±0.111 (0.22/0.56) [0.20, 0.58] ×2.93 |
| nofill | trained:c01_p2_saropt | argmax | 0.048±0.004 (0.04/0.07) [0.01, 0.17] ×1.90 | 0.121±0.006 (0.08/0.27) [0.03, 0.18] ×3.42 | 0.107±0.020 (0.06/0.58) [0.07, 0.28] ×10.05 |
| nofill | trained:c01_p2_saropt | calibrated | 0.054±0.005 (0.05/0.06) [0.01, 0.23] ×1.31 | 0.110±0.001 (0.08/0.19) [0.02, 0.18] ×2.44 | 0.128±0.021 (0.08/0.47) [0.08, 0.41] ×6.63 |
| gaussian | trained:c01_p2_saropt | argmax | 0.044±0.002 (0.03/0.06) [0.01, 0.20] ×1.76 | 0.128±0.012 (0.09/0.24) [0.04, 0.18] ×2.80 | 0.122±0.030 (0.07/0.61) [0.09, 0.20] ×9.25 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.051±0.005 (0.04/0.07) [0.01, 0.23] ×1.71 | 0.118±0.011 (0.10/0.15) [0.03, 0.17] ×1.47 | 0.148±0.048 (0.09/0.48) [0.11, 0.23] ×5.99 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.050±0.003 (0.04/0.06) [0.01, 0.21] ×1.48 | 0.137±0.009 (0.10/0.24) [0.04, 0.19] ×2.53 | 0.139±0.023 (0.08/0.64) [0.10, 0.29] ×8.40 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.058±0.004 (0.05/0.06) [0.01, 0.25] ×1.24 | 0.133±0.005 (0.10/0.20) [0.04, 0.19] ×1.95 | 0.156±0.019 (0.09/0.56) [0.11, 0.32] ×6.25 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.111±0.018 (0.08/0.16) [0.02, 0.34] ×1.96 | 0.203±0.017 (0.15/0.33) [0.05, 0.29] ×2.21 | 0.502±0.136 (0.39/0.75) [0.37, 0.49] ×2.09 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.125±0.027 (0.15/0.11) [0.01, 0.44] ×0.73 | 0.208±0.020 (0.23/0.19) [0.04, 0.27] ×0.84 | 0.564±0.147 (0.49/0.70) [0.43, 0.56] ×1.58 |
| nofill | trained:c01_p2_saropt | argmax | 0.073±0.012 (0.04/0.27) [0.03, 0.13] ×6.40 | 0.074±0.016 (0.04/0.27) [0.02, 0.16] ×6.35 | 0.059±0.006 (0.03/0.40) [0.05, 0.20] ×12.44 |
| nofill | trained:c01_p2_saropt | calibrated | 0.073±0.013 (0.04/0.29) [0.02, 0.14] ×6.77 | 0.065±0.011 (0.04/0.22) [0.01, 0.16] ×5.72 | 0.047±0.009 (0.03/0.22) [0.04, 0.22] ×8.10 |
| gaussian | trained:c01_p2_saropt | argmax | 0.025±0.005 (0.01/0.12) [0.01, 0.07] ×8.65 | 0.091±0.017 (0.05/0.33) [0.02, 0.20] ×6.40 | 0.062±0.016 (0.03/0.49) [0.03, 0.12] ×14.89 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.028±0.009 (0.02/0.15) [0.02, 0.07] ×9.90 | 0.069±0.017 (0.04/0.22) [0.01, 0.17] ×5.57 | 0.046±0.016 (0.03/0.22) [0.03, 0.08] ×9.00 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.032±0.009 (0.02/0.14) [0.02, 0.08] ×7.86 | 0.101±0.007 (0.06/0.35) [0.02, 0.22] ×5.86 | 0.077±0.006 (0.04/0.50) [0.07, 0.11] ×11.84 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.035±0.012 (0.02/0.17) [0.02, 0.08] ×8.56 | 0.085±0.006 (0.05/0.31) [0.02, 0.21] ×6.30 | 0.071±0.010 (0.04/0.36) [0.07, 0.11] ×9.08 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.111±0.017 (0.08/0.18) [0.02, 0.31] ×2.20 | 0.180±0.015 (0.13/0.30) [0.06, 0.24] ×2.32 | 0.406±0.096 (0.28/0.74) [0.36, 0.49] ×2.75 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.136±0.031 (0.17/0.12) [0.02, 0.42] ×0.74 | 0.179±0.018 (0.20/0.17) [0.05, 0.22] ×0.84 | 0.479±0.108 (0.37/0.69) [0.43, 0.60] ×1.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.081±0.011 (0.05/0.25) [0.05, 0.13] ×5.19 | 0.101±0.007 (0.06/0.27) [0.03, 0.18] ×4.33 | 0.093±0.007 (0.05/0.50) [0.07, 0.40] ×9.82 |
| nofill | trained:c01_p2_saropt | calibrated | 0.084±0.011 (0.05/0.26) [0.04, 0.14] ×5.10 | 0.091±0.008 (0.06/0.20) [0.02, 0.17] ×3.47 | 0.098±0.007 (0.06/0.35) [0.07, 0.53] ×6.26 |
| gaussian | trained:c01_p2_saropt | argmax | 0.039±0.005 (0.02/0.15) [0.02, 0.09] ×6.67 | 0.113±0.018 (0.07/0.30) [0.03, 0.20] ×4.35 | 0.092±0.014 (0.05/0.57) [0.07, 0.29] ×11.48 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.042±0.009 (0.02/0.18) [0.02, 0.09] ×7.50 | 0.094±0.018 (0.06/0.20) [0.03, 0.18] ×3.37 | 0.094±0.024 (0.06/0.35) [0.07, 0.29] ×6.85 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.046±0.008 (0.03/0.16) [0.02, 0.10] ×6.14 | 0.121±0.006 (0.08/0.31) [0.03, 0.21] ×4.09 | 0.110±0.005 (0.06/0.57) [0.09, 0.31] ×9.39 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.050±0.011 (0.03/0.18) [0.03, 0.10] ×6.43 | 0.108±0.005 (0.07/0.27) [0.03, 0.20] ×4.04 | 0.114±0.003 (0.07/0.46) [0.09, 0.34] ×7.01 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.049 | [+0.010, +0.084] | 0.001 | 0.001 | 83% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.015 | [-0.052, +0.008] | 0.612 | 0.242 | 50% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | -0.003 | [-0.011, +0.077] | 0.904 | 0.718 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.007 | [+0.002, +0.015] | 0.001 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.013 | [+0.001, +0.046] | 0.018 | 0.032 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.015 | [-0.014, +0.073] | 0.144 | 0.058 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.042 | [+0.008, +0.070] | 0.001 | 0.001 | 83% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.028 | [-0.071, +0.001] | 0.115 | 0.048 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | -0.019 | [-0.042, +0.090] | 0.201 | 0.010 | 25% of 4 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.047 | [+0.006, +0.088] | 0.003 | 0.001 | 83% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.002 | [-0.030, +0.019] | 0.970 | 0.892 | 67% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.005 | [-0.003, +0.141] | 0.488 | 0.373 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.008 | [+0.002, +0.016] | 0.001 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.018 | [+0.003, +0.055] | 0.015 | 0.002 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.029 | [+0.021, +0.077] | 0.001 | 0.003 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.039 | [+0.004, +0.072] | 0.006 | 0.001 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.020 | [-0.063, +0.000] | 0.108 | 0.075 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.024 | [-0.040, +0.113] | 0.206 | 0.008 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | urban_gain | +0.004 | [-0.003, +0.013] | 0.508 | 0.353 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | forest_loss | -0.013 | [-0.016, -0.000] | 0.043 | 0.001 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | water_change | +0.004 | [+0.000, +0.032] | 0.035 | 0.401 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | urban_gain | +0.003 | [-0.005, +0.011] | 0.609 | 0.412 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | forest_loss | -0.019 | [-0.025, -0.001] | 0.005 | 0.001 | 17% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | water_change | -0.003 | [-0.007, +0.008] | 0.359 | 0.862 | 50% of 4 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | urban_gain | +0.004 | [-0.015, +0.019] | 0.779 | 0.757 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | forest_loss | -0.010 | [-0.016, -0.001] | 0.011 | 0.010 | 17% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | water_change | +0.005 | [-0.002, +0.131] | 0.318 | 0.528 | 75% of 4 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | urban_gain | +0.024 | [-0.000, +0.152] | 0.057 | 0.076 | 83% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | forest_loss | +0.001 | [-0.025, +0.040] | 0.993 | 0.996 | 33% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | water_change | +0.071 | [+0.062, +0.118] | 0.005 | 0.001 | 80% of 5 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.228±0.060 (0.14/0.59) [0.05, 0.43] ×4.35 | 0.266±0.022 (0.21/0.38) [0.09, 0.33] ×1.87 | 0.658±0.040 (0.55/0.83) [0.18, 0.73] ×1.51 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.311±0.122 (0.26/0.42) [0.06, 0.51] ×1.86 | 0.275±0.033 (0.31/0.25) [0.18, 0.29] ×0.80 | 0.711±0.052 (0.65/0.79) [0.29, 0.77] ×1.22 |
| nofill | trained:c01_p2_saropt | argmax | 0.101±0.015 (0.06/0.49) [0.03, 0.20] ×8.79 | 0.142±0.008 (0.09/0.33) [0.04, 0.25] ×3.64 | 0.146±0.013 (0.08/0.56) [0.04, 0.65] ×6.74 |
| nofill | trained:c01_p2_saropt | calibrated | 0.095±0.022 (0.05/0.46) [0.03, 0.20] ×8.70 | 0.139±0.010 (0.09/0.28) [0.04, 0.25] ×3.03 | 0.160±0.012 (0.10/0.42) [0.05, 0.73] ×4.26 |
| gaussian | trained:c01_p2_saropt | argmax | 0.066±0.010 (0.04/0.43) [0.02, 0.16] ×12.16 | 0.162±0.031 (0.11/0.37) [0.03, 0.28] ×3.60 | 0.133±0.007 (0.08/0.58) [0.02, 0.69] ×7.70 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.066±0.012 (0.04/0.47) [0.03, 0.15] ×13.63 | 0.147±0.033 (0.10/0.28) [0.03, 0.25] ×2.99 | 0.164±0.034 (0.11/0.40) [0.02, 0.70] ×4.17 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.076±0.011 (0.04/0.44) [0.03, 0.17] ×10.73 | 0.174±0.012 (0.11/0.38) [0.04, 0.29] ×3.36 | 0.168±0.009 (0.10/0.61) [0.07, 0.69] ×6.30 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.075±0.011 (0.04/0.46) [0.03, 0.17] ×11.52 | 0.164±0.017 (0.11/0.36) [0.05, 0.29] ×3.42 | 0.182±0.019 (0.11/0.52) [0.07, 0.72] ×4.76 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.063±0.007 (0.05/0.09) [0.01, 0.22] ×1.74 | 0.140±0.013 (0.10/0.25) [0.04, 0.19] ×2.58 | 0.254±0.094 (0.16/0.63) [0.17, 0.48] ×4.33 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.069±0.012 (0.11/0.05) [0.01, 0.32] ×0.49 | 0.126±0.011 (0.14/0.12) [0.03, 0.18] ×0.86 | 0.311±0.111 (0.22/0.56) [0.20, 0.58] ×2.93 |
| nofill | trained:c01_p2_saropt | argmax | 0.073±0.012 (0.04/0.20) [0.03, 0.10] ×4.40 | 0.082±0.007 (0.05/0.24) [0.02, 0.14] ×4.73 | 0.057±0.012 (0.03/0.42) [0.03, 0.23] ×13.76 |
| nofill | trained:c01_p2_saropt | calibrated | 0.079±0.015 (0.05/0.21) [0.03, 0.12] ×4.31 | 0.068±0.008 (0.04/0.16) [0.01, 0.13] ×3.72 | 0.053±0.013 (0.03/0.26) [0.02, 0.30] ×8.82 |
| gaussian | trained:c01_p2_saropt | argmax | 0.026±0.004 (0.02/0.09) [0.01, 0.06] ×5.48 | 0.090±0.015 (0.05/0.26) [0.03, 0.16] ×4.79 | 0.065±0.023 (0.03/0.55) [0.05, 0.15] ×16.33 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.031±0.009 (0.02/0.11) [0.02, 0.06] ×6.17 | 0.068±0.014 (0.04/0.15) [0.02, 0.13] ×3.58 | 0.054±0.021 (0.03/0.28) [0.03, 0.12] ×10.28 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.033±0.008 (0.02/0.10) [0.02, 0.07] ×5.14 | 0.097±0.005 (0.06/0.27) [0.03, 0.17] ×4.52 | 0.072±0.009 (0.04/0.52) [0.05, 0.20] ×13.36 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.039±0.013 (0.02/0.12) [0.02, 0.07] ×5.33 | 0.082±0.003 (0.05/0.22) [0.02, 0.16] ×4.39 | 0.069±0.010 (0.04/0.38) [0.04, 0.21] ×9.89 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.127±0.021 (0.09/0.23) [0.02, 0.35] ×2.69 | 0.191±0.014 (0.14/0.30) [0.06, 0.26] ×2.14 | 0.419±0.122 (0.30/0.72) [0.37, 0.50] ×2.63 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.163±0.033 (0.17/0.16) [0.02, 0.45] ×0.95 | 0.193±0.022 (0.23/0.17) [0.05, 0.24] ×0.75 | 0.489±0.132 (0.40/0.68) [0.43, 0.59] ×1.90 |
| nofill | trained:c01_p2_saropt | argmax | 0.035±0.009 (0.02/0.06) [0.01, 0.10] ×2.60 | 0.123±0.014 (0.08/0.36) [0.01, 0.22] ×4.88 | 0.037±0.007 (0.02/0.40) [0.03, 0.31] ×20.83 |
| nofill | trained:c01_p2_saropt | calibrated | 0.031±0.008 (0.02/0.04) [0.00, 0.10] ×1.95 | 0.098±0.001 (0.06/0.27) [0.01, 0.22] ×4.56 | 0.035±0.004 (0.02/0.30) [0.03, 0.39] ×15.93 |
| gaussian | trained:c01_p2_saropt | argmax | 0.010±0.003 (0.01/0.02) [0.00, 0.07] ×2.25 | 0.145±0.032 (0.10/0.27) [0.03, 0.20] ×2.74 | 0.035±0.005 (0.02/0.46) [0.02, 0.06] ×25.67 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.009±0.002 (0.01/0.01) [0.00, 0.07] ×2.15 | 0.095±0.026 (0.07/0.13) [0.01, 0.14] ×1.72 | 0.041±0.011 (0.02/0.32) [0.01, 0.06] ×15.92 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.011±0.003 (0.01/0.01) [0.00, 0.05] ×1.15 | 0.162±0.026 (0.13/0.22) [0.04, 0.22] ×1.67 | 0.046±0.006 (0.02/0.48) [0.03, 0.13] ×19.89 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.010±0.002 (0.01/0.01) [0.00, 0.05] ×1.11 | 0.136±0.014 (0.12/0.15) [0.03, 0.19] ×1.24 | 0.045±0.007 (0.02/0.41) [0.03, 0.13] ×16.88 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.111±0.017 (0.08/0.18) [0.02, 0.31] ×2.20 | 0.180±0.015 (0.13/0.30) [0.06, 0.24] ×2.32 | 0.406±0.096 (0.28/0.74) [0.36, 0.49] ×2.75 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.136±0.031 (0.17/0.12) [0.02, 0.42] ×0.74 | 0.179±0.018 (0.20/0.17) [0.05, 0.22] ×0.84 | 0.479±0.108 (0.37/0.69) [0.43, 0.60] ×1.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.050±0.005 (0.04/0.08) [0.01, 0.15] ×2.15 | 0.132±0.010 (0.08/0.33) [0.03, 0.21] ×4.05 | 0.077±0.009 (0.04/0.55) [0.06, 0.43] ×13.32 |
| nofill | trained:c01_p2_saropt | calibrated | 0.051±0.005 (0.04/0.07) [0.01, 0.16] ×1.56 | 0.111±0.001 (0.07/0.25) [0.02, 0.21] ×3.47 | 0.083±0.002 (0.05/0.45) [0.07, 0.57] ×9.98 |
| gaussian | trained:c01_p2_saropt | argmax | 0.036±0.004 (0.03/0.05) [0.01, 0.19] ×1.87 | 0.151±0.027 (0.10/0.28) [0.05, 0.21] ×2.66 | 0.069±0.010 (0.04/0.59) [0.03, 0.18] ×16.14 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.040±0.005 (0.03/0.05) [0.01, 0.19] ×1.80 | 0.118±0.022 (0.10/0.15) [0.03, 0.16] ×1.60 | 0.092±0.027 (0.05/0.47) [0.02, 0.19] ×9.97 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.044±0.002 (0.04/0.05) [0.01, 0.18] ×1.24 | 0.163±0.021 (0.12/0.24) [0.06, 0.22] ×1.96 | 0.087±0.007 (0.05/0.60) [0.07, 0.26] ×12.77 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.048±0.004 (0.05/0.05) [0.01, 0.20] ×1.11 | 0.150±0.011 (0.13/0.19) [0.04, 0.20] ×1.51 | 0.091±0.009 (0.05/0.53) [0.07, 0.27] ×10.62 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.025 | [-0.007, +0.052] | 0.258 | 0.011 | 60% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.025 | [-0.059, +0.026] | 0.509 | 0.231 | 33% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.002 | [-0.008, +0.245] | 0.748 | 0.779 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.001 | [-0.022, +0.004] | 1.000 | 0.783 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.017 | [-0.001, +0.038] | 0.079 | 0.058 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.011 | [-0.001, +0.094] | 0.180 | 0.087 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.024 | [-0.001, +0.058] | 0.094 | 0.007 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.043 | [-0.087, +0.015] | 0.393 | 0.070 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | -0.009 | [-0.049, +0.201] | 0.228 | 0.097 | 40% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.021 | [-0.007, +0.046] | 0.381 | 0.013 | 60% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.003 | [-0.024, +0.083] | 0.965 | 0.890 | 33% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.003 | [-0.018, +0.326] | 0.936 | 0.926 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.001 | [-0.017, +0.004] | 0.744 | 0.610 | 20% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.040 | [+0.008, +0.060] | 0.001 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.007 | [-0.011, +0.103] | 0.701 | 0.448 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.020 | [-0.004, +0.053] | 0.210 | 0.013 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.038 | [-0.080, +0.042] | 0.507 | 0.188 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.010 | [-0.059, +0.285] | 0.230 | 0.085 | 40% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | urban_gain | +0.004 | [+0.002, +0.022] | 0.001 | 0.005 | 83% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | forest_loss | -0.014 | [-0.028, +0.010] | 0.252 | 0.041 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | water_change | +0.004 | [+0.001, +0.019] | 0.043 | 0.168 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | urban_gain | +0.003 | [+0.001, +0.016] | 0.041 | 0.035 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | forest_loss | -0.034 | [-0.048, +0.007] | 0.135 | 0.003 | 17% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | water_change | +0.017 | [-0.007, +0.029] | 0.448 | 0.080 | 40% of 5 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | urban_gain | +0.001 | [-0.002, +0.017] | 0.467 | 0.694 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | forest_loss | -0.020 | [-0.027, +0.006] | 0.207 | 0.012 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | water_change | +0.006 | [-0.005, +0.155] | 0.196 | 0.111 | 60% of 5 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | urban_gain | +0.024 | [-0.000, +0.152] | 0.057 | 0.076 | 83% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | forest_loss | +0.001 | [-0.025, +0.040] | 0.993 | 0.996 | 33% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | water_change | +0.071 | [+0.062, +0.118] | 0.005 | 0.001 | 80% of 5 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.228±0.060 (0.14/0.59) [0.05, 0.43] ×4.35 | 0.266±0.022 (0.21/0.38) [0.09, 0.33] ×1.87 | 0.658±0.040 (0.55/0.83) [0.18, 0.73] ×1.51 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.311±0.122 (0.26/0.42) [0.06, 0.51] ×1.86 | 0.275±0.033 (0.31/0.25) [0.18, 0.29] ×0.80 | 0.711±0.052 (0.65/0.79) [0.29, 0.77] ×1.22 |
| nofill | trained:c01_p2_saropt | argmax | 0.112±0.009 (0.07/0.27) [0.03, 0.24] ×3.72 | 0.196±0.012 (0.13/0.43) [0.03, 0.31] ×3.39 | 0.132±0.018 (0.07/0.60) [0.01, 0.66] ×8.09 |
| nofill | trained:c01_p2_saropt | calibrated | 0.118±0.006 (0.08/0.23) [0.03, 0.24] ×2.84 | 0.175±0.002 (0.12/0.36) [0.02, 0.31] ×3.13 | 0.135±0.015 (0.08/0.51) [0.00, 0.74] ×6.58 |
| gaussian | trained:c01_p2_saropt | argmax | 0.096±0.013 (0.07/0.17) [0.02, 0.24] ×2.52 | 0.230±0.032 (0.17/0.37) [0.04, 0.30] ×2.19 | 0.116±0.009 (0.06/0.58) [0.01, 0.29] ×9.13 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.102±0.018 (0.07/0.18) [0.03, 0.24] ×2.56 | 0.199±0.032 (0.18/0.23) [0.04, 0.25] ×1.34 | 0.165±0.069 (0.10/0.49) [0.01, 0.30] ×5.71 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.103±0.008 (0.08/0.15) [0.02, 0.22] ×2.00 | 0.250±0.029 (0.20/0.33) [0.04, 0.31] ×1.63 | 0.142±0.006 (0.08/0.60) [0.02, 0.41] ×7.46 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.112±0.015 (0.09/0.16) [0.03, 0.23] ×1.86 | 0.247±0.023 (0.22/0.28) [0.05, 0.30] ×1.31 | 0.143±0.008 (0.08/0.56) [0.02, 0.41] ×6.79 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.063±0.007 (0.05/0.09) [0.01, 0.22] ×1.74 | 0.140±0.013 (0.10/0.25) [0.04, 0.19] ×2.58 | 0.254±0.094 (0.16/0.63) [0.17, 0.48] ×4.33 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.069±0.012 (0.11/0.05) [0.01, 0.32] ×0.49 | 0.126±0.011 (0.14/0.12) [0.03, 0.18] ×0.86 | 0.311±0.111 (0.22/0.56) [0.20, 0.58] ×2.93 |
| nofill | trained:c01_p2_saropt | argmax | 0.027±0.002 (0.02/0.04) [0.01, 0.09] ×1.80 | 0.102±0.008 (0.06/0.28) [0.02, 0.17] ×4.43 | 0.047±0.002 (0.02/0.49) [0.03, 0.27] ×20.03 |
| nofill | trained:c01_p2_saropt | calibrated | 0.026±0.002 (0.02/0.03) [0.01, 0.10] ×1.28 | 0.079±0.003 (0.05/0.18) [0.01, 0.16] ×3.67 | 0.050±0.004 (0.03/0.38) [0.03, 0.40] ×14.35 |
| gaussian | trained:c01_p2_saropt | argmax | 0.020±0.004 (0.02/0.03) [0.00, 0.14] ×1.73 | 0.115±0.025 (0.08/0.23) [0.04, 0.16] ×2.93 | 0.046±0.009 (0.02/0.59) [0.03, 0.11] ×25.13 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.022±0.005 (0.02/0.03) [0.00, 0.16] ×1.64 | 0.078±0.017 (0.06/0.11) [0.02, 0.11] ×1.74 | 0.058±0.019 (0.03/0.44) [0.02, 0.11] ×15.43 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.026±0.002 (0.03/0.03) [0.00, 0.15] ×1.08 | 0.121±0.017 (0.09/0.19) [0.05, 0.16] ×2.15 | 0.058±0.008 (0.03/0.59) [0.04, 0.18] ×19.57 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.028±0.004 (0.03/0.03) [0.00, 0.18] ×0.95 | 0.101±0.007 (0.08/0.13) [0.04, 0.14] ×1.62 | 0.060±0.011 (0.03/0.49) [0.04, 0.20] ×15.52 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.116±0.019 (0.08/0.20) [0.02, 0.33] ×2.45 | 0.191±0.017 (0.14/0.30) [0.07, 0.25] ×2.16 | 0.450±0.119 (0.33/0.75) [0.39, 0.64] ×2.47 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.145±0.033 (0.16/0.13) [0.02, 0.44] ×0.85 | 0.195±0.021 (0.23/0.17) [0.06, 0.24] ×0.75 | 0.519±0.129 (0.42/0.70) [0.46, 0.68] ×1.82 |
| nofill | trained:c01_p2_saropt | argmax | 0.052±0.001 (0.03/0.23) [0.02, 0.11] ×7.81 | 0.056±0.021 (0.03/0.21) [0.02, 0.13] ×6.34 | 0.053±0.011 (0.03/0.39) [0.04, 0.42] ×13.80 |
| nofill | trained:c01_p2_saropt | calibrated | 0.055±0.002 (0.03/0.22) [0.02, 0.12] ×7.03 | 0.042±0.009 (0.02/0.13) [0.01, 0.10] ×5.17 | 0.055±0.015 (0.03/0.25) [0.04, 0.46] ×7.80 |
| gaussian | trained:c01_p2_saropt | argmax | 0.017±0.006 (0.01/0.08) [0.01, 0.02] ×8.32 | 0.090±0.017 (0.05/0.36) [0.02, 0.17] ×7.15 | 0.044±0.008 (0.02/0.55) [0.02, 0.14] ×24.50 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.021±0.012 (0.01/0.10) [0.01, 0.03] ×9.22 | 0.050±0.014 (0.03/0.17) [0.02, 0.10] ×5.94 | 0.056±0.015 (0.03/0.38) [0.01, 0.13] ×13.55 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.025±0.009 (0.01/0.10) [0.01, 0.04] ×6.96 | 0.109±0.009 (0.06/0.36) [0.03, 0.20] ×5.60 | 0.060±0.003 (0.03/0.52) [0.04, 0.21] ×16.51 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.027±0.011 (0.02/0.11) [0.02, 0.05] ×7.19 | 0.095±0.008 (0.06/0.31) [0.03, 0.19] ×5.55 | 0.065±0.004 (0.03/0.45) [0.05, 0.22] ×12.88 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.111±0.017 (0.08/0.18) [0.02, 0.31] ×2.20 | 0.180±0.015 (0.13/0.30) [0.06, 0.24] ×2.32 | 0.406±0.096 (0.28/0.74) [0.36, 0.49] ×2.75 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.136±0.031 (0.17/0.12) [0.02, 0.42] ×0.74 | 0.179±0.018 (0.20/0.17) [0.05, 0.22] ×0.84 | 0.479±0.108 (0.37/0.69) [0.43, 0.60] ×1.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.054±0.001 (0.03/0.20) [0.02, 0.09] ×6.29 | 0.066±0.017 (0.04/0.22) [0.02, 0.14] ×5.69 | 0.064±0.011 (0.03/0.43) [0.05, 0.35] ×12.52 |
| nofill | trained:c01_p2_saropt | calibrated | 0.058±0.003 (0.03/0.19) [0.02, 0.11] ×5.58 | 0.051±0.008 (0.03/0.14) [0.01, 0.11] ×4.53 | 0.070±0.017 (0.04/0.28) [0.05, 0.44] ×7.08 |
| gaussian | trained:c01_p2_saropt | argmax | 0.022±0.006 (0.01/0.08) [0.02, 0.03] ×6.69 | 0.095±0.017 (0.06/0.34) [0.02, 0.17] ×6.35 | 0.051±0.009 (0.03/0.57) [0.02, 0.15] ×21.73 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.026±0.012 (0.02/0.11) [0.02, 0.03] ×7.37 | 0.058±0.014 (0.03/0.17) [0.02, 0.11] ×5.15 | 0.066±0.019 (0.04/0.40) [0.01, 0.14] ×12.01 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.030±0.009 (0.02/0.10) [0.02, 0.04] ×5.65 | 0.112±0.009 (0.07/0.34) [0.03, 0.20] ×5.09 | 0.069±0.003 (0.04/0.54) [0.05, 0.21] ×14.84 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.033±0.011 (0.02/0.11) [0.02, 0.05] ×5.76 | 0.100±0.008 (0.06/0.30) [0.03, 0.19] ×4.96 | 0.075±0.005 (0.04/0.47) [0.05, 0.23] ×11.47 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.035 | [+0.004, +0.088] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.032 | [-0.071, +0.003] | 0.211 | 0.041 | 50% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.009 | [-0.003, +0.288] | 0.296 | 0.258 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.008 | [+0.001, +0.022] | 0.005 | 0.004 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.020 | [+0.004, +0.050] | 0.001 | 0.004 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.016 | [+0.004, +0.111] | 0.005 | 0.007 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.027 | [+0.003, +0.067] | 0.001 | 0.010 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.052 | [-0.098, -0.008] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | -0.007 | [-0.021, +0.217] | 0.465 | 0.129 | 40% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.035 | [+0.004, +0.086] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.007 | [-0.027, +0.015] | 0.369 | 0.447 | 33% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.004 | [-0.020, +0.322] | 0.801 | 0.762 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.007 | [-0.000, +0.016] | 0.053 | 0.003 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.046 | [+0.006, +0.098] | 0.004 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.012 | [-0.010, +0.120] | 0.535 | 0.239 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.027 | [+0.003, +0.071] | 0.001 | 0.019 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.053 | [-0.110, -0.012] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.009 | [-0.030, +0.256] | 0.498 | 0.281 | 40% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | urban_gain | +0.003 | [-0.000, +0.008] | 0.090 | 0.046 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | forest_loss | -0.013 | [-0.020, +0.002] | 0.179 | 0.004 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | water_change | +0.006 | [-0.001, +0.016] | 0.058 | 0.217 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | urban_gain | +0.004 | [-0.001, +0.013] | 0.548 | 0.304 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | forest_loss | -0.037 | [-0.067, +0.002] | 0.175 | 0.002 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | water_change | +0.012 | [-0.006, +0.024] | 0.692 | 0.118 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | urban_gain | +0.004 | [-0.004, +0.011] | 0.619 | 0.548 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | forest_loss | -0.015 | [-0.028, -0.002] | 0.001 | 0.001 | 0% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | water_change | +0.007 | [-0.001, +0.097] | 0.083 | 0.115 | 60% of 5 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | urban_gain | +0.024 | [-0.000, +0.152] | 0.057 | 0.076 | 83% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | forest_loss | +0.001 | [-0.025, +0.040] | 0.993 | 0.996 | 33% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | water_change | +0.071 | [+0.062, +0.118] | 0.005 | 0.001 | 80% of 5 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.228±0.060 (0.14/0.59) [0.05, 0.43] ×4.35 | 0.266±0.022 (0.21/0.38) [0.09, 0.33] ×1.87 | 0.658±0.040 (0.55/0.83) [0.18, 0.73] ×1.51 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.311±0.122 (0.26/0.42) [0.06, 0.51] ×1.86 | 0.275±0.033 (0.31/0.25) [0.18, 0.29] ×0.80 | 0.711±0.052 (0.65/0.79) [0.29, 0.77] ×1.22 |
| nofill | trained:c01_p2_saropt | argmax | 0.046±0.005 (0.03/0.29) [0.03, 0.07] ×11.41 | 0.085±0.028 (0.05/0.25) [0.02, 0.19] ×4.90 | 0.096±0.024 (0.05/0.45) [0.00, 0.54] ×8.60 |
| nofill | trained:c01_p2_saropt | calibrated | 0.043±0.007 (0.02/0.25) [0.03, 0.06] ×10.82 | 0.068±0.010 (0.04/0.18) [0.02, 0.15] ×4.19 | 0.096±0.029 (0.06/0.30) [0.00, 0.57] ×5.26 |
| gaussian | trained:c01_p2_saropt | argmax | 0.030±0.003 (0.02/0.20) [0.02, 0.04] ×12.28 | 0.136±0.021 (0.08/0.47) [0.02, 0.26] ×5.92 | 0.084±0.010 (0.05/0.53) [0.01, 0.25] ×11.83 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.030±0.003 (0.02/0.23) [0.02, 0.04] ×14.13 | 0.073±0.019 (0.04/0.23) [0.02, 0.16] ×5.25 | 0.092±0.016 (0.05/0.42) [0.01, 0.23] ×8.36 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.034±0.001 (0.02/0.19) [0.03, 0.05] ×10.35 | 0.159±0.017 (0.10/0.44) [0.02, 0.31] ×4.57 | 0.102±0.004 (0.06/0.54) [0.02, 0.37] ×9.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.034±0.001 (0.02/0.21) [0.03, 0.05] ×10.98 | 0.138±0.011 (0.08/0.40) [0.02, 0.30] ×4.83 | 0.102±0.005 (0.06/0.49) [0.01, 0.37] ×8.64 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.063±0.007 (0.05/0.09) [0.01, 0.22] ×1.74 | 0.140±0.013 (0.10/0.25) [0.04, 0.19] ×2.58 | 0.254±0.094 (0.16/0.63) [0.17, 0.48] ×4.33 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.069±0.012 (0.11/0.05) [0.01, 0.32] ×0.49 | 0.126±0.011 (0.14/0.12) [0.03, 0.18] ×0.86 | 0.311±0.111 (0.22/0.56) [0.20, 0.58] ×2.93 |
| nofill | trained:c01_p2_saropt | argmax | 0.058±0.004 (0.03/0.18) [0.02, 0.11] ×5.18 | 0.056±0.012 (0.03/0.20) [0.02, 0.11] ×6.15 | 0.043±0.006 (0.02/0.40) [0.03, 0.23] ×17.53 |
| nofill | trained:c01_p2_saropt | calibrated | 0.065±0.004 (0.04/0.18) [0.02, 0.12] ×4.44 | 0.042±0.008 (0.03/0.12) [0.01, 0.09] ×4.73 | 0.049±0.009 (0.03/0.26) [0.03, 0.31] ×9.41 |
| gaussian | trained:c01_p2_saropt | argmax | 0.019±0.008 (0.01/0.06) [0.01, 0.02] ×5.47 | 0.073±0.014 (0.04/0.27) [0.02, 0.12] ×6.60 | 0.036±0.008 (0.02/0.62) [0.02, 0.09] ×34.41 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.025±0.017 (0.01/0.08) [0.02, 0.03] ×5.90 | 0.048±0.011 (0.03/0.14) [0.02, 0.08] ×5.09 | 0.049±0.019 (0.03/0.39) [0.02, 0.09] ×16.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.028±0.012 (0.02/0.08) [0.02, 0.04] ×4.63 | 0.089±0.006 (0.05/0.28) [0.03, 0.15] ×5.39 | 0.049±0.004 (0.03/0.55) [0.03, 0.16] ×21.57 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.032±0.016 (0.02/0.09) [0.02, 0.05] ×4.63 | 0.078±0.006 (0.05/0.24) [0.03, 0.13] ×5.04 | 0.054±0.006 (0.03/0.43) [0.03, 0.17] ×15.10 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c01_p2_saropt | 0.053 | 0.119 | 0.506 |
| nofill | trained:c01_p2_saropt | 0.026 | 0.044 | 0.100 |
| gaussian | trained:c01_p2_saropt | 0.016 | 0.046 | 0.079 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | 0.017 | 0.053 | 0.076 |
