# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c05_p2_storyholdout_s0, trained:c05_p2_storyholdout_s1, trained:c05_p2_storyholdout_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.126±0.020 (0.08/0.30) [0.01, 0.18] ×3.79 | 0.130±0.016 (0.09/0.22) [0.00, 0.21] ×2.35 | 0.270±0.020 (0.33/0.23) [0.00, 0.77] ×0.73 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.021±0.014 (0.01/0.05) [0.00, 0.04] ×3.57 | 0.076±0.010 (0.05/0.19) [0.00, 0.09] ×4.00 | 0.156±0.015 (0.10/0.31) [0.00, 0.39] ×2.92 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.028±0.034 (0.04/0.02) [0.00, 0.04] ×0.49 | 0.073±0.004 (0.05/0.14) [0.00, 0.09] ×2.76 | 0.068±0.018 (0.04/0.27) [0.00, 0.08] ×7.07 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.045±0.030 (0.07/0.03) [0.00, 0.06] ×0.44 | 0.088±0.003 (0.07/0.15) [0.00, 0.10] ×2.29 | 0.104±0.014 (0.06/0.27) [0.00, 0.15] ×4.28 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.123±0.015 (0.08/0.30) [0.01, 0.18] ×3.92 | 0.116±0.014 (0.08/0.19) [0.00, 0.12] ×2.25 | 0.468±0.028 (0.44/0.50) [0.08, 0.74] ×1.16 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.090±0.014 (0.06/0.21) [0.01, 0.13] ×3.80 | 0.100±0.014 (0.07/0.18) [0.00, 0.12] ×2.62 | 0.366±0.012 (0.28/0.53) [0.05, 0.64] ×1.88 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.110±0.007 (0.08/0.20) [0.01, 0.15] ×2.61 | 0.102±0.013 (0.07/0.17) [0.00, 0.11] ×2.31 | 0.244±0.030 (0.16/0.51) [0.04, 0.29] ×3.26 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.112±0.007 (0.08/0.20) [0.01, 0.15] ×2.61 | 0.106±0.011 (0.08/0.17) [0.00, 0.12] ×2.20 | 0.310±0.014 (0.22/0.52) [0.05, 0.44] ×2.33 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | -0.008 | [-0.024, +0.006] | 0.508 | 0.585 | 25% of 4 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.003 | [+0.000, +0.035] | 0.105 | 0.705 | 67% of 3 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.091 | [-0.001, +0.323] | 0.107 | 0.002 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.016 | [+0.000, +0.021] | 0.138 | 0.031 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.015 | [+0.000, +0.029] | 0.105 | 0.005 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.037 | [-0.000, +0.078] | 0.107 | 0.004 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | -0.023 | [-0.041, +0.000] | 0.107 | 0.254 | 0% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | -0.013 | [-0.017, +0.016] | 0.635 | 0.309 | 0% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.054 | [-0.000, +0.245] | 0.107 | 0.025 | 50% of 4 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.156±0.024 (0.10/0.32) [0.02, 0.22] ×3.22 | 0.145±0.020 (0.10/0.24) [0.00, 0.15] ×2.31 | 0.163±0.011 (0.15/0.19) [0.00, 0.65] ×1.34 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.102±0.019 (0.07/0.20) [0.02, 0.14] ×3.09 | 0.114±0.020 (0.08/0.21) [0.00, 0.14] ×2.69 | 0.116±0.016 (0.08/0.22) [0.00, 0.42] ×2.73 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.119±0.010 (0.09/0.19) [0.02, 0.17] ×2.24 | 0.112±0.020 (0.08/0.18) [0.00, 0.13] ×2.21 | 0.075±0.015 (0.05/0.19) [0.00, 0.12] ×4.11 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.123±0.010 (0.09/0.20) [0.02, 0.18] ×2.23 | 0.119±0.018 (0.09/0.19) [0.00, 0.14] ×2.13 | 0.093±0.007 (0.06/0.19) [0.00, 0.18] ×3.04 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.095±0.012 (0.06/0.26) [0.01, 0.15] ×4.41 | 0.102±0.011 (0.07/0.16) [0.00, 0.11] ×2.22 | 0.505±0.035 (0.45/0.57) [0.08, 0.75] ×1.27 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.077±0.012 (0.05/0.20) [0.01, 0.12] ×4.41 | 0.093±0.011 (0.06/0.17) [0.00, 0.11] ×2.59 | 0.407±0.016 (0.31/0.59) [0.05, 0.68] ×1.91 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.096±0.007 (0.06/0.19) [0.01, 0.15] ×2.99 | 0.097±0.009 (0.07/0.16) [0.00, 0.10] ×2.36 | 0.292±0.026 (0.20/0.58) [0.04, 0.38] ×3.02 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.098±0.007 (0.07/0.19) [0.01, 0.15] ×2.95 | 0.100±0.008 (0.07/0.16) [0.00, 0.11] ×2.24 | 0.360±0.010 (0.26/0.59) [0.05, 0.50] ×2.27 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.148±0.026 (0.09/0.40) [0.01, 0.22] ×4.53 | 0.114±0.016 (0.08/0.22) [0.00, 0.14] ×2.87 | 0.439±0.033 (0.44/0.44) [0.00, 0.82] ×1.03 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.029±0.001 (0.02/0.23) [0.00, 0.04] ×14.78 | 0.051±0.008 (0.03/0.33) [0.00, 0.07] ×11.56 | 0.184±0.015 (0.12/0.37) [0.00, 0.39] ×3.04 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.030±0.004 (0.02/0.25) [0.00, 0.05] ×16.21 | 0.034±0.013 (0.02/0.16) [0.00, 0.05] ×7.38 | 0.089±0.012 (0.05/0.32) [0.00, 0.12] ×6.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.031±0.004 (0.02/0.26) [0.00, 0.05] ×16.20 | 0.043±0.011 (0.02/0.20) [0.00, 0.07] ×7.87 | 0.128±0.010 (0.08/0.32) [0.00, 0.16] ×4.04 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.123±0.015 (0.08/0.30) [0.01, 0.18] ×3.92 | 0.116±0.014 (0.08/0.19) [0.00, 0.12] ×2.25 | 0.468±0.028 (0.44/0.50) [0.08, 0.74] ×1.16 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.042±0.002 (0.02/0.21) [0.01, 0.06] ×9.04 | 0.068±0.001 (0.04/0.23) [0.00, 0.08] ×5.94 | 0.278±0.012 (0.20/0.46) [0.03, 0.52] ×2.32 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.043±0.004 (0.02/0.23) [0.00, 0.07] ×9.81 | 0.062±0.005 (0.04/0.16) [0.00, 0.07] ×4.17 | 0.168±0.018 (0.10/0.43) [0.04, 0.19] ×4.18 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.043±0.004 (0.02/0.23) [0.01, 0.07] ×9.80 | 0.067±0.005 (0.04/0.18) [0.00, 0.08] ×4.38 | 0.222±0.012 (0.15/0.43) [0.04, 0.28] ×2.90 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | -0.001 | [-0.011, +0.001] | 0.620 | 0.579 | 75% of 4 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.014 | [-0.002, +0.021] | 0.171 | 0.043 | 67% of 3 |
| nofill vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.097 | [-0.004, +0.315] | 0.141 | 0.011 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | +0.001 | [-0.000, +0.002] | 0.126 | 0.026 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.008 | [+0.000, +0.013] | 0.136 | 0.060 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.040 | [-0.003, +0.062] | 0.107 | 0.006 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | urban_gain | -0.002 | [-0.012, +0.001] | 0.156 | 0.182 | 25% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | forest_loss | +0.006 | [-0.009, +0.014] | 0.416 | 0.276 | 67% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | hidden | water_change | +0.057 | [-0.000, +0.252] | 0.141 | 0.085 | 50% of 4 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.156±0.024 (0.10/0.32) [0.02, 0.22] ×3.22 | 0.145±0.020 (0.10/0.24) [0.00, 0.15] ×2.31 | 0.163±0.011 (0.15/0.19) [0.00, 0.65] ×1.34 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.065±0.006 (0.04/0.21) [0.02, 0.09] ×5.46 | 0.075±0.017 (0.05/0.23) [0.00, 0.09] ×5.27 | 0.071±0.023 (0.05/0.15) [0.00, 0.16] ×3.20 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.063±0.003 (0.04/0.22) [0.01, 0.10] ×6.02 | 0.060±0.008 (0.04/0.14) [0.00, 0.08] ×3.70 | 0.034±0.006 (0.02/0.10) [0.01, 0.10] ×4.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.065±0.004 (0.04/0.23) [0.01, 0.10] ×5.97 | 0.069±0.007 (0.04/0.17) [0.00, 0.09] ×3.99 | 0.040±0.003 (0.03/0.09) [0.00, 0.10] ×3.43 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c05_p2_storyholdout (upper bound) | argmax | 0.095±0.012 (0.06/0.26) [0.01, 0.15] ×4.41 | 0.102±0.011 (0.07/0.16) [0.00, 0.11] ×2.22 | 0.505±0.035 (0.45/0.57) [0.08, 0.75] ×1.27 |
| nofill | trained:c05_p2_storyholdout | argmax | 0.032±0.001 (0.02/0.20) [0.00, 0.04] ×11.70 | 0.065±0.005 (0.04/0.24) [0.00, 0.08] ×6.27 | 0.305±0.006 (0.21/0.53) [0.03, 0.57] ×2.49 |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.033±0.004 (0.02/0.22) [0.00, 0.05] ×12.56 | 0.063±0.005 (0.04/0.17) [0.00, 0.07] ×4.40 | 0.206±0.017 (0.13/0.51) [0.03, 0.26] ×4.00 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.033±0.004 (0.02/0.22) [0.00, 0.05] ×12.61 | 0.066±0.004 (0.04/0.19) [0.00, 0.07] ×4.57 | 0.266±0.011 (0.18/0.52) [0.04, 0.35] ×2.90 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c05_p2_storyholdout | 0.135 | 0.074 | 0.419 |
| nofill | trained:c05_p2_storyholdout | 0.022 | 0.033 | 0.249 |
| gaussian | trained:c05_p2_storyholdout | 0.020 | 0.032 | 0.109 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | 0.020 | 0.034 | 0.148 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c05_p2_storyholdout_s0 | 0.35 (0.072, 0.023) | 0.13 (0.083, 0.032) | 0.65 (0.272, 0.149) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c05_p2_storyholdout_s1 | 0.35 (0.061, 0.019) | 0.14 (0.088, 0.034) | 0.65 (0.303, 0.170) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c05_p2_storyholdout_s2 | 0.37 (0.064, 0.019) | 0.13 (0.080, 0.032) | 0.49 (0.274, 0.139) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c05_p2_storyholdout_s0 | 0.36 (0.073, 0.023) | 0.14 (0.086, 0.033) | 0.65 (0.264, 0.139) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c05_p2_storyholdout_s1 | 0.35 (0.061, 0.019) | 0.19 (0.092, 0.035) | 0.76 (0.292, 0.164) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c05_p2_storyholdout_s2 | 0.37 (0.065, 0.019) | 0.41 (0.082, 0.034) | 0.69 (0.268, 0.140) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c05_p2_storyholdout_s0 | 0.36 (0.072, 0.023) | 0.14 (0.086, 0.033) | 0.65 (0.262, 0.139) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c05_p2_storyholdout_s1 | 0.30 (0.061, 0.019) | 0.15 (0.091, 0.035) | 0.71 (0.287, 0.163) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c05_p2_storyholdout_s2 | 0.38 (0.065, 0.019) | 0.11 (0.081, 0.034) | 0.49 (0.260, 0.128) |
| gaussian|trained:c05_p2_storyholdout_s0 | 0.36 (0.070, 0.023) | 0.13 (0.077, 0.031) | 0.61 (0.213, 0.104) |
| gaussian|trained:c05_p2_storyholdout_s1 | 0.36 (0.060, 0.019) | 0.17 (0.089, 0.033) | 0.76 (0.247, 0.129) |
| gaussian|trained:c05_p2_storyholdout_s2 | 0.39 (0.063, 0.019) | 0.35 (0.077, 0.032) | 0.78 (0.206, 0.095) |
| nofill|trained:c05_p2_storyholdout_s0 | 0.35 (0.065, 0.023) | 0.13 (0.080, 0.032) | 0.65 (0.344, 0.268) |
| nofill|trained:c05_p2_storyholdout_s1 | 0.48 (0.060, 0.019) | 0.19 (0.084, 0.032) | 0.80 (0.325, 0.236) |
| nofill|trained:c05_p2_storyholdout_s2 | 0.47 (0.069, 0.022) | 0.31 (0.087, 0.035) | 0.47 (0.327, 0.242) |
| true|trained:c05_p2_storyholdout_s0 | 0.58 (0.193, 0.142) | 0.15 (0.118, 0.069) | 0.61 (0.520, 0.397) |
| true|trained:c05_p2_storyholdout_s1 | 0.66 (0.182, 0.117) | 0.24 (0.138, 0.082) | 0.63 (0.479, 0.378) |
| true|trained:c05_p2_storyholdout_s2 | 0.62 (0.228, 0.146) | 0.36 (0.144, 0.072) | 0.53 (0.516, 0.482) |
