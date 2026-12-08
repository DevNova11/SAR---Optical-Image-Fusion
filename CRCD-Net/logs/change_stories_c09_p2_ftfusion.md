# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: trained:c09_p2_ftfusion_s0, trained:c09_p2_ftfusion_s1, trained:c09_p2_ftfusion_s2; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_c09_p2_ftfusion.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%
- trained:c09_p2_ftfusion_s0 story_check convention (clf over valid px, DW over its labelled px): clf -0.006 vs DW +0.205
  - trained:c09_p2_ftfusion_s0 on those t2-only pixels: Urban 69% at t1 -> 69% at t2
- trained:c09_p2_ftfusion_s1 story_check convention (clf over valid px, DW over its labelled px): clf +0.014 vs DW +0.205
  - trained:c09_p2_ftfusion_s1 on those t2-only pixels: Urban 67% at t1 -> 67% at t2
- trained:c09_p2_ftfusion_s2 story_check convention (clf over valid px, DW over its labelled px): clf +0.020 vs DW +0.205
  - trained:c09_p2_ftfusion_s2 on those t2-only pixels: Urban 65% at t1 -> 67% at t2

Urban share per date, trained:c09_p2_ftfusion_s0 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 69% | 5% | 19% | 45% |
| 2018-06-02 | 50% | 6% | 74% | 71% | 3% | 60% | 48% |
| 2020-10-02 | 58% | 55% | 74% | 68% | 28% | 56% | 45% |
| 2023-02-01 | 100% | 57% | 69% | 69% | 25% | 36% | 44% |

Urban share per date, trained:c09_p2_ftfusion_s1 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 67% | 5% | 15% | 41% |
| 2018-06-02 | 50% | 6% | 66% | 66% | 3% | 52% | 42% |
| 2020-10-02 | 58% | 55% | 71% | 65% | 28% | 54% | 41% |
| 2023-02-01 | 100% | 57% | 67% | 67% | 25% | 35% | 43% |

