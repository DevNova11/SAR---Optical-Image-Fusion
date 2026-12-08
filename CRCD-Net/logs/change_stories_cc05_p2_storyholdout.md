# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: head:cc05_p2_storyholdout_s0, head:cc05_p2_storyholdout_s1, head:cc05_p2_storyholdout_s2; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_cc05_p2_storyholdout.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## bengaluru_sarjapur: Urban + (train AOI), 2019-02-01 -> 2024-02-01, change type urban_gain
- DW coverage per date (labelled / no data, share of valid px): 2019-02-01 74% / 0%, 2020-10-02 78% / 0%, 2022-06-02 74% / 0%, 2024-02-01 81% / 0%
- 15% of pixels are DW-labelled at 2024-02-01 but not at 2019-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 85%, Forest 11%, Agriculture 3%

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| head:cc05_p2_storyholdout_s0 | true | none | +0.025 | - | - | 0.027 | 0.054 (2.00) | 0.017 (0.61) | - |
| head:cc05_p2_storyholdout_s1 | true | none | +0.025 | - | - | 0.027 | 0.113 (4.20) | 0.015 (0.54) | - |
| head:cc05_p2_storyholdout_s2 | true | none | +0.025 | - | - | 0.027 | 0.098 (3.64) | 0.022 (0.81) | - |
| head:cc05_p2_storyholdout_s0 | nofill | headline_25/t2 | +0.025 | - | - | 0.027 | 0.041 (1.51) | 0.015 (0.55) | - |
| head:cc05_p2_storyholdout_s0 | nofill | headline_25/both | +0.025 | - | - | 0.027 | 0.074 (2.72) | 0.030 (1.12) | - |
| head:cc05_p2_storyholdout_s1 | nofill | headline_25/t2 | +0.025 | - | - | 0.027 | 0.093 (3.44) | 0.009 (0.34) | - |
| head:cc05_p2_storyholdout_s1 | nofill | headline_25/both | +0.025 | - | - | 0.027 | 0.134 (4.96) | 0.012 (0.43) | - |
| head:cc05_p2_storyholdout_s2 | nofill | headline_25/t2 | +0.025 | - | - | 0.027 | 0.086 (3.18) | 0.024 (0.89) | - |
| head:cc05_p2_storyholdout_s2 | nofill | headline_25/both | +0.025 | - | - | 0.027 | 0.118 (4.38) | 0.020 (0.73) | - |
| head:cc05_p2_storyholdout_s0 | gaussian | headline_25/t2 | +0.025 | - | - | 0.027 | 0.067 (2.49) | 0.024 (0.88) | - |
| head:cc05_p2_storyholdout_s0 | gaussian | headline_25/both | +0.025 | - | - | 0.027 | 0.153 (5.67) | 0.088 (3.26) | - |
| head:cc05_p2_storyholdout_s1 | gaussian | headline_25/t2 | +0.025 | - | - | 0.027 | 0.080 (2.97) | 0.009 (0.34) | - |
| head:cc05_p2_storyholdout_s1 | gaussian | headline_25/both | +0.025 | - | - | 0.027 | 0.190 (7.02) | 0.059 (2.19) | - |
| head:cc05_p2_storyholdout_s2 | gaussian | headline_25/t2 | +0.025 | - | - | 0.027 | 0.065 (2.41) | 0.018 (0.68) | - |
| head:cc05_p2_storyholdout_s2 | gaussian | headline_25/both | +0.025 | - | - | 0.027 | 0.144 (5.34) | 0.050 (1.86) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.064 (2.38) | 0.021 (0.79) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.152 (5.62) | 0.106 (3.91) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.078 (2.89) | 0.015 (0.57) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.194 (7.19) | 0.097 (3.60) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.064 (2.37) | 0.018 (0.68) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.164 (6.05) | 0.066 (2.43) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.068 (2.51) | 0.022 (0.83) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.150 (5.54) | 0.102 (3.76) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.081 (2.98) | 0.011 (0.40) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.196 (7.23) | 0.083 (3.08) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.064 (2.38) | 0.019 (0.69) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.158 (5.83) | 0.058 (2.13) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.073 (2.69) | 0.020 (0.74) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.157 (5.80) | 0.101 (3.72) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.082 (3.04) | 0.011 (0.41) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.198 (7.34) | 0.088 (3.26) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | +0.025 | - | - | 0.027 | 0.065 (2.41) | 0.020 (0.73) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | +0.025 | - | - | 0.027 | 0.163 (6.05) | 0.067 (2.47) | - |

