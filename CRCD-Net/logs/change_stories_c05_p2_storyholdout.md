# Known-story change table (held-out AOIs only; agreement with Dynamic World, not accuracy)
models: trained:c05_p2_storyholdout_s0, trained:c05_p2_storyholdout_s1, trained:c05_p2_storyholdout_s2; fills: gaussian, fusion:r2_d5_w64_early__l1_ssim__refine_s0, fusion:r2_d5_w64_early__l1_ssim__refine_s1, fusion:r2_d5_w64_early__l1_ssim__refine_s2; thresholds: logs/change_thresholds_c05_p2_storyholdout.json
Δ = class-fraction change t2 - t1 on pixels valid and DW-labelled at both dates. gross = area of the change type (urban_gain / forest_loss). ratio = classifier / DW. sign ✓ = same sign as DW.

## bengaluru_sarjapur: Urban + (train AOI), 2019-02-01 -> 2024-02-01, change type urban_gain
- DW coverage per date (labelled / no data, share of valid px): 2019-02-01 74% / 0%, 2020-10-02 78% / 0%, 2022-06-02 74% / 0%, 2024-02-01 81% / 0%
- 15% of pixels are DW-labelled at 2024-02-01 but not at 2019-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 85%, Forest 11%, Agriculture 3%
- trained:c05_p2_storyholdout_s0 story_check convention (clf over valid px, DW over its labelled px): clf +0.164 vs DW +0.072
  - trained:c05_p2_storyholdout_s0 on those t2-only pixels: Urban 52% at t1 -> 91% at t2
- trained:c05_p2_storyholdout_s1 story_check convention (clf over valid px, DW over its labelled px): clf +0.146 vs DW +0.072
  - trained:c05_p2_storyholdout_s1 on those t2-only pixels: Urban 61% at t1 -> 92% at t2
- trained:c05_p2_storyholdout_s2 story_check convention (clf over valid px, DW over its labelled px): clf +0.148 vs DW +0.072
  - trained:c05_p2_storyholdout_s2 on those t2-only pixels: Urban 55% at t1 -> 91% at t2

Urban share per date, trained:c05_p2_storyholdout_s0 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2019-02-01 | 0% | - | - | 52% | 84% | 82% | 73% |
| 2020-10-02 | 57% | 71% | 86% | 85% | 81% | 88% | 86% |
| 2022-06-02 | 55% | 75% | 88% | 85% | 83% | 89% | 84% |
| 2024-02-01 | 100% | 85% | 91% | 91% | 91% | 93% | 89% |

Urban share per date, trained:c05_p2_storyholdout_s1 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2019-02-01 | 0% | - | - | 61% | 84% | 84% | 76% |
| 2020-10-02 | 57% | 71% | 82% | 82% | 81% | 86% | 84% |
| 2022-06-02 | 55% | 75% | 89% | 88% | 83% | 90% | 86% |
| 2024-02-01 | 100% | 85% | 92% | 92% | 91% | 94% | 90% |

