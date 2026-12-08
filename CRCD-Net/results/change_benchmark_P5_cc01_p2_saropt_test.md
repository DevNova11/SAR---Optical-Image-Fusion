# Change-detection benchmark on test (F1 vs Dynamic World change: weak labels, not ground truth)
models: head:cc01_p2_saropt_s0, head:cc01_p2_saropt_s1, head:cc01_p2_saropt_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_cc01_p2_saropt.json; AOIs: bailadila_mining_test, custom_12p9532_80p1416, custom_25p2986_55p3123, hyderabad_outskirts, krs_reservoir, kutch_flats, parbhani_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (25 pairs, 7 AOIs), hidden pixels
DW change px: urban_gain 8335, forest_loss 35280, water_change 4321
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.275±0.102 (0.17/0.75) [0.01, 0.30] ×5.22 | 0.255±0.021 (0.17/0.48) [0.16, 0.30] ×2.79 | 0.349±0.084 (0.22/0.95) [0.01, 0.38] ×4.73 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.480±0.016 (0.61/0.40) [0.00, 0.52] ×0.66 | 0.199±0.040 (0.24/0.17) [0.08, 0.25] ×0.74 | 0.594±0.066 (0.45/0.88) [0.04, 0.59] ×2.01 |
| nofill | head:cc01_p2_saropt | argmax | 0.110±0.028 (0.08/0.21) [0.00, 0.17] ×2.62 | 0.183±0.013 (0.12/0.43) [0.06, 0.24] ×3.73 | 0.120±0.014 (0.06/0.89) [0.00, 0.23] ×14.09 |
| nofill | head:cc01_p2_saropt | calibrated | 0.056±0.032 (0.25/0.04) [0.00, 0.07] ×0.23 | 0.180±0.013 (0.17/0.21) [0.04, 0.26] ×1.35 | 0.207±0.040 (0.12/0.74) [0.00, 0.36] ×6.47 |
| gaussian | head:cc01_p2_saropt | argmax | 0.061±0.006 (0.06/0.09) [0.00, 0.09] ×1.92 | 0.206±0.019 (0.13/0.52) [0.10, 0.26] ×4.09 | 0.100±0.049 (0.05/0.87) [0.00, 0.10] ×19.75 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.041±0.032 (0.28/0.02) [0.00, 0.05] ×0.08 | 0.176±0.036 (0.15/0.22) [0.07, 0.22] ×1.46 | 0.156±0.020 (0.09/0.71) [0.00, 0.27] ×8.17 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.076±0.008 (0.07/0.11) [0.00, 0.11] ×1.77 | 0.224±0.023 (0.14/0.51) [0.12, 0.28] ×3.59 | 0.138±0.044 (0.08/0.89) [0.00, 0.15] ×13.62 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.049±0.032 (0.34/0.03) [0.00, 0.06] ×0.15 | 0.188±0.028 (0.19/0.19) [0.08, 0.22] ×1.03 | 0.176±0.021 (0.10/0.77) [0.00, 0.27] ×7.96 |

## headline_25, clouds on t2, all pairs (25 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 21088, forest_loss 113317, water_change 13113
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.200±0.070 (0.12/0.73) [0.03, 0.24] ×7.10 | 0.264±0.028 (0.18/0.50) [0.15, 0.31] ×2.83 | 0.388±0.054 (0.25/0.93) [0.06, 0.42] ×3.86 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.408±0.030 (0.51/0.34) [0.05, 0.45] ×0.68 | 0.219±0.053 (0.28/0.18) [0.15, 0.25] ×0.64 | 0.667±0.034 (0.55/0.86) [0.08, 0.70] ×1.58 |
| nofill | head:cc01_p2_saropt | argmax | 0.157±0.040 (0.10/0.51) [0.02, 0.20] ×6.02 | 0.236±0.014 (0.16/0.49) [0.12, 0.30] ×3.12 | 0.232±0.023 (0.13/0.91) [0.01, 0.35] ×6.94 |
| nofill | head:cc01_p2_saropt | calibrated | 0.271±0.031 (0.34/0.26) [0.05, 0.30] ×0.94 | 0.222±0.043 (0.24/0.22) [0.12, 0.27] ×0.94 | 0.407±0.062 (0.28/0.81) [0.01, 0.57] ×3.07 |
| gaussian | head:cc01_p2_saropt | argmax | 0.149±0.040 (0.09/0.46) [0.02, 0.19] ×5.67 | 0.244±0.029 (0.16/0.52) [0.13, 0.31] ×3.23 | 0.199±0.069 (0.11/0.90) [0.03, 0.22] ×8.93 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.268±0.022 (0.39/0.21) [0.03, 0.30] ×0.58 | 0.214±0.046 (0.22/0.21) [0.12, 0.25] ×0.92 | 0.344±0.030 (0.22/0.79) [0.02, 0.49] ×3.63 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.154±0.036 (0.10/0.47) [0.02, 0.19] ×5.60 | 0.253±0.027 (0.17/0.51) [0.13, 0.31] ×3.07 | 0.245±0.057 (0.14/0.91) [0.03, 0.28] ×6.90 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.269±0.030 (0.33/0.27) [0.04, 0.29] ×1.05 | 0.215±0.032 (0.25/0.19) [0.14, 0.24] ×0.74 | 0.359±0.034 (0.23/0.83) [0.03, 0.48] ×3.70 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.056 | [-0.009, +0.099] | 0.210 | 0.018 | 43% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | -0.025 | [-0.127, +0.025] | 0.551 | 0.297 | 33% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.035 | [-0.021, +0.136] | 0.603 | 0.305 | 29% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.019 | [-0.007, +0.026] | 0.463 | 0.072 | 29% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.018 | [+0.007, +0.034] | 0.001 | 0.005 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.037 | [+0.001, +0.053] | 0.031 | 0.001 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.038 | [-0.003, +0.081] | 0.147 | 0.033 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | -0.043 | [-0.162, +0.009] | 0.297 | 0.070 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | -0.003 | [-0.048, +0.090] | 0.988 | 0.882 | 29% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.015 | [+0.000, +0.040] | 0.045 | 0.092 | 50% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.005 | [-0.087, +0.059] | 0.962 | 0.958 | 40% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.044 | [-0.098, +0.168] | 0.569 | 0.451 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.010 | [+0.000, +0.012] | 0.041 | 0.620 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.014 | [-0.010, +0.032] | 0.271 | 0.303 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.018 | [-0.003, +0.023] | 0.162 | 0.094 | 29% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.004 | [-0.004, +0.039] | 0.376 | 0.402 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | forest_loss | -0.009 | [-0.080, +0.035] | 0.724 | 0.682 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.026 | [-0.098, +0.149] | 0.769 | 0.670 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | urban_gain | +0.118 | [+0.016, +0.129] | 0.016 | 0.001 | 43% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | forest_loss | -0.036 | [-0.078, +0.034] | 0.293 | 0.635 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | water_change | +0.125 | [-0.022, +0.198] | 0.614 | 0.027 | 29% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | urban_gain | +0.131 | [+0.006, +0.145] | 0.026 | 0.002 | 43% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | forest_loss | -0.028 | [-0.061, +0.024] | 0.275 | 0.666 | 33% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | water_change | +0.159 | [-0.029, +0.275] | 0.642 | 0.035 | 29% of 7 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | urban_gain | +0.118 | [+0.020, +0.130] | 0.022 | 0.002 | 43% of 7 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | forest_loss | -0.008 | [-0.030, +0.028] | 0.516 | 0.878 | 40% of 5 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | water_change | +0.168 | [-0.002, +0.227] | 0.206 | 0.005 | 43% of 7 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | urban_gain | +0.227 | [+0.000, +0.248] | 0.050 | 0.002 | 43% of 7 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | forest_loss | -0.041 | [-0.085, +0.040] | 0.232 | 0.550 | 40% of 5 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | water_change | +0.283 | [-0.004, +0.293] | 0.061 | 0.001 | 43% of 7 |

