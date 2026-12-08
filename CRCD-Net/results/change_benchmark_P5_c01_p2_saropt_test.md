# Change-detection benchmark on test (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c01_p2_saropt_s0, trained:c01_p2_saropt_s1, trained:c01_p2_saropt_s2
fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2
thresholds: logs/change_thresholds_c01_p2_saropt.json; AOIs: bailadila_mining_test, custom_12p9532_80p1416, custom_25p2986_55p3123, hyderabad_outskirts, krs_reservoir, kutch_flats, parbhani_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (25 pairs, 7 AOIs), hidden pixels
DW change px: urban_gain 8335, forest_loss 35280, water_change 4321
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.362±0.028 (0.28/0.53) [0.01, 0.46] ×1.92 | 0.162±0.013 (0.12/0.26) [0.11, 0.19] ×2.16 | 0.834±0.039 (0.79/0.88) [0.03, 0.89] ×1.11 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.461±0.053 (0.69/0.35) [0.02, 0.59] ×0.51 | 0.153±0.014 (0.15/0.16) [0.12, 0.21] ×1.09 | 0.887±0.021 (0.93/0.85) [0.11, 0.93] ×0.91 |
| nofill | trained:c01_p2_saropt | argmax | 0.047±0.010 (0.04/0.07) [0.00, 0.13] ×1.98 | 0.118±0.017 (0.08/0.25) [0.04, 0.19] ×3.25 | 0.163±0.019 (0.09/0.64) [0.00, 0.27] ×6.91 |
| nofill | trained:c01_p2_saropt | calibrated | 0.035±0.004 (0.04/0.04) [0.00, 0.08] ×1.13 | 0.099±0.025 (0.07/0.21) [0.04, 0.17] ×3.00 | 0.158±0.027 (0.10/0.47) [0.00, 0.24] ×4.84 |
| gaussian | trained:c01_p2_saropt | argmax | 0.031±0.006 (0.06/0.02) [0.01, 0.04] ×0.39 | 0.166±0.021 (0.11/0.31) [0.07, 0.20] ×2.78 | 0.182±0.032 (0.11/0.67) [0.00, 0.31] ×6.54 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.035±0.020 (0.08/0.02) [0.01, 0.05] ×0.25 | 0.157±0.017 (0.12/0.24) [0.05, 0.19] ×2.04 | 0.199±0.060 (0.12/0.56) [0.00, 0.36] ×5.06 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.044±0.005 (0.09/0.03) [0.00, 0.05] ×0.32 | 0.177±0.018 (0.12/0.30) [0.08, 0.21] ×2.44 | 0.209±0.025 (0.12/0.68) [0.00, 0.33] ×5.63 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.025±0.010 (0.10/0.01) [0.00, 0.03] ×0.17 | 0.178±0.019 (0.13/0.30) [0.07, 0.21] ×2.35 | 0.210±0.041 (0.13/0.61) [0.00, 0.34] ×5.05 |

## headline_25, clouds on t2, all pairs (25 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 21088, forest_loss 113317, water_change 13113
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.303±0.012 (0.22/0.49) [0.08, 0.36] ×2.27 | 0.191±0.012 (0.14/0.30) [0.12, 0.23] ×2.12 | 0.833±0.025 (0.77/0.91) [0.30, 0.88] ×1.18 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.405±0.016 (0.59/0.31) [0.15, 0.44] ×0.52 | 0.170±0.015 (0.16/0.18) [0.12, 0.26] ×1.11 | 0.893±0.019 (0.91/0.88) [0.38, 0.93] ×0.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.191±0.007 (0.14/0.31) [0.07, 0.24] ×2.26 | 0.171±0.011 (0.12/0.30) [0.09, 0.23] ×2.46 | 0.408±0.038 (0.27/0.83) [0.03, 0.56] ×3.10 |
| nofill | trained:c01_p2_saropt | calibrated | 0.255±0.012 (0.24/0.28) [0.09, 0.32] ×1.25 | 0.157±0.012 (0.12/0.24) [0.10, 0.21] ×2.01 | 0.455±0.004 (0.33/0.74) [0.04, 0.57] ×2.24 |
| gaussian | trained:c01_p2_saropt | argmax | 0.224±0.003 (0.18/0.29) [0.06, 0.27] ×1.59 | 0.191±0.015 (0.14/0.31) [0.11, 0.23] ×2.30 | 0.427±0.045 (0.29/0.84) [0.05, 0.59] ×2.98 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.282±0.014 (0.25/0.33) [0.08, 0.33] ×1.33 | 0.180±0.017 (0.15/0.24) [0.12, 0.21] ×1.65 | 0.478±0.084 (0.36/0.77) [0.03, 0.67] ×2.29 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.230±0.002 (0.19/0.29) [0.06, 0.28] ×1.54 | 0.195±0.012 (0.14/0.31) [0.12, 0.23] ×2.19 | 0.462±0.028 (0.32/0.85) [0.06, 0.61] ×2.67 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.296±0.020 (0.30/0.30) [0.08, 0.35] ×1.03 | 0.194±0.013 (0.15/0.30) [0.13, 0.23] ×2.08 | 0.487±0.050 (0.35/0.80) [0.05, 0.64] ×2.32 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.016 | [-0.007, +0.122] | 0.242 | 0.185 | 43% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.048 | [-0.108, -0.005] | 0.007 | 0.029 | 17% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | -0.017 | [-0.154, +0.083] | 0.893 | 0.652 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.013 | [-0.006, +0.018] | 0.426 | 0.178 | 43% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.011 | [+0.002, +0.018] | 0.017 | 0.033 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.028 | [+0.000, +0.032] | 0.031 | 0.001 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.003 | [-0.011, +0.115] | 0.659 | 0.734 | 57% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.058 | [-0.112, -0.011] | 0.019 | 0.001 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | -0.046 | [-0.175, +0.058] | 0.557 | 0.238 | 33% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.000 | [-0.042, +0.057] | 0.867 | 0.975 | 29% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.053 | [-0.110, +0.003] | 0.095 | 0.049 | 0% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.024 | [-0.184, +0.053] | 0.655 | 0.500 | 40% of 5 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | -0.010 | [-0.021, -0.001] | 0.046 | 0.129 | 14% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.020 | [+0.002, +0.032] | 0.034 | 0.157 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.018 | [-0.027, +0.025] | 0.458 | 0.213 | 40% of 5 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.010 | [-0.023, +0.060] | 0.305 | 0.284 | 29% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.073 | [-0.113, -0.025] | 0.006 | 0.001 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.042 | [-0.158, +0.031] | 0.335 | 0.211 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | urban_gain | +0.065 | [+0.017, +0.074] | 0.001 | 0.001 | 57% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | forest_loss | -0.002 | [-0.010, +0.022] | 0.898 | 1.000 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | water_change | +0.020 | [-0.018, +0.041] | 0.578 | 0.142 | 43% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | urban_gain | +0.058 | [+0.014, +0.069] | 0.006 | 0.001 | 71% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | forest_loss | -0.010 | [-0.029, +0.019] | 0.632 | 0.807 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | water_change | +0.042 | [-0.021, +0.094] | 0.565 | 0.113 | 50% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | urban_gain | +0.062 | [+0.004, +0.077] | 0.029 | 0.001 | 57% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | forest_loss | -0.014 | [-0.026, +0.013] | 0.629 | 0.730 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | water_change | +0.050 | [-0.034, +0.076] | 0.309 | 0.028 | 29% of 7 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | urban_gain | +0.103 | [+0.075, +0.157] | 0.001 | 0.038 | 86% of 7 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | forest_loss | -0.020 | [-0.051, +0.052] | 0.644 | 0.796 | 33% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | water_change | +0.060 | [+0.020, +0.155] | 0.030 | 0.001 | 57% of 7 |

