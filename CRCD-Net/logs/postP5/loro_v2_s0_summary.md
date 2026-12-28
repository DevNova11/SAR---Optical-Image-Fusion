# LORO v2_s0 (fusion), 6 folds, 31 held-out AOIs
Level headline_25. Missing folds: none. Weak labels (Dynamic World) / synthetic clouds, not ground truth.

| region | AOIs | scenes | model PSNR | Gauss PSNR | gain | model SSIM | Gauss SSIM | gain | RMSE | SAM | mIoU model fill | Gauss fill | no fill | true opt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gulf | 4 | 10 | 19.34 | 19.65 | -0.31 | 0.377 | 0.336 | +0.041 | 0.0780 | 8.96 | 0.587 | 0.554 | 0.480 | 0.814 |
| northwest | 4 | 16 | 22.57 | 22.61 | -0.03 | 0.528 | 0.512 | +0.015 | 0.0384 | 4.71 | 0.240 | 0.251 | 0.201 | 0.424 |
| east_coast | 7 | 28 | 23.77 | 23.11 | +0.66 | 0.612 | 0.589 | +0.024 | 0.0332 | 7.14 | 0.487 | 0.471 | 0.480 | 0.519 |
| deccan_south | 6 | 22 | 22.33 | 21.88 | +0.45 | 0.403 | 0.364 | +0.040 | 0.0397 | 7.19 | 0.361 | 0.338 | 0.413 | 0.625 |
| western_ghats | 7 | 27 | 24.22 | 23.84 | +0.38 | 0.502 | 0.464 | +0.038 | 0.0373 | 6.64 | 0.379 | 0.321 | 0.449 | 0.751 |
| tn_coast | 3 | 12 | 21.83 | 21.46 | +0.37 | 0.448 | 0.417 | +0.030 | 0.0417 | 8.13 | 0.156 | 0.119 | 0.265 | 0.455 |
| **mean ± std over folds** | | | 22.34 ± 1.72 | 22.09 ± 1.47 | +0.25 ± 0.36 | 0.478 ± 0.087 | 0.447 ± 0.095 | +0.031 ± 0.010 | 0.0447 ± 0.0165 | 7.13 ± 1.45 | 0.368 ± 0.157 | 0.342 ± 0.155 | 0.381 ± 0.119 | 0.598 ± 0.160 |
| **pooled (115 scenes)** | 31 | | 22.84 | 22.50 | +0.34 | 0.497 | 0.466 | +0.031 | 0.0409 | 6.96 | 0.497 | 0.493 | 0.446 | 0.715 |

PSNR gain over the Gaussian fill per cloud level (fold rows):
| region | headline_25 | low_10 | medium_30 | high_60 |
|---|---|---|---|---|
| gulf | -0.31 | -0.80 | -0.25 | +0.02 |
| northwest | -0.03 | -0.10 | -0.16 | -0.15 |
| east_coast | +0.66 | +0.49 | +0.56 | +0.75 |
| deccan_south | +0.45 | +0.53 | +0.29 | +0.66 |
| western_ghats | +0.38 | +0.25 | +0.41 | +0.59 |
| tn_coast | +0.37 | +0.23 | +0.46 | +0.43 |

## Paired bootstrap preview (evaluation/stats.py, AOI clusters = all held-out AOIs)
### LORO v2_s0, all held-out AOIs pooled (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3427 | [+0.1499, +0.5088] | [+0.0698, +0.5935] | 0.0138 | 0.0828 | 0.0929 | 81% | +0.35 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0312 | [+0.0261, +0.0364] | [+0.0219, +0.0410] | 0.0002 | 0.0018 | 2e-05 | 90% | +1.11 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0161 | [+0.0128, +0.0195] | [+0.0103, +0.0216] | 0.0002 | 0.0018 | 4e-05 | 87% | +0.87 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0047 | [-0.0038, +0.0150] | [-0.0050, +0.0168] | 0.3 | 1 | 0.0431 | 55% | +0.37 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | -0.0004 | [-0.0118, +0.0126] | [-0.0177, +0.0210] | 0.994 | 1 | 0.0566 | 44% | +0.36 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0083 | [-0.0197, +0.0038] | [-0.0248, +0.0120] | 0.405 | 1 | 0.595 | 39% | -0.10 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0045 | [-0.0191, +0.0114] | [-0.0213, +0.0172] | 0.666 | 1 | 0.463 | 46% | +0.16 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0013 | [-0.0259, +0.0208] | [-0.0423, +0.0369] | 0.657 | 1 | 0.626 | 9% | -0.11 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0383 | [+0.0142, +0.0778] | [+0.0188, +0.0853] | 0.001 | 0.007 | 0.021 | 65% | +0.48 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
