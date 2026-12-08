# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c08_p2_ftgauss_s0, trained:c08_p2_ftgauss_s1, trained:c08_p2_ftgauss_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.112±0.015 (0.07/0.26) [0.02, 0.15] ×3.74 | 0.142±0.027 (0.09/0.29) [0.00, 0.18] ×3.04 | 0.283±0.129 (0.30/0.28) [0.01, 0.75] ×1.04 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.041±0.018 (0.03/0.19) [0.00, 0.08] ×7.00 | 0.067±0.013 (0.04/0.29) [0.00, 0.08] ×7.76 | 0.113±0.011 (0.08/0.22) [0.00, 0.33] ×2.93 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.099±0.006 (0.07/0.20) [0.00, 0.13] ×3.13 | 0.076±0.010 (0.05/0.24) [0.00, 0.09] ×5.27 | 0.113±0.012 (0.08/0.23) [0.00, 0.26] ×3.11 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.090±0.007 (0.07/0.15) [0.00, 0.12] ×2.20 | 0.081±0.009 (0.05/0.24) [0.00, 0.10] ×4.82 | 0.128±0.007 (0.09/0.23) [0.00, 0.34] ×2.63 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.096±0.011 (0.06/0.28) [0.01, 0.12] ×4.89 | 0.134±0.013 (0.09/0.28) [0.00, 0.15] ×3.15 | 0.415±0.101 (0.36/0.50) [0.07, 0.72] ×1.45 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.075±0.009 (0.04/0.26) [0.01, 0.09] ×5.94 | 0.106±0.012 (0.07/0.28) [0.00, 0.13] ×4.28 | 0.312±0.046 (0.23/0.48) [0.04, 0.56] ×2.09 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.095±0.008 (0.06/0.26) [0.01, 0.11] ×4.50 | 0.115±0.008 (0.07/0.27) [0.00, 0.14] ×3.65 | 0.306±0.020 (0.23/0.48) [0.05, 0.52] ×2.14 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.092±0.008 (0.06/0.24) [0.01, 0.11] ×4.17 | 0.117±0.007 (0.08/0.27) [0.00, 0.14] ×3.54 | 0.325±0.032 (0.25/0.48) [0.05, 0.60] ×1.98 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.051 | [-0.061, +0.007] | 0.527 | 0.132 | 50% of 4 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.010 | [-0.014, +0.026] | 0.629 | 0.328 | 33% of 3 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | +0.000 | [-0.019, +0.071] | 0.864 | 0.997 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.008 | [-0.013, +0.005] | 0.525 | 0.724 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | +0.004 | [+0.000, +0.013] | 0.105 | 0.175 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | +0.016 | [-0.002, +0.101] | 0.169 | 0.067 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.044 | [-0.060, +0.006] | 0.462 | 0.099 | 25% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.014 | [-0.018, +0.021] | 0.629 | 0.227 | 33% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.016 | [-0.090, +0.017] | 0.246 | 0.219 | 25% of 4 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.140±0.016 (0.09/0.31) [0.02, 0.24] ×3.41 | 0.187±0.013 (0.13/0.37) [0.00, 0.22] ×2.99 | 0.157±0.098 (0.14/0.20) [0.01, 0.63] ×1.86 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.108±0.012 (0.07/0.28) [0.01, 0.13] ×4.29 | 0.140±0.015 (0.09/0.37) [0.00, 0.18] ×4.24 | 0.085±0.018 (0.06/0.16) [0.01, 0.34] ×2.87 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.130±0.011 (0.09/0.27) [0.01, 0.21] ×3.22 | 0.152±0.005 (0.10/0.34) [0.00, 0.19] ×3.40 | 0.091±0.015 (0.06/0.17) [0.01, 0.31] ×2.75 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.119±0.014 (0.08/0.24) [0.01, 0.21] ×3.02 | 0.154±0.006 (0.10/0.33) [0.00, 0.19] ×3.32 | 0.091±0.014 (0.06/0.17) [0.01, 0.38] ×2.74 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.067±0.010 (0.04/0.24) [0.01, 0.08] ×6.01 | 0.110±0.014 (0.07/0.23) [0.00, 0.13] ×3.22 | 0.452±0.089 (0.39/0.56) [0.07, 0.73] ×1.50 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.053±0.010 (0.03/0.21) [0.01, 0.07] ×7.20 | 0.090±0.011 (0.06/0.24) [0.00, 0.11] ×4.30 | 0.356±0.056 (0.26/0.55) [0.04, 0.59] ×2.11 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.069±0.007 (0.04/0.23) [0.01, 0.09] ×5.52 | 0.098±0.009 (0.06/0.24) [0.00, 0.11] ×3.77 | 0.352±0.022 (0.26/0.55) [0.05, 0.56] ×2.13 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.072±0.007 (0.04/0.22) [0.01, 0.09] ×5.13 | 0.100±0.007 (0.06/0.23) [0.00, 0.11] ×3.66 | 0.375±0.041 (0.28/0.55) [0.05, 0.63] ×1.96 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.121±0.010 (0.07/0.36) [0.01, 0.15] ×4.94 | 0.138±0.012 (0.09/0.33) [0.00, 0.17] ×3.77 | 0.400±0.122 (0.37/0.45) [0.00, 0.80] ×1.33 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.037±0.010 (0.02/0.25) [0.00, 0.05] ×12.72 | 0.047±0.016 (0.03/0.21) [0.00, 0.06] ×7.30 | 0.151±0.021 (0.10/0.30) [0.00, 0.34] ×2.96 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.054±0.006 (0.03/0.28) [0.00, 0.08] ×9.43 | 0.035±0.004 (0.02/0.11) [0.00, 0.06] ×5.41 | 0.129±0.010 (0.08/0.28) [0.01, 0.18] ×3.39 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.049±0.003 (0.03/0.27) [0.00, 0.07] ×10.00 | 0.050±0.006 (0.03/0.18) [0.00, 0.08] ×6.03 | 0.157±0.015 (0.11/0.30) [0.00, 0.24] ×2.83 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.096±0.011 (0.06/0.28) [0.01, 0.12] ×4.89 | 0.134±0.013 (0.09/0.28) [0.00, 0.15] ×3.15 | 0.415±0.101 (0.36/0.50) [0.07, 0.72] ×1.45 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.048±0.005 (0.03/0.23) [0.01, 0.06] ×8.81 | 0.080±0.003 (0.05/0.23) [0.00, 0.09] ×4.64 | 0.242±0.032 (0.17/0.41) [0.03, 0.46] ×2.38 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.060±0.001 (0.03/0.24) [0.00, 0.08] ×7.11 | 0.078±0.008 (0.05/0.19) [0.00, 0.10] ×3.84 | 0.218±0.007 (0.15/0.40) [0.04, 0.32] ×2.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.057±0.002 (0.03/0.24) [0.00, 0.07] ×7.40 | 0.084±0.008 (0.05/0.21) [0.00, 0.11] ×4.10 | 0.245±0.015 (0.18/0.41) [0.05, 0.38] ×2.32 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.018 | [-0.034, +0.002] | 0.105 | 0.008 | 25% of 4 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | +0.014 | [-0.002, +0.022] | 0.233 | 0.075 | 67% of 3 |
| nofill vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | +0.022 | [-0.015, +0.164] | 0.624 | 0.329 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.005 | [-0.010, +0.001] | 0.136 | 0.383 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | +0.015 | [+0.000, +0.024] | 0.105 | 0.053 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c08_p2_ftgauss | argmax | hidden | water_change | +0.028 | [-0.004, +0.077] | 0.141 | 0.008 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | urban_gain | -0.013 | [-0.024, +0.001] | 0.107 | 0.052 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | forest_loss | -0.001 | [-0.024, +0.021] | 0.964 | 0.902 | 33% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | hidden | water_change | -0.006 | [-0.041, +0.096] | 0.832 | 0.684 | 25% of 4 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.140±0.016 (0.09/0.31) [0.02, 0.24] ×3.41 | 0.187±0.013 (0.13/0.37) [0.00, 0.22] ×2.99 | 0.157±0.098 (0.14/0.20) [0.01, 0.63] ×1.86 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.081±0.004 (0.05/0.27) [0.01, 0.11] ×5.57 | 0.114±0.018 (0.07/0.28) [0.00, 0.14] ×4.02 | 0.039±0.014 (0.03/0.07) [0.00, 0.12] ×2.82 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.091±0.001 (0.05/0.26) [0.01, 0.12] ×4.81 | 0.101±0.007 (0.06/0.24) [0.00, 0.15] ×3.71 | 0.042±0.016 (0.03/0.08) [0.01, 0.07] ×3.00 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.081±0.006 (0.05/0.24) [0.01, 0.11] ×4.97 | 0.108±0.009 (0.07/0.27) [0.00, 0.15] ×4.00 | 0.044±0.009 (0.03/0.08) [0.00, 0.08] ×2.74 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c08_p2_ftgauss (upper bound) | argmax | 0.067±0.010 (0.04/0.24) [0.01, 0.08] ×6.01 | 0.110±0.014 (0.07/0.23) [0.00, 0.13] ×3.22 | 0.452±0.089 (0.39/0.56) [0.07, 0.73] ×1.50 |
| nofill | trained:c08_p2_ftgauss | argmax | 0.030±0.002 (0.02/0.18) [0.00, 0.04] ×11.16 | 0.066±0.009 (0.04/0.20) [0.00, 0.08] ×4.94 | 0.274±0.036 (0.19/0.49) [0.03, 0.50] ×2.59 |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.043±0.002 (0.02/0.21) [0.00, 0.06] ×8.74 | 0.066±0.010 (0.04/0.16) [0.00, 0.08] ×3.90 | 0.255±0.006 (0.17/0.48) [0.04, 0.38] ×2.74 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.043±0.002 (0.02/0.22) [0.00, 0.06] ×9.17 | 0.073±0.008 (0.05/0.19) [0.00, 0.09] ×4.15 | 0.287±0.019 (0.20/0.49) [0.05, 0.44] ×2.40 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c08_p2_ftgauss | 0.096 | 0.069 | 0.362 |
| nofill | trained:c08_p2_ftgauss | 0.023 | 0.034 | 0.200 |
| gaussian | trained:c08_p2_ftgauss | 0.031 | 0.039 | 0.180 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | 0.029 | 0.040 | 0.187 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c08_p2_ftgauss_s0 | 0.41 (0.093, 0.031) | 0.37 (0.094, 0.042) | 0.57 (0.344, 0.184) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c08_p2_ftgauss_s1 | 0.38 (0.079, 0.026) | 0.21 (0.085, 0.037) | 0.53 (0.350, 0.240) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c08_p2_ftgauss_s2 | 0.42 (0.087, 0.028) | 0.27 (0.100, 0.039) | 0.36 (0.263, 0.138) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c08_p2_ftgauss_s0 | 0.40 (0.093, 0.032) | 0.37 (0.097, 0.043) | 0.62 (0.340, 0.184) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c08_p2_ftgauss_s1 | 0.38 (0.079, 0.027) | 0.30 (0.087, 0.037) | 0.53 (0.346, 0.246) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c08_p2_ftgauss_s2 | 0.41 (0.086, 0.028) | 0.28 (0.100, 0.039) | 0.42 (0.266, 0.141) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c08_p2_ftgauss_s0 | 0.41 (0.093, 0.031) | 0.36 (0.095, 0.043) | 0.62 (0.341, 0.178) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c08_p2_ftgauss_s1 | 0.38 (0.079, 0.027) | 0.30 (0.086, 0.037) | 0.54 (0.338, 0.239) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c08_p2_ftgauss_s2 | 0.41 (0.086, 0.028) | 0.28 (0.100, 0.039) | 0.36 (0.263, 0.137) |
| gaussian|trained:c08_p2_ftgauss_s0 | 0.41 (0.102, 0.035) | 0.39 (0.099, 0.043) | 0.63 (0.302, 0.151) |
| gaussian|trained:c08_p2_ftgauss_s1 | 0.38 (0.080, 0.029) | 0.30 (0.086, 0.037) | 0.57 (0.315, 0.231) |
| gaussian|trained:c08_p2_ftgauss_s2 | 0.42 (0.087, 0.028) | 0.30 (0.093, 0.038) | 0.43 (0.264, 0.160) |
| nofill|trained:c08_p2_ftgauss_s0 | 0.39 (0.061, 0.020) | 0.37 (0.077, 0.033) | 0.68 (0.375, 0.231) |
| nofill|trained:c08_p2_ftgauss_s1 | 0.37 (0.070, 0.024) | 0.31 (0.085, 0.035) | 0.62 (0.304, 0.237) |
| nofill|trained:c08_p2_ftgauss_s2 | 0.38 (0.074, 0.024) | 0.28 (0.091, 0.035) | 0.44 (0.260, 0.133) |
| true|trained:c08_p2_ftgauss_s0 | 0.46 (0.194, 0.103) | 0.41 (0.146, 0.073) | 0.39 (0.577, 0.434) |
| true|trained:c08_p2_ftgauss_s1 | 0.51 (0.185, 0.106) | 0.36 (0.128, 0.062) | 0.48 (0.461, 0.396) |
| true|trained:c08_p2_ftgauss_s2 | 0.49 (0.184, 0.079) | 0.39 (0.143, 0.071) | 0.49 (0.362, 0.256) |