## headline_25, clouds on t2, first_last pairs (7 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 11376, forest_loss 12107, water_change 2137
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.424±0.013 (0.33/0.60) [0.11, 0.49] ×1.82 | 0.085±0.006 (0.05/0.32) [0.00, 0.29] ×6.54 | 0.733±0.050 (0.62/0.90) [0.41, 0.81] ×1.46 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.521±0.022 (0.70/0.42) [0.17, 0.57] ×0.61 | 0.134±0.018 (0.09/0.26) [0.01, 0.34] ×2.87 | 0.826±0.044 (0.79/0.87) [0.51, 0.90] ×1.12 |
| nofill | trained:c01_p2_saropt | argmax | 0.251±0.016 (0.21/0.32) [0.06, 0.30] ×1.53 | 0.059±0.001 (0.03/0.27) [0.00, 0.25] ×8.07 | 0.276±0.019 (0.17/0.83) [0.06, 0.38] ×5.03 |
| nofill | trained:c01_p2_saropt | calibrated | 0.304±0.016 (0.31/0.30) [0.07, 0.35] ×1.01 | 0.065±0.012 (0.04/0.24) [0.00, 0.26] ×6.49 | 0.308±0.012 (0.20/0.73) [0.05, 0.41] ×3.78 |
| gaussian | trained:c01_p2_saropt | argmax | 0.277±0.010 (0.26/0.30) [0.06, 0.32] ×1.15 | 0.072±0.004 (0.04/0.28) [0.00, 0.27] ×6.88 | 0.235±0.041 (0.14/0.85) [0.03, 0.41] ×6.43 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.329±0.003 (0.31/0.35) [0.08, 0.37] ×1.10 | 0.092±0.008 (0.06/0.24) [0.00, 0.28] ×4.36 | 0.275±0.078 (0.17/0.80) [0.02, 0.51] ×5.15 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.285±0.011 (0.27/0.30) [0.06, 0.33] ×1.11 | 0.072±0.003 (0.04/0.27) [0.00, 0.28] ×6.62 | 0.272±0.031 (0.16/0.87) [0.05, 0.43] ×5.45 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.338±0.007 (0.36/0.32) [0.07, 0.38] ×0.89 | 0.085±0.005 (0.05/0.28) [0.00, 0.30] ×5.70 | 0.294±0.053 (0.18/0.83) [0.03, 0.48] ×4.82 |

## headline_25, clouds on t2, consecutive pairs (19 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 10087, forest_loss 101210, water_change 11320
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.191±0.009 (0.13/0.36) [0.04, 0.24] ×2.80 | 0.228±0.014 (0.19/0.30) [0.11, 0.32] ×1.60 | 0.846±0.024 (0.79/0.91) [0.31, 0.90] ×1.15 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.242±0.014 (0.40/0.17) [0.08, 0.31] ×0.44 | 0.180±0.024 (0.19/0.17) [0.12, 0.23] ×0.89 | 0.898±0.023 (0.92/0.88) [0.38, 0.94] ×0.95 |
| nofill | trained:c01_p2_saropt | argmax | 0.144±0.005 (0.10/0.29) [0.03, 0.19] ×3.07 | 0.215±0.017 (0.17/0.30) [0.09, 0.32] ×1.79 | 0.435±0.043 (0.30/0.83) [0.03, 0.59] ×2.84 |
| nofill | trained:c01_p2_saropt | calibrated | 0.200±0.011 (0.18/0.25) [0.05, 0.27] ×1.53 | 0.191±0.021 (0.16/0.24) [0.09, 0.28] ×1.47 | 0.484±0.012 (0.36/0.73) [0.03, 0.61] ×2.04 |
| gaussian | trained:c01_p2_saropt | argmax | 0.174±0.008 (0.13/0.27) [0.04, 0.22] ×2.10 | 0.231±0.018 (0.18/0.32) [0.09, 0.32] ×1.75 | 0.499±0.037 (0.36/0.84) [0.06, 0.63] ×2.37 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.227±0.022 (0.18/0.30) [0.07, 0.29] ×1.63 | 0.204±0.024 (0.18/0.24) [0.09, 0.27] ×1.33 | 0.557±0.072 (0.45/0.76) [0.03, 0.71] ×1.76 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.178±0.008 (0.13/0.27) [0.04, 0.23] ×2.05 | 0.238±0.014 (0.19/0.32) [0.10, 0.32] ×1.66 | 0.528±0.019 (0.39/0.84) [0.07, 0.64] ×2.19 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.244±0.030 (0.23/0.27) [0.07, 0.31] ×1.22 | 0.226±0.017 (0.18/0.30) [0.11, 0.31] ×1.65 | 0.554±0.039 (0.43/0.79) [0.05, 0.67] ×1.88 |

