# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c08_p2_ftgauss_s0, trained:c08_p2_ftgauss_s1, trained:c08_p2_ftgauss_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_c08_p2_ftgauss.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.099±0.005 (0.06/0.25) [0.01, 0.26] ×4.15 | 0.185±0.017 (0.13/0.35) [0.05, 0.27] ×2.75 | 0.377±0.125 (0.26/0.68) [0.23, 0.49] ×2.73 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.146±0.023 (0.11/0.21) [0.01, 0.44] ×1.90 | 0.197±0.022 (0.21/0.19) [0.04, 0.26] ×0.90 | 0.458±0.157 (0.36/0.66) [0.36, 0.61] ×2.06 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.028±0.010 (0.02/0.17) [0.00, 0.08] ×11.54 | 0.102±0.029 (0.06/0.50) [0.01, 0.21] ×9.62 | 0.054±0.003 (0.03/0.37) [0.04, 0.35] ×12.86 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.022±0.019 (0.01/0.15) [0.00, 0.08] ×10.63 | 0.099±0.038 (0.06/0.45) [0.01, 0.21] ×9.08 | 0.053±0.001 (0.03/0.30) [0.04, 0.45] ×10.04 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.038±0.006 (0.02/0.14) [0.00, 0.13] ×6.30 | 0.151±0.011 (0.10/0.35) [0.04, 0.22] ×3.62 | 0.086±0.016 (0.05/0.47) [0.08, 0.18] ×10.06 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.034±0.002 (0.02/0.10) [0.00, 0.14] ×4.76 | 0.131±0.005 (0.10/0.21) [0.03, 0.21] ×2.25 | 0.079±0.010 (0.04/0.37) [0.07, 0.24] ×8.29 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.058±0.004 (0.04/0.16) [0.00, 0.19] ×4.62 | 0.169±0.014 (0.11/0.36) [0.04, 0.24] ×3.19 | 0.090±0.009 (0.05/0.44) [0.08, 0.32] ×8.85 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.046±0.006 (0.03/0.10) [0.00, 0.19] ×3.50 | 0.155±0.011 (0.11/0.25) [0.03, 0.24] ×2.22 | 0.097±0.010 (0.06/0.41) [0.08, 0.40] ×7.38 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.094±0.004 (0.06/0.19) [0.01, 0.23] ×2.98 | 0.167±0.020 (0.11/0.31) [0.06, 0.22] ×2.77 | 0.291±0.093 (0.19/0.67) [0.22, 0.49] ×3.87 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.127±0.005 (0.12/0.14) [0.01, 0.41] ×1.25 | 0.182±0.030 (0.19/0.18) [0.07, 0.22] ×0.96 | 0.355±0.118 (0.25/0.64) [0.29, 0.62] ×2.89 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.063±0.014 (0.04/0.17) [0.01, 0.15] ×4.57 | 0.127±0.013 (0.08/0.36) [0.03, 0.20] ×4.71 | 0.120±0.017 (0.07/0.54) [0.09, 0.46] ×8.11 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.074±0.024 (0.05/0.15) [0.01, 0.19] ×3.61 | 0.129±0.021 (0.09/0.29) [0.03, 0.21] ×3.74 | 0.136±0.005 (0.08/0.44) [0.10, 0.57] ×5.54 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.073±0.006 (0.05/0.16) [0.01, 0.19] ×3.39 | 0.157±0.016 (0.10/0.31) [0.06, 0.21] ×3.00 | 0.150±0.031 (0.09/0.59) [0.12, 0.40] ×6.96 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.086±0.004 (0.06/0.14) [0.01, 0.28] ×2.18 | 0.161±0.018 (0.13/0.22) [0.06, 0.21] ×1.70 | 0.163±0.008 (0.10/0.49) [0.13, 0.52] ×4.98 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.081±0.004 (0.05/0.16) [0.01, 0.21] ×3.03 | 0.162±0.014 (0.11/0.31) [0.06, 0.21] ×2.87 | 0.158±0.028 (0.09/0.57) [0.12, 0.45] ×6.44 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.094±0.002 (0.07/0.14) [0.01, 0.30] ×1.93 | 0.169±0.014 (0.13/0.25) [0.06, 0.23] ×1.93 | 0.180±0.019 (0.11/0.52) [0.14, 0.57] ×4.77 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.011 | [-0.071, +0.013] | 0.693 | 0.311 | 0% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.058 | [-0.089, +0.005] | 0.115 | 0.004 | 0% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.032 | [-0.054, +0.169] | 0.259 | 0.107 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | +0.020 | [+0.001, +0.062] | 0.005 | 0.007 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | +0.018 | [-0.002, +0.027] | 0.086 | 0.005 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | +0.004 | [-0.002, +0.140] | 0.583 | 0.619 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.030 | [-0.129, +0.002] | 0.219 | 0.073 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.076 | [-0.108, -0.012] | 0.004 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.036 | [-0.063, +0.029] | 0.101 | 0.005 | 25% of 4 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | -0.008 | [-0.082, +0.017] | 0.856 | 0.625 | 0% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | -0.043 | [-0.072, +0.027] | 0.316 | 0.043 | 33% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | water_change | -0.027 | [-0.062, +0.206] | 0.266 | 0.210 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | +0.012 | [-0.001, +0.056] | 0.126 | 0.194 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | +0.023 | [-0.009, +0.034] | 0.403 | 0.023 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | water_change | +0.017 | [-0.007, +0.160] | 0.144 | 0.024 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | -0.020 | [-0.138, +0.008] | 0.442 | 0.368 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | -0.066 | [-0.101, +0.001] | 0.084 | 0.002 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | water_change | -0.044 | [-0.065, +0.046] | 0.129 | 0.009 | 25% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | urban_gain | +0.013 | [-0.000, +0.097] | 0.066 | 0.028 | 83% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | forest_loss | +0.008 | [-0.006, +0.017] | 0.271 | 0.380 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | water_change | +0.025 | [+0.018, +0.132] | 0.005 | 0.002 | 80% of 5 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | urban_gain | +0.013 | [+0.000, +0.093] | 0.030 | 0.018 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | forest_loss | +0.006 | [-0.006, +0.014] | 0.265 | 0.522 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | water_change | +0.017 | [+0.009, +0.126] | 0.001 | 0.007 | 100% of 4 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | urban_gain | +0.007 | [+0.001, +0.046] | 0.013 | 0.008 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | forest_loss | -0.001 | [-0.010, +0.016] | 0.801 | 0.730 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | water_change | +0.017 | [+0.010, +0.126] | 0.029 | 0.002 | 75% of 4 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | urban_gain | +0.033 | [+0.001, +0.183] | 0.019 | 0.007 | 83% of 6 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | forest_loss | +0.016 | [-0.006, +0.044] | 0.213 | 0.274 | 67% of 6 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | water_change | +0.055 | [+0.042, +0.150] | 0.001 | 0.001 | 100% of 4 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.188±0.021 (0.11/0.63) [0.04, 0.34] ×5.75 | 0.226±0.026 (0.16/0.40) [0.05, 0.31] ×2.55 | 0.480±0.067 (0.35/0.75) [0.08, 0.71] ×2.12 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.267±0.013 (0.18/0.51) [0.05, 0.51] ×2.81 | 0.269±0.028 (0.27/0.27) [0.12, 0.30] ×1.03 | 0.558±0.087 (0.45/0.73) [0.15, 0.79] ×1.64 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.120±0.029 (0.07/0.55) [0.02, 0.24] ×8.84 | 0.169±0.025 (0.10/0.45) [0.02, 0.29] ×4.49 | 0.160±0.003 (0.09/0.54) [0.04, 0.66] ×5.81 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.145±0.051 (0.09/0.53) [0.03, 0.29] ×7.29 | 0.183±0.036 (0.12/0.41) [0.02, 0.31] ×3.73 | 0.168±0.004 (0.10/0.46) [0.03, 0.73] ×4.49 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.145±0.020 (0.08/0.53) [0.02, 0.28] ×6.46 | 0.215±0.022 (0.15/0.39) [0.05, 0.29] ×2.60 | 0.213±0.026 (0.13/0.61) [0.05, 0.68] ×4.72 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.176±0.023 (0.11/0.48) [0.03, 0.37] ×4.50 | 0.235±0.017 (0.19/0.31) [0.06, 0.29] ×1.63 | 0.219±0.007 (0.14/0.53) [0.06, 0.75] ×3.77 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.167±0.015 (0.10/0.56) [0.03, 0.32] ×5.81 | 0.219±0.019 (0.15/0.39) [0.05, 0.30] ×2.54 | 0.214±0.017 (0.13/0.56) [0.06, 0.68] ×4.26 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.197±0.012 (0.12/0.49) [0.04, 0.40] ×4.01 | 0.243±0.016 (0.19/0.35) [0.07, 0.31] ×1.88 | 0.235±0.014 (0.15/0.53) [0.06, 0.76] ×3.46 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.053±0.001 (0.04/0.09) [0.01, 0.15] ×2.38 | 0.136±0.018 (0.09/0.26) [0.05, 0.17] ×2.89 | 0.179±0.070 (0.11/0.57) [0.11, 0.34] ×6.11 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.067±0.004 (0.07/0.06) [0.01, 0.31] ×0.92 | 0.129±0.031 (0.13/0.12) [0.05, 0.17] ×0.92 | 0.221±0.088 (0.14/0.53) [0.13, 0.44] ×4.51 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.037±0.009 (0.02/0.08) [0.00, 0.10] ×3.64 | 0.104±0.011 (0.06/0.30) [0.03, 0.15] ×4.83 | 0.093±0.022 (0.05/0.54) [0.06, 0.30] ×11.06 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.042±0.013 (0.03/0.07) [0.01, 0.13] ×2.80 | 0.097±0.018 (0.06/0.23) [0.03, 0.16] ×3.74 | 0.107±0.009 (0.06/0.42) [0.07, 0.41] ×6.87 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.042±0.003 (0.03/0.08) [0.00, 0.13] ×2.72 | 0.128±0.014 (0.08/0.27) [0.05, 0.16] ×3.22 | 0.107±0.028 (0.06/0.56) [0.07, 0.23] ×9.84 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.046±0.001 (0.04/0.06) [0.01, 0.20] ×1.68 | 0.119±0.022 (0.09/0.17) [0.05, 0.16] ×1.74 | 0.118±0.008 (0.07/0.45) [0.08, 0.30] ×6.54 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.045±0.001 (0.03/0.08) [0.00, 0.13] ×2.43 | 0.134±0.013 (0.09/0.27) [0.05, 0.17] ×3.07 | 0.120±0.028 (0.07/0.59) [0.08, 0.28] ×9.24 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.049±0.001 (0.04/0.06) [0.01, 0.22] ×1.48 | 0.128±0.016 (0.10/0.19) [0.05, 0.17] ×1.96 | 0.138±0.021 (0.08/0.51) [0.09, 0.38] ×6.45 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.099±0.003 (0.07/0.17) [0.01, 0.28] ×2.44 | 0.186±0.022 (0.13/0.33) [0.05, 0.27] ×2.53 | 0.362±0.135 (0.25/0.67) [0.25, 0.40] ×2.95 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.124±0.008 (0.11/0.14) [0.01, 0.45] ×1.20 | 0.203±0.030 (0.21/0.19) [0.05, 0.26] ×0.91 | 0.428±0.171 (0.33/0.64) [0.35, 0.52] ×2.33 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.056±0.019 (0.03/0.24) [0.02, 0.10] ×7.33 | 0.073±0.026 (0.04/0.28) [0.01, 0.15] ×7.24 | 0.060±0.005 (0.03/0.44) [0.05, 0.24] ×13.61 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.058±0.020 (0.03/0.25) [0.02, 0.10] ×7.37 | 0.065±0.018 (0.04/0.24) [0.01, 0.14] ×6.81 | 0.058±0.004 (0.03/0.33) [0.05, 0.30] ×10.19 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.047±0.003 (0.03/0.15) [0.01, 0.14] ×5.30 | 0.111±0.010 (0.07/0.33) [0.02, 0.20] ×4.85 | 0.070±0.008 (0.04/0.44) [0.06, 0.16] ×11.47 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.046±0.003 (0.03/0.14) [0.01, 0.15] ×4.95 | 0.092±0.003 (0.06/0.23) [0.02, 0.18] ×4.08 | 0.058±0.013 (0.03/0.27) [0.05, 0.19] ×8.13 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.056±0.004 (0.03/0.18) [0.01, 0.15] ×5.31 | 0.113±0.007 (0.07/0.34) [0.03, 0.21] ×4.98 | 0.082±0.008 (0.04/0.48) [0.07, 0.22] ×10.80 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.050±0.003 (0.03/0.15) [0.01, 0.14] ×4.99 | 0.095±0.008 (0.06/0.28) [0.02, 0.20] ×4.84 | 0.077±0.012 (0.04/0.36) [0.07, 0.27] ×8.27 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.094±0.004 (0.06/0.19) [0.01, 0.23] ×2.98 | 0.167±0.020 (0.11/0.31) [0.06, 0.22] ×2.77 | 0.291±0.093 (0.19/0.67) [0.22, 0.49] ×3.87 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.127±0.005 (0.12/0.14) [0.01, 0.41] ×1.25 | 0.182±0.030 (0.19/0.18) [0.07, 0.22] ×0.96 | 0.355±0.118 (0.25/0.64) [0.29, 0.62] ×2.89 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.063±0.013 (0.04/0.23) [0.03, 0.10] ×6.25 | 0.098±0.020 (0.06/0.29) [0.03, 0.16] ×5.07 | 0.085±0.004 (0.05/0.51) [0.06, 0.43] ×11.13 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.068±0.015 (0.04/0.23) [0.04, 0.11] ×5.68 | 0.091±0.020 (0.06/0.23) [0.02, 0.16] ×4.19 | 0.093±0.004 (0.05/0.41) [0.07, 0.54] ×7.82 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.057±0.003 (0.03/0.17) [0.01, 0.14] ×4.88 | 0.127±0.010 (0.08/0.31) [0.04, 0.19] ×3.90 | 0.097±0.008 (0.05/0.51) [0.07, 0.36] ×9.69 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.062±0.004 (0.04/0.15) [0.01, 0.17] ×3.98 | 0.117±0.008 (0.08/0.22) [0.04, 0.19] ×2.81 | 0.099±0.011 (0.06/0.37) [0.07, 0.46] ×6.53 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.064±0.003 (0.04/0.19) [0.01, 0.15] ×4.89 | 0.127±0.009 (0.08/0.32) [0.04, 0.19] ×3.96 | 0.107±0.012 (0.06/0.54) [0.08, 0.41] ×9.23 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.064±0.004 (0.04/0.16) [0.01, 0.17] ×4.02 | 0.119±0.010 (0.08/0.26) [0.04, 0.19] ×3.37 | 0.115±0.011 (0.07/0.44) [0.09, 0.51] ×6.74 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | +0.011 | [-0.057, +0.054] | 0.813 | 0.760 | 17% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.043 | [-0.073, -0.006] | 0.001 | 0.002 | 17% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.010 | [-0.034, +0.083] | 0.175 | 0.140 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | +0.009 | [+0.001, +0.016] | 0.001 | 0.002 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | +0.001 | [-0.009, +0.015] | 0.633 | 0.585 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | +0.011 | [+0.002, +0.063] | 0.001 | 0.034 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | +0.002 | [-0.068, +0.053] | 0.997 | 0.958 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.044 | [-0.068, -0.011] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.021 | [-0.036, +0.020] | 0.072 | 0.001 | 25% of 4 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | +0.015 | [-0.065, +0.064] | 0.770 | 0.716 | 17% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | -0.030 | [-0.063, -0.006] | 0.001 | 0.017 | 17% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | water_change | +0.000 | [-0.033, +0.107] | 0.817 | 0.956 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | +0.004 | [-0.005, +0.008] | 0.214 | 0.063 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | +0.003 | [-0.015, +0.020] | 0.788 | 0.488 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | water_change | +0.019 | [-0.005, +0.076] | 0.164 | 0.039 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | +0.012 | [-0.063, +0.063] | 0.820 | 0.808 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | -0.033 | [-0.057, -0.009] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | water_change | -0.019 | [-0.029, +0.031] | 0.132 | 0.002 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | urban_gain | +0.000 | [-0.005, +0.024] | 0.737 | 0.925 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | forest_loss | -0.008 | [-0.016, +0.003] | 0.129 | 0.020 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | water_change | +0.008 | [+0.002, +0.109] | 0.005 | 0.292 | 80% of 5 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | urban_gain | +0.004 | [-0.000, +0.033] | 0.109 | 0.122 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | forest_loss | -0.010 | [-0.016, +0.003] | 0.164 | 0.032 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | water_change | +0.003 | [-0.004, +0.104] | 0.670 | 0.693 | 75% of 4 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | urban_gain | +0.006 | [+0.000, +0.014] | 0.040 | 0.069 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | forest_loss | -0.006 | [-0.013, +0.003] | 0.135 | 0.148 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | water_change | +0.007 | [+0.003, +0.116] | 0.001 | 0.042 | 100% of 4 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | urban_gain | +0.033 | [+0.001, +0.183] | 0.019 | 0.007 | 83% of 6 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | forest_loss | +0.016 | [-0.006, +0.044] | 0.213 | 0.274 | 67% of 6 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | water_change | +0.055 | [+0.042, +0.150] | 0.001 | 0.001 | 100% of 4 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.188±0.021 (0.11/0.63) [0.04, 0.34] ×5.75 | 0.226±0.026 (0.16/0.40) [0.05, 0.31] ×2.55 | 0.480±0.067 (0.35/0.75) [0.08, 0.71] ×2.12 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.267±0.013 (0.18/0.51) [0.05, 0.51] ×2.81 | 0.269±0.028 (0.27/0.27) [0.12, 0.30] ×1.03 | 0.558±0.087 (0.45/0.73) [0.15, 0.79] ×1.64 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.089±0.016 (0.05/0.53) [0.02, 0.16] ×11.13 | 0.129±0.026 (0.08/0.35) [0.03, 0.23] ×4.47 | 0.128±0.004 (0.07/0.56) [0.04, 0.68] ×7.73 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.094±0.019 (0.05/0.52) [0.02, 0.17] ×10.24 | 0.134±0.028 (0.08/0.32) [0.03, 0.24] ×3.82 | 0.136±0.007 (0.08/0.46) [0.03, 0.73] ×5.78 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.113±0.011 (0.06/0.57) [0.03, 0.22] ×9.08 | 0.174±0.016 (0.11/0.39) [0.04, 0.27] ×3.43 | 0.153±0.014 (0.09/0.58) [0.05, 0.70] ×6.54 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.123±0.013 (0.07/0.53) [0.03, 0.26] ×7.74 | 0.173±0.009 (0.12/0.32) [0.04, 0.27] ×2.66 | 0.168±0.008 (0.10/0.45) [0.06, 0.75] ×4.40 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.126±0.012 (0.07/0.64) [0.03, 0.23] ×9.18 | 0.172±0.012 (0.11/0.39) [0.04, 0.27] ×3.53 | 0.162±0.018 (0.09/0.59) [0.05, 0.70] ×6.30 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.129±0.011 (0.07/0.57) [0.03, 0.26] ×7.86 | 0.170±0.012 (0.11/0.35) [0.04, 0.27] ×3.18 | 0.179±0.024 (0.11/0.51) [0.05, 0.76] ×4.75 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.053±0.001 (0.04/0.09) [0.01, 0.15] ×2.38 | 0.136±0.018 (0.09/0.26) [0.05, 0.17] ×2.89 | 0.179±0.070 (0.11/0.57) [0.11, 0.34] ×6.11 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.067±0.004 (0.07/0.06) [0.01, 0.31] ×0.92 | 0.129±0.031 (0.13/0.12) [0.05, 0.17] ×0.92 | 0.221±0.088 (0.14/0.53) [0.13, 0.44] ×4.51 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.051±0.024 (0.03/0.16) [0.03, 0.07] ×5.20 | 0.082±0.017 (0.05/0.26) [0.02, 0.13] ×5.42 | 0.056±0.008 (0.03/0.46) [0.03, 0.25] ×15.49 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.057±0.029 (0.03/0.17) [0.03, 0.08] ×4.69 | 0.068±0.016 (0.04/0.18) [0.02, 0.12] ×4.41 | 0.059±0.006 (0.03/0.34) [0.03, 0.32] ×10.43 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.033±0.001 (0.02/0.08) [0.01, 0.09] ×3.97 | 0.104±0.008 (0.06/0.27) [0.03, 0.14] ×4.17 | 0.059±0.004 (0.03/0.43) [0.03, 0.18] ×13.73 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.034±0.002 (0.02/0.07) [0.01, 0.11] ×3.17 | 0.086±0.009 (0.06/0.17) [0.03, 0.13] ×2.90 | 0.052±0.016 (0.03/0.27) [0.02, 0.23] ×9.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.036±0.001 (0.02/0.09) [0.01, 0.10] ×3.96 | 0.105±0.008 (0.06/0.27) [0.04, 0.15] ×4.21 | 0.070±0.008 (0.04/0.49) [0.04, 0.23] ×12.98 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.035±0.002 (0.02/0.07) [0.01, 0.10] ×3.18 | 0.091±0.010 (0.06/0.21) [0.03, 0.14] ×3.47 | 0.068±0.006 (0.04/0.35) [0.04, 0.30] ×9.28 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.109±0.003 (0.07/0.25) [0.01, 0.28] ×3.62 | 0.180±0.026 (0.12/0.32) [0.06, 0.24] ×2.61 | 0.283±0.112 (0.18/0.64) [0.23, 0.45] ×4.02 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.149±0.014 (0.12/0.20) [0.01, 0.46] ×1.68 | 0.202±0.041 (0.22/0.19) [0.08, 0.24] ×0.89 | 0.349±0.139 (0.25/0.62) [0.28, 0.53] ×3.02 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.026±0.008 (0.02/0.11) [0.00, 0.07] ×8.76 | 0.100±0.026 (0.06/0.46) [0.01, 0.20] ×8.78 | 0.033±0.003 (0.02/0.36) [0.02, 0.36] ×21.12 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.021±0.012 (0.02/0.10) [0.00, 0.07] ×7.97 | 0.097±0.038 (0.06/0.40) [0.01, 0.20] ×8.07 | 0.030±0.004 (0.02/0.28) [0.02, 0.37] ×17.35 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.036±0.006 (0.02/0.11) [0.00, 0.15] ×4.87 | 0.154±0.014 (0.10/0.34) [0.03, 0.21] ×3.44 | 0.047±0.011 (0.02/0.47) [0.04, 0.11] ×19.49 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.033±0.007 (0.02/0.08) [0.00, 0.17] ×3.62 | 0.117±0.019 (0.09/0.19) [0.03, 0.17] ×2.15 | 0.045±0.005 (0.02/0.36) [0.04, 0.15] ×14.57 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.043±0.004 (0.03/0.10) [0.00, 0.17] ×3.54 | 0.158±0.027 (0.11/0.29) [0.04, 0.22] ×2.59 | 0.047±0.005 (0.02/0.46) [0.03, 0.17] ×18.69 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.036±0.005 (0.03/0.07) [0.00, 0.18] ×2.63 | 0.142±0.018 (0.12/0.19) [0.04, 0.19] ×1.66 | 0.046±0.003 (0.02/0.38) [0.03, 0.20] ×15.44 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.094±0.004 (0.06/0.19) [0.01, 0.23] ×2.98 | 0.167±0.020 (0.11/0.31) [0.06, 0.22] ×2.77 | 0.291±0.093 (0.19/0.67) [0.22, 0.49] ×3.87 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.127±0.005 (0.12/0.14) [0.01, 0.41] ×1.25 | 0.182±0.030 (0.19/0.18) [0.07, 0.22] ×0.96 | 0.355±0.118 (0.25/0.64) [0.29, 0.62] ×2.89 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.036±0.012 (0.02/0.11) [0.01, 0.08] ×5.87 | 0.108±0.022 (0.06/0.40) [0.02, 0.19] ×6.71 | 0.069±0.003 (0.04/0.51) [0.05, 0.46] ×13.79 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.038±0.013 (0.03/0.10) [0.01, 0.10] ×5.06 | 0.105±0.031 (0.06/0.33) [0.02, 0.20] ×5.82 | 0.070±0.004 (0.04/0.41) [0.05, 0.56] ×10.91 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.044±0.005 (0.03/0.10) [0.01, 0.15] ×3.59 | 0.151±0.013 (0.10/0.32) [0.05, 0.20] ×3.24 | 0.083±0.017 (0.04/0.57) [0.06, 0.25] ×12.86 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.046±0.006 (0.03/0.08) [0.01, 0.21] ×2.47 | 0.128±0.018 (0.10/0.19) [0.04, 0.18] ×1.93 | 0.090±0.009 (0.05/0.47) [0.07, 0.35] ×9.38 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.050±0.003 (0.03/0.10) [0.01, 0.17] ×2.82 | 0.154±0.018 (0.11/0.29) [0.05, 0.20] ×2.68 | 0.084±0.009 (0.05/0.56) [0.06, 0.33] ×12.38 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.051±0.003 (0.04/0.07) [0.01, 0.22] ×1.91 | 0.146±0.016 (0.12/0.20) [0.05, 0.20] ×1.73 | 0.090±0.007 (0.05/0.49) [0.07, 0.43] ×9.97 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.012 | [-0.087, +0.010] | 0.410 | 0.214 | 0% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.061 | [-0.082, -0.002] | 0.029 | 0.003 | 0% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.013 | [-0.017, +0.254] | 0.713 | 0.205 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | +0.007 | [-0.003, +0.033] | 0.130 | 0.007 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | +0.007 | [-0.002, +0.018] | 0.155 | 0.168 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | +0.000 | [-0.004, +0.057] | 0.853 | 0.917 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.019 | [-0.117, +0.005] | 0.381 | 0.091 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.067 | [-0.096, -0.003] | 0.021 | 0.004 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.013 | [-0.032, +0.198] | 0.324 | 0.020 | 40% of 5 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | -0.010 | [-0.112, +0.012] | 0.707 | 0.473 | 17% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | -0.031 | [-0.050, +0.042] | 0.462 | 0.178 | 17% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | water_change | -0.016 | [-0.019, +0.227] | 0.605 | 0.198 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | +0.003 | [-0.016, +0.033] | 0.258 | 0.126 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | +0.025 | [+0.007, +0.036] | 0.006 | 0.005 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | water_change | +0.000 | [-0.004, +0.058] | 0.846 | 0.865 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | -0.013 | [-0.132, +0.011] | 0.561 | 0.327 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | -0.056 | [-0.084, +0.019] | 0.253 | 0.036 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | water_change | -0.016 | [-0.038, +0.179] | 0.233 | 0.011 | 40% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | urban_gain | +0.001 | [-0.003, +0.052] | 0.497 | 0.721 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | forest_loss | -0.007 | [-0.017, +0.005] | 0.371 | 0.221 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | water_change | +0.005 | [+0.003, +0.098] | 0.033 | 0.104 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | urban_gain | +0.002 | [-0.001, +0.055] | 0.367 | 0.533 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | forest_loss | -0.021 | [-0.031, +0.001] | 0.083 | 0.007 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | water_change | +0.008 | [+0.003, +0.102] | 0.033 | 0.033 | 60% of 5 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | urban_gain | +0.001 | [-0.001, +0.015] | 0.296 | 0.242 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | forest_loss | -0.006 | [-0.011, +0.010] | 0.279 | 0.076 | 17% of 6 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | water_change | +0.001 | [-0.001, +0.119] | 0.544 | 0.706 | 60% of 5 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | urban_gain | +0.033 | [+0.001, +0.183] | 0.019 | 0.007 | 83% of 6 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | forest_loss | +0.016 | [-0.006, +0.044] | 0.213 | 0.274 | 67% of 6 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | water_change | +0.055 | [+0.042, +0.150] | 0.001 | 0.001 | 100% of 4 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.188±0.021 (0.11/0.63) [0.04, 0.34] ×5.75 | 0.226±0.026 (0.16/0.40) [0.05, 0.31] ×2.55 | 0.480±0.067 (0.35/0.75) [0.08, 0.71] ×2.12 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.267±0.013 (0.18/0.51) [0.05, 0.51] ×2.81 | 0.269±0.028 (0.27/0.27) [0.12, 0.30] ×1.03 | 0.558±0.087 (0.45/0.73) [0.15, 0.79] ×1.64 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.076±0.024 (0.04/0.36) [0.02, 0.18] ×10.04 | 0.159±0.038 (0.10/0.51) [0.02, 0.29] ×5.80 | 0.111±0.008 (0.06/0.53) [0.01, 0.69] ×8.49 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.085±0.031 (0.05/0.34) [0.02, 0.19] ×8.81 | 0.165±0.045 (0.10/0.47) [0.02, 0.31] ×5.16 | 0.109±0.013 (0.06/0.44) [0.00, 0.73] ×7.00 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.110±0.016 (0.07/0.36) [0.02, 0.27] ×5.69 | 0.224±0.019 (0.15/0.43) [0.04, 0.31] ×2.86 | 0.135±0.026 (0.08/0.60) [0.02, 0.41] ×8.00 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.125±0.014 (0.08/0.30) [0.02, 0.33] ×3.91 | 0.209±0.025 (0.16/0.30) [0.04, 0.28] ×1.83 | 0.150±0.034 (0.09/0.51) [0.01, 0.53] ×5.96 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.122±0.010 (0.07/0.35) [0.02, 0.29] ×4.73 | 0.228±0.030 (0.16/0.40) [0.04, 0.31] ×2.46 | 0.136±0.012 (0.08/0.58) [0.01, 0.52] ×7.54 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.132±0.003 (0.09/0.28) [0.02, 0.33] ×3.24 | 0.235±0.024 (0.19/0.32) [0.04, 0.31] ×1.72 | 0.144±0.015 (0.08/0.53) [0.01, 0.63] ×6.38 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.053±0.001 (0.04/0.09) [0.01, 0.15] ×2.38 | 0.136±0.018 (0.09/0.26) [0.05, 0.17] ×2.89 | 0.179±0.070 (0.11/0.57) [0.11, 0.34] ×6.11 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.067±0.004 (0.07/0.06) [0.01, 0.31] ×0.92 | 0.129±0.031 (0.13/0.12) [0.05, 0.17] ×0.92 | 0.221±0.088 (0.14/0.53) [0.13, 0.44] ×4.51 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.020±0.006 (0.01/0.05) [0.00, 0.05] ×4.97 | 0.083±0.016 (0.05/0.33) [0.02, 0.15] ×7.23 | 0.045±0.001 (0.02/0.48) [0.03, 0.30] ×20.59 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.019±0.005 (0.02/0.04) [0.00, 0.06] ×4.25 | 0.073±0.027 (0.04/0.25) [0.01, 0.14] ×6.21 | 0.046±0.005 (0.02/0.38) [0.03, 0.39] ×15.93 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.021±0.003 (0.01/0.04) [0.00, 0.09] ×3.14 | 0.115±0.011 (0.07/0.26) [0.04, 0.15] ×3.46 | 0.054±0.013 (0.03/0.53) [0.04, 0.16] ×19.09 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.020±0.003 (0.01/0.03) [0.00, 0.11] ×2.16 | 0.084±0.018 (0.06/0.13) [0.03, 0.11] ×1.98 | 0.055±0.007 (0.03/0.42) [0.04, 0.23] ×13.76 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.024±0.002 (0.02/0.04) [0.00, 0.10] ×2.41 | 0.116±0.013 (0.08/0.22) [0.05, 0.15] ×2.81 | 0.055±0.007 (0.03/0.54) [0.03, 0.21] ×18.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.023±0.002 (0.02/0.03) [0.00, 0.13] ×1.62 | 0.095±0.015 (0.08/0.13) [0.04, 0.13] ×1.74 | 0.057±0.003 (0.03/0.44) [0.03, 0.26] ×14.56 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.101±0.004 (0.07/0.21) [0.01, 0.26] ×3.21 | 0.179±0.022 (0.12/0.32) [0.07, 0.23] ×2.61 | 0.313±0.108 (0.21/0.68) [0.24, 0.64] ×3.69 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.134±0.008 (0.11/0.17) [0.01, 0.44] ×1.46 | 0.200±0.035 (0.21/0.19) [0.09, 0.23] ×0.88 | 0.381±0.137 (0.28/0.66) [0.31, 0.73] ×2.79 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.042±0.011 (0.02/0.19) [0.01, 0.07] ×7.86 | 0.066±0.026 (0.04/0.22) [0.01, 0.14] ×5.89 | 0.049±0.003 (0.03/0.35) [0.03, 0.48] ×13.17 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.047±0.009 (0.03/0.20) [0.02, 0.08] ×7.17 | 0.050±0.011 (0.03/0.15) [0.01, 0.11] ×5.08 | 0.048±0.002 (0.03/0.26) [0.03, 0.48] ×9.75 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.034±0.005 (0.02/0.13) [0.01, 0.09] ×6.51 | 0.122±0.011 (0.07/0.39) [0.03, 0.20] ×5.49 | 0.058±0.002 (0.03/0.53) [0.04, 0.22] ×17.24 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.032±0.003 (0.02/0.10) [0.01, 0.07] ×5.59 | 0.069±0.007 (0.04/0.18) [0.03, 0.11] ×4.31 | 0.064±0.005 (0.03/0.40) [0.03, 0.29] ×11.45 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.035±0.003 (0.02/0.13) [0.01, 0.07] ×6.37 | 0.116±0.016 (0.07/0.37) [0.03, 0.19] ×5.37 | 0.060±0.002 (0.03/0.50) [0.04, 0.30] ×15.44 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.033±0.003 (0.02/0.10) [0.01, 0.06] ×5.33 | 0.091±0.012 (0.06/0.26) [0.03, 0.17] ×4.70 | 0.064±0.002 (0.03/0.42) [0.04, 0.35] ×12.13 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.094±0.004 (0.06/0.19) [0.01, 0.23] ×2.98 | 0.167±0.020 (0.11/0.31) [0.06, 0.22] ×2.77 | 0.291±0.093 (0.19/0.67) [0.22, 0.49] ×3.87 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.127±0.005 (0.12/0.14) [0.01, 0.41] ×1.25 | 0.182±0.030 (0.19/0.18) [0.07, 0.22] ×0.96 | 0.355±0.118 (0.25/0.64) [0.29, 0.62] ×2.89 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.044±0.010 (0.03/0.17) [0.02, 0.07] ×6.52 | 0.073±0.024 (0.04/0.23) [0.02, 0.14] ×5.41 | 0.058±0.001 (0.03/0.38) [0.04, 0.40] ×12.03 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.050±0.008 (0.03/0.17) [0.02, 0.08] ×5.76 | 0.058±0.014 (0.04/0.16) [0.01, 0.12] ×4.52 | 0.059±0.004 (0.03/0.28) [0.04, 0.44] ×8.76 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.037±0.004 (0.02/0.12) [0.01, 0.09] ×5.48 | 0.122±0.011 (0.07/0.37) [0.03, 0.19] ×5.08 | 0.065±0.004 (0.03/0.54) [0.04, 0.22] ×15.54 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.037±0.003 (0.02/0.10) [0.01, 0.09] ×4.52 | 0.075±0.009 (0.05/0.19) [0.03, 0.12] ×3.86 | 0.073±0.002 (0.04/0.41) [0.04, 0.29] ×10.26 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.038±0.003 (0.02/0.12) [0.01, 0.07] ×5.37 | 0.117±0.014 (0.07/0.35) [0.03, 0.19] ×4.97 | 0.068±0.003 (0.04/0.51) [0.05, 0.28] ×13.99 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.038±0.002 (0.02/0.10) [0.01, 0.07] ×4.31 | 0.096±0.012 (0.06/0.26) [0.03, 0.17] ×4.24 | 0.072±0.003 (0.04/0.43) [0.05, 0.34] ×10.89 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | +0.009 | [-0.050, +0.058] | 0.925 | 0.777 | 17% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.058 | [-0.091, -0.016] | 0.001 | 0.001 | 0% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.009 | [-0.016, +0.262] | 0.710 | 0.437 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | +0.001 | [-0.020, +0.004] | 0.911 | 0.760 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.006 | [-0.034, +0.009] | 0.818 | 0.581 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | +0.002 | [-0.003, +0.078] | 0.663 | 0.565 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | +0.008 | [-0.031, +0.054] | 0.855 | 0.810 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.052 | [-0.072, -0.018] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.012 | [-0.025, +0.199] | 0.450 | 0.175 | 50% of 4 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | +0.016 | [-0.036, +0.070] | 0.760 | 0.598 | 17% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | -0.021 | [-0.041, +0.002] | 0.073 | 0.068 | 33% of 6 |
| nofill vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | water_change | -0.016 | [-0.024, +0.231] | 0.627 | 0.286 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | +0.001 | [-0.016, +0.004] | 0.806 | 0.726 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | +0.023 | [-0.006, +0.059] | 0.234 | 0.043 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | calibrated | hidden | water_change | -0.000 | [-0.006, +0.064] | 0.964 | 0.981 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | urban_gain | +0.015 | [-0.021, +0.066] | 0.720 | 0.650 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | forest_loss | -0.045 | [-0.069, -0.018] | 0.001 | 0.002 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | hidden | water_change | -0.015 | [-0.040, +0.181] | 0.308 | 0.166 | 25% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | urban_gain | -0.000 | [-0.005, +0.005] | 0.950 | 0.930 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | forest_loss | -0.019 | [-0.024, -0.000] | 0.038 | 0.002 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | whole | water_change | +0.004 | [+0.002, +0.062] | 0.029 | 0.250 | 75% of 4 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | urban_gain | -0.000 | [-0.008, +0.004] | 0.987 | 0.823 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | forest_loss | -0.046 | [-0.070, +0.001] | 0.063 | 0.002 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c08_p2_ftgauss | whole | water_change | +0.008 | [-0.002, +0.077] | 0.073 | 0.067 | 75% of 4 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | urban_gain | +0.006 | [+0.001, +0.013] | 0.002 | 0.001 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | forest_loss | -0.015 | [-0.026, -0.002] | 0.002 | 0.001 | 17% of 6 |
| calibrated vs argmax | nofill | trained:c08_p2_ftgauss | whole | water_change | +0.000 | [-0.001, +0.051] | 0.847 | 0.913 | 50% of 4 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | urban_gain | +0.033 | [+0.001, +0.183] | 0.019 | 0.007 | 83% of 6 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | forest_loss | +0.016 | [-0.006, +0.044] | 0.213 | 0.274 | 67% of 6 |
| calibrated vs argmax | true | trained:c08_p2_ftgauss | whole | water_change | +0.055 | [+0.042, +0.150] | 0.001 | 0.001 | 100% of 4 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.188±0.021 (0.11/0.63) [0.04, 0.34] ×5.75 | 0.226±0.026 (0.16/0.40) [0.05, 0.31] ×2.55 | 0.480±0.067 (0.35/0.75) [0.08, 0.71] ×2.12 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.267±0.013 (0.18/0.51) [0.05, 0.51] ×2.81 | 0.269±0.028 (0.27/0.27) [0.12, 0.30] ×1.03 | 0.558±0.087 (0.45/0.73) [0.15, 0.79] ×1.64 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.049±0.015 (0.03/0.32) [0.02, 0.08] ×12.33 | 0.091±0.038 (0.05/0.27) [0.01, 0.20] ×5.05 | 0.078±0.007 (0.04/0.38) [0.00, 0.59] ×8.71 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.053±0.019 (0.03/0.31) [0.02, 0.08] ×11.26 | 0.076±0.017 (0.05/0.20) [0.01, 0.16] ×4.41 | 0.075±0.007 (0.04/0.29) [0.00, 0.59] ×6.74 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.073±0.010 (0.04/0.43) [0.02, 0.17] ×11.01 | 0.168±0.015 (0.10/0.52) [0.03, 0.30] ×5.19 | 0.097±0.003 (0.05/0.57) [0.01, 0.40] ×10.61 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.070±0.007 (0.04/0.38) [0.02, 0.14] ×9.81 | 0.094±0.017 (0.06/0.25) [0.03, 0.18] ×4.27 | 0.104±0.010 (0.06/0.45) [0.01, 0.50] ×7.84 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.070±0.005 (0.04/0.42) [0.02, 0.12] ×10.91 | 0.154±0.021 (0.09/0.46) [0.03, 0.29] ×4.92 | 0.101±0.003 (0.06/0.53) [0.01, 0.50] ×9.42 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.070±0.005 (0.04/0.37) [0.03, 0.11] ×9.58 | 0.123±0.022 (0.08/0.35) [0.03, 0.25] ×4.62 | 0.104±0.002 (0.06/0.47) [0.00, 0.59] ×8.10 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.053±0.001 (0.04/0.09) [0.01, 0.15] ×2.38 | 0.136±0.018 (0.09/0.26) [0.05, 0.17] ×2.89 | 0.179±0.070 (0.11/0.57) [0.11, 0.34] ×6.11 |
| true | trained:c08_p2_ftgauss (upper bound) | calibrated | 0.067±0.004 (0.07/0.06) [0.01, 0.31] ×0.92 | 0.129±0.031 (0.13/0.12) [0.05, 0.17] ×0.92 | 0.221±0.088 (0.14/0.53) [0.13, 0.44] ×4.51 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.041±0.020 (0.02/0.13) [0.01, 0.07] ×5.26 | 0.064±0.019 (0.04/0.20) [0.01, 0.11] ×5.62 | 0.044±0.005 (0.02/0.38) [0.02, 0.25] ×16.29 |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.048±0.019 (0.03/0.14) [0.01, 0.08] ×4.57 | 0.048±0.014 (0.03/0.13) [0.01, 0.09] ×4.58 | 0.046±0.006 (0.02/0.28) [0.03, 0.28] ×11.34 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.020±0.002 (0.01/0.05) [0.00, 0.05] ×4.28 | 0.095±0.009 (0.06/0.29) [0.03, 0.13] ×5.01 | 0.044±0.005 (0.02/0.50) [0.03, 0.14] ×21.86 |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.019±0.002 (0.01/0.04) [0.01, 0.05] ×3.37 | 0.063±0.005 (0.04/0.15) [0.03, 0.09] ×3.63 | 0.048±0.010 (0.03/0.35) [0.03, 0.19] ×13.36 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.023±0.002 (0.01/0.06) [0.01, 0.04] ×4.17 | 0.095±0.010 (0.06/0.29) [0.03, 0.14] ×5.00 | 0.047±0.004 (0.02/0.49) [0.03, 0.18] ×19.83 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.021±0.001 (0.01/0.04) [0.01, 0.04] ×3.17 | 0.078±0.008 (0.05/0.20) [0.03, 0.12] ×4.03 | 0.048±0.003 (0.03/0.38) [0.03, 0.22] ×14.46 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c08_p2_ftgauss | 0.035 | 0.113 | 0.366 |
| nofill | trained:c08_p2_ftgauss | 0.019 | 0.039 | 0.078 |
| gaussian | trained:c08_p2_ftgauss | 0.017 | 0.051 | 0.076 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | 0.017 | 0.056 | 0.068 |
