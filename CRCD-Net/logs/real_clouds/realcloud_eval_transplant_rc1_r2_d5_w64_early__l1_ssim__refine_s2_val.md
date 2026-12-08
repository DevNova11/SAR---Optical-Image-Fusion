# Real-cloud fusion eval (transplant): fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt on val

Caveat: transplant mode: real cloud+shadow mask SHAPES on clear scenes; the hidden pixels are clean (no haze, no real shadow darkening, no mask errors in the visible part).

## fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt on val (24 scenes)

### transplant
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 20.01 | 0.490 | 0.0651 | 9.66 |
| gaussian_fill | 19.30 | 0.454 | 0.0695 | 10.44 |
| mean_fill | 19.03 | 0.451 | 0.0695 | 11.18 |
- psnr gain vs Gaussian: +0.713; scene 95% CI [+0.483, +0.976]; AOI-cluster 95% CI [+0.329, +1.265]; 22/24 scenes improve
- ssim gain vs Gaussian: +0.036; scene 95% CI [+0.029, +0.042]; AOI-cluster 95% CI [+0.027, +0.045]; 24/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 23.79 | 22.48 | 0.608 | 0.575 | 489283 |
| Agriculture | 22.03 | 21.64 | 0.513 | 0.479 | 172414 |
| Urban | 20.49 | 19.82 | 0.303 | 0.247 | 431295 |
| Bare Land | 7.21 | 7.36 | 0.187 | 0.191 | 364623 |
| Water | 15.46 | 13.68 | 0.535 | 0.500 | 364352 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 25.24 | 24.77 | 0.749 | 0.729 |
| dubai_islands_v2 | 8.91 | 8.83 | 0.236 | 0.210 |
| madikeri_forest_town | 23.07 | 22.60 | 0.493 | 0.458 |
| mandya_city | 22.22 | 21.65 | 0.412 | 0.364 |
| nagarjuna_sagar | 18.25 | 16.27 | 0.539 | 0.506 |
| telangana_rural | 22.38 | 21.67 | 0.512 | 0.459 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.629 | 0.74 | 0.50 | 0.62 | 0.37 | 0.91 |
| model | 0.391 | 0.63 | 0.30 | 0.36 | 0.18 | 0.48 |
| gaussian_fill | 0.291 | 0.54 | 0.26 | 0.30 | 0.10 | 0.26 |
| mean_fill | 0.263 | 0.51 | 0.29 | 0.25 | 0.03 | 0.24 |
| cloud_masked_sar_fallback | 0.443 | 0.59 | 0.40 | 0.58 | 0.18 | 0.47 |
- mIoU gain model vs Gaussian fill: +0.1002, scene 95% CI [+0.0377, +0.1705]

### transplant_d1
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 20.70 | 0.499 | 0.0595 | 7.88 |
| gaussian_fill | 19.91 | 0.464 | 0.0637 | 8.66 |
| mean_fill | 19.32 | 0.453 | 0.0674 | 9.81 |
- psnr gain vs Gaussian: +0.785; scene 95% CI [+0.499, +1.111]; AOI-cluster 95% CI [+0.349, +1.406]; 21/24 scenes improve
- ssim gain vs Gaussian: +0.035; scene 95% CI [+0.026, +0.043]; AOI-cluster 95% CI [+0.021, +0.050]; 23/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 23.43 | 21.78 | 0.601 | 0.567 | 566831 |
| Agriculture | 21.98 | 21.66 | 0.502 | 0.479 | 209460 |
| Urban | 21.02 | 20.06 | 0.333 | 0.264 | 311805 |
| Bare Land | 8.27 | 8.35 | 0.197 | 0.195 | 370570 |
| Water | 16.25 | 14.72 | 0.569 | 0.531 | 185022 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 26.14 | 25.71 | 0.752 | 0.740 |
| dubai_islands_v2 | 9.17 | 9.10 | 0.250 | 0.231 |
| madikeri_forest_town | 23.76 | 23.03 | 0.531 | 0.484 |
| mandya_city | 22.61 | 21.80 | 0.446 | 0.380 |
| nagarjuna_sagar | 20.30 | 18.04 | 0.522 | 0.487 |
| telangana_rural | 22.19 | 21.78 | 0.493 | 0.462 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.574 | 0.68 | 0.45 | 0.52 | 0.36 | 0.86 |
| model | 0.396 | 0.69 | 0.36 | 0.32 | 0.22 | 0.39 |
| gaussian_fill | 0.340 | 0.59 | 0.35 | 0.29 | 0.13 | 0.34 |
| mean_fill | 0.310 | 0.57 | 0.40 | 0.24 | 0.10 | 0.24 |
| cloud_masked_sar_fallback | 0.416 | 0.59 | 0.42 | 0.51 | 0.25 | 0.31 |
- mIoU gain model vs Gaussian fill: +0.0558, scene 95% CI [+0.0314, +0.1050]

### transplant: real-cloud strata
- shadow share of hidden pixels: 14.0%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 17 | 20.65 | 19.80 | +0.85 | 0.513 | 0.478 |
| cover_ge60 | 2 | 22.35 | 22.06 | +0.29 | 0.468 | 0.447 |
| cover_lt35 | 5 | 16.89 | 16.48 | +0.41 | 0.420 | 0.377 |

### transplant_d1: real-cloud strata
- shadow share of hidden pixels: 11.9%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 16 | 22.32 | 21.31 | +1.02 | 0.541 | 0.502 |
| cover_ge60 | 3 | 22.69 | 22.33 | +0.36 | 0.552 | 0.544 |
| cover_lt35 | 5 | 14.28 | 13.98 | +0.30 | 0.332 | 0.296 |
