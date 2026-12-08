# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c09_p2_ftfusion_s0, trained:c09_p2_ftfusion_s1, trained:c09_p2_ftfusion_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.101±0.011 (0.06/0.24) [0.02, 0.14] ×3.81 | 0.136±0.028 (0.09/0.28) [0.00, 0.17] ×3.08 | 0.248±0.049 (0.28/0.24) [0.01, 0.76] ×0.96 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.039±0.018 (0.02/0.17) [0.00, 0.07] ×6.66 | 0.066±0.014 (0.04/0.29) [0.00, 0.08] ×7.68 | 0.112±0.002 (0.07/0.22) [0.00, 0.32] ×2.99 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.089±0.008 (0.06/0.18) [0.00, 0.12] ×3.20 | 0.072±0.011 (0.04/0.23) [0.00, 0.09] ×5.26 | 0.106±0.019 (0.07/0.23) [0.01, 0.21] ×3.41 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.087±0.005 (0.06/0.15) [0.00, 0.12] ×2.40 | 0.078±0.008 (0.05/0.23) [0.00, 0.09] ×4.82 | 0.124±0.011 (0.08/0.23) [0.01, 0.29] ×2.80 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.090±0.006 (0.05/0.27) [0.01, 0.12] ×4.92 | 0.128±0.010 (0.08/0.27) [0.00, 0.15] ×3.20 | 0.414±0.066 (0.37/0.49) [0.08, 0.72] ×1.39 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.071±0.009 (0.04/0.24) [0.01, 0.08] ×5.84 | 0.103±0.007 (0.06/0.27) [0.00, 0.12] ×4.31 | 0.315±0.027 (0.23/0.48) [0.04, 0.56] ×2.07 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.089±0.001 (0.05/0.24) [0.01, 0.11] ×4.53 | 0.110±0.005 (0.07/0.26) [0.00, 0.13] ×3.70 | 0.301±0.011 (0.22/0.48) [0.05, 0.49] ×2.21 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.088±0.003 (0.05/0.23) [0.01, 0.11] ×4.24 | 0.112±0.004 (0.07/0.26) [0.00, 0.13] ×3.59 | 0.323±0.010 (0.24/0.49) [0.06, 0.57] ×2.01 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.045 | [-0.054, +0.006] | 0.527 | 0.145 | 50% of 4 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.007 | [-0.011, +0.032] | 0.629 | 0.514 | 33% of 3 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | +0.008 | [-0.014, +0.103] | 0.669 | 0.622 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.001 | [-0.006, +0.006] | 0.936 | 0.949 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | +0.005 | [+0.000, +0.016] | 0.105 | 0.060 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | +0.020 | [-0.001, +0.087] | 0.077 | 0.025 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.044 | [-0.060, +0.006] | 0.462 | 0.121 | 25% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | -0.012 | [-0.016, +0.024] | 0.629 | 0.309 | 33% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.011 | [-0.057, +0.052] | 0.508 | 0.482 | 25% of 4 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.132±0.009 (0.09/0.29) [0.02, 0.23] ×3.33 | 0.178±0.009 (0.12/0.36) [0.00, 0.21] ×3.03 | 0.132±0.044 (0.12/0.17) [0.01, 0.60] ×1.74 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.102±0.012 (0.06/0.26) [0.01, 0.13] ×4.16 | 0.133±0.009 (0.08/0.35) [0.00, 0.17] ×4.30 | 0.088±0.017 (0.06/0.16) [0.01, 0.32] ×2.78 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.122±0.004 (0.08/0.26) [0.01, 0.21] ×3.17 | 0.144±0.004 (0.09/0.32) [0.00, 0.18] ×3.42 | 0.090±0.011 (0.06/0.17) [0.01, 0.26] ×2.79 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.116±0.009 (0.08/0.23) [0.01, 0.21] ×3.00 | 0.147±0.004 (0.10/0.32) [0.00, 0.18] ×3.34 | 0.090±0.010 (0.06/0.17) [0.01, 0.31] ×2.75 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.063±0.008 (0.04/0.23) [0.01, 0.08] ×6.13 | 0.105±0.011 (0.07/0.23) [0.00, 0.12] ×3.29 | 0.456±0.064 (0.39/0.56) [0.07, 0.73] ×1.48 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.051±0.011 (0.03/0.20) [0.01, 0.06] ×7.14 | 0.088±0.008 (0.05/0.23) [0.00, 0.10] ×4.32 | 0.356±0.031 (0.26/0.55) [0.04, 0.60] ×2.13 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.065±0.004 (0.04/0.22) [0.01, 0.08] ×5.62 | 0.094±0.006 (0.06/0.23) [0.00, 0.11] ×3.83 | 0.344±0.006 (0.25/0.55) [0.05, 0.53] ×2.21 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.068±0.004 (0.04/0.21) [0.01, 0.08] ×5.28 | 0.096±0.004 (0.06/0.23) [0.00, 0.11] ×3.71 | 0.372±0.015 (0.28/0.56) [0.05, 0.61] ×2.00 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.112±0.002 (0.07/0.34) [0.01, 0.15] ×5.03 | 0.131±0.011 (0.08/0.32) [0.00, 0.17] ×3.84 | 0.390±0.071 (0.37/0.43) [0.01, 0.80] ×1.28 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.036±0.009 (0.02/0.24) [0.00, 0.05] ×12.78 | 0.049±0.017 (0.03/0.22) [0.00, 0.07] ×7.24 | 0.152±0.015 (0.10/0.31) [0.00, 0.34] ×3.02 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.049±0.009 (0.03/0.25) [0.00, 0.07] ×9.34 | 0.032±0.005 (0.02/0.10) [0.00, 0.05] ×5.43 | 0.129±0.020 (0.08/0.29) [0.01, 0.17] ×3.51 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.049±0.005 (0.03/0.26) [0.00, 0.07] ×9.80 | 0.047±0.005 (0.03/0.16) [0.00, 0.08] ×5.93 | 0.157±0.016 (0.11/0.30) [0.00, 0.22] ×2.89 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.090±0.006 (0.05/0.27) [0.01, 0.12] ×4.92 | 0.128±0.010 (0.08/0.27) [0.00, 0.15] ×3.20 | 0.414±0.066 (0.37/0.49) [0.08, 0.72] ×1.39 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.046±0.004 (0.03/0.22) [0.01, 0.06] ×8.83 | 0.080±0.005 (0.05/0.23) [0.00, 0.09] ×4.64 | 0.243±0.020 (0.17/0.41) [0.03, 0.46] ×2.40 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.056±0.002 (0.03/0.23) [0.00, 0.07] ×7.06 | 0.074±0.005 (0.05/0.18) [0.00, 0.09] ×3.87 | 0.218±0.019 (0.15/0.40) [0.05, 0.31] ×2.70 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.056±0.001 (0.03/0.23) [0.01, 0.07] ×7.29 | 0.081±0.004 (0.05/0.20) [0.00, 0.10] ×4.08 | 0.247±0.010 (0.18/0.41) [0.05, 0.37] ×2.33 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.013 | [-0.025, +0.001] | 0.105 | 0.013 | 25% of 4 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | +0.020 | [+0.000, +0.026] | 0.105 | 0.009 | 67% of 3 |
| nofill vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | +0.025 | [-0.017, +0.170] | 0.566 | 0.310 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.000 | [-0.003, +0.001] | 0.835 | 0.912 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | +0.015 | [+0.000, +0.023] | 0.105 | 0.046 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c09_p2_ftfusion | argmax | hidden | water_change | +0.028 | [-0.006, +0.071] | 0.141 | 0.010 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | urban_gain | -0.013 | [-0.025, +0.001] | 0.107 | 0.055 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | forest_loss | +0.005 | [-0.016, +0.023] | 0.641 | 0.648 | 33% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | hidden | water_change | -0.003 | [-0.046, +0.102] | 0.860 | 0.854 | 25% of 4 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.132±0.009 (0.09/0.29) [0.02, 0.23] ×3.33 | 0.178±0.009 (0.12/0.36) [0.00, 0.21] ×3.03 | 0.132±0.044 (0.12/0.17) [0.01, 0.60] ×1.74 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.078±0.001 (0.05/0.25) [0.01, 0.10] ×5.49 | 0.113±0.017 (0.07/0.27) [0.00, 0.14] ×4.01 | 0.041±0.013 (0.03/0.08) [0.00, 0.11] ×2.80 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.086±0.003 (0.05/0.25) [0.01, 0.12] ×4.76 | 0.094±0.004 (0.06/0.22) [0.00, 0.14] ×3.77 | 0.044±0.015 (0.03/0.09) [0.01, 0.08] ×3.00 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.081±0.002 (0.05/0.24) [0.01, 0.11] ×4.88 | 0.100±0.003 (0.06/0.25) [0.00, 0.14] ×4.00 | 0.044±0.007 (0.03/0.08) [0.01, 0.08] ×2.76 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c09_p2_ftfusion (upper bound) | argmax | 0.063±0.008 (0.04/0.23) [0.01, 0.08] ×6.13 | 0.105±0.011 (0.07/0.23) [0.00, 0.12] ×3.29 | 0.456±0.064 (0.39/0.56) [0.07, 0.73] ×1.48 |
| nofill | trained:c09_p2_ftfusion | argmax | 0.029±0.001 (0.02/0.18) [0.01, 0.04] ×11.28 | 0.067±0.012 (0.04/0.20) [0.00, 0.08] ×4.95 | 0.274±0.024 (0.19/0.50) [0.03, 0.50] ×2.63 |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.039±0.002 (0.02/0.19) [0.01, 0.05] ×8.71 | 0.064±0.007 (0.04/0.16) [0.00, 0.08] ×3.93 | 0.254±0.020 (0.17/0.48) [0.04, 0.37] ×2.80 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.041±0.002 (0.02/0.21) [0.01, 0.06] ×9.05 | 0.071±0.006 (0.04/0.18) [0.00, 0.09] ×4.13 | 0.287±0.008 (0.20/0.49) [0.05, 0.43] ×2.42 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c09_p2_ftfusion | 0.086 | 0.063 | 0.376 |
| nofill | trained:c09_p2_ftfusion | 0.022 | 0.034 | 0.201 |
| gaussian | trained:c09_p2_ftfusion | 0.030 | 0.038 | 0.199 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | 0.028 | 0.038 | 0.197 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c09_p2_ftfusion_s0 | 0.40 (0.088, 0.030) | 0.21 (0.086, 0.038) | 0.67 (0.313, 0.165) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c09_p2_ftfusion_s1 | 0.37 (0.083, 0.027) | 0.19 (0.088, 0.036) | 0.49 (0.363, 0.254) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|trained:c09_p2_ftfusion_s2 | 0.35 (0.083, 0.027) | 0.29 (0.102, 0.040) | 0.50 (0.292, 0.170) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c09_p2_ftfusion_s0 | 0.40 (0.089, 0.030) | 0.20 (0.088, 0.039) | 0.70 (0.309, 0.165) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c09_p2_ftfusion_s1 | 0.37 (0.084, 0.028) | 0.20 (0.089, 0.037) | 0.49 (0.358, 0.260) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|trained:c09_p2_ftfusion_s2 | 0.35 (0.083, 0.027) | 0.29 (0.102, 0.040) | 0.51 (0.297, 0.172) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c09_p2_ftfusion_s0 | 0.40 (0.088, 0.030) | 0.20 (0.086, 0.039) | 0.66 (0.305, 0.161) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c09_p2_ftfusion_s1 | 0.37 (0.084, 0.028) | 0.19 (0.089, 0.037) | 0.57 (0.353, 0.254) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|trained:c09_p2_ftfusion_s2 | 0.34 (0.083, 0.027) | 0.29 (0.103, 0.040) | 0.51 (0.295, 0.171) |
| gaussian|trained:c09_p2_ftfusion_s0 | 0.40 (0.096, 0.033) | 0.36 (0.090, 0.039) | 0.70 (0.268, 0.134) |
| gaussian|trained:c09_p2_ftfusion_s1 | 0.37 (0.085, 0.029) | 0.24 (0.086, 0.036) | 0.59 (0.339, 0.262) |
| gaussian|trained:c09_p2_ftfusion_s2 | 0.35 (0.083, 0.028) | 0.29 (0.095, 0.038) | 0.57 (0.293, 0.201) |
| nofill|trained:c09_p2_ftfusion_s0 | 0.37 (0.062, 0.020) | 0.37 (0.075, 0.032) | 0.71 (0.366, 0.206) |
| nofill|trained:c09_p2_ftfusion_s1 | 0.34 (0.069, 0.023) | 0.30 (0.086, 0.035) | 0.61 (0.303, 0.231) |
| nofill|trained:c09_p2_ftfusion_s2 | 0.31 (0.070, 0.023) | 0.30 (0.094, 0.035) | 0.52 (0.289, 0.165) |
| true|trained:c09_p2_ftfusion_s0 | 0.48 (0.171, 0.083) | 0.40 (0.128, 0.061) | 0.37 (0.542, 0.402) |
| true|trained:c09_p2_ftfusion_s1 | 0.50 (0.177, 0.107) | 0.31 (0.122, 0.058) | 0.47 (0.460, 0.408) |
| true|trained:c09_p2_ftfusion_s2 | 0.51 (0.161, 0.069) | 0.43 (0.142, 0.071) | 0.51 (0.416, 0.318) |
