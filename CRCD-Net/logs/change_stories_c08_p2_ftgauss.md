# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: trained:c08_p2_ftgauss_s0, trained:c08_p2_ftgauss_s1, trained:c08_p2_ftgauss_s2; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_c08_p2_ftgauss.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%
- trained:c08_p2_ftgauss_s0 story_check convention (clf over valid px, DW over its labelled px): clf -0.005 vs DW +0.205
  - trained:c08_p2_ftgauss_s0 on those t2-only pixels: Urban 70% at t1 -> 69% at t2
- trained:c08_p2_ftgauss_s1 story_check convention (clf over valid px, DW over its labelled px): clf +0.010 vs DW +0.205
  - trained:c08_p2_ftgauss_s1 on those t2-only pixels: Urban 69% at t1 -> 70% at t2
- trained:c08_p2_ftgauss_s2 story_check convention (clf over valid px, DW over its labelled px): clf +0.026 vs DW +0.205
  - trained:c08_p2_ftgauss_s2 on those t2-only pixels: Urban 64% at t1 -> 68% at t2

Urban share per date, trained:c08_p2_ftgauss_s0 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 70% | 5% | 20% | 46% |
| 2018-06-02 | 50% | 6% | 76% | 72% | 3% | 61% | 50% |
| 2020-10-02 | 58% | 55% | 74% | 69% | 28% | 57% | 45% |
| 2023-02-01 | 100% | 57% | 69% | 69% | 25% | 37% | 45% |

Urban share per date, trained:c08_p2_ftgauss_s1 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 69% | 5% | 17% | 44% |
| 2018-06-02 | 50% | 6% | 72% | 70% | 3% | 58% | 47% |
| 2020-10-02 | 58% | 55% | 73% | 67% | 28% | 56% | 43% |
| 2023-02-01 | 100% | 57% | 70% | 70% | 25% | 37% | 45% |

