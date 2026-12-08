# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c09_p2_ftfusion_s0, trained:c09_p2_ftfusion_s1, trained:c09_p2_ftfusion_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_c09_p2_ftfusion.json; AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.090±0.011 (0.06/0.23) [0.01, 0.24] ×4.20 | 0.178±0.017 (0.12/0.34) [0.05, 0.26] ×2.83 | 0.383±0.167 (0.27/0.66) [0.22, 0.48] ×2.75 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.132±0.025 (0.10/0.19) [0.01, 0.42] ×1.91 | 0.189±0.024 (0.19/0.20) [0.04, 0.26] ×1.10 | 0.469±0.187 (0.37/0.67) [0.36, 0.59] ×2.16 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.025±0.013 (0.01/0.16) [0.00, 0.08] ×12.25 | 0.098±0.032 (0.06/0.49) [0.01, 0.20] ×10.16 | 0.055±0.005 (0.03/0.38) [0.05, 0.34] ×12.93 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.020±0.019 (0.01/0.15) [0.00, 0.07] ×12.24 | 0.096±0.032 (0.06/0.44) [0.01, 0.21] ×9.34 | 0.055±0.000 (0.03/0.29) [0.04, 0.46] ×9.77 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.036±0.006 (0.02/0.14) [0.00, 0.12] ×6.54 | 0.145±0.002 (0.09/0.34) [0.04, 0.22] ×3.69 | 0.082±0.013 (0.04/0.50) [0.08, 0.16] ×11.20 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.033±0.002 (0.02/0.10) [0.00, 0.12] ×5.33 | 0.128±0.014 (0.09/0.25) [0.03, 0.21] ×2.85 | 0.075±0.010 (0.04/0.35) [0.07, 0.21] ×8.24 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.053±0.004 (0.03/0.16) [0.00, 0.17] ×5.01 | 0.162±0.011 (0.11/0.34) [0.04, 0.24] ×3.13 | 0.095±0.017 (0.05/0.47) [0.08, 0.29] ×9.10 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.043±0.007 (0.03/0.11) [0.00, 0.17] ×4.04 | 0.145±0.014 (0.09/0.34) [0.03, 0.23] ×3.72 | 0.101±0.012 (0.06/0.40) [0.09, 0.42] ×6.94 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.091±0.010 (0.06/0.18) [0.01, 0.21] ×2.97 | 0.167±0.020 (0.11/0.32) [0.06, 0.22] ×2.80 | 0.305±0.130 (0.20/0.67) [0.23, 0.49] ×3.90 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.119±0.008 (0.11/0.13) [0.02, 0.38] ×1.25 | 0.181±0.025 (0.18/0.19) [0.07, 0.22] ×1.14 | 0.367±0.151 (0.26/0.66) [0.29, 0.61] ×3.09 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.060±0.015 (0.04/0.16) [0.01, 0.14] ×4.70 | 0.125±0.017 (0.08/0.36) [0.03, 0.20] ×4.88 | 0.122±0.025 (0.07/0.55) [0.09, 0.45] ×8.18 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.070±0.022 (0.05/0.16) [0.01, 0.16] ×4.22 | 0.128±0.019 (0.08/0.30) [0.03, 0.21] ×3.85 | 0.139±0.010 (0.08/0.44) [0.11, 0.57] ×5.34 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.070±0.006 (0.05/0.16) [0.01, 0.18] ×3.43 | 0.156±0.014 (0.10/0.31) [0.06, 0.21] ×3.03 | 0.145±0.035 (0.08/0.60) [0.12, 0.38] ×7.46 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.082±0.005 (0.06/0.14) [0.01, 0.25] ×2.47 | 0.161±0.017 (0.12/0.26) [0.06, 0.22] ×2.24 | 0.163±0.014 (0.10/0.47) [0.13, 0.50] ×4.69 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.079±0.006 (0.05/0.16) [0.01, 0.19] ×3.10 | 0.161±0.014 (0.11/0.31) [0.06, 0.21] ×2.87 | 0.164±0.042 (0.10/0.59) [0.13, 0.43] ×6.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.090±0.006 (0.07/0.14) [0.01, 0.27] ×2.20 | 0.164±0.019 (0.11/0.35) [0.05, 0.23] ×3.32 | 0.190±0.026 (0.12/0.51) [0.15, 0.57] ×4.30 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.012 | [-0.074, +0.009] | 0.649 | 0.279 | 0% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.057 | [-0.096, +0.011] | 0.137 | 0.004 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.028 | [-0.049, +0.179] | 0.266 | 0.201 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | +0.017 | [+0.001, +0.048] | 0.005 | 0.004 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | +0.017 | [-0.002, +0.026] | 0.123 | 0.010 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | +0.011 | [+0.003, +0.130] | 0.001 | 0.089 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.029 | [-0.122, +0.002] | 0.187 | 0.048 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.074 | [-0.112, -0.007] | 0.011 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.039 | [-0.058, +0.049] | 0.129 | 0.008 | 25% of 4 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | -0.010 | [-0.076, +0.011] | 0.681 | 0.418 | 0% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | -0.044 | [-0.073, +0.027] | 0.294 | 0.035 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | water_change | -0.022 | [-0.084, +0.255] | 0.292 | 0.283 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | +0.011 | [+0.000, +0.051] | 0.048 | 0.180 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | +0.012 | [-0.008, +0.031] | 0.484 | 0.065 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | water_change | +0.024 | [-0.021, +0.218] | 0.155 | 0.013 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | -0.020 | [-0.126, +0.005] | 0.336 | 0.246 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | -0.056 | [-0.084, +0.001] | 0.063 | 0.004 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | water_change | -0.047 | [-0.079, +0.037] | 0.144 | 0.010 | 25% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | urban_gain | +0.012 | [+0.001, +0.078] | 0.001 | 0.005 | 83% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | forest_loss | -0.000 | [-0.014, +0.020] | 0.986 | 0.898 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | water_change | +0.035 | [+0.025, +0.140] | 0.029 | 0.002 | 75% of 4 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | urban_gain | +0.012 | [+0.002, +0.070] | 0.003 | 0.002 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | forest_loss | +0.006 | [-0.005, +0.018] | 0.319 | 0.409 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | water_change | +0.023 | [+0.013, +0.132] | 0.029 | 0.006 | 75% of 4 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | urban_gain | +0.006 | [+0.001, +0.028] | 0.008 | 0.001 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | forest_loss | +0.001 | [-0.006, +0.019] | 0.993 | 0.993 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | water_change | +0.019 | [+0.011, +0.125] | 0.029 | 0.002 | 75% of 4 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | urban_gain | +0.029 | [+0.000, +0.174] | 0.025 | 0.015 | 83% of 6 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | forest_loss | +0.014 | [-0.008, +0.044] | 0.245 | 0.301 | 67% of 6 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | water_change | +0.049 | [+0.038, +0.142] | 0.001 | 0.001 | 100% of 4 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.185±0.026 (0.11/0.60) [0.04, 0.32] ×5.63 | 0.225±0.035 (0.16/0.39) [0.05, 0.30] ×2.50 | 0.498±0.145 (0.38/0.75) [0.09, 0.72] ×2.08 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.255±0.019 (0.18/0.47) [0.05, 0.49] ×2.72 | 0.264±0.036 (0.26/0.28) [0.10, 0.30] ×1.12 | 0.563±0.155 (0.46/0.75) [0.16, 0.80] ×1.77 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.119±0.034 (0.07/0.54) [0.02, 0.23] ×8.92 | 0.165±0.031 (0.10/0.45) [0.02, 0.29] ×4.58 | 0.163±0.013 (0.10/0.56) [0.04, 0.68] ×5.84 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.138±0.050 (0.08/0.55) [0.03, 0.25] ×8.29 | 0.178±0.035 (0.12/0.40) [0.02, 0.31] ×3.76 | 0.171±0.005 (0.11/0.46) [0.03, 0.72] ×4.35 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.142±0.013 (0.08/0.53) [0.02, 0.28] ×6.44 | 0.212±0.021 (0.15/0.38) [0.04, 0.29] ×2.55 | 0.211±0.027 (0.13/0.64) [0.06, 0.69] ×5.10 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.164±0.014 (0.10/0.49) [0.03, 0.34] ×4.97 | 0.228±0.022 (0.17/0.35) [0.06, 0.30] ×2.03 | 0.218±0.012 (0.14/0.51) [0.05, 0.73] ×3.67 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.163±0.015 (0.10/0.55) [0.03, 0.31] ×5.84 | 0.216±0.021 (0.15/0.37) [0.05, 0.29] ×2.46 | 0.227±0.039 (0.14/0.59) [0.07, 0.70] ×4.29 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.185±0.014 (0.11/0.50) [0.04, 0.37] ×4.45 | 0.224±0.033 (0.15/0.44) [0.05, 0.31] ×3.07 | 0.246±0.025 (0.16/0.51) [0.06, 0.75] ×3.16 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.051±0.006 (0.04/0.09) [0.01, 0.14] ×2.40 | 0.137±0.014 (0.09/0.27) [0.05, 0.17] ×2.98 | 0.187±0.090 (0.11/0.57) [0.11, 0.32] ×6.24 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.062±0.005 (0.07/0.06) [0.01, 0.28] ×0.93 | 0.134±0.017 (0.13/0.14) [0.05, 0.17] ×1.15 | 0.231±0.109 (0.15/0.55) [0.13, 0.43] ×4.79 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.035±0.008 (0.02/0.08) [0.01, 0.09] ×3.78 | 0.103±0.012 (0.06/0.31) [0.03, 0.15] ×5.06 | 0.094±0.028 (0.05/0.55) [0.06, 0.29] ×11.19 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.040±0.011 (0.03/0.08) [0.01, 0.11] ×3.34 | 0.099±0.015 (0.06/0.24) [0.03, 0.16] ×3.89 | 0.109±0.015 (0.06/0.42) [0.07, 0.42] ×6.60 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.040±0.005 (0.03/0.07) [0.01, 0.12] ×2.77 | 0.129±0.011 (0.08/0.28) [0.05, 0.16] ×3.31 | 0.100±0.032 (0.06/0.55) [0.07, 0.23] ×10.49 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.046±0.004 (0.03/0.07) [0.01, 0.17] ×1.93 | 0.126±0.015 (0.09/0.21) [0.05, 0.17] ×2.37 | 0.117±0.016 (0.07/0.41) [0.08, 0.34] ×5.99 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.043±0.004 (0.03/0.08) [0.01, 0.13] ×2.51 | 0.134±0.011 (0.09/0.28) [0.05, 0.17] ×3.11 | 0.122±0.038 (0.07/0.59) [0.08, 0.26] ×9.52 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.049±0.004 (0.04/0.07) [0.01, 0.19] ×1.71 | 0.133±0.013 (0.09/0.29) [0.05, 0.18] ×3.46 | 0.147±0.026 (0.09/0.50) [0.10, 0.40] ×5.77 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 22796, forest_loss 20844, water_change 10119
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.095±0.008 (0.07/0.16) [0.01, 0.27] ×2.38 | 0.182±0.022 (0.13/0.32) [0.04, 0.26] ×2.56 | 0.373±0.183 (0.27/0.66) [0.24, 0.40] ×3.08 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.115±0.013 (0.11/0.12) [0.01, 0.43] ×1.18 | 0.196±0.027 (0.20/0.20) [0.04, 0.26] ×1.08 | 0.444±0.210 (0.35/0.66) [0.35, 0.51] ×2.53 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.058±0.023 (0.03/0.24) [0.02, 0.10] ×7.36 | 0.069±0.029 (0.04/0.27) [0.01, 0.14] ×7.30 | 0.058±0.006 (0.03/0.42) [0.05, 0.24] ×13.46 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.059±0.022 (0.03/0.27) [0.02, 0.10] ×7.97 | 0.063±0.019 (0.04/0.24) [0.01, 0.14] ×6.86 | 0.055±0.005 (0.03/0.30) [0.05, 0.30] ×9.66 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.046±0.003 (0.03/0.15) [0.01, 0.14] ×5.37 | 0.109±0.003 (0.07/0.33) [0.02, 0.20] ×5.00 | 0.059±0.008 (0.03/0.38) [0.05, 0.14] ×11.63 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.045±0.003 (0.03/0.14) [0.01, 0.14] ×5.31 | 0.091±0.014 (0.05/0.27) [0.02, 0.19] ×4.90 | 0.047±0.008 (0.03/0.19) [0.04, 0.16] ×7.16 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.055±0.002 (0.03/0.17) [0.01, 0.16] ×5.18 | 0.113±0.006 (0.07/0.33) [0.02, 0.21] ×4.86 | 0.081±0.008 (0.04/0.46) [0.07, 0.20] ×10.43 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.050±0.002 (0.03/0.15) [0.01, 0.15] ×5.17 | 0.095±0.010 (0.05/0.37) [0.02, 0.20] ×7.00 | 0.075±0.013 (0.04/0.30) [0.06, 0.28] ×7.04 |