## headline_25, clouds on both, all pairs (25 pairs, 7 AOIs), hidden pixels
DW change px: urban_gain 10626, forest_loss 56804, water_change 4729
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.285±0.017 (0.20/0.47) [0.05, 0.38] ×2.32 | 0.174±0.014 (0.13/0.27) [0.10, 0.23] ×2.14 | 0.790±0.055 (0.72/0.88) [0.11, 0.85] ×1.22 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.411±0.046 (0.65/0.31) [0.12, 0.53] ×0.48 | 0.158±0.015 (0.15/0.17) [0.11, 0.20] ×1.10 | 0.868±0.024 (0.90/0.84) [0.21, 0.92] ×0.93 |
| nofill | trained:c01_p2_saropt | argmax | 0.101±0.008 (0.07/0.21) [0.06, 0.18] ×3.11 | 0.160±0.051 (0.12/0.25) [0.06, 0.25] ×2.11 | 0.152±0.014 (0.09/0.59) [0.00, 0.28] ×6.82 |
| nofill | trained:c01_p2_saropt | calibrated | 0.101±0.008 (0.07/0.19) [0.07, 0.18] ×2.67 | 0.127±0.054 (0.10/0.17) [0.04, 0.22] ×1.62 | 0.172±0.008 (0.11/0.43) [0.00, 0.27] ×3.97 |
| gaussian | trained:c01_p2_saropt | argmax | 0.092±0.010 (0.06/0.20) [0.02, 0.10] ×3.27 | 0.166±0.033 (0.11/0.30) [0.08, 0.21] ×2.61 | 0.141±0.021 (0.08/0.65) [0.00, 0.23] ×8.32 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.080±0.012 (0.05/0.21) [0.02, 0.11] ×4.16 | 0.155±0.019 (0.11/0.24) [0.08, 0.18] ×2.09 | 0.184±0.063 (0.11/0.53) [0.00, 0.33] ×5.24 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.101±0.009 (0.07/0.20) [0.05, 0.12] ×3.01 | 0.176±0.025 (0.12/0.31) [0.09, 0.22] ×2.48 | 0.196±0.029 (0.12/0.65) [0.00, 0.32] ×5.77 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.091±0.013 (0.06/0.20) [0.04, 0.13] ×3.38 | 0.173±0.018 (0.12/0.31) [0.09, 0.21] ×2.60 | 0.207±0.048 (0.13/0.58) [0.00, 0.34] ×4.90 |

## headline_25, clouds on both, all pairs (25 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 21088, forest_loss 113317, water_change 13113
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.303±0.012 (0.22/0.49) [0.08, 0.36] ×2.27 | 0.191±0.012 (0.14/0.30) [0.12, 0.23] ×2.12 | 0.833±0.025 (0.77/0.91) [0.30, 0.88] ×1.18 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.405±0.016 (0.59/0.31) [0.15, 0.44] ×0.52 | 0.170±0.015 (0.16/0.18) [0.12, 0.26] ×1.11 | 0.893±0.019 (0.91/0.88) [0.38, 0.93] ×0.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.197±0.001 (0.14/0.36) [0.09, 0.23] ×2.68 | 0.184±0.022 (0.14/0.29) [0.10, 0.24] ×2.11 | 0.387±0.038 (0.26/0.81) [0.02, 0.57] ×3.20 |
| nofill | trained:c01_p2_saropt | calibrated | 0.223±0.012 (0.17/0.34) [0.11, 0.25] ×2.04 | 0.161±0.025 (0.13/0.21) [0.10, 0.21] ×1.60 | 0.476±0.043 (0.36/0.71) [0.04, 0.60] ×2.04 |
| gaussian | trained:c01_p2_saropt | argmax | 0.190±0.004 (0.13/0.36) [0.05, 0.21] ×2.78 | 0.186±0.018 (0.13/0.31) [0.12, 0.22] ×2.37 | 0.351±0.034 (0.22/0.83) [0.04, 0.49] ×3.75 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.188±0.014 (0.12/0.39) [0.06, 0.20] ×3.16 | 0.173±0.014 (0.14/0.24) [0.13, 0.19] ×1.81 | 0.445±0.091 (0.32/0.75) [0.02, 0.64] ×2.48 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.199±0.003 (0.14/0.36) [0.06, 0.22] ×2.64 | 0.191±0.013 (0.14/0.32) [0.12, 0.23] ×2.29 | 0.437±0.039 (0.30/0.83) [0.05, 0.60] ×2.83 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.207±0.019 (0.14/0.37) [0.07, 0.23] ×2.57 | 0.187±0.012 (0.14/0.31) [0.14, 0.22] ×2.31 | 0.470±0.061 (0.34/0.78) [0.04, 0.64] ×2.39 |

### Contrasts (headline_25, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.009 | [-0.018, +0.143] | 0.375 | 0.335 | 43% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.007 | [-0.068, +0.043] | 0.749 | 0.687 | 33% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.011 | [-0.097, +0.108] | 0.782 | 0.732 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.009 | [+0.001, +0.043] | 0.035 | 0.006 | 71% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.009 | [-0.001, +0.017] | 0.118 | 0.005 | 50% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.053 | [+0.001, +0.095] | 0.003 | 0.001 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.000 | [-0.028, +0.102] | 0.958 | 0.964 | 29% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.016 | [-0.067, +0.033] | 0.544 | 0.303 | 29% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | -0.042 | [-0.175, +0.058] | 0.575 | 0.273 | 33% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.022 | [+0.003, +0.125] | 0.031 | 0.002 | 57% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.030 | [-0.112, +0.044] | 0.564 | 0.464 | 50% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.003 | [-0.132, +0.070] | 0.836 | 0.997 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.010 | [-0.000, +0.038] | 0.053 | 0.005 | 71% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.018 | [-0.000, +0.037] | 0.111 | 0.263 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.028 | [+0.001, +0.032] | 0.003 | 0.042 | 67% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.012 | [-0.008, +0.091] | 0.115 | 0.054 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.048 | [-0.112, +0.010] | 0.172 | 0.048 | 29% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.025 | [-0.140, +0.041] | 0.473 | 0.379 | 33% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | urban_gain | +0.008 | [-0.006, +0.038] | 0.276 | 0.083 | 43% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | forest_loss | -0.004 | [-0.012, +0.013] | 0.661 | 0.900 | 57% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | water_change | +0.029 | [-0.012, +0.046] | 0.546 | 0.071 | 43% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | urban_gain | -0.001 | [-0.013, +0.033] | 0.974 | 0.857 | 57% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | forest_loss | -0.012 | [-0.033, +0.013] | 0.629 | 0.796 | 33% of 6 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | water_change | +0.081 | [-0.015, +0.148] | 0.544 | 0.060 | 43% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | urban_gain | +0.025 | [+0.007, +0.051] | 0.013 | 0.001 | 57% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | forest_loss | -0.023 | [-0.035, +0.014] | 0.196 | 0.630 | 29% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | water_change | +0.087 | [-0.013, +0.129] | 0.132 | 0.005 | 43% of 7 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | urban_gain | +0.103 | [+0.075, +0.157] | 0.001 | 0.038 | 86% of 7 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | forest_loss | -0.020 | [-0.051, +0.052] | 0.644 | 0.796 | 33% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | water_change | +0.060 | [+0.020, +0.155] | 0.030 | 0.001 | 57% of 7 |