## headline_25, clouds on t2, first_last pairs (7 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 11376, forest_loss 12107, water_change 2137
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.329±0.081 (0.21/0.82) [0.06, 0.38] ×4.24 | 0.111±0.022 (0.06/0.52) [0.00, 0.29] ×8.63 | 0.349±0.055 (0.23/0.77) [0.02, 0.45] ×3.48 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.531±0.021 (0.65/0.45) [0.08, 0.58] ×0.71 | 0.145±0.034 (0.11/0.23) [0.01, 0.28] ×2.31 | 0.650±0.075 (0.66/0.67) [0.03, 0.78] ×1.07 |
| nofill | head:cc01_p2_saropt | argmax | 0.232±0.032 (0.16/0.50) [0.05, 0.28] ×3.49 | 0.089±0.019 (0.05/0.47) [0.00, 0.25] ×9.82 | 0.132±0.038 (0.07/0.70) [0.00, 0.25] ×10.04 |
| nofill | head:cc01_p2_saropt | calibrated | 0.319±0.030 (0.42/0.27) [0.07, 0.35] ×0.72 | 0.102±0.022 (0.07/0.22) [0.00, 0.24] ×3.47 | 0.226±0.018 (0.14/0.52) [0.00, 0.39] ×3.66 |
| gaussian | head:cc01_p2_saropt | argmax | 0.215±0.042 (0.15/0.44) [0.03, 0.25] ×3.28 | 0.112±0.024 (0.06/0.58) [0.00, 0.29] ×9.48 | 0.121±0.039 (0.07/0.75) [0.01, 0.17] ×12.35 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.313±0.031 (0.50/0.24) [0.06, 0.34] ×0.51 | 0.133±0.015 (0.09/0.28) [0.00, 0.26] ×3.27 | 0.148±0.024 (0.09/0.56) [0.00, 0.34] ×6.60 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.221±0.034 (0.15/0.45) [0.03, 0.26] ×3.24 | 0.112±0.021 (0.06/0.56) [0.00, 0.30] ×9.17 | 0.148±0.022 (0.08/0.74) [0.01, 0.24] ×9.14 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.319±0.024 (0.42/0.28) [0.06, 0.34] ×0.79 | 0.129±0.015 (0.09/0.24) [0.01, 0.26] ×2.83 | 0.176±0.012 (0.10/0.63) [0.01, 0.34] ×6.13 |

## headline_25, clouds on t2, consecutive pairs (19 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 10087, forest_loss 101210, water_change 11320
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.122±0.044 (0.07/0.60) [0.02, 0.15] ×10.18 | 0.321±0.053 (0.24/0.50) [0.12, 0.44] ×2.14 | 0.388±0.061 (0.25/0.93) [0.06, 0.41] ×3.90 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.252±0.026 (0.34/0.20) [0.02, 0.29] ×0.64 | 0.242±0.078 (0.40/0.18) [0.14, 0.30] ×0.44 | 0.663±0.035 (0.54/0.87) [0.09, 0.69] ×1.63 |
| nofill | head:cc01_p2_saropt | argmax | 0.114±0.032 (0.07/0.50) [0.01, 0.15] ×8.74 | 0.293±0.029 (0.21/0.49) [0.11, 0.43] ×2.32 | 0.258±0.035 (0.15/0.92) [0.01, 0.37] ×6.26 |
| nofill | head:cc01_p2_saropt | calibrated | 0.218±0.021 (0.26/0.23) [0.03, 0.25] ×1.16 | 0.262±0.069 (0.35/0.22) [0.13, 0.35] ×0.64 | 0.448±0.084 (0.31/0.84) [0.01, 0.60] ×2.87 |
| gaussian | head:cc01_p2_saropt | argmax | 0.110±0.031 (0.06/0.46) [0.01, 0.15] ×8.25 | 0.294±0.055 (0.21/0.51) [0.10, 0.42] ×2.48 | 0.219±0.079 (0.13/0.91) [0.03, 0.23] ×8.08 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.214±0.015 (0.29/0.18) [0.01, 0.25] ×0.65 | 0.241±0.068 (0.31/0.20) [0.12, 0.30] ×0.64 | 0.413±0.048 (0.28/0.81) [0.02, 0.52] ×2.97 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.114±0.029 (0.07/0.47) [0.01, 0.15] ×8.15 | 0.306±0.051 (0.22/0.51) [0.11, 0.43] ×2.34 | 0.269±0.070 (0.16/0.91) [0.04, 0.29] ×6.35 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.217±0.027 (0.25/0.24) [0.02, 0.24] ×1.32 | 0.243±0.048 (0.37/0.18) [0.14, 0.29] ×0.49 | 0.415±0.049 (0.28/0.85) [0.03, 0.50] ×3.15 |

