# LORO fus (fusion), 6 folds, 31 held-out AOIs
Level headline_25. Missing folds: none. Weak labels (Dynamic World) / synthetic clouds, not ground truth.

| region | AOIs | scenes | model PSNR | Gauss PSNR | gain | model SSIM | Gauss SSIM | gain | RMSE | SAM | mIoU model fill | Gauss fill | no fill | true opt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gulf | 4 | 10 | 19.47 | 19.65 | -0.18 | 0.372 | 0.336 | +0.037 | 0.0795 | 9.26 | 0.548 | 0.554 | 0.480 | 0.814 |
| northwest | 4 | 16 | 21.82 | 22.61 | -0.79 | 0.517 | 0.512 | +0.005 | 0.0418 | 5.56 | 0.242 | 0.251 | 0.201 | 0.424 |
| east_coast | 7 | 28 | 23.47 | 23.11 | +0.37 | 0.608 | 0.589 | +0.019 | 0.0345 | 7.28 | 0.484 | 0.471 | 0.480 | 0.519 |
| deccan_south | 6 | 22 | 22.31 | 21.88 | +0.43 | 0.400 | 0.364 | +0.036 | 0.0397 | 7.15 | 0.364 | 0.338 | 0.413 | 0.625 |
| western_ghats | 7 | 27 | 24.25 | 23.84 | +0.41 | 0.502 | 0.464 | +0.038 | 0.0368 | 6.53 | 0.385 | 0.321 | 0.449 | 0.751 |
| tn_coast | 3 | 12 | 21.92 | 21.46 | +0.47 | 0.447 | 0.417 | +0.030 | 0.0412 | 8.02 | 0.155 | 0.119 | 0.265 | 0.455 |
| **mean ± std over folds** | | | 22.21 ± 1.64 | 22.09 ± 1.47 | +0.12 ± 0.51 | 0.474 ± 0.086 | 0.447 ± 0.095 | +0.027 ± 0.013 | 0.0456 ± 0.0168 | 7.30 ± 1.27 | 0.363 ± 0.147 | 0.342 ± 0.155 | 0.381 ± 0.119 | 0.598 ± 0.160 |
| **pooled (115 scenes)** | 31 | | 22.69 | 22.50 | +0.19 | 0.493 | 0.466 | +0.027 | 0.0417 | 7.09 | 0.486 | 0.493 | 0.446 | 0.715 |

PSNR gain over the Gaussian fill per cloud level (fold rows):
| region | headline_25 | low_10 | medium_30 | high_60 |
|---|---|---|---|---|
| gulf | -0.18 | -1.52 | -0.52 | -0.11 |
| northwest | -0.79 | -0.76 | -0.67 | -1.00 |
| east_coast | +0.37 | +0.21 | +0.30 | +0.42 |
| deccan_south | +0.43 | +0.48 | +0.27 | +0.59 |
| western_ghats | +0.41 | +0.24 | +0.42 | +0.71 |
| tn_coast | +0.47 | +0.17 | +0.49 | +0.55 |

## Paired bootstrap preview (evaluation/stats.py, AOI clusters = all held-out AOIs)
### LORO fus, all held-out AOIs pooled (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1902 | [+0.0223, +0.3381] | [-0.0804, +0.4068] | 0.151 | 1 | 0.271 | 81% | +0.22 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0274 | [+0.0226, +0.0325] | [+0.0183, +0.0374] | 0.0002 | 0.0018 | 2e-05 | 90% | +1.01 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0130 | [+0.0100, +0.0159] | [+0.0076, +0.0181] | 0.0002 | 0.0018 | 9e-05 | 90% | +0.81 | **real** |
| downstream model vs gaussian_fill [mIoU] | -0.0065 | [-0.0145, +0.0037] | [-0.0169, +0.0213] | 0.399 | 1 | 0.0941 | 52% | +0.31 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0058 | [-0.0057, +0.0189] | [-0.0124, +0.0264] | 0.513 | 1 | 0.0266 | 56% | +0.39 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0001 | [-0.0092, +0.0090] | [-0.0166, +0.0146] | 0.997 | 1 | 0.794 | 36% | -0.05 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0004 | [-0.0116, +0.0142] | [-0.0092, +0.0150] | 0.971 | 1 | 0.55 | 38% | +0.15 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0444 | [-0.0689, -0.0097] | [-0.0753, +0.0603] | 0.264 | 1 | 0.685 | 17% | +0.09 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0059 | [-0.0176, +0.0298] | [-0.0385, +0.0513] | 0.578 | 1 | 0.0869 | 65% | +0.35 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
