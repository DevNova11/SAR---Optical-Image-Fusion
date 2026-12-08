# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c04_p2_temporal_s0, trained:c04_p2_temporal_s1, trained:c04_p2_temporal_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_c04_p2_temporal.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.094±0.000 (0.06/0.18) [0.01, 0.29] ×2.74 | 0.159±0.064 (0.12/0.25) [0.02, 0.25] ×2.13 | 0.464±0.124 (0.42/0.53) [0.32, 0.47] ×1.34 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.126±0.005 (0.11/0.15) [0.02, 0.36] ×1.45 | 0.209±0.050 (0.14/0.40) [0.04, 0.32] ×2.85 | 0.507±0.142 (0.44/0.64) [0.37, 0.49] ×1.68 |
| nofill | trained:c04_p2_temporal | argmax | 0.054±0.014 (0.04/0.07) [0.00, 0.15] ×1.57 | 0.114±0.058 (0.07/0.31) [0.01, 0.20] ×4.72 | 0.177±0.068 (0.12/0.32) [0.11, 0.27] ×2.83 |
| nofill | trained:c04_p2_temporal | calibrated | 0.055±0.025 (0.05/0.06) [0.01, 0.15] ×1.01 | 0.099±0.023 (0.05/0.52) [0.01, 0.22] ×9.56 | 0.154±0.060 (0.10/0.38) [0.08, 0.31] ×4.56 |
| gaussian | trained:c04_p2_temporal | argmax | 0.012±0.005 (0.01/0.02) [0.00, 0.06] ×2.01 | 0.152±0.044 (0.12/0.20) [0.01, 0.22] ×1.69 | 0.119±0.031 (0.07/0.34) [0.10, 0.16] ×4.82 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.017±0.003 (0.01/0.03) [0.00, 0.09] ×3.09 | 0.162±0.028 (0.11/0.32) [0.02, 0.25] ×2.98 | 0.107±0.024 (0.06/0.35) [0.10, 0.15] ×5.47 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.025±0.009 (0.02/0.03) [0.00, 0.08] ×1.30 | 0.169±0.042 (0.14/0.23) [0.02, 0.24] ×1.75 | 0.112±0.026 (0.07/0.33) [0.10, 0.19] ×5.05 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.029±0.006 (0.02/0.05) [0.00, 0.11] ×2.24 | 0.174±0.026 (0.12/0.34) [0.02, 0.27] ×2.99 | 0.101±0.017 (0.06/0.35) [0.09, 0.18] ×5.91 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.074±0.004 (0.06/0.11) [0.02, 0.21] ×1.85 | 0.155±0.046 (0.12/0.23) [0.04, 0.22] ×1.96 | 0.373±0.083 (0.29/0.54) [0.27, 0.40] ×1.91 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.091±0.008 (0.10/0.09) [0.03, 0.28] ×0.95 | 0.186±0.034 (0.13/0.34) [0.04, 0.27] ×2.68 | 0.400±0.115 (0.30/0.62) [0.35, 0.45] ×2.31 |
| nofill | trained:c04_p2_temporal | argmax | 0.064±0.006 (0.05/0.08) [0.02, 0.17] ×1.60 | 0.137±0.050 (0.09/0.25) [0.03, 0.21] ×2.72 | 0.258±0.072 (0.18/0.45) [0.21, 0.35] ×2.55 |
| nofill | trained:c04_p2_temporal | calibrated | 0.077±0.010 (0.07/0.09) [0.03, 0.21] ×1.28 | 0.138±0.023 (0.08/0.42) [0.03, 0.23] ×5.15 | 0.245±0.088 (0.16/0.53) [0.19, 0.41] ×3.79 |
| gaussian | trained:c04_p2_temporal | argmax | 0.053±0.005 (0.04/0.07) [0.02, 0.17] ×1.65 | 0.153±0.038 (0.12/0.21) [0.03, 0.21] ×1.80 | 0.211±0.048 (0.14/0.46) [0.18, 0.31] ×3.38 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.064±0.007 (0.05/0.11) [0.02, 0.18] ×2.55 | 0.173±0.022 (0.11/0.37) [0.04, 0.25] ×3.30 | 0.210±0.042 (0.14/0.46) [0.18, 0.33] ×3.38 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.059±0.005 (0.05/0.07) [0.02, 0.17] ×1.49 | 0.158±0.034 (0.12/0.22) [0.04, 0.22] ×1.82 | 0.205±0.041 (0.13/0.45) [0.17, 0.32] ×3.47 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.070±0.007 (0.05/0.11) [0.02, 0.18] ×2.33 | 0.176±0.020 (0.12/0.37) [0.04, 0.26] ×3.22 | 0.203±0.035 (0.13/0.47) [0.17, 0.34] ×3.67 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.043 | [+0.000, +0.108] | 0.044 | 0.001 | 60% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | -0.044 | [-0.070, +0.003] | 0.120 | 0.019 | 17% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.050 | [-0.029, +0.122] | 0.239 | 0.111 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.013 | [+0.000, +0.034] | 0.049 | 0.008 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.017 | [+0.006, +0.035] | 0.005 | 0.008 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | -0.008 | [-0.012, +0.037] | 0.485 | 0.173 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.031 | [-0.031, +0.088] | 0.417 | 0.138 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | forest_loss | -0.060 | [-0.096, -0.006] | 0.007 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | water_change | +0.058 | [-0.017, +0.085] | 0.206 | 0.018 | 60% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.042 | [+0.001, +0.079] | 0.017 | 0.002 | 60% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | forest_loss | -0.064 | [-0.102, +0.001] | 0.053 | 0.006 | 17% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.030 | [-0.027, +0.162] | 0.182 | 0.129 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.013 | [+0.002, +0.020] | 0.010 | 0.005 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | forest_loss | +0.011 | [+0.005, +0.019] | 0.005 | 0.022 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | water_change | -0.007 | [-0.009, +0.036] | 0.503 | 0.272 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.029 | [-0.009, +0.062] | 0.278 | 0.117 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | forest_loss | -0.075 | [-0.113, -0.009] | 0.013 | 0.001 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.037 | [-0.019, +0.126] | 0.182 | 0.018 | 60% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | urban_gain | +0.009 | [-0.002, +0.026] | 0.103 | 0.160 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | forest_loss | +0.019 | [+0.000, +0.037] | 0.042 | 0.012 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | water_change | -0.000 | [-0.004, +0.045] | 0.996 | 0.941 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | urban_gain | +0.009 | [-0.001, +0.026] | 0.074 | 0.095 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | forest_loss | +0.020 | [+0.002, +0.039] | 0.011 | 0.009 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | water_change | +0.002 | [-0.002, +0.043] | 0.436 | 0.481 | 60% of 5 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | urban_gain | +0.013 | [+0.002, +0.046] | 0.001 | 0.001 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | forest_loss | +0.003 | [-0.013, +0.033] | 0.560 | 0.690 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | water_change | -0.032 | [-0.043, +0.075] | 0.470 | 0.048 | 40% of 5 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | urban_gain | +0.017 | [+0.002, +0.096] | 0.001 | 0.009 | 83% of 6 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | forest_loss | +0.031 | [+0.002, +0.052] | 0.013 | 0.001 | 83% of 6 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | water_change | +0.009 | [-0.006, +0.107] | 0.371 | 0.403 | 40% of 5 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.167±0.008 (0.11/0.37) [0.06, 0.32] ×3.44 | 0.213±0.043 (0.17/0.30) [0.03, 0.31] ×1.78 | 0.514±0.121 (0.48/0.55) [0.12, 0.54] ×1.18 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.223±0.009 (0.17/0.33) [0.09, 0.37] ×2.01 | 0.257±0.027 (0.18/0.45) [0.04, 0.39] ×2.53 | 0.555±0.146 (0.50/0.66) [0.19, 0.62] ×1.50 |
| nofill | trained:c04_p2_temporal | argmax | 0.153±0.012 (0.10/0.29) [0.06, 0.26] ×2.74 | 0.172±0.051 (0.12/0.31) [0.02, 0.29] ×2.66 | 0.356±0.097 (0.32/0.41) [0.07, 0.52] ×1.36 |
| nofill | trained:c04_p2_temporal | calibrated | 0.192±0.032 (0.14/0.30) [0.08, 0.30] ×2.18 | 0.173±0.031 (0.10/0.53) [0.02, 0.33] ×5.24 | 0.335±0.116 (0.27/0.48) [0.08, 0.60] ×2.22 |
| gaussian | trained:c04_p2_temporal | argmax | 0.123±0.006 (0.08/0.23) [0.05, 0.25] ×2.77 | 0.208±0.039 (0.17/0.26) [0.02, 0.30] ×1.53 | 0.280±0.073 (0.21/0.41) [0.05, 0.51] ×1.99 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.133±0.031 (0.09/0.33) [0.05, 0.25] ×4.38 | 0.234±0.025 (0.16/0.46) [0.03, 0.36] ×2.91 | 0.277±0.069 (0.21/0.42) [0.08, 0.55] ×2.07 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.137±0.005 (0.10/0.24) [0.06, 0.25] ×2.49 | 0.208±0.031 (0.17/0.27) [0.03, 0.30] ×1.62 | 0.267±0.060 (0.20/0.41) [0.06, 0.52] ×2.17 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.151±0.028 (0.10/0.35) [0.06, 0.26] ×3.89 | 0.232±0.022 (0.16/0.46) [0.03, 0.36] ×2.94 | 0.262±0.052 (0.19/0.43) [0.09, 0.57] ×2.38 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.038±0.006 (0.03/0.05) [0.01, 0.14] ×1.50 | 0.125±0.048 (0.09/0.19) [0.03, 0.17] ×2.06 | 0.271±0.059 (0.18/0.51) [0.21, 0.41] ×2.83 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.041±0.008 (0.06/0.04) [0.01, 0.18] ×0.73 | 0.148±0.040 (0.10/0.28) [0.04, 0.21] ×2.77 | 0.286±0.095 (0.19/0.58) [0.22, 0.41] ×3.34 |
| nofill | trained:c04_p2_temporal | argmax | 0.033±0.006 (0.03/0.04) [0.01, 0.11] ×1.35 | 0.117±0.050 (0.08/0.21) [0.02, 0.16] ×2.75 | 0.200±0.060 (0.13/0.50) [0.16, 0.29] ×4.08 |
| nofill | trained:c04_p2_temporal | calibrated | 0.040±0.009 (0.04/0.04) [0.01, 0.15] ×1.08 | 0.117±0.023 (0.07/0.36) [0.03, 0.18] ×5.10 | 0.191±0.072 (0.12/0.58) [0.13, 0.28] ×5.81 |
| gaussian | trained:c04_p2_temporal | argmax | 0.030±0.005 (0.03/0.04) [0.01, 0.12] ×1.40 | 0.126±0.039 (0.10/0.18) [0.03, 0.17] ×1.95 | 0.168±0.036 (0.10/0.51) [0.13, 0.31] ×5.16 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.039±0.006 (0.03/0.06) [0.01, 0.13] ×2.15 | 0.142±0.024 (0.09/0.32) [0.04, 0.19] ×3.52 | 0.167±0.029 (0.10/0.51) [0.13, 0.33] ×5.06 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.032±0.004 (0.03/0.04) [0.01, 0.12] ×1.27 | 0.132±0.037 (0.10/0.19) [0.03, 0.18] ×1.94 | 0.165±0.033 (0.10/0.50) [0.12, 0.29] ×5.14 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.041±0.003 (0.03/0.06) [0.02, 0.13] ×1.99 | 0.147±0.023 (0.10/0.32) [0.04, 0.20] ×3.38 | 0.163±0.028 (0.10/0.52) [0.12, 0.29] ×5.32 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.073±0.007 (0.06/0.10) [0.01, 0.27] ×1.67 | 0.161±0.047 (0.12/0.24) [0.02, 0.25] ×1.95 | 0.479±0.114 (0.42/0.57) [0.25, 0.49] ×1.41 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.082±0.013 (0.09/0.08) [0.01, 0.33] ×0.97 | 0.201±0.037 (0.14/0.37) [0.03, 0.32] ×2.68 | 0.494±0.135 (0.41/0.66) [0.31, 0.48] ×1.81 |
| nofill | trained:c04_p2_temporal | argmax | 0.095±0.009 (0.07/0.15) [0.05, 0.15] ×2.24 | 0.100±0.035 (0.07/0.20) [0.02, 0.17] ×3.03 | 0.108±0.009 (0.07/0.20) [0.02, 0.12] ×2.76 |
| nofill | trained:c04_p2_temporal | calibrated | 0.165±0.019 (0.11/0.31) [0.07, 0.19] ×2.82 | 0.101±0.012 (0.06/0.34) [0.02, 0.21] ×5.74 | 0.100±0.007 (0.06/0.25) [0.01, 0.11] ×4.06 |
| gaussian | trained:c04_p2_temporal | argmax | 0.030±0.008 (0.02/0.08) [0.02, 0.05] ×4.35 | 0.109±0.006 (0.07/0.27) [0.02, 0.20] ×4.01 | 0.071±0.004 (0.04/0.21) [0.05, 0.10] ×5.00 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.044±0.023 (0.02/0.23) [0.02, 0.08] ×8.64 | 0.096±0.015 (0.05/0.46) [0.02, 0.20] ×8.73 | 0.064±0.003 (0.04/0.20) [0.04, 0.10] ×5.40 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.027±0.008 (0.02/0.07) [0.02, 0.04] ×4.58 | 0.104±0.007 (0.06/0.28) [0.02, 0.20] ×4.44 | 0.095±0.012 (0.06/0.29) [0.08, 0.10] ×5.20 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.040±0.018 (0.02/0.19) [0.02, 0.07] ×8.34 | 0.091±0.010 (0.05/0.45) [0.02, 0.20] ×9.00 | 0.086±0.012 (0.05/0.29) [0.08, 0.10] ×5.78 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.074±0.004 (0.06/0.11) [0.02, 0.21] ×1.85 | 0.155±0.046 (0.12/0.23) [0.04, 0.22] ×1.96 | 0.373±0.083 (0.29/0.54) [0.27, 0.40] ×1.91 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.091±0.008 (0.10/0.09) [0.03, 0.28] ×0.95 | 0.186±0.034 (0.13/0.34) [0.04, 0.27] ×2.68 | 0.400±0.115 (0.30/0.62) [0.35, 0.45] ×2.31 |
| nofill | trained:c04_p2_temporal | argmax | 0.089±0.006 (0.06/0.14) [0.06, 0.15] ×2.24 | 0.122±0.040 (0.09/0.21) [0.03, 0.19] ×2.49 | 0.152±0.028 (0.10/0.29) [0.12, 0.28] ×2.84 |
| nofill | trained:c04_p2_temporal | calibrated | 0.148±0.008 (0.10/0.25) [0.08, 0.17] ×2.43 | 0.129±0.016 (0.08/0.36) [0.03, 0.22] ×4.61 | 0.151±0.035 (0.10/0.35) [0.11, 0.34] ×4.04 |
| gaussian | trained:c04_p2_temporal | argmax | 0.041±0.007 (0.03/0.09) [0.03, 0.08] ×3.63 | 0.124±0.019 (0.08/0.25) [0.03, 0.20] ×2.94 | 0.111±0.019 (0.07/0.29) [0.08, 0.23] ×4.36 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.052±0.018 (0.03/0.21) [0.03, 0.08] ×6.92 | 0.121±0.012 (0.07/0.43) [0.03, 0.21] ×6.12 | 0.108±0.017 (0.07/0.29) [0.08, 0.24] ×4.40 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.038±0.007 (0.02/0.09) [0.03, 0.07] ×3.79 | 0.120±0.016 (0.08/0.25) [0.03, 0.20] ×3.16 | 0.128±0.020 (0.08/0.35) [0.10, 0.26] ×4.50 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.049±0.014 (0.03/0.19) [0.03, 0.08] ×6.66 | 0.117±0.009 (0.07/0.42) [0.03, 0.22] ×6.18 | 0.124±0.020 (0.08/0.36) [0.10, 0.29] ×4.72 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.065 | [+0.017, +0.108] | 0.022 | 0.003 | 67% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | -0.011 | [-0.042, +0.008] | 0.365 | 0.398 | 50% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.036 | [-0.040, +0.051] | 0.685 | 0.183 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | -0.003 | [-0.011, +0.002] | 0.288 | 0.161 | 17% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | -0.005 | [-0.018, +0.006] | 0.992 | 0.497 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.024 | [-0.005, +0.042] | 0.149 | 0.083 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.068 | [+0.024, +0.115] | 0.005 | 0.001 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | forest_loss | -0.006 | [-0.041, +0.015] | 0.442 | 0.579 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | water_change | +0.013 | [-0.083, +0.025] | 0.713 | 0.299 | 20% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.117 | [+0.035, +0.130] | 0.001 | 0.001 | 83% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | forest_loss | +0.007 | [-0.030, +0.045] | 0.802 | 0.599 | 33% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.035 | [-0.031, +0.046] | 0.685 | 0.160 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | urban_gain | -0.005 | [-0.014, +0.000] | 0.073 | 0.187 | 17% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | forest_loss | -0.004 | [-0.009, +0.005] | 0.673 | 0.189 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.023 | [-0.009, +0.047] | 0.182 | 0.064 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.123 | [+0.041, +0.135] | 0.001 | 0.001 | 83% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | forest_loss | +0.011 | [-0.026, +0.054] | 0.803 | 0.461 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.012 | [-0.078, +0.021] | 0.713 | 0.360 | 20% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | urban_gain | +0.011 | [-0.007, +0.030] | 0.708 | 0.719 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | forest_loss | -0.004 | [-0.011, +0.018] | 0.656 | 0.466 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | water_change | -0.002 | [-0.004, +0.034] | 0.713 | 0.416 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | urban_gain | +0.013 | [-0.015, +0.042] | 0.713 | 0.724 | 17% of 6 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | forest_loss | -0.005 | [-0.016, +0.020] | 0.752 | 0.507 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | water_change | -0.002 | [-0.004, +0.027] | 0.755 | 0.415 | 60% of 5 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | urban_gain | +0.059 | [+0.012, +0.079] | 0.001 | 0.227 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | forest_loss | +0.008 | [-0.005, +0.034] | 0.298 | 0.234 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | water_change | -0.009 | [-0.013, +0.062] | 0.559 | 0.286 | 40% of 5 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | urban_gain | +0.017 | [+0.002, +0.096] | 0.001 | 0.009 | 83% of 6 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | forest_loss | +0.031 | [+0.002, +0.052] | 0.013 | 0.001 | 83% of 6 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | water_change | +0.009 | [-0.006, +0.107] | 0.371 | 0.403 | 40% of 5 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.167±0.008 (0.11/0.37) [0.06, 0.32] ×3.44 | 0.213±0.043 (0.17/0.30) [0.03, 0.31] ×1.78 | 0.514±0.121 (0.48/0.55) [0.12, 0.54] ×1.18 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.223±0.009 (0.17/0.33) [0.09, 0.37] ×2.01 | 0.257±0.027 (0.18/0.45) [0.04, 0.39] ×2.53 | 0.555±0.146 (0.50/0.66) [0.19, 0.62] ×1.50 |
| nofill | trained:c04_p2_temporal | argmax | 0.134±0.013 (0.09/0.28) [0.05, 0.23] ×3.21 | 0.160±0.044 (0.12/0.26) [0.02, 0.25] ×2.21 | 0.258±0.060 (0.22/0.32) [0.05, 0.49] ×1.54 |
| nofill | trained:c04_p2_temporal | calibrated | 0.142±0.012 (0.09/0.29) [0.06, 0.24] ×3.17 | 0.172±0.023 (0.11/0.44) [0.03, 0.30] ×4.23 | 0.258±0.067 (0.21/0.39) [0.07, 0.59] ×2.24 |
| gaussian | trained:c04_p2_temporal | argmax | 0.069±0.006 (0.04/0.25) [0.04, 0.13] ×6.25 | 0.178±0.028 (0.13/0.31) [0.03, 0.29] ×2.48 | 0.194±0.053 (0.14/0.32) [0.05, 0.50] ×2.40 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.054±0.006 (0.03/0.35) [0.03, 0.11] ×12.28 | 0.169±0.024 (0.10/0.53) [0.03, 0.32] ×5.33 | 0.195±0.053 (0.14/0.32) [0.08, 0.55] ×2.35 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.064±0.005 (0.04/0.23) [0.04, 0.13] ×6.21 | 0.168±0.023 (0.12/0.31) [0.03, 0.28] ×2.68 | 0.212±0.041 (0.15/0.39) [0.06, 0.50] ×2.78 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.054±0.006 (0.03/0.34) [0.03, 0.11] ×11.62 | 0.161±0.019 (0.10/0.52) [0.03, 0.32] ×5.47 | 0.213±0.039 (0.14/0.41) [0.08, 0.56] ×2.87 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.038±0.006 (0.03/0.05) [0.01, 0.14] ×1.50 | 0.125±0.048 (0.09/0.19) [0.03, 0.17] ×2.06 | 0.271±0.059 (0.18/0.51) [0.21, 0.41] ×2.83 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.041±0.008 (0.06/0.04) [0.01, 0.18] ×0.73 | 0.148±0.040 (0.10/0.28) [0.04, 0.21] ×2.77 | 0.286±0.095 (0.19/0.58) [0.22, 0.41] ×3.34 |
| nofill | trained:c04_p2_temporal | argmax | 0.075±0.008 (0.06/0.11) [0.04, 0.10] ×2.03 | 0.103±0.039 (0.07/0.19) [0.02, 0.15] ×2.66 | 0.090±0.009 (0.06/0.24) [0.06, 0.17] ×4.52 |
| nofill | trained:c04_p2_temporal | calibrated | 0.150±0.014 (0.11/0.25) [0.06, 0.17] ×2.27 | 0.107±0.017 (0.07/0.32) [0.03, 0.17] ×4.83 | 0.089±0.016 (0.05/0.31) [0.06, 0.16] ×6.35 |
| gaussian | trained:c04_p2_temporal | argmax | 0.031±0.009 (0.02/0.06) [0.03, 0.05] ×3.06 | 0.098±0.017 (0.06/0.21) [0.03, 0.15] ×3.21 | 0.067±0.006 (0.04/0.26) [0.03, 0.19] ×6.88 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.051±0.028 (0.03/0.18) [0.02, 0.09] ×5.75 | 0.098±0.006 (0.06/0.37) [0.02, 0.16] ×6.58 | 0.062±0.003 (0.04/0.25) [0.03, 0.20] ×7.02 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.029±0.009 (0.02/0.06) [0.02, 0.05] ×3.26 | 0.098±0.015 (0.06/0.22) [0.03, 0.15] ×3.43 | 0.076±0.012 (0.04/0.29) [0.04, 0.18] ×6.70 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.046±0.022 (0.03/0.16) [0.02, 0.07] ×5.59 | 0.095±0.007 (0.05/0.36) [0.03, 0.16] ×6.59 | 0.071±0.013 (0.04/0.29) [0.04, 0.18] ×7.10 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.087±0.003 (0.06/0.14) [0.01, 0.27] ×2.19 | 0.166±0.047 (0.13/0.23) [0.03, 0.24] ×1.79 | 0.415±0.099 (0.34/0.54) [0.25, 0.44] ×1.67 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.110±0.009 (0.11/0.12) [0.02, 0.35] ×1.18 | 0.200±0.037 (0.14/0.34) [0.04, 0.29] ×2.45 | 0.431±0.129 (0.34/0.63) [0.35, 0.44] ×2.15 |
| nofill | trained:c04_p2_temporal | argmax | 0.044±0.013 (0.04/0.05) [0.01, 0.11] ×1.21 | 0.130±0.047 (0.08/0.31) [0.01, 0.22] ×3.94 | 0.139±0.045 (0.09/0.33) [0.12, 0.28] ×3.85 |
| nofill | trained:c04_p2_temporal | calibrated | 0.043±0.019 (0.05/0.04) [0.01, 0.11] ×0.80 | 0.105±0.026 (0.06/0.48) [0.01, 0.23] ×8.31 | 0.122±0.044 (0.07/0.39) [0.10, 0.29] ×6.13 |
| gaussian | trained:c04_p2_temporal | argmax | 0.016±0.004 (0.01/0.02) [0.00, 0.09] ×1.26 | 0.155±0.018 (0.13/0.19) [0.02, 0.21] ×1.46 | 0.074±0.017 (0.04/0.36) [0.04, 0.08] ×8.94 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.020±0.004 (0.02/0.03) [0.00, 0.12] ×2.03 | 0.164±0.026 (0.11/0.30) [0.04, 0.24] ×2.71 | 0.068±0.013 (0.04/0.36) [0.04, 0.08] ×9.60 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.019±0.005 (0.02/0.02) [0.00, 0.08] ×0.82 | 0.162±0.011 (0.14/0.19) [0.03, 0.22] ×1.31 | 0.081±0.018 (0.05/0.37) [0.06, 0.18] ×8.12 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.025±0.006 (0.02/0.03) [0.00, 0.10] ×1.41 | 0.175±0.016 (0.13/0.29) [0.04, 0.25] ×2.26 | 0.074±0.014 (0.04/0.38) [0.05, 0.15] ×9.37 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.074±0.004 (0.06/0.11) [0.02, 0.21] ×1.85 | 0.155±0.046 (0.12/0.23) [0.04, 0.22] ×1.96 | 0.373±0.083 (0.29/0.54) [0.27, 0.40] ×1.91 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.091±0.008 (0.10/0.09) [0.03, 0.28] ×0.95 | 0.186±0.034 (0.13/0.34) [0.04, 0.27] ×2.68 | 0.400±0.115 (0.30/0.62) [0.35, 0.45] ×2.31 |
| nofill | trained:c04_p2_temporal | argmax | 0.047±0.008 (0.04/0.05) [0.02, 0.11] ×1.30 | 0.133±0.047 (0.09/0.28) [0.02, 0.21] ×3.37 | 0.200±0.058 (0.13/0.41) [0.13, 0.34] ×3.18 |
| nofill | trained:c04_p2_temporal | calibrated | 0.052±0.009 (0.05/0.05) [0.03, 0.12] ×0.93 | 0.118±0.025 (0.07/0.46) [0.02, 0.23] ×6.81 | 0.187±0.062 (0.12/0.49) [0.12, 0.40] ×4.78 |
| gaussian | trained:c04_p2_temporal | argmax | 0.033±0.003 (0.03/0.04) [0.02, 0.10] ×1.25 | 0.149±0.027 (0.12/0.20) [0.03, 0.21] ×1.69 | 0.122±0.029 (0.07/0.43) [0.05, 0.16] ×6.14 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.039±0.002 (0.03/0.06) [0.02, 0.12] ×1.91 | 0.166±0.023 (0.11/0.34) [0.04, 0.24] ×3.12 | 0.118±0.024 (0.07/0.43) [0.05, 0.17] ×6.33 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.037±0.004 (0.04/0.04) [0.02, 0.10] ×0.99 | 0.154±0.022 (0.13/0.20) [0.04, 0.21] ×1.60 | 0.131±0.027 (0.08/0.43) [0.10, 0.23] ×5.66 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.044±0.003 (0.04/0.06) [0.02, 0.12] ×1.55 | 0.173±0.017 (0.12/0.33) [0.05, 0.25] ×2.79 | 0.125±0.023 (0.07/0.45) [0.10, 0.23] ×6.27 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.028 | [-0.003, +0.053] | 0.086 | 0.005 | 80% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | -0.030 | [-0.054, +0.010] | 0.291 | 0.128 | 17% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.061 | [+0.046, +0.217] | 0.005 | 0.001 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.003 | [-0.013, +0.009] | 0.457 | 0.216 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.007 | [-0.002, +0.027] | 0.083 | 0.274 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.007 | [-0.016, +0.115] | 0.716 | 0.662 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.025 | [+0.001, +0.052] | 0.018 | 0.009 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | forest_loss | -0.038 | [-0.072, +0.009] | 0.149 | 0.094 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | water_change | +0.054 | [-0.045, +0.185] | 0.254 | 0.024 | 60% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.025 | [-0.016, +0.040] | 0.282 | 0.016 | 40% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | forest_loss | -0.061 | [-0.091, +0.004] | 0.122 | 0.008 | 17% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.042 | [+0.028, +0.226] | 0.005 | 0.001 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.005 | [-0.021, +0.015] | 0.385 | 0.084 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | forest_loss | +0.012 | [+0.001, +0.029] | 0.028 | 0.145 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.006 | [-0.012, +0.088] | 0.716 | 0.679 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.020 | [+0.000, +0.032] | 0.050 | 0.009 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | forest_loss | -0.073 | [-0.111, -0.001] | 0.035 | 0.004 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.037 | [-0.031, +0.196] | 0.241 | 0.019 | 60% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | urban_gain | +0.007 | [+0.001, +0.027] | 0.016 | 0.161 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | forest_loss | +0.019 | [-0.000, +0.038] | 0.052 | 0.026 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | water_change | -0.005 | [-0.018, +0.012] | 0.188 | 0.025 | 20% of 5 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | urban_gain | +0.006 | [-0.002, +0.029] | 0.084 | 0.167 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | forest_loss | +0.016 | [+0.002, +0.033] | 0.020 | 0.039 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | water_change | -0.002 | [-0.006, +0.007] | 0.692 | 0.513 | 40% of 5 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | urban_gain | +0.005 | [-0.000, +0.018] | 0.064 | 0.060 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | forest_loss | -0.013 | [-0.028, +0.024] | 0.661 | 0.274 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | water_change | -0.024 | [-0.030, +0.059] | 0.310 | 0.019 | 40% of 5 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | urban_gain | +0.017 | [+0.002, +0.096] | 0.001 | 0.009 | 83% of 6 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | forest_loss | +0.031 | [+0.002, +0.052] | 0.013 | 0.001 | 83% of 6 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | water_change | +0.009 | [-0.006, +0.107] | 0.371 | 0.403 | 40% of 5 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.167±0.008 (0.11/0.37) [0.06, 0.32] ×3.44 | 0.213±0.043 (0.17/0.30) [0.03, 0.31] ×1.78 | 0.514±0.121 (0.48/0.55) [0.12, 0.54] ×1.18 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.223±0.009 (0.17/0.33) [0.09, 0.37] ×2.01 | 0.257±0.027 (0.18/0.45) [0.04, 0.39] ×2.53 | 0.555±0.146 (0.50/0.66) [0.19, 0.62] ×1.50 |
| nofill | trained:c04_p2_temporal | argmax | 0.116±0.021 (0.08/0.20) [0.05, 0.18] ×2.37 | 0.174±0.055 (0.12/0.35) [0.02, 0.29] ×3.10 | 0.320±0.091 (0.27/0.39) [0.03, 0.50] ×1.53 |
| nofill | trained:c04_p2_temporal | calibrated | 0.130±0.036 (0.10/0.18) [0.07, 0.19] ×1.79 | 0.160±0.038 (0.09/0.57) [0.01, 0.32] ×6.22 | 0.307±0.101 (0.24/0.48) [0.02, 0.59] ×2.47 |
| gaussian | trained:c04_p2_temporal | argmax | 0.090±0.015 (0.07/0.13) [0.05, 0.15] ×1.82 | 0.213±0.048 (0.18/0.26) [0.02, 0.30] ×1.45 | 0.215±0.058 (0.14/0.42) [0.02, 0.27] ×2.98 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.095±0.030 (0.07/0.18) [0.04, 0.19] ×3.00 | 0.229±0.042 (0.16/0.42) [0.02, 0.35] ×2.68 | 0.218±0.055 (0.15/0.44) [0.02, 0.27] ×3.00 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.099±0.016 (0.08/0.12) [0.06, 0.14] ×1.49 | 0.222±0.036 (0.19/0.27) [0.03, 0.31] ×1.45 | 0.200±0.052 (0.13/0.40) [0.03, 0.32] ×3.11 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.109±0.027 (0.09/0.17) [0.05, 0.18] ×2.47 | 0.236±0.033 (0.16/0.42) [0.02, 0.36] ×2.57 | 0.195±0.049 (0.13/0.43) [0.02, 0.33] ×3.49 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.038±0.006 (0.03/0.05) [0.01, 0.14] ×1.50 | 0.125±0.048 (0.09/0.19) [0.03, 0.17] ×2.06 | 0.271±0.059 (0.18/0.51) [0.21, 0.41] ×2.83 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.041±0.008 (0.06/0.04) [0.01, 0.18] ×0.73 | 0.148±0.040 (0.10/0.28) [0.04, 0.21] ×2.77 | 0.286±0.095 (0.19/0.58) [0.22, 0.41] ×3.34 |
| nofill | trained:c04_p2_temporal | argmax | 0.023±0.004 (0.02/0.02) [0.01, 0.06] ×1.07 | 0.111±0.043 (0.07/0.24) [0.02, 0.16] ×3.52 | 0.139±0.043 (0.08/0.43) [0.11, 0.22] ×5.31 |
| nofill | trained:c04_p2_temporal | calibrated | 0.025±0.004 (0.03/0.02) [0.01, 0.07] ×0.74 | 0.097±0.019 (0.06/0.39) [0.02, 0.18] ×7.14 | 0.128±0.046 (0.07/0.51) [0.09, 0.26] ×7.73 |
| gaussian | trained:c04_p2_temporal | argmax | 0.016±0.001 (0.02/0.02) [0.01, 0.06] ×1.12 | 0.117±0.020 (0.09/0.16) [0.03, 0.16] ×1.82 | 0.080±0.015 (0.04/0.44) [0.05, 0.12] ×10.18 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.022±0.005 (0.02/0.03) [0.01, 0.08] ×1.68 | 0.135±0.017 (0.09/0.29) [0.04, 0.18] ×3.37 | 0.075±0.011 (0.04/0.43) [0.05, 0.13] ×10.60 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.019±0.001 (0.02/0.02) [0.01, 0.06] ×0.88 | 0.118±0.020 (0.09/0.16) [0.04, 0.16] ×1.68 | 0.096±0.019 (0.05/0.48) [0.06, 0.23] ×8.93 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.025±0.003 (0.02/0.03) [0.01, 0.08] ×1.35 | 0.140±0.017 (0.09/0.27) [0.04, 0.18] ×2.92 | 0.089±0.014 (0.05/0.48) [0.06, 0.21] ×9.81 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.078±0.006 (0.06/0.12) [0.02, 0.25] ×2.03 | 0.163±0.051 (0.13/0.23) [0.04, 0.23] ×1.79 | 0.418±0.109 (0.35/0.53) [0.32, 0.47] ×1.61 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.096±0.010 (0.10/0.10) [0.02, 0.31] ×1.08 | 0.197±0.037 (0.14/0.34) [0.05, 0.28] ×2.47 | 0.434±0.135 (0.35/0.62) [0.37, 0.53] ×2.08 |
| nofill | trained:c04_p2_temporal | argmax | 0.081±0.003 (0.06/0.11) [0.05, 0.10] ×1.84 | 0.113±0.022 (0.08/0.17) [0.02, 0.18] ×2.09 | 0.093±0.011 (0.06/0.19) [0.08, 0.14] ×2.99 |
| nofill | trained:c04_p2_temporal | calibrated | 0.110±0.008 (0.09/0.15) [0.05, 0.12] ×1.67 | 0.121±0.020 (0.08/0.28) [0.02, 0.23] ×3.80 | 0.091±0.008 (0.06/0.23) [0.08, 0.15] ×4.09 |
| gaussian | trained:c04_p2_temporal | argmax | 0.021±0.009 (0.01/0.05) [0.01, 0.03] ×3.97 | 0.103±0.014 (0.06/0.29) [0.02, 0.18] ×4.52 | 0.065±0.002 (0.04/0.29) [0.02, 0.10] ×7.92 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.032±0.018 (0.02/0.14) [0.01, 0.06] ×7.21 | 0.097±0.008 (0.05/0.46) [0.02, 0.19] ×8.47 | 0.070±0.004 (0.04/0.29) [0.02, 0.11] ×7.34 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.023±0.003 (0.01/0.05) [0.01, 0.04] ×3.57 | 0.108±0.013 (0.07/0.29) [0.03, 0.20] ×4.41 | 0.068±0.010 (0.04/0.33) [0.05, 0.18] ×8.78 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.032±0.009 (0.02/0.12) [0.01, 0.06] ×6.32 | 0.104±0.007 (0.06/0.45) [0.03, 0.20] ×7.68 | 0.070±0.007 (0.04/0.35) [0.05, 0.18] ×8.87 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.074±0.004 (0.06/0.11) [0.02, 0.21] ×1.85 | 0.155±0.046 (0.12/0.23) [0.04, 0.22] ×1.96 | 0.373±0.083 (0.29/0.54) [0.27, 0.40] ×1.91 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.091±0.008 (0.10/0.09) [0.03, 0.28] ×0.95 | 0.186±0.034 (0.13/0.34) [0.04, 0.27] ×2.68 | 0.400±0.115 (0.30/0.62) [0.35, 0.45] ×2.31 |
| nofill | trained:c04_p2_temporal | argmax | 0.076±0.003 (0.06/0.10) [0.05, 0.10] ×1.70 | 0.117±0.023 (0.09/0.19) [0.02, 0.18] ×2.20 | 0.115±0.006 (0.08/0.24) [0.09, 0.16] ×3.11 |
| nofill | trained:c04_p2_temporal | calibrated | 0.102±0.006 (0.09/0.13) [0.06, 0.11] ×1.49 | 0.127±0.019 (0.08/0.31) [0.02, 0.23] ×3.97 | 0.116±0.016 (0.07/0.28) [0.09, 0.18] ×4.11 |
| gaussian | trained:c04_p2_temporal | argmax | 0.026±0.008 (0.02/0.06) [0.01, 0.04] ×3.32 | 0.107±0.015 (0.07/0.28) [0.02, 0.19] ×4.15 | 0.078±0.005 (0.04/0.33) [0.03, 0.11] ×7.35 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.036±0.016 (0.02/0.13) [0.02, 0.06] ×5.97 | 0.104±0.008 (0.06/0.46) [0.02, 0.20] ×7.77 | 0.085±0.006 (0.05/0.33) [0.03, 0.13] ×6.71 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.028±0.003 (0.02/0.06) [0.02, 0.04] ×3.02 | 0.111±0.013 (0.07/0.28) [0.03, 0.20] ×4.06 | 0.080±0.010 (0.04/0.36) [0.06, 0.18] ×8.09 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.036±0.008 (0.02/0.12) [0.02, 0.06] ×5.27 | 0.111±0.007 (0.06/0.45) [0.03, 0.21] ×7.09 | 0.083±0.008 (0.05/0.38) [0.06, 0.19] ×8.06 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.060 | [+0.032, +0.091] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.009 | [-0.023, +0.036] | 0.644 | 0.502 | 33% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.028 | [+0.013, +0.078] | 0.032 | 0.027 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.003 | [+0.000, +0.007] | 0.001 | 0.143 | 100% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.004 | [-0.003, +0.017] | 0.237 | 0.466 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | argmax | hidden | water_change | +0.003 | [-0.013, +0.082] | 0.763 | 0.730 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | urban_gain | +0.057 | [+0.030, +0.091] | 0.001 | 0.001 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | forest_loss | +0.005 | [-0.032, +0.034] | 0.784 | 0.784 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | hidden | water_change | +0.025 | [-0.069, +0.045] | 0.526 | 0.334 | 40% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.076 | [+0.036, +0.094] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | forest_loss | +0.021 | [-0.015, +0.080] | 0.570 | 0.286 | 50% of 6 |
| nofill vs gaussian | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.019 | [+0.002, +0.073] | 0.045 | 0.051 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | urban_gain | -0.002 | [-0.004, +0.000] | 0.076 | 0.702 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | forest_loss | +0.007 | [+0.001, +0.015] | 0.021 | 0.079 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.000 | [-0.016, +0.076] | 0.883 | 0.884 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | urban_gain | +0.077 | [+0.039, +0.095] | 0.001 | 0.001 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | forest_loss | +0.015 | [-0.021, +0.071] | 0.833 | 0.498 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | hidden | water_change | +0.019 | [-0.065, +0.047] | 0.467 | 0.304 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | urban_gain | +0.008 | [-0.001, +0.020] | 0.107 | 0.446 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | forest_loss | -0.001 | [-0.003, +0.012] | 0.630 | 0.981 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | whole | water_change | +0.003 | [-0.001, +0.010] | 0.115 | 0.173 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | urban_gain | +0.013 | [+0.001, +0.028] | 0.001 | 0.279 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | forest_loss | -0.003 | [-0.008, +0.014] | 0.881 | 0.725 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c04_p2_temporal | whole | water_change | +0.007 | [-0.002, +0.013] | 0.186 | 0.058 | 40% of 5 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | urban_gain | +0.027 | [+0.006, +0.035] | 0.002 | 0.104 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | forest_loss | +0.009 | [-0.007, +0.046] | 0.529 | 0.490 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c04_p2_temporal | whole | water_change | -0.004 | [-0.008, +0.021] | 0.710 | 0.596 | 75% of 4 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | urban_gain | +0.017 | [+0.002, +0.096] | 0.001 | 0.009 | 83% of 6 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | forest_loss | +0.031 | [+0.002, +0.052] | 0.013 | 0.001 | 83% of 6 |
| calibrated vs argmax | true | trained:c04_p2_temporal | whole | water_change | +0.009 | [-0.006, +0.107] | 0.371 | 0.403 | 40% of 5 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.167±0.008 (0.11/0.37) [0.06, 0.32] ×3.44 | 0.213±0.043 (0.17/0.30) [0.03, 0.31] ×1.78 | 0.514±0.121 (0.48/0.55) [0.12, 0.54] ×1.18 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.223±0.009 (0.17/0.33) [0.09, 0.37] ×2.01 | 0.257±0.027 (0.18/0.45) [0.04, 0.39] ×2.53 | 0.555±0.146 (0.50/0.66) [0.19, 0.62] ×1.50 |
| nofill | trained:c04_p2_temporal | argmax | 0.116±0.005 (0.08/0.22) [0.07, 0.16] ×2.87 | 0.159±0.029 (0.12/0.24) [0.03, 0.25] ×1.99 | 0.175±0.019 (0.14/0.23) [0.02, 0.22] ×1.62 |
| nofill | trained:c04_p2_temporal | calibrated | 0.114±0.016 (0.08/0.21) [0.08, 0.16] ×2.64 | 0.179±0.033 (0.11/0.42) [0.02, 0.33] ×3.85 | 0.165±0.010 (0.13/0.26) [0.01, 0.24] ×2.24 |
| gaussian | trained:c04_p2_temporal | argmax | 0.038±0.003 (0.02/0.13) [0.02, 0.06] ×5.76 | 0.152±0.032 (0.10/0.37) [0.02, 0.28] ×3.85 | 0.125±0.008 (0.08/0.33) [0.01, 0.20] ×4.26 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.031±0.001 (0.02/0.18) [0.02, 0.05] ×10.88 | 0.141±0.014 (0.08/0.59) [0.02, 0.29] ×7.44 | 0.136±0.010 (0.09/0.34) [0.01, 0.21] ×4.01 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.041±0.005 (0.02/0.13) [0.02, 0.07] ×5.43 | 0.162±0.030 (0.10/0.38) [0.02, 0.31] ×3.65 | 0.101±0.019 (0.06/0.34) [0.02, 0.29] ×5.76 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.037±0.006 (0.02/0.20) [0.02, 0.06] ×9.98 | 0.149±0.018 (0.09/0.57) [0.02, 0.32] ×6.64 | 0.107±0.020 (0.06/0.36) [0.02, 0.30] ×5.81 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c04_p2_temporal (upper bound) | argmax | 0.038±0.006 (0.03/0.05) [0.01, 0.14] ×1.50 | 0.125±0.048 (0.09/0.19) [0.03, 0.17] ×2.06 | 0.271±0.059 (0.18/0.51) [0.21, 0.41] ×2.83 |
| true | trained:c04_p2_temporal (upper bound) | calibrated | 0.041±0.008 (0.06/0.04) [0.01, 0.18] ×0.73 | 0.148±0.040 (0.10/0.28) [0.04, 0.21] ×2.77 | 0.286±0.095 (0.19/0.58) [0.22, 0.41] ×3.34 |
| nofill | trained:c04_p2_temporal | argmax | 0.062±0.005 (0.05/0.08) [0.03, 0.07] ×1.45 | 0.095±0.021 (0.07/0.16) [0.02, 0.15] ×2.33 | 0.082±0.011 (0.05/0.25) [0.07, 0.12] ×5.01 |
| nofill | trained:c04_p2_temporal | calibrated | 0.099±0.013 (0.09/0.11) [0.04, 0.11] ×1.25 | 0.098±0.014 (0.06/0.24) [0.02, 0.17] ×4.03 | 0.088±0.019 (0.05/0.31) [0.07, 0.14] ×6.49 |
| gaussian | trained:c04_p2_temporal | argmax | 0.021±0.011 (0.01/0.04) [0.01, 0.03] ×2.80 | 0.083±0.006 (0.05/0.22) [0.02, 0.13] ×4.32 | 0.053±0.005 (0.03/0.32) [0.03, 0.09] ×11.31 |
| gaussian | trained:c04_p2_temporal | calibrated | 0.038±0.024 (0.02/0.12) [0.01, 0.07] ×4.91 | 0.084±0.004 (0.05/0.38) [0.03, 0.15] ×7.96 | 0.055±0.004 (0.03/0.31) [0.03, 0.10] ×10.18 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.023±0.005 (0.02/0.04) [0.01, 0.03] ×2.49 | 0.085±0.007 (0.05/0.23) [0.03, 0.14] ×4.30 | 0.065±0.008 (0.04/0.39) [0.04, 0.16] ×11.08 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.036±0.014 (0.02/0.10) [0.01, 0.06] ×4.24 | 0.091±0.003 (0.05/0.38) [0.03, 0.15] ×7.35 | 0.066±0.004 (0.04/0.40) [0.04, 0.16] ×10.93 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c04_p2_temporal | 0.038 | 0.100 | 0.430 |
| nofill | trained:c04_p2_temporal | 0.037 | 0.068 | 0.126 |
| gaussian | trained:c04_p2_temporal | 0.021 | 0.062 | 0.063 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | 0.022 | 0.064 | 0.070 |
