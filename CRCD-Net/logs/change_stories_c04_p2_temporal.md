# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: trained:c04_p2_temporal_s0, trained:c04_p2_temporal_s1, trained:c04_p2_temporal_s2; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_c04_p2_temporal.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%
- trained:c04_p2_temporal_s0 story_check convention (clf over valid px, DW over its labelled px): clf +0.011 vs DW +0.205
  - trained:c04_p2_temporal_s0 on those t2-only pixels: Urban 65% at t1 -> 67% at t2
- trained:c04_p2_temporal_s1 story_check convention (clf over valid px, DW over its labelled px): clf +0.025 vs DW +0.205
  - trained:c04_p2_temporal_s1 on those t2-only pixels: Urban 61% at t1 -> 63% at t2
- trained:c04_p2_temporal_s2 story_check convention (clf over valid px, DW over its labelled px): clf +0.024 vs DW +0.205
  - trained:c04_p2_temporal_s2 on those t2-only pixels: Urban 63% at t1 -> 65% at t2

Urban share per date, trained:c04_p2_temporal_s0 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 65% | 5% | 15% | 40% |
| 2018-06-02 | 50% | 6% | 73% | 71% | 3% | 57% | 48% |
| 2020-10-02 | 58% | 55% | 72% | 68% | 28% | 53% | 44% |
| 2023-02-01 | 100% | 57% | 67% | 67% | 25% | 34% | 41% |

Urban share per date, trained:c04_p2_temporal_s1 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 61% | 5% | 10% | 35% |
| 2018-06-02 | 50% | 6% | 70% | 70% | 3% | 55% | 48% |
| 2020-10-02 | 58% | 55% | 66% | 63% | 28% | 46% | 39% |
| 2023-02-01 | 100% | 57% | 63% | 63% | 25% | 30% | 38% |