## headline_25, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.091±0.010 (0.06/0.18) [0.01, 0.21] ×2.97 | 0.167±0.020 (0.11/0.32) [0.06, 0.22] ×2.80 | 0.305±0.130 (0.20/0.67) [0.23, 0.49] ×3.90 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.119±0.008 (0.11/0.13) [0.02, 0.38] ×1.25 | 0.181±0.025 (0.18/0.19) [0.07, 0.22] ×1.14 | 0.367±0.151 (0.26/0.66) [0.29, 0.61] ×3.09 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.063±0.017 (0.04/0.23) [0.03, 0.10] ×6.31 | 0.097±0.022 (0.06/0.29) [0.03, 0.16] ×5.12 | 0.085±0.008 (0.05/0.51) [0.06, 0.42] ×10.96 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.068±0.018 (0.04/0.25) [0.04, 0.11] ×6.31 | 0.091±0.020 (0.06/0.24) [0.02, 0.16] ×4.24 | 0.091±0.004 (0.05/0.38) [0.07, 0.54] ×7.38 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.056±0.003 (0.03/0.17) [0.01, 0.14] ×4.96 | 0.126±0.008 (0.08/0.32) [0.04, 0.19] ×4.00 | 0.088±0.002 (0.05/0.47) [0.06, 0.34] ×9.75 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.060±0.002 (0.04/0.16) [0.01, 0.16] ×4.37 | 0.118±0.012 (0.08/0.27) [0.04, 0.19] ×3.51 | 0.094±0.013 (0.06/0.31) [0.06, 0.45] ×5.66 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.063±0.003 (0.04/0.18) [0.01, 0.15] ×4.83 | 0.129±0.009 (0.08/0.32) [0.04, 0.19] ×3.93 | 0.110±0.016 (0.06/0.53) [0.08, 0.39] ×8.91 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.064±0.003 (0.04/0.17) [0.01, 0.16] ×4.28 | 0.119±0.012 (0.07/0.36) [0.03, 0.20] ×5.18 | 0.119±0.012 (0.07/0.40) [0.09, 0.53] ×5.69 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | +0.013 | [-0.062, +0.059] | 0.812 | 0.723 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.044 | [-0.077, -0.007] | 0.001 | 0.001 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.001 | [-0.034, +0.094] | 0.914 | 0.850 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | +0.010 | [+0.002, +0.017] | 0.001 | 0.001 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | +0.004 | [-0.007, +0.017] | 0.340 | 0.220 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | +0.021 | [+0.002, +0.057] | 0.001 | 0.014 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | +0.003 | [-0.076, +0.058] | 0.972 | 0.987 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.048 | [-0.074, -0.012] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.022 | [-0.036, +0.037] | 0.104 | 0.002 | 25% of 4 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | +0.015 | [-0.068, +0.066] | 0.771 | 0.719 | 33% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | -0.032 | [-0.069, -0.005] | 0.004 | 0.010 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | water_change | +0.009 | [-0.050, +0.138] | 0.506 | 0.457 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | +0.005 | [-0.000, +0.011] | 0.064 | 0.014 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | +0.000 | [-0.021, +0.019] | 0.918 | 0.768 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | water_change | +0.030 | [-0.016, +0.125] | 0.202 | 0.027 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | +0.010 | [-0.071, +0.065] | 0.855 | 0.853 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | -0.032 | [-0.059, -0.008] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | water_change | -0.020 | [-0.039, +0.013] | 0.129 | 0.094 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | urban_gain | +0.001 | [-0.004, +0.018] | 0.578 | 0.747 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | forest_loss | -0.012 | [-0.016, +0.005] | 0.154 | 0.019 | 17% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | water_change | +0.012 | [+0.003, +0.137] | 0.029 | 0.224 | 75% of 4 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | urban_gain | +0.004 | [-0.000, +0.024] | 0.074 | 0.074 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | forest_loss | -0.007 | [-0.011, +0.007] | 0.328 | 0.101 | 50% of 6 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | water_change | +0.005 | [-0.005, +0.112] | 0.443 | 0.591 | 50% of 4 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | urban_gain | +0.004 | [-0.001, +0.009] | 0.126 | 0.136 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | forest_loss | -0.004 | [-0.009, +0.003] | 0.205 | 0.179 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | water_change | +0.007 | [+0.002, +0.118] | 0.029 | 0.121 | 75% of 4 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | urban_gain | +0.029 | [+0.000, +0.174] | 0.025 | 0.015 | 83% of 6 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | forest_loss | +0.014 | [-0.008, +0.044] | 0.245 | 0.301 | 67% of 6 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | water_change | +0.049 | [+0.038, +0.142] | 0.001 | 0.001 | 100% of 4 |

