# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: trained:c07_p2_stack2_s0, trained:c07_p2_stack2_s1, trained:c07_p2_stack2_s2; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_c07_p2_stack2.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%
- trained:c07_p2_stack2_s0 story_check convention (clf over valid px, DW over its labelled px): clf +0.011 vs DW +0.205
  - trained:c07_p2_stack2_s0 on those t2-only pixels: Urban 61% at t1 -> 62% at t2
- trained:c07_p2_stack2_s1 story_check convention (clf over valid px, DW over its labelled px): clf +0.005 vs DW +0.205
  - trained:c07_p2_stack2_s1 on those t2-only pixels: Urban 63% at t1 -> 63% at t2
- trained:c07_p2_stack2_s2 story_check convention (clf over valid px, DW over its labelled px): clf +0.006 vs DW +0.205
  - trained:c07_p2_stack2_s2 on those t2-only pixels: Urban 57% at t1 -> 58% at t2

Urban share per date, trained:c07_p2_stack2_s0 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 61% | 5% | 9% | 36% |
| 2018-06-02 | 50% | 6% | 60% | 62% | 3% | 44% | 37% |
| 2020-10-02 | 58% | 55% | 64% | 62% | 28% | 45% | 37% |
| 2023-02-01 | 100% | 57% | 62% | 62% | 25% | 30% | 37% |

Urban share per date, trained:c07_p2_stack2_s1 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 63% | 5% | 11% | 38% |
| 2018-06-02 | 50% | 6% | 57% | 60% | 3% | 42% | 36% |
| 2020-10-02 | 58% | 55% | 64% | 62% | 28% | 45% | 38% |
| 2023-02-01 | 100% | 57% | 63% | 63% | 25% | 31% | 39% |

