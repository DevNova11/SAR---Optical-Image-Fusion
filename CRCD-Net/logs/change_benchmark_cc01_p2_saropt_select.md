# Change-detection benchmark on select (F1 vs Dynamic World change: weak labels, not ground truth)
models: head:cc01_p2_saropt_s0, head:cc01_p2_saropt_s1, head:cc01_p2_saropt_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: none (argmax only); AOIs: custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 3208, forest_loss 3604, water_change 1610
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.107±0.042 (0.06/0.41) [0.01, 0.13] ×7.05 | 0.109±0.010 (0.06/0.39) [0.00, 0.17] ×6.29 | 0.249±0.087 (0.21/0.32) [0.00, 0.52] ×1.57 |
| nofill | head:cc01_p2_saropt | argmax | 0.078±0.026 (0.05/0.22) [0.00, 0.11] ×5.00 | 0.097±0.009 (0.06/0.40) [0.00, 0.10] ×7.27 | 0.091±0.014 (0.05/0.39) [0.06, 0.13] ×7.45 |
| gaussian | head:cc01_p2_saropt | argmax | 0.084±0.044 (0.08/0.12) [0.01, 0.11] ×2.04 | 0.082±0.012 (0.04/0.48) [0.00, 0.10] ×10.82 | 0.073±0.005 (0.04/0.37) [0.05, 0.09] ×9.42 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.106±0.020 (0.10/0.13) [0.01, 0.13] ×1.63 | 0.089±0.015 (0.05/0.48) [0.00, 0.11] ×9.95 | 0.118±0.009 (0.07/0.43) [0.08, 0.16] ×6.30 |

## headline_25, clouds on t2, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.091±0.029 (0.05/0.38) [0.01, 0.11] ×7.98 | 0.116±0.013 (0.07/0.39) [0.00, 0.13] ×5.75 | 0.332±0.010 (0.25/0.51) [0.14, 0.64] ×2.09 |
| nofill | head:cc01_p2_saropt | argmax | 0.083±0.023 (0.05/0.32) [0.00, 0.10] ×7.18 | 0.112±0.006 (0.07/0.39) [0.00, 0.13] ×5.97 | 0.212±0.007 (0.13/0.54) [0.10, 0.37] ×4.08 |
| gaussian | head:cc01_p2_saropt | argmax | 0.085±0.026 (0.05/0.28) [0.01, 0.10] ×5.99 | 0.104±0.001 (0.06/0.41) [0.00, 0.13] ×6.82 | 0.186±0.026 (0.11/0.53) [0.11, 0.26] ×4.81 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.089±0.020 (0.05/0.29) [0.00, 0.11] ×5.85 | 0.108±0.001 (0.06/0.41) [0.00, 0.13] ×6.60 | 0.233±0.010 (0.15/0.55) [0.12, 0.40] ×3.74 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | -0.004 | [-0.056, +0.003] | 0.429 | 0.731 | 50% of 4 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.016 | [+0.000, +0.071] | 0.105 | 0.369 | 67% of 3 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.020 | [-0.007, +0.060] | 0.408 | 0.187 | 25% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.025 | [-0.045, +0.031] | 0.597 | 0.412 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.006 | [-0.002, +0.012] | 0.507 | 0.055 | 67% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.047 | [+0.016, +0.084] | 0.010 | 0.001 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | -0.029 | [-0.032, +0.003] | 0.347 | 0.420 | 25% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.010 | [-0.005, +0.071] | 0.513 | 0.548 | 33% of 3 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | -0.027 | [-0.040, -0.022] | 0.010 | 0.006 | 0% of 4 |

