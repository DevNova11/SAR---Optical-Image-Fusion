# LORO v2_s1 (fusion), 6 folds, 31 held-out AOIs
Level headline_25. Missing folds: none. Weak labels (Dynamic World) / synthetic clouds, not ground truth.

| region | AOIs | scenes | model PSNR | Gauss PSNR | gain | model SSIM | Gauss SSIM | gain | RMSE | SAM | mIoU model fill | Gauss fill | no fill | true opt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gulf | 4 | 10 | 19.85 | 19.65 | +0.20 | 0.385 | 0.336 | +0.050 | 0.0770 | 8.68 | 0.587 | 0.554 | 0.480 | 0.814 |
| northwest | 4 | 16 | 21.85 | 22.61 | -0.76 | 0.512 | 0.512 | -0.000 | 0.0417 | 4.73 | 0.239 | 0.251 | 0.201 | 0.424 |
| east_coast | 7 | 28 | 23.51 | 23.11 | +0.41 | 0.605 | 0.589 | +0.016 | 0.0343 | 7.37 | 0.479 | 0.471 | 0.480 | 0.519 |
| deccan_south | 6 | 22 | 22.28 | 21.88 | +0.40 | 0.403 | 0.364 | +0.039 | 0.0397 | 7.23 | 0.374 | 0.338 | 0.413 | 0.625 |
| western_ghats | 7 | 27 | 24.08 | 23.84 | +0.24 | 0.505 | 0.464 | +0.041 | 0.0374 | 6.64 | 0.384 | 0.321 | 0.449 | 0.751 |
| tn_coast | 3 | 12 | 21.90 | 21.46 | +0.44 | 0.448 | 0.417 | +0.031 | 0.0413 | 8.06 | 0.160 | 0.119 | 0.265 | 0.455 |
| **mean ± std over folds** | | | 22.25 ± 1.48 | 22.09 ± 1.47 | +0.16 ± 0.46 | 0.476 ± 0.081 | 0.447 ± 0.095 | +0.029 ± 0.018 | 0.0452 ± 0.0158 | 7.12 ± 1.36 | 0.370 ± 0.155 | 0.342 ± 0.155 | 0.381 ± 0.119 | 0.598 ± 0.160 |
| **pooled (115 scenes)** | 31 | | 22.69 | 22.50 | +0.19 | 0.494 | 0.466 | +0.029 | 0.0415 | 6.99 | 0.498 | 0.493 | 0.446 | 0.715 |

PSNR gain over the Gaussian fill per cloud level (fold rows):
| region | headline_25 | low_10 | medium_30 | high_60 |
|---|---|---|---|---|
| gulf | +0.20 | +0.27 | +0.26 | +0.22 |
| northwest | -0.76 | -0.85 | -0.88 | -0.57 |
| east_coast | +0.41 | +0.08 | +0.25 | +0.47 |
| deccan_south | +0.40 | +0.49 | +0.22 | +0.50 |
| western_ghats | +0.24 | +0.09 | +0.29 | +0.52 |
| tn_coast | +0.44 | +0.23 | +0.49 | +0.57 |

## Paired bootstrap preview (evaluation/stats.py, AOI clusters = all held-out AOIs)
### LORO v2_s1, all held-out AOIs pooled (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1900 | [-0.0303, +0.3974] | [-0.1906, +0.5159] | 0.288 | 1 | 0.347 | 77% | +0.16 | **noise** |
| model vs gaussian_fill [ssim] | +0.0285 | [+0.0217, +0.0351] | [+0.0152, +0.0412] | 0.0004 | 0.0036 | 9e-05 | 90% | +0.77 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0131 | [+0.0077, +0.0181] | [+0.0023, +0.0218] | 0.0216 | 0.151 | 0.00961 | 87% | +0.45 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0059 | [-0.0020, +0.0150] | [-0.0040, +0.0181] | 0.159 | 0.794 | 0.0115 | 52% | +0.47 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | -0.0018 | [-0.0137, +0.0123] | [-0.0190, +0.0205] | 0.891 | 1 | 0.0711 | 52% | +0.34 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0171 | [-0.0301, -0.0036] | [-0.0328, +0.0021] | 0.079 | 0.474 | 0.537 | 32% | -0.12 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0051 | [-0.0066, +0.0186] | [-0.0052, +0.0191] | 0.358 | 1 | 0.247 | 38% | +0.24 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0095 | [-0.0117, +0.0314] | [-0.0375, +0.0476] | 0.609 | 1 | 0.609 | 18% | +0.07 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0339 | [+0.0147, +0.0622] | [+0.0161, +0.0814] | 0.0016 | 0.0128 | 0.0126 | 65% | +0.51 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