## headline_25, clouds on both, first_last pairs (7 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 11376, forest_loss 12107, water_change 2137
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.424±0.013 (0.33/0.60) [0.11, 0.49] ×1.82 | 0.085±0.006 (0.05/0.32) [0.00, 0.29] ×6.54 | 0.733±0.050 (0.62/0.90) [0.41, 0.81] ×1.46 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.521±0.022 (0.70/0.42) [0.17, 0.57] ×0.61 | 0.134±0.018 (0.09/0.26) [0.01, 0.34] ×2.87 | 0.826±0.044 (0.79/0.87) [0.51, 0.90] ×1.12 |
| nofill | trained:c01_p2_saropt | argmax | 0.265±0.006 (0.21/0.37) [0.14, 0.29] ×1.81 | 0.066±0.004 (0.04/0.25) [0.00, 0.23] ×6.58 | 0.322±0.053 (0.20/0.82) [0.06, 0.53] ×4.20 |
| nofill | trained:c01_p2_saropt | calibrated | 0.288±0.002 (0.24/0.36) [0.15, 0.31] ×1.50 | 0.075±0.007 (0.05/0.22) [0.00, 0.22] ×4.86 | 0.432±0.120 (0.34/0.73) [0.11, 0.62] ×2.64 |
| gaussian | trained:c01_p2_saropt | argmax | 0.262±0.006 (0.21/0.36) [0.08, 0.29] ×1.77 | 0.073±0.004 (0.04/0.30) [0.00, 0.26] ×7.20 | 0.208±0.026 (0.12/0.86) [0.03, 0.36] ×7.37 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.260±0.006 (0.19/0.40) [0.08, 0.28] ×2.07 | 0.092±0.014 (0.06/0.26) [0.00, 0.26] ×4.79 | 0.299±0.100 (0.19/0.79) [0.02, 0.63] ×4.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.272±0.006 (0.22/0.37) [0.11, 0.30] ×1.71 | 0.074±0.004 (0.04/0.30) [0.00, 0.27] ×7.00 | 0.286±0.043 (0.17/0.86) [0.04, 0.54] ×5.14 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.280±0.013 (0.22/0.38) [0.11, 0.30] ×1.71 | 0.085±0.010 (0.05/0.31) [0.00, 0.27] ×6.42 | 0.332±0.081 (0.21/0.83) [0.03, 0.65] ×4.24 |

## headline_25, clouds on both, consecutive pairs (19 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 10087, forest_loss 101210, water_change 11320
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.191±0.009 (0.13/0.36) [0.04, 0.24] ×2.80 | 0.228±0.014 (0.19/0.30) [0.11, 0.32] ×1.60 | 0.846±0.024 (0.79/0.91) [0.31, 0.90] ×1.15 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.242±0.014 (0.40/0.17) [0.08, 0.31] ×0.44 | 0.180±0.024 (0.19/0.17) [0.12, 0.23] ×0.89 | 0.898±0.023 (0.92/0.88) [0.38, 0.94] ×0.95 |
| nofill | trained:c01_p2_saropt | argmax | 0.153±0.006 (0.10/0.37) [0.05, 0.19] ×3.78 | 0.226±0.032 (0.18/0.29) [0.10, 0.33] ×1.57 | 0.388±0.041 (0.26/0.80) [0.02, 0.58] ×3.18 |
| nofill | trained:c01_p2_saropt | calibrated | 0.173±0.021 (0.12/0.33) [0.08, 0.20] ×2.78 | 0.189±0.031 (0.17/0.21) [0.10, 0.27] ×1.21 | 0.470±0.041 (0.36/0.71) [0.02, 0.60] ×2.05 |
| gaussian | trained:c01_p2_saropt | argmax | 0.141±0.008 (0.09/0.35) [0.04, 0.17] ×3.91 | 0.226±0.025 (0.18/0.31) [0.09, 0.31] ×1.79 | 0.403±0.035 (0.27/0.82) [0.03, 0.52] ×3.10 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.140±0.019 (0.09/0.38) [0.05, 0.16] ×4.37 | 0.196±0.023 (0.17/0.24) [0.09, 0.25] ×1.45 | 0.491±0.083 (0.38/0.74) [0.02, 0.63] ×2.09 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.149±0.006 (0.09/0.35) [0.05, 0.18] ×3.76 | 0.232±0.018 (0.18/0.32) [0.10, 0.32] ×1.73 | 0.481±0.031 (0.34/0.82) [0.05, 0.60] ×2.43 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.157±0.021 (0.10/0.36) [0.06, 0.18] ×3.58 | 0.220±0.019 (0.17/0.31) [0.11, 0.30] ×1.82 | 0.509±0.047 (0.38/0.77) [0.04, 0.63] ×2.07 |

