# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: trained:c01_p2_saropt_s0, trained:c01_p2_saropt_s1, trained:c01_p2_saropt_s2; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_c01_p2_saropt.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%
- trained:c01_p2_saropt_s0 story_check convention (clf over valid px, DW over its labelled px): clf +0.011 vs DW +0.205
  - trained:c01_p2_saropt_s0 on those t2-only pixels: Urban 71% at t1 -> 73% at t2
- trained:c01_p2_saropt_s1 story_check convention (clf over valid px, DW over its labelled px): clf +0.023 vs DW +0.205
  - trained:c01_p2_saropt_s1 on those t2-only pixels: Urban 66% at t1 -> 68% at t2
- trained:c01_p2_saropt_s2 story_check convention (clf over valid px, DW over its labelled px): clf +0.023 vs DW +0.205
  - trained:c01_p2_saropt_s2 on those t2-only pixels: Urban 64% at t1 -> 68% at t2

Urban share per date, trained:c01_p2_saropt_s0 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 71% | 5% | 22% | 47% |
| 2018-06-02 | 50% | 6% | 78% | 73% | 3% | 63% | 53% |
| 2020-10-02 | 58% | 55% | 81% | 75% | 28% | 65% | 56% |
| 2023-02-01 | 100% | 57% | 73% | 73% | 25% | 41% | 49% |

Urban share per date, trained:c01_p2_saropt_s1 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 66% | 5% | 14% | 41% |
| 2018-06-02 | 50% | 6% | 67% | 67% | 3% | 53% | 44% |
| 2020-10-02 | 58% | 55% | 69% | 65% | 28% | 52% | 41% |
| 2023-02-01 | 100% | 57% | 68% | 68% | 25% | 35% | 43% |