Urban share per date, trained:c05_p2_storyholdout_s2 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2019-02-01 | 0% | - | - | 55% | 84% | 83% | 74% |
| 2020-10-02 | 57% | 71% | 82% | 83% | 81% | 86% | 84% |
| 2022-06-02 | 55% | 75% | 86% | 84% | 83% | 89% | 84% |
| 2024-02-01 | 100% | 85% | 91% | 91% | 91% | 93% | 89% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c05_p2_storyholdout_s0 | true | none | +0.025 | +0.059 (2.41, ✓) | +0.087 (3.56, ✓) | 0.027 | 0.062 (2.30) | 0.041 (1.52) | Agriculture->Urban 41%, Forest->Urban 39%, Urban->Urban 11% |
| trained:c05_p2_storyholdout_s1 | true | none | +0.025 | +0.057 (2.31, ✓) | +0.082 (3.34, ✓) | 0.027 | 0.059 (2.17) | 0.026 (0.95) | Agriculture->Urban 40%, Forest->Urban 32%, Urban->Urban 21% |
| trained:c05_p2_storyholdout_s2 | true | none | +0.025 | +0.056 (2.28, ✓) | +0.079 (3.21, ✓) | 0.027 | 0.060 (2.21) | 0.036 (1.35) | Forest->Urban 41%, Agriculture->Urban 32%, Urban->Urban 17% |
| trained:c05_p2_storyholdout_s0 | nofill | headline_25/t2 | +0.025 | +0.046 (1.87, ✓) | +0.048 (1.95, ✓) | 0.027 | 0.057 (2.12) | 0.071 (2.62) | Agriculture->Urban 36%, Forest->Urban 34%, Urban->Urban 11% |
| trained:c05_p2_storyholdout_s0 | nofill | headline_25/both | +0.025 | +0.118 (4.82, ✓) | +0.124 (5.06, ✓) | 0.027 | 0.125 (4.64) | 0.161 (5.97) | Agriculture->Urban 37%, Forest->Urban 33%, Urban->Urban 11% |
| trained:c05_p2_storyholdout_s1 | nofill | headline_25/t2 | +0.025 | -0.008 (-0.32, ✗) | -0.005 (-0.22, ✗) | 0.027 | 0.051 (1.90) | 0.043 (1.58) | Agriculture->Urban 32%, Forest->Urban 28%, Urban->Urban 18% |
| trained:c05_p2_storyholdout_s1 | nofill | headline_25/both | +0.025 | +0.128 (5.22, ✓) | +0.130 (5.32, ✓) | 0.027 | 0.161 (5.97) | 0.156 (5.77) | Agriculture->Urban 32%, Forest->Urban 29%, Urban->Urban 18% |
| trained:c05_p2_storyholdout_s2 | nofill | headline_25/t2 | +0.025 | +0.027 (1.10, ✓) | +0.008 (0.33, ✓) | 0.027 | 0.056 (2.08) | 0.047 (1.73) | Forest->Urban 36%, Agriculture->Urban 28%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s2 | nofill | headline_25/both | +0.025 | +0.137 (5.59, ✓) | +0.119 (4.85, ✓) | 0.027 | 0.151 (5.60) | 0.149 (5.50) | Forest->Urban 35%, Agriculture->Urban 28%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s0 | gaussian | headline_25/t2 | +0.025 | -0.027 (-1.10, ✗) | -0.007 (-0.27, ✗) | 0.027 | 0.045 (1.66) | 0.057 (2.12) | Agriculture->Urban 33%, Forest->Urban 32%, Urban->Urban 8% |
| trained:c05_p2_storyholdout_s0 | gaussian | headline_25/both | +0.025 | +0.103 (4.19, ✓) | +0.103 (4.22, ✓) | 0.027 | 0.146 (5.39) | 0.162 (5.99) | Agriculture->Urban 34%, Forest->Urban 32%, Agriculture->Agriculture 10% |
| trained:c05_p2_storyholdout_s1 | gaussian | headline_25/t2 | +0.025 | -0.091 (-3.73, ✗) | -0.061 (-2.51, ✗) | 0.027 | 0.040 (1.47) | 0.052 (1.94) | Forest->Urban 28%, Agriculture->Urban 26%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s1 | gaussian | headline_25/both | +0.025 | +0.074 (3.01, ✓) | +0.091 (3.73, ✓) | 0.027 | 0.150 (5.53) | 0.167 (6.19) | Forest->Urban 28%, Agriculture->Urban 27%, Urban->Urban 15% |
| trained:c05_p2_storyholdout_s2 | gaussian | headline_25/t2 | +0.025 | -0.095 (-3.87, ✗) | -0.077 (-3.14, ✗) | 0.027 | 0.045 (1.65) | 0.048 (1.79) | Forest->Urban 35%, Agriculture->Urban 26%, Urban->Urban 14% |
| trained:c05_p2_storyholdout_s2 | gaussian | headline_25/both | +0.025 | +0.059 (2.41, ✓) | +0.065 (2.66, ✓) | 0.027 | 0.155 (5.74) | 0.164 (6.08) | Forest->Urban 36%, Agriculture->Urban 28%, Urban->Urban 12% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.032 (-1.32, ✗) | -0.008 (-0.33, ✗) | 0.027 | 0.042 (1.57) | 0.057 (2.12) | Agriculture->Urban 33%, Forest->Urban 32%, Agriculture->Agriculture 8% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.100 (4.07, ✓) | +0.103 (4.22, ✓) | 0.027 | 0.140 (5.18) | 0.159 (5.90) | Agriculture->Urban 33%, Forest->Urban 32%, Agriculture->Agriculture 11% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.086 (-3.51, ✗) | -0.054 (-2.22, ✗) | 0.027 | 0.039 (1.45) | 0.054 (1.98) | Forest->Urban 28%, Agriculture->Urban 28%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.088 (3.59, ✓) | +0.106 (4.32, ✓) | 0.027 | 0.157 (5.79) | 0.176 (6.52) | Agriculture->Urban 28%, Forest->Urban 28%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.094 (-3.83, ✗) | -0.068 (-2.78, ✗) | 0.027 | 0.043 (1.61) | 0.050 (1.86) | Forest->Urban 35%, Agriculture->Urban 26%, Urban->Urban 13% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.071 (2.89, ✓) | +0.087 (3.53, ✓) | 0.027 | 0.153 (5.67) | 0.167 (6.17) | Forest->Urban 35%, Agriculture->Urban 27%, Urban->Urban 12% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.031 (-1.28, ✗) | -0.008 (-0.31, ✗) | 0.027 | 0.043 (1.58) | 0.056 (2.06) | Agriculture->Urban 33%, Forest->Urban 32%, Agriculture->Agriculture 8% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.100 (4.08, ✓) | +0.103 (4.21, ✓) | 0.027 | 0.141 (5.21) | 0.158 (5.86) | Agriculture->Urban 33%, Forest->Urban 32%, Agriculture->Agriculture 11% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.088 (-3.57, ✗) | -0.055 (-2.25, ✗) | 0.027 | 0.039 (1.44) | 0.054 (1.98) | Forest->Urban 28%, Agriculture->Urban 28%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.084 (3.42, ✓) | +0.103 (4.18, ✓) | 0.027 | 0.153 (5.67) | 0.174 (6.45) | Agriculture->Urban 28%, Forest->Urban 28%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.089 (-3.62, ✗) | -0.066 (-2.68, ✗) | 0.027 | 0.043 (1.61) | 0.050 (1.86) | Forest->Urban 35%, Agriculture->Urban 26%, Urban->Urban 13% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.068 (2.79, ✓) | +0.082 (3.34, ✓) | 0.027 | 0.149 (5.52) | 0.161 (5.97) | Forest->Urban 35%, Agriculture->Urban 27%, Urban->Urban 12% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.041 (-1.67, ✗) | -0.012 (-0.50, ✗) | 0.027 | 0.042 (1.54) | 0.056 (2.06) | Agriculture->Urban 33%, Forest->Urban 32%, Agriculture->Agriculture 8% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.093 (3.79, ✓) | +0.101 (4.14, ✓) | 0.027 | 0.139 (5.14) | 0.157 (5.79) | Agriculture->Urban 33%, Forest->Urban 32%, Agriculture->Agriculture 11% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.089 (-3.62, ✗) | -0.055 (-2.25, ✗) | 0.027 | 0.039 (1.43) | 0.062 (2.31) | Forest->Urban 28%, Agriculture->Urban 28%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.085 (3.45, ✓) | +0.105 (4.30, ✓) | 0.027 | 0.155 (5.74) | 0.189 (7.00) | Agriculture->Urban 28%, Forest->Urban 28%, Urban->Urban 16% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | +0.025 | -0.091 (-3.72, ✗) | -0.066 (-2.67, ✗) | 0.027 | 0.043 (1.61) | 0.049 (1.82) | Forest->Urban 35%, Agriculture->Urban 26%, Urban->Urban 13% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | +0.025 | +0.075 (3.07, ✓) | +0.090 (3.68, ✓) | 0.027 | 0.156 (5.76) | 0.167 (6.18) | Forest->Urban 35%, Agriculture->Urban 27%, Urban->Urban 12% |

