# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: head:cc01_p2_saropt_s0, head:cc01_p2_saropt_s1, head:cc01_p2_saropt_s2; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_cc01_p2_saropt.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| head:cc01_p2_saropt_s0 | true | none | +0.001 | - | - | 0.002 | 0.208 (108.75) | 0.004 (2.01) | - |
| head:cc01_p2_saropt_s1 | true | none | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.00) | - |
| head:cc01_p2_saropt_s2 | true | none | +0.001 | - | - | 0.002 | 0.065 (34.09) | 0.004 (2.01) | - |
| head:cc01_p2_saropt_s0 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.137 (71.65) | 0.006 (3.36) | - |
| head:cc01_p2_saropt_s0 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.141 (73.87) | 0.012 (6.39) | - |
| head:cc01_p2_saropt_s1 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.00) | - |
| head:cc01_p2_saropt_s1 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.021 (11.13) | 0.004 (1.99) | - |
| head:cc01_p2_saropt_s2 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.049 (25.56) | 0.003 (1.83) | - |
| head:cc01_p2_saropt_s2 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.051 (26.69) | 0.004 (2.31) | - |
| head:cc01_p2_saropt_s0 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.177 (92.91) | 0.003 (1.63) | - |
| head:cc01_p2_saropt_s0 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.227 (118.84) | 0.030 (15.54) | - |
| head:cc01_p2_saropt_s1 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.04) | - |
| head:cc01_p2_saropt_s1 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.026 (13.63) | 0.006 (3.23) | - |
| head:cc01_p2_saropt_s2 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.049 (25.70) | 0.002 (1.31) | - |
| head:cc01_p2_saropt_s2 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.117 (61.33) | 0.026 (13.39) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.153 (80.30) | 0.029 (15.40) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.203 (106.12) | 0.084 (44.21) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.06) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.036 (18.80) | 0.014 (7.49) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.048 (25.02) | 0.003 (1.79) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.120 (62.90) | 0.043 (22.56) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.151 (79.34) | 0.008 (4.11) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.203 (106.40) | 0.066 (34.38) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.03) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.037 (19.64) | 0.016 (8.44) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.048 (25.23) | 0.003 (1.79) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.123 (64.25) | 0.041 (21.63) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.145 (76.16) | 0.007 (3.90) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.189 (98.91) | 0.074 (38.92) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.06) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.043 (22.70) | 0.021 (11.13) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.047 (24.85) | 0.003 (1.81) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.122 (64.18) | 0.049 (25.64) | - |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| head:cc01_p2_saropt_s0 | true | none | +0.001 | - | - | 0.002 | 0.210 (108.75) | 0.004 (2.01) | - |
| head:cc01_p2_saropt_s1 | true | none | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.00) | - |
| head:cc01_p2_saropt_s2 | true | none | +0.001 | - | - | 0.002 | 0.065 (33.47) | 0.004 (2.01) | - |
| head:cc01_p2_saropt_s0 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.138 (71.65) | 0.006 (3.36) | - |
| head:cc01_p2_saropt_s0 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.143 (73.87) | 0.012 (6.39) | - |
| head:cc01_p2_saropt_s1 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.00) | - |
| head:cc01_p2_saropt_s1 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.021 (11.05) | 0.004 (1.98) | - |
| head:cc01_p2_saropt_s2 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.049 (25.43) | 0.004 (1.83) | - |
| head:cc01_p2_saropt_s2 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.051 (26.55) | 0.004 (2.31) | - |
| head:cc01_p2_saropt_s0 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.179 (92.91) | 0.003 (1.63) | - |
| head:cc01_p2_saropt_s0 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.229 (118.84) | 0.030 (15.54) | - |
| head:cc01_p2_saropt_s1 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.04) | - |
| head:cc01_p2_saropt_s1 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.026 (13.63) | 0.006 (3.23) | - |
| head:cc01_p2_saropt_s2 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.048 (25.07) | 0.003 (1.31) | - |
| head:cc01_p2_saropt_s2 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.117 (60.70) | 0.026 (13.39) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.155 (80.30) | 0.030 (15.40) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.205 (105.97) | 0.085 (44.21) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.06) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.036 (18.64) | 0.014 (7.42) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.047 (24.41) | 0.003 (1.79) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.120 (62.14) | 0.043 (22.51) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.153 (79.34) | 0.008 (4.11) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.205 (106.40) | 0.066 (34.38) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.03) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.038 (19.64) | 0.016 (8.44) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.048 (24.62) | 0.003 (1.79) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.123 (63.63) | 0.042 (21.63) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.147 (76.16) | 0.008 (3.90) | - |
| head:cc01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.191 (98.88) | 0.075 (38.92) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.011 (5.59) | 0.000 (0.06) | - |
| head:cc01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.044 (22.66) | 0.021 (11.13) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.047 (24.25) | 0.003 (1.81) | - |
| head:cc01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.123 (63.56) | 0.049 (25.64) | - |

## Not scored (not held out for that model, or test)
- bengaluru_sarjapur head:cc01_p2_saropt_s0: train AOI seen by this checkpoint
- bengaluru_sarjapur head:cc01_p2_saropt_s1: train AOI seen by this checkpoint
- bengaluru_sarjapur head:cc01_p2_saropt_s2: train AOI seen by this checkpoint
- chimakurthy_quarry head:cc01_p2_saropt_s0: train AOI seen by this checkpoint
- chimakurthy_quarry head:cc01_p2_saropt_s1: train AOI seen by this checkpoint
- chimakurthy_quarry head:cc01_p2_saropt_s2: train AOI seen by this checkpoint