## high_60, clouds on t2, all pairs (25 pairs, 7 AOIs), hidden pixels
DW change px: urban_gain 12318, forest_loss 72909, water_change 7385
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.286±0.006 (0.20/0.47) [0.07, 0.35] ×2.32 | 0.192±0.014 (0.14/0.29) [0.13, 0.21] ×2.03 | 0.826±0.016 (0.76/0.90) [0.33, 0.87] ×1.19 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.395±0.045 (0.60/0.30) [0.13, 0.47] ×0.50 | 0.171±0.021 (0.17/0.18) [0.15, 0.21] ×1.08 | 0.880±0.024 (0.89/0.87) [0.36, 0.93] ×0.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.078±0.016 (0.06/0.10) [0.02, 0.10] ×1.55 | 0.146±0.017 (0.10/0.28) [0.07, 0.22] ×2.88 | 0.159±0.089 (0.09/0.63) [0.00, 0.33] ×8.06 |
| nofill | trained:c01_p2_saropt | calibrated | 0.058±0.009 (0.07/0.05) [0.01, 0.08] ×0.85 | 0.117±0.035 (0.09/0.22) [0.05, 0.19] ×2.56 | 0.160±0.094 (0.10/0.50) [0.00, 0.32] ×5.48 |
| gaussian | trained:c01_p2_saropt | argmax | 0.040±0.005 (0.09/0.03) [0.00, 0.05] ×0.27 | 0.205±0.033 (0.15/0.32) [0.06, 0.25] ×2.20 | 0.247±0.015 (0.15/0.77) [0.02, 0.32] ×5.25 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.048±0.010 (0.12/0.03) [0.00, 0.06] ×0.25 | 0.168±0.023 (0.14/0.21) [0.05, 0.21] ×1.51 | 0.343±0.053 (0.23/0.68) [0.02, 0.46] ×3.06 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.045±0.008 (0.12/0.03) [0.00, 0.05] ×0.26 | 0.210±0.020 (0.16/0.30) [0.08, 0.24] ×1.85 | 0.326±0.022 (0.21/0.73) [0.02, 0.45] ×3.48 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.040±0.010 (0.16/0.02) [0.00, 0.05] ×0.16 | 0.194±0.015 (0.16/0.26) [0.06, 0.23] ×1.66 | 0.356±0.027 (0.24/0.70) [0.02, 0.48] ×2.92 |

## high_60, clouds on t2, all pairs (25 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 21088, forest_loss 113317, water_change 13113
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.303±0.012 (0.22/0.49) [0.08, 0.36] ×2.27 | 0.191±0.012 (0.14/0.30) [0.12, 0.23] ×2.12 | 0.833±0.025 (0.77/0.91) [0.30, 0.88] ×1.18 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.405±0.016 (0.59/0.31) [0.15, 0.44] ×0.52 | 0.170±0.015 (0.16/0.18) [0.12, 0.26] ×1.11 | 0.893±0.019 (0.91/0.88) [0.38, 0.93] ×0.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.198±0.012 (0.16/0.28) [0.04, 0.27] ×1.79 | 0.161±0.016 (0.11/0.29) [0.07, 0.23] ×2.67 | 0.268±0.101 (0.16/0.76) [0.01, 0.50] ×5.06 |
| nofill | trained:c01_p2_saropt | calibrated | 0.229±0.010 (0.24/0.23) [0.05, 0.30] ×1.04 | 0.140±0.020 (0.10/0.23) [0.07, 0.21] ×2.25 | 0.298±0.088 (0.19/0.66) [0.01, 0.51] ×3.49 |
| gaussian | trained:c01_p2_saropt | argmax | 0.234±0.005 (0.24/0.23) [0.05, 0.30] ×0.97 | 0.200±0.025 (0.15/0.32) [0.11, 0.25] ×2.21 | 0.373±0.020 (0.24/0.83) [0.05, 0.46] ×3.48 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.265±0.012 (0.28/0.25) [0.06, 0.33] ×0.89 | 0.171±0.024 (0.14/0.22) [0.11, 0.20] ×1.53 | 0.495±0.063 (0.37/0.76) [0.05, 0.61] ×2.12 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.238±0.010 (0.25/0.23) [0.05, 0.30] ×0.95 | 0.203±0.016 (0.15/0.30) [0.12, 0.24] ×1.99 | 0.467±0.020 (0.33/0.81) [0.06, 0.60] ×2.48 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.273±0.007 (0.34/0.23) [0.07, 0.33] ×0.69 | 0.191±0.015 (0.15/0.27) [0.13, 0.23] ×1.83 | 0.510±0.023 (0.38/0.78) [0.06, 0.64] ×2.06 |

### Contrasts (high_60, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.038 | [+0.014, +0.055] | 0.004 | 0.018 | 71% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.056 | [-0.119, +0.009] | 0.203 | 0.035 | 50% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | -0.107 | [-0.190, +0.052] | 0.511 | 0.059 | 43% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.005 | [+0.001, +0.008] | 0.009 | 0.007 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.006 | [-0.010, +0.025] | 0.535 | 0.349 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.079 | [-0.007, +0.136] | 0.263 | 0.039 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.033 | [+0.013, +0.051] | 0.004 | 0.028 | 71% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.062 | [-0.129, -0.011] | 0.035 | 0.008 | 33% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | -0.187 | [-0.278, +0.014] | 0.097 | 0.002 | 14% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.008 | [-0.011, +0.021] | 0.170 | 0.301 | 57% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.043 | [-0.116, +0.027] | 0.653 | 0.291 | 50% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.177 | [-0.307, +0.009] | 0.096 | 0.005 | 33% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | -0.008 | [-0.011, +0.001] | 0.136 | 0.281 | 29% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.025 | [+0.013, +0.037] | 0.003 | 0.122 | 67% of 6 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.022 | [-0.025, +0.053] | 0.394 | 0.321 | 50% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.016 | [-0.004, +0.029] | 0.089 | 0.247 | 57% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.068 | [-0.136, -0.002] | 0.023 | 0.038 | 17% of 6 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.199 | [-0.294, -0.005] | 0.042 | 0.001 | 14% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | urban_gain | +0.036 | [+0.016, +0.045] | 0.001 | 0.001 | 86% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | forest_loss | -0.013 | [-0.018, +0.011] | 0.425 | 0.775 | 50% of 6 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | water_change | +0.042 | [-0.015, +0.056] | 0.356 | 0.018 | 43% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | urban_gain | +0.031 | [+0.011, +0.040] | 0.001 | 0.002 | 86% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | forest_loss | -0.027 | [-0.049, +0.007] | 0.393 | 0.746 | 14% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | water_change | +0.113 | [-0.014, +0.157] | 0.322 | 0.015 | 43% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | urban_gain | +0.030 | [+0.007, +0.039] | 0.001 | 0.013 | 86% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | forest_loss | -0.019 | [-0.027, +0.004] | 0.330 | 0.570 | 33% of 6 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | water_change | +0.046 | [-0.021, +0.054] | 0.420 | 0.021 | 43% of 7 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | urban_gain | +0.103 | [+0.075, +0.157] | 0.001 | 0.038 | 86% of 7 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | forest_loss | -0.020 | [-0.051, +0.052] | 0.644 | 0.796 | 33% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | water_change | +0.060 | [+0.020, +0.155] | 0.030 | 0.001 | 57% of 7 |