## headline_25, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.185±0.026 (0.11/0.60) [0.04, 0.32] ×5.63 | 0.225±0.035 (0.16/0.39) [0.05, 0.30] ×2.50 | 0.498±0.145 (0.38/0.75) [0.09, 0.72] ×2.08 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.255±0.019 (0.18/0.47) [0.05, 0.49] ×2.72 | 0.264±0.036 (0.26/0.28) [0.10, 0.30] ×1.12 | 0.563±0.155 (0.46/0.75) [0.16, 0.80] ×1.77 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.090±0.019 (0.05/0.53) [0.02, 0.16] ×10.97 | 0.128±0.032 (0.08/0.34) [0.02, 0.23] ×4.37 | 0.128±0.003 (0.07/0.55) [0.04, 0.69] ×7.60 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.091±0.021 (0.05/0.54) [0.03, 0.16] ×11.14 | 0.132±0.033 (0.08/0.31) [0.03, 0.23] ×3.71 | 0.135±0.006 (0.08/0.44) [0.03, 0.73] ×5.46 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.112±0.007 (0.06/0.56) [0.02, 0.22] ×8.96 | 0.172±0.017 (0.11/0.38) [0.03, 0.26] ×3.36 | 0.148±0.008 (0.09/0.54) [0.06, 0.71] ×6.32 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.118±0.006 (0.07/0.55) [0.03, 0.24] ×8.23 | 0.169±0.015 (0.11/0.35) [0.04, 0.26] ×3.12 | 0.170±0.005 (0.11/0.39) [0.06, 0.73] ×3.61 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.126±0.009 (0.07/0.62) [0.03, 0.24] ×8.95 | 0.173±0.016 (0.11/0.38) [0.04, 0.27] ×3.38 | 0.175±0.030 (0.10/0.59) [0.06, 0.71] ×5.95 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.126±0.007 (0.07/0.58) [0.03, 0.25] ×8.23 | 0.161±0.023 (0.10/0.45) [0.03, 0.27] ×4.70 | 0.194±0.031 (0.12/0.47) [0.05, 0.75] ×3.91 |

