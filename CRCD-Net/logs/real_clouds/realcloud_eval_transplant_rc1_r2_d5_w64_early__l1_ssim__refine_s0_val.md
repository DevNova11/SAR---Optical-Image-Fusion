# Real-cloud fusion eval (transplant): fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt on val

Caveat: transplant mode: real cloud+shadow mask SHAPES on clear scenes; the hidden pixels are clean (no haze, no real shadow darkening, no mask errors in the visible part).

## fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt on val (24 scenes)

### transplant
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 20.06 | 0.488 | 0.0653 | 9.77 |
| gaussian_fill | 19.30 | 0.454 | 0.0695 | 10.44 |
| mean_fill | 19.03 | 0.451 | 0.0695 | 11.18 |
- psnr gain vs Gaussian: +0.760; scene 95% CI [+0.447, +1.125]; AOI-cluster 95% CI [+0.216, +1.494]; 21/24 scenes improve
- ssim gain vs Gaussian: +0.034; scene 95% CI [+0.027, +0.041]; AOI-cluster 95% CI [+0.024, +0.043]; 24/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 23.92 | 22.48 | 0.606 | 0.575 | 489283 |
| Agriculture | 21.92 | 21.64 | 0.509 | 0.479 | 172414 |
| Urban | 20.37 | 19.82 | 0.302 | 0.247 | 431295 |
| Bare Land | 6.97 | 7.36 | 0.178 | 0.191 | 364623 |
| Water | 15.78 | 13.68 | 0.538 | 0.500 | 364352 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 25.53 | 24.77 | 0.747 | 0.729 |
| dubai_islands_v2 | 8.65 | 8.83 | 0.230 | 0.210 |
| madikeri_forest_town | 22.98 | 22.60 | 0.492 | 0.458 |
| mandya_city | 22.20 | 21.65 | 0.411 | 0.364 |
| nagarjuna_sagar | 18.69 | 16.27 | 0.542 | 0.506 |
| telangana_rural | 22.30 | 21.67 | 0.508 | 0.459 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.629 | 0.74 | 0.50 | 0.62 | 0.37 | 0.91 |
| model | 0.392 | 0.64 | 0.30 | 0.35 | 0.16 | 0.50 |
| gaussian_fill | 0.291 | 0.54 | 0.26 | 0.30 | 0.10 | 0.26 |
| mean_fill | 0.263 | 0.51 | 0.29 | 0.25 | 0.03 | 0.24 |
| cloud_masked_sar_fallback | 0.443 | 0.59 | 0.40 | 0.58 | 0.18 | 0.47 |
- mIoU gain model vs Gaussian fill: +0.1003, scene 95% CI [+0.0340, +0.1756]

### transplant_d1
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 20.72 | 0.496 | 0.0602 | 8.30 |
| gaussian_fill | 19.91 | 0.464 | 0.0637 | 8.66 |
| mean_fill | 19.32 | 0.453 | 0.0674 | 9.81 |
- psnr gain vs Gaussian: +0.809; scene 95% CI [+0.412, +1.264]; AOI-cluster 95% CI [+0.162, +1.697]; 20/24 scenes improve
- ssim gain vs Gaussian: +0.032; scene 95% CI [+0.022, +0.041]; AOI-cluster 95% CI [+0.016, +0.048]; 22/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 23.62 | 21.78 | 0.598 | 0.567 | 566831 |
| Agriculture | 21.90 | 21.66 | 0.496 | 0.479 | 209460 |
| Urban | 21.18 | 20.06 | 0.333 | 0.264 | 311805 |
| Bare Land | 7.94 | 8.35 | 0.187 | 0.195 | 370570 |
| Water | 16.14 | 14.72 | 0.567 | 0.531 | 185022 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 26.10 | 25.71 | 0.748 | 0.740 |
| dubai_islands_v2 | 8.86 | 9.10 | 0.242 | 0.231 |
| madikeri_forest_town | 23.69 | 23.03 | 0.532 | 0.484 |
| mandya_city | 22.64 | 21.80 | 0.445 | 0.380 |
| nagarjuna_sagar | 20.91 | 18.04 | 0.518 | 0.487 |
| telangana_rural | 22.12 | 21.78 | 0.489 | 0.462 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.574 | 0.68 | 0.45 | 0.52 | 0.36 | 0.86 |
| model | 0.379 | 0.69 | 0.35 | 0.31 | 0.17 | 0.37 |
| gaussian_fill | 0.340 | 0.59 | 0.35 | 0.29 | 0.13 | 0.34 |
| mean_fill | 0.310 | 0.57 | 0.40 | 0.24 | 0.10 | 0.24 |
| cloud_masked_sar_fallback | 0.416 | 0.59 | 0.42 | 0.51 | 0.25 | 0.31 |
- mIoU gain model vs Gaussian fill: +0.0393, scene 95% CI [+0.0162, +0.0921]

### transplant: real-cloud strata
- shadow share of hidden pixels: 14.0%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 17 | 20.76 | 19.80 | +0.96 | 0.513 | 0.478 |
| cover_ge60 | 2 | 22.22 | 22.06 | +0.16 | 0.463 | 0.447 |
| cover_lt35 | 5 | 16.81 | 16.48 | +0.32 | 0.414 | 0.377 |

### transplant_d1: real-cloud strata
- shadow share of hidden pixels: 11.9%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 16 | 22.44 | 21.31 | +1.13 | 0.539 | 0.502 |
| cover_ge60 | 3 | 22.56 | 22.33 | +0.23 | 0.545 | 0.544 |
| cover_lt35 | 5 | 14.11 | 13.98 | +0.13 | 0.326 | 0.296 |