## chimakurthy_quarry: Forest - (train AOI), 2018-02-03 -> 2023-01-28, change type forest_loss
- DW coverage per date (labelled / no data, share of valid px): 2018-02-03 67% / 0%, 2019-10-03 63% / 0%, 2021-05-31 48% / 28%, 2023-01-28 71% / 0%
- 20% of pixels are DW-labelled at 2023-01-28 but not at 2018-02-03: story_check counts them in the t2 fraction only. DW at t2 there: Agriculture 57%, Forest 31%, Urban 8%
- trained:c05_p2_storyholdout_s0 story_check convention (clf over valid px, DW over its labelled px): clf -0.036 vs DW -0.162
  - trained:c05_p2_storyholdout_s0 on those t2-only pixels: Forest 24% at t1 -> 21% at t2
- trained:c05_p2_storyholdout_s1 story_check convention (clf over valid px, DW over its labelled px): clf -0.164 vs DW -0.162
  - trained:c05_p2_storyholdout_s1 on those t2-only pixels: Forest 40% at t1 -> 24% at t2
- trained:c05_p2_storyholdout_s2 story_check convention (clf over valid px, DW over its labelled px): clf -0.006 vs DW -0.162
  - trained:c05_p2_storyholdout_s2 on those t2-only pixels: Forest 19% at t1 -> 24% at t2

Forest share per date, trained:c05_p2_storyholdout_s0 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2018-02-03 | 0% | - | - | 24% | 50% | 34% | 29% |
| 2019-10-03 | 57% | 58% | 5% | 5% | 61% | 10% | 8% |
| 2021-05-31 | 46% | 26% | 1% | 1% | 27% | 2% | 2% |
| 2023-01-28 | 100% | 31% | 21% | 21% | 34% | 28% | 26% |

Forest share per date, trained:c05_p2_storyholdout_s1 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2018-02-03 | 0% | - | - | 40% | 50% | 53% | 46% |
| 2019-10-03 | 57% | 58% | 31% | 22% | 61% | 42% | 30% |
| 2021-05-31 | 46% | 26% | 4% | 4% | 27% | 7% | 7% |
| 2023-01-28 | 100% | 31% | 24% | 24% | 34% | 32% | 29% |