## headline_25, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.051±0.006 (0.04/0.09) [0.01, 0.14] ×2.40 | 0.137±0.014 (0.09/0.27) [0.05, 0.17] ×2.98 | 0.187±0.090 (0.11/0.57) [0.11, 0.32] ×6.24 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.062±0.005 (0.07/0.06) [0.01, 0.28] ×0.93 | 0.134±0.017 (0.13/0.14) [0.05, 0.17] ×1.15 | 0.231±0.109 (0.15/0.55) [0.13, 0.43] ×4.79 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.052±0.025 (0.03/0.17) [0.02, 0.07] ×5.29 | 0.081±0.016 (0.05/0.26) [0.02, 0.13] ×5.56 | 0.055±0.012 (0.03/0.45) [0.03, 0.24] ×15.28 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.058±0.028 (0.03/0.19) [0.02, 0.08] ×5.26 | 0.070±0.013 (0.04/0.19) [0.02, 0.12] ×4.55 | 0.057±0.011 (0.03/0.32) [0.03, 0.32] ×9.85 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.032±0.002 (0.02/0.08) [0.01, 0.09] ×4.09 | 0.105±0.004 (0.06/0.28) [0.03, 0.15] ×4.36 | 0.051±0.002 (0.03/0.39) [0.02, 0.17] ×14.13 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.034±0.003 (0.02/0.08) [0.01, 0.10] ×3.54 | 0.093±0.011 (0.06/0.22) [0.03, 0.15] ×3.73 | 0.046±0.017 (0.03/0.21) [0.01, 0.23] ×8.30 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.036±0.002 (0.02/0.09) [0.01, 0.09] ×3.94 | 0.108±0.006 (0.07/0.28) [0.04, 0.15] ×4.24 | 0.067±0.009 (0.04/0.45) [0.04, 0.21] ×12.69 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.036±0.002 (0.02/0.08) [0.01, 0.10] ×3.42 | 0.098±0.006 (0.06/0.31) [0.03, 0.15] ×5.45 | 0.066±0.009 (0.04/0.30) [0.03, 0.31] ×7.97 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 19476, forest_loss 27583, water_change 8625
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.105±0.010 (0.07/0.24) [0.01, 0.26] ×3.60 | 0.180±0.024 (0.12/0.33) [0.06, 0.24] ×2.63 | 0.296±0.151 (0.20/0.64) [0.23, 0.46] ×4.16 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.138±0.015 (0.11/0.18) [0.01, 0.43] ×1.68 | 0.202±0.028 (0.21/0.21) [0.08, 0.24] ×1.07 | 0.362±0.173 (0.27/0.64) [0.27, 0.54] ×3.29 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.024±0.009 (0.02/0.11) [0.00, 0.07] ×9.17 | 0.096±0.026 (0.05/0.45) [0.01, 0.20] ×9.22 | 0.034±0.003 (0.02/0.37) [0.02, 0.36] ×20.88 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.019±0.011 (0.01/0.10) [0.00, 0.06] ×9.03 | 0.091±0.029 (0.05/0.39) [0.01, 0.20] ×8.31 | 0.032±0.005 (0.02/0.27) [0.02, 0.38] ×16.55 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.034±0.007 (0.02/0.10) [0.00, 0.14] ×5.05 | 0.147±0.020 (0.10/0.33) [0.03, 0.20] ×3.43 | 0.046±0.010 (0.02/0.49) [0.04, 0.10] ×20.34 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.033±0.007 (0.02/0.08) [0.00, 0.16] ×4.02 | 0.121±0.026 (0.08/0.23) [0.03, 0.18] ×2.65 | 0.047±0.009 (0.03/0.33) [0.04, 0.14] ×12.53 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.040±0.004 (0.03/0.09) [0.00, 0.16] ×3.67 | 0.155±0.028 (0.11/0.27) [0.05, 0.21] ×2.46 | 0.049±0.007 (0.03/0.48) [0.04, 0.15] ×18.40 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.034±0.002 (0.02/0.07) [0.00, 0.17] ×2.94 | 0.144±0.018 (0.10/0.27) [0.04, 0.20] ×2.80 | 0.051±0.006 (0.03/0.37) [0.04, 0.18] ×13.65 |