## headline_25, clouds on both, all pairs (25 pairs, 7 AOIs), hidden pixels
DW change px: urban_gain 10626, forest_loss 56804, water_change 4729
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.219±0.078 (0.13/0.74) [0.02, 0.24] ×6.65 | 0.270±0.022 (0.19/0.50) [0.15, 0.32] ×2.69 | 0.287±0.062 (0.17/0.94) [0.01, 0.29] ×5.83 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.424±0.021 (0.52/0.37) [0.03, 0.46] ×0.73 | 0.216±0.048 (0.27/0.18) [0.12, 0.27] ×0.66 | 0.546±0.043 (0.40/0.87) [0.01, 0.57] ×2.22 |
| nofill | head:cc01_p2_saropt | argmax | 0.136±0.028 (0.09/0.26) [0.04, 0.16] ×2.67 | 0.220±0.045 (0.15/0.40) [0.11, 0.31] ×2.57 | 0.100±0.021 (0.05/0.88) [0.00, 0.17] ×17.36 |
| nofill | head:cc01_p2_saropt | calibrated | 0.054±0.004 (0.14/0.03) [0.00, 0.07] ×0.27 | 0.180±0.039 (0.24/0.15) [0.06, 0.25] ×0.70 | 0.202±0.042 (0.12/0.73) [0.00, 0.35] ×6.59 |
| gaussian | head:cc01_p2_saropt | argmax | 0.072±0.011 (0.04/0.26) [0.00, 0.09] ×6.22 | 0.211±0.030 (0.14/0.49) [0.10, 0.29] ×3.54 | 0.075±0.035 (0.04/0.84) [0.00, 0.07] ×25.53 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.097±0.010 (0.08/0.13) [0.00, 0.15] ×1.77 | 0.182±0.046 (0.17/0.21) [0.11, 0.23] ×1.18 | 0.128±0.016 (0.07/0.67) [0.00, 0.19] ×9.51 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.081±0.010 (0.05/0.27) [0.01, 0.10] ×5.79 | 0.212±0.020 (0.14/0.48) [0.11, 0.30] ×3.47 | 0.122±0.046 (0.07/0.84) [0.00, 0.13] ×15.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.093±0.013 (0.07/0.15) [0.00, 0.11] ×2.19 | 0.187±0.028 (0.20/0.19) [0.12, 0.23] ×0.99 | 0.180±0.024 (0.10/0.73) [0.00, 0.28] ×7.30 |

## headline_25, clouds on both, all pairs (25 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 21088, forest_loss 113317, water_change 13113
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.200±0.070 (0.12/0.73) [0.03, 0.24] ×7.10 | 0.264±0.028 (0.18/0.50) [0.15, 0.31] ×2.83 | 0.388±0.054 (0.25/0.93) [0.06, 0.42] ×3.86 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.408±0.030 (0.51/0.34) [0.05, 0.45] ×0.68 | 0.219±0.053 (0.28/0.18) [0.15, 0.25] ×0.64 | 0.667±0.034 (0.55/0.86) [0.08, 0.70] ×1.58 |
| nofill | head:cc01_p2_saropt | argmax | 0.167±0.028 (0.10/0.48) [0.03, 0.21] ×5.03 | 0.240±0.010 (0.16/0.46) [0.12, 0.31] ×2.78 | 0.205±0.037 (0.12/0.91) [0.01, 0.31] ×8.10 |
| nofill | head:cc01_p2_saropt | calibrated | 0.259±0.015 (0.34/0.22) [0.04, 0.29] ×0.73 | 0.212±0.035 (0.26/0.19) [0.12, 0.25] ×0.75 | 0.397±0.067 (0.27/0.81) [0.01, 0.57] ×3.18 |
| gaussian | head:cc01_p2_saropt | argmax | 0.126±0.019 (0.07/0.48) [0.01, 0.16] ×6.82 | 0.233±0.030 (0.15/0.50) [0.13, 0.29] ×3.26 | 0.165±0.061 (0.09/0.89) [0.03, 0.17] ×11.09 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.211±0.015 (0.19/0.24) [0.02, 0.23] ×1.32 | 0.204±0.046 (0.21/0.20) [0.13, 0.23] ×0.94 | 0.300±0.035 (0.19/0.77) [0.01, 0.41] ×4.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.132±0.014 (0.08/0.49) [0.02, 0.17] ×6.60 | 0.234±0.023 (0.15/0.50) [0.12, 0.30] ×3.22 | 0.233±0.070 (0.14/0.89) [0.03, 0.26] ×7.51 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.209±0.014 (0.17/0.29) [0.02, 0.23] ×1.83 | 0.203±0.029 (0.23/0.19) [0.13, 0.23] ×0.82 | 0.365±0.040 (0.24/0.82) [0.02, 0.49] ×3.54 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.069 | [+0.015, +0.086] | 0.008 | 0.001 | 57% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.008 | [-0.131, +0.062] | 0.904 | 0.985 | 67% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.033 | [-0.012, +0.104] | 0.478 | 0.193 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.010 | [-0.004, +0.015] | 0.140 | 0.014 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.000 | [-0.016, +0.018] | 0.826 | 0.931 | 83% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.038 | [+0.001, +0.052] | 0.031 | 0.001 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.059 | [+0.017, +0.077] | 0.003 | 0.001 | 57% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.008 | [-0.129, +0.066] | 0.950 | 0.932 | 29% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | -0.005 | [-0.041, +0.060] | 0.979 | 0.800 | 33% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | -0.042 | [-0.151, -0.001] | 0.021 | 0.009 | 14% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | -0.007 | [-0.137, +0.045] | 0.817 | 0.753 | 60% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.066 | [-0.031, +0.180] | 0.289 | 0.163 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | -0.002 | [-0.054, +0.005] | 0.853 | 0.704 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.002 | [-0.038, +0.027] | 0.877 | 0.877 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.049 | [+0.001, +0.081] | 0.031 | 0.001 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | urban_gain | -0.040 | [-0.101, -0.002] | 0.002 | 0.001 | 0% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | forest_loss | -0.009 | [-0.102, +0.039] | 0.701 | 0.649 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.017 | [-0.107, +0.124] | 0.633 | 0.729 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | urban_gain | +0.079 | [+0.005, +0.092] | 0.030 | 0.002 | 43% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | forest_loss | -0.028 | [-0.076, +0.036] | 0.363 | 0.702 | 29% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | water_change | +0.150 | [-0.019, +0.235] | 0.589 | 0.021 | 29% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | urban_gain | +0.087 | [+0.006, +0.115] | 0.018 | 0.002 | 43% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | forest_loss | -0.025 | [-0.060, +0.022] | 0.333 | 0.730 | 33% of 6 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | water_change | +0.148 | [-0.022, +0.234] | 0.623 | 0.032 | 29% of 7 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | urban_gain | +0.097 | [-0.011, +0.117] | 0.100 | 0.009 | 43% of 7 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | forest_loss | -0.025 | [-0.056, +0.034] | 0.348 | 0.648 | 33% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | water_change | +0.186 | [+0.001, +0.264] | 0.037 | 0.001 | 57% of 7 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | urban_gain | +0.227 | [+0.000, +0.248] | 0.050 | 0.002 | 43% of 7 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | forest_loss | -0.041 | [-0.085, +0.040] | 0.232 | 0.550 | 40% of 5 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | water_change | +0.283 | [-0.004, +0.293] | 0.061 | 0.001 | 43% of 7 |