Forest share per date, trained:c05_p2_storyholdout_s2 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2018-02-03 | 0% | - | - | 19% | 50% | 37% | 29% |
| 2019-10-03 | 57% | 58% | 30% | 21% | 61% | 41% | 30% |
| 2021-05-31 | 46% | 26% | 3% | 3% | 27% | 6% | 6% |
| 2023-01-28 | 100% | 31% | 24% | 24% | 34% | 31% | 29% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c05_p2_storyholdout_s0 | true | none | -0.150 | -0.046 (0.31, ✓) | -0.054 (0.36, ✓) | 0.234 | 0.184 (0.79) | 0.322 (1.37) | Forest->Agriculture 41%, Agriculture->Agriculture 39%, Forest->Forest 9% |
| trained:c05_p2_storyholdout_s1 | true | none | -0.150 | -0.200 (1.33, ✓) | -0.097 (0.65, ✓) | 0.234 | 0.279 (1.19) | 0.305 (1.30) | Forest->Agriculture 62%, Agriculture->Agriculture 16%, Forest->Forest 14% |
| trained:c05_p2_storyholdout_s2 | true | none | -0.150 | -0.038 (0.25, ✓) | -0.005 (0.03, ✓) | 0.234 | 0.162 (0.69) | 0.112 (0.48) | Forest->Agriculture 45%, Agriculture->Agriculture 34%, Forest->Forest 11% |
| trained:c05_p2_storyholdout_s0 | nofill | headline_25/t2 | -0.150 | +0.019 (-0.13, ✗) | -0.018 (0.12, ✓) | 0.234 | 0.155 (0.66) | 0.294 (1.26) | Agriculture->Agriculture 34%, Forest->Agriculture 33%, Forest->Forest 17% |
| trained:c05_p2_storyholdout_s0 | nofill | headline_25/both | -0.150 | -0.095 (0.63, ✓) | -0.079 (0.52, ✓) | 0.234 | 0.240 (1.03) | 0.401 (1.71) | Forest->Agriculture 39%, Agriculture->Agriculture 28%, Forest->Forest 20% |
| trained:c05_p2_storyholdout_s1 | nofill | headline_25/t2 | -0.150 | -0.099 (0.65, ✓) | -0.039 (0.26, ✓) | 0.234 | 0.226 (0.97) | 0.291 (1.24) | Forest->Agriculture 46%, Forest->Forest 30%, Agriculture->Agriculture 13% |
| trained:c05_p2_storyholdout_s1 | nofill | headline_25/both | -0.150 | -0.202 (1.34, ✓) | -0.099 (0.66, ✓) | 0.234 | 0.308 (1.32) | 0.372 (1.59) | Forest->Agriculture 47%, Forest->Forest 31%, Agriculture->Agriculture 12% |
| trained:c05_p2_storyholdout_s2 | nofill | headline_25/t2 | -0.150 | -0.031 (0.21, ✓) | -0.001 (0.00, ✓) | 0.234 | 0.162 (0.69) | 0.118 (0.50) | Forest->Agriculture 40%, Agriculture->Agriculture 32%, Forest->Forest 16% |
| trained:c05_p2_storyholdout_s2 | nofill | headline_25/both | -0.150 | -0.040 (0.27, ✓) | -0.024 (0.16, ✓) | 0.234 | 0.169 (0.72) | 0.132 (0.56) | Agriculture->Agriculture 37%, Forest->Agriculture 35%, Forest->Forest 16% |
| trained:c05_p2_storyholdout_s0 | gaussian | headline_25/t2 | -0.150 | -0.068 (0.45, ✓) | -0.060 (0.40, ✓) | 0.234 | 0.197 (0.84) | 0.355 (1.52) | Forest->Agriculture 42%, Agriculture->Agriculture 38%, Forest->Forest 7% |
| trained:c05_p2_storyholdout_s0 | gaussian | headline_25/both | -0.150 | -0.063 (0.42, ✓) | -0.072 (0.48, ✓) | 0.234 | 0.191 (0.82) | 0.385 (1.65) | Agriculture->Agriculture 44%, Forest->Agriculture 35%, Forest->Forest 7% |
| trained:c05_p2_storyholdout_s1 | gaussian | headline_25/t2 | -0.150 | -0.109 (0.72, ✓) | -0.041 (0.27, ✓) | 0.234 | 0.229 (0.98) | 0.302 (1.29) | Forest->Agriculture 48%, Forest->Forest 27%, Agriculture->Agriculture 13% |
| trained:c05_p2_storyholdout_s1 | gaussian | headline_25/both | -0.150 | -0.220 (1.46, ✓) | -0.107 (0.71, ✓) | 0.234 | 0.325 (1.39) | 0.397 (1.70) | Forest->Agriculture 50%, Forest->Forest 28%, Agriculture->Agriculture 11% |
| trained:c05_p2_storyholdout_s2 | gaussian | headline_25/t2 | -0.150 | -0.112 (0.74, ✓) | -0.038 (0.25, ✓) | 0.234 | 0.219 (0.94) | 0.148 (0.63) | Forest->Agriculture 47%, Agriculture->Agriculture 34%, Forest->Forest 9% |
| trained:c05_p2_storyholdout_s2 | gaussian | headline_25/both | -0.150 | -0.086 (0.57, ✓) | -0.048 (0.32, ✓) | 0.234 | 0.198 (0.84) | 0.139 (0.59) | Agriculture->Agriculture 44%, Forest->Agriculture 36%, Forest->Forest 9% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.041 (0.28, ✓) | -0.039 (0.26, ✓) | 0.234 | 0.184 (0.79) | 0.328 (1.40) | Forest->Agriculture 41%, Agriculture->Agriculture 37%, Forest->Forest 9% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.068 (0.45, ✓) | -0.063 (0.42, ✓) | 0.234 | 0.201 (0.86) | 0.381 (1.63) | Forest->Agriculture 41%, Agriculture->Agriculture 37%, Forest->Forest 9% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.099 (0.66, ✓) | -0.025 (0.17, ✓) | 0.234 | 0.225 (0.96) | 0.323 (1.38) | Forest->Agriculture 48%, Forest->Forest 27%, Agriculture->Agriculture 13% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.214 (1.42, ✓) | -0.097 (0.64, ✓) | 0.234 | 0.322 (1.38) | 0.426 (1.82) | Forest->Agriculture 51%, Forest->Forest 29%, Agriculture->Agriculture 10% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.066 (0.44, ✓) | -0.014 (0.10, ✓) | 0.234 | 0.181 (0.77) | 0.288 (1.23) | Forest->Agriculture 46%, Agriculture->Agriculture 34%, Forest->Forest 10% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.074 (0.49, ✓) | -0.036 (0.24, ✓) | 0.234 | 0.189 (0.81) | 0.372 (1.59) | Forest->Agriculture 46%, Agriculture->Agriculture 33%, Forest->Forest 10% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.050 (0.33, ✓) | -0.045 (0.30, ✓) | 0.234 | 0.188 (0.80) | 0.322 (1.38) | Forest->Agriculture 41%, Agriculture->Agriculture 38%, Forest->Forest 8% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.065 (0.43, ✓) | -0.065 (0.43, ✓) | 0.234 | 0.197 (0.84) | 0.375 (1.60) | Forest->Agriculture 40%, Agriculture->Agriculture 39%, Forest->Forest 9% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.106 (0.71, ✓) | -0.031 (0.21, ✓) | 0.234 | 0.229 (0.98) | 0.284 (1.21) | Forest->Agriculture 49%, Forest->Forest 26%, Agriculture->Agriculture 13% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.215 (1.43, ✓) | -0.097 (0.64, ✓) | 0.234 | 0.322 (1.37) | 0.384 (1.64) | Forest->Agriculture 52%, Forest->Forest 28%, Agriculture->Agriculture 10% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.069 (0.46, ✓) | -0.019 (0.13, ✓) | 0.234 | 0.181 (0.77) | 0.095 (0.40) | Forest->Agriculture 46%, Agriculture->Agriculture 34%, Forest->Forest 10% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.074 (0.49, ✓) | -0.037 (0.25, ✓) | 0.234 | 0.187 (0.80) | 0.085 (0.36) | Forest->Agriculture 46%, Agriculture->Agriculture 33%, Forest->Forest 9% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.051 (0.34, ✓) | -0.046 (0.31, ✓) | 0.234 | 0.188 (0.80) | 0.324 (1.38) | Forest->Agriculture 41%, Agriculture->Agriculture 38%, Forest->Forest 8% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.055 (0.36, ✓) | -0.060 (0.40, ✓) | 0.234 | 0.188 (0.80) | 0.364 (1.56) | Agriculture->Agriculture 41%, Forest->Agriculture 38%, Forest->Forest 8% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.106 (0.71, ✓) | -0.030 (0.20, ✓) | 0.234 | 0.230 (0.98) | 0.320 (1.37) | Forest->Agriculture 50%, Forest->Forest 26%, Agriculture->Agriculture 13% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.217 (1.44, ✓) | -0.096 (0.64, ✓) | 0.234 | 0.326 (1.39) | 0.419 (1.79) | Forest->Agriculture 52%, Forest->Forest 27%, Agriculture->Agriculture 11% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/t2 | -0.150 | -0.067 (0.44, ✓) | -0.017 (0.11, ✓) | 0.234 | 0.180 (0.77) | 0.312 (1.34) | Forest->Agriculture 46%, Agriculture->Agriculture 34%, Forest->Forest 10% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 (fusion trained on this AOI) | headline_25/both | -0.150 | -0.066 (0.44, ✓) | -0.034 (0.22, ✓) | 0.234 | 0.180 (0.77) | 0.388 (1.66) | Forest->Agriculture 44%, Agriculture->Agriculture 36%, Forest->Forest 9% |