## high_60, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.091±0.010 (0.06/0.18) [0.01, 0.21] ×2.97 | 0.167±0.020 (0.11/0.32) [0.06, 0.22] ×2.80 | 0.305±0.130 (0.20/0.67) [0.23, 0.49] ×3.90 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.119±0.008 (0.11/0.13) [0.02, 0.38] ×1.25 | 0.181±0.025 (0.18/0.19) [0.07, 0.22] ×1.14 | 0.367±0.151 (0.26/0.66) [0.29, 0.61] ×3.09 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.034±0.012 (0.02/0.10) [0.01, 0.08] ×6.12 | 0.104±0.023 (0.06/0.39) [0.02, 0.19] ×7.02 | 0.070±0.004 (0.04/0.51) [0.05, 0.46] ×13.61 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.037±0.012 (0.03/0.10) [0.01, 0.08] ×5.82 | 0.099±0.024 (0.06/0.32) [0.02, 0.20] ×6.01 | 0.073±0.003 (0.04/0.41) [0.05, 0.57] ×10.37 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.042±0.005 (0.03/0.10) [0.01, 0.14] ×3.69 | 0.147±0.019 (0.10/0.31) [0.04, 0.20] ×3.25 | 0.083±0.017 (0.04/0.58) [0.06, 0.24] ×13.30 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.046±0.006 (0.03/0.09) [0.01, 0.18] ×2.78 | 0.130±0.025 (0.09/0.23) [0.04, 0.18] ×2.45 | 0.098±0.012 (0.06/0.45) [0.08, 0.32] ×8.03 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.048±0.003 (0.03/0.09) [0.01, 0.15] ×2.90 | 0.153±0.019 (0.11/0.28) [0.05, 0.20] ×2.62 | 0.088±0.014 (0.05/0.57) [0.07, 0.31] ×12.17 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.050±0.002 (0.04/0.08) [0.01, 0.20] ×2.16 | 0.147±0.017 (0.10/0.29) [0.05, 0.21] ×2.99 | 0.098±0.009 (0.05/0.48) [0.07, 0.40] ×8.77 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.012 | [-0.082, +0.008] | 0.431 | 0.193 | 0% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.060 | [-0.080, +0.002] | 0.070 | 0.001 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.012 | [-0.016, +0.266] | 0.713 | 0.243 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | +0.006 | [-0.006, +0.029] | 0.236 | 0.035 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | +0.009 | [-0.005, +0.034] | 0.157 | 0.113 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | +0.003 | [-0.002, +0.052] | 0.473 | 0.351 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.018 | [-0.108, +0.005] | 0.341 | 0.086 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.069 | [-0.102, -0.001] | 0.043 | 0.003 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.015 | [-0.034, +0.221] | 0.324 | 0.027 | 40% of 5 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | -0.011 | [-0.104, +0.009] | 0.645 | 0.407 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | -0.040 | [-0.056, +0.029] | 0.347 | 0.068 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | water_change | -0.018 | [-0.021, +0.257] | 0.505 | 0.222 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | +0.003 | [-0.013, +0.031] | 0.453 | 0.280 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | +0.018 | [+0.005, +0.035] | 0.001 | 0.012 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | water_change | +0.002 | [-0.002, +0.054] | 0.628 | 0.736 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | -0.014 | [-0.123, +0.009] | 0.534 | 0.320 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | -0.058 | [-0.081, +0.001] | 0.078 | 0.008 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | water_change | -0.020 | [-0.043, +0.203] | 0.225 | 0.011 | 40% of 5 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | urban_gain | +0.002 | [-0.001, +0.043] | 0.241 | 0.387 | 83% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | forest_loss | -0.008 | [-0.024, +0.014] | 0.509 | 0.268 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | water_change | +0.011 | [+0.007, +0.097] | 0.033 | 0.004 | 60% of 5 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | urban_gain | +0.003 | [+0.001, +0.041] | 0.006 | 0.267 | 83% of 6 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | forest_loss | -0.015 | [-0.024, +0.002] | 0.119 | 0.008 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | water_change | +0.017 | [+0.010, +0.107] | 0.033 | 0.023 | 60% of 5 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | urban_gain | +0.001 | [-0.001, +0.008] | 0.195 | 0.139 | 83% of 6 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | forest_loss | -0.006 | [-0.010, +0.010] | 0.322 | 0.107 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | water_change | +0.002 | [+0.000, +0.118] | 0.005 | 0.246 | 80% of 5 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | urban_gain | +0.029 | [+0.000, +0.174] | 0.025 | 0.015 | 83% of 6 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | forest_loss | +0.014 | [-0.008, +0.044] | 0.245 | 0.301 | 67% of 6 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | water_change | +0.049 | [+0.038, +0.142] | 0.001 | 0.001 | 100% of 4 |