## headline_25, clouds on both, first_last pairs (7 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 11376, forest_loss 12107, water_change 2137
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.329±0.081 (0.21/0.82) [0.06, 0.38] ×4.24 | 0.111±0.022 (0.06/0.52) [0.00, 0.29] ×8.63 | 0.349±0.055 (0.23/0.77) [0.02, 0.45] ×3.48 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.531±0.021 (0.65/0.45) [0.08, 0.58] ×0.71 | 0.145±0.034 (0.11/0.23) [0.01, 0.28] ×2.31 | 0.650±0.075 (0.66/0.67) [0.03, 0.78] ×1.07 |
| nofill | head:cc01_p2_saropt | argmax | 0.244±0.019 (0.17/0.49) [0.06, 0.30] ×3.05 | 0.095±0.018 (0.05/0.44) [0.00, 0.27] ×8.22 | 0.134±0.021 (0.07/0.70) [0.00, 0.27] ×9.62 |
| nofill | head:cc01_p2_saropt | calibrated | 0.299±0.022 (0.42/0.24) [0.04, 0.34] ×0.61 | 0.116±0.025 (0.08/0.20) [0.01, 0.25] ×2.59 | 0.255±0.046 (0.17/0.54) [0.01, 0.47] ×3.38 |
| gaussian | head:cc01_p2_saropt | argmax | 0.193±0.020 (0.12/0.45) [0.03, 0.23] ×3.73 | 0.117±0.033 (0.07/0.59) [0.00, 0.27] ×9.46 | 0.111±0.016 (0.06/0.75) [0.01, 0.17] ×12.74 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.286±0.013 (0.32/0.27) [0.04, 0.31] ×0.89 | 0.142±0.035 (0.10/0.29) [0.01, 0.25] ×3.33 | 0.144±0.007 (0.08/0.56) [0.00, 0.30] ×6.78 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.202±0.014 (0.13/0.47) [0.04, 0.24] ×3.67 | 0.116±0.027 (0.06/0.60) [0.00, 0.27] ×9.56 | 0.160±0.020 (0.09/0.72) [0.01, 0.30] ×8.17 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.282±0.013 (0.27/0.31) [0.04, 0.31] ×1.20 | 0.140±0.026 (0.10/0.27) [0.01, 0.25] ×2.96 | 0.212±0.008 (0.13/0.62) [0.01, 0.50] ×4.88 |

## headline_25, clouds on both, consecutive pairs (19 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 10087, forest_loss 101210, water_change 11320
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.122±0.044 (0.07/0.60) [0.02, 0.15] ×10.18 | 0.321±0.053 (0.24/0.50) [0.12, 0.44] ×2.14 | 0.388±0.061 (0.25/0.93) [0.06, 0.41] ×3.90 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.252±0.026 (0.34/0.20) [0.02, 0.29] ×0.64 | 0.242±0.078 (0.40/0.18) [0.14, 0.30] ×0.44 | 0.663±0.035 (0.54/0.87) [0.09, 0.69] ×1.63 |
| nofill | head:cc01_p2_saropt | argmax | 0.121±0.026 (0.07/0.47) [0.02, 0.16] ×7.31 | 0.291±0.019 (0.22/0.46) [0.12, 0.43] ×2.13 | 0.218±0.046 (0.12/0.92) [0.01, 0.31] ×7.74 |
| nofill | head:cc01_p2_saropt | calibrated | 0.201±0.013 (0.24/0.19) [0.01, 0.25] ×0.92 | 0.240±0.055 (0.36/0.19) [0.12, 0.32] ×0.53 | 0.419±0.075 (0.28/0.83) [0.01, 0.58] ×3.09 |
| gaussian | head:cc01_p2_saropt | argmax | 0.092±0.014 (0.05/0.50) [0.01, 0.12] ×10.19 | 0.276±0.058 (0.19/0.49) [0.09, 0.41] ×2.52 | 0.178±0.074 (0.10/0.89) [0.03, 0.17] ×10.53 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.149±0.016 (0.12/0.20) [0.01, 0.16] ×1.76 | 0.227±0.075 (0.29/0.19) [0.11, 0.29] ×0.66 | 0.348±0.055 (0.23/0.79) [0.01, 0.42] ×3.65 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.096±0.011 (0.05/0.50) [0.01, 0.13] ×9.84 | 0.278±0.045 (0.20/0.48) [0.10, 0.41] ×2.46 | 0.249±0.082 (0.15/0.90) [0.03, 0.25] ×7.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.151±0.015 (0.11/0.27) [0.01, 0.18] ×2.51 | 0.224±0.047 (0.32/0.18) [0.13, 0.28] ×0.56 | 0.402±0.053 (0.27/0.83) [0.02, 0.49] ×3.21 |

