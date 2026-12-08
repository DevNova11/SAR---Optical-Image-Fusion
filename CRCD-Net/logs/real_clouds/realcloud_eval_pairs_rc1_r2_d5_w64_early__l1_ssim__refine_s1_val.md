# Real-cloud fusion eval (pairs): fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt on val

Caveat: pairs mode: the target is the nearest clear acquisition (t_ref), not the hidden pixels of date t. Real change, phenology, illumination and haze between t and t_ref count as error for every method; compare methods, not absolute numbers. visible_floor = the cloudy scene's visible pixels vs the reference. S2 is one acquisition and S1 a 1-3 scene median, unlike the +/-45-day training composites.

## fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt on val (24 scenes)

### real
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 19.25 | 0.448 | 0.0686 | 9.68 |
| gaussian_fill | 18.60 | 0.426 | 0.0716 | 10.64 |
| mean_fill | 18.70 | 0.432 | 0.0719 | 11.42 |
- psnr gain vs Gaussian: +0.656; scene 95% CI [+0.366, +0.957]; AOI-cluster 95% CI [+0.133, +1.260]; 21/24 scenes improve
- ssim gain vs Gaussian: +0.022; scene 95% CI [+0.013, +0.030]; AOI-cluster 95% CI [+0.009, +0.034]; 20/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 21.46 | 20.39 | 0.551 | 0.531 | 379673 |
| Agriculture | 21.52 | 21.01 | 0.498 | 0.472 | 154876 |
| Urban | 18.95 | 18.02 | 0.260 | 0.200 | 373446 |
| Bare Land | 7.10 | 7.81 | 0.203 | 0.232 | 517578 |
| Water | 14.76 | 13.01 | 0.394 | 0.375 | 306304 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 24.65 | 24.38 | 0.711 | 0.707 |
| dubai_islands_v2 | 8.69 | 9.05 | 0.207 | 0.206 |
| madikeri_forest_town | 21.02 | 20.28 | 0.442 | 0.410 |
| mandya_city | 19.38 | 18.70 | 0.335 | 0.300 |
| nagarjuna_sagar | 18.92 | 16.94 | 0.481 | 0.465 |
| telangana_rural | 22.85 | 22.21 | 0.509 | 0.468 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.532 | 0.68 | 0.50 | 0.45 | 0.17 | 0.87 |
| model | 0.316 | 0.34 | 0.24 | 0.34 | 0.23 | 0.43 |
| gaussian_fill | 0.241 | 0.29 | 0.25 | 0.29 | 0.07 | 0.30 |
| mean_fill | 0.202 | 0.29 | 0.24 | 0.26 | 0.01 | 0.22 |
| cloud_masked_sar_fallback | 0.383 | 0.42 | 0.32 | 0.53 | 0.27 | 0.38 |
- mIoU gain model vs Gaussian fill: +0.0749, scene 95% CI [+0.0310, +0.1393]

### real: real-cloud strata
- time gap |t_ref - t|: mean 4.9 d, median 5.0 d, max 10 d
- visible floor (cloudy scene's visible pixels vs reference): PSNR 24.24, SSIM 0.800, SAM 6.23 deg. Fills cannot be judged much beyond this.
- shadow share of hidden pixels: 14.6%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 22 | 20.38 | 19.60 | +0.78 | 0.471 | 0.445 |
| cover_lt35 | 2 | 6.86 | 7.53 | -0.67 | 0.188 | 0.210 |

| time gap | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| gap_6_10d | 2 | 8.11 | 8.67 | -0.56 | 0.203 | 0.207 |
| gap_le5d | 22 | 20.26 | 19.50 | +0.77 | 0.470 | 0.446 |
