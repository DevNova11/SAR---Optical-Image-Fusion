# Real-cloud fusion eval (pairs): fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt on val

Caveat: pairs mode: the target is the nearest clear acquisition (t_ref), not the hidden pixels of date t. Real change, phenology, illumination and haze between t and t_ref count as error for every method; compare methods, not absolute numbers. visible_floor = the cloudy scene's visible pixels vs the reference. S2 is one acquisition and S1 a 1-3 scene median, unlike the +/-45-day training composites.

## fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt on val (24 scenes)

### real
| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| model | 19.32 | 0.450 | 0.0675 | 9.54 |
| gaussian_fill | 18.60 | 0.426 | 0.0716 | 10.64 |
| mean_fill | 18.70 | 0.432 | 0.0719 | 11.42 |
- psnr gain vs Gaussian: +0.723; scene 95% CI [+0.483, +0.971]; AOI-cluster 95% CI [+0.301, +1.190]; 22/24 scenes improve
- ssim gain vs Gaussian: +0.024; scene 95% CI [+0.015, +0.032]; AOI-cluster 95% CI [+0.011, +0.036]; 22/24 scenes improve

| class | model PSNR | gauss PSNR | model SSIM | gauss SSIM | hidden px |
|---|---|---|---|---|---|
| Forest | 21.58 | 20.39 | 0.555 | 0.531 | 379673 |
| Agriculture | 21.61 | 21.01 | 0.502 | 0.472 | 154876 |
| Urban | 18.94 | 18.02 | 0.260 | 0.200 | 373446 |
| Bare Land | 7.52 | 7.81 | 0.215 | 0.232 | 517578 |
| Water | 14.27 | 13.01 | 0.384 | 0.375 | 306304 |

| AOI | model PSNR | gauss PSNR | model SSIM | gauss SSIM |
|---|---|---|---|---|
| custom_18p6600_81p2000 | 24.68 | 24.38 | 0.712 | 0.707 |
| dubai_islands_v2 | 9.03 | 9.05 | 0.212 | 0.206 |
| madikeri_forest_town | 21.05 | 20.28 | 0.442 | 0.410 |
| mandya_city | 19.49 | 18.70 | 0.338 | 0.300 |
| nagarjuna_sagar | 18.71 | 16.94 | 0.478 | 0.465 |
| telangana_rural | 22.95 | 22.21 | 0.515 | 0.468 |

| downstream (hidden px, vs DW) | mIoU | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|---|
| true_optical | 0.532 | 0.68 | 0.50 | 0.45 | 0.17 | 0.87 |
| model | 0.308 | 0.34 | 0.24 | 0.33 | 0.20 | 0.43 |
| gaussian_fill | 0.241 | 0.29 | 0.25 | 0.29 | 0.07 | 0.30 |
| mean_fill | 0.202 | 0.29 | 0.24 | 0.26 | 0.01 | 0.22 |
| cloud_masked_sar_fallback | 0.383 | 0.42 | 0.32 | 0.53 | 0.27 | 0.38 |
- mIoU gain model vs Gaussian fill: +0.0670, scene 95% CI [+0.0264, +0.1301]

### real: real-cloud strata
- time gap |t_ref - t|: mean 4.9 d, median 5.0 d, max 10 d
- visible floor (cloudy scene's visible pixels vs reference): PSNR 24.24, SSIM 0.800, SAM 6.23 deg. Fills cannot be judged much beyond this.
- shadow share of hidden pixels: 14.6%; masks from the same AOI: 100%

| cover | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| cover_35_60 | 22 | 20.43 | 19.60 | +0.82 | 0.473 | 0.445 |
| cover_lt35 | 2 | 7.14 | 7.53 | -0.38 | 0.195 | 0.210 |

| time gap | n | model PSNR | gauss PSNR | gain | model SSIM | gauss SSIM |
|---|---|---|---|---|---|---|
| gap_6_10d | 2 | 8.54 | 8.67 | -0.13 | 0.215 | 0.207 |
| gap_le5d | 22 | 20.30 | 19.50 | +0.80 | 0.471 | 0.446 |
