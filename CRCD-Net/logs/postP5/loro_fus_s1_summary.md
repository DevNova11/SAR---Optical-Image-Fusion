# LORO fus_s1 (fusion), 6 folds, 31 held-out AOIs
Level headline_25. Missing folds: none. Weak labels (Dynamic World) / synthetic clouds, not ground truth.

| region | AOIs | scenes | model PSNR | Gauss PSNR | gain | model SSIM | Gauss SSIM | gain | RMSE | SAM | mIoU model fill | Gauss fill | no fill | true opt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gulf | 4 | 10 | 19.51 | 19.65 | -0.14 | 0.378 | 0.336 | +0.043 | 0.0792 | 9.72 | 0.581 | 0.554 | 0.480 | 0.814 |
| northwest | 4 | 16 | 21.47 | 22.61 | -1.14 | 0.508 | 0.512 | -0.004 | 0.0439 | 5.21 | 0.228 | 0.251 | 0.201 | 0.424 |
| east_coast | 7 | 28 | 23.54 | 23.11 | +0.43 | 0.608 | 0.589 | +0.019 | 0.0342 | 7.27 | 0.492 | 0.471 | 0.480 | 0.519 |
| deccan_south | 6 | 22 | 22.23 | 21.88 | +0.35 | 0.397 | 0.364 | +0.034 | 0.0401 | 7.12 | 0.354 | 0.338 | 0.413 | 0.625 |
| western_ghats | 7 | 27 | 24.32 | 23.84 | +0.48 | 0.503 | 0.464 | +0.039 | 0.0368 | 6.52 | 0.375 | 0.321 | 0.449 | 0.751 |
| tn_coast | 3 | 12 | 21.96 | 21.46 | +0.51 | 0.447 | 0.417 | +0.030 | 0.0410 | 8.05 | 0.160 | 0.119 | 0.265 | 0.455 |
| **mean ± std over folds** | | | 22.17 ± 1.68 | 22.09 ± 1.47 | +0.08 ± 0.65 | 0.474 ± 0.085 | 0.447 ± 0.095 | +0.027 ± 0.017 | 0.0459 ± 0.0167 | 7.32 ± 1.51 | 0.365 ± 0.157 | 0.342 ± 0.155 | 0.381 ± 0.119 | 0.598 ± 0.160 |
| **pooled (115 scenes)** | 31 | | 22.67 | 22.50 | +0.17 | 0.492 | 0.466 | +0.027 | 0.0419 | 7.07 | 0.487 | 0.493 | 0.446 | 0.715 |

PSNR gain over the Gaussian fill per cloud level (fold rows):
| region | headline_25 | low_10 | medium_30 | high_60 |
|---|---|---|---|---|
| gulf | -0.14 | -1.29 | -0.49 | -0.20 |
| northwest | -1.14 | -1.41 | -1.13 | -0.98 |
| east_coast | +0.43 | +0.22 | +0.31 | +0.50 |
| deccan_south | +0.35 | +0.35 | +0.31 | +0.65 |
| western_ghats | +0.48 | +0.33 | +0.47 | +0.71 |
| tn_coast | +0.51 | +0.22 | +0.59 | +0.58 |

## Paired bootstrap preview (evaluation/stats.py, AOI clusters = all held-out AOIs)
### LORO fus_s1, all held-out AOIs pooled (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1664 | [-0.0538, +0.3552] | [-0.2291, +0.4489] | 0.332 | 1 | 0.487 | 77% | +0.15 | **noise** |
| model vs gaussian_fill [ssim] | +0.0265 | [+0.0208, +0.0320] | [+0.0155, +0.0373] | 0.0002 | 0.0018 | 2e-05 | 90% | +0.86 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0117 | [+0.0074, +0.0155] | [+0.0032, +0.0182] | 0.0096 | 0.0768 | 0.00316 | 87% | +0.52 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | -0.0057 | [-0.0197, +0.0066] | [-0.0286, +0.0112] | 0.508 | 1 | 0.177 | 55% | +0.25 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0014 | [-0.0103, +0.0148] | [-0.0158, +0.0226] | 0.887 | 1 | 0.303 | 48% | +0.22 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0013 | [-0.0159, +0.0148] | [-0.0257, +0.0278] | 0.906 | 1 | 0.623 | 43% | +0.10 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0066 | [-0.0232, +0.0096] | [-0.0307, +0.0163] | 0.684 | 1 | 0.489 | 54% | +0.15 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0373 | [-0.0771, -0.0022] | [-0.1126, +0.0112] | 0.09 | 0.63 | 0.83 | 17% | +0.05 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0153 | [-0.0163, +0.0429] | [-0.0470, +0.0548] | 0.437 | 1 | 0.134 | 61% | +0.32 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
