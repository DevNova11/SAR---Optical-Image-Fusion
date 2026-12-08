# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c01_p2_saropt_s0, trained:c01_p2_saropt_s1, trained:c01_p2_saropt_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.151±0.032 (0.10/0.31) [0.01, 0.21] ×3.21 | 0.152±0.011 (0.10/0.29) [0.00, 0.18] ×2.83 | 0.264±0.042 (0.28/0.25) [0.02, 0.77] ×0.90 |
| nofill | trained:c01_p2_saropt | argmax | 0.043±0.009 (0.03/0.10) [0.01, 0.07] ×3.96 | 0.083±0.008 (0.05/0.28) [0.00, 0.10] ×5.79 | 0.167±0.050 (0.11/0.35) [0.01, 0.35] ×3.25 |
| gaussian | trained:c01_p2_saropt | argmax | 0.044±0.023 (0.06/0.03) [0.01, 0.06] ×0.51 | 0.086±0.007 (0.05/0.24) [0.00, 0.10] ×4.56 | 0.084±0.016 (0.05/0.28) [0.01, 0.10] ×6.04 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.071±0.028 (0.11/0.05) [0.01, 0.09] ×0.45 | 0.097±0.012 (0.06/0.24) [0.00, 0.11] ×4.06 | 0.113±0.010 (0.07/0.28) [0.01, 0.17] ×4.10 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.134±0.016 (0.09/0.31) [0.01, 0.18] ×3.65 | 0.139±0.002 (0.09/0.26) [0.00, 0.16] ×2.73 | 0.454±0.042 (0.41/0.52) [0.06, 0.72] ×1.27 |
| nofill | trained:c01_p2_saropt | argmax | 0.097±0.010 (0.06/0.24) [0.01, 0.13] ×3.88 | 0.115±0.003 (0.07/0.26) [0.00, 0.14] ×3.43 | 0.359±0.004 (0.27/0.55) [0.04, 0.60] ×2.07 |
| gaussian | trained:c01_p2_saropt | argmax | 0.117±0.008 (0.08/0.21) [0.01, 0.15] ×2.59 | 0.119±0.002 (0.08/0.24) [0.00, 0.14] ×3.12 | 0.267±0.025 (0.18/0.53) [0.04, 0.34] ×2.99 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.122±0.007 (0.08/0.22) [0.01, 0.16] ×2.57 | 0.123±0.003 (0.08/0.25) [0.00, 0.14] ×3.00 | 0.316±0.009 (0.23/0.53) [0.04, 0.46] ×2.34 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | -0.002 | [-0.027, +0.017] | 0.850 | 0.962 | 25% of 4 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.003 | [-0.007, +0.030] | 0.855 | 0.915 | 67% of 3 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.086 | [-0.003, +0.253] | 0.107 | 0.011 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.028 | [-0.001, +0.036] | 0.112 | 0.056 | 75% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.011 | [+0.000, +0.012] | 0.105 | 0.005 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.031 | [-0.003, +0.083] | 0.111 | 0.027 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | -0.030 | [-0.046, -0.005] | 0.010 | 0.078 | 0% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.014 | [-0.019, +0.025] | 0.664 | 0.250 | 33% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | +0.055 | [-0.003, +0.183] | 0.107 | 0.039 | 50% of 4 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.170±0.019 (0.11/0.34) [0.02, 0.24] ×2.99 | 0.187±0.010 (0.13/0.35) [0.00, 0.22] ×2.78 | 0.162±0.034 (0.13/0.21) [0.02, 0.60] ×1.66 |
| nofill | trained:c01_p2_saropt | argmax | 0.119±0.013 (0.08/0.25) [0.02, 0.16] ×3.17 | 0.150±0.008 (0.10/0.33) [0.00, 0.20] ×3.47 | 0.127±0.028 (0.08/0.26) [0.01, 0.39] ×3.09 |
| gaussian | trained:c01_p2_saropt | argmax | 0.129±0.010 (0.09/0.21) [0.02, 0.19] ×2.22 | 0.153±0.011 (0.10/0.31) [0.00, 0.19] ×3.02 | 0.089±0.007 (0.06/0.21) [0.01, 0.13] ×3.77 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.137±0.010 (0.10/0.22) [0.02, 0.20] ×2.19 | 0.158±0.010 (0.11/0.31) [0.00, 0.20] ×2.93 | 0.100±0.009 (0.07/0.21) [0.01, 0.21] ×3.20 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.102±0.013 (0.06/0.26) [0.01, 0.15] ×4.19 | 0.114±0.003 (0.08/0.21) [0.00, 0.13] ×2.70 | 0.487±0.046 (0.42/0.58) [0.06, 0.73] ×1.39 |
| nofill | trained:c01_p2_saropt | argmax | 0.076±0.006 (0.05/0.21) [0.01, 0.11] ×4.56 | 0.098±0.002 (0.06/0.22) [0.00, 0.11] ×3.41 | 0.392±0.008 (0.29/0.61) [0.04, 0.64] ×2.09 |
| gaussian | trained:c01_p2_saropt | argmax | 0.098±0.007 (0.07/0.20) [0.01, 0.14] ×3.02 | 0.102±0.002 (0.07/0.21) [0.00, 0.11] ×3.17 | 0.309±0.018 (0.21/0.60) [0.04, 0.42] ×2.86 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.101±0.006 (0.07/0.20) [0.01, 0.14] ×2.95 | 0.107±0.001 (0.07/0.22) [0.00, 0.12] ×3.04 | 0.361±0.006 (0.26/0.60) [0.04, 0.52] ×2.30 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.171±0.030 (0.11/0.41) [0.01, 0.24] ×3.90 | 0.142±0.002 (0.09/0.32) [0.00, 0.18] ×3.45 | 0.420±0.039 (0.39/0.45) [0.02, 0.81] ×1.17 |
| nofill | trained:c01_p2_saropt | argmax | 0.035±0.003 (0.02/0.26) [0.00, 0.05] ×13.62 | 0.053±0.007 (0.03/0.24) [0.00, 0.07] ×8.11 | 0.177±0.013 (0.12/0.37) [0.00, 0.36] ×3.18 |
| gaussian | trained:c01_p2_saropt | argmax | 0.031±0.001 (0.02/0.27) [0.00, 0.06] ×16.36 | 0.031±0.002 (0.02/0.11) [0.00, 0.05] ×5.97 | 0.101±0.010 (0.06/0.33) [0.01, 0.12] ×5.64 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.034±0.001 (0.02/0.28) [0.00, 0.06] ×15.82 | 0.047±0.007 (0.03/0.18) [0.00, 0.07] ×6.49 | 0.131±0.006 (0.08/0.32) [0.00, 0.17] ×3.99 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.134±0.016 (0.09/0.31) [0.01, 0.18] ×3.65 | 0.139±0.002 (0.09/0.26) [0.00, 0.16] ×2.73 | 0.454±0.042 (0.41/0.52) [0.06, 0.72] ×1.27 |
| nofill | trained:c01_p2_saropt | argmax | 0.049±0.003 (0.03/0.23) [0.01, 0.06] ×8.51 | 0.080±0.002 (0.05/0.23) [0.00, 0.09] ×4.70 | 0.271±0.003 (0.19/0.47) [0.03, 0.48] ×2.44 |
| gaussian | trained:c01_p2_saropt | argmax | 0.044±0.001 (0.02/0.24) [0.01, 0.07] ×9.90 | 0.072±0.001 (0.05/0.17) [0.00, 0.09] ×3.80 | 0.184±0.012 (0.12/0.45) [0.04, 0.22] ×3.87 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.047±0.001 (0.03/0.25) [0.01, 0.07] ×9.62 | 0.080±0.005 (0.05/0.20) [0.00, 0.10] ×4.02 | 0.225±0.006 (0.15/0.44) [0.03, 0.30] ×2.91 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.004 | [-0.011, +0.009] | 0.425 | 0.226 | 50% of 4 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.022 | [+0.000, +0.027] | 0.105 | 0.014 | 67% of 3 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.077 | [-0.014, +0.253] | 0.141 | 0.035 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.003 | [-0.000, +0.005] | 0.534 | 0.022 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.016 | [+0.000, +0.025] | 0.105 | 0.014 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.030 | [-0.010, +0.062] | 0.141 | 0.041 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.001 | [-0.010, +0.003] | 0.538 | 0.646 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.007 | [-0.009, +0.013] | 0.518 | 0.386 | 67% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | +0.046 | [-0.002, +0.202] | 0.235 | 0.090 | 50% of 4 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.170±0.019 (0.11/0.34) [0.02, 0.24] ×2.99 | 0.187±0.010 (0.13/0.35) [0.00, 0.22] ×2.78 | 0.162±0.034 (0.13/0.21) [0.02, 0.60] ×1.66 |
| nofill | trained:c01_p2_saropt | argmax | 0.078±0.006 (0.05/0.25) [0.01, 0.10] ×5.42 | 0.109±0.013 (0.07/0.28) [0.00, 0.15] ×4.20 | 0.065±0.035 (0.04/0.14) [0.01, 0.15] ×3.27 |
| gaussian | trained:c01_p2_saropt | argmax | 0.070±0.005 (0.04/0.24) [0.02, 0.11] ×5.96 | 0.090±0.008 (0.06/0.21) [0.00, 0.14] ×3.67 | 0.043±0.002 (0.03/0.11) [0.02, 0.09] ×4.24 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.073±0.004 (0.04/0.25) [0.02, 0.11] ×5.96 | 0.095±0.009 (0.06/0.24) [0.00, 0.14] ×3.99 | 0.042±0.004 (0.03/0.10) [0.01, 0.09] ×3.57 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.102±0.013 (0.06/0.26) [0.01, 0.15] ×4.19 | 0.114±0.003 (0.08/0.21) [0.00, 0.13] ×2.70 | 0.487±0.046 (0.42/0.58) [0.06, 0.73] ×1.39 |
| nofill | trained:c01_p2_saropt | argmax | 0.034±0.001 (0.02/0.20) [0.00, 0.05] ×10.81 | 0.067±0.006 (0.04/0.20) [0.00, 0.08] ×4.94 | 0.297±0.016 (0.20/0.54) [0.03, 0.53] ×2.66 |
| gaussian | trained:c01_p2_saropt | argmax | 0.033±0.001 (0.02/0.23) [0.00, 0.04] ×12.82 | 0.063±0.002 (0.04/0.15) [0.00, 0.07] ×3.86 | 0.222±0.007 (0.14/0.53) [0.03, 0.29] ×3.80 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.034±0.001 (0.02/0.23) [0.00, 0.05] ×12.32 | 0.072±0.004 (0.04/0.18) [0.00, 0.08] ×4.03 | 0.267±0.007 (0.18/0.53) [0.03, 0.37] ×2.95 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c01_p2_saropt | 0.147 | 0.091 | 0.426 |
| nofill | trained:c01_p2_saropt | 0.026 | 0.041 | 0.245 |
| gaussian | trained:c01_p2_saropt | 0.022 | 0.038 | 0.117 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | 0.022 | 0.040 | 0.147 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c01_p2_saropt_s0 | 0.40 (0.065, 0.022) | 0.24 (0.098, 0.040) | 0.52 (0.280, 0.140) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c01_p2_saropt_s1 | 0.29 (0.066, 0.022) | 0.36 (0.098, 0.039) | 0.57 (0.303, 0.194) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c01_p2_saropt_s2 | 0.38 (0.070, 0.022) | 0.29 (0.095, 0.039) | 0.48 (0.271, 0.115) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c01_p2_saropt_s0 | 0.40 (0.066, 0.023) | 0.26 (0.100, 0.041) | 0.63 (0.274, 0.141) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c01_p2_saropt_s1 | 0.32 (0.065, 0.022) | 0.35 (0.101, 0.040) | 0.63 (0.300, 0.198) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c01_p2_saropt_s2 | 0.41 (0.070, 0.022) | 0.37 (0.097, 0.040) | 0.55 (0.264, 0.116) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c01_p2_saropt_s0 | 0.40 (0.067, 0.023) | 0.26 (0.099, 0.041) | 0.61 (0.270, 0.131) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c01_p2_saropt_s1 | 0.32 (0.066, 0.022) | 0.34 (0.101, 0.040) | 0.57 (0.293, 0.182) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c01_p2_saropt_s2 | 0.38 (0.070, 0.022) | 0.33 (0.096, 0.040) | 0.55 (0.261, 0.108) |
| gaussian|trained:c01_p2_saropt_s0 | 0.29 (0.061, 0.022) | 0.34 (0.091, 0.038) | 0.60 (0.222, 0.100) |
| gaussian|trained:c01_p2_saropt_s1 | 0.32 (0.064, 0.021) | 0.37 (0.097, 0.038) | 0.66 (0.267, 0.161) |
| gaussian|trained:c01_p2_saropt_s2 | 0.34 (0.066, 0.021) | 0.41 (0.093, 0.038) | 0.69 (0.223, 0.090) |
| nofill|trained:c01_p2_saropt_s0 | 0.48 (0.071, 0.027) | 0.34 (0.095, 0.038) | 0.81 (0.344, 0.280) |
| nofill|trained:c01_p2_saropt_s1 | 0.40 (0.061, 0.025) | 0.38 (0.099, 0.045) | 0.47 (0.322, 0.245) |
| nofill|trained:c01_p2_saropt_s2 | 0.38 (0.073, 0.026) | 0.37 (0.098, 0.040) | 0.58 (0.316, 0.209) |
| true|trained:c01_p2_saropt_s0 | 0.64 (0.226, 0.156) | 0.45 (0.162, 0.098) | 0.50 (0.519, 0.432) |
| true|trained:c01_p2_saropt_s1 | 0.56 (0.216, 0.154) | 0.45 (0.163, 0.094) | 0.59 (0.451, 0.406) |
| true|trained:c01_p2_saropt_s2 | 0.67 (0.234, 0.132) | 0.41 (0.157, 0.082) | 0.55 (0.492, 0.439) |