Urban share per date, trained:c01_p2_saropt_s2 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 64% | 5% | 14% | 40% |
| 2018-06-02 | 50% | 6% | 65% | 65% | 3% | 50% | 41% |
| 2020-10-02 | 58% | 55% | 67% | 63% | 28% | 48% | 38% |
| 2023-02-01 | 100% | 57% | 68% | 68% | 25% | 34% | 42% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c01_p2_saropt_s0 | true | none | +0.001 | -0.006 (-5.55, ✗) | -0.000 (-0.43, ✗) | 0.002 | 0.061 (31.86) | 0.033 (17.08) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s1 | true | none | +0.001 | -0.004 (-3.70, ✗) | -0.003 (-3.18, ✗) | 0.002 | 0.038 (20.10) | 0.025 (13.04) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s2 | true | none | +0.001 | -0.013 (-12.46, ✗) | -0.014 (-13.65, ✗) | 0.002 | 0.025 (13.31) | 0.007 (3.59) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | nofill | headline_25/t2 | +0.001 | -0.056 (-54.11, ✗) | -0.053 (-50.52, ✗) | 0.002 | 0.040 (21.15) | 0.031 (16.36) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | nofill | headline_25/both | +0.001 | +0.014 (13.82, ✓) | +0.017 (16.74, ✓) | 0.002 | 0.071 (37.00) | 0.065 (33.93) | Urban->Urban 79%, Bare Land->Urban 20%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s1 | nofill | headline_25/t2 | +0.001 | -0.019 (-18.54, ✗) | -0.018 (-17.28, ✗) | 0.002 | 0.030 (15.66) | 0.027 (14.27) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | nofill | headline_25/both | +0.001 | -0.003 (-2.67, ✗) | +0.001 (0.74, ✓) | 0.002 | 0.036 (19.09) | 0.036 (18.67) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s2 | nofill | headline_25/t2 | +0.001 | -0.019 (-17.80, ✗) | -0.027 (-25.88, ✗) | 0.002 | 0.028 (14.57) | 0.025 (13.13) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | nofill | headline_25/both | +0.001 | -0.010 (-9.38, ✗) | -0.003 (-3.15, ✗) | 0.002 | 0.031 (16.36) | 0.032 (16.74) | Urban->Urban 99%, Agriculture->Urban 1%, Forest->Urban 1% |
| trained:c01_p2_saropt_s0 | gaussian | headline_25/t2 | +0.001 | -0.037 (-35.87, ✗) | -0.031 (-29.83, ✗) | 0.002 | 0.049 (25.89) | 0.055 (28.96) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | gaussian | headline_25/both | +0.001 | -0.003 (-2.57, ✗) | +0.004 (4.01, ✓) | 0.002 | 0.069 (36.03) | 0.082 (42.88) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Water 0% |
| trained:c01_p2_saropt_s1 | gaussian | headline_25/t2 | +0.001 | -0.021 (-20.63, ✗) | -0.013 (-12.36, ✗) | 0.002 | 0.027 (14.36) | 0.029 (15.34) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | gaussian | headline_25/both | +0.001 | -0.009 (-8.55, ✗) | -0.004 (-4.29, ✗) | 0.002 | 0.032 (16.57) | 0.035 (18.08) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 2% |
| trained:c01_p2_saropt_s2 | gaussian | headline_25/t2 | +0.001 | -0.015 (-14.58, ✗) | -0.017 (-16.69, ✗) | 0.002 | 0.025 (13.35) | 0.021 (10.82) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | gaussian | headline_25/both | +0.001 | -0.004 (-4.24, ✗) | -0.010 (-9.43, ✗) | 0.002 | 0.028 (14.81) | 0.023 (12.17) | Urban->Urban 99%, Water->Urban 1%, Water->Water 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.054 (-51.66, ✗) | -0.048 (-46.51, ✗) | 0.002 | 0.043 (22.28) | 0.039 (20.26) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.010 (9.67, ✓) | +0.011 (10.62, ✓) | 0.002 | 0.070 (36.71) | 0.071 (36.94) | Urban->Urban 79%, Bare Land->Urban 20%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.023 (-22.36, ✗) | -0.022 (-21.32, ✗) | 0.002 | 0.026 (13.52) | 0.030 (15.47) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.002 (-2.26, ✗) | -0.003 (-2.68, ✗) | 0.002 | 0.033 (17.52) | 0.039 (20.57) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 2% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.023 (-22.46, ✗) | -0.029 (-27.87, ✗) | 0.002 | 0.021 (11.07) | 0.016 (8.63) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.012 (-11.62, ✗) | -0.013 (-12.08, ✗) | 0.002 | 0.024 (12.61) | 0.021 (10.83) | Urban->Urban 99%, Agriculture->Urban 1%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.055 (-52.89, ✗) | -0.050 (-47.72, ✗) | 0.002 | 0.041 (21.59) | 0.037 (19.60) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.010 (9.15, ✓) | +0.011 (10.27, ✓) | 0.002 | 0.069 (36.07) | 0.070 (36.45) | Urban->Urban 79%, Bare Land->Urban 20%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.023 (-21.96, ✗) | -0.018 (-16.96, ✗) | 0.002 | 0.026 (13.78) | 0.028 (14.62) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.004 (-3.97, ✗) | -0.001 (-0.85, ✗) | 0.002 | 0.033 (17.31) | 0.036 (18.99) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 2% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.023 (-22.02, ✗) | -0.023 (-21.83, ✗) | 0.002 | 0.022 (11.72) | 0.016 (8.49) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.015 (-13.99, ✗) | -0.009 (-8.65, ✗) | 0.002 | 0.024 (12.81) | 0.019 (10.11) | Urban->Urban 99%, Agriculture->Urban 1%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.055 (-52.55, ✗) | -0.050 (-47.93, ✗) | 0.002 | 0.042 (21.89) | 0.038 (19.92) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.011 (10.97, ✓) | +0.013 (12.06, ✓) | 0.002 | 0.070 (36.84) | 0.071 (37.30) | Urban->Urban 79%, Bare Land->Urban 20%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.023 (-22.23, ✗) | -0.022 (-20.71, ✗) | 0.002 | 0.026 (13.62) | 0.028 (14.51) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.002 (-2.36, ✗) | -0.003 (-2.64, ✗) | 0.002 | 0.034 (17.63) | 0.037 (19.53) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 2% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.023 (-21.87, ✗) | -0.027 (-25.90, ✗) | 0.002 | 0.022 (11.41) | 0.017 (8.81) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.013 (-12.53, ✗) | -0.010 (-10.00, ✗) | 0.002 | 0.025 (13.01) | 0.022 (11.33) | Urban->Urban 99%, Agriculture->Urban 1%, Water->Urban 0% |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c01_p2_saropt_s0 | true | none | +0.001 | -0.006 (-5.50, ✗) | -0.000 (-0.36, ✗) | 0.002 | 0.062 (31.86) | 0.033 (17.08) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s1 | true | none | +0.001 | -0.004 (-3.57, ✗) | -0.003 (-3.11, ✗) | 0.002 | 0.039 (20.10) | 0.025 (13.04) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s2 | true | none | +0.001 | -0.013 (-12.61, ✗) | -0.014 (-13.71, ✗) | 0.002 | 0.025 (13.20) | 0.007 (3.59) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | nofill | headline_25/t2 | +0.001 | -0.057 (-54.06, ✗) | -0.053 (-50.46, ✗) | 0.002 | 0.041 (21.14) | 0.032 (16.36) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | nofill | headline_25/both | +0.001 | +0.015 (13.98, ✓) | +0.018 (16.68, ✓) | 0.002 | 0.071 (37.00) | 0.066 (33.93) | Urban->Urban 79%, Bare Land->Urban 20%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s1 | nofill | headline_25/t2 | +0.001 | -0.019 (-18.40, ✗) | -0.018 (-17.22, ✗) | 0.002 | 0.030 (15.66) | 0.028 (14.27) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | nofill | headline_25/both | +0.001 | -0.003 (-2.74, ✗) | +0.000 (0.34, ✓) | 0.002 | 0.037 (19.05) | 0.036 (18.56) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s2 | nofill | headline_25/t2 | +0.001 | -0.019 (-17.80, ✗) | -0.027 (-25.79, ✗) | 0.002 | 0.028 (14.52) | 0.025 (13.13) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | nofill | headline_25/both | +0.001 | -0.010 (-9.57, ✗) | -0.004 (-3.44, ✗) | 0.002 | 0.031 (16.24) | 0.032 (16.62) | Urban->Urban 99%, Agriculture->Urban 1%, Forest->Urban 1% |
| trained:c01_p2_saropt_s0 | gaussian | headline_25/t2 | +0.001 | -0.038 (-35.81, ✗) | -0.031 (-29.76, ✗) | 0.002 | 0.050 (25.88) | 0.056 (28.96) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | gaussian | headline_25/both | +0.001 | -0.002 (-2.35, ✗) | +0.004 (4.22, ✓) | 0.002 | 0.070 (36.03) | 0.083 (42.88) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Water 0% |
| trained:c01_p2_saropt_s1 | gaussian | headline_25/t2 | +0.001 | -0.022 (-20.49, ✗) | -0.013 (-12.29, ✗) | 0.002 | 0.028 (14.36) | 0.030 (15.34) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | gaussian | headline_25/both | +0.001 | -0.009 (-8.35, ✗) | -0.005 (-4.34, ✗) | 0.002 | 0.032 (16.57) | 0.035 (17.94) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 2% |
| trained:c01_p2_saropt_s2 | gaussian | headline_25/t2 | +0.001 | -0.015 (-14.72, ✗) | -0.018 (-16.74, ✗) | 0.002 | 0.026 (13.24) | 0.021 (10.82) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | gaussian | headline_25/both | +0.001 | -0.004 (-4.23, ✗) | -0.010 (-9.45, ✗) | 0.002 | 0.028 (14.70) | 0.023 (12.17) | Urban->Urban 99%, Water->Urban 1%, Water->Water 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.054 (-51.61, ✗) | -0.049 (-46.44, ✗) | 0.002 | 0.043 (22.28) | 0.039 (20.26) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.010 (9.89, ✓) | +0.011 (10.77, ✓) | 0.002 | 0.071 (36.71) | 0.071 (36.94) | Urban->Urban 79%, Bare Land->Urban 20%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.023 (-22.22, ✗) | -0.022 (-21.26, ✗) | 0.002 | 0.026 (13.52) | 0.030 (15.47) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.002 (-2.25, ✗) | -0.003 (-2.83, ✗) | 0.002 | 0.034 (17.43) | 0.039 (20.33) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 2% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.024 (-22.61, ✗) | -0.029 (-27.92, ✗) | 0.002 | 0.021 (10.96) | 0.017 (8.63) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.012 (-11.66, ✗) | -0.013 (-12.20, ✗) | 0.002 | 0.024 (12.50) | 0.021 (10.83) | Urban->Urban 99%, Agriculture->Urban 1%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.056 (-52.84, ✗) | -0.050 (-47.65, ✗) | 0.002 | 0.042 (21.59) | 0.038 (19.60) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.010 (9.37, ✓) | +0.011 (10.49, ✓) | 0.002 | 0.070 (36.07) | 0.070 (36.45) | Urban->Urban 79%, Bare Land->Urban 20%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.023 (-21.82, ✗) | -0.018 (-16.89, ✗) | 0.002 | 0.027 (13.78) | 0.028 (14.62) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.004 (-3.76, ✗) | -0.001 (-0.84, ✗) | 0.002 | 0.033 (17.31) | 0.037 (18.96) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 2% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.023 (-22.16, ✗) | -0.023 (-21.89, ✗) | 0.002 | 0.022 (11.61) | 0.016 (8.49) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.015 (-13.98, ✗) | -0.009 (-8.58, ✗) | 0.002 | 0.025 (12.70) | 0.020 (10.11) | Urban->Urban 99%, Agriculture->Urban 1%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.055 (-52.49, ✗) | -0.050 (-47.87, ✗) | 0.002 | 0.042 (21.89) | 0.038 (19.92) | Urban->Urban 80%, Bare Land->Urban 20%, Water->Urban 0% |
| trained:c01_p2_saropt_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.012 (11.19, ✓) | +0.013 (12.26, ✓) | 0.002 | 0.071 (36.84) | 0.072 (37.30) | Urban->Urban 79%, Bare Land->Urban 20%, Agriculture->Urban 1% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.023 (-22.09, ✗) | -0.022 (-20.64, ✗) | 0.002 | 0.026 (13.62) | 0.028 (14.51) | Urban->Urban 87%, Bare Land->Urban 13%, Agriculture->Urban 0% |
| trained:c01_p2_saropt_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.002 (-2.26, ✗) | -0.003 (-2.74, ✗) | 0.002 | 0.034 (17.61) | 0.037 (19.39) | Urban->Urban 86%, Bare Land->Urban 13%, Agriculture->Urban 2% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.023 (-22.02, ✗) | -0.027 (-25.95, ✗) | 0.002 | 0.022 (11.30) | 0.017 (8.81) | Urban->Urban 100%, Water->Bare Land 0%, Water->Urban 0% |
| trained:c01_p2_saropt_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.013 (-12.51, ✗) | -0.010 (-9.96, ✗) | 0.002 | 0.025 (12.90) | 0.022 (11.33) | Urban->Urban 99%, Agriculture->Urban 1%, Water->Urban 0% |

## Not scored (not held out for that model, or test)
- bengaluru_sarjapur trained:c01_p2_saropt_s0: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c01_p2_saropt_s1: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c01_p2_saropt_s2: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c01_p2_saropt_s0: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c01_p2_saropt_s1: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c01_p2_saropt_s2: train AOI seen by this checkpoint