Urban share per date, trained:c04_p2_temporal_s2 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 63% | 5% | 13% | 38% |
| 2018-06-02 | 50% | 6% | 61% | 62% | 3% | 46% | 38% |
| 2020-10-02 | 58% | 55% | 67% | 64% | 28% | 48% | 40% |
| 2023-02-01 | 100% | 57% | 65% | 65% | 25% | 33% | 41% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c04_p2_temporal_s0 | true | none | +0.001 | -0.020 (-19.28, ✗) | -0.005 (-5.19, ✗) | 0.002 | 0.035 (18.19) | 0.015 (7.62) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | true | none | +0.001 | +0.000 (0.03, ✓) | +0.006 (5.41, ✓) | 0.002 | 0.031 (16.30) | 0.028 (14.61) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s2 | true | none | +0.001 | +0.010 (9.56, ✓) | +0.005 (4.78, ✓) | 0.002 | 0.041 (21.26) | 0.031 (16.48) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | nofill | headline_25/t2 | +0.001 | -0.040 (-38.19, ✗) | -0.038 (-36.20, ✗) | 0.002 | 0.024 (12.83) | 0.020 (10.32) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | nofill | headline_25/both | +0.001 | -0.008 (-8.04, ✗) | -0.000 (-0.10, ✗) | 0.002 | 0.033 (17.42) | 0.038 (19.68) | Urban->Urban 47%, Bare Land->Urban 40%, Forest->Urban 12% |
| trained:c04_p2_temporal_s1 | nofill | headline_25/t2 | +0.001 | -0.009 (-8.40, ✗) | -0.016 (-15.22, ✗) | 0.002 | 0.024 (12.43) | 0.025 (13.30) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | nofill | headline_25/both | +0.001 | +0.002 (2.35, ✓) | +0.008 (8.05, ✓) | 0.002 | 0.026 (13.88) | 0.034 (17.96) | Bare Land->Urban 49%, Urban->Urban 36%, Forest->Urban 14% |
| trained:c04_p2_temporal_s2 | nofill | headline_25/t2 | +0.001 | -0.018 (-17.53, ✗) | -0.023 (-21.67, ✗) | 0.002 | 0.024 (12.41) | 0.026 (13.60) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | nofill | headline_25/both | +0.001 | +0.010 (9.22, ✓) | +0.007 (6.52, ✓) | 0.002 | 0.035 (18.19) | 0.042 (22.22) | Urban->Urban 49%, Bare Land->Urban 37%, Forest->Urban 12% |
| trained:c04_p2_temporal_s0 | gaussian | headline_25/t2 | +0.001 | -0.040 (-38.86, ✗) | -0.027 (-26.34, ✗) | 0.002 | 0.025 (13.14) | 0.025 (13.16) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | gaussian | headline_25/both | +0.001 | -0.019 (-18.14, ✗) | -0.008 (-7.96, ✗) | 0.002 | 0.031 (16.11) | 0.035 (18.57) | Bare Land->Urban 50%, Urban->Urban 50%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | gaussian | headline_25/t2 | +0.001 | -0.011 (-10.27, ✗) | -0.011 (-10.89, ✗) | 0.002 | 0.024 (12.71) | 0.067 (35.08) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | gaussian | headline_25/both | +0.001 | -0.003 (-3.32, ✗) | +0.003 (2.77, ✓) | 0.002 | 0.027 (14.19) | 0.088 (46.13) | Bare Land->Urban 52%, Urban->Urban 37%, Forest->Urban 11% |
| trained:c04_p2_temporal_s2 | gaussian | headline_25/t2 | +0.001 | -0.013 (-12.28, ✗) | -0.012 (-11.86, ✗) | 0.002 | 0.030 (15.94) | 0.041 (21.50) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | gaussian | headline_25/both | +0.001 | +0.002 (2.17, ✓) | +0.002 (1.77, ✓) | 0.002 | 0.037 (19.17) | 0.054 (28.14) | Urban->Urban 62%, Bare Land->Urban 37%, Agriculture->Urban 1% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.045 (-43.37, ✗) | -0.037 (-35.61, ✗) | 0.002 | 0.023 (12.23) | 0.027 (14.08) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.013 (-12.14, ✗) | -0.005 (-4.55, ✗) | 0.002 | 0.034 (17.61) | 0.046 (24.24) | Bare Land->Urban 51%, Urban->Urban 49%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.022 (-21.08, ✗) | -0.023 (-21.83, ✗) | 0.002 | 0.023 (12.25) | 0.060 (31.33) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.010 (-9.41, ✗) | +0.001 (0.62, ✓) | 0.002 | 0.027 (14.20) | 0.091 (47.82) | Bare Land->Urban 50%, Urban->Urban 37%, Forest->Urban 12% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.022 (-21.58, ✗) | -0.022 (-21.16, ✗) | 0.002 | 0.026 (13.59) | 0.028 (14.92) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.005 (4.49, ✓) | +0.004 (4.24, ✓) | 0.002 | 0.037 (19.53) | 0.046 (24.12) | Urban->Urban 61%, Bare Land->Urban 37%, Agriculture->Urban 1% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.045 (-43.62, ✗) | -0.038 (-36.46, ✗) | 0.002 | 0.023 (12.21) | 0.026 (13.48) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.011 (-10.26, ✗) | -0.003 (-2.84, ✗) | 0.002 | 0.035 (18.11) | 0.047 (24.67) | Bare Land->Urban 50%, Urban->Urban 49%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.021 (-20.16, ✗) | -0.022 (-21.33, ✗) | 0.002 | 0.023 (12.30) | 0.056 (29.57) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.006 (-5.95, ✗) | +0.003 (3.08, ✓) | 0.002 | 0.029 (15.09) | 0.088 (46.03) | Bare Land->Urban 52%, Urban->Urban 38%, Forest->Urban 10% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.022 (-20.71, ✗) | -0.022 (-21.53, ✗) | 0.002 | 0.026 (13.65) | 0.028 (14.80) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.005 (4.94, ✓) | +0.005 (5.20, ✓) | 0.002 | 0.038 (19.76) | 0.046 (24.09) | Urban->Urban 61%, Bare Land->Urban 37%, Agriculture->Urban 1% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.053 (-51.26, ✗) | -0.045 (-43.51, ✗) | 0.002 | 0.023 (12.23) | 0.028 (14.54) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.012 (-11.15, ✗) | -0.004 (-3.67, ✗) | 0.002 | 0.040 (20.76) | 0.057 (30.12) | Bare Land->Urban 51%, Urban->Urban 49%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.038 (-36.06, ✗) | -0.036 (-34.53, ✗) | 0.002 | 0.024 (12.35) | 0.063 (33.17) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.014 (-13.13, ✗) | -0.002 (-1.67, ✗) | 0.002 | 0.032 (16.62) | 0.107 (55.98) | Bare Land->Urban 50%, Urban->Urban 38%, Forest->Urban 11% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.032 (-31.16, ✗) | -0.031 (-29.55, ✗) | 0.002 | 0.026 (13.59) | 0.028 (14.81) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.002 (1.76, ✓) | +0.002 (1.85, ✓) | 0.002 | 0.040 (20.82) | 0.049 (25.45) | Urban->Urban 61%, Bare Land->Urban 37%, Agriculture->Urban 1% |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c04_p2_temporal_s0 | true | none | +0.001 | -0.020 (-19.27, ✗) | -0.005 (-5.18, ✗) | 0.002 | 0.035 (18.19) | 0.015 (7.62) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | true | none | +0.001 | +0.000 (0.06, ✓) | +0.006 (5.42, ✓) | 0.002 | 0.031 (16.30) | 0.028 (14.61) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s2 | true | none | +0.001 | +0.010 (9.57, ✓) | +0.005 (4.76, ✓) | 0.002 | 0.041 (21.26) | 0.032 (16.48) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | nofill | headline_25/t2 | +0.001 | -0.040 (-38.18, ✗) | -0.038 (-36.20, ✗) | 0.002 | 0.025 (12.83) | 0.020 (10.32) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | nofill | headline_25/both | +0.001 | -0.008 (-7.98, ✗) | -0.000 (-0.36, ✗) | 0.002 | 0.034 (17.41) | 0.038 (19.52) | Urban->Urban 47%, Bare Land->Urban 40%, Forest->Urban 12% |
| trained:c04_p2_temporal_s1 | nofill | headline_25/t2 | +0.001 | -0.009 (-8.37, ✗) | -0.016 (-15.21, ✗) | 0.002 | 0.024 (12.43) | 0.026 (13.30) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | nofill | headline_25/both | +0.001 | +0.003 (2.52, ✓) | +0.008 (7.98, ✓) | 0.002 | 0.027 (13.88) | 0.034 (17.86) | Bare Land->Urban 49%, Urban->Urban 36%, Forest->Urban 14% |
| trained:c04_p2_temporal_s2 | nofill | headline_25/t2 | +0.001 | -0.018 (-17.52, ✗) | -0.023 (-21.68, ✗) | 0.002 | 0.024 (12.41) | 0.026 (13.60) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | nofill | headline_25/both | +0.001 | +0.010 (9.29, ✓) | +0.007 (6.30, ✓) | 0.002 | 0.035 (18.19) | 0.043 (22.07) | Urban->Urban 49%, Bare Land->Urban 37%, Forest->Urban 12% |
| trained:c04_p2_temporal_s0 | gaussian | headline_25/t2 | +0.001 | -0.041 (-38.85, ✗) | -0.028 (-26.34, ✗) | 0.002 | 0.025 (13.14) | 0.025 (13.16) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | gaussian | headline_25/both | +0.001 | -0.019 (-17.94, ✗) | -0.008 (-7.88, ✗) | 0.002 | 0.031 (16.11) | 0.036 (18.57) | Bare Land->Urban 50%, Urban->Urban 50%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | gaussian | headline_25/t2 | +0.001 | -0.011 (-10.24, ✗) | -0.011 (-10.88, ✗) | 0.002 | 0.025 (12.71) | 0.068 (35.06) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | gaussian | headline_25/both | +0.001 | -0.003 (-3.12, ✗) | +0.003 (2.83, ✓) | 0.002 | 0.027 (14.19) | 0.089 (45.99) | Bare Land->Urban 52%, Urban->Urban 37%, Forest->Urban 11% |
| trained:c04_p2_temporal_s2 | gaussian | headline_25/t2 | +0.001 | -0.013 (-12.27, ✗) | -0.012 (-11.88, ✗) | 0.002 | 0.031 (15.94) | 0.041 (21.49) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | gaussian | headline_25/both | +0.001 | +0.002 (2.22, ✓) | +0.001 (1.22, ✓) | 0.002 | 0.037 (19.16) | 0.053 (27.48) | Urban->Urban 62%, Bare Land->Urban 37%, Agriculture->Urban 1% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.046 (-43.36, ✗) | -0.037 (-35.60, ✗) | 0.002 | 0.024 (12.23) | 0.027 (14.08) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.013 (-11.94, ✗) | -0.005 (-4.44, ✗) | 0.002 | 0.034 (17.61) | 0.047 (24.24) | Bare Land->Urban 51%, Urban->Urban 49%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.022 (-21.05, ✗) | -0.023 (-21.82, ✗) | 0.002 | 0.024 (12.25) | 0.060 (31.31) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.010 (-9.22, ✗) | +0.001 (0.72, ✓) | 0.002 | 0.027 (14.20) | 0.092 (47.79) | Bare Land->Urban 50%, Urban->Urban 37%, Forest->Urban 12% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.023 (-21.57, ✗) | -0.022 (-21.17, ✗) | 0.002 | 0.026 (13.59) | 0.029 (14.92) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.005 (4.40, ✓) | +0.004 (3.68, ✓) | 0.002 | 0.038 (19.44) | 0.046 (23.68) | Urban->Urban 61%, Bare Land->Urban 37%, Agriculture->Urban 1% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.046 (-43.61, ✗) | -0.038 (-36.45, ✗) | 0.002 | 0.024 (12.21) | 0.026 (13.48) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.011 (-10.05, ✗) | -0.003 (-2.70, ✗) | 0.002 | 0.035 (18.11) | 0.048 (24.67) | Bare Land->Urban 50%, Urban->Urban 49%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.021 (-20.13, ✗) | -0.022 (-21.32, ✗) | 0.002 | 0.024 (12.30) | 0.057 (29.55) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.006 (-5.75, ✗) | +0.003 (3.19, ✓) | 0.002 | 0.029 (15.09) | 0.089 (46.01) | Bare Land->Urban 52%, Urban->Urban 38%, Forest->Urban 10% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.022 (-20.70, ✗) | -0.023 (-21.55, ✗) | 0.002 | 0.026 (13.65) | 0.029 (14.80) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.005 (5.01, ✓) | +0.005 (4.76, ✓) | 0.002 | 0.038 (19.75) | 0.046 (23.76) | Urban->Urban 61%, Bare Land->Urban 37%, Agriculture->Urban 1% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.054 (-51.25, ✗) | -0.046 (-43.51, ✗) | 0.002 | 0.024 (12.23) | 0.028 (14.54) | Urban->Urban 60%, Bare Land->Urban 39%, Water->Urban 0% |
| trained:c04_p2_temporal_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.012 (-10.94, ✗) | -0.004 (-3.51, ✗) | 0.002 | 0.040 (20.76) | 0.058 (30.12) | Bare Land->Urban 51%, Urban->Urban 49%, Water->Urban 0% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.038 (-36.03, ✗) | -0.036 (-34.52, ✗) | 0.002 | 0.024 (12.35) | 0.064 (33.15) | Urban->Urban 50%, Bare Land->Urban 49%, Forest->Urban 1% |
| trained:c04_p2_temporal_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.014 (-12.93, ✗) | -0.002 (-1.55, ✗) | 0.002 | 0.032 (16.62) | 0.108 (55.96) | Bare Land->Urban 50%, Urban->Urban 38%, Forest->Urban 11% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.033 (-31.15, ✗) | -0.031 (-29.56, ✗) | 0.002 | 0.026 (13.59) | 0.029 (14.81) | Urban->Urban 62%, Bare Land->Urban 37%, Water->Urban 0% |
| trained:c04_p2_temporal_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.002 (1.73, ✓) | +0.001 (1.42, ✓) | 0.002 | 0.040 (20.75) | 0.048 (25.08) | Urban->Urban 61%, Bare Land->Urban 37%, Agriculture->Urban 1% |

## Not scored (not held out for that model, or test)
- bengaluru_sarjapur trained:c04_p2_temporal_s0: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c04_p2_temporal_s1: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c04_p2_temporal_s2: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c04_p2_temporal_s0: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c04_p2_temporal_s1: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c04_p2_temporal_s2: train AOI seen by this checkpoint