## high_60, clouds on t2, first_last pairs (7 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 11376, forest_loss 12107, water_change 2137
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.424±0.013 (0.33/0.60) [0.11, 0.49] ×1.82 | 0.085±0.006 (0.05/0.32) [0.00, 0.29] ×6.54 | 0.733±0.050 (0.62/0.90) [0.41, 0.81] ×1.46 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.521±0.022 (0.70/0.42) [0.17, 0.57] ×0.61 | 0.134±0.018 (0.09/0.26) [0.01, 0.34] ×2.87 | 0.826±0.044 (0.79/0.87) [0.51, 0.90] ×1.12 |
| nofill | trained:c01_p2_saropt | argmax | 0.288±0.009 (0.26/0.32) [0.06, 0.36] ×1.25 | 0.051±0.008 (0.03/0.27) [0.00, 0.25] ×9.77 | 0.131±0.066 (0.07/0.59) [0.01, 0.30] ×8.71 |
| nofill | trained:c01_p2_saropt | calibrated | 0.305±0.010 (0.35/0.28) [0.07, 0.37] ×0.82 | 0.054±0.023 (0.03/0.24) [0.00, 0.26] ×8.60 | 0.134±0.070 (0.08/0.48) [0.01, 0.30] ×6.03 |
| gaussian | trained:c01_p2_saropt | argmax | 0.292±0.008 (0.33/0.26) [0.07, 0.35] ×0.80 | 0.078±0.005 (0.05/0.27) [0.00, 0.26] ×5.85 | 0.272±0.040 (0.17/0.75) [0.05, 0.43] ×4.57 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.318±0.014 (0.35/0.29) [0.09, 0.38] ×0.82 | 0.109±0.011 (0.07/0.22) [0.00, 0.26] ×3.04 | 0.340±0.051 (0.23/0.68) [0.05, 0.53] ×3.12 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.295±0.004 (0.33/0.27) [0.08, 0.35] ×0.80 | 0.082±0.006 (0.05/0.27) [0.00, 0.28] ×5.56 | 0.265±0.037 (0.17/0.68) [0.06, 0.47] ×4.19 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.320±0.008 (0.41/0.27) [0.09, 0.37] ×0.67 | 0.101±0.009 (0.06/0.26) [0.00, 0.28] ×4.27 | 0.307±0.045 (0.20/0.66) [0.05, 0.52] ×3.35 |

## high_60, clouds on t2, consecutive pairs (19 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 10087, forest_loss 101210, water_change 11320
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.191±0.009 (0.13/0.36) [0.04, 0.24] ×2.80 | 0.228±0.014 (0.19/0.30) [0.11, 0.32] ×1.60 | 0.846±0.024 (0.79/0.91) [0.31, 0.90] ×1.15 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.242±0.014 (0.40/0.17) [0.08, 0.31] ×0.44 | 0.180±0.024 (0.19/0.17) [0.12, 0.23] ×0.89 | 0.898±0.023 (0.92/0.88) [0.38, 0.94] ×0.95 |
| nofill | trained:c01_p2_saropt | argmax | 0.126±0.008 (0.09/0.21) [0.02, 0.19] ×2.38 | 0.212±0.028 (0.17/0.30) [0.08, 0.33] ×1.82 | 0.296±0.113 (0.19/0.78) [0.01, 0.54] ×4.70 |
| nofill | trained:c01_p2_saropt | calibrated | 0.153±0.013 (0.15/0.17) [0.03, 0.22] ×1.27 | 0.180±0.042 (0.16/0.23) [0.07, 0.29] ×1.49 | 0.332±0.096 (0.22/0.69) [0.01, 0.55] ×3.23 |
| gaussian | trained:c01_p2_saropt | argmax | 0.169±0.013 (0.16/0.18) [0.02, 0.23] ×1.19 | 0.236±0.029 (0.18/0.33) [0.07, 0.34] ×1.78 | 0.381±0.017 (0.25/0.84) [0.06, 0.46] ×3.42 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.198±0.015 (0.20/0.20) [0.03, 0.26] ×1.00 | 0.185±0.032 (0.16/0.22) [0.07, 0.25] ×1.35 | 0.514±0.062 (0.40/0.76) [0.05, 0.63] ×2.01 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.173±0.013 (0.16/0.19) [0.02, 0.23] ×1.15 | 0.240±0.019 (0.20/0.31) [0.09, 0.33] ×1.56 | 0.489±0.020 (0.35/0.83) [0.06, 0.62] ×2.39 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.210±0.008 (0.25/0.18) [0.04, 0.27] ×0.74 | 0.213±0.020 (0.18/0.27) [0.08, 0.30] ×1.54 | 0.533±0.024 (0.40/0.79) [0.06, 0.65] ×1.98 |