## high_60, clouds on t2, all pairs (25 pairs, 7 AOIs), hidden pixels
DW change px: urban_gain 12318, forest_loss 72909, water_change 7385
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.209±0.076 (0.13/0.73) [0.03, 0.23] ×7.04 | 0.263±0.031 (0.18/0.48) [0.13, 0.31] ×2.63 | 0.361±0.055 (0.23/0.93) [0.02, 0.38] ×4.27 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.391±0.033 (0.51/0.32) [0.04, 0.43] ×0.65 | 0.209±0.050 (0.27/0.17) [0.15, 0.24] ×0.62 | 0.662±0.041 (0.54/0.87) [0.02, 0.70] ×1.62 |
| nofill | head:cc01_p2_saropt | argmax | 0.136±0.014 (0.10/0.27) [0.02, 0.16] ×3.09 | 0.192±0.005 (0.13/0.43) [0.09, 0.27] ×3.49 | 0.108±0.017 (0.06/0.85) [0.00, 0.27] ×15.19 |
| nofill | head:cc01_p2_saropt | calibrated | 0.081±0.021 (0.25/0.05) [0.01, 0.09] ×0.27 | 0.192±0.015 (0.20/0.21) [0.08, 0.27] ×1.17 | 0.147±0.037 (0.09/0.55) [0.00, 0.38] ×6.84 |
| gaussian | head:cc01_p2_saropt | argmax | 0.079±0.014 (0.07/0.14) [0.00, 0.11] ×2.86 | 0.216±0.036 (0.14/0.48) [0.09, 0.30] ×3.48 | 0.122±0.057 (0.07/0.88) [0.01, 0.11] ×16.48 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.049±0.025 (0.31/0.03) [0.00, 0.06] ×0.19 | 0.174±0.040 (0.17/0.18) [0.08, 0.23] ×1.10 | 0.227±0.025 (0.13/0.78) [0.00, 0.27] ×6.00 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.085±0.018 (0.07/0.15) [0.01, 0.10] ×2.83 | 0.231±0.039 (0.15/0.46) [0.11, 0.31] ×3.02 | 0.188±0.066 (0.11/0.89) [0.01, 0.19] ×10.07 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.055±0.025 (0.29/0.04) [0.00, 0.07] ×0.30 | 0.186±0.047 (0.23/0.16) [0.12, 0.22] ×0.71 | 0.305±0.047 (0.19/0.82) [0.00, 0.36] ×4.50 |

## high_60, clouds on t2, all pairs (25 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 21088, forest_loss 113317, water_change 13113
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.200±0.070 (0.12/0.73) [0.03, 0.24] ×7.10 | 0.264±0.028 (0.18/0.50) [0.15, 0.31] ×2.83 | 0.388±0.054 (0.25/0.93) [0.06, 0.42] ×3.86 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.408±0.030 (0.51/0.34) [0.05, 0.45] ×0.68 | 0.219±0.053 (0.28/0.18) [0.15, 0.25] ×0.64 | 0.667±0.034 (0.55/0.86) [0.08, 0.70] ×1.58 |
| nofill | head:cc01_p2_saropt | argmax | 0.174±0.043 (0.11/0.46) [0.03, 0.22] ×4.67 | 0.217±0.002 (0.14/0.47) [0.09, 0.30] ×3.38 | 0.163±0.026 (0.09/0.88) [0.00, 0.33] ×10.05 |
| nofill | head:cc01_p2_saropt | calibrated | 0.267±0.026 (0.39/0.22) [0.05, 0.31] ×0.66 | 0.213±0.029 (0.22/0.22) [0.09, 0.28] ×1.05 | 0.252±0.050 (0.16/0.67) [0.00, 0.50] ×4.52 |
| gaussian | head:cc01_p2_saropt | argmax | 0.152±0.042 (0.10/0.38) [0.01, 0.21] ×4.43 | 0.234±0.033 (0.15/0.51) [0.11, 0.32] ×3.36 | 0.174±0.072 (0.10/0.90) [0.02, 0.17] ×10.93 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.250±0.035 (0.43/0.18) [0.02, 0.29] ×0.47 | 0.198±0.044 (0.20/0.20) [0.10, 0.25] ×0.97 | 0.321±0.034 (0.20/0.80) [0.02, 0.37] ×4.04 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.155±0.039 (0.10/0.39) [0.02, 0.20] ×4.42 | 0.245±0.032 (0.16/0.49) [0.12, 0.32] ×3.06 | 0.244±0.075 (0.14/0.90) [0.02, 0.25] ×7.29 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.256±0.025 (0.37/0.22) [0.03, 0.30] ×0.75 | 0.205±0.040 (0.25/0.17) [0.13, 0.23] ×0.70 | 0.396±0.052 (0.26/0.83) [0.03, 0.46] ×3.29 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.062 | [+0.016, +0.084] | 0.016 | 0.002 | 57% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | -0.025 | [-0.107, +0.032] | 0.527 | 0.346 | 33% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.004 | [-0.035, +0.158] | 0.939 | 0.918 | 29% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.007 | [-0.003, +0.013] | 0.510 | 0.130 | 29% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.014 | [+0.006, +0.030] | 0.001 | 0.015 | 71% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.059 | [+0.000, +0.075] | 0.027 | 0.001 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.055 | [+0.013, +0.074] | 0.006 | 0.005 | 71% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | -0.039 | [-0.136, +0.022] | 0.361 | 0.165 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | -0.055 | [-0.094, +0.090] | 0.512 | 0.148 | 29% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.034 | [+0.014, +0.074] | 0.009 | 0.002 | 67% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.020 | [-0.079, +0.078] | 0.757 | 0.904 | 60% of 5 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | -0.083 | [-0.159, +0.120] | 0.629 | 0.252 | 29% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.009 | [+0.000, +0.011] | 0.041 | 0.284 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.013 | [-0.018, +0.044] | 0.474 | 0.358 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.073 | [+0.000, +0.099] | 0.016 | 0.010 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.025 | [+0.013, +0.071] | 0.009 | 0.169 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | forest_loss | +0.007 | [-0.072, +0.054] | 0.898 | 0.991 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | water_change | -0.156 | [-0.230, +0.038] | 0.275 | 0.021 | 29% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | urban_gain | +0.107 | [+0.009, +0.126] | 0.031 | 0.002 | 57% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | forest_loss | -0.038 | [-0.095, +0.037] | 0.339 | 0.643 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | water_change | +0.170 | [-0.008, +0.205] | 0.280 | 0.009 | 29% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | urban_gain | +0.109 | [+0.004, +0.128] | 0.038 | 0.031 | 29% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | forest_loss | -0.034 | [-0.071, +0.010] | 0.189 | 0.626 | 29% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | water_change | +0.166 | [-0.011, +0.204] | 0.440 | 0.023 | 29% of 7 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | urban_gain | +0.101 | [+0.013, +0.117] | 0.004 | 0.015 | 57% of 7 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | forest_loss | +0.001 | [-0.018, +0.028] | 0.853 | 0.996 | 40% of 5 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | water_change | +0.083 | [-0.003, +0.181] | 0.450 | 0.173 | 29% of 7 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | urban_gain | +0.227 | [+0.000, +0.248] | 0.050 | 0.002 | 43% of 7 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | forest_loss | -0.041 | [-0.085, +0.040] | 0.232 | 0.550 | 40% of 5 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | water_change | +0.283 | [-0.004, +0.293] | 0.061 | 0.001 | 43% of 7 |

