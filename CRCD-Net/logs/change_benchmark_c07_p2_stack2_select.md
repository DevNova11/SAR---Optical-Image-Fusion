# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c07_p2_stack2_s0, trained:c07_p2_stack2_s1, trained:c07_p2_stack2_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.049±0.029 (0.05/0.05) [0.00, 0.07] ×0.92 | 0.084±0.011 (0.08/0.10) [0.00, 0.23] ×1.29 | 0.219±0.028 (0.48/0.14) [0.00, 0.59] ×0.31 |
| nofill | trained:c07_p2_stack2 | argmax | 0.038±0.024 (0.04/0.04) [0.00, 0.05] ×1.00 | 0.056±0.005 (0.04/0.09) [0.00, 0.07] ×2.19 | 0.216±0.071 (0.33/0.16) [0.00, 0.52] ×0.47 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.026±0.018 (0.03/0.03) [0.00, 0.03] ×1.10 | 0.057±0.013 (0.04/0.08) [0.00, 0.06] ×1.81 | 0.140±0.027 (0.15/0.14) [0.00, 0.35] ×1.10 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.027±0.019 (0.04/0.02) [0.00, 0.04] ×0.89 | 0.062±0.006 (0.05/0.08) [0.00, 0.07] ×1.64 | 0.141±0.025 (0.15/0.14) [0.00, 0.38] ×1.06 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.069±0.018 (0.07/0.07) [0.00, 0.14] ×1.04 | 0.122±0.012 (0.12/0.13) [0.00, 0.16] ×1.14 | 0.264±0.024 (0.46/0.19) [0.05, 0.43] ×0.41 |
| nofill | trained:c07_p2_stack2 | argmax | 0.063±0.016 (0.06/0.06) [0.00, 0.12] ×1.06 | 0.109±0.012 (0.10/0.13) [0.00, 0.11] ×1.35 | 0.261±0.013 (0.41/0.19) [0.04, 0.42] ×0.47 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.058±0.014 (0.06/0.06) [0.00, 0.12] ×1.08 | 0.111±0.012 (0.10/0.13) [0.00, 0.12] ×1.26 | 0.224±0.031 (0.29/0.19) [0.04, 0.39] ×0.67 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.060±0.013 (0.06/0.06) [0.00, 0.13] ×1.01 | 0.114±0.008 (0.10/0.13) [0.00, 0.13] ×1.22 | 0.225±0.026 (0.29/0.19) [0.03, 0.39] ×0.66 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.013 | [+0.001, +0.014] | 0.003 | 0.106 | 75% of 4 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | -0.000 | [-0.003, +0.019] | 0.724 | 0.907 | 67% of 3 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.082 | [-0.011, +0.171] | 0.305 | 0.147 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.000 | [-0.002, +0.009] | 0.960 | 0.896 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.006 | [+0.000, +0.020] | 0.105 | 0.488 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.001 | [-0.017, +0.027] | 0.710 | 0.713 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.012 | [+0.001, +0.015] | 0.041 | 0.362 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | forest_loss | -0.006 | [-0.011, +0.009] | 0.494 | 0.800 | 0% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.081 | [+0.000, +0.144] | 0.127 | 0.116 | 67% of 3 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.103±0.023 (0.12/0.09) [0.01, 0.22] ×0.84 | 0.179±0.027 (0.15/0.22) [0.00, 0.23] ×1.48 | 0.197±0.026 (0.29/0.15) [0.00, 0.65] ×0.54 |
| nofill | trained:c07_p2_stack2 | argmax | 0.094±0.017 (0.11/0.09) [0.01, 0.19] ×0.84 | 0.155±0.017 (0.13/0.20) [0.00, 0.16] ×1.60 | 0.189±0.035 (0.23/0.16) [0.00, 0.54] ×0.71 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.089±0.020 (0.11/0.07) [0.01, 0.20] ×0.68 | 0.150±0.020 (0.12/0.20) [0.00, 0.16] ×1.62 | 0.141±0.022 (0.14/0.14) [0.00, 0.49] ×1.03 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.089±0.018 (0.12/0.07) [0.01, 0.21] ×0.67 | 0.153±0.015 (0.13/0.19) [0.00, 0.16] ×1.56 | 0.139±0.017 (0.14/0.14) [0.00, 0.50] ×1.06 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.038±0.018 (0.04/0.04) [0.00, 0.07] ×1.18 | 0.086±0.003 (0.09/0.08) [0.00, 0.12] ×0.97 | 0.254±0.024 (0.43/0.18) [0.04, 0.40] ×0.42 |
| nofill | trained:c07_p2_stack2 | argmax | 0.035±0.017 (0.03/0.04) [0.00, 0.07] ×1.23 | 0.083±0.007 (0.08/0.09) [0.00, 0.09] ×1.24 | 0.247±0.014 (0.38/0.18) [0.04, 0.40] ×0.48 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.033±0.013 (0.03/0.04) [0.00, 0.06] ×1.41 | 0.087±0.008 (0.08/0.09) [0.00, 0.12] ×1.08 | 0.232±0.034 (0.32/0.18) [0.03, 0.37] ×0.60 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.035±0.012 (0.03/0.04) [0.00, 0.06] ×1.30 | 0.090±0.005 (0.09/0.09) [0.00, 0.12] ×1.06 | 0.231±0.029 (0.32/0.18) [0.03, 0.37] ×0.60 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.081±0.020 (0.08/0.08) [0.01, 0.17] ×1.06 | 0.103±0.009 (0.09/0.12) [0.00, 0.15] ×1.25 | 0.242±0.025 (0.50/0.16) [0.00, 0.51] ×0.32 |
| nofill | trained:c07_p2_stack2 | argmax | 0.035±0.003 (0.03/0.05) [0.01, 0.09] ×2.03 | 0.065±0.002 (0.05/0.09) [0.00, 0.08] ×1.77 | 0.284±0.039 (0.44/0.21) [0.00, 0.56] ×0.49 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.040±0.008 (0.03/0.09) [0.01, 0.05] ×3.37 | 0.042±0.012 (0.03/0.06) [0.00, 0.05] ×1.70 | 0.094±0.032 (0.11/0.09) [0.00, 0.18] ×1.08 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.043±0.008 (0.03/0.09) [0.01, 0.05] ×3.45 | 0.060±0.017 (0.05/0.09) [0.00, 0.08] ×1.88 | 0.118±0.037 (0.13/0.11) [0.00, 0.24] ×1.01 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.069±0.018 (0.07/0.07) [0.00, 0.14] ×1.04 | 0.122±0.012 (0.12/0.13) [0.00, 0.16] ×1.14 | 0.264±0.024 (0.46/0.19) [0.05, 0.43] ×0.41 |
| nofill | trained:c07_p2_stack2 | argmax | 0.042±0.004 (0.03/0.05) [0.00, 0.10] ×1.52 | 0.101±0.011 (0.09/0.12) [0.00, 0.10] ×1.36 | 0.286±0.023 (0.43/0.22) [0.03, 0.46] ×0.51 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.044±0.006 (0.03/0.07) [0.01, 0.07] ×2.19 | 0.089±0.004 (0.08/0.10) [0.00, 0.09] ×1.33 | 0.163±0.040 (0.20/0.15) [0.03, 0.25] ×0.85 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.045±0.006 (0.03/0.07) [0.01, 0.06] ×2.23 | 0.097±0.005 (0.08/0.12) [0.00, 0.10] ×1.41 | 0.179±0.036 (0.21/0.16) [0.03, 0.29] ×0.81 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.005 | [-0.020, +0.042] | 0.728 | 0.568 | 50% of 4 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.023 | [-0.004, +0.029] | 0.631 | 0.046 | 25% of 4 |
| nofill vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.197 | [+0.000, +0.379] | 0.098 | 0.001 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | urban_gain | +0.002 | [-0.002, +0.004] | 0.331 | 0.439 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.018 | [+0.000, +0.026] | 0.107 | 0.001 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.024 | [+0.000, +0.057] | 0.107 | 0.060 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | urban_gain | -0.007 | [-0.024, +0.043] | 0.726 | 0.448 | 25% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | forest_loss | +0.005 | [-0.007, +0.006] | 0.666 | 0.649 | 25% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | hidden | water_change | +0.173 | [+0.000, +0.322] | 0.098 | 0.001 | 67% of 3 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.103±0.023 (0.12/0.09) [0.01, 0.22] ×0.84 | 0.179±0.027 (0.15/0.22) [0.00, 0.23] ×1.48 | 0.197±0.026 (0.29/0.15) [0.00, 0.65] ×0.54 |
| nofill | trained:c07_p2_stack2 | argmax | 0.076±0.010 (0.08/0.08) [0.01, 0.15] ×1.03 | 0.148±0.019 (0.13/0.18) [0.00, 0.16] ×1.39 | 0.148±0.012 (0.18/0.13) [0.00, 0.37] ×0.71 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.070±0.009 (0.05/0.10) [0.01, 0.09] ×1.97 | 0.120±0.010 (0.09/0.17) [0.00, 0.14] ×1.77 | 0.065±0.019 (0.07/0.07) [0.00, 0.10] ×1.14 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.070±0.008 (0.05/0.11) [0.02, 0.09] ×2.03 | 0.126±0.011 (0.10/0.18) [0.00, 0.14] ×1.88 | 0.074±0.017 (0.07/0.08) [0.00, 0.14] ×1.14 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c07_p2_stack2 (upper bound) | argmax | 0.038±0.018 (0.04/0.04) [0.00, 0.07] ×1.18 | 0.086±0.003 (0.09/0.08) [0.00, 0.12] ×0.97 | 0.254±0.024 (0.43/0.18) [0.04, 0.40] ×0.42 |
| nofill | trained:c07_p2_stack2 | argmax | 0.018±0.007 (0.01/0.03) [0.00, 0.04] ×1.92 | 0.077±0.005 (0.07/0.09) [0.00, 0.09] ×1.35 | 0.292±0.024 (0.41/0.23) [0.03, 0.47] ×0.56 |
| gaussian | trained:c07_p2_stack2 | argmax | 0.020±0.007 (0.01/0.03) [0.00, 0.03] ×2.24 | 0.068±0.003 (0.07/0.07) [0.00, 0.08] ×1.11 | 0.182±0.040 (0.22/0.16) [0.03, 0.28] ×0.81 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.022±0.008 (0.02/0.04) [0.00, 0.03] ×2.29 | 0.078±0.003 (0.07/0.08) [0.00, 0.08] ×1.17 | 0.198±0.038 (0.24/0.17) [0.03, 0.31] ×0.79 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c07_p2_stack2 | 0.045 | 0.085 | 0.300 |
| nofill | trained:c07_p2_stack2 | 0.024 | 0.065 | 0.255 |
| gaussian | trained:c07_p2_stack2 | 0.021 | 0.053 | 0.146 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | 0.021 | 0.054 | 0.152 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c07_p2_stack2_s0 | 0.11 (0.050, 0.018) | 0.18 (0.115, 0.058) | 0.13 (0.203, 0.103) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c07_p2_stack2_s1 | 0.15 (0.062, 0.020) | 0.14 (0.117, 0.051) | 0.10 (0.268, 0.159) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c07_p2_stack2_s2 | 0.12 (0.083, 0.026) | 0.18 (0.124, 0.051) | 0.15 (0.338, 0.201) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c07_p2_stack2_s0 | 0.11 (0.050, 0.018) | 0.18 (0.116, 0.060) | 0.13 (0.203, 0.104) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c07_p2_stack2_s1 | 0.16 (0.062, 0.021) | 0.14 (0.118, 0.051) | 0.12 (0.271, 0.166) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c07_p2_stack2_s2 | 0.12 (0.086, 0.026) | 0.18 (0.125, 0.052) | 0.14 (0.333, 0.199) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c07_p2_stack2_s0 | 0.11 (0.050, 0.018) | 0.18 (0.116, 0.060) | 0.13 (0.196, 0.101) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c07_p2_stack2_s1 | 0.16 (0.062, 0.020) | 0.14 (0.118, 0.051) | 0.10 (0.255, 0.145) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c07_p2_stack2_s2 | 0.12 (0.084, 0.026) | 0.18 (0.125, 0.052) | 0.15 (0.322, 0.187) |
| gaussian|trained:c07_p2_stack2_s0 | 0.14 (0.049, 0.018) | 0.20 (0.112, 0.060) | 0.13 (0.189, 0.095) |
| gaussian|trained:c07_p2_stack2_s1 | 0.21 (0.059, 0.020) | 0.15 (0.113, 0.049) | 0.12 (0.248, 0.143) |
| gaussian|trained:c07_p2_stack2_s2 | 0.12 (0.083, 0.026) | 0.16 (0.122, 0.050) | 0.14 (0.319, 0.198) |
| nofill|trained:c07_p2_stack2_s0 | 0.11 (0.062, 0.022) | 0.22 (0.126, 0.073) | 0.18 (0.311, 0.213) |
| nofill|trained:c07_p2_stack2_s1 | 0.23 (0.058, 0.021) | 0.20 (0.114, 0.051) | 0.15 (0.375, 0.304) |
| nofill|trained:c07_p2_stack2_s2 | 0.17 (0.084, 0.029) | 0.18 (0.139, 0.071) | 0.15 (0.358, 0.247) |
| true|trained:c07_p2_stack2_s0 | 0.21 (0.081, 0.032) | 0.20 (0.148, 0.099) | 0.13 (0.301, 0.241) |
| true|trained:c07_p2_stack2_s1 | 0.23 (0.087, 0.039) | 0.16 (0.147, 0.072) | 0.15 (0.400, 0.351) |
| true|trained:c07_p2_stack2_s2 | 0.17 (0.137, 0.063) | 0.18 (0.172, 0.083) | 0.13 (0.421, 0.309) |
