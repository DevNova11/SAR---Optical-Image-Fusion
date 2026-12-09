# LORO fus_s2 (fusion), 6 folds, 31 held-out AOIs
Level headline_25. Missing folds: none. Weak labels (Dynamic World) / synthetic clouds, not ground truth.

| region | AOIs | scenes | model PSNR | Gauss PSNR | gain | model SSIM | Gauss SSIM | gain | RMSE | SAM | mIoU model fill | Gauss fill | no fill | true opt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gulf | 4 | 10 | 19.73 | 19.65 | +0.08 | 0.373 | 0.336 | +0.037 | 0.0782 | 9.01 | 0.584 | 0.554 | 0.480 | 0.814 |
| northwest | 4 | 16 | 22.10 | 22.61 | -0.51 | 0.523 | 0.512 | +0.011 | 0.0408 | 5.10 | 0.248 | 0.251 | 0.201 | 0.424 |
| east_coast | 7 | 28 | 23.64 | 23.11 | +0.54 | 0.608 | 0.589 | +0.019 | 0.0337 | 7.24 | 0.484 | 0.471 | 0.480 | 0.519 |
| deccan_south | 6 | 22 | 22.40 | 21.88 | +0.52 | 0.401 | 0.364 | +0.037 | 0.0394 | 7.15 | 0.360 | 0.338 | 0.413 | 0.625 |
| western_ghats | 7 | 27 | 24.17 | 23.84 | +0.34 | 0.498 | 0.464 | +0.034 | 0.0373 | 6.68 | 0.348 | 0.321 | 0.449 | 0.751 |
| tn_coast | 3 | 12 | 21.94 | 21.46 | +0.48 | 0.447 | 0.417 | +0.030 | 0.0411 | 8.10 | 0.155 | 0.119 | 0.265 | 0.455 |
| **mean ± std over folds** | | | 22.33 ± 1.55 | 22.09 ± 1.47 | +0.24 ± 0.41 | 0.475 ± 0.086 | 0.447 ± 0.095 | +0.028 ± 0.011 | 0.0451 ± 0.0165 | 7.21 ± 1.32 | 0.363 ± 0.155 | 0.342 ± 0.155 | 0.381 ± 0.119 | 0.598 ± 0.160 |
| **pooled (115 scenes)** | 31 | | 22.80 | 22.50 | +0.29 | 0.493 | 0.466 | +0.028 | 0.0413 | 7.04 | 0.497 | 0.493 | 0.446 | 0.715 |

PSNR gain over the Gaussian fill per cloud level (fold rows):
| region | headline_25 | low_10 | medium_30 | high_60 |
|---|---|---|---|---|
| gulf | +0.08 | -0.73 | -0.10 | +0.21 |
| northwest | -0.51 | -0.90 | -0.28 | -0.18 |
| east_coast | +0.54 | +0.38 | +0.40 | +0.56 |
| deccan_south | +0.52 | +0.49 | +0.38 | +0.63 |
| western_ghats | +0.34 | +0.24 | +0.43 | +0.64 |
| tn_coast | +0.48 | +0.25 | +0.54 | +0.46 |

## Paired bootstrap preview (evaluation/stats.py, AOI clusters = all held-out AOIs)
### LORO fus_s2, all held-out AOIs pooled (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.2949 | [+0.1279, +0.4455] | [+0.0188, +0.5301] | 0.0392 | 0.274 | 0.0466 | 87% | +0.34 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0275 | [+0.0230, +0.0321] | [+0.0190, +0.0365] | 0.0002 | 0.0018 | 2e-05 | 90% | +1.09 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0131 | [+0.0103, +0.0159] | [+0.0078, +0.0178] | 0.0002 | 0.0018 | 5e-05 | 90% | +0.85 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0041 | [-0.0072, +0.0155] | [-0.0124, +0.0242] | 0.539 | 1 | 0.149 | 61% | +0.27 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0085 | [-0.0032, +0.0220] | [-0.0095, +0.0293] | 0.335 | 1 | 0.0152 | 59% | +0.45 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0104 | [-0.0261, +0.0044] | [-0.0363, +0.0127] | 0.41 | 1 | 0.18 | 32% | -0.27 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0017 | [-0.0177, +0.0137] | [-0.0232, +0.0195] | 0.954 | 1 | 0.449 | 46% | +0.16 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0119 | [-0.0189, +0.0465] | [-0.0345, +0.0742] | 0.574 | 1 | 0.984 | 9% | -0.00 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0120 | [-0.0084, +0.0335] | [-0.0237, +0.0614] | 0.391 | 1 | 0.114 | 61% | +0.34 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