## headline_25, clouds on t2, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.143±0.035 (0.09/0.40) [0.01, 0.16] ×4.89 | 0.152±0.013 (0.09/0.46) [0.00, 0.16] ×5.11 | 0.186±0.049 (0.16/0.24) [0.01, 0.45] ×1.51 |
| nofill | head:cc01_p2_saropt | argmax | 0.121±0.023 (0.08/0.32) [0.00, 0.14] ×4.48 | 0.145±0.007 (0.09/0.48) [0.00, 0.17] ×5.57 | 0.098±0.022 (0.06/0.31) [0.08, 0.12] ×5.17 |
| gaussian | head:cc01_p2_saropt | argmax | 0.126±0.033 (0.08/0.28) [0.02, 0.14] ×3.64 | 0.150±0.009 (0.09/0.51) [0.00, 0.18] ×5.77 | 0.089±0.009 (0.05/0.28) [0.07, 0.11] ×5.34 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.130±0.018 (0.08/0.29) [0.00, 0.15] ×3.62 | 0.152±0.008 (0.09/0.50) [0.00, 0.18] ×5.60 | 0.131±0.015 (0.08/0.35) [0.11, 0.16] ×4.38 |

## headline_25, clouds on t2, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.064±0.022 (0.04/0.33) [0.00, 0.08] ×10.06 | 0.101±0.013 (0.06/0.35) [0.00, 0.12] ×6.07 | 0.365±0.023 (0.27/0.56) [0.13, 0.66] ×2.09 |
| nofill | head:cc01_p2_saropt | argmax | 0.063±0.024 (0.04/0.29) [0.00, 0.08] ×8.97 | 0.097±0.007 (0.06/0.35) [0.00, 0.12] ×6.16 | 0.255±0.015 (0.16/0.60) [0.11, 0.47] ×3.70 |
| gaussian | head:cc01_p2_saropt | argmax | 0.066±0.023 (0.04/0.26) [0.01, 0.08] ×7.63 | 0.086±0.005 (0.05/0.36) [0.00, 0.11] ×7.34 | 0.224±0.036 (0.14/0.59) [0.11, 0.34] ×4.34 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.066±0.019 (0.04/0.26) [0.00, 0.08] ×7.34 | 0.090±0.004 (0.05/0.36) [0.00, 0.11] ×7.10 | 0.267±0.017 (0.17/0.61) [0.12, 0.46] ×3.59 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), hidden pixels
DW change px: urban_gain 4692, forest_loss 6416, water_change 2807
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.111±0.033 (0.06/0.51) [0.01, 0.14] ×8.57 | 0.115±0.011 (0.07/0.45) [0.00, 0.14] ×6.90 | 0.322±0.040 (0.26/0.42) [0.00, 0.71] ×1.58 |
| nofill | head:cc01_p2_saropt | argmax | 0.048±0.003 (0.03/0.27) [0.00, 0.08] ×10.43 | 0.108±0.015 (0.06/0.35) [0.00, 0.15] ×5.33 | 0.125±0.011 (0.07/0.38) [0.03, 0.31] ×5.02 |
| gaussian | head:cc01_p2_saropt | argmax | 0.030±0.006 (0.02/0.27) [0.01, 0.04] ×17.26 | 0.060±0.007 (0.03/0.38) [0.00, 0.08] ×11.58 | 0.062±0.005 (0.03/0.29) [0.03, 0.08] ×8.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.033±0.004 (0.02/0.30) [0.01, 0.04] ×17.62 | 0.063±0.007 (0.03/0.43) [0.00, 0.08] ×12.70 | 0.094±0.010 (0.06/0.31) [0.04, 0.15] ×5.58 |