Urban share per date, trained:c08_p2_ftgauss_s2 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 64% | 5% | 12% | 39% |
| 2018-06-02 | 50% | 6% | 65% | 65% | 3% | 51% | 41% |
| 2020-10-02 | 58% | 55% | 70% | 65% | 28% | 52% | 40% |
| 2023-02-01 | 100% | 57% | 68% | 68% | 25% | 34% | 42% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c08_p2_ftgauss_s0 | true | none | +0.001 | -0.033 (-31.91, ✗) | -0.027 (-25.55, ✗) | 0.002 | 0.044 (23.03) | 0.035 (18.21) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | true | none | +0.001 | -0.009 (-8.69, ✗) | -0.006 (-5.76, ✗) | 0.002 | 0.045 (23.60) | 0.026 (13.72) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | true | none | +0.001 | -0.002 (-1.58, ✗) | +0.001 (0.55, ✓) | 0.002 | 0.033 (17.29) | 0.028 (14.64) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | nofill | headline_25/t2 | +0.001 | -0.060 (-57.85, ✗) | -0.059 (-56.43, ✗) | 0.002 | 0.031 (16.35) | 0.028 (14.75) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | nofill | headline_25/both | +0.001 | -0.004 (-3.94, ✗) | +0.000 (0.10, ✓) | 0.002 | 0.046 (23.93) | 0.045 (23.51) | Urban->Urban 72%, Bare Land->Urban 27%, Agriculture->Urban 1% |
| trained:c08_p2_ftgauss_s1 | nofill | headline_25/t2 | +0.001 | -0.030 (-28.73, ✗) | -0.034 (-32.72, ✗) | 0.002 | 0.036 (18.78) | 0.033 (17.03) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | nofill | headline_25/both | +0.001 | -0.007 (-6.27, ✗) | -0.002 (-2.18, ✗) | 0.002 | 0.042 (22.02) | 0.043 (22.76) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | nofill | headline_25/t2 | +0.001 | -0.004 (-3.57, ✗) | -0.003 (-3.04, ✗) | 0.002 | 0.033 (17.32) | 0.034 (17.84) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | nofill | headline_25/both | +0.001 | -0.007 (-6.51, ✗) | -0.004 (-4.00, ✗) | 0.002 | 0.032 (16.66) | 0.033 (17.54) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | gaussian | headline_25/t2 | +0.001 | -0.044 (-41.89, ✗) | -0.041 (-39.47, ✗) | 0.002 | 0.040 (20.91) | 0.034 (18.02) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | gaussian | headline_25/both | +0.001 | -0.043 (-41.81, ✗) | -0.032 (-30.29, ✗) | 0.002 | 0.043 (22.42) | 0.039 (20.43) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | gaussian | headline_25/t2 | +0.001 | -0.021 (-20.34, ✗) | -0.016 (-15.34, ✗) | 0.002 | 0.039 (20.27) | 0.032 (16.67) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | gaussian | headline_25/both | +0.001 | -0.025 (-24.34, ✗) | -0.017 (-15.90, ✗) | 0.002 | 0.040 (20.89) | 0.035 (18.10) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | gaussian | headline_25/t2 | +0.001 | -0.008 (-7.74, ✗) | -0.005 (-5.20, ✗) | 0.002 | 0.027 (14.15) | 0.025 (13.27) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | gaussian | headline_25/both | +0.001 | -0.003 (-3.06, ✗) | -0.004 (-4.03, ✗) | 0.002 | 0.028 (14.73) | 0.027 (14.11) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.059 (-57.01, ✗) | -0.054 (-51.97, ✗) | 0.002 | 0.032 (16.68) | 0.028 (14.82) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.028 (-26.68, ✗) | -0.024 (-23.36, ✗) | 0.002 | 0.039 (20.58) | 0.037 (19.34) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.033 (-31.89, ✗) | -0.033 (-31.81, ✗) | 0.002 | 0.033 (17.25) | 0.029 (15.31) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.019 (-18.17, ✗) | -0.017 (-16.64, ✗) | 0.002 | 0.037 (19.29) | 0.035 (18.34) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.012 (-11.64, ✗) | -0.009 (-8.93, ✗) | 0.002 | 0.025 (12.91) | 0.024 (12.38) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.014 (-13.54, ✗) | -0.012 (-11.89, ✗) | 0.002 | 0.024 (12.51) | 0.024 (12.31) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.059 (-57.01, ✗) | -0.055 (-52.67, ✗) | 0.002 | 0.031 (16.34) | 0.028 (14.70) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.025 (-24.16, ✗) | -0.023 (-22.11, ✗) | 0.002 | 0.039 (20.48) | 0.037 (19.52) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.032 (-30.44, ✗) | -0.028 (-27.06, ✗) | 0.002 | 0.033 (17.52) | 0.030 (15.62) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.015 (-14.29, ✗) | -0.011 (-10.94, ✗) | 0.002 | 0.038 (19.65) | 0.036 (18.63) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.008 (-7.48, ✗) | -0.005 (-4.54, ✗) | 0.002 | 0.028 (14.74) | 0.028 (14.50) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.011 (-10.78, ✗) | -0.010 (-9.45, ✗) | 0.002 | 0.027 (14.34) | 0.027 (14.24) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.060 (-57.50, ✗) | -0.056 (-53.61, ✗) | 0.002 | 0.031 (16.49) | 0.028 (14.65) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.024 (-23.11, ✗) | -0.022 (-20.68, ✗) | 0.002 | 0.040 (21.01) | 0.037 (19.63) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.033 (-31.81, ✗) | -0.034 (-33.13, ✗) | 0.002 | 0.033 (17.42) | 0.030 (15.57) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.016 (-14.95, ✗) | -0.014 (-13.70, ✗) | 0.002 | 0.038 (19.81) | 0.037 (19.20) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.008 (-7.69, ✗) | -0.006 (-5.35, ✗) | 0.002 | 0.029 (15.09) | 0.028 (14.75) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.013 (-12.42, ✗) | -0.012 (-11.85, ✗) | 0.002 | 0.028 (14.76) | 0.028 (14.74) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c08_p2_ftgauss_s0 | true | none | +0.001 | -0.033 (-31.77, ✗) | -0.027 (-25.48, ✗) | 0.002 | 0.044 (23.03) | 0.035 (18.21) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | true | none | +0.001 | -0.009 (-8.54, ✗) | -0.006 (-5.72, ✗) | 0.002 | 0.046 (23.60) | 0.026 (13.72) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | true | none | +0.001 | -0.002 (-1.53, ✗) | +0.001 (0.56, ✓) | 0.002 | 0.033 (17.25) | 0.028 (14.64) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | nofill | headline_25/t2 | +0.001 | -0.061 (-57.70, ✗) | -0.059 (-56.36, ✗) | 0.002 | 0.032 (16.35) | 0.028 (14.75) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | nofill | headline_25/both | +0.001 | -0.004 (-4.02, ✗) | -0.000 (-0.35, ✗) | 0.002 | 0.046 (23.89) | 0.045 (23.29) | Urban->Urban 72%, Bare Land->Urban 27%, Agriculture->Urban 1% |
| trained:c08_p2_ftgauss_s1 | nofill | headline_25/t2 | +0.001 | -0.030 (-28.58, ✗) | -0.034 (-32.66, ✗) | 0.002 | 0.036 (18.78) | 0.033 (17.03) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | nofill | headline_25/both | +0.001 | -0.006 (-6.07, ✗) | -0.002 (-2.13, ✗) | 0.002 | 0.043 (22.02) | 0.044 (22.76) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | nofill | headline_25/t2 | +0.001 | -0.004 (-3.44, ✗) | -0.003 (-2.92, ✗) | 0.002 | 0.033 (17.32) | 0.034 (17.84) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | nofill | headline_25/both | +0.001 | -0.007 (-6.30, ✗) | -0.004 (-3.81, ✗) | 0.002 | 0.032 (16.66) | 0.034 (17.54) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | gaussian | headline_25/t2 | +0.001 | -0.044 (-41.75, ✗) | -0.041 (-39.40, ✗) | 0.002 | 0.040 (20.91) | 0.035 (18.02) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | gaussian | headline_25/both | +0.001 | -0.044 (-41.61, ✗) | -0.032 (-30.09, ✗) | 0.002 | 0.043 (22.42) | 0.039 (20.43) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | gaussian | headline_25/t2 | +0.001 | -0.021 (-20.20, ✗) | -0.016 (-15.30, ✗) | 0.002 | 0.039 (20.27) | 0.032 (16.67) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | gaussian | headline_25/both | +0.001 | -0.025 (-24.14, ✗) | -0.017 (-15.72, ✗) | 0.002 | 0.040 (20.89) | 0.035 (18.10) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | gaussian | headline_25/t2 | +0.001 | -0.008 (-7.68, ✗) | -0.005 (-5.19, ✗) | 0.002 | 0.027 (14.11) | 0.026 (13.27) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | gaussian | headline_25/both | +0.001 | -0.003 (-2.92, ✗) | -0.004 (-3.92, ✗) | 0.002 | 0.028 (14.69) | 0.027 (14.11) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.060 (-56.87, ✗) | -0.055 (-51.90, ✗) | 0.002 | 0.032 (16.68) | 0.029 (14.82) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.028 (-26.47, ✗) | -0.024 (-23.16, ✗) | 0.002 | 0.040 (20.58) | 0.037 (19.34) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.033 (-31.74, ✗) | -0.033 (-31.77, ✗) | 0.002 | 0.033 (17.25) | 0.030 (15.31) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.019 (-17.97, ✗) | -0.017 (-16.46, ✗) | 0.002 | 0.037 (19.29) | 0.035 (18.34) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.012 (-11.58, ✗) | -0.009 (-8.91, ✗) | 0.002 | 0.025 (12.87) | 0.024 (12.38) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.014 (-13.40, ✗) | -0.012 (-11.78, ✗) | 0.002 | 0.024 (12.48) | 0.024 (12.31) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.060 (-56.87, ✗) | -0.055 (-52.60, ✗) | 0.002 | 0.032 (16.34) | 0.028 (14.70) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.025 (-23.95, ✗) | -0.023 (-21.89, ✗) | 0.002 | 0.040 (20.48) | 0.038 (19.52) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.032 (-30.29, ✗) | -0.028 (-27.02, ✗) | 0.002 | 0.034 (17.52) | 0.030 (15.62) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.015 (-14.08, ✗) | -0.011 (-10.75, ✗) | 0.002 | 0.038 (19.65) | 0.036 (18.63) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.008 (-7.43, ✗) | -0.005 (-4.52, ✗) | 0.002 | 0.028 (14.70) | 0.028 (14.50) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.011 (-10.64, ✗) | -0.010 (-9.33, ✗) | 0.002 | 0.028 (14.30) | 0.027 (14.24) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.060 (-57.36, ✗) | -0.056 (-53.53, ✗) | 0.002 | 0.032 (16.49) | 0.028 (14.65) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.024 (-22.90, ✗) | -0.022 (-20.46, ✗) | 0.002 | 0.041 (21.01) | 0.038 (19.63) | Urban->Urban 73%, Bare Land->Urban 27%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.033 (-31.66, ✗) | -0.035 (-33.09, ✗) | 0.002 | 0.034 (17.42) | 0.030 (15.57) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.016 (-14.74, ✗) | -0.014 (-13.51, ✗) | 0.002 | 0.038 (19.81) | 0.037 (19.20) | Urban->Urban 96%, Bare Land->Urban 4%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.008 (-7.63, ✗) | -0.006 (-5.33, ✗) | 0.002 | 0.029 (15.06) | 0.028 (14.75) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |
| trained:c08_p2_ftgauss_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.013 (-12.28, ✗) | -0.012 (-11.73, ✗) | 0.002 | 0.028 (14.73) | 0.028 (14.74) | Urban->Urban 98%, Bare Land->Urban 2%, Water->Water 0% |

## Not scored (not held out for that model, or test)
- bengaluru_sarjapur trained:c08_p2_ftgauss_s0: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c08_p2_ftgauss_s1: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c08_p2_ftgauss_s2: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c08_p2_ftgauss_s0: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c08_p2_ftgauss_s1: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c08_p2_ftgauss_s2: train AOI seen by this checkpoint