## chimakurthy_quarry: Forest - (train AOI), 2018-02-03 -> 2023-01-28, change type forest_loss
- DW coverage per date (labelled / no data, share of valid px): 2018-02-03 67% / 0%, 2019-10-03 63% / 0%, 2021-05-31 48% / 28%, 2023-01-28 71% / 0%
- 20% of pixels are DW-labelled at 2023-01-28 but not at 2018-02-03: story_check counts them in the t2 fraction only. DW at t2 there: Agriculture 57%, Forest 31%, Urban 8%

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| head:cc05_p2_storyholdout_s0 | true | none | -0.150 | - | - | 0.234 | 0.282 (1.20) | 0.102 (0.44) | - |
| head:cc05_p2_storyholdout_s1 | true | none | -0.150 | - | - | 0.234 | 0.585 (2.50) | 0.099 (0.42) | - |
| head:cc05_p2_storyholdout_s2 | true | none | -0.150 | - | - | 0.234 | 0.356 (1.52) | 0.038 (0.16) | - |
| head:cc05_p2_storyholdout_s0 | nofill | headline_25/t2 | -0.150 | - | - | 0.234 | 0.292 (1.25) | 0.103 (0.44) | - |
| head:cc05_p2_storyholdout_s0 | nofill | headline_25/both | -0.150 | - | - | 0.234 | 0.256 (1.10) | 0.082 (0.35) | - |
| head:cc05_p2_storyholdout_s1 | nofill | headline_25/t2 | -0.150 | - | - | 0.234 | 0.618 (2.64) | 0.171 (0.73) | - |
| head:cc05_p2_storyholdout_s1 | nofill | headline_25/both | -0.150 | - | - | 0.234 | 0.547 (2.34) | 0.133 (0.57) | - |
| head:cc05_p2_storyholdout_s2 | nofill | headline_25/t2 | -0.150 | - | - | 0.234 | 0.321 (1.37) | 0.028 (0.12) | - |
| head:cc05_p2_storyholdout_s2 | nofill | headline_25/both | -0.150 | - | - | 0.234 | 0.301 (1.28) | 0.024 (0.10) | - |
| head:cc05_p2_storyholdout_s0 | gaussian | headline_25/t2 | -0.150 | - | - | 0.234 | 0.296 (1.27) | 0.098 (0.42) | - |
| head:cc05_p2_storyholdout_s0 | gaussian | headline_25/both | -0.150 | - | - | 0.234 | 0.309 (1.32) | 0.100 (0.43) | - |
| head:cc05_p2_storyholdout_s1 | gaussian | headline_25/t2 | -0.150 | - | - | 0.234 | 0.599 (2.56) | 0.068 (0.29) | - |
| head:cc05_p2_storyholdout_s1 | gaussian | headline_25/both | -0.150 | - | - | 0.234 | 0.595 (2.54) | 0.062 (0.26) | - |
| head:cc05_p2_storyholdout_s2 | gaussian | headline_25/t2 | -0.150 | - | - | 0.234 | 0.351 (1.50) | 0.034 (0.15) | - |
| head:cc05_p2_storyholdout_s2 | gaussian | headline_25/both | -0.150 | - | - | 0.234 | 0.290 (1.24) | 0.024 (0.10) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.268 (1.14) | 0.094 (0.40) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.278 (1.19) | 0.095 (0.40) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.540 (2.31) | 0.090 (0.38) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.526 (2.25) | 0.086 (0.37) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.325 (1.39) | 0.035 (0.15) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.246 (1.05) | 0.021 (0.09) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.279 (1.19) | 0.102 (0.44) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.288 (1.23) | 0.102 (0.43) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.546 (2.33) | 0.083 (0.35) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.535 (2.29) | 0.077 (0.33) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.337 (1.44) | 0.031 (0.13) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.252 (1.08) | 0.018 (0.08) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.277 (1.18) | 0.105 (0.45) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.287 (1.23) | 0.105 (0.45) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.545 (2.33) | 0.091 (0.39) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.543 (2.32) | 0.082 (0.35) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | -0.150 | - | - | 0.234 | 0.331 (1.42) | 0.036 (0.15) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | -0.150 | - | - | 0.234 | 0.249 (1.06) | 0.021 (0.09) | - |

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| head:cc05_p2_storyholdout_s0 | true | none | +0.001 | - | - | 0.002 | 0.004 (2.35) | 0.001 (0.64) | - |
| head:cc05_p2_storyholdout_s1 | true | none | +0.001 | - | - | 0.002 | 0.359 (188.13) | 0.158 (82.85) | - |
| head:cc05_p2_storyholdout_s2 | true | none | +0.001 | - | - | 0.002 | 0.008 (4.26) | 0.003 (1.31) | - |
| head:cc05_p2_storyholdout_s0 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.004 (2.26) | 0.002 (0.86) | - |
| head:cc05_p2_storyholdout_s0 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.016 (8.38) | 0.008 (3.99) | - |
| head:cc05_p2_storyholdout_s1 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.225 (117.64) | 0.107 (56.24) | - |
| head:cc05_p2_storyholdout_s1 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.180 (94.20) | 0.066 (34.69) | - |
| head:cc05_p2_storyholdout_s2 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.006 (2.94) | 0.001 (0.78) | - |
| head:cc05_p2_storyholdout_s2 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.082 (42.74) | 0.047 (24.45) | - |
| head:cc05_p2_storyholdout_s0 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.004 (2.21) | 0.002 (1.18) | - |
| head:cc05_p2_storyholdout_s0 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.016 (8.57) | 0.007 (3.44) | - |
| head:cc05_p2_storyholdout_s1 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.279 (145.94) | 0.135 (70.60) | - |
| head:cc05_p2_storyholdout_s1 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.276 (144.71) | 0.115 (60.18) | - |
| head:cc05_p2_storyholdout_s2 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.008 (4.23) | 0.003 (1.49) | - |
| head:cc05_p2_storyholdout_s2 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.069 (36.05) | 0.035 (18.13) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.005 (2.48) | 0.002 (1.23) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.054 (28.43) | 0.028 (14.67) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.275 (143.95) | 0.160 (83.94) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.271 (142.11) | 0.151 (79.07) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.006 (3.15) | 0.002 (0.91) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.086 (45.27) | 0.051 (26.66) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.005 (2.64) | 0.002 (1.22) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.032 (16.95) | 0.019 (10.11) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.275 (143.92) | 0.120 (62.70) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.265 (138.86) | 0.113 (59.31) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.006 (3.11) | 0.002 (0.86) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.079 (41.50) | 0.043 (22.40) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.005 (2.56) | 0.002 (1.08) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.038 (20.10) | 0.019 (10.06) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.274 (143.34) | 0.123 (64.35) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.262 (137.02) | 0.126 (66.01) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.006 (3.11) | 0.002 (0.94) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.089 (46.45) | 0.063 (32.91) | - |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| head:cc05_p2_storyholdout_s0 | true | none | +0.001 | - | - | 0.002 | 0.005 (2.35) | 0.001 (0.64) | - |
| head:cc05_p2_storyholdout_s1 | true | none | +0.001 | - | - | 0.002 | 0.363 (188.09) | 0.160 (82.85) | - |
| head:cc05_p2_storyholdout_s2 | true | none | +0.001 | - | - | 0.002 | 0.008 (4.26) | 0.003 (1.31) | - |
| head:cc05_p2_storyholdout_s0 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.004 (2.26) | 0.002 (0.86) | - |
| head:cc05_p2_storyholdout_s0 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.016 (8.11) | 0.007 (3.79) | - |
| head:cc05_p2_storyholdout_s1 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.227 (117.60) | 0.109 (56.24) | - |
| head:cc05_p2_storyholdout_s1 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.182 (94.18) | 0.067 (34.69) | - |
| head:cc05_p2_storyholdout_s2 | nofill | headline_25/t2 | +0.001 | - | - | 0.002 | 0.006 (2.94) | 0.002 (0.78) | - |
| head:cc05_p2_storyholdout_s2 | nofill | headline_25/both | +0.001 | - | - | 0.002 | 0.083 (42.74) | 0.047 (24.45) | - |
| head:cc05_p2_storyholdout_s0 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.004 (2.21) | 0.002 (1.18) | - |
| head:cc05_p2_storyholdout_s0 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.016 (8.42) | 0.006 (3.33) | - |
| head:cc05_p2_storyholdout_s1 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.282 (145.90) | 0.136 (70.60) | - |
| head:cc05_p2_storyholdout_s1 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.279 (144.28) | 0.116 (60.00) | - |
| head:cc05_p2_storyholdout_s2 | gaussian | headline_25/t2 | +0.001 | - | - | 0.002 | 0.008 (4.23) | 0.003 (1.49) | - |
| head:cc05_p2_storyholdout_s2 | gaussian | headline_25/both | +0.001 | - | - | 0.002 | 0.070 (36.05) | 0.035 (18.13) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.005 (2.48) | 0.002 (1.23) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.054 (28.00) | 0.028 (14.39) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.278 (143.91) | 0.162 (83.94) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.273 (141.36) | 0.152 (78.74) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.006 (3.15) | 0.002 (0.91) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | - | - | 0.002 | 0.087 (45.18) | 0.051 (26.66) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.005 (2.64) | 0.002 (1.22) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.033 (16.87) | 0.019 (10.06) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.278 (143.88) | 0.121 (62.70) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.268 (138.67) | 0.114 (59.25) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.006 (3.11) | 0.002 (0.86) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | - | - | 0.002 | 0.080 (41.50) | 0.043 (22.40) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.005 (2.56) | 0.002 (1.08) | - |
| head:cc05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.039 (20.00) | 0.019 (10.05) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.277 (143.30) | 0.124 (64.35) | - |
| head:cc05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.264 (136.82) | 0.127 (66.01) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | - | - | 0.002 | 0.006 (3.11) | 0.002 (0.94) | - |
| head:cc05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | - | - | 0.002 | 0.090 (46.45) | 0.064 (32.91) | - |