## dubai_islands_v2: Urban + (val AOI), 2016-02-01 -> 2023-02-01, change type urban_gain
- train AOIs overlapping this AOI: ['custom_25p2900_55p3400', 'custom_25p3333_55p2681'] (1.1% of scored pixels); 'outside_train' rows exclude them
- DW coverage per date (labelled / no data, share of valid px): 2016-02-01 53% / 43%, 2018-06-02 46% / 40%, 2020-10-02 45% / 40%, 2023-02-01 86% / 0%
- 35% of pixels are DW-labelled at 2023-02-01 but not at 2016-02-01: story_check counts them in the t2 fraction only. DW at t2 there: Urban 57%, Water 24%, Bare Land 19%
- trained:c05_p2_storyholdout_s0 story_check convention (clf over valid px, DW over its labelled px): clf +0.024 vs DW +0.205
  - trained:c05_p2_storyholdout_s0 on those t2-only pixels: Urban 65% at t1 -> 68% at t2
- trained:c05_p2_storyholdout_s1 story_check convention (clf over valid px, DW over its labelled px): clf +0.039 vs DW +0.205
  - trained:c05_p2_storyholdout_s1 on those t2-only pixels: Urban 67% at t1 -> 72% at t2
- trained:c05_p2_storyholdout_s2 story_check convention (clf over valid px, DW over its labelled px): clf -0.008 vs DW +0.205
  - trained:c05_p2_storyholdout_s2 on those t2-only pixels: Urban 68% at t1 -> 68% at t2

Urban share per date, trained:c05_p2_storyholdout_s0 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 65% | 5% | 14% | 40% |
| 2018-06-02 | 50% | 6% | 66% | 65% | 3% | 51% | 41% |
| 2020-10-02 | 58% | 55% | 72% | 67% | 28% | 53% | 42% |
| 2023-02-01 | 100% | 57% | 68% | 68% | 25% | 35% | 43% |

