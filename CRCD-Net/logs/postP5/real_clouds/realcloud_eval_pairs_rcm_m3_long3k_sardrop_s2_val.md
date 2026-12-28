# Real-cloud fusion eval (pairs): fusion/weights/postP5/m3_long3k_sardrop_s2.pt on val

Caveat: pairs mode: the target is the nearest clear acquisition (t_ref), not the hidden pixels of date t. Real change, phenology, illumination and haze between t and t_ref count as error for every method; compare methods, not absolute numbers. visible_floor = the cloudy scene's visible pixels vs the reference. S2 is one acquisition and S1 a 1-3 scene median, unlike the +/-45-day training composites.

## fusion/weights/postP5/m3_long3k_sardrop_s2.pt on val (24 scenes)

### real
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 19.42 | 0.451 | 0.0673 | 9.69 |
| gaussian_fill | 18.60 | 0.426 | 0.0716 | 10.64 |
| mean_fill | 18.70 | 0.432 | 0.0719 | 11.42 |
- psnr gain vs Gaussian: +0.823; scene 95% CI [+0.492, +1.198]; AOI-cluster 95% CI [+0.262, +1.523]; 22/24 scenes improve
- ssim gain vs Gaussian: +0.026; scene 95% CI [+0.016, +0.035]; AOI-cluster 95% CI [+0.012, +0.038]; 22/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 21.57 | 20.39 | 0.556 | 0.531 | 379673 |
| Agriculture | 21.57 | 21.01 | 0.505 | 0.472 | 154876 |
| Urban | 18.95 | 18.02 | 0.260 | 0.200 | 373446 |
| Bare Land | 7.23 | 7.81 | 0.202 | 0.232 | 517578 |
| Water | 15.17 | 13.01 | 0.405 | 0.375 | 306304 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 24.85 | 24.38 | 0.714 | 0.707 |
| dubai_islands_v2 | 8.79 | 9.05 | 0.206 | 0.206 |
| madikeri_forest_town | 21.08 | 20.28 | 0.444 | 0.410 |
| mandya_city | 19.49 | 18.70 | 0.339 | 0.300 |
| nagarjuna_sagar | 19.31 | 16.94 | 0.491 | 0.465 |
| telangana_rural | 22.98 | 22.21 | 0.515 | 0.468 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.532 | 0.68 | 0.50 | 0.45 | 0.17 | 0.87 |
| model | 0.312 | 0.33 | 0.24 | 0.35 | 0.20 | 0.44 |
| gaussian_fill | 0.241 | 0.29 | 0.25 | 0.29 | 0.07 | 0.30 |
| mean_fill | 0.202 | 0.29 | 0.24 | 0.26 | 0.01 | 0.22 |
| cloud_masked_sar_fallback | 0.383 | 0.42 | 0.32 | 0.53 | 0.27 | 0.38 |
- mIoU gain model vs Gaussian fill: +0.0707, scene 95% CI [+0.0292, +0.1387]

### real: real-cloud strata
- time gap |t_ref - t|: mean 4.9 d, median 5.0 d, max 10 d
- visible floor (cloudy scene's visible pixels vs reference): PSNR 24.24, SSIM 0.800, SAM 6.23 deg. Fills cannot be judged much beyond this.
- shadow share of hidden pixels: 14.6%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 22 | 20.55 | 19.60 | +0.95 | 0.475 | 0.445 |
| cover_lt35 | 2 | 6.91 | 7.53 | -0.62 | 0.189 | 0.210 |

| time gap | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| gap_6_10d | 2 | 8.39 | 8.67 | -0.28 | 0.213 | 0.207 |
| gap_le5d | 22 | 20.42 | 19.50 | +0.92 | 0.473 | 0.446 |
