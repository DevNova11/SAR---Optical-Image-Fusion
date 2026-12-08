# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: trained:classifier_dw, rule; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_shipped.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## bengaluru_sarjapur: Urban + (train AOI), 2019-02-01 -> 2024-02-01, change type urban_gain
- DW coverage per date (labelled / no data, share of valid px): 2019-02-01 74% / 0%, 2020-10-02 78% / 0%, 2022-06-02 74% / 0%, 2024-02-01 81% / 0%
- 15% of pixels are DW-labelled at 2024-02-01 but not at 2019-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 85%, Forest 11%, Agriculture 3%
- rule story_check convention (clf over valid px, DW over its labelled px): clf +0.177 vs DW +0.072
  - rule on those t2-only pixels: Urban 23% at t1 -> 60% at t2

Urban share per date, rule (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2019-02-01 | 0% | - | - | 23% | 84% | 67% | 55% |
| 2020-10-02 | 57% | 71% | 69% | 66% | 81% | 83% | 78% |
| 2022-06-02 | 55% | 75% | 76% | 72% | 83% | 88% | 80% |
| 2024-02-01 | 100% | 85% | 60% | 60% | 91% | 82% | 72% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| rule | true | none | +0.025 | +0.144 (5.88, ✓) | +0.113 (4.62, ✓) | 0.027 | 0.155 (5.75) | 0.222 (8.20) | Agriculture->Urban 58%, Agriculture->Agriculture 20%, Urban->Urban 9% |
| rule | gaussian | headline_25/t2 | +0.025 | +0.148 (6.04, ✓) | +0.111 (4.53, ✓) | 0.027 | 0.162 (5.99) | 0.149 (5.52) | Agriculture->Urban 58%, Agriculture->Agriculture 20%, Urban->Urban 7% |
| rule | gaussian | headline_25/both | +0.025 | +0.154 (6.27, ✓) | +0.111 (4.54, ✓) | 0.027 | 0.168 (6.23) | 0.151 (5.57) | Agriculture->Urban 59%, Agriculture->Agriculture 20%, Urban->Urban 8% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | +0.025 | +0.117 (4.77, ✓) | +0.103 (4.19, ✓) | 0.027 | 0.138 (5.10) | 0.124 (4.59) | Agriculture->Urban 54%, Agriculture->Agriculture 24%, Urban->Urban 7% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.146 (5.94, ✓) | +0.113 (4.60, ✓) | 0.027 | 0.163 (6.04) | 0.149 (5.51) | Agriculture->Urban 55%, Agriculture->Agriculture 25%, Urban->Urban 7% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | +0.025 | +0.125 (5.10, ✓) | +0.106 (4.34, ✓) | 0.027 | 0.142 (5.27) | 0.096 (3.56) | Agriculture->Urban 54%, Agriculture->Agriculture 24%, Urban->Urban 7% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.148 (6.05, ✓) | +0.114 (4.63, ✓) | 0.027 | 0.163 (6.05) | 0.116 (4.29) | Agriculture->Urban 55%, Agriculture->Agriculture 24%, Urban->Urban 7% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | +0.025 | +0.119 (4.85, ✓) | +0.103 (4.21, ✓) | 0.027 | 0.139 (5.13) | 0.124 (4.59) | Agriculture->Urban 54%, Agriculture->Agriculture 25%, Urban->Urban 7% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.149 (6.08, ✓) | +0.114 (4.67, ✓) | 0.027 | 0.166 (6.14) | 0.153 (5.65) | Agriculture->Urban 54%, Agriculture->Agriculture 25%, Urban->Urban 7% |

## chimakurthy_quarry: Forest - (train AOI), 2018-02-03 -> 2023-01-28, change type forest_loss
- DW coverage per date (labelled / no data, share of valid px): 2018-02-03 67% / 0%, 2019-10-03 63% / 0%, 2021-05-31 48% / 28%, 2023-01-28 71% / 0%
- 20% of pixels are DW-labelled at 2023-01-28 but not at 2018-02-03: story_check counts them in the t2 fraction only. DW at t2 there: Agriculture 57%, Forest 31%, Urban 8%
- rule story_check convention (clf over valid px, DW over its labelled px): clf +0.029 vs DW -0.162
  - rule on those t2-only pixels: Forest 22% at t1 -> 33% at t2

Forest share per date, rule (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2018-02-03 | 0% | - | - | 22% | 50% | 45% | 36% |
| 2019-10-03 | 57% | 58% | 73% | 63% | 61% | 73% | 65% |
| 2021-05-31 | 46% | 26% | 21% | 21% | 27% | 27% | 27% |
| 2023-01-28 | 100% | 31% | 33% | 33% | 34% | 40% | 39% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| rule | true | none | -0.150 | -0.028 (0.19, ✓) | -0.020 (0.13, ✓) | 0.234 | 0.168 (0.72) | 0.117 (0.50) | Forest->Agriculture 43%, Agriculture->Agriculture 22%, Forest->Forest 19% |
| rule | gaussian | headline_25/t2 | -0.150 | -0.154 (1.03, ✓) | -0.054 (0.36, ✓) | 0.234 | 0.267 (1.14) | 0.180 (0.77) | Forest->Agriculture 48%, Agriculture->Agriculture 24%, Forest->Forest 14% |
| rule | gaussian | headline_25/both | -0.150 | -0.132 (0.87, ✓) | -0.047 (0.31, ✓) | 0.234 | 0.262 (1.12) | 0.161 (0.69) | Forest->Agriculture 45%, Agriculture->Agriculture 26%, Forest->Forest 12% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.039 (0.26, ✓) | -0.031 (0.21, ✓) | 0.234 | 0.173 (0.74) | 0.115 (0.49) | Forest->Agriculture 43%, Agriculture->Agriculture 23%, Forest->Forest 18% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.047 (0.31, ✓) | -0.033 (0.22, ✓) | 0.234 | 0.192 (0.82) | 0.117 (0.50) | Forest->Agriculture 46%, Agriculture->Agriculture 20%, Forest->Forest 20% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.044 (0.29, ✓) | -0.035 (0.23, ✓) | 0.234 | 0.175 (0.75) | 0.126 (0.54) | Forest->Agriculture 44%, Agriculture->Agriculture 23%, Forest->Forest 17% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.051 (0.34, ✓) | -0.035 (0.23, ✓) | 0.234 | 0.193 (0.82) | 0.128 (0.55) | Forest->Agriculture 47%, Agriculture->Agriculture 20%, Forest->Forest 19% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.043 (0.28, ✓) | -0.034 (0.22, ✓) | 0.234 | 0.173 (0.74) | 0.125 (0.53) | Forest->Agriculture 44%, Agriculture->Agriculture 23%, Forest->Forest 18% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.045 (0.30, ✓) | -0.033 (0.22, ✓) | 0.234 | 0.188 (0.80) | 0.121 (0.52) | Forest->Agriculture 46%, Agriculture->Agriculture 21%, Forest->Forest 19% |

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%
- trained:classifier_dw story_check convention (clf over valid px, DW over its labelled px): clf +0.021 vs DW +0.205
  - trained:classifier_dw on those t2-only pixels: Urban 59% at t1 -> 60% at t2
- rule story_check convention (clf over valid px, DW over its labelled px): clf +0.009 vs DW +0.205
  - rule on those t2-only pixels: Urban 60% at t1 -> 60% at t2

Urban share per date, trained:classifier_dw (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 59% | 5% | 8% | 33% |
| 2018-06-02 | 50% | 6% | 58% | 60% | 3% | 43% | 35% |
| 2020-10-02 | 58% | 55% | 64% | 61% | 28% | 43% | 35% |
| 2023-02-01 | 100% | 57% | 60% | 60% | 25% | 28% | 35% |

Urban share per date, rule (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 60% | 5% | 13% | 36% |
| 2018-06-02 | 50% | 6% | 55% | 57% | 3% | 40% | 33% |
| 2020-10-02 | 58% | 55% | 64% | 59% | 28% | 46% | 36% |
| 2023-02-01 | 100% | 57% | 60% | 60% | 25% | 31% | 37% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:classifier_dw | true | none | +0.001 | -0.001 (-1.34, ✗) | -0.001 (-1.05, ✗) | 0.002 | 0.016 (8.54) | 0.007 (3.61) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| rule | true | none | +0.001 | -0.002 (-1.48, ✗) | -0.006 (-5.68, ✗) | 0.002 | 0.026 (13.77) | 0.034 (17.93) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| trained:classifier_dw | nofill | headline_25/t2 | +0.001 | -0.001 (-1.33, ✗) | -0.010 (-9.52, ✗) | 0.002 | 0.017 (8.70) | 0.013 (7.04) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | nofill | headline_25/both | +0.001 | -0.005 (-4.35, ✗) | -0.002 (-2.20, ✗) | 0.002 | 0.018 (9.22) | 0.015 (8.05) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | gaussian | headline_25/t2 | +0.001 | -0.006 (-5.81, ✗) | -0.008 (-8.09, ✗) | 0.002 | 0.012 (6.30) | 0.011 (5.84) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | gaussian | headline_25/both | +0.001 | -0.007 (-6.93, ✗) | -0.008 (-7.68, ✗) | 0.002 | 0.012 (6.48) | 0.012 (6.13) | Urban->Urban 61%, Bare Land->Urban 36%, Urban->Water 3% |
| rule | gaussian | headline_25/t2 | +0.001 | -0.001 (-0.88, ✗) | -0.004 (-4.04, ✗) | 0.002 | 0.027 (14.07) | 0.031 (16.08) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| rule | gaussian | headline_25/both | +0.001 | -0.002 (-2.32, ✗) | -0.008 (-8.10, ✗) | 0.002 | 0.027 (14.12) | 0.030 (15.97) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.006 (-5.75, ✗) | -0.010 (-10.02, ✗) | 0.002 | 0.012 (6.33) | 0.011 (5.86) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.008 (-7.72, ✗) | -0.009 (-8.35, ✗) | 0.002 | 0.013 (6.61) | 0.012 (6.30) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.002 (-1.87, ✗) | -0.005 (-4.44, ✗) | 0.002 | 0.026 (13.59) | 0.029 (15.03) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.002 (1.89, ✓) | -0.006 (-5.87, ✗) | 0.002 | 0.028 (14.59) | 0.029 (15.37) | Urban->Urban 46%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.006 (-5.30, ✗) | -0.010 (-9.25, ✗) | 0.002 | 0.012 (6.54) | 0.012 (6.10) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.008 (-7.77, ✗) | -0.008 (-7.64, ✗) | 0.002 | 0.013 (6.76) | 0.012 (6.51) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.001 (-1.17, ✗) | -0.004 (-4.27, ✗) | 0.002 | 0.027 (13.94) | 0.027 (14.27) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.002 (1.99, ✓) | -0.006 (-5.69, ✗) | 0.002 | 0.028 (14.83) | 0.028 (14.59) | Urban->Urban 47%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.006 (-5.64, ✗) | -0.011 (-10.87, ✗) | 0.002 | 0.012 (6.39) | 0.011 (5.93) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.007 (-6.71, ✗) | -0.009 (-8.41, ✗) | 0.002 | 0.013 (6.71) | 0.012 (6.37) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.002 (-1.65, ✗) | -0.004 (-4.28, ✗) | 0.002 | 0.026 (13.70) | 0.029 (15.10) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.002 (2.40, ✓) | -0.005 (-5.21, ✗) | 0.002 | 0.028 (14.69) | 0.030 (15.50) | Urban->Urban 46%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:classifier_dw | true | none | +0.001 | -0.001 (-1.34, ✗) | -0.001 (-1.04, ✗) | 0.002 | 0.016 (8.54) | 0.007 (3.61) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| rule | true | none | +0.001 | -0.001 (-1.15, ✗) | -0.005 (-5.19, ✗) | 0.002 | 0.027 (13.75) | 0.035 (17.92) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| trained:classifier_dw | nofill | headline_25/t2 | +0.001 | -0.001 (-1.33, ✗) | -0.010 (-9.52, ✗) | 0.002 | 0.017 (8.70) | 0.014 (7.04) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | nofill | headline_25/both | +0.001 | -0.005 (-4.45, ✗) | -0.003 (-2.58, ✗) | 0.002 | 0.018 (9.17) | 0.015 (7.98) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | gaussian | headline_25/t2 | +0.001 | -0.006 (-5.81, ✗) | -0.008 (-8.08, ✗) | 0.002 | 0.012 (6.30) | 0.011 (5.84) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | gaussian | headline_25/both | +0.001 | -0.007 (-6.70, ✗) | -0.008 (-7.45, ✗) | 0.002 | 0.013 (6.48) | 0.012 (6.13) | Urban->Urban 61%, Bare Land->Urban 36%, Urban->Water 3% |
| rule | gaussian | headline_25/t2 | +0.001 | -0.001 (-0.55, ✗) | -0.004 (-3.56, ✗) | 0.002 | 0.027 (14.05) | 0.031 (16.08) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| rule | gaussian | headline_25/both | +0.001 | -0.002 (-1.89, ✗) | -0.008 (-7.58, ✗) | 0.002 | 0.027 (14.12) | 0.031 (15.97) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.006 (-5.75, ✗) | -0.011 (-10.01, ✗) | 0.002 | 0.012 (6.33) | 0.011 (5.86) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.008 (-7.49, ✗) | -0.009 (-8.09, ✗) | 0.002 | 0.013 (6.61) | 0.012 (6.30) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.002 (-1.54, ✗) | -0.004 (-3.95, ✗) | 0.002 | 0.026 (13.58) | 0.029 (15.03) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.002 (2.21, ✓) | -0.006 (-5.42, ✗) | 0.002 | 0.028 (14.56) | 0.030 (15.37) | Urban->Urban 46%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.006 (-5.30, ✗) | -0.010 (-9.24, ✗) | 0.002 | 0.013 (6.54) | 0.012 (6.10) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.008 (-7.54, ✗) | -0.008 (-7.37, ✗) | 0.002 | 0.013 (6.76) | 0.013 (6.51) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.001 (-0.84, ✗) | -0.004 (-3.79, ✗) | 0.002 | 0.027 (13.92) | 0.028 (14.27) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.003 (2.40, ✓) | -0.005 (-5.19, ✗) | 0.002 | 0.029 (14.83) | 0.028 (14.59) | Urban->Urban 47%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.006 (-5.64, ✗) | -0.011 (-10.86, ✗) | 0.002 | 0.012 (6.39) | 0.011 (5.93) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| trained:classifier_dw | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.007 (-6.47, ✗) | -0.009 (-8.14, ✗) | 0.002 | 0.013 (6.71) | 0.012 (6.37) | Urban->Urban 61%, Bare Land->Urban 35%, Urban->Water 3% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.001 (-1.32, ✗) | -0.004 (-3.80, ✗) | 0.002 | 0.026 (13.69) | 0.029 (15.10) | Urban->Urban 48%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |
| rule | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.003 (2.79, ✓) | -0.005 (-4.72, ✗) | 0.002 | 0.028 (14.69) | 0.030 (15.50) | Urban->Urban 46%, Bare Land->Urban 26%, Bare Land->Bare Land 21% |

## Not scored (not held out for that model, or test)
- bengaluru_sarjapur trained:classifier_dw: train AOI seen by this checkpoint
- chimakurthy_quarry trained:classifier_dw: train AOI seen by this checkpoint