Urban share per date, trained:c05_p2_storyholdout_s1 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 67% | 5% | 19% | 44% |
| 2018-06-02 | 50% | 6% | 79% | 76% | 3% | 65% | 57% |
| 2020-10-02 | 58% | 55% | 76% | 71% | 28% | 59% | 49% |
| 2023-02-01 | 100% | 57% | 72% | 72% | 25% | 40% | 47% |

Urban share per date, trained:c05_p2_storyholdout_s2 (true optical). X = pixels DW labels at t2 but not t1; 'same px' = only the pixels DW labels at that date
| date | DW labels X | X: DW | X: clf same px | X: clf all | AOI: DW | AOI: clf same px | AOI: clf all valid |
|---|---|---|---|---|---|---|---|
| 2016-02-01 | 0% | - | - | 68% | 5% | 20% | 45% |
| 2018-06-02 | 50% | 6% | 76% | 74% | 3% | 62% | 52% |
| 2020-10-02 | 58% | 55% | 73% | 68% | 28% | 55% | 45% |
| 2023-02-01 | 100% | 57% | 68% | 68% | 25% | 36% | 44% |

### region: all
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c05_p2_storyholdout_s0 | true | none | +0.001 | -0.005 (-4.71, ✗) | -0.002 (-2.26, ✗) | 0.002 | 0.041 (21.44) | 0.019 (9.71) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s1 | true | none | +0.001 | +0.015 (14.52, ✓) | +0.011 (10.23, ✓) | 0.002 | 0.067 (34.89) | 0.019 (10.17) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | true | none | +0.001 | -0.034 (-32.49, ✗) | -0.028 (-27.06, ✗) | 0.002 | 0.047 (24.39) | 0.026 (13.69) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s0 | nofill | headline_25/t2 | +0.001 | -0.020 (-19.16, ✗) | -0.029 (-27.80, ✗) | 0.002 | 0.031 (16.32) | 0.027 (14.03) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | nofill | headline_25/both | +0.001 | +0.002 (1.68, ✓) | +0.003 (2.42, ✓) | 0.002 | 0.039 (20.25) | 0.045 (23.36) | Urban->Urban 93%, Bare Land->Urban 6%, Forest->Urban 1% |
| trained:c05_p2_storyholdout_s1 | nofill | headline_25/t2 | +0.001 | -0.036 (-34.72, ✗) | -0.033 (-31.74, ✗) | 0.002 | 0.041 (21.40) | 0.022 (11.57) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | nofill | headline_25/both | +0.001 | +0.012 (11.51, ✓) | +0.012 (11.06, ✓) | 0.002 | 0.061 (32.01) | 0.042 (21.77) | Urban->Urban 92%, Agriculture->Urban 7%, Forest->Urban 1% |
| trained:c05_p2_storyholdout_s2 | nofill | headline_25/t2 | +0.001 | -0.063 (-60.14, ✗) | -0.062 (-59.79, ✗) | 0.002 | 0.036 (18.74) | 0.024 (12.83) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | nofill | headline_25/both | +0.001 | -0.000 (-0.04, ✗) | -0.001 (-0.69, ✗) | 0.002 | 0.051 (26.96) | 0.042 (22.24) | Urban->Urban 65%, Bare Land->Urban 34%, Forest->Urban 1% |
| trained:c05_p2_storyholdout_s0 | gaussian | headline_25/t2 | +0.001 | -0.023 (-22.59, ✗) | -0.028 (-26.97, ✗) | 0.002 | 0.027 (14.34) | 0.023 (12.08) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | gaussian | headline_25/both | +0.001 | -0.001 (-0.99, ✗) | -0.004 (-4.02, ✗) | 0.002 | 0.035 (18.08) | 0.037 (19.33) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Water 0% |
| trained:c05_p2_storyholdout_s1 | gaussian | headline_25/t2 | +0.001 | -0.037 (-35.83, ✗) | -0.031 (-29.67, ✗) | 0.002 | 0.040 (20.76) | 0.031 (16.40) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | gaussian | headline_25/both | +0.001 | +0.012 (11.37, ✓) | +0.007 (6.50, ✓) | 0.002 | 0.061 (31.80) | 0.051 (26.77) | Urban->Urban 93%, Agriculture->Urban 7%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s2 | gaussian | headline_25/t2 | +0.001 | -0.043 (-41.53, ✗) | -0.037 (-35.60, ✗) | 0.002 | 0.046 (23.87) | 0.041 (21.54) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | gaussian | headline_25/both | +0.001 | -0.024 (-22.60, ✗) | -0.020 (-19.20, ✗) | 0.002 | 0.053 (27.78) | 0.049 (25.72) | Urban->Urban 66%, Bare Land->Urban 34%, Water->Water 0% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.024 (-22.97, ✗) | -0.027 (-26.27, ✗) | 0.002 | 0.027 (14.28) | 0.023 (11.97) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.001 (-0.87, ✗) | -0.007 (-6.62, ✗) | 0.002 | 0.035 (18.14) | 0.036 (18.62) | Urban->Urban 93%, Bare Land->Urban 6%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.039 (-37.58, ✗) | -0.034 (-32.31, ✗) | 0.002 | 0.038 (19.74) | 0.030 (15.88) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.011 (11.02, ✓) | +0.005 (5.11, ✓) | 0.002 | 0.059 (31.09) | 0.051 (26.91) | Urban->Urban 92%, Agriculture->Urban 8%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.062 (-59.69, ✗) | -0.058 (-55.58, ✗) | 0.002 | 0.036 (18.69) | 0.032 (16.96) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.007 (-7.07, ✗) | -0.008 (-7.80, ✗) | 0.002 | 0.050 (26.12) | 0.049 (25.85) | Urban->Urban 65%, Bare Land->Urban 34%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.024 (-22.81, ✗) | -0.028 (-26.95, ✗) | 0.002 | 0.027 (14.38) | 0.022 (11.78) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.001 (-0.89, ✗) | -0.008 (-7.68, ✗) | 0.002 | 0.035 (18.26) | 0.035 (18.56) | Urban->Urban 93%, Bare Land->Urban 6%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.039 (-37.10, ✗) | -0.033 (-31.84, ✗) | 0.002 | 0.038 (20.04) | 0.031 (16.33) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.011 (10.23, ✓) | +0.006 (6.04, ✓) | 0.002 | 0.059 (31.05) | 0.052 (27.11) | Urban->Urban 92%, Agriculture->Urban 8%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.063 (-60.25, ✗) | -0.058 (-56.04, ✗) | 0.002 | 0.035 (18.23) | 0.031 (16.50) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.008 (-8.08, ✗) | -0.009 (-8.54, ✗) | 0.002 | 0.048 (25.40) | 0.048 (25.28) | Urban->Urban 65%, Bare Land->Urban 34%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.024 (-23.51, ✗) | -0.028 (-27.28, ✗) | 0.002 | 0.027 (14.01) | 0.022 (11.58) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.001 (0.61, ✓) | -0.005 (-5.23, ✗) | 0.002 | 0.035 (18.26) | 0.036 (18.95) | Urban->Urban 93%, Bare Land->Urban 6%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.040 (-38.06, ✗) | -0.034 (-32.39, ✗) | 0.002 | 0.037 (19.56) | 0.037 (19.14) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.011 (10.98, ✓) | +0.007 (6.51, ✓) | 0.002 | 0.059 (31.04) | 0.059 (31.12) | Urban->Urban 92%, Agriculture->Urban 8%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.063 (-60.25, ✗) | -0.059 (-56.55, ✗) | 0.002 | 0.035 (18.44) | 0.031 (16.32) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.006 (-5.86, ✗) | -0.006 (-5.77, ✗) | 0.002 | 0.050 (26.19) | 0.049 (25.70) | Urban->Urban 65%, Bare Land->Urban 34%, Agriculture->Urban 1% |

