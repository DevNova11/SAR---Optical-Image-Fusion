# LORO v2_s2 (fusion), 6 folds, 31 held-out AOIs
Level headline_25. Missing folds: none. Weak labels (Dynamic World) / synthetic clouds, not ground truth.

| region | AOIs | scenes | model PSNR | Gauss PSNR | gain | model SSIM | Gauss SSIM | gain | RMSE | SAM | mIoU model fill | Gauss fill | no fill | true opt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gulf | 4 | 10 | 19.39 | 19.65 | -0.27 | 0.385 | 0.336 | +0.050 | 0.0794 | 10.00 | 0.585 | 0.554 | 0.480 | 0.814 |
| northwest | 4 | 16 | 22.46 | 22.61 | -0.15 | 0.521 | 0.512 | +0.009 | 0.0392 | 4.53 | 0.237 | 0.251 | 0.201 | 0.424 |
| east_coast | 7 | 28 | 23.55 | 23.11 | +0.45 | 0.609 | 0.589 | +0.021 | 0.0342 | 7.28 | 0.480 | 0.471 | 0.480 | 0.519 |
| deccan_south | 6 | 22 | 22.27 | 21.88 | +0.39 | 0.402 | 0.364 | +0.038 | 0.0399 | 7.14 | 0.364 | 0.338 | 0.413 | 0.625 |
| western_ghats | 7 | 27 | 24.30 | 23.84 | +0.46 | 0.502 | 0.464 | +0.038 | 0.0367 | 6.56 | 0.378 | 0.321 | 0.449 | 0.751 |
| tn_coast | 3 | 12 | 21.80 | 21.46 | +0.34 | 0.445 | 0.417 | +0.028 | 0.0419 | 8.15 | 0.162 | 0.119 | 0.265 | 0.455 |
| **mean ± std over folds** | | | 22.29 ± 1.69 | 22.09 ± 1.47 | +0.20 ± 0.33 | 0.477 ± 0.084 | 0.447 ± 0.095 | +0.031 ± 0.015 | 0.0452 ± 0.0170 | 7.28 ± 1.80 | 0.368 ± 0.155 | 0.342 ± 0.155 | 0.381 ± 0.119 | 0.598 ± 0.160 |
| **pooled (115 scenes)** | 31 | | 22.79 | 22.50 | +0.28 | 0.496 | 0.466 | +0.030 | 0.0413 | 7.03 | 0.500 | 0.493 | 0.446 | 0.715 |

PSNR gain over the Gaussian fill per cloud level (fold rows):
| region | headline_25 | low_10 | medium_30 | high_60 |
|---|---|---|---|---|
| gulf | -0.27 | -1.23 | -0.26 | +0.01 |
| northwest | -0.15 | -0.17 | -0.12 | -0.20 |
| east_coast | +0.45 | +0.40 | +0.38 | +0.48 |
| deccan_south | +0.39 | +0.50 | +0.20 | +0.25 |
| western_ghats | +0.46 | +0.30 | +0.42 | +0.55 |
| tn_coast | +0.34 | +0.32 | +0.42 | +0.28 |

## Paired bootstrap preview (evaluation/stats.py, AOI clusters = all held-out AOIs)
### LORO v2_s2, all held-out AOIs pooled (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.2835 | [+0.1574, +0.3912] | [+0.0922, +0.4341] | 0.0068 | 0.0476 | 0.0423 | 90% | +0.44 | **real** |
| model vs gaussian_fill [ssim] | +0.0297 | [+0.0248, +0.0347] | [+0.0208, +0.0394] | 0.0002 | 0.0018 | 2e-05 | 90% | +1.09 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0146 | [+0.0115, +0.0177] | [+0.0090, +0.0199] | 0.0002 | 0.0018 | 4e-05 | 90% | +0.86 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0075 | [-0.0029, +0.0192] | [-0.0043, +0.0203] | 0.196 | 0.782 | 0.0535 | 55% | +0.36 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0035 | [-0.0072, +0.0159] | [-0.0110, +0.0209] | 0.648 | 1 | 0.134 | 48% | +0.30 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0124 | [-0.0291, +0.0037] | [-0.0403, +0.0127] | 0.487 | 1 | 0.527 | 36% | -0.12 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0106 | [-0.0004, +0.0224] | [-0.0027, +0.0267] | 0.12 | 0.599 | 0.0585 | 62% | +0.37 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0021 | [-0.0264, +0.0325] | [-0.0152, +0.0461] | 0.808 | 1 | 0.497 | 9% | +0.19 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0335 | [+0.0096, +0.0651] | [-0.0033, +0.0699] | 0.0778 | 0.467 | 0.0551 | 65% | +0.40 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
