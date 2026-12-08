# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: head:cc05_p2_storyholdout_s0, head:cc05_p2_storyholdout_s1, head:cc05_p2_storyholdout_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.091±0.024 (0.05/0.37) [0.01, 0.12] ×7.65 | 0.088±0.015 (0.05/0.41) [0.00, 0.11] ×8.51 | 0.174±0.104 (0.16/0.33) [0.00, 0.27] ×3.92 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.063±0.018 (0.04/0.12) [0.02, 0.09] ×2.89 | 0.082±0.019 (0.05/0.40) [0.00, 0.10] ×9.27 | 0.092±0.021 (0.05/0.43) [0.06, 0.12] ×8.99 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.036±0.019 (0.03/0.07) [0.01, 0.06] ×2.45 | 0.068±0.002 (0.04/0.37) [0.00, 0.08] ×9.94 | 0.057±0.019 (0.03/0.37) [0.00, 0.07] ×12.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.049±0.018 (0.05/0.08) [0.01, 0.06] ×1.90 | 0.084±0.004 (0.05/0.38) [0.00, 0.09] ×8.17 | 0.080±0.021 (0.04/0.45) [0.06, 0.12] ×10.86 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.086±0.021 (0.05/0.37) [0.01, 0.11] ×8.04 | 0.096±0.012 (0.05/0.42) [0.00, 0.10] ×7.89 | 0.207±0.162 (0.17/0.48) [0.02, 0.38] ×5.88 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.079±0.018 (0.05/0.28) [0.01, 0.10] ×6.26 | 0.094±0.014 (0.05/0.42) [0.00, 0.11] ×8.07 | 0.151±0.090 (0.10/0.52) [0.05, 0.28] ×7.62 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.076±0.017 (0.04/0.26) [0.01, 0.10] ×5.88 | 0.090±0.009 (0.05/0.41) [0.00, 0.10] ×8.18 | 0.104±0.018 (0.06/0.50) [0.01, 0.17] ×8.80 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.079±0.016 (0.05/0.26) [0.01, 0.10] ×5.71 | 0.095±0.008 (0.05/0.41) [0.00, 0.10] ×7.76 | 0.117±0.021 (0.07/0.52) [0.05, 0.20] ×8.20 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.022 | [+0.001, +0.051] | 0.041 | 0.102 | 75% of 4 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.010 | [+0.000, +0.027] | 0.138 | 0.170 | 67% of 3 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.032 | [-0.005, +0.076] | 0.290 | 0.032 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.012 | [-0.002, +0.015] | 0.096 | 0.026 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.016 | [+0.000, +0.017] | 0.107 | 0.002 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.021 | [+0.011, +0.115] | 0.010 | 0.001 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.010 | [-0.003, +0.048] | 0.249 | 0.514 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | -0.005 | [-0.015, +0.019] | 1.000 | 0.591 | 33% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.010 | [-0.057, +0.059] | 0.631 | 0.569 | 25% of 4 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.134±0.030 (0.08/0.39) [0.01, 0.17] ×5.01 | 0.130±0.028 (0.08/0.45) [0.00, 0.13] ×6.25 | 0.131±0.075 (0.11/0.25) [0.00, 0.14] ×3.63 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.111±0.023 (0.07/0.27) [0.02, 0.13] ×3.97 | 0.126±0.029 (0.07/0.47) [0.00, 0.15] ×6.84 | 0.091±0.025 (0.05/0.32) [0.07, 0.09] ×6.62 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.116±0.029 (0.08/0.25) [0.02, 0.14] ×3.45 | 0.128±0.029 (0.07/0.46) [0.00, 0.14] ×6.42 | 0.069±0.018 (0.04/0.27) [0.01, 0.09] ×6.86 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.119±0.027 (0.08/0.25) [0.01, 0.15] ×3.41 | 0.133±0.025 (0.08/0.46) [0.00, 0.15] ×6.11 | 0.097±0.016 (0.06/0.36) [0.08, 0.14] ×6.49 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.060±0.016 (0.03/0.32) [0.00, 0.08] ×10.10 | 0.083±0.008 (0.05/0.40) [0.00, 0.09] ×8.69 | 0.227±0.185 (0.19/0.52) [0.02, 0.45] ×6.13 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.063±0.016 (0.04/0.28) [0.01, 0.09] ×7.88 | 0.081±0.010 (0.05/0.39) [0.00, 0.09] ×8.68 | 0.175±0.120 (0.11/0.56) [0.04, 0.35] ×7.58 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.057±0.016 (0.03/0.25) [0.01, 0.08] ×7.64 | 0.076±0.011 (0.04/0.38) [0.00, 0.08] ×9.05 | 0.116±0.029 (0.07/0.53) [0.01, 0.21] ×8.66 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.059±0.016 (0.03/0.25) [0.00, 0.08] ×7.37 | 0.081±0.008 (0.05/0.39) [0.00, 0.09] ×8.57 | 0.126±0.027 (0.07/0.57) [0.04, 0.23] ×8.37 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.097±0.019 (0.05/0.48) [0.01, 0.14] ×9.33 | 0.100±0.011 (0.06/0.51) [0.00, 0.11] ×9.33 | 0.217±0.139 (0.18/0.43) [0.00, 0.44] ×4.17 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.037±0.009 (0.02/0.20) [0.01, 0.07] ×9.18 | 0.079±0.011 (0.04/0.35) [0.00, 0.11] ×7.98 | 0.103±0.004 (0.06/0.41) [0.03, 0.23] ×6.92 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.030±0.003 (0.02/0.25) [0.00, 0.05] ×15.73 | 0.060±0.003 (0.03/0.41) [0.00, 0.08] ×12.66 | 0.058±0.010 (0.03/0.34) [0.00, 0.06] ×10.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.030±0.003 (0.02/0.27) [0.00, 0.04] ×16.83 | 0.060±0.005 (0.03/0.44) [0.00, 0.07] ×13.73 | 0.079±0.011 (0.04/0.37) [0.05, 0.10] ×8.39 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.086±0.021 (0.05/0.37) [0.01, 0.11] ×8.04 | 0.096±0.012 (0.05/0.42) [0.00, 0.10] ×7.89 | 0.207±0.162 (0.17/0.48) [0.02, 0.38] ×5.88 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.051±0.008 (0.03/0.23) [0.01, 0.08] ×7.94 | 0.086±0.013 (0.05/0.35) [0.00, 0.10] ×7.28 | 0.124±0.046 (0.07/0.47) [0.03, 0.27] ×7.49 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.042±0.009 (0.02/0.26) [0.00, 0.07] ×11.31 | 0.075±0.007 (0.04/0.38) [0.00, 0.08] ×9.24 | 0.083±0.014 (0.05/0.43) [0.01, 0.12] ×9.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.042±0.007 (0.02/0.27) [0.00, 0.07] ×11.83 | 0.074±0.006 (0.04/0.39) [0.00, 0.08] ×9.68 | 0.100±0.018 (0.06/0.45) [0.05, 0.16] ×8.33 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.009 | [+0.001, +0.029] | 0.001 | 0.052 | 100% of 4 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.018 | [+0.000, +0.032] | 0.105 | 0.058 | 67% of 3 |
| nofill vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.044 | [-0.005, +0.169] | 0.418 | 0.029 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.000 | [-0.001, +0.001] | 0.411 | 0.436 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | -0.001 | [-0.004, +0.000] | 0.221 | 0.848 | 0% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.020 | [+0.004, +0.061] | 0.010 | 0.016 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | urban_gain | +0.009 | [+0.001, +0.028] | 0.001 | 0.055 | 100% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | forest_loss | +0.018 | [+0.000, +0.036] | 0.105 | 0.095 | 67% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | hidden | water_change | +0.024 | [-0.031, +0.133] | 0.631 | 0.210 | 25% of 4 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.134±0.030 (0.08/0.39) [0.01, 0.17] ×5.01 | 0.130±0.028 (0.08/0.45) [0.00, 0.13] ×6.25 | 0.131±0.075 (0.11/0.25) [0.00, 0.14] ×3.63 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.079±0.009 (0.05/0.21) [0.02, 0.11] ×4.31 | 0.121±0.023 (0.07/0.39) [0.00, 0.14] ×5.57 | 0.063±0.030 (0.04/0.24) [0.04, 0.07] ×6.65 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.068±0.016 (0.04/0.24) [0.01, 0.09] ×6.16 | 0.102±0.013 (0.06/0.41) [0.00, 0.12] ×7.08 | 0.053±0.026 (0.03/0.22) [0.00, 0.10] ×7.72 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.069±0.013 (0.04/0.25) [0.01, 0.09] ×6.35 | 0.106±0.014 (0.06/0.44) [0.00, 0.12] ×7.46 | 0.067±0.015 (0.04/0.27) [0.03, 0.09] ×7.09 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc05_p2_storyholdout (upper bound) | argmax | 0.060±0.016 (0.03/0.32) [0.00, 0.08] ×10.10 | 0.083±0.008 (0.05/0.40) [0.00, 0.09] ×8.69 | 0.227±0.185 (0.19/0.52) [0.02, 0.45] ×6.13 |
| nofill | head:cc05_p2_storyholdout | argmax | 0.040±0.007 (0.02/0.24) [0.00, 0.07] ×10.55 | 0.073±0.014 (0.04/0.33) [0.00, 0.08] ×8.13 | 0.145±0.073 (0.09/0.52) [0.03, 0.33] ×7.62 |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.032±0.007 (0.02/0.25) [0.00, 0.05] ×15.00 | 0.065±0.010 (0.04/0.37) [0.00, 0.07] ×10.30 | 0.095±0.026 (0.05/0.47) [0.01, 0.16] ×9.43 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.031±0.006 (0.02/0.26) [0.00, 0.05] ×15.82 | 0.062±0.005 (0.03/0.36) [0.00, 0.07] ×10.79 | 0.112±0.027 (0.06/0.50) [0.04, 0.20] ×8.39 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | head:cc05_p2_storyholdout | 0.125 | 0.062 | 0.260 |
| nofill | head:cc05_p2_storyholdout | 0.047 | 0.057 | 0.159 |
| gaussian | head:cc05_p2_storyholdout | 0.025 | 0.047 | 0.063 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | 0.024 | 0.048 | 0.080 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|head:cc05_p2_storyholdout_s0 | 0.65 (0.064, 0.021) | 0.70 (0.124, 0.046) | 0.94 (0.184, 0.079) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|head:cc05_p2_storyholdout_s1 | 0.78 (0.061, 0.018) | 0.82 (0.107, 0.043) | 0.97 (0.232, 0.107) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|head:cc05_p2_storyholdout_s2 | 0.83 (0.071, 0.029) | 0.78 (0.122, 0.055) | 0.92 (0.150, 0.061) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|head:cc05_p2_storyholdout_s0 | 0.65 (0.069, 0.023) | 0.70 (0.128, 0.048) | 0.94 (0.182, 0.076) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|head:cc05_p2_storyholdout_s1 | 0.81 (0.064, 0.019) | 0.83 (0.110, 0.044) | 0.97 (0.228, 0.102) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|head:cc05_p2_storyholdout_s2 | 0.83 (0.076, 0.032) | 0.79 (0.119, 0.055) | 0.93 (0.145, 0.059) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|head:cc05_p2_storyholdout_s0 | 0.68 (0.067, 0.022) | 0.69 (0.124, 0.046) | 0.94 (0.179, 0.077) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|head:cc05_p2_storyholdout_s1 | 0.81 (0.063, 0.018) | 0.82 (0.107, 0.044) | 0.97 (0.222, 0.101) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|head:cc05_p2_storyholdout_s2 | 0.82 (0.072, 0.030) | 0.78 (0.120, 0.055) | 0.93 (0.147, 0.061) |
| gaussian|head:cc05_p2_storyholdout_s0 | 0.66 (0.065, 0.022) | 0.70 (0.116, 0.044) | 0.94 (0.157, 0.061) |
| gaussian|head:cc05_p2_storyholdout_s1 | 0.82 (0.067, 0.019) | 0.84 (0.106, 0.044) | 0.97 (0.206, 0.083) |
| gaussian|head:cc05_p2_storyholdout_s2 | 0.83 (0.081, 0.035) | 0.79 (0.119, 0.055) | 0.88 (0.121, 0.046) |
| nofill|head:cc05_p2_storyholdout_s0 | 0.72 (0.083, 0.039) | 0.70 (0.127, 0.053) | 0.95 (0.241, 0.142) |
| nofill|head:cc05_p2_storyholdout_s1 | 0.82 (0.092, 0.048) | 0.82 (0.115, 0.049) | 0.98 (0.274, 0.169) |
| nofill|head:cc05_p2_storyholdout_s2 | 0.83 (0.113, 0.055) | 0.79 (0.141, 0.070) | 0.86 (0.257, 0.167) |
| true|head:cc05_p2_storyholdout_s0 | 0.76 (0.172, 0.108) | 0.70 (0.149, 0.064) | 0.95 (0.296, 0.178) |
| true|head:cc05_p2_storyholdout_s1 | 0.84 (0.236, 0.149) | 0.84 (0.136, 0.055) | 0.96 (0.409, 0.292) |
| true|head:cc05_p2_storyholdout_s2 | 0.87 (0.196, 0.117) | 0.79 (0.143, 0.068) | 0.79 (0.415, 0.311) |
