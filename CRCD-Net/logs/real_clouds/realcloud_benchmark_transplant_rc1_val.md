# Real-cloud land-cover benchmark (transplant)

Caveat: transplant mode: real cloud+shadow mask SHAPES on clear scenes; the hidden pixels are clean (no haze, no real shadow darkening, no mask errors in the visible part).

# Land-cover benchmark on val (mIoU vs Dynamic World, weak labels)
fusion: fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt, fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt, fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt, fusion/weights/exp/p2_crcdnet_s0.pt
classifier: semantics/weights/exp/c01_p2_saropt_s0.pt, semantics/weights/exp/c01_p2_saropt_s1.pt, semantics/weights/exp/c01_p2_saropt_s2.pt
Rows = fill | classifier. mean ± std over seed members (n). `nofill | rule` is N/A: the rule classifier needs complete optical.

## transplant (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.618 (n=1) | 0.50 | 0.41 | 0.55 | 0.83 | 0.80 | 0.572 |
| true | trained:c01_p2_saropt (upper bound) | 0.703 ± 0.065 (n=3) | 0.76 | 0.51 | 0.71 | 0.62 | 0.93 | 0.654 ± 0.046 |
| gaussian | rule | 0.360 (n=1) | 0.33 | 0.28 | 0.46 | 0.49 | 0.24 | 0.437 |
| gaussian | trained:c01_p2_saropt | 0.351 ± 0.052 (n=3) | 0.58 | 0.29 | 0.33 | 0.15 | 0.40 | 0.459 ± 0.035 |
| fusion:p2_crcdnet | rule | 0.366 (n=1) | 0.36 | 0.28 | 0.46 | 0.49 | 0.24 | 0.440 |
| fusion:p2_crcdnet | trained:c01_p2_saropt | 0.358 ± 0.040 (n=3) | 0.58 | 0.29 | 0.36 | 0.16 | 0.40 | 0.463 ± 0.027 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | 0.363 ± 0.008 (n=3) | 0.39 | 0.33 | 0.49 | 0.34 | 0.26 | 0.432 ± 0.002 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | 0.394 ± 0.007 (n=9) | 0.64 | 0.30 | 0.37 | 0.16 | 0.50 | 0.485 ± 0.006 |
| nofill | trained:c01_p2_saropt | 0.442 ± 0.037 (n=3) | 0.53 | 0.37 | 0.55 | 0.25 | 0.52 | 0.509 ± 0.029 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | +0.0929 | [+0.0419, +0.1476] | 0.000 |
| nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt | +0.0852 | [+0.0368, +0.1378] | 0.000 |
| fusion:p2_crcdnet vs gaussian | trained:c01_p2_saropt | +0.0077 | [-0.0014, +0.0150] | 0.050 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | +0.0486 | [+0.0087, +0.0905] | 0.005 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | +0.0443 | [+0.0154, +0.0801] | 0.001 |
| fusion:p2_crcdnet vs gaussian | rule | +0.0061 | [-0.0021, +0.0145] | 0.067 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | +0.0022 | [-0.0143, +0.0160] | 0.457 |

## transplant_d1 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.552 (n=1) | 0.46 | 0.42 | 0.44 | 0.79 | 0.65 | 0.572 |
| true | trained:c01_p2_saropt (upper bound) | 0.651 ± 0.067 (n=3) | 0.70 | 0.47 | 0.61 | 0.59 | 0.89 | 0.654 ± 0.046 |
| gaussian | rule | 0.387 (n=1) | 0.27 | 0.40 | 0.37 | 0.53 | 0.37 | 0.488 |
| gaussian | trained:c01_p2_saropt | 0.365 ± 0.022 (n=3) | 0.60 | 0.35 | 0.32 | 0.20 | 0.35 | 0.513 ± 0.020 |
| fusion:p2_crcdnet | rule | 0.392 (n=1) | 0.32 | 0.39 | 0.36 | 0.51 | 0.37 | 0.490 |
| fusion:p2_crcdnet | trained:c01_p2_saropt | 0.363 ± 0.008 (n=3) | 0.59 | 0.34 | 0.33 | 0.21 | 0.35 | 0.511 ± 0.008 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | 0.389 ± 0.003 (n=3) | 0.35 | 0.36 | 0.39 | 0.47 | 0.38 | 0.487 ± 0.003 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | 0.394 ± 0.009 (n=9) | 0.69 | 0.35 | 0.34 | 0.21 | 0.38 | 0.533 ± 0.008 |
| nofill | trained:c01_p2_saropt | 0.396 ± 0.041 (n=3) | 0.51 | 0.39 | 0.48 | 0.25 | 0.35 | 0.526 ± 0.030 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | +0.0317 | [-0.0215, +0.0763] | 0.124 |
| nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt | +0.0334 | [-0.0216, +0.0791] | 0.108 |
| fusion:p2_crcdnet vs gaussian | trained:c01_p2_saropt | -0.0017 | [-0.0124, +0.0064] | 0.643 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | +0.0021 | [-0.0723, +0.0465] | 0.521 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | +0.0296 | [+0.0120, +0.0651] | 0.002 |
| fusion:p2_crcdnet vs gaussian | rule | +0.0049 | [-0.0051, +0.0151] | 0.160 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | +0.0024 | [-0.0134, +0.0263] | 0.388 |
