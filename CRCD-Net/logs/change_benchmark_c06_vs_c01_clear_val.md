# Change-detection benchmark on val (F1 vs Dynamic World change: weak labels, not ground truth)
models: trained:c01_p2_saropt_s0, trained:c01_p2_saropt_s1, trained:c01_p2_saropt_s2, trained:c06_p2_balanced_s0, trained:c06_p2_balanced_s1, trained:c06_p2_balanced_s2
fills: gaussian
thresholds: none (argmax only); AOIs: custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural
Cell = F1 ± sd over seed members (precision/recall) [AOI-cluster 95% CI of pooled F1] ×area ratio (predicted / DW change area; < 1 = under-detection). argmax for heads = p >= 0.5.

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), hidden pixels
DW change px: urban_gain 7309, forest_loss 11979, water_change 6232
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.129±0.022 (0.09/0.27) [0.02, 0.33] ×3.14 | 0.203±0.021 (0.14/0.36) [0.04, 0.30] ×2.58 | 0.520±0.101 (0.40/0.76) [0.40, 0.52] ×1.98 |
| true | trained:c06_p2_balanced (upper bound) | argmax | 0.193±0.029 (0.14/0.32) [0.08, 0.40] ×2.40 | 0.230±0.009 (0.16/0.39) [0.05, 0.34] ×2.35 | 0.658±0.022 (0.54/0.84) [0.38, 0.70] ×1.54 |
| nofill | trained:c01_p2_saropt | argmax | 0.043±0.015 (0.03/0.10) [0.01, 0.11] ×3.61 | 0.133±0.018 (0.08/0.44) [0.02, 0.25] ×5.77 | 0.060±0.014 (0.03/0.43) [0.03, 0.30] ×13.15 |
| nofill | trained:c06_p2_balanced | argmax | 0.049±0.010 (0.03/0.11) [0.01, 0.16] ×3.52 | 0.152±0.016 (0.10/0.39) [0.02, 0.28] ×4.25 | 0.077±0.006 (0.04/0.58) [0.03, 0.34] ×14.06 |
| gaussian | trained:c01_p2_saropt | argmax | 0.006±0.002 (0.00/0.01) [0.00, 0.04] ×3.32 | 0.152±0.014 (0.10/0.32) [0.02, 0.23] ×3.16 | 0.074±0.013 (0.04/0.43) [0.04, 0.12] ×10.59 |
| gaussian | trained:c06_p2_balanced | argmax | 0.009±0.003 (0.02/0.01) [0.00, 0.03] ×0.52 | 0.169±0.009 (0.11/0.42) [0.03, 0.26] ×4.03 | 0.071±0.005 (0.04/0.41) [0.02, 0.11] ×10.66 |

## headline_25, clouds on t2, all pairs (24 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 34300, forest_loss 43203, water_change 14850
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.111±0.017 (0.08/0.18) [0.02, 0.31] ×2.20 | 0.180±0.015 (0.13/0.30) [0.06, 0.24] ×2.32 | 0.406±0.096 (0.28/0.74) [0.36, 0.49] ×2.75 |
| true | trained:c06_p2_balanced (upper bound) | argmax | 0.183±0.022 (0.15/0.23) [0.09, 0.36] ×1.53 | 0.204±0.006 (0.15/0.32) [0.07, 0.28] ×2.09 | 0.533±0.011 (0.40/0.81) [0.30, 0.59] ×2.05 |
| nofill | trained:c01_p2_saropt | argmax | 0.084±0.008 (0.06/0.14) [0.02, 0.24] ×2.33 | 0.152±0.004 (0.10/0.32) [0.04, 0.23] ×3.21 | 0.142±0.018 (0.08/0.60) [0.12, 0.43] ×7.45 |
| nofill | trained:c06_p2_balanced | argmax | 0.134±0.020 (0.11/0.18) [0.06, 0.29] ×1.79 | 0.176±0.014 (0.12/0.32) [0.05, 0.26] ×2.63 | 0.170±0.012 (0.10/0.70) [0.12, 0.36] ×7.32 |
| gaussian | trained:c01_p2_saropt | argmax | 0.075±0.006 (0.05/0.12) [0.01, 0.27] ×2.21 | 0.163±0.013 (0.11/0.28) [0.06, 0.22] ×2.46 | 0.164±0.025 (0.10/0.60) [0.14, 0.33] ×6.38 |
| gaussian | trained:c06_p2_balanced | argmax | 0.153±0.019 (0.15/0.16) [0.08, 0.30] ×1.11 | 0.184±0.007 (0.13/0.33) [0.06, 0.25] ×2.57 | 0.184±0.011 (0.11/0.63) [0.12, 0.25] ×5.91 |

### Contrasts (headline_25, clouds on t2): F1(A) - F1(B); pipeline contrasts on hidden pixels, calibrated-vs-argmax on the whole region (both regions are in the JSON); p unadjusted
| contrast | region | type | diff | AOI 95% CI | p AOI | p pair | AOIs A>B |
|---|---|---|---|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | urban_gain | +0.036 | [+0.007, +0.076] | 0.025 | 0.001 | 100% of 5 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | forest_loss | -0.021 | [-0.075, +0.045] | 0.522 | 0.432 | 33% of 6 |
| nofill vs gaussian | trained:c01_p2_saropt | argmax | hidden | water_change | -0.014 | [-0.020, +0.184] | 0.557 | 0.177 | 50% of 4 |
| nofill vs gaussian | trained:c06_p2_balanced | argmax | hidden | urban_gain | +0.039 | [+0.004, +0.145] | 0.006 | 0.003 | 80% of 5 |
| nofill vs gaussian | trained:c06_p2_balanced | argmax | hidden | forest_loss | -0.020 | [-0.074, +0.055] | 0.684 | 0.549 | 60% of 5 |
| nofill vs gaussian | trained:c06_p2_balanced | argmax | hidden | water_change | +0.006 | [+0.000, +0.230] | 0.029 | 0.813 | 60% of 5 |