## headline_25, clouds on both, all pairs (13 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 9397, forest_loss 15208, water_change 4859
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.091±0.029 (0.05/0.38) [0.01, 0.11] ×7.98 | 0.116±0.013 (0.07/0.39) [0.00, 0.13] ×5.75 | 0.332±0.010 (0.25/0.51) [0.14, 0.64] ×2.09 |
| nofill | head:cc01_p2_saropt | argmax | 0.056±0.009 (0.03/0.27) [0.00, 0.08] ×8.86 | 0.114±0.002 (0.07/0.35) [0.00, 0.14] ×5.07 | 0.192±0.012 (0.12/0.49) [0.06, 0.41] ×4.12 |
| gaussian | head:cc01_p2_saropt | argmax | 0.042±0.011 (0.02/0.27) [0.01, 0.06] ×12.33 | 0.082±0.002 (0.05/0.36) [0.00, 0.10] ×7.73 | 0.125±0.010 (0.07/0.44) [0.07, 0.16] ×6.08 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.043±0.007 (0.02/0.28) [0.00, 0.06] ×12.47 | 0.083±0.003 (0.05/0.38) [0.00, 0.10] ×8.19 | 0.165±0.012 (0.10/0.45) [0.09, 0.26] ×4.49 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.019 | [-0.005, +0.044] | 0.226 | 0.041 | 75% of 4 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.050 | [+0.000, +0.067] | 0.105 | 0.001 | 67% of 3 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.063 | [-0.005, +0.236] | 0.070 | 0.031 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.003 | [-0.007, +0.005] | 0.566 | 0.205 | 50% of 4 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.003 | [-0.000, +0.004] | 0.752 | 0.197 | 0% of 3 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.032 | [+0.003, +0.075] | 0.010 | 0.006 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.015 | [-0.002, +0.039] | 0.098 | 0.050 | 75% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.047 | [+0.000, +0.067] | 0.107 | 0.001 | 50% of 4 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | +0.032 | [-0.030, +0.161] | 0.484 | 0.258 | 50% of 4 |

## headline_25, clouds on both, first_last pairs (4 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 4694, forest_loss 5016, water_change 1426
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.143±0.035 (0.09/0.40) [0.01, 0.16] ×4.89 | 0.152±0.013 (0.09/0.46) [0.00, 0.16] ×5.11 | 0.186±0.049 (0.16/0.24) [0.01, 0.45] ×1.51 |
| nofill | head:cc01_p2_saropt | argmax | 0.088±0.006 (0.05/0.27) [0.01, 0.12] ×5.05 | 0.145±0.009 (0.09/0.39) [0.00, 0.16] ×4.42 | 0.067±0.011 (0.04/0.20) [0.04, 0.12] ×4.96 |
| gaussian | head:cc01_p2_saropt | argmax | 0.070±0.019 (0.04/0.25) [0.02, 0.08] ×6.52 | 0.116±0.006 (0.07/0.42) [0.00, 0.15] ×6.23 | 0.050±0.016 (0.03/0.20) [0.02, 0.10] ×6.69 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.073±0.009 (0.04/0.27) [0.01, 0.09] ×6.67 | 0.119±0.007 (0.07/0.45) [0.00, 0.14] ×6.62 | 0.071±0.008 (0.04/0.22) [0.04, 0.09] ×5.16 |

## headline_25, clouds on both, consecutive pairs (10 pairs, 4 AOIs), whole pixels
DW change px: urban_gain 5199, forest_loss 10192, water_change 3816
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.064±0.022 (0.04/0.33) [0.00, 0.08] ×10.06 | 0.101±0.013 (0.06/0.35) [0.00, 0.12] ×6.07 | 0.365±0.023 (0.27/0.56) [0.13, 0.66] ×2.09 |
| nofill | head:cc01_p2_saropt | argmax | 0.041±0.010 (0.02/0.25) [0.00, 0.06] ×11.54 | 0.101±0.006 (0.06/0.32) [0.00, 0.13] ×5.39 | 0.219±0.014 (0.14/0.57) [0.06, 0.47] ×4.19 |
| gaussian | head:cc01_p2_saropt | argmax | 0.032±0.008 (0.02/0.27) [0.01, 0.05] ×16.58 | 0.070±0.001 (0.04/0.33) [0.00, 0.09] ×8.46 | 0.151±0.018 (0.09/0.50) [0.07, 0.23] ×5.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.032±0.006 (0.02/0.27) [0.00, 0.05] ×16.77 | 0.069±0.003 (0.04/0.35) [0.00, 0.08] ×8.97 | 0.194±0.016 (0.12/0.52) [0.09, 0.33] ×4.37 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | head:cc01_p2_saropt | 0.141 | 0.087 | 0.304 |
| nofill | head:cc01_p2_saropt | 0.064 | 0.073 | 0.193 |
| gaussian | head:cc01_p2_saropt | 0.026 | 0.054 | 0.081 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | 0.026 | 0.057 | 0.112 |