Urban share per date, trained:c09_p2_ftfusion_s2 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 65% | 5% | 14% | 40% |
| 2018-06-02 | 50% | 6% | 69% | 67% | 3% | 54% | 44% |
| 2020-10-02 | 58% | 55% | 71% | 66% | 28% | 53% | 41% |
| 2023-02-01 | 100% | 57% | 67% | 67% | 25% | 34% | 42% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c09_p2_ftfusion_s0 | true | none | +0.001 | -0.033 (-31.65, ✗) | -0.029 (-28.10, ✗) | 0.002 | 0.044 (22.88) | 0.034 (17.72) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | true | none | +0.001 | -0.007 (-7.18, ✗) | -0.006 (-5.98, ✗) | 0.002 | 0.039 (20.47) | 0.026 (13.82) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | true | none | +0.001 | -0.009 (-9.08, ✗) | -0.007 (-6.64, ✗) | 0.002 | 0.035 (18.56) | 0.031 (16.06) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | nofill | headline_25/t2 | +0.001 | -0.055 (-53.25, ✗) | -0.056 (-53.90, ✗) | 0.002 | 0.032 (16.69) | 0.030 (15.68) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | nofill | headline_25/both | +0.001 | -0.004 (-4.20, ✗) | -0.001 (-1.25, ✗) | 0.002 | 0.043 (22.79) | 0.044 (23.16) | Urban->Urban 72%, Bare Land->Urban 26%, Agriculture->Urban 1% |
| trained:c09_p2_ftfusion_s1 | nofill | headline_25/t2 | +0.001 | -0.023 (-22.06, ✗) | -0.027 (-25.90, ✗) | 0.002 | 0.032 (16.57) | 0.032 (16.90) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | nofill | headline_25/both | +0.001 | -0.008 (-7.92, ✗) | -0.005 (-5.09, ✗) | 0.002 | 0.035 (18.52) | 0.039 (20.39) | Urban->Urban 90%, Bare Land->Urban 9%, Forest->Urban 1% |
| trained:c09_p2_ftfusion_s2 | nofill | headline_25/t2 | +0.001 | -0.016 (-15.50, ✗) | -0.015 (-13.95, ✗) | 0.002 | 0.034 (18.01) | 0.039 (20.43) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | nofill | headline_25/both | +0.001 | -0.006 (-5.64, ✗) | -0.005 (-4.75, ✗) | 0.002 | 0.036 (18.98) | 0.041 (21.60) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | gaussian | headline_25/t2 | +0.001 | -0.045 (-43.68, ✗) | -0.044 (-42.57, ✗) | 0.002 | 0.038 (19.94) | 0.033 (17.52) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | gaussian | headline_25/both | +0.001 | -0.027 (-26.11, ✗) | -0.022 (-21.24, ✗) | 0.002 | 0.043 (22.32) | 0.040 (20.81) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | gaussian | headline_25/t2 | +0.001 | -0.015 (-14.22, ✗) | -0.013 (-12.29, ✗) | 0.002 | 0.035 (18.33) | 0.031 (16.38) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | gaussian | headline_25/both | +0.001 | -0.034 (-33.09, ✗) | -0.023 (-22.16, ✗) | 0.002 | 0.034 (18.04) | 0.032 (16.82) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | gaussian | headline_25/t2 | +0.001 | -0.018 (-17.04, ✗) | -0.014 (-13.38, ✗) | 0.002 | 0.031 (16.02) | 0.033 (17.20) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | gaussian | headline_25/both | +0.001 | -0.008 (-7.46, ✗) | -0.008 (-7.90, ✗) | 0.002 | 0.033 (17.09) | 0.035 (18.14) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.054 (-52.19, ✗) | -0.052 (-50.39, ✗) | 0.002 | 0.033 (17.23) | 0.030 (15.58) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.022 (-21.22, ✗) | -0.020 (-19.04, ✗) | 0.002 | 0.040 (20.79) | 0.038 (19.80) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.024 (-23.40, ✗) | -0.025 (-24.36, ✗) | 0.002 | 0.030 (15.81) | 0.029 (15.31) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.020 (-19.42, ✗) | -0.020 (-19.30, ✗) | 0.002 | 0.032 (16.70) | 0.032 (17.00) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.022 (-21.27, ✗) | -0.019 (-17.93, ✗) | 0.002 | 0.028 (14.79) | 0.030 (15.95) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.010 (-9.77, ✗) | -0.010 (-9.61, ✗) | 0.002 | 0.030 (15.64) | 0.032 (16.97) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.055 (-52.43, ✗) | -0.053 (-50.85, ✗) | 0.002 | 0.032 (16.69) | 0.029 (15.09) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.021 (-20.45, ✗) | -0.019 (-18.59, ✗) | 0.002 | 0.039 (20.33) | 0.037 (19.41) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.022 (-21.52, ✗) | -0.021 (-20.02, ✗) | 0.002 | 0.031 (16.24) | 0.030 (15.64) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.018 (-16.91, ✗) | -0.015 (-14.89, ✗) | 0.002 | 0.033 (17.10) | 0.033 (17.23) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.020 (-18.88, ✗) | -0.015 (-14.79, ✗) | 0.002 | 0.030 (15.60) | 0.032 (16.72) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.008 (-7.62, ✗) | -0.008 (-7.77, ✗) | 0.002 | 0.032 (16.52) | 0.034 (17.72) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.055 (-52.91, ✗) | -0.053 (-51.23, ✗) | 0.002 | 0.032 (16.92) | 0.029 (15.35) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.021 (-20.44, ✗) | -0.019 (-18.10, ✗) | 0.002 | 0.039 (20.66) | 0.038 (19.77) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.024 (-22.98, ✗) | -0.026 (-25.28, ✗) | 0.002 | 0.031 (16.13) | 0.030 (15.50) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.018 (-17.46, ✗) | -0.018 (-16.86, ✗) | 0.002 | 0.033 (17.10) | 0.034 (17.62) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.020 (-19.22, ✗) | -0.016 (-15.68, ✗) | 0.002 | 0.030 (15.90) | 0.033 (17.27) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.010 (-9.89, ✗) | -0.011 (-10.48, ✗) | 0.002 | 0.032 (16.85) | 0.035 (18.39) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c09_p2_ftfusion_s0 | true | none | +0.001 | -0.033 (-31.52, ✗) | -0.029 (-28.04, ✗) | 0.002 | 0.044 (22.88) | 0.034 (17.72) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | true | none | +0.001 | -0.007 (-7.04, ✗) | -0.006 (-5.93, ✗) | 0.002 | 0.040 (20.47) | 0.027 (13.82) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | true | none | +0.001 | -0.010 (-9.07, ✗) | -0.007 (-6.63, ✗) | 0.002 | 0.036 (18.51) | 0.031 (16.06) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | nofill | headline_25/t2 | +0.001 | -0.056 (-53.12, ✗) | -0.057 (-53.84, ✗) | 0.002 | 0.032 (16.69) | 0.030 (15.68) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | nofill | headline_25/both | +0.001 | -0.004 (-4.27, ✗) | -0.002 (-1.67, ✗) | 0.002 | 0.044 (22.75) | 0.044 (22.93) | Urban->Urban 72%, Bare Land->Urban 26%, Agriculture->Urban 1% |
| trained:c09_p2_ftfusion_s1 | nofill | headline_25/t2 | +0.001 | -0.023 (-21.92, ✗) | -0.027 (-25.85, ✗) | 0.002 | 0.032 (16.57) | 0.033 (16.90) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | nofill | headline_25/both | +0.001 | -0.008 (-7.72, ✗) | -0.005 (-5.14, ✗) | 0.002 | 0.036 (18.52) | 0.039 (20.39) | Urban->Urban 90%, Bare Land->Urban 9%, Forest->Urban 1% |
| trained:c09_p2_ftfusion_s2 | nofill | headline_25/t2 | +0.001 | -0.016 (-15.40, ✗) | -0.015 (-13.88, ✗) | 0.002 | 0.035 (18.01) | 0.039 (20.43) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | nofill | headline_25/both | +0.001 | -0.006 (-5.43, ✗) | -0.005 (-4.59, ✗) | 0.002 | 0.037 (18.98) | 0.042 (21.60) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | gaussian | headline_25/t2 | +0.001 | -0.046 (-43.56, ✗) | -0.045 (-42.51, ✗) | 0.002 | 0.038 (19.94) | 0.034 (17.52) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | gaussian | headline_25/both | +0.001 | -0.027 (-25.89, ✗) | -0.022 (-21.04, ✗) | 0.002 | 0.043 (22.32) | 0.040 (20.81) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | gaussian | headline_25/t2 | +0.001 | -0.015 (-14.08, ✗) | -0.013 (-12.24, ✗) | 0.002 | 0.035 (18.33) | 0.032 (16.38) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | gaussian | headline_25/both | +0.001 | -0.035 (-32.89, ✗) | -0.023 (-21.97, ✗) | 0.002 | 0.035 (18.04) | 0.032 (16.82) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | gaussian | headline_25/t2 | +0.001 | -0.018 (-17.04, ✗) | -0.014 (-13.37, ✗) | 0.002 | 0.031 (15.97) | 0.033 (17.20) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | gaussian | headline_25/both | +0.001 | -0.008 (-7.35, ✗) | -0.008 (-7.78, ✗) | 0.002 | 0.033 (17.03) | 0.035 (18.14) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.055 (-52.06, ✗) | -0.053 (-50.33, ✗) | 0.002 | 0.033 (17.23) | 0.030 (15.58) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.022 (-20.99, ✗) | -0.020 (-18.83, ✗) | 0.002 | 0.040 (20.79) | 0.038 (19.80) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.024 (-23.26, ✗) | -0.026 (-24.31, ✗) | 0.002 | 0.031 (15.81) | 0.030 (15.31) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.020 (-19.22, ✗) | -0.020 (-19.10, ✗) | 0.002 | 0.032 (16.70) | 0.033 (17.00) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.022 (-21.27, ✗) | -0.019 (-17.92, ✗) | 0.002 | 0.028 (14.74) | 0.031 (15.95) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.010 (-9.67, ✗) | -0.010 (-9.49, ✗) | 0.002 | 0.030 (15.58) | 0.033 (16.97) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.055 (-52.30, ✗) | -0.053 (-50.79, ✗) | 0.002 | 0.032 (16.69) | 0.029 (15.09) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.021 (-20.23, ✗) | -0.019 (-18.37, ✗) | 0.002 | 0.039 (20.33) | 0.037 (19.41) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.022 (-21.38, ✗) | -0.021 (-19.97, ✗) | 0.002 | 0.031 (16.24) | 0.030 (15.64) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.018 (-16.71, ✗) | -0.015 (-14.68, ✗) | 0.002 | 0.033 (17.10) | 0.033 (17.23) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.020 (-18.88, ✗) | -0.016 (-14.78, ✗) | 0.002 | 0.030 (15.54) | 0.032 (16.72) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.008 (-7.52, ✗) | -0.008 (-7.64, ✗) | 0.002 | 0.032 (16.46) | 0.034 (17.72) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.056 (-52.78, ✗) | -0.054 (-51.17, ✗) | 0.002 | 0.033 (16.92) | 0.030 (15.35) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.021 (-20.22, ✗) | -0.019 (-17.87, ✗) | 0.002 | 0.040 (20.66) | 0.038 (19.77) | Urban->Urban 74%, Bare Land->Urban 26%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.024 (-22.85, ✗) | -0.027 (-25.22, ✗) | 0.002 | 0.031 (16.13) | 0.030 (15.50) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.018 (-17.26, ✗) | -0.018 (-16.65, ✗) | 0.002 | 0.033 (17.10) | 0.034 (17.62) | Urban->Urban 91%, Bare Land->Urban 9%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.020 (-19.21, ✗) | -0.016 (-15.67, ✗) | 0.002 | 0.031 (15.85) | 0.033 (17.27) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |
| trained:c09_p2_ftfusion_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.010 (-9.77, ✗) | -0.011 (-10.35, ✗) | 0.002 | 0.032 (16.80) | 0.036 (18.39) | Urban->Urban 89%, Bare Land->Urban 11%, Water->Water 0% |

## Not scored (not held out for that model, or test)
- bengaluru_sarjapur trained:c09_p2_ftfusion_s0: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c09_p2_ftfusion_s1: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c09_p2_ftfusion_s2: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c09_p2_ftfusion_s0: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c09_p2_ftfusion_s1: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c09_p2_ftfusion_s2: train AOI seen by this checkpoint
