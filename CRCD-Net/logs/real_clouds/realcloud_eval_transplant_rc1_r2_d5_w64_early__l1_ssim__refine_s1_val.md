# Real-cloud fusion eval (transplant): fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt on val

Caveat: transplant mode: real cloud+shadow mask SHAPES on clear scenes; the hidden pixels are clean (no haze, no real shadow darkening, no mask errors in the visible part).

## fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt on val (24 scenes)

### transplant
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 20.04 | 0.489 | 0.0651 | 9.62 |
| gaussian_fill | 19.30 | 0.454 | 0.0695 | 10.44 |
| mean_fill | 19.03 | 0.451 | 0.0695 | 11.18 |
- psnr gain vs Gaussian: +0.737; scene 95% CI [+0.487, +1.016]; AOI-cluster 95% CI [+0.306, +1.334]; 22/24 scenes improve
- ssim gain vs Gaussian: +0.034; scene 95% CI [+0.028, +0.041]; AOI-cluster 95% CI [+0.025, +0.043]; 24/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 23.78 | 22.48 | 0.606 | 0.575 | 489283 |
| Agriculture | 21.93 | 21.64 | 0.509 | 0.479 | 172414 |
| Urban | 20.55 | 19.82 | 0.304 | 0.247 | 431295 |
| Bare Land | 7.11 | 7.36 | 0.188 | 0.191 | 364623 |
| Water | 15.59 | 13.68 | 0.532 | 0.500 | 364352 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 25.28 | 24.77 | 0.745 | 0.729 |
| dubai_islands_v2 | 8.81 | 8.83 | 0.236 | 0.210 |
| madikeri_forest_town | 23.06 | 22.60 | 0.493 | 0.458 |
| mandya_city | 22.40 | 21.65 | 0.412 | 0.364 |
| nagarjuna_sagar | 18.35 | 16.27 | 0.538 | 0.506 |
| telangana_rural | 22.32 | 21.67 | 0.508 | 0.459 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.629 | 0.74 | 0.50 | 0.62 | 0.37 | 0.91 |
| model | 0.400 | 0.64 | 0.31 | 0.37 | 0.19 | 0.50 |
| gaussian_fill | 0.291 | 0.54 | 0.26 | 0.30 | 0.10 | 0.26 |
| mean_fill | 0.263 | 0.51 | 0.29 | 0.25 | 0.03 | 0.24 |
| cloud_masked_sar_fallback | 0.443 | 0.59 | 0.40 | 0.58 | 0.18 | 0.47 |
- mIoU gain model vs Gaussian fill: +0.1091, scene 95% CI [+0.0437, +0.1833]

### transplant_d1
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 20.70 | 0.498 | 0.0597 | 7.94 |
| gaussian_fill | 19.91 | 0.464 | 0.0637 | 8.66 |
| mean_fill | 19.32 | 0.453 | 0.0674 | 9.81 |
- psnr gain vs Gaussian: +0.790; scene 95% CI [+0.462, +1.156]; AOI-cluster 95% CI [+0.261, +1.493]; 20/24 scenes improve
- ssim gain vs Gaussian: +0.034; scene 95% CI [+0.025, +0.043]; AOI-cluster 95% CI [+0.020, +0.050]; 23/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 23.47 | 21.78 | 0.598 | 0.567 | 566831 |
| Agriculture | 21.89 | 21.66 | 0.498 | 0.479 | 209460 |
| Urban | 21.19 | 20.06 | 0.334 | 0.264 | 311805 |
| Bare Land | 8.17 | 8.35 | 0.199 | 0.195 | 370570 |
| Water | 16.33 | 14.72 | 0.567 | 0.531 | 185022 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 26.01 | 25.71 | 0.749 | 0.740 |
| dubai_islands_v2 | 9.06 | 9.10 | 0.250 | 0.231 |
| madikeri_forest_town | 23.73 | 23.03 | 0.531 | 0.484 |
| mandya_city | 22.79 | 21.80 | 0.445 | 0.380 |
| nagarjuna_sagar | 20.48 | 18.04 | 0.523 | 0.487 |
| telangana_rural | 22.13 | 21.78 | 0.488 | 0.462 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.574 | 0.68 | 0.45 | 0.52 | 0.36 | 0.86 |
| model | 0.398 | 0.68 | 0.36 | 0.34 | 0.23 | 0.38 |
| gaussian_fill | 0.340 | 0.59 | 0.35 | 0.29 | 0.13 | 0.34 |
| mean_fill | 0.310 | 0.57 | 0.40 | 0.24 | 0.10 | 0.24 |
| cloud_masked_sar_fallback | 0.416 | 0.59 | 0.42 | 0.51 | 0.25 | 0.31 |
- mIoU gain model vs Gaussian fill: +0.0582, scene 95% CI [+0.0339, +0.1093]

### transplant: real-cloud strata
- shadow share of hidden pixels: 14.0%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 17 | 20.70 | 19.80 | +0.89 | 0.512 | 0.478 |
| cover_ge60 | 2 | 22.27 | 22.06 | +0.21 | 0.465 | 0.447 |
| cover_lt35 | 5 | 16.90 | 16.48 | +0.41 | 0.418 | 0.377 |

### transplant_d1: real-cloud strata
- shadow share of hidden pixels: 11.9%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 16 | 22.34 | 21.31 | +1.03 | 0.540 | 0.502 |
| cover_ge60 | 3 | 22.61 | 22.33 | +0.28 | 0.547 | 0.544 |
| cover_lt35 | 5 | 14.31 | 13.98 | +0.33 | 0.332 | 0.296 |
