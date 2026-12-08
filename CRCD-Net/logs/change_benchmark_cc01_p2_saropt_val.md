# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: head:cc01_p2_saropt_s0, head:cc01_p2_saropt_s1, head:cc01_p2_saropt_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_cc01_p2_saropt.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.096±0.036 (0.06/0.34) [0.01, 0.19] ×7.15 | 0.200±0.021 (0.12/0.64) [0.07, 0.32] ×5.50 | 0.067±0.044 (0.05/0.19) [0.03, 0.22] ×7.63 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.187±0.026 (0.25/0.15) [0.00, 0.41] ×0.63 | 0.211±0.069 (0.20/0.23) [0.05, 0.33] ×1.14 | 0.176±0.020 (0.26/0.14) [0.03, 0.58] ×0.57 |
| nofill | head:cc01_p2_saropt | argmax | 0.066±0.009 (0.04/0.16) [0.01, 0.13] ×3.82 | 0.135±0.006 (0.08/0.62) [0.02, 0.27] ×8.28 | 0.044±0.002 (0.02/0.45) [0.02, 0.12] ×19.90 |
| nofill | head:cc01_p2_saropt | calibrated | 0.040±0.014 (0.09/0.03) [0.00, 0.09] ×0.38 | 0.190±0.030 (0.13/0.33) [0.02, 0.34] ×2.55 | 0.054±0.003 (0.03/0.19) [0.02, 0.23] ×6.12 |
| gaussian | head:cc01_p2_saropt | argmax | 0.013±0.006 (0.01/0.03) [0.00, 0.04] ×4.32 | 0.127±0.021 (0.07/0.56) [0.04, 0.23] ×7.90 | 0.038±0.002 (0.02/0.30) [0.02, 0.10] ×14.60 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.007±0.006 (0.01/0.00) [0.00, 0.02] ×0.31 | 0.106±0.037 (0.08/0.18) [0.03, 0.20] ×2.37 | 0.043±0.008 (0.03/0.11) [0.02, 0.10] ×3.95 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.030±0.007 (0.03/0.05) [0.00, 0.07] ×2.99 | 0.153±0.028 (0.09/0.54) [0.04, 0.28] ×6.24 | 0.050±0.006 (0.03/0.40) [0.02, 0.12] ×15.63 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.018±0.004 (0.04/0.01) [0.00, 0.05] ×0.41 | 0.146±0.048 (0.14/0.16) [0.03, 0.25] ×1.21 | 0.059±0.007 (0.03/0.24) [0.04, 0.15] ×7.32 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.084±0.029 (0.05/0.23) [0.01, 0.19] ×5.15 | 0.192±0.020 (0.12/0.54) [0.06, 0.29] ×4.66 | 0.079±0.047 (0.05/0.32) [0.02, 0.23] ×10.36 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.145±0.008 (0.23/0.11) [0.01, 0.43] ×0.47 | 0.208±0.052 (0.23/0.20) [0.07, 0.28] ×0.87 | 0.249±0.044 (0.26/0.25) [0.05, 0.60] ×1.05 |
| nofill | head:cc01_p2_saropt | argmax | 0.076±0.021 (0.05/0.19) [0.01, 0.17] ×4.40 | 0.166±0.012 (0.10/0.53) [0.04, 0.26] ×5.43 | 0.059±0.016 (0.03/0.43) [0.03, 0.17] ×15.17 |
| nofill | head:cc01_p2_saropt | calibrated | 0.115±0.011 (0.17/0.10) [0.01, 0.35] ×0.70 | 0.203±0.020 (0.17/0.25) [0.05, 0.30] ×1.43 | 0.126±0.013 (0.08/0.27) [0.04, 0.42] ×3.35 |
| gaussian | head:cc01_p2_saropt | argmax | 0.066±0.023 (0.04/0.16) [0.01, 0.17] ×4.49 | 0.163±0.020 (0.10/0.51) [0.06, 0.26] ×5.32 | 0.060±0.022 (0.03/0.37) [0.03, 0.18] ×13.33 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.109±0.009 (0.17/0.08) [0.01, 0.35] ×0.48 | 0.168±0.039 (0.15/0.19) [0.06, 0.25] ×1.30 | 0.142±0.027 (0.11/0.23) [0.05, 0.30] ×2.34 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.071±0.021 (0.05/0.16) [0.01, 0.18] ×4.20 | 0.175±0.021 (0.11/0.51) [0.06, 0.27] ×4.84 | 0.065±0.020 (0.04/0.41) [0.04, 0.19] ×13.81 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.110±0.017 (0.15/0.10) [0.01, 0.35] ×0.83 | 0.188±0.035 (0.20/0.18) [0.07, 0.25] ×0.91 | 0.123±0.020 (0.08/0.31) [0.05, 0.33] ×4.21 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.053 | [+0.010, +0.089] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.008 | [-0.049, +0.070] | 0.909 | 0.811 | 17% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.005 | [-0.034, +0.053] | 0.641 | 0.754 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.013 | [+0.000, +0.033] | 0.033 | 0.010 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.024 | [-0.001, +0.050] | 0.144 | 0.020 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.010 | [+0.002, +0.016] | 0.005 | 0.239 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.040 | [+0.010, +0.059] | 0.005 | 0.009 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | -0.015 | [-0.097, +0.049] | 0.543 | 0.517 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | -0.005 | [-0.047, +0.040] | 0.591 | 0.445 | 40% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.034 | [+0.002, +0.076] | 0.005 | 0.002 | 80% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.079 | [-0.021, +0.169] | 0.617 | 0.033 | 40% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.011 | [-0.013, +0.149] | 0.467 | 0.395 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.011 | [-0.002, +0.034] | 0.549 | 0.267 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.040 | [-0.015, +0.064] | 0.570 | 0.068 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.015 | [-0.003, +0.057] | 0.255 | 0.271 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.023 | [+0.002, +0.043] | 0.005 | 0.002 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.040 | [-0.025, +0.124] | 0.748 | 0.187 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | water_change | -0.004 | [-0.034, +0.090] | 0.603 | 0.498 | 25% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | urban_gain | +0.042 | [-0.004, +0.185] | 0.120 | 0.008 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | forest_loss | +0.015 | [-0.016, +0.023] | 0.326 | 0.627 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | water_change | +0.062 | [+0.010, +0.205] | 0.005 | 0.001 | 80% of 5 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | urban_gain | +0.051 | [-0.003, +0.182] | 0.109 | 0.008 | 67% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | forest_loss | +0.007 | [-0.012, +0.015] | 0.442 | 0.772 | 50% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | water_change | +0.087 | [+0.020, +0.147] | 0.001 | 0.001 | 100% of 4 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | urban_gain | +0.043 | [-0.005, +0.193] | 0.126 | 0.027 | 67% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | forest_loss | +0.040 | [+0.010, +0.043] | 0.001 | 0.058 | 83% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | water_change | +0.071 | [+0.009, +0.266] | 0.001 | 0.001 | 100% of 4 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | urban_gain | +0.071 | [-0.007, +0.244] | 0.126 | 0.020 | 67% of 6 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | forest_loss | +0.022 | [-0.008, +0.036] | 0.192 | 0.375 | 50% of 6 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | water_change | +0.188 | [+0.027, +0.535] | 0.001 | 0.001 | 100% of 4 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.159±0.062 (0.09/0.72) [0.03, 0.27] ×9.65 | 0.272±0.037 (0.18/0.63) [0.04, 0.43] ×3.75 | 0.109±0.032 (0.07/0.25) [0.02, 0.40] ×4.14 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.402±0.070 (0.42/0.39) [0.07, 0.49] ×0.96 | 0.322±0.079 (0.38/0.29) [0.09, 0.39] ×0.76 | 0.274±0.070 (0.49/0.19) [0.08, 0.83] ×0.41 |
| nofill | head:cc01_p2_saropt | argmax | 0.149±0.041 (0.09/0.61) [0.03, 0.27] ×8.02 | 0.229±0.012 (0.14/0.64) [0.03, 0.41] ×4.62 | 0.086±0.004 (0.05/0.44) [0.01, 0.32] ×9.44 |
| nofill | head:cc01_p2_saropt | calibrated | 0.310±0.063 (0.31/0.33) [0.06, 0.45] ×1.20 | 0.297±0.039 (0.26/0.36) [0.05, 0.43] ×1.39 | 0.155±0.029 (0.12/0.25) [0.03, 0.70] ×2.26 |
| gaussian | head:cc01_p2_saropt | argmax | 0.124±0.047 (0.07/0.48) [0.02, 0.25] ×8.14 | 0.226±0.023 (0.14/0.58) [0.04, 0.39] ×4.20 | 0.099±0.010 (0.06/0.33) [0.02, 0.40] ×6.01 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.298±0.034 (0.33/0.27) [0.07, 0.43] ×0.86 | 0.270±0.067 (0.26/0.28) [0.07, 0.36] ×1.08 | 0.206±0.061 (0.22/0.20) [0.05, 0.69] ×1.00 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.133±0.039 (0.08/0.50) [0.03, 0.25] ×7.58 | 0.248±0.026 (0.16/0.59) [0.05, 0.41] ×3.78 | 0.106±0.011 (0.06/0.41) [0.02, 0.39] ×6.94 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.280±0.058 (0.27/0.32) [0.05, 0.43] ×1.44 | 0.295±0.059 (0.33/0.27) [0.10, 0.36] ×0.80 | 0.163±0.017 (0.12/0.29) [0.06, 0.71] ×2.55 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.052±0.017 (0.03/0.12) [0.01, 0.13] ×4.18 | 0.157±0.016 (0.09/0.48) [0.07, 0.22] ×5.18 | 0.068±0.049 (0.04/0.41) [0.01, 0.14] ×18.34 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.066±0.010 (0.14/0.04) [0.00, 0.34] ×0.37 | 0.148±0.040 (0.15/0.15) [0.07, 0.21] ×0.94 | 0.233±0.031 (0.18/0.33) [0.03, 0.60] ×1.88 |
| nofill | head:cc01_p2_saropt | argmax | 0.046±0.013 (0.03/0.10) [0.01, 0.12] ×3.62 | 0.137±0.013 (0.08/0.47) [0.04, 0.20] ×5.89 | 0.044±0.022 (0.02/0.41) [0.01, 0.11] ×22.50 |
| nofill | head:cc01_p2_saropt | calibrated | 0.057±0.008 (0.10/0.04) [0.00, 0.28] ×0.59 | 0.151±0.012 (0.13/0.19) [0.05, 0.22] ×1.46 | 0.106±0.014 (0.06/0.30) [0.01, 0.31] ×4.74 |
| gaussian | head:cc01_p2_saropt | argmax | 0.043±0.014 (0.03/0.09) [0.01, 0.13] ×3.69 | 0.136±0.019 (0.08/0.47) [0.06, 0.20] ×5.96 | 0.045±0.025 (0.02/0.41) [0.01, 0.10] ×22.72 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.055±0.012 (0.10/0.04) [0.00, 0.28] ×0.39 | 0.117±0.026 (0.10/0.14) [0.06, 0.17] ×1.42 | 0.111±0.032 (0.07/0.27) [0.02, 0.15] ×4.06 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.046±0.013 (0.03/0.09) [0.01, 0.13] ×3.46 | 0.144±0.019 (0.09/0.46) [0.06, 0.20] ×5.46 | 0.047±0.023 (0.03/0.41) [0.01, 0.11] ×22.61 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.058±0.011 (0.10/0.05) [0.00, 0.28] ×0.70 | 0.131±0.023 (0.14/0.13) [0.06, 0.18] ×0.96 | 0.098±0.026 (0.06/0.33) [0.01, 0.25] ×6.33 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.087±0.031 (0.06/0.21) [0.01, 0.21] ×4.52 | 0.216±0.024 (0.13/0.59) [0.06, 0.33] ×4.55 | 0.072±0.052 (0.05/0.20) [0.03, 0.19] ×7.66 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.131±0.013 (0.19/0.10) [0.00, 0.42] ×0.57 | 0.228±0.066 (0.23/0.23) [0.05, 0.33] ×0.96 | 0.180±0.017 (0.25/0.15) [0.04, 0.59] ×0.64 |
| nofill | head:cc01_p2_saropt | argmax | 0.096±0.075 (0.06/0.25) [0.06, 0.15] ×4.69 | 0.134±0.017 (0.08/0.39) [0.02, 0.25] ×4.99 | 0.045±0.006 (0.02/0.40) [0.03, 0.10] ×16.85 |
| nofill | head:cc01_p2_saropt | calibrated | 0.071±0.074 (0.06/0.08) [0.05, 0.17] ×1.29 | 0.149±0.034 (0.14/0.17) [0.02, 0.22] ×1.31 | 0.059±0.007 (0.04/0.20) [0.04, 0.20] ×5.60 |
| gaussian | head:cc01_p2_saropt | argmax | 0.019±0.003 (0.01/0.11) [0.01, 0.07] ×10.86 | 0.089±0.021 (0.05/0.50) [0.02, 0.21] ×9.97 | 0.027±0.008 (0.01/0.23) [0.02, 0.09] ×17.97 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.019±0.004 (0.01/0.06) [0.00, 0.08] ×4.85 | 0.085±0.030 (0.06/0.19) [0.02, 0.19] ×3.09 | 0.032±0.016 (0.02/0.12) [0.02, 0.08] ×7.82 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.021±0.001 (0.01/0.12) [0.01, 0.07] ×10.74 | 0.086±0.014 (0.05/0.50) [0.02, 0.21] ×10.43 | 0.042±0.013 (0.02/0.30) [0.02, 0.09] ×15.71 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.020±0.002 (0.01/0.07) [0.00, 0.07] ×6.58 | 0.080±0.022 (0.05/0.19) [0.02, 0.19] ×3.36 | 0.052±0.012 (0.03/0.20) [0.03, 0.10] ×7.09 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.084±0.029 (0.05/0.23) [0.01, 0.19] ×5.15 | 0.192±0.020 (0.12/0.54) [0.06, 0.29] ×4.66 | 0.079±0.047 (0.05/0.32) [0.02, 0.23] ×10.36 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.145±0.008 (0.23/0.11) [0.01, 0.43] ×0.47 | 0.208±0.052 (0.23/0.20) [0.07, 0.28] ×0.87 | 0.249±0.044 (0.26/0.25) [0.05, 0.60] ×1.05 |
| nofill | head:cc01_p2_saropt | argmax | 0.092±0.057 (0.06/0.25) [0.05, 0.15] ×5.23 | 0.151±0.008 (0.09/0.44) [0.04, 0.24] ×4.86 | 0.056±0.013 (0.03/0.45) [0.03, 0.17] ×16.52 |
| nofill | head:cc01_p2_saropt | calibrated | 0.099±0.052 (0.10/0.10) [0.05, 0.27] ×1.08 | 0.168±0.018 (0.16/0.18) [0.05, 0.23] ×1.17 | 0.105±0.007 (0.07/0.28) [0.04, 0.39] ×4.44 |
| gaussian | head:cc01_p2_saropt | argmax | 0.032±0.006 (0.02/0.16) [0.01, 0.09] ×9.36 | 0.117±0.018 (0.07/0.49) [0.03, 0.22] ×7.27 | 0.043±0.015 (0.02/0.34) [0.02, 0.16] ×17.42 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.037±0.003 (0.02/0.08) [0.01, 0.13] ×3.37 | 0.120±0.030 (0.09/0.19) [0.04, 0.21] ×1.96 | 0.076±0.035 (0.05/0.23) [0.02, 0.24] ×5.88 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.033±0.004 (0.02/0.17) [0.01, 0.08] ×9.25 | 0.114±0.013 (0.06/0.49) [0.03, 0.22] ×7.48 | 0.055±0.018 (0.03/0.39) [0.03, 0.17] ×15.91 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.035±0.003 (0.02/0.10) [0.01, 0.11] ×4.69 | 0.113±0.019 (0.09/0.18) [0.03, 0.20] ×2.03 | 0.093±0.019 (0.06/0.30) [0.04, 0.27] ×5.67 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.069 | [+0.038, +0.093] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.042 | [-0.011, +0.087] | 0.188 | 0.015 | 50% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.020 | [-0.026, +0.055] | 0.134 | 0.069 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.002 | [-0.004, +0.004] | 0.241 | 0.076 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | -0.003 | [-0.014, +0.008] | 0.652 | 0.276 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.012 | [+0.003, +0.014] | 0.005 | 0.110 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.067 | [+0.038, +0.090] | 0.001 | 0.001 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.045 | [-0.008, +0.090] | 0.169 | 0.003 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | +0.008 | [-0.030, +0.045] | 0.258 | 0.133 | 60% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.053 | [+0.039, +0.126] | 0.001 | 0.004 | 100% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.054 | [-0.017, +0.074] | 0.190 | 0.043 | 50% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.034 | [+0.001, +0.143] | 0.044 | 0.027 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.001 | [-0.008, +0.005] | 0.389 | 0.592 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | -0.007 | [-0.018, +0.009] | 0.423 | 0.227 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.023 | [+0.013, +0.060] | 0.001 | 0.054 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.053 | [+0.040, +0.123] | 0.001 | 0.004 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.061 | [-0.007, +0.083] | 0.128 | 0.011 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.011 | [-0.018, +0.100] | 0.178 | 0.143 | 75% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | urban_gain | +0.002 | [-0.005, +0.036] | 0.479 | 0.456 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | forest_loss | +0.001 | [-0.021, +0.005] | 0.929 | 0.972 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | water_change | +0.042 | [+0.007, +0.146] | 0.001 | 0.001 | 100% of 4 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | urban_gain | +0.006 | [-0.005, +0.046] | 0.260 | 0.275 | 50% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | forest_loss | +0.007 | [-0.017, +0.016] | 0.577 | 0.670 | 50% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | water_change | +0.028 | [+0.004, +0.086] | 0.001 | 0.001 | 100% of 4 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | urban_gain | +0.018 | [-0.007, +0.136] | 0.337 | 0.265 | 67% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | forest_loss | +0.020 | [-0.011, +0.031] | 0.227 | 0.379 | 50% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | water_change | +0.052 | [+0.008, +0.228] | 0.001 | 0.001 | 100% of 4 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | urban_gain | +0.071 | [-0.007, +0.244] | 0.126 | 0.020 | 67% of 6 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | forest_loss | +0.022 | [-0.008, +0.036] | 0.192 | 0.375 | 50% of 6 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | water_change | +0.188 | [+0.027, +0.535] | 0.001 | 0.001 | 100% of 4 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.159±0.062 (0.09/0.72) [0.03, 0.27] ×9.65 | 0.272±0.037 (0.18/0.63) [0.04, 0.43] ×3.75 | 0.109±0.032 (0.07/0.25) [0.02, 0.40] ×4.14 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.402±0.070 (0.42/0.39) [0.07, 0.49] ×0.96 | 0.322±0.079 (0.38/0.29) [0.09, 0.39] ×0.76 | 0.274±0.070 (0.49/0.19) [0.08, 0.83] ×0.41 |
| nofill | head:cc01_p2_saropt | argmax | 0.121±0.024 (0.07/0.53) [0.03, 0.23] ×8.20 | 0.213±0.017 (0.14/0.52) [0.03, 0.37] ×3.96 | 0.089±0.005 (0.05/0.47) [0.01, 0.35] ×9.58 |
| nofill | head:cc01_p2_saropt | calibrated | 0.200±0.007 (0.21/0.20) [0.05, 0.30] ×1.05 | 0.253±0.039 (0.26/0.26) [0.07, 0.33] ×1.02 | 0.140±0.019 (0.10/0.27) [0.03, 0.65] ×2.84 |
| gaussian | head:cc01_p2_saropt | argmax | 0.052±0.012 (0.03/0.47) [0.01, 0.14] ×17.98 | 0.164±0.024 (0.10/0.56) [0.03, 0.35] ×5.78 | 0.071±0.016 (0.04/0.30) [0.01, 0.42] ×8.24 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.080±0.006 (0.05/0.28) [0.02, 0.22] ×6.02 | 0.192±0.060 (0.15/0.26) [0.04, 0.31] ×1.64 | 0.119±0.059 (0.10/0.20) [0.02, 0.71] ×3.08 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.053±0.006 (0.03/0.48) [0.02, 0.13] ×17.46 | 0.164±0.018 (0.10/0.57) [0.03, 0.35] ×5.83 | 0.098±0.021 (0.06/0.39) [0.01, 0.42] ×7.83 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.066±0.009 (0.04/0.31) [0.01, 0.18] ×8.63 | 0.181±0.035 (0.15/0.25) [0.04, 0.30] ×1.72 | 0.151±0.017 (0.11/0.29) [0.05, 0.71] ×2.93 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.052±0.017 (0.03/0.12) [0.01, 0.13] ×4.18 | 0.157±0.016 (0.09/0.48) [0.07, 0.22] ×5.18 | 0.068±0.049 (0.04/0.41) [0.01, 0.14] ×18.34 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.066±0.010 (0.14/0.04) [0.00, 0.34] ×0.37 | 0.148±0.040 (0.15/0.15) [0.07, 0.21] ×0.94 | 0.233±0.031 (0.18/0.33) [0.03, 0.60] ×1.88 |
| nofill | head:cc01_p2_saropt | argmax | 0.080±0.070 (0.05/0.19) [0.05, 0.10] ×4.59 | 0.124±0.005 (0.07/0.39) [0.04, 0.18] ×5.38 | 0.039±0.017 (0.02/0.43) [0.01, 0.10] ×25.40 |
| nofill | head:cc01_p2_saropt | calibrated | 0.077±0.063 (0.08/0.08) [0.05, 0.27] ×1.09 | 0.124±0.010 (0.12/0.14) [0.04, 0.17] ×1.26 | 0.082±0.011 (0.05/0.31) [0.02, 0.25] ×6.49 |
| gaussian | head:cc01_p2_saropt | argmax | 0.023±0.004 (0.01/0.09) [0.01, 0.06] ×7.48 | 0.097±0.017 (0.05/0.45) [0.03, 0.17] ×8.13 | 0.032±0.015 (0.02/0.40) [0.01, 0.09] ×29.17 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.019±0.003 (0.01/0.04) [0.00, 0.07] ×2.79 | 0.086±0.019 (0.06/0.14) [0.03, 0.14] ×2.15 | 0.055±0.025 (0.03/0.25) [0.01, 0.11] ×9.48 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.024±0.003 (0.01/0.10) [0.01, 0.06] ×7.47 | 0.093±0.011 (0.05/0.44) [0.03, 0.17] ×8.43 | 0.037±0.016 (0.02/0.39) [0.01, 0.09] ×26.26 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.022±0.001 (0.01/0.05) [0.00, 0.08] ×3.83 | 0.080±0.012 (0.06/0.13) [0.03, 0.14] ×2.21 | 0.065±0.019 (0.04/0.30) [0.01, 0.17] ×9.18 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.098±0.039 (0.06/0.30) [0.01, 0.23] ×6.42 | 0.205±0.025 (0.13/0.57) [0.06, 0.31] ×4.64 | 0.082±0.064 (0.05/0.28) [0.02, 0.20] ×10.25 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.177±0.017 (0.24/0.14) [0.01, 0.44] ×0.63 | 0.233±0.054 (0.26/0.22) [0.07, 0.31] ×0.85 | 0.237±0.020 (0.29/0.21) [0.05, 0.66] ×0.79 |
| nofill | head:cc01_p2_saropt | argmax | 0.056±0.017 (0.04/0.10) [0.01, 0.12] ×2.69 | 0.135±0.001 (0.08/0.56) [0.02, 0.26] ×7.28 | 0.033±0.005 (0.02/0.50) [0.02, 0.08] ×31.12 |
| nofill | head:cc01_p2_saropt | calibrated | 0.047±0.013 (0.14/0.03) [0.00, 0.13] ×0.23 | 0.188±0.029 (0.14/0.29) [0.02, 0.31] ×2.07 | 0.053±0.001 (0.03/0.25) [0.03, 0.17] ×8.58 |
| gaussian | head:cc01_p2_saropt | argmax | 0.019±0.005 (0.02/0.04) [0.00, 0.09] ×3.08 | 0.128±0.023 (0.07/0.50) [0.04, 0.21] ×6.80 | 0.022±0.007 (0.01/0.35) [0.02, 0.04] ×32.99 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.014±0.006 (0.05/0.01) [0.00, 0.05] ×0.16 | 0.093±0.037 (0.07/0.16) [0.03, 0.15] ×2.29 | 0.027±0.009 (0.01/0.16) [0.02, 0.05] ×11.45 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.024±0.009 (0.03/0.03) [0.00, 0.07] ×1.80 | 0.168±0.042 (0.11/0.42) [0.05, 0.26] ×4.20 | 0.039±0.013 (0.02/0.44) [0.03, 0.07] ×25.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.015±0.005 (0.09/0.01) [0.00, 0.05] ×0.25 | 0.121±0.046 (0.15/0.10) [0.03, 0.16] ×0.74 | 0.054±0.017 (0.03/0.31) [0.03, 0.10] ×11.97 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.084±0.029 (0.05/0.23) [0.01, 0.19] ×5.15 | 0.192±0.020 (0.12/0.54) [0.06, 0.29] ×4.66 | 0.079±0.047 (0.05/0.32) [0.02, 0.23] ×10.36 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.145±0.008 (0.23/0.11) [0.01, 0.43] ×0.47 | 0.208±0.052 (0.23/0.20) [0.07, 0.28] ×0.87 | 0.249±0.044 (0.26/0.25) [0.05, 0.60] ×1.05 |
| nofill | head:cc01_p2_saropt | argmax | 0.059±0.016 (0.04/0.11) [0.01, 0.13] ×2.94 | 0.145±0.005 (0.08/0.53) [0.03, 0.25] ×6.33 | 0.042±0.008 (0.02/0.45) [0.02, 0.14] ×22.24 |
| nofill | head:cc01_p2_saropt | calibrated | 0.070±0.005 (0.15/0.05) [0.00, 0.22] ×0.32 | 0.183±0.017 (0.14/0.25) [0.03, 0.29] ×1.74 | 0.084±0.010 (0.05/0.27) [0.03, 0.34] ×5.59 |
| gaussian | head:cc01_p2_saropt | argmax | 0.041±0.011 (0.03/0.08) [0.01, 0.13] ×3.13 | 0.140±0.020 (0.08/0.49) [0.05, 0.22] ×6.03 | 0.033±0.011 (0.02/0.36) [0.02, 0.11] ×23.80 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.052±0.004 (0.14/0.03) [0.00, 0.21] ×0.22 | 0.112±0.039 (0.09/0.16) [0.04, 0.17] ×1.83 | 0.055±0.011 (0.03/0.22) [0.02, 0.16] ×7.22 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.046±0.012 (0.04/0.07) [0.01, 0.12] ×2.39 | 0.169±0.031 (0.11/0.44) [0.07, 0.25] ×4.35 | 0.048±0.015 (0.03/0.42) [0.03, 0.15] ×19.53 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.055±0.005 (0.13/0.04) [0.00, 0.20] ×0.37 | 0.137±0.041 (0.16/0.12) [0.04, 0.18] ×0.79 | 0.080±0.022 (0.05/0.31) [0.03, 0.23] ×7.79 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.033 | [+0.006, +0.050] | 0.005 | 0.001 | 80% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.008 | [-0.037, +0.074] | 0.987 | 0.825 | 50% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.011 | [-0.001, +0.055] | 0.075 | 0.046 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.002 | [-0.019, +0.005] | 0.743 | 0.588 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.034 | [+0.009, +0.055] | 0.002 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.013 | [+0.009, +0.031] | 0.005 | 0.002 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.031 | [+0.005, +0.054] | 0.005 | 0.001 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | -0.026 | [-0.090, +0.046] | 0.497 | 0.320 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | -0.002 | [-0.022, +0.033] | 0.750 | 0.638 | 40% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.034 | [+0.000, +0.082] | 0.054 | 0.001 | 60% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.091 | [-0.014, +0.178] | 0.530 | 0.041 | 67% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.027 | [+0.008, +0.137] | 0.001 | 0.025 | 100% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.001 | [-0.001, +0.004] | 0.136 | 0.435 | 80% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.025 | [-0.005, +0.037] | 0.237 | 0.119 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.021 | [-0.000, +0.071] | 0.078 | 0.078 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.033 | [+0.000, +0.079] | 0.042 | 0.001 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.066 | [-0.024, +0.162] | 0.565 | 0.112 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.006 | [-0.012, +0.073] | 0.415 | 0.260 | 60% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | urban_gain | +0.013 | [-0.008, +0.085] | 0.468 | 0.276 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | forest_loss | -0.030 | [-0.080, +0.014] | 0.251 | 0.127 | 17% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | water_change | +0.031 | [+0.003, +0.108] | 0.005 | 0.001 | 80% of 5 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | urban_gain | +0.016 | [-0.007, +0.090] | 0.458 | 0.247 | 50% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | forest_loss | -0.026 | [-0.053, +0.009] | 0.166 | 0.048 | 17% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | water_change | +0.024 | [+0.002, +0.071] | 0.001 | 0.002 | 100% of 4 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | urban_gain | +0.016 | [-0.012, +0.099] | 0.467 | 0.311 | 33% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | forest_loss | +0.038 | [-0.003, +0.047] | 0.106 | 0.084 | 67% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | water_change | +0.044 | [+0.005, +0.190] | 0.005 | 0.001 | 80% of 5 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | urban_gain | +0.071 | [-0.007, +0.244] | 0.126 | 0.020 | 67% of 6 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | forest_loss | +0.022 | [-0.008, +0.036] | 0.192 | 0.375 | 50% of 6 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | water_change | +0.188 | [+0.027, +0.535] | 0.001 | 0.001 | 100% of 4 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.159±0.062 (0.09/0.72) [0.03, 0.27] ×9.65 | 0.272±0.037 (0.18/0.63) [0.04, 0.43] ×3.75 | 0.109±0.032 (0.07/0.25) [0.02, 0.40] ×4.14 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.402±0.070 (0.42/0.39) [0.07, 0.49] ×0.96 | 0.322±0.079 (0.38/0.29) [0.09, 0.39] ×0.76 | 0.274±0.070 (0.49/0.19) [0.08, 0.83] ×0.41 |
| nofill | head:cc01_p2_saropt | argmax | 0.107±0.027 (0.07/0.33) [0.03, 0.19] ×5.53 | 0.216±0.006 (0.13/0.65) [0.02, 0.39] ×5.05 | 0.061±0.006 (0.03/0.43) [0.01, 0.25] ×12.94 |
| nofill | head:cc01_p2_saropt | calibrated | 0.181±0.022 (0.22/0.16) [0.01, 0.27] ×0.73 | 0.294±0.038 (0.25/0.37) [0.03, 0.44] ×1.51 | 0.117±0.028 (0.08/0.24) [0.01, 0.51] ×3.14 |
| gaussian | head:cc01_p2_saropt | argmax | 0.082±0.018 (0.05/0.22) [0.02, 0.18] ×5.01 | 0.192±0.026 (0.12/0.56) [0.04, 0.33] ×4.81 | 0.051±0.006 (0.03/0.33) [0.00, 0.20] ×12.40 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.165±0.025 (0.35/0.11) [0.00, 0.26] ×0.36 | 0.166±0.062 (0.13/0.22) [0.04, 0.25] ×1.60 | 0.075±0.008 (0.05/0.19) [0.01, 0.27] ×4.18 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.083±0.022 (0.06/0.19) [0.02, 0.15] ×4.15 | 0.247±0.046 (0.16/0.53) [0.05, 0.38] ×3.38 | 0.077±0.015 (0.04/0.40) [0.01, 0.27] ×10.21 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.149±0.019 (0.21/0.12) [0.01, 0.23] ×0.62 | 0.221±0.072 (0.28/0.18) [0.04, 0.26] ×0.67 | 0.121±0.028 (0.08/0.29) [0.03, 0.38] ×4.36 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.052±0.017 (0.03/0.12) [0.01, 0.13] ×4.18 | 0.157±0.016 (0.09/0.48) [0.07, 0.22] ×5.18 | 0.068±0.049 (0.04/0.41) [0.01, 0.14] ×18.34 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.066±0.010 (0.14/0.04) [0.00, 0.34] ×0.37 | 0.148±0.040 (0.15/0.15) [0.07, 0.21] ×0.94 | 0.233±0.031 (0.18/0.33) [0.03, 0.60] ×1.88 |
| nofill | head:cc01_p2_saropt | argmax | 0.039±0.011 (0.03/0.06) [0.01, 0.09] ×2.38 | 0.114±0.008 (0.07/0.46) [0.02, 0.19] ×7.06 | 0.031±0.010 (0.02/0.48) [0.01, 0.10] ×34.15 |
| nofill | head:cc01_p2_saropt | calibrated | 0.037±0.004 (0.11/0.02) [0.00, 0.18] ×0.23 | 0.126±0.005 (0.10/0.18) [0.03, 0.20] ×1.87 | 0.067±0.006 (0.04/0.32) [0.01, 0.22] ×8.73 |
| gaussian | head:cc01_p2_saropt | argmax | 0.027±0.009 (0.02/0.04) [0.01, 0.09] ×2.72 | 0.117±0.018 (0.07/0.45) [0.05, 0.17] ×6.74 | 0.025±0.013 (0.01/0.41) [0.01, 0.07] ×38.39 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.025±0.009 (0.08/0.01) [0.00, 0.17] ×0.19 | 0.084±0.026 (0.06/0.13) [0.03, 0.13] ×1.96 | 0.044±0.016 (0.02/0.25) [0.01, 0.09] ×11.11 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.033±0.009 (0.03/0.04) [0.01, 0.10] ×2.00 | 0.135±0.024 (0.08/0.39) [0.07, 0.19] ×4.91 | 0.036±0.016 (0.02/0.44) [0.01, 0.09] ×31.48 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.030±0.005 (0.09/0.02) [0.00, 0.18] ×0.31 | 0.092±0.023 (0.10/0.09) [0.04, 0.12] ×0.86 | 0.059±0.021 (0.03/0.34) [0.01, 0.15] ×12.17 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.088±0.035 (0.06/0.26) [0.01, 0.20] ×5.94 | 0.205±0.023 (0.13/0.56) [0.07, 0.29] ×4.56 | 0.094±0.066 (0.06/0.31) [0.03, 0.35] ×9.23 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.153±0.012 (0.22/0.12) [0.01, 0.41] ×0.56 | 0.227±0.055 (0.25/0.21) [0.08, 0.30] ×0.85 | 0.278±0.044 (0.33/0.25) [0.05, 0.71] ×0.82 |
| nofill | head:cc01_p2_saropt | argmax | 0.063±0.025 (0.04/0.13) [0.03, 0.07] ×3.35 | 0.121±0.017 (0.08/0.30) [0.02, 0.22] ×3.83 | 0.042±0.012 (0.02/0.46) [0.02, 0.20] ×24.05 |
| nofill | head:cc01_p2_saropt | calibrated | 0.049±0.025 (0.06/0.04) [0.01, 0.10] ×0.61 | 0.104±0.032 (0.12/0.09) [0.01, 0.15] ×0.79 | 0.068±0.007 (0.04/0.27) [0.03, 0.39] ×7.15 |
| gaussian | head:cc01_p2_saropt | argmax | 0.016±0.004 (0.01/0.09) [0.01, 0.02] ×10.36 | 0.075±0.019 (0.04/0.46) [0.02, 0.17] ×11.01 | 0.025±0.005 (0.01/0.33) [0.01, 0.11] ×26.92 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.013±0.003 (0.01/0.03) [0.00, 0.02] ×3.87 | 0.058±0.030 (0.04/0.17) [0.02, 0.13] ×4.41 | 0.040±0.014 (0.02/0.22) [0.01, 0.14] ×11.01 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.018±0.002 (0.01/0.09) [0.01, 0.02] ×9.37 | 0.079±0.016 (0.04/0.45) [0.02, 0.18] ×10.04 | 0.045±0.013 (0.02/0.40) [0.02, 0.18] ×19.24 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.016±0.002 (0.01/0.05) [0.01, 0.02] ×4.63 | 0.065±0.023 (0.04/0.16) [0.02, 0.14] ×3.64 | 0.065±0.012 (0.04/0.30) [0.02, 0.21] ×8.68 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.084±0.029 (0.05/0.23) [0.01, 0.19] ×5.15 | 0.192±0.020 (0.12/0.54) [0.06, 0.29] ×4.66 | 0.079±0.047 (0.05/0.32) [0.02, 0.23] ×10.36 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.145±0.008 (0.23/0.11) [0.01, 0.43] ×0.47 | 0.208±0.052 (0.23/0.20) [0.07, 0.28] ×0.87 | 0.249±0.044 (0.26/0.25) [0.05, 0.60] ×1.05 |
| nofill | head:cc01_p2_saropt | argmax | 0.064±0.021 (0.04/0.13) [0.03, 0.08] ×3.12 | 0.126±0.012 (0.08/0.32) [0.02, 0.22] ×4.06 | 0.042±0.012 (0.02/0.44) [0.02, 0.16] ×23.37 |
| nofill | head:cc01_p2_saropt | calibrated | 0.062±0.016 (0.09/0.05) [0.02, 0.18] ×0.53 | 0.110±0.023 (0.12/0.10) [0.02, 0.16] ×0.87 | 0.073±0.009 (0.04/0.27) [0.03, 0.35] ×6.56 |
| gaussian | head:cc01_p2_saropt | argmax | 0.021±0.004 (0.01/0.10) [0.02, 0.03] ×8.49 | 0.083±0.018 (0.05/0.46) [0.02, 0.18] ×9.86 | 0.027±0.005 (0.01/0.34) [0.01, 0.10] ×25.81 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.020±0.002 (0.01/0.04) [0.00, 0.03] ×3.02 | 0.064±0.030 (0.04/0.17) [0.02, 0.14] ×3.77 | 0.044±0.014 (0.03/0.22) [0.01, 0.14] ×9.87 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.022±0.002 (0.01/0.10) [0.02, 0.03] ×7.73 | 0.087±0.013 (0.05/0.44) [0.03, 0.19] ×9.08 | 0.045±0.013 (0.02/0.39) [0.02, 0.15] ×19.15 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.023±0.003 (0.01/0.05) [0.01, 0.03] ×3.64 | 0.071±0.022 (0.05/0.16) [0.02, 0.15] ×3.11 | 0.070±0.013 (0.04/0.30) [0.02, 0.20] ×8.01 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.045 | [+0.015, +0.053] | 0.001 | 0.001 | 100% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.045 | [-0.015, +0.105] | 0.251 | 0.046 | 50% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.013 | [-0.003, +0.098] | 0.160 | 0.036 | 100% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.001 | [-0.002, +0.003] | 0.233 | 0.120 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.003 | [-0.003, +0.019] | 0.154 | 0.336 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.015 | [+0.010, +0.074] | 0.005 | 0.001 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.043 | [+0.016, +0.051] | 0.001 | 0.001 | 100% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.042 | [-0.025, +0.102] | 0.376 | 0.095 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | -0.003 | [-0.019, +0.043] | 0.861 | 0.752 | 75% of 4 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.037 | [+0.003, +0.084] | 0.037 | 0.002 | 60% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.040 | [-0.017, +0.065] | 0.390 | 0.228 | 50% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.030 | [-0.008, +0.296] | 0.145 | 0.028 | 100% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.003 | [-0.000, +0.007] | 0.056 | 0.060 | 100% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.006 | [-0.005, +0.026] | 0.202 | 0.276 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.026 | [-0.006, +0.100] | 0.146 | 0.032 | 80% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.034 | [+0.002, +0.082] | 0.037 | 0.002 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.033 | [-0.031, +0.064] | 0.636 | 0.332 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.005 | [-0.004, +0.191] | 0.505 | 0.529 | 75% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | urban_gain | +0.001 | [-0.008, +0.008] | 0.873 | 0.825 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | forest_loss | -0.012 | [-0.043, +0.002] | 0.242 | 0.014 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | water_change | +0.027 | [-0.000, +0.095] | 0.077 | 0.002 | 60% of 5 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | urban_gain | -0.001 | [-0.012, +0.007] | 0.822 | 0.885 | 33% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | forest_loss | -0.015 | [-0.041, +0.001] | 0.117 | 0.011 | 17% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | water_change | +0.016 | [-0.004, +0.049] | 0.164 | 0.052 | 33% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | urban_gain | +0.001 | [-0.023, +0.101] | 0.997 | 0.937 | 33% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | forest_loss | -0.017 | [-0.057, +0.001] | 0.061 | 0.305 | 17% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | water_change | +0.035 | [+0.003, +0.209] | 0.001 | 0.003 | 100% of 4 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | urban_gain | +0.071 | [-0.007, +0.244] | 0.126 | 0.020 | 67% of 6 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | forest_loss | +0.022 | [-0.008, +0.036] | 0.192 | 0.375 | 50% of 6 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | water_change | +0.188 | [+0.027, +0.535] | 0.001 | 0.001 | 100% of 4 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.159±0.062 (0.09/0.72) [0.03, 0.27] ×9.65 | 0.272±0.037 (0.18/0.63) [0.04, 0.43] ×3.75 | 0.109±0.032 (0.07/0.25) [0.02, 0.40] ×4.14 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.402±0.070 (0.42/0.39) [0.07, 0.49] ×0.96 | 0.322±0.079 (0.38/0.29) [0.09, 0.39] ×0.76 | 0.274±0.070 (0.49/0.19) [0.08, 0.83] ×0.41 |
| nofill | head:cc01_p2_saropt | argmax | 0.078±0.005 (0.05/0.26) [0.04, 0.11] ×5.63 | 0.174±0.014 (0.11/0.39) [0.02, 0.33] ×3.51 | 0.059±0.010 (0.03/0.39) [0.00, 0.28] ×12.94 |
| nofill | head:cc01_p2_saropt | calibrated | 0.129±0.011 (0.17/0.11) [0.03, 0.20] ×0.70 | 0.155±0.047 (0.18/0.14) [0.02, 0.21] ×0.79 | 0.087±0.010 (0.06/0.20) [0.00, 0.58] ×3.59 |
| gaussian | head:cc01_p2_saropt | argmax | 0.026±0.002 (0.01/0.22) [0.01, 0.04] ×16.46 | 0.107±0.030 (0.06/0.51) [0.02, 0.26] ×8.40 | 0.047±0.007 (0.03/0.29) [0.00, 0.19] ×11.77 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.038±0.006 (0.02/0.13) [0.01, 0.05] ×5.77 | 0.078±0.055 (0.05/0.20) [0.02, 0.19] ×3.68 | 0.062±0.008 (0.04/0.18) [0.01, 0.25] ×5.04 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.028±0.001 (0.02/0.21) [0.02, 0.04] ×13.94 | 0.117±0.028 (0.07/0.50) [0.02, 0.30] ×7.36 | 0.074±0.013 (0.04/0.38) [0.01, 0.28] ×9.94 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.040±0.008 (0.02/0.15) [0.02, 0.05] ×6.71 | 0.092±0.044 (0.06/0.19) [0.02, 0.22] ×2.80 | 0.102±0.011 (0.06/0.28) [0.01, 0.37] ×4.62 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.052±0.017 (0.03/0.12) [0.01, 0.13] ×4.18 | 0.157±0.016 (0.09/0.48) [0.07, 0.22] ×5.18 | 0.068±0.049 (0.04/0.41) [0.01, 0.14] ×18.34 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.066±0.010 (0.14/0.04) [0.00, 0.34] ×0.37 | 0.148±0.040 (0.15/0.15) [0.07, 0.21] ×0.94 | 0.233±0.031 (0.18/0.33) [0.03, 0.60] ×1.88 |
| nofill | head:cc01_p2_saropt | argmax | 0.058±0.029 (0.04/0.10) [0.02, 0.06] ×2.57 | 0.103±0.011 (0.06/0.28) [0.03, 0.16] ×4.37 | 0.033±0.013 (0.02/0.52) [0.01, 0.10] ×36.74 |
| nofill | head:cc01_p2_saropt | calibrated | 0.045±0.023 (0.07/0.03) [0.01, 0.15] ×0.50 | 0.085±0.012 (0.09/0.08) [0.01, 0.13] ×0.92 | 0.066±0.008 (0.04/0.37) [0.02, 0.24] ×10.36 |
| gaussian | head:cc01_p2_saropt | argmax | 0.019±0.005 (0.01/0.07) [0.01, 0.02] ×6.76 | 0.072±0.014 (0.04/0.43) [0.02, 0.13] ×10.70 | 0.019±0.006 (0.01/0.40) [0.00, 0.06] ×43.79 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.012±0.004 (0.01/0.02) [0.00, 0.02] ×2.42 | 0.056±0.016 (0.04/0.14) [0.02, 0.11] ×3.82 | 0.036±0.017 (0.02/0.27) [0.00, 0.08] ×16.05 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.020±0.003 (0.01/0.07) [0.02, 0.02] ×6.38 | 0.073±0.008 (0.04/0.41) [0.03, 0.14] ×10.06 | 0.031±0.012 (0.02/0.41) [0.01, 0.09] ×30.95 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.016±0.002 (0.01/0.03) [0.01, 0.03] ×2.97 | 0.061±0.011 (0.04/0.14) [0.02, 0.11] ×3.29 | 0.052±0.014 (0.03/0.33) [0.01, 0.14] ×12.35 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | head:cc01_p2_saropt | 0.067 | 0.160 | 0.170 |
| nofill | head:cc01_p2_saropt | 0.034 | 0.114 | 0.042 |
| gaussian | head:cc01_p2_saropt | 0.016 | 0.066 | 0.021 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | 0.016 | 0.072 | 0.037 |