## high_60, clouds on t2, first_last pairs (7 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 11376, forest_loss 12107, water_change 2137
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.329±0.081 (0.21/0.82) [0.06, 0.38] ×4.24 | 0.111±0.022 (0.06/0.52) [0.00, 0.29] ×8.63 | 0.349±0.055 (0.23/0.77) [0.02, 0.45] ×3.48 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.531±0.021 (0.65/0.45) [0.08, 0.58] ×0.71 | 0.145±0.034 (0.11/0.23) [0.01, 0.28] ×2.31 | 0.650±0.075 (0.66/0.67) [0.03, 0.78] ×1.07 |
| nofill | head:cc01_p2_saropt | argmax | 0.262±0.042 (0.19/0.49) [0.06, 0.31] ×2.83 | 0.082±0.023 (0.04/0.48) [0.00, 0.26] ×11.13 | 0.075±0.022 (0.04/0.59) [0.00, 0.20] ×15.34 |
| nofill | head:cc01_p2_saropt | calibrated | 0.321±0.019 (0.49/0.25) [0.08, 0.37] ×0.58 | 0.099±0.030 (0.07/0.22) [0.00, 0.24] ×3.81 | 0.064±0.005 (0.04/0.21) [0.00, 0.19] ×5.66 |
| gaussian | head:cc01_p2_saropt | argmax | 0.230±0.044 (0.17/0.41) [0.04, 0.29] ×2.71 | 0.118±0.028 (0.07/0.59) [0.00, 0.25] ×9.05 | 0.136±0.075 (0.08/0.69) [0.01, 0.12] ×13.14 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.301±0.036 (0.53/0.22) [0.05, 0.34] ×0.43 | 0.145±0.019 (0.10/0.26) [0.01, 0.23] ×2.56 | 0.266±0.045 (0.18/0.56) [0.01, 0.36] ×3.29 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.231±0.036 (0.17/0.42) [0.04, 0.29] ×2.74 | 0.124±0.022 (0.07/0.60) [0.00, 0.26] ×8.76 | 0.182±0.054 (0.11/0.69) [0.02, 0.23] ×7.47 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.303±0.024 (0.47/0.24) [0.06, 0.35] ×0.62 | 0.154±0.021 (0.11/0.25) [0.01, 0.26] ×2.25 | 0.273±0.033 (0.18/0.55) [0.02, 0.39] ×3.11 |

## high_60, clouds on t2, consecutive pairs (19 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 10087, forest_loss 101210, water_change 11320
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.122±0.044 (0.07/0.60) [0.02, 0.15] ×10.18 | 0.321±0.053 (0.24/0.50) [0.12, 0.44] ×2.14 | 0.388±0.061 (0.25/0.93) [0.06, 0.41] ×3.90 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.252±0.026 (0.34/0.20) [0.02, 0.29] ×0.64 | 0.242±0.078 (0.40/0.18) [0.14, 0.30] ×0.44 | 0.663±0.035 (0.54/0.87) [0.09, 0.69] ×1.63 |
| nofill | head:cc01_p2_saropt | argmax | 0.119±0.028 (0.07/0.42) [0.02, 0.16] ×6.65 | 0.273±0.012 (0.19/0.47) [0.10, 0.43] ×2.45 | 0.186±0.043 (0.10/0.91) [0.00, 0.35] ×9.15 |
| nofill | head:cc01_p2_saropt | calibrated | 0.205±0.027 (0.30/0.18) [0.02, 0.25] ×0.74 | 0.252±0.052 (0.32/0.22) [0.09, 0.37] ×0.72 | 0.295±0.067 (0.19/0.74) [0.00, 0.54] ×4.22 |
| gaussian | head:cc01_p2_saropt | argmax | 0.102±0.029 (0.06/0.33) [0.01, 0.15] ×6.30 | 0.273±0.057 (0.19/0.50) [0.09, 0.42] ×2.68 | 0.180±0.068 (0.10/0.91) [0.02, 0.18] ×10.36 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.187±0.033 (0.31/0.14) [0.00, 0.23] ×0.50 | 0.212±0.059 (0.24/0.19) [0.09, 0.29] ×0.78 | 0.326±0.033 (0.21/0.82) [0.02, 0.37] ×4.09 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.105±0.030 (0.07/0.34) [0.01, 0.15] ×6.25 | 0.289±0.055 (0.21/0.48) [0.10, 0.44] ×2.37 | 0.250±0.079 (0.15/0.92) [0.03, 0.26] ×7.25 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.202±0.022 (0.28/0.18) [0.00, 0.25] ×0.87 | 0.219±0.054 (0.33/0.17) [0.12, 0.28] ×0.51 | 0.411±0.063 (0.27/0.86) [0.03, 0.46] ×3.29 |