### region: outside_train
| model | pipeline | clouds | DW Δ | argmax Δ (ratio, sign) | soft Δ (ratio, sign) | DW gross | argmax gross (ratio) | calibrated gross (ratio) | DW change -> clf (t1->t2, top 3) |
|---|---|---|---|---|---|---|---|---|---|
| trained:c05_p2_storyholdout_s0 | true | none | +0.001 | -0.005 (-4.67, ✗) | -0.002 (-2.26, ✗) | 0.002 | 0.041 (21.44) | 0.019 (9.71) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s1 | true | none | +0.001 | +0.015 (14.60, ✓) | +0.011 (10.29, ✓) | 0.002 | 0.067 (34.89) | 0.020 (10.17) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | true | none | +0.001 | -0.035 (-33.03, ✗) | -0.029 (-27.12, ✗) | 0.002 | 0.046 (24.04) | 0.026 (13.69) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s0 | nofill | headline_25/t2 | +0.001 | -0.020 (-19.11, ✗) | -0.029 (-27.78, ✗) | 0.002 | 0.032 (16.32) | 0.027 (14.03) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | nofill | headline_25/both | +0.001 | +0.002 (1.64, ✓) | +0.002 (2.18, ✓) | 0.002 | 0.039 (20.23) | 0.045 (23.32) | Urban->Urban 93%, Bare Land->Urban 6%, Forest->Urban 1% |
| trained:c05_p2_storyholdout_s1 | nofill | headline_25/t2 | +0.001 | -0.036 (-34.64, ✗) | -0.033 (-31.67, ✗) | 0.002 | 0.041 (21.40) | 0.022 (11.57) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | nofill | headline_25/both | +0.001 | +0.012 (11.43, ✓) | +0.011 (10.79, ✓) | 0.002 | 0.062 (31.97) | 0.042 (21.72) | Urban->Urban 92%, Agriculture->Urban 7%, Forest->Urban 1% |
| trained:c05_p2_storyholdout_s2 | nofill | headline_25/t2 | +0.001 | -0.064 (-60.91, ✗) | -0.063 (-59.92, ✗) | 0.002 | 0.035 (18.26) | 0.025 (12.83) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | nofill | headline_25/both | +0.001 | -0.001 (-0.93, ✗) | -0.001 (-1.29, ✗) | 0.002 | 0.051 (26.45) | 0.043 (22.19) | Urban->Urban 65%, Bare Land->Urban 34%, Forest->Urban 1% |
| trained:c05_p2_storyholdout_s0 | gaussian | headline_25/t2 | +0.001 | -0.024 (-22.55, ✗) | -0.028 (-26.97, ✗) | 0.002 | 0.028 (14.34) | 0.023 (12.08) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | gaussian | headline_25/both | +0.001 | -0.001 (-0.76, ✗) | -0.004 (-3.88, ✗) | 0.002 | 0.035 (18.08) | 0.037 (19.33) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Water 0% |
| trained:c05_p2_storyholdout_s1 | gaussian | headline_25/t2 | +0.001 | -0.038 (-35.75, ✗) | -0.031 (-29.61, ✗) | 0.002 | 0.040 (20.76) | 0.032 (16.40) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | gaussian | headline_25/both | +0.001 | +0.012 (11.59, ✓) | +0.007 (6.57, ✓) | 0.002 | 0.061 (31.80) | 0.052 (26.77) | Urban->Urban 93%, Agriculture->Urban 7%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s2 | gaussian | headline_25/t2 | +0.001 | -0.044 (-42.06, ✗) | -0.037 (-35.65, ✗) | 0.002 | 0.045 (23.52) | 0.042 (21.54) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | gaussian | headline_25/both | +0.001 | -0.024 (-22.99, ✗) | -0.020 (-19.16, ✗) | 0.002 | 0.053 (27.43) | 0.050 (25.72) | Urban->Urban 66%, Bare Land->Urban 34%, Water->Water 0% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.024 (-22.92, ✗) | -0.028 (-26.27, ✗) | 0.002 | 0.028 (14.28) | 0.023 (11.97) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.001 (-0.65, ✗) | -0.007 (-6.53, ✗) | 0.002 | 0.035 (18.13) | 0.036 (18.58) | Urban->Urban 93%, Bare Land->Urban 6%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.039 (-37.49, ✗) | -0.034 (-32.25, ✗) | 0.002 | 0.038 (19.74) | 0.031 (15.88) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | +0.012 (11.04, ✓) | +0.005 (5.00, ✓) | 0.002 | 0.060 (30.99) | 0.052 (26.75) | Urban->Urban 92%, Agriculture->Urban 8%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/t2 | +0.001 | -0.063 (-60.23, ✗) | -0.059 (-55.62, ✗) | 0.002 | 0.035 (18.34) | 0.033 (16.96) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s0 | headline_25/both | +0.001 | -0.008 (-7.68, ✗) | -0.008 (-8.05, ✗) | 0.002 | 0.050 (25.68) | 0.050 (25.69) | Urban->Urban 65%, Bare Land->Urban 34%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.024 (-22.77, ✗) | -0.028 (-26.95, ✗) | 0.002 | 0.028 (14.38) | 0.023 (11.78) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.001 (-0.66, ✗) | -0.008 (-7.51, ✗) | 0.002 | 0.035 (18.26) | 0.036 (18.56) | Urban->Urban 93%, Bare Land->Urban 6%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.039 (-37.02, ✗) | -0.033 (-31.78, ✗) | 0.002 | 0.039 (20.04) | 0.032 (16.33) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | +0.011 (10.45, ✓) | +0.006 (6.15, ✓) | 0.002 | 0.060 (31.05) | 0.052 (27.09) | Urban->Urban 92%, Agriculture->Urban 8%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/t2 | +0.001 | -0.064 (-60.79, ✗) | -0.059 (-56.08, ✗) | 0.002 | 0.035 (17.88) | 0.032 (16.50) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s1 | headline_25/both | +0.001 | -0.009 (-8.47, ✗) | -0.009 (-8.45, ✗) | 0.002 | 0.048 (25.05) | 0.049 (25.28) | Urban->Urban 65%, Bare Land->Urban 34%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.025 (-23.46, ✗) | -0.029 (-27.28, ✗) | 0.002 | 0.027 (14.01) | 0.022 (11.58) | Urban->Urban 94%, Bare Land->Urban 6%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s0 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.001 (0.84, ✓) | -0.005 (-5.08, ✗) | 0.002 | 0.035 (18.26) | 0.037 (18.95) | Urban->Urban 93%, Bare Land->Urban 6%, Agriculture->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.040 (-37.98, ✗) | -0.034 (-32.33, ✗) | 0.002 | 0.038 (19.56) | 0.037 (19.14) | Urban->Urban 92%, Agriculture->Urban 7%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s1 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | +0.012 (11.12, ✓) | +0.007 (6.60, ✓) | 0.002 | 0.060 (31.00) | 0.060 (31.06) | Urban->Urban 92%, Agriculture->Urban 8%, Water->Urban 0% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/t2 | +0.001 | -0.064 (-60.78, ✗) | -0.060 (-56.60, ✗) | 0.002 | 0.035 (18.10) | 0.032 (16.32) | Urban->Urban 65%, Bare Land->Urban 34%, Water->Urban 1% |
| trained:c05_p2_storyholdout_s2 | fusion:r2_d5_w64_early__l1_ssim__refine_s2 | headline_25/both | +0.001 | -0.007 (-6.25, ✗) | -0.006 (-5.76, ✗) | 0.002 | 0.050 (25.85) | 0.050 (25.69) | Urban->Urban 65%, Bare Land->Urban 34%, Agriculture->Urban 1% |