## high_60, clouds on both, all pairs (25 pairs, 7 AOIs), hidden pixels
DW change px: urban_gain 14866, forest_loss 87157, water_change 9009
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.281±0.007 (0.20/0.47) [0.09, 0.33] ×2.37 | 0.191±0.012 (0.14/0.29) [0.13, 0.22] ×2.07 | 0.825±0.021 (0.76/0.91) [0.36, 0.87] ×1.20 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.396±0.028 (0.59/0.30) [0.15, 0.44] ×0.51 | 0.172±0.018 (0.17/0.18) [0.15, 0.21] ×1.08 | 0.887±0.022 (0.90/0.88) [0.38, 0.93] ×0.98 |
| nofill | trained:c01_p2_saropt | argmax | 0.126±0.009 (0.08/0.26) [0.06, 0.15] ×3.23 | 0.180±0.056 (0.14/0.25) [0.07, 0.26] ×1.73 | 0.172±0.063 (0.10/0.58) [0.00, 0.35] ×6.08 |
| nofill | trained:c01_p2_saropt | calibrated | 0.126±0.012 (0.09/0.22) [0.06, 0.15] ×2.53 | 0.154±0.048 (0.15/0.15) [0.07, 0.21] ×0.99 | 0.226±0.059 (0.15/0.46) [0.01, 0.35] ×2.89 |
| gaussian | trained:c01_p2_saropt | argmax | 0.090±0.005 (0.06/0.19) [0.02, 0.12] ×3.10 | 0.205±0.062 (0.14/0.38) [0.10, 0.25] ×2.73 | 0.171±0.023 (0.10/0.68) [0.01, 0.21] ×7.13 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.085±0.004 (0.05/0.20) [0.02, 0.11] ×3.70 | 0.174±0.021 (0.14/0.24) [0.09, 0.20] ×1.78 | 0.261±0.074 (0.17/0.55) [0.00, 0.32] ×3.50 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.097±0.004 (0.07/0.18) [0.04, 0.12] ×2.77 | 0.214±0.027 (0.15/0.37) [0.12, 0.25] ×2.44 | 0.275±0.020 (0.17/0.65) [0.02, 0.38] ×3.73 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.095±0.007 (0.06/0.18) [0.04, 0.12] ×2.91 | 0.210±0.020 (0.15/0.35) [0.13, 0.25] ×2.33 | 0.313±0.029 (0.21/0.62) [0.01, 0.41] ×2.98 |

## high_60, clouds on both, all pairs (25 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 21088, forest_loss 113317, water_change 13113
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.303±0.012 (0.22/0.49) [0.08, 0.36] ×2.27 | 0.191±0.012 (0.14/0.30) [0.12, 0.23] ×2.12 | 0.833±0.025 (0.77/0.91) [0.30, 0.88] ×1.18 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.405±0.016 (0.59/0.31) [0.15, 0.44] ×0.52 | 0.170±0.015 (0.16/0.18) [0.12, 0.26] ×1.11 | 0.893±0.019 (0.91/0.88) [0.38, 0.93] ×0.97 |
| nofill | trained:c01_p2_saropt | argmax | 0.179±0.010 (0.12/0.35) [0.06, 0.23] ×2.90 | 0.184±0.041 (0.14/0.26) [0.08, 0.26] ×1.86 | 0.254±0.066 (0.16/0.68) [0.01, 0.47] ×4.54 |
| nofill | trained:c01_p2_saropt | calibrated | 0.194±0.016 (0.15/0.30) [0.07, 0.24] ×2.18 | 0.161±0.035 (0.15/0.17) [0.08, 0.22] ×1.16 | 0.354±0.024 (0.26/0.59) [0.01, 0.49] ×2.28 |
| gaussian | trained:c01_p2_saropt | argmax | 0.155±0.002 (0.11/0.29) [0.03, 0.21] ×2.79 | 0.202±0.051 (0.14/0.37) [0.11, 0.25] ×2.63 | 0.244±0.028 (0.15/0.76) [0.01, 0.29] ×5.26 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.150±0.002 (0.10/0.31) [0.03, 0.20] ×3.19 | 0.174±0.020 (0.14/0.24) [0.12, 0.20] ×1.76 | 0.366±0.084 (0.26/0.65) [0.01, 0.44] ×2.68 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.164±0.006 (0.11/0.29) [0.04, 0.22] ×2.56 | 0.209±0.023 (0.15/0.36) [0.13, 0.25] ×2.41 | 0.374±0.019 (0.25/0.73) [0.02, 0.49] ×2.92 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.167±0.006 (0.12/0.29) [0.04, 0.22] ×2.52 | 0.204±0.018 (0.15/0.34) [0.14, 0.25] ×2.31 | 0.421±0.030 (0.30/0.70) [0.02, 0.53] ×2.34 |

### Contrasts (high_60, clouds on both): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.035 | [+0.016, +0.073] | 0.005 | 0.002 | 57% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.021 | [-0.072, +0.018] | 0.415 | 0.177 | 43% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | -0.004 | [-0.078, +0.158] | 0.909 | 0.975 | 43% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.006 | [+0.001, +0.028] | 0.005 | 0.110 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | +0.010 | [-0.001, +0.025] | 0.110 | 0.089 | 43% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | +0.106 | [+0.002, +0.170] | 0.022 | 0.001 | 57% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.028 | [+0.008, +0.051] | 0.018 | 0.005 | 57% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.031 | [-0.084, +0.017] | 0.250 | 0.080 | 29% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | hidden | water_change | -0.111 | [-0.191, +0.042] | 0.307 | 0.028 | 29% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.040 | [+0.017, +0.079] | 0.006 | 0.002 | 57% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.021 | [-0.084, +0.036] | 0.611 | 0.487 | 43% of 7 |
| nofill vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.009 | [-0.099, +0.084] | 0.997 | 0.777 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.009 | [+0.001, +0.032] | 0.018 | 0.023 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | forest_loss | +0.035 | [+0.007, +0.070] | 0.003 | 0.294 | 57% of 7 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | calibrated | hidden | water_change | +0.066 | [+0.002, +0.096] | 0.036 | 0.007 | 57% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | urban_gain | +0.031 | [+0.007, +0.058] | 0.019 | 0.002 | 43% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | forest_loss | -0.056 | [-0.094, -0.031] | 0.003 | 0.006 | 14% of 7 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | hidden | water_change | -0.075 | [-0.155, +0.025] | 0.233 | 0.062 | 29% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | urban_gain | +0.002 | [-0.002, +0.012] | 0.217 | 0.504 | 71% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | forest_loss | -0.004 | [-0.008, +0.014] | 0.670 | 0.966 | 57% of 7 |
| calibrated vs argmax | fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | whole | water_change | +0.045 | [-0.007, +0.058] | 0.245 | 0.010 | 29% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | urban_gain | -0.005 | [-0.013, +0.008] | 0.663 | 0.156 | 71% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | forest_loss | -0.026 | [-0.060, +0.012] | 0.622 | 0.776 | 43% of 7 |
| calibrated vs argmax | gaussian | trained:c01_p2_saropt | whole | water_change | +0.109 | [-0.006, +0.151] | 0.203 | 0.010 | 29% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | urban_gain | +0.013 | [+0.004, +0.021] | 0.002 | 0.031 | 86% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | forest_loss | -0.023 | [-0.045, +0.011] | 0.354 | 0.616 | 43% of 7 |
| calibrated vs argmax | nofill | trained:c01_p2_saropt | whole | water_change | +0.110 | [-0.005, +0.132] | 0.065 | 0.001 | 29% of 7 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | urban_gain | +0.103 | [+0.075, +0.157] | 0.001 | 0.038 | 86% of 7 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | forest_loss | -0.020 | [-0.051, +0.052] | 0.644 | 0.796 | 33% of 6 |
| calibrated vs argmax | true | trained:c01_p2_saropt | whole | water_change | +0.060 | [+0.020, +0.155] | 0.030 | 0.001 | 57% of 7 |