## high_60, clouds on both, all pairs (25 pairs, 7 AOIs), hidden pixels
DW change px: urban_gain 14866, forest_loss 87157, water_change 9009
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.192±0.069 (0.11/0.73) [0.04, 0.22] ×7.57 | 0.256±0.028 (0.17/0.49) [0.13, 0.31] ×2.84 | 0.354±0.051 (0.22/0.93) [0.05, 0.38] ×4.36 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.391±0.026 (0.49/0.33) [0.04, 0.44] ×0.69 | 0.205±0.050 (0.26/0.17) [0.14, 0.23] ×0.66 | 0.655±0.037 (0.53/0.86) [0.10, 0.69] ×1.64 |
| nofill | head:cc01_p2_saropt | argmax | 0.153±0.006 (0.12/0.24) [0.08, 0.18] ×2.20 | 0.207±0.035 (0.16/0.33) [0.10, 0.29] ×2.09 | 0.113±0.033 (0.06/0.85) [0.00, 0.22] ×15.25 |
| nofill | head:cc01_p2_saropt | calibrated | 0.069±0.013 (0.20/0.04) [0.00, 0.08] ×0.22 | 0.150±0.031 (0.26/0.11) [0.07, 0.20] ×0.44 | 0.190±0.034 (0.12/0.59) [0.00, 0.43] ×5.45 |
| gaussian | head:cc01_p2_saropt | argmax | 0.076±0.017 (0.05/0.23) [0.01, 0.10] ×5.56 | 0.191±0.041 (0.12/0.47) [0.10, 0.26] ×3.83 | 0.092±0.036 (0.05/0.82) [0.01, 0.09] ×19.39 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.090±0.022 (0.08/0.11) [0.01, 0.12] ×1.38 | 0.173±0.073 (0.16/0.20) [0.10, 0.24] ×1.16 | 0.147±0.031 (0.08/0.68) [0.00, 0.17] ×8.58 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.080±0.012 (0.05/0.26) [0.02, 0.11] ×5.56 | 0.206±0.028 (0.13/0.48) [0.11, 0.30] ×3.56 | 0.164±0.070 (0.09/0.84) [0.01, 0.14] ×12.36 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.093±0.006 (0.07/0.13) [0.01, 0.12] ×1.80 | 0.175±0.051 (0.18/0.18) [0.13, 0.22] ×0.98 | 0.265±0.044 (0.16/0.74) [0.01, 0.32] ×4.79 |

## high_60, clouds on both, all pairs (25 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 21088, forest_loss 113317, water_change 13113
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.200±0.070 (0.12/0.73) [0.03, 0.24] ×7.10 | 0.264±0.028 (0.18/0.50) [0.15, 0.31] ×2.83 | 0.388±0.054 (0.25/0.93) [0.06, 0.42] ×3.86 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.408±0.030 (0.51/0.34) [0.05, 0.45] ×0.68 | 0.219±0.053 (0.28/0.18) [0.15, 0.25] ×0.64 | 0.667±0.034 (0.55/0.86) [0.08, 0.70] ×1.58 |
| nofill | head:cc01_p2_saropt | argmax | 0.190±0.027 (0.13/0.39) [0.05, 0.23] ×3.20 | 0.231±0.019 (0.17/0.38) [0.10, 0.31] ×2.25 | 0.151±0.044 (0.08/0.87) [0.00, 0.28] ×11.39 |
| nofill | head:cc01_p2_saropt | calibrated | 0.225±0.022 (0.39/0.17) [0.03, 0.26] ×0.48 | 0.187±0.020 (0.29/0.14) [0.09, 0.23] ×0.51 | 0.266±0.047 (0.17/0.67) [0.00, 0.51] ×4.21 |
| gaussian | head:cc01_p2_saropt | argmax | 0.122±0.028 (0.07/0.38) [0.01, 0.17] ×5.60 | 0.210±0.037 (0.13/0.49) [0.12, 0.28] ×3.58 | 0.125±0.046 (0.07/0.85) [0.01, 0.13] ×14.30 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.177±0.024 (0.16/0.20) [0.01, 0.22] ×1.23 | 0.194±0.069 (0.19/0.21) [0.13, 0.25] ×1.04 | 0.204±0.041 (0.12/0.73) [0.00, 0.24] ×6.35 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.124±0.018 (0.07/0.40) [0.02, 0.17] ×5.59 | 0.223±0.024 (0.15/0.49) [0.12, 0.31] ×3.38 | 0.207±0.083 (0.12/0.87) [0.02, 0.19] ×9.42 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.179±0.012 (0.15/0.24) [0.02, 0.23] ×1.66 | 0.194±0.045 (0.21/0.19) [0.14, 0.23] ×0.88 | 0.332±0.051 (0.21/0.78) [0.01, 0.39] ×3.81 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.082 | [+0.051, +0.135] | 0.005 | 0.001 | 57% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.016 | [-0.086, +0.069] | 0.823 | 0.922 | 43% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.023 | [-0.020, +0.131] | 0.696 | 0.385 | 43% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.007 | [-0.002, +0.011] | 0.187 | 0.043 | 43% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.014 | [-0.001, +0.039] | 0.102 | 0.210 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | argmax | hidden | water_change | +0.046 | [+0.001, +0.052] | 0.020 | 0.001 | 57% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | urban_gain | +0.075 | [+0.048, +0.130] | 0.003 | 0.001 | 57% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | forest_loss | +0.003 | [-0.101, +0.056] | 0.893 | 0.795 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | hidden | water_change | -0.022 | [-0.056, +0.080] | 0.758 | 0.497 | 43% of 7 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | -0.022 | [-0.035, +0.019] | 0.178 | 0.084 | 33% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | -0.032 | [-0.111, +0.009] | 0.153 | 0.123 | 0% of 6 |
| nofill vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.041 | [-0.039, +0.265] | 0.475 | 0.461 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | urban_gain | +0.002 | [-0.001, +0.011] | 0.112 | 0.637 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | forest_loss | -0.003 | [-0.041, +0.033] | 0.883 | 0.874 | 43% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | head:cc01_p2_saropt | calibrated | hidden | water_change | +0.114 | [+0.004, +0.152] | 0.001 | 0.001 | 71% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | urban_gain | -0.024 | [-0.043, +0.014] | 0.162 | 0.068 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | forest_loss | -0.029 | [-0.075, -0.006] | 0.002 | 0.050 | 0% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | hidden | water_change | -0.073 | [-0.155, +0.119] | 0.683 | 0.290 | 43% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | urban_gain | +0.057 | [-0.008, +0.081] | 0.233 | 0.012 | 29% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | forest_loss | -0.028 | [-0.084, +0.035] | 0.393 | 0.711 | 43% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | whole | water_change | +0.157 | [-0.014, +0.206] | 0.555 | 0.022 | 43% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | urban_gain | +0.062 | [-0.015, +0.087] | 0.269 | 0.042 | 14% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | forest_loss | -0.011 | [-0.035, +0.016] | 0.623 | 0.931 | 29% of 7 |
| calibrated vs argmax | gaussian | head:cc01_p2_saropt | whole | water_change | +0.086 | [-0.012, +0.108] | 0.672 | 0.047 | 14% of 7 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | urban_gain | +0.040 | [-0.077, +0.056] | 0.658 | 0.399 | 29% of 7 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | forest_loss | -0.045 | [-0.083, +0.009] | 0.148 | 0.450 | 17% of 6 |
| calibrated vs argmax | nofill | head:cc01_p2_saropt | whole | water_change | +0.116 | [-0.002, +0.236] | 0.175 | 0.045 | 43% of 7 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | urban_gain | +0.227 | [+0.000, +0.248] | 0.050 | 0.002 | 43% of 7 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | forest_loss | -0.041 | [-0.085, +0.040] | 0.232 | 0.550 | 40% of 5 |
| calibrated vs argmax | true | head:cc01_p2_saropt | whole | water_change | +0.283 | [-0.004, +0.293] | 0.061 | 0.001 | 43% of 7 |

