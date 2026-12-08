# Real-cloud fusion eval (transplant): fusion/weights/exp/p2_crcdnet_s0.pt on val

Caveat: transplant mode: real cloud+shadow mask SHAPES on clear scenes; the hidden pixels are clean (no haze, no real shadow darkening, no mask errors in the visible part).

## fusion/weights/exp/p2_crcdnet_s0.pt on val (24 scenes)

### transplant
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 19.34 | 0.458 | 0.0692 | 10.51 |
| gaussian_fill | 19.30 | 0.454 | 0.0695 | 10.44 |
| mean_fill | 19.03 | 0.451 | 0.0695 | 11.18 |
- psnr gain vs Gaussian: +0.045; scene 95% CI [-0.063, +0.154]; AOI-cluster 95% CI [-0.153, +0.222]; 16/24 scenes improve
- ssim gain vs Gaussian: +0.003; scene 95% CI [-0.004, +0.010]; AOI-cluster 95% CI [-0.012, +0.013]; 19/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 22.67 | 22.48 | 0.571 | 0.575 | 489283 |
| Agriculture | 21.60 | 21.64 | 0.480 | 0.479 | 172414 |
| Urban | 20.10 | 19.82 | 0.277 | 0.247 | 431295 |
| Bare Land | 7.25 | 7.36 | 0.197 | 0.191 | 364623 |
| Water | 13.93 | 13.68 | 0.498 | 0.500 | 364352 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 24.36 | 24.77 | 0.696 | 0.729 |
| dubai_islands_v2 | 8.77 | 8.83 | 0.221 | 0.210 |
| madikeri_forest_town | 22.68 | 22.60 | 0.460 | 0.458 |
| mandya_city | 21.83 | 21.65 | 0.380 | 0.364 |
| nagarjuna_sagar | 16.64 | 16.27 | 0.518 | 0.506 |
| telangana_rural | 21.78 | 21.67 | 0.471 | 0.459 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.629 | 0.74 | 0.50 | 0.62 | 0.37 | 0.91 |
| model | 0.312 | 0.55 | 0.26 | 0.35 | 0.14 | 0.26 |
| gaussian_fill | 0.291 | 0.54 | 0.26 | 0.30 | 0.10 | 0.26 |
| mean_fill | 0.263 | 0.51 | 0.29 | 0.25 | 0.03 | 0.24 |
| cloud_masked_sar_fallback | 0.443 | 0.59 | 0.40 | 0.58 | 0.18 | 0.47 |
- mIoU gain model vs Gaussian fill: +0.0208, scene 95% CI [+0.0102, +0.0303]

### transplant_d1
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 20.01 | 0.467 | 0.0632 | 8.84 |
| gaussian_fill | 19.91 | 0.464 | 0.0637 | 8.66 |
| mean_fill | 19.32 | 0.453 | 0.0674 | 9.81 |
- psnr gain vs Gaussian: +0.100; scene 95% CI [-0.018, +0.220]; AOI-cluster 95% CI [-0.108, +0.328]; 17/24 scenes improve
- ssim gain vs Gaussian: +0.003; scene 95% CI [-0.004, +0.009]; AOI-cluster 95% CI [-0.011, +0.013]; 18/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 22.05 | 21.78 | 0.566 | 0.567 | 566831 |
| Agriculture | 21.63 | 21.66 | 0.478 | 0.479 | 209460 |
| Urban | 20.51 | 20.06 | 0.299 | 0.264 | 311805 |
| Bare Land | 8.14 | 8.35 | 0.199 | 0.195 | 370570 |
| Water | 15.60 | 14.72 | 0.519 | 0.531 | 185022 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 25.40 | 25.71 | 0.711 | 0.740 |
| dubai_islands_v2 | 8.97 | 9.10 | 0.238 | 0.231 |
| madikeri_forest_town | 23.17 | 23.03 | 0.489 | 0.484 |
| mandya_city | 22.04 | 21.80 | 0.401 | 0.380 |
| nagarjuna_sagar | 18.61 | 18.04 | 0.497 | 0.487 |
| telangana_rural | 21.86 | 21.78 | 0.467 | 0.462 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.574 | 0.68 | 0.45 | 0.52 | 0.36 | 0.86 |
| model | 0.355 | 0.58 | 0.35 | 0.31 | 0.20 | 0.35 |
| gaussian_fill | 0.340 | 0.59 | 0.35 | 0.29 | 0.13 | 0.34 |
| mean_fill | 0.310 | 0.57 | 0.40 | 0.24 | 0.10 | 0.24 |
| cloud_masked_sar_fallback | 0.416 | 0.59 | 0.42 | 0.51 | 0.25 | 0.31 |
- mIoU gain model vs Gaussian fill: +0.0155, scene 95% CI [+0.0057, +0.0256]

### transplant: real-cloud strata
- shadow share of hidden pixels: 14.0%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 17 | 19.89 | 19.80 | +0.09 | 0.481 | 0.478 |
| cover_ge60 | 2 | 22.11 | 22.06 | +0.05 | 0.447 | 0.447 |
| cover_lt35 | 5 | 16.38 | 16.48 | -0.10 | 0.383 | 0.377 |

### transplant_d1: real-cloud strata
- shadow share of hidden pixels: 11.9%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 16 | 21.46 | 21.31 | +0.15 | 0.505 | 0.502 |
| cover_ge60 | 3 | 22.33 | 22.33 | -0.00 | 0.530 | 0.544 |
| cover_lt35 | 5 | 13.97 | 13.98 | -0.02 | 0.309 | 0.296 |