Urban share per date, trained:c07_p2_stack2_s2 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 57% | 5% | 6% | 31% |
| 2018-06-02 | 50% | 6% | 52% | 57% | 3% | 35% | 31% |
| 2020-10-02 | 58% | 55% | 59% | 58% | 28% | 38% | 32% |
| 2023-02-01 | 100% | 57% | 58% | 58% | 25% | 26% | 32% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c07_p2_stack2_s0 | true | none | +0.001 | +0.006 (6.01, ✓) | +0.006 (5.38, ✓) | 0.002 | 0.011 (5.74) | 0.017 (8.77) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | true | none | +0.001 | +0.001 (1.19, ✓) | -0.001 (-1.17, ✗) | 0.002 | 0.013 (6.55) | 0.017 (8.82) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | true | none | +0.001 | +0.001 (1.44, ✓) | +0.000 (0.32, ✓) | 0.002 | 0.007 (3.87) | 0.013 (6.83) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s0 | nofill | headline_25/t2 | +0.001 | +0.006 (6.07, ✓) | +0.008 (8.02, ✓) | 0.002 | 0.011 (5.78) | 0.029 (15.37) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | nofill | headline_25/both | +0.001 | +0.002 (1.69, ✓) | +0.002 (1.47, ✓) | 0.002 | 0.009 (4.66) | 0.024 (12.65) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | nofill | headline_25/t2 | +0.001 | +0.013 (12.75, ✓) | +0.015 (14.65, ✓) | 0.002 | 0.023 (11.96) | 0.032 (16.66) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | nofill | headline_25/both | +0.001 | +0.001 (0.61, ✓) | -0.002 (-1.73, ✗) | 0.002 | 0.019 (9.83) | 0.024 (12.51) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | nofill | headline_25/t2 | +0.001 | +0.001 (1.05, ✓) | +0.000 (0.27, ✓) | 0.002 | 0.007 (3.71) | 0.012 (6.30) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | nofill | headline_25/both | +0.001 | -0.002 (-1.53, ✗) | -0.002 (-1.89, ✗) | 0.002 | 0.006 (3.36) | 0.012 (6.03) | Bare Land->Bare Land 44%, Urban->Urban 34%, Bare Land->Urban 22% |
| trained:c07_p2_stack2_s0 | gaussian | headline_25/t2 | +0.001 | +0.004 (4.12, ✓) | +0.005 (4.75, ✓) | 0.002 | 0.010 (5.41) | 0.022 (11.30) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | gaussian | headline_25/both | +0.001 | +0.001 (1.27, ✓) | +0.001 (0.50, ✓) | 0.002 | 0.010 (5.37) | 0.021 (11.20) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | gaussian | headline_25/t2 | +0.001 | +0.005 (5.13, ✓) | +0.011 (10.16, ✓) | 0.002 | 0.016 (8.27) | 0.028 (14.57) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | gaussian | headline_25/both | +0.001 | -0.008 (-8.02, ✗) | -0.007 (-6.98, ✗) | 0.002 | 0.014 (7.45) | 0.025 (13.08) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | gaussian | headline_25/t2 | +0.001 | +0.001 (0.94, ✓) | +0.000 (0.39, ✓) | 0.002 | 0.007 (3.66) | 0.015 (7.92) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | gaussian | headline_25/both | +0.001 | +0.001 (1.37, ✓) | +0.001 (0.57, ✓) | 0.002 | 0.008 (4.09) | 0.018 (9.42) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 28% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | +0.004 (3.78, ✓) | +0.004 (4.25, ✓) | 0.002 | 0.010 (5.15) | 0.025 (13.04) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.000 (0.18, ✓) | +0.000 (0.15, ✓) | 0.002 | 0.010 (4.99) | 0.024 (12.53) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | +0.005 (5.19, ✓) | +0.009 (8.99, ✓) | 0.002 | 0.016 (8.21) | 0.041 (21.28) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.007 (-7.12, ✗) | -0.008 (-7.61, ✗) | 0.002 | 0.014 (7.16) | 0.034 (17.93) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | +0.001 (0.99, ✓) | -0.000 (-0.11, ✗) | 0.002 | 0.007 (3.67) | 0.015 (7.81) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.001 (-1.18, ✗) | -0.001 (-1.34, ✗) | 0.002 | 0.007 (3.71) | 0.016 (8.40) | Bare Land->Bare Land 44%, Urban->Urban 29%, Bare Land->Urban 26% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | +0.004 (3.99, ✓) | +0.005 (4.42, ✓) | 0.002 | 0.010 (5.20) | 0.025 (13.01) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.000 (0.14, ✓) | +0.000 (0.17, ✓) | 0.002 | 0.010 (5.07) | 0.024 (12.53) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | +0.006 (5.53, ✓) | +0.011 (10.27, ✓) | 0.002 | 0.016 (8.46) | 0.041 (21.28) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.007 (-6.89, ✗) | -0.006 (-6.12, ✗) | 0.002 | 0.014 (7.39) | 0.035 (18.14) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | +0.001 (0.96, ✓) | +0.000 (0.11, ✓) | 0.002 | 0.007 (3.67) | 0.015 (7.85) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.001 (-0.62, ✗) | -0.001 (-0.58, ✗) | 0.002 | 0.007 (3.80) | 0.017 (8.71) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 28% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | +0.004 (4.19, ✓) | +0.005 (4.57, ✓) | 0.002 | 0.010 (5.28) | 0.025 (13.07) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.000 (0.32, ✓) | +0.000 (0.23, ✓) | 0.002 | 0.010 (5.03) | 0.024 (12.42) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | +0.005 (4.86, ✓) | +0.009 (8.22, ✓) | 0.002 | 0.015 (8.07) | 0.037 (19.32) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.007 (-7.13, ✗) | -0.008 (-7.39, ✗) | 0.002 | 0.013 (6.99) | 0.031 (16.11) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | +0.001 (0.98, ✓) | +0.000 (0.14, ✓) | 0.002 | 0.007 (3.67) | 0.015 (7.92) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.002 (-1.45, ✗) | -0.001 (-1.21, ✗) | 0.002 | 0.007 (3.72) | 0.016 (8.53) | Bare Land->Bare Land 44%, Urban->Urban 29%, Bare Land->Urban 27% |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c07_p2_stack2_s0 | true | none | +0.001 | +0.006 (6.01, ✓) | +0.006 (5.38, ✓) | 0.002 | 0.011 (5.74) | 0.017 (8.77) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | true | none | +0.001 | +0.001 (1.20, ✓) | -0.001 (-1.17, ✗) | 0.002 | 0.013 (6.55) | 0.017 (8.82) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | true | none | +0.001 | +0.002 (1.48, ✓) | +0.000 (0.39, ✓) | 0.002 | 0.007 (3.87) | 0.013 (6.83) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s0 | nofill | headline_25/t2 | +0.001 | +0.006 (6.08, ✓) | +0.008 (8.02, ✓) | 0.002 | 0.011 (5.78) | 0.030 (15.36) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | nofill | headline_25/both | +0.001 | +0.002 (1.76, ✓) | +0.002 (1.51, ✓) | 0.002 | 0.009 (4.66) | 0.024 (12.65) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | nofill | headline_25/t2 | +0.001 | +0.013 (12.76, ✓) | +0.015 (14.64, ✓) | 0.002 | 0.023 (11.96) | 0.032 (16.66) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | nofill | headline_25/both | +0.001 | +0.001 (0.69, ✓) | -0.002 (-1.67, ✗) | 0.002 | 0.019 (9.83) | 0.024 (12.51) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | nofill | headline_25/t2 | +0.001 | +0.001 (1.09, ✓) | +0.000 (0.33, ✓) | 0.002 | 0.007 (3.71) | 0.012 (6.30) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | nofill | headline_25/both | +0.001 | -0.002 (-1.48, ✗) | -0.002 (-1.82, ✗) | 0.002 | 0.006 (3.36) | 0.012 (6.03) | Bare Land->Bare Land 44%, Urban->Urban 34%, Bare Land->Urban 22% |
| trained:c07_p2_stack2_s0 | gaussian | headline_25/t2 | +0.001 | +0.004 (4.13, ✓) | +0.005 (4.76, ✓) | 0.002 | 0.010 (5.41) | 0.022 (11.30) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | gaussian | headline_25/both | +0.001 | +0.001 (1.32, ✓) | +0.001 (0.53, ✓) | 0.002 | 0.010 (5.37) | 0.022 (11.19) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | gaussian | headline_25/t2 | +0.001 | +0.005 (5.14, ✓) | +0.011 (10.15, ✓) | 0.002 | 0.016 (8.27) | 0.028 (14.57) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | gaussian | headline_25/both | +0.001 | -0.008 (-7.96, ✗) | -0.007 (-6.91, ✗) | 0.002 | 0.014 (7.45) | 0.025 (13.08) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | gaussian | headline_25/t2 | +0.001 | +0.001 (0.98, ✓) | +0.000 (0.45, ✓) | 0.002 | 0.007 (3.66) | 0.015 (7.92) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | gaussian | headline_25/both | +0.001 | +0.002 (1.43, ✓) | +0.001 (0.63, ✓) | 0.002 | 0.008 (4.09) | 0.018 (9.42) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 28% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | +0.004 (3.78, ✓) | +0.004 (4.25, ✓) | 0.002 | 0.010 (5.15) | 0.025 (13.04) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.000 (0.26, ✓) | +0.000 (0.19, ✓) | 0.002 | 0.010 (4.99) | 0.024 (12.51) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | +0.005 (5.19, ✓) | +0.009 (8.99, ✓) | 0.002 | 0.016 (8.21) | 0.041 (21.28) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.007 (-6.92, ✗) | -0.008 (-7.47, ✗) | 0.002 | 0.014 (7.16) | 0.035 (17.93) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | +0.001 (1.03, ✓) | -0.000 (-0.05, ✗) | 0.002 | 0.007 (3.67) | 0.015 (7.80) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.001 (-1.10, ✗) | -0.001 (-1.25, ✗) | 0.002 | 0.007 (3.71) | 0.016 (8.40) | Bare Land->Bare Land 44%, Urban->Urban 29%, Bare Land->Urban 26% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | +0.004 (4.00, ✓) | +0.005 (4.42, ✓) | 0.002 | 0.010 (5.20) | 0.025 (13.01) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.000 (0.21, ✓) | +0.000 (0.22, ✓) | 0.002 | 0.010 (5.07) | 0.024 (12.52) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | +0.006 (5.54, ✓) | +0.011 (10.27, ✓) | 0.002 | 0.016 (8.46) | 0.041 (21.28) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.007 (-6.74, ✗) | -0.006 (-6.02, ✗) | 0.002 | 0.014 (7.39) | 0.035 (18.14) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | +0.001 (1.00, ✓) | +0.000 (0.17, ✓) | 0.002 | 0.007 (3.67) | 0.015 (7.85) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.001 (-0.56, ✗) | -0.001 (-0.52, ✗) | 0.002 | 0.007 (3.80) | 0.017 (8.71) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 28% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | +0.004 (4.20, ✓) | +0.005 (4.57, ✓) | 0.002 | 0.010 (5.28) | 0.025 (13.06) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.000 (0.41, ✓) | +0.000 (0.27, ✓) | 0.002 | 0.010 (5.03) | 0.024 (12.41) | Urban->Urban 57%, Bare Land->Bare Land 34%, Bare Land->Urban 8% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | +0.005 (4.87, ✓) | +0.009 (8.21, ✓) | 0.002 | 0.016 (8.07) | 0.037 (19.32) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.007 (-6.91, ✗) | -0.008 (-7.25, ✗) | 0.002 | 0.013 (6.99) | 0.031 (16.11) | Urban->Urban 62%, Bare Land->Bare Land 19%, Bare Land->Urban 18% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | +0.001 (1.02, ✓) | +0.000 (0.21, ✓) | 0.002 | 0.007 (3.67) | 0.015 (7.91) | Bare Land->Bare Land 44%, Urban->Urban 28%, Bare Land->Urban 27% |
| trained:c07_p2_stack2_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.001 (-1.36, ✗) | -0.001 (-1.14, ✗) | 0.002 | 0.007 (3.72) | 0.016 (8.53) | Bare Land->Bare Land 44%, Urban->Urban 29%, Bare Land->Urban 27% |

## Not scored (not held out for that model, or test)
- bengaluru_sarjapur trained:c07_p2_stack2_s0: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c07_p2_stack2_s1: train AOI seen by this checkpoint
- bengaluru_sarjapur trained:c07_p2_stack2_s2: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c07_p2_stack2_s0: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c07_p2_stack2_s1: train AOI seen by this checkpoint
- chimakurthy_quarry trained:c07_p2_stack2_s2: train AOI seen by this checkpoint