## headline_25, clouds on t2, first_last pairs (6 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 6123, forest_loss 15787, water_change 8339
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.228±0.060 (0.14/0.59) [0.05, 0.43] ×4.35 | 0.266±0.022 (0.21/0.38) [0.09, 0.33] ×1.87 | 0.658±0.040 (0.55/0.83) [0.18, 0.73] ×1.51 |
| true | trained:c06_p2_balanced (upper bound) | argmax | 0.340±0.023 (0.23/0.63) [0.13, 0.51] ×2.75 | 0.301±0.018 (0.24/0.41) [0.08, 0.39] ×1.72 | 0.715±0.022 (0.61/0.87) [0.14, 0.77] ×1.45 |
| nofill | trained:c01_p2_saropt | argmax | 0.176±0.031 (0.11/0.46) [0.05, 0.34] ×4.33 | 0.214±0.004 (0.15/0.41) [0.05, 0.32] ×2.84 | 0.190±0.016 (0.11/0.61) [0.05, 0.66] ×5.43 |
| nofill | trained:c06_p2_balanced | argmax | 0.255±0.033 (0.17/0.50) [0.08, 0.42] ×3.03 | 0.253±0.025 (0.18/0.41) [0.05, 0.37] ×2.27 | 0.220±0.013 (0.13/0.72) [0.05, 0.60] ×5.58 |
| gaussian | trained:c01_p2_saropt | argmax | 0.150±0.023 (0.09/0.39) [0.03, 0.36] ×4.30 | 0.244±0.017 (0.19/0.35) [0.07, 0.31] ×1.86 | 0.231±0.022 (0.14/0.60) [0.06, 0.69] ×4.15 |
| gaussian | trained:c06_p2_balanced | argmax | 0.288±0.029 (0.23/0.41) [0.12, 0.40] ×1.87 | 0.283±0.017 (0.21/0.42) [0.06, 0.37] ×1.95 | 0.246±0.013 (0.16/0.59) [0.05, 0.62] ×3.79 |

## headline_25, clouds on t2, consecutive pairs (18 pairs, 6 AOIs), whole pixels
DW change px: urban_gain 28177, forest_loss 27416, water_change 6511
| pipeline | mode | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| true | trained:c01_p2_saropt (upper bound) | argmax | 0.063±0.007 (0.05/0.09) [0.01, 0.22] ×1.74 | 0.140±0.013 (0.10/0.25) [0.04, 0.19] ×2.58 | 0.254±0.094 (0.16/0.63) [0.17, 0.48] ×4.33 |
| true | trained:c06_p2_balanced (upper bound) | argmax | 0.127±0.022 (0.12/0.14) [0.08, 0.25] ×1.26 | 0.158±0.008 (0.11/0.26) [0.06, 0.22] ×2.31 | 0.385±0.024 (0.26/0.73) [0.20, 0.56] ×2.82 |
| nofill | trained:c01_p2_saropt | argmax | 0.048±0.004 (0.04/0.07) [0.01, 0.17] ×1.90 | 0.121±0.006 (0.08/0.27) [0.03, 0.18] ×3.42 | 0.107±0.020 (0.06/0.58) [0.07, 0.28] ×10.05 |
| nofill | trained:c06_p2_balanced | argmax | 0.092±0.018 (0.08/0.11) [0.05, 0.20] ×1.52 | 0.138±0.010 (0.09/0.26) [0.04, 0.20] ×2.84 | 0.130±0.012 (0.07/0.68) [0.10, 0.22] ×9.56 |
| gaussian | trained:c01_p2_saropt | argmax | 0.044±0.002 (0.03/0.06) [0.01, 0.20] ×1.76 | 0.128±0.012 (0.09/0.24) [0.04, 0.18] ×2.80 | 0.122±0.030 (0.07/0.61) [0.09, 0.20] ×9.25 |
| gaussian | trained:c06_p2_balanced | argmax | 0.110±0.019 (0.12/0.11) [0.07, 0.23] ×0.95 | 0.141±0.010 (0.09/0.28) [0.05, 0.19] ×2.93 | 0.145±0.016 (0.08/0.69) [0.11, 0.15] ×8.63 |

## Average precision of the change score (whole region, pooled over levels/scenarios; threshold-free)
| pipeline | urban_gain | forest_loss | water_change |
|---|---|---|---|
| true | trained:c01_p2_saropt | 0.053 | 0.119 | 0.506 |
| true | trained:c06_p2_balanced | 0.127 | 0.162 | 0.726 |
| nofill | trained:c01_p2_saropt | 0.033 | 0.072 | 0.180 |
| nofill | trained:c06_p2_balanced | 0.074 | 0.094 | 0.188 |
| gaussian | trained:c01_p2_saropt | 0.032 | 0.091 | 0.150 |
| gaussian | trained:c06_p2_balanced | 0.091 | 0.120 | 0.171 |