## Calibrated thresholds fit on select (custom_25p1181_55p1333, godavari_delta, jaisalmer_desert_town, kolar_town), whole region
| raw key | urban_gain τ (F1 in-sample, AP) | forest_loss τ (F1 in-sample, AP) | water_change τ (F1 in-sample, AP) |
|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|head:cc01_p2_saropt_s0 | 0.78 (0.054, 0.021) | 0.72 (0.132, 0.057) | 0.70 (0.218, 0.091) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|head:cc01_p2_saropt_s1 | 0.69 (0.084, 0.031) | 0.77 (0.125, 0.056) | 0.79 (0.261, 0.167) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s0|head:cc01_p2_saropt_s2 | 0.88 (0.065, 0.023) | 0.75 (0.120, 0.056) | 0.68 (0.222, 0.092) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|head:cc01_p2_saropt_s0 | 0.84 (0.055, 0.022) | 0.72 (0.136, 0.058) | 0.79 (0.212, 0.087) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|head:cc01_p2_saropt_s1 | 0.71 (0.090, 0.034) | 0.75 (0.130, 0.057) | 0.78 (0.251, 0.156) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s1|head:cc01_p2_saropt_s2 | 0.88 (0.069, 0.025) | 0.75 (0.126, 0.056) | 0.67 (0.218, 0.089) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|head:cc01_p2_saropt_s0 | 0.84 (0.055, 0.021) | 0.73 (0.135, 0.058) | 0.79 (0.211, 0.087) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|head:cc01_p2_saropt_s1 | 0.69 (0.086, 0.032) | 0.75 (0.125, 0.056) | 0.79 (0.243, 0.151) |
| fusion:r2_d5_w64_early__l1_ssim__refine_s2|head:cc01_p2_saropt_s2 | 0.88 (0.069, 0.024) | 0.75 (0.121, 0.056) | 0.67 (0.212, 0.086) |
| gaussian|head:cc01_p2_saropt_s0 | 0.91 (0.055, 0.021) | 0.72 (0.124, 0.055) | 0.87 (0.156, 0.062) |
| gaussian|head:cc01_p2_saropt_s1 | 0.70 (0.094, 0.034) | 0.73 (0.122, 0.053) | 0.84 (0.223, 0.116) |
| gaussian|head:cc01_p2_saropt_s2 | 0.90 (0.068, 0.024) | 0.75 (0.123, 0.055) | 0.67 (0.171, 0.065) |
| nofill|head:cc01_p2_saropt_s0 | 0.84 (0.110, 0.053) | 0.73 (0.136, 0.067) | 0.88 (0.271, 0.190) |
| nofill|head:cc01_p2_saropt_s1 | 0.74 (0.149, 0.086) | 0.70 (0.143, 0.075) | 0.76 (0.312, 0.209) |
| nofill|head:cc01_p2_saropt_s2 | 0.88 (0.116, 0.053) | 0.73 (0.149, 0.076) | 0.68 (0.310, 0.182) |
| true|head:cc01_p2_saropt_s0 | 0.92 (0.212, 0.117) | 0.75 (0.165, 0.088) | 0.86 (0.431, 0.308) |
| true|head:cc01_p2_saropt_s1 | 0.77 (0.257, 0.172) | 0.74 (0.147, 0.073) | 0.73 (0.435, 0.300) |
| true|head:cc01_p2_saropt_s2 | 0.90 (0.241, 0.135) | 0.75 (0.178, 0.100) | 0.73 (0.448, 0.304) |