## high_60, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.185±0.026 (0.11/0.60) [0.04, 0.32] ×5.63 | 0.225±0.035 (0.16/0.39) [0.05, 0.30] ×2.50 | 0.498±0.145 (0.38/0.75) [0.09, 0.72] ×2.08 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.255±0.019 (0.18/0.47) [0.05, 0.49] ×2.72 | 0.264±0.036 (0.26/0.28) [0.10, 0.30] ×1.12 | 0.563±0.155 (0.46/0.75) [0.16, 0.80] ×1.77 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.075±0.027 (0.04/0.35) [0.02, 0.17] ×10.23 | 0.154±0.042 (0.09/0.50) [0.01, 0.29] ×5.96 | 0.114±0.014 (0.06/0.54) [0.01, 0.70] ×8.49 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.082±0.032 (0.05/0.35) [0.02, 0.17] ×9.88 | 0.158±0.039 (0.10/0.46) [0.01, 0.30] ×5.26 | 0.113±0.016 (0.06/0.44) [0.00, 0.73] ×6.79 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.104±0.013 (0.06/0.35) [0.02, 0.26] ×5.86 | 0.214±0.027 (0.14/0.41) [0.03, 0.29] ×2.84 | 0.134±0.030 (0.08/0.62) [0.02, 0.39] ×8.48 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.119±0.012 (0.07/0.32) [0.02, 0.31] ×4.38 | 0.204±0.041 (0.15/0.33) [0.03, 0.28] ×2.22 | 0.174±0.053 (0.11/0.50) [0.02, 0.47] ×4.91 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.117±0.008 (0.07/0.33) [0.02, 0.27] ×4.71 | 0.221±0.035 (0.16/0.37) [0.04, 0.29] ×2.36 | 0.138±0.019 (0.08/0.59) [0.01, 0.48] ×7.57 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.127±0.004 (0.08/0.29) [0.03, 0.31] ×3.57 | 0.223±0.036 (0.16/0.41) [0.03, 0.31] ×2.82 | 0.149±0.019 (0.09/0.52) [0.00, 0.57] ×5.93 |

## high_60, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.051±0.006 (0.04/0.09) [0.01, 0.14] ×2.40 | 0.137±0.014 (0.09/0.27) [0.05, 0.17] ×2.98 | 0.187±0.090 (0.11/0.57) [0.11, 0.32] ×6.24 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.062±0.005 (0.07/0.06) [0.01, 0.28] ×0.93 | 0.134±0.017 (0.13/0.14) [0.05, 0.17] ×1.15 | 0.231±0.109 (0.15/0.55) [0.13, 0.43] ×4.79 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.018±0.007 (0.01/0.05) [0.00, 0.04] ×5.23 | 0.080±0.016 (0.05/0.33) [0.02, 0.14] ×7.63 | 0.045±0.001 (0.02/0.48) [0.03, 0.29] ×20.17 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.019±0.005 (0.02/0.05) [0.01, 0.05] ×4.94 | 0.070±0.022 (0.04/0.25) [0.01, 0.14] ×6.44 | 0.048±0.006 (0.03/0.38) [0.03, 0.39] ×14.97 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.021±0.003 (0.01/0.04) [0.00, 0.08] ×3.22 | 0.114±0.015 (0.07/0.26) [0.04, 0.14] ×3.49 | 0.053±0.013 (0.03/0.53) [0.04, 0.15] ×19.47 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.020±0.002 (0.01/0.03) [0.00, 0.10] ×2.43 | 0.092±0.018 (0.06/0.17) [0.03, 0.13] ×2.59 | 0.057±0.008 (0.03/0.38) [0.04, 0.22] ×12.04 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.024±0.002 (0.02/0.04) [0.00, 0.09] ×2.50 | 0.117±0.011 (0.08/0.22) [0.05, 0.15] ×2.77 | 0.059±0.011 (0.03/0.56) [0.04, 0.20] ×18.05 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.023±0.003 (0.02/0.03) [0.00, 0.11] ×1.85 | 0.107±0.008 (0.07/0.22) [0.04, 0.14] ×3.08 | 0.064±0.008 (0.03/0.44) [0.04, 0.26] ×12.40 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 26253, forest_loss 34840, water_change 12786
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.097±0.009 (0.06/0.20) [0.01, 0.24] ×3.20 | 0.178±0.020 (0.12/0.32) [0.07, 0.23] ×2.64 | 0.330±0.149 (0.22/0.68) [0.24, 0.64] ×3.75 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.125±0.011 (0.11/0.15) [0.01, 0.41] ×1.46 | 0.198±0.028 (0.20/0.20) [0.08, 0.24] ×1.06 | 0.398±0.175 (0.30/0.68) [0.30, 0.73] ×3.00 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.041±0.015 (0.02/0.19) [0.01, 0.07] ×7.86 | 0.062±0.028 (0.04/0.21) [0.01, 0.14] ×5.81 | 0.049±0.002 (0.03/0.35) [0.03, 0.48] ×13.05 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.044±0.014 (0.03/0.20) [0.02, 0.08] ×7.83 | 0.047±0.011 (0.03/0.14) [0.01, 0.10] ×5.12 | 0.049±0.002 (0.03/0.25) [0.03, 0.48] ×9.12 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.034±0.004 (0.02/0.13) [0.01, 0.10] ×6.40 | 0.118±0.010 (0.07/0.38) [0.03, 0.19] ×5.50 | 0.058±0.004 (0.03/0.53) [0.04, 0.21] ×17.47 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.032±0.001 (0.02/0.11) [0.01, 0.08] ×6.00 | 0.072±0.018 (0.04/0.23) [0.03, 0.13] ×5.14 | 0.065±0.006 (0.04/0.35) [0.03, 0.27] ×9.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.036±0.002 (0.02/0.13) [0.01, 0.07] ×6.11 | 0.117±0.015 (0.07/0.36) [0.03, 0.19] ×5.18 | 0.061±0.005 (0.03/0.50) [0.04, 0.28] ×15.54 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.034±0.002 (0.02/0.11) [0.01, 0.06] ×5.65 | 0.098±0.007 (0.06/0.38) [0.03, 0.19] ×6.76 | 0.067±0.005 (0.04/0.39) [0.05, 0.34] ×10.73 |