## high_60, clouds on both, first_last pairs (7 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 11376, forest_loss 12107, water_change 2137
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.424±0.013 (0.33/0.60) [0.11, 0.49] ×1.82 | 0.085±0.006 (0.05/0.32) [0.00, 0.29] ×6.54 | 0.733±0.050 (0.62/0.90) [0.41, 0.81] ×1.46 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.521±0.022 (0.70/0.42) [0.17, 0.57] ×0.61 | 0.134±0.018 (0.09/0.26) [0.01, 0.34] ×2.87 | 0.826±0.044 (0.79/0.87) [0.51, 0.90] ×1.12 |
| nofill | trained:c01_p2_saropt | argmax | 0.292±0.003 (0.23/0.41) [0.15, 0.34] ×1.80 | 0.077±0.005 (0.05/0.26) [0.00, 0.23] ×5.78 | 0.123±0.054 (0.07/0.55) [0.00, 0.28] ×8.31 |
| nofill | trained:c01_p2_saropt | calibrated | 0.305±0.003 (0.27/0.36) [0.16, 0.35] ×1.38 | 0.092±0.023 (0.06/0.22) [0.00, 0.23] ×3.70 | 0.166±0.080 (0.10/0.43) [0.00, 0.32] ×4.00 |
| gaussian | trained:c01_p2_saropt | argmax | 0.243±0.003 (0.19/0.33) [0.06, 0.29] ×1.68 | 0.084±0.012 (0.05/0.36) [0.00, 0.28] ×7.67 | 0.172±0.028 (0.10/0.65) [0.00, 0.24] ×6.71 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.238±0.004 (0.18/0.35) [0.06, 0.29] ×1.94 | 0.108±0.018 (0.07/0.25) [0.00, 0.25] ×3.70 | 0.247±0.052 (0.16/0.60) [0.00, 0.34] ×4.01 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.258±0.007 (0.21/0.33) [0.10, 0.31] ×1.54 | 0.089±0.009 (0.05/0.36) [0.00, 0.31] ×7.03 | 0.190±0.019 (0.11/0.60) [0.00, 0.32] ×5.36 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.264±0.007 (0.22/0.33) [0.12, 0.31] ×1.52 | 0.104±0.014 (0.06/0.34) [0.00, 0.30] ×5.65 | 0.239±0.029 (0.15/0.58) [0.00, 0.38] ×3.95 |

## high_60, clouds on both, consecutive pairs (19 pairs, 7 AOIs), whole pixels
DW change px: urban_gain 10087, forest_loss 101210, water_change 11320
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.191±0.009 (0.13/0.36) [0.04, 0.24] ×2.80 | 0.228±0.014 (0.19/0.30) [0.11, 0.32] ×1.60 | 0.846±0.024 (0.79/0.91) [0.31, 0.90] ×1.15 |
| true | trained:c01_p2_saropt (upper bound) | calibrated | 0.242±0.014 (0.40/0.17) [0.08, 0.31] ×0.44 | 0.180±0.024 (0.19/0.17) [0.12, 0.23] ×0.89 | 0.898±0.023 (0.92/0.88) [0.38, 0.94] ×0.95 |
| nofill | trained:c01_p2_saropt | argmax | 0.114±0.007 (0.07/0.30) [0.03, 0.15] ×4.22 | 0.220±0.055 (0.19/0.26) [0.08, 0.34] ×1.39 | 0.281±0.068 (0.18/0.71) [0.01, 0.51] ×4.19 |
| nofill | trained:c01_p2_saropt | calibrated | 0.125±0.018 (0.08/0.26) [0.03, 0.16] ×3.19 | 0.181±0.039 (0.20/0.17) [0.08, 0.26] ×0.86 | 0.390±0.006 (0.29/0.61) [0.01, 0.52] ×2.14 |
| gaussian | trained:c01_p2_saropt | argmax | 0.099±0.003 (0.06/0.25) [0.01, 0.14] ×4.08 | 0.241±0.061 (0.18/0.37) [0.08, 0.36] ×2.03 | 0.254±0.026 (0.15/0.78) [0.01, 0.30] ×5.14 |
| gaussian | trained:c01_p2_saropt | calibrated | 0.096±0.002 (0.06/0.27) [0.02, 0.14] ×4.62 | 0.189±0.029 (0.16/0.24) [0.09, 0.24] ×1.53 | 0.386±0.086 (0.28/0.66) [0.01, 0.46] ×2.54 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.108±0.007 (0.07/0.26) [0.02, 0.16] ×3.79 | 0.249±0.027 (0.19/0.36) [0.10, 0.36] ×1.86 | 0.404±0.020 (0.28/0.76) [0.03, 0.52] ×2.76 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.109±0.004 (0.07/0.26) [0.02, 0.16] ×3.72 | 0.231±0.025 (0.18/0.34) [0.12, 0.34] ×1.91 | 0.450±0.030 (0.33/0.72) [0.02, 0.55] ×2.22 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c01_p2_saropt | 0.398 | 0.128 | 0.946 |
| nofill | trained:c01_p2_saropt | 0.123 | 0.098 | 0.511 |
| gaussian | trained:c01_p2_saropt | 0.086 | 0.110 | 0.381 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | 0.094 | 0.120 | 0.419 |