## high_60, clouds on both, first_last pairs (7 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 11376, forest_loss 12107, water_change 2137
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.329±0.081 (0.21/0.82) [0.06, 0.38] ×4.24 | 0.111±0.022 (0.06/0.52) [0.00, 0.29] ×8.63 | 0.349±0.055 (0.23/0.77) [0.02, 0.45] ×3.48 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.531±0.021 (0.65/0.45) [0.08, 0.58] ×0.71 | 0.145±0.034 (0.11/0.23) [0.01, 0.28] ×2.31 | 0.650±0.075 (0.66/0.67) [0.03, 0.78] ×1.07 |
| nofill | head:cc01_p2_saropt | argmax | 0.281±0.013 (0.21/0.43) [0.12, 0.33] ×2.11 | 0.089±0.010 (0.05/0.35) [0.00, 0.24] ×7.05 | 0.073±0.003 (0.04/0.59) [0.00, 0.19] ×15.27 |
| nofill | head:cc01_p2_saropt | calibrated | 0.253±0.010 (0.47/0.18) [0.03, 0.29] ×0.41 | 0.110±0.030 (0.09/0.15) [0.01, 0.21] ×1.87 | 0.069±0.019 (0.04/0.21) [0.00, 0.19] ×5.66 |
| gaussian | head:cc01_p2_saropt | argmax | 0.201±0.035 (0.13/0.42) [0.04, 0.26] ×3.31 | 0.125±0.036 (0.07/0.66) [0.00, 0.24] ×9.97 | 0.081±0.028 (0.04/0.62) [0.01, 0.09] ×16.22 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.242±0.035 (0.26/0.23) [0.03, 0.29] ×0.89 | 0.160±0.007 (0.11/0.30) [0.01, 0.23] ×2.70 | 0.154±0.052 (0.09/0.48) [0.00, 0.21] ×5.78 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.211±0.026 (0.14/0.43) [0.05, 0.26] ×3.20 | 0.129±0.026 (0.07/0.66) [0.00, 0.24] ×9.55 | 0.126±0.050 (0.07/0.65) [0.01, 0.13] ×12.29 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.251±0.018 (0.25/0.26) [0.04, 0.30] ×1.07 | 0.174±0.028 (0.13/0.30) [0.01, 0.25] ×2.50 | 0.188±0.010 (0.12/0.49) [0.01, 0.31] ×4.28 |

## high_60, clouds on both, consecutive pairs (19 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 10087, forest_loss 101210, water_change 11320
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | head:cc01_p2_saropt (upper bound) | argmax | 0.122±0.044 (0.07/0.60) [0.02, 0.15] ×10.18 | 0.321±0.053 (0.24/0.50) [0.12, 0.44] ×2.14 | 0.388±0.061 (0.25/0.93) [0.06, 0.41] ×3.90 |
| true | head:cc01_p2_saropt (upper bound) | calibrated | 0.252±0.026 (0.34/0.20) [0.02, 0.29] ×0.64 | 0.242±0.078 (0.40/0.18) [0.14, 0.30] ×0.44 | 0.663±0.035 (0.54/0.87) [0.09, 0.69] ×1.63 |
| nofill | head:cc01_p2_saropt | argmax | 0.133±0.027 (0.09/0.34) [0.03, 0.16] ×4.44 | 0.281±0.027 (0.23/0.38) [0.12, 0.44] ×1.68 | 0.165±0.054 (0.09/0.90) [0.00, 0.29] ×10.93 |
| nofill | head:cc01_p2_saropt | calibrated | 0.188±0.032 (0.29/0.15) [0.01, 0.23] ×0.57 | 0.207±0.033 (0.43/0.14) [0.09, 0.28] ×0.34 | 0.299±0.050 (0.19/0.73) [0.00, 0.55] ×4.07 |
| gaussian | head:cc01_p2_saropt | argmax | 0.077±0.017 (0.04/0.33) [0.01, 0.12] ×8.14 | 0.242±0.064 (0.16/0.47) [0.09, 0.38] ×2.82 | 0.133±0.049 (0.07/0.88) [0.01, 0.13] ×13.82 |
| gaussian | head:cc01_p2_saropt | calibrated | 0.121±0.017 (0.10/0.16) [0.00, 0.16] ×1.59 | 0.204±0.087 (0.22/0.19) [0.11, 0.28] ×0.84 | 0.209±0.036 (0.12/0.75) [0.01, 0.24] ×6.35 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.078±0.010 (0.04/0.35) [0.01, 0.12] ×8.29 | 0.258±0.044 (0.18/0.47) [0.10, 0.42] ×2.64 | 0.219±0.085 (0.13/0.89) [0.02, 0.20] ×8.92 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.124±0.011 (0.09/0.20) [0.00, 0.18] ×2.31 | 0.200±0.054 (0.25/0.17) [0.13, 0.27] ×0.69 | 0.352±0.058 (0.23/0.81) [0.01, 0.41] ×3.75 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | head:cc01_p2_saropt | 0.344 | 0.199 | 0.777 |
| nofill | head:cc01_p2_saropt | 0.188 | 0.172 | 0.390 |
| gaussian | head:cc01_p2_saropt | 0.118 | 0.154 | 0.228 |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | 0.118 | 0.171 | 0.301 |