## high_60, clouds on both, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.091±0.010 (0.06/0.18) [0.01, 0.21] ×2.97 | 0.167±0.020 (0.11/0.32) [0.06, 0.22] ×2.80 | 0.305±0.130 (0.20/0.67) [0.23, 0.49] ×3.90 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.119±0.008 (0.11/0.13) [0.02, 0.38] ×1.25 | 0.181±0.025 (0.18/0.19) [0.07, 0.22] ×1.14 | 0.367±0.151 (0.26/0.66) [0.29, 0.61] ×3.09 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.043±0.014 (0.02/0.17) [0.02, 0.07] ×6.53 | 0.071±0.026 (0.04/0.22) [0.01, 0.14] ×5.36 | 0.058±0.002 (0.03/0.38) [0.04, 0.39] ×11.91 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.048±0.013 (0.03/0.18) [0.02, 0.07] ×6.36 | 0.055±0.014 (0.03/0.15) [0.01, 0.11] ×4.56 | 0.059±0.003 (0.03/0.27) [0.04, 0.44] ×8.21 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.038±0.003 (0.02/0.12) [0.01, 0.10] ×5.40 | 0.119±0.013 (0.07/0.36) [0.03, 0.19] ×5.10 | 0.065±0.006 (0.03/0.54) [0.04, 0.21] ×15.72 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.037±0.000 (0.02/0.11) [0.01, 0.09] ×4.89 | 0.078±0.019 (0.05/0.23) [0.03, 0.13] ×4.66 | 0.074±0.008 (0.04/0.36) [0.04, 0.27] ×8.61 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.039±0.002 (0.02/0.12) [0.01, 0.08] ×5.17 | 0.118±0.013 (0.07/0.35) [0.03, 0.18] ×4.84 | 0.068±0.007 (0.04/0.51) [0.05, 0.26] ×14.04 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.039±0.002 (0.02/0.11) [0.02, 0.07] ×4.61 | 0.102±0.008 (0.06/0.37) [0.03, 0.18] ×6.22 | 0.075±0.008 (0.04/0.40) [0.05, 0.33] ×9.64 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | +0.008 | [-0.060, +0.059] | 0.925 | 0.814 | 17% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.057 | [-0.090, -0.015] | 0.001 | 0.001 | 0% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.009 | [-0.015, +0.268] | 0.713 | 0.415 | 60% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | +0.002 | [-0.023, +0.004] | 0.772 | 0.632 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.000 | [-0.029, +0.018] | 0.811 | 0.928 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | +0.003 | [-0.002, +0.075] | 0.493 | 0.341 | 60% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | +0.006 | [-0.038, +0.056] | 0.925 | 0.883 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.057 | [-0.074, -0.019] | 0.001 | 0.001 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.011 | [-0.020, +0.204] | 0.439 | 0.166 | 40% of 5 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | +0.013 | [-0.041, +0.064] | 0.760 | 0.649 | 33% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | -0.028 | [-0.049, -0.010] | 0.017 | 0.027 | 0% of 6 |
| nofill vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | water_change | -0.017 | [-0.025, +0.230] | 0.637 | 0.207 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | +0.002 | [-0.015, +0.004] | 0.743 | 0.600 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | +0.024 | [-0.007, +0.067] | 0.275 | 0.040 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | calibrated | hidden | water_change | +0.001 | [-0.005, +0.066] | 0.742 | 0.821 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | urban_gain | +0.012 | [-0.027, +0.061] | 0.765 | 0.713 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | forest_loss | -0.052 | [-0.092, -0.016] | 0.001 | 0.002 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | hidden | water_change | -0.018 | [-0.045, +0.179] | 0.291 | 0.078 | 50% of 4 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | urban_gain | -0.000 | [-0.007, +0.004] | 0.981 | 0.902 | 67% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | forest_loss | -0.017 | [-0.018, -0.002] | 0.035 | 0.003 | 17% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | whole | water_change | +0.008 | [+0.004, +0.068] | 0.029 | 0.064 | 75% of 4 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | urban_gain | -0.000 | [-0.012, +0.003] | 0.975 | 0.859 | 67% of 6 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | forest_loss | -0.038 | [-0.053, -0.001] | 0.030 | 0.001 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c09_p2_ftfusion | whole | water_change | +0.011 | [-0.002, +0.076] | 0.073 | 0.022 | 75% of 4 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | urban_gain | +0.004 | [+0.001, +0.009] | 0.002 | 0.003 | 67% of 6 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | forest_loss | -0.015 | [-0.027, -0.002] | 0.001 | 0.001 | 17% of 6 |
| calibrated vs argmax | nofill | trained:c09_p2_ftfusion | whole | water_change | +0.001 | [-0.001, +0.054] | 0.603 | 0.846 | 50% of 4 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | urban_gain | +0.029 | [+0.000, +0.174] | 0.025 | 0.015 | 83% of 6 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | forest_loss | +0.014 | [-0.008, +0.044] | 0.245 | 0.301 | 67% of 6 |
| calibrated vs argmax | true | trained:c09_p2_ftfusion | whole | water_change | +0.049 | [+0.038, +0.142] | 0.001 | 0.001 | 100% of 4 |

## high_60, clouds on both, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.185±0.026 (0.11/0.60) [0.04, 0.32] ×5.63 | 0.225±0.035 (0.16/0.39) [0.05, 0.30] ×2.50 | 0.498±0.145 (0.38/0.75) [0.09, 0.72] ×2.08 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.255±0.019 (0.18/0.47) [0.05, 0.49] ×2.72 | 0.264±0.036 (0.26/0.28) [0.10, 0.30] ×1.12 | 0.563±0.155 (0.46/0.75) [0.16, 0.80] ×1.77 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.048±0.016 (0.03/0.31) [0.02, 0.08] ×12.23 | 0.090±0.041 (0.05/0.26) [0.01, 0.19] ×4.94 | 0.079±0.006 (0.04/0.38) [0.00, 0.60] ×8.59 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.050±0.017 (0.03/0.32) [0.02, 0.08] ×12.19 | 0.073±0.019 (0.05/0.19) [0.01, 0.16] ×4.34 | 0.076±0.008 (0.04/0.28) [0.00, 0.59] ×6.35 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.071±0.010 (0.04/0.42) [0.02, 0.17] ×10.88 | 0.160±0.021 (0.10/0.49) [0.02, 0.28] ×5.18 | 0.091±0.006 (0.05/0.58) [0.01, 0.38] ×11.82 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.069±0.004 (0.04/0.39) [0.03, 0.14] ×10.38 | 0.098±0.031 (0.06/0.30) [0.02, 0.19] ×4.94 | 0.102±0.010 (0.06/0.40) [0.02, 0.44] ×6.94 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.072±0.004 (0.04/0.41) [0.03, 0.13] ×10.29 | 0.154±0.023 (0.09/0.44) [0.02, 0.28] ×4.71 | 0.100±0.008 (0.06/0.52) [0.01, 0.47] ×9.43 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.070±0.004 (0.04/0.38) [0.03, 0.11] ×9.97 | 0.133±0.015 (0.08/0.49) [0.02, 0.28] ×6.48 | 0.103±0.009 (0.06/0.44) [0.00, 0.54] ×7.44 |

## high_60, clouds on both, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.051±0.006 (0.04/0.09) [0.01, 0.14] ×2.40 | 0.137±0.014 (0.09/0.27) [0.05, 0.17] ×2.98 | 0.187±0.090 (0.11/0.57) [0.11, 0.32] ×6.24 |
| true | trained:c09_p2_ftfusion (upper bound) | calibrated | 0.062±0.005 (0.07/0.06) [0.01, 0.28] ×0.93 | 0.134±0.017 (0.13/0.14) [0.05, 0.17] ×1.15 | 0.231±0.109 (0.15/0.55) [0.13, 0.43] ×4.79 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.041±0.023 (0.02/0.13) [0.01, 0.07] ×5.29 | 0.061±0.019 (0.04/0.20) [0.01, 0.11] ×5.61 | 0.044±0.006 (0.02/0.37) [0.02, 0.24] ×16.17 |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.046±0.024 (0.03/0.15) [0.01, 0.08] ×5.09 | 0.046±0.013 (0.03/0.13) [0.01, 0.09] ×4.68 | 0.046±0.006 (0.02/0.27) [0.02, 0.28] ×10.61 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.021±0.001 (0.01/0.06) [0.01, 0.05] ×4.21 | 0.094±0.007 (0.06/0.28) [0.03, 0.13] ×5.06 | 0.045±0.008 (0.02/0.49) [0.03, 0.13] ×20.72 |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.020±0.002 (0.01/0.05) [0.01, 0.05] ×3.69 | 0.066±0.011 (0.04/0.18) [0.03, 0.10] ×4.50 | 0.051±0.014 (0.03/0.31) [0.03, 0.18] ×10.74 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.023±0.001 (0.01/0.06) [0.01, 0.05] ×4.06 | 0.099±0.008 (0.06/0.29) [0.03, 0.14] ×4.91 | 0.048±0.006 (0.03/0.50) [0.03, 0.17] ×19.95 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.022±0.001 (0.01/0.05) [0.01, 0.04] ×3.45 | 0.084±0.005 (0.05/0.29) [0.03, 0.13] ×6.06 | 0.053±0.009 (0.03/0.36) [0.03, 0.21] ×12.47 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c09_p2_ftfusion | 0.032 | 0.109 | 0.379 |
| nofill | trained:c09_p2_ftfusion | 0.019 | 0.038 | 0.078 |
| gaussian | trained:c09_p2_ftfusion | 0.016 | 0.050 | 0.075 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | 0.017 | 0.055 | 0.075 |
