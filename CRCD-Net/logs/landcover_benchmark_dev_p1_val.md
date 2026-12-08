# Land-cover benchmark on val (mIoU vs Dynamic World, weak labels)
fusion: fusion\weights\exp\e01_crcdnet_v2.pt, fusion\weights\exp\e02_unet_d4.pt
classifier: semantics\weights\classifier_dw.pt
Rows = fill | classifier. mean ± std over seed members (n). `nofill | rule` is N/A: the rule classifier needs complete optical.

## low_10 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.583 (n=1) | 0.41 | 0.28 | 0.65 | 0.79 | 0.79 | 0.572 |
| true | trained:classifier_dw (upper bound) | 0.773 (n=1) | 0.71 | 0.42 | 0.90 | 0.85 | 0.98 | 0.722 |
| gaussian | rule | 0.422 (n=1) | 0.27 | 0.23 | 0.57 | 0.56 | 0.48 | 0.549 |
| gaussian | trained:classifier_dw | 0.437 (n=1) | 0.54 | 0.20 | 0.29 | 0.46 | 0.69 | 0.665 |
| fusion:e01_crcdnet_v2 | rule | 0.451 (n=1) | 0.29 | 0.25 | 0.56 | 0.56 | 0.59 | 0.553 |
| fusion:e01_crcdnet_v2 | trained:classifier_dw | 0.412 (n=1) | 0.52 | 0.20 | 0.29 | 0.37 | 0.68 | 0.661 |
| fusion:e02_unet_d4 | rule | 0.427 (n=1) | 0.30 | 0.23 | 0.58 | 0.57 | 0.46 | 0.550 |
| fusion:e02_unet_d4 | trained:classifier_dw | 0.430 (n=1) | 0.57 | 0.21 | 0.28 | 0.42 | 0.68 | 0.664 |
| nofill | trained:classifier_dw | 0.448 (n=1) | 0.49 | 0.29 | 0.63 | 0.34 | 0.48 | 0.671 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:classifier_dw | +0.0109 | [-0.0753, +0.0888] | 0.441 |
| nofill vs fusion:e01_crcdnet_v2 | trained:classifier_dw | +0.0359 | [-0.0563, +0.1060] | 0.210 |
| fusion:e01_crcdnet_v2 vs gaussian | trained:classifier_dw | -0.0250 | [-0.0411, -0.0046] | 0.986 |
| nofill vs fusion:e02_unet_d4 | trained:classifier_dw | +0.0182 | [-0.0695, +0.0846] | 0.346 |
| fusion:e02_unet_d4 vs gaussian | trained:classifier_dw | -0.0073 | [-0.0232, +0.0141] | 0.735 |
| fusion:e01_crcdnet_v2 vs gaussian | rule | +0.0291 | [+0.0070, +0.0496] | 0.001 |
| fusion:e02_unet_d4 vs gaussian | rule | +0.0053 | [-0.0028, +0.0142] | 0.089 |

## headline_25 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.570 (n=1) | 0.44 | 0.34 | 0.59 | 0.62 | 0.85 | 0.572 |
| true | trained:classifier_dw (upper bound) | 0.710 (n=1) | 0.73 | 0.45 | 0.78 | 0.61 | 0.98 | 0.722 |
| gaussian | rule | 0.388 (n=1) | 0.31 | 0.27 | 0.52 | 0.42 | 0.42 | 0.509 |
| gaussian | trained:classifier_dw | 0.457 (n=1) | 0.55 | 0.21 | 0.32 | 0.47 | 0.73 | 0.629 |
| fusion:e01_crcdnet_v2 | rule | 0.435 (n=1) | 0.33 | 0.30 | 0.52 | 0.42 | 0.61 | 0.525 |
| fusion:e01_crcdnet_v2 | trained:classifier_dw | 0.431 (n=1) | 0.55 | 0.21 | 0.32 | 0.34 | 0.73 | 0.618 |
| fusion:e02_unet_d4 | rule | 0.396 (n=1) | 0.34 | 0.27 | 0.53 | 0.39 | 0.45 | 0.511 |
| fusion:e02_unet_d4 | trained:classifier_dw | 0.455 (n=1) | 0.58 | 0.21 | 0.31 | 0.41 | 0.76 | 0.628 |
| nofill | trained:classifier_dw | 0.439 (n=1) | 0.50 | 0.31 | 0.59 | 0.28 | 0.51 | 0.622 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:classifier_dw | -0.0184 | [-0.0748, +0.0256] | 0.815 |
| nofill vs fusion:e01_crcdnet_v2 | trained:classifier_dw | +0.0082 | [-0.0562, +0.0715] | 0.473 |
| fusion:e01_crcdnet_v2 vs gaussian | trained:classifier_dw | -0.0266 | [-0.0658, +0.0027] | 0.959 |
| nofill vs fusion:e02_unet_d4 | trained:classifier_dw | -0.0162 | [-0.0705, +0.0337] | 0.810 |
| fusion:e02_unet_d4 vs gaussian | trained:classifier_dw | -0.0022 | [-0.0277, +0.0295] | 0.576 |
| fusion:e01_crcdnet_v2 vs gaussian | rule | +0.0476 | [+0.0206, +0.0721] | 0.000 |
| fusion:e02_unet_d4 vs gaussian | rule | +0.0083 | [-0.0036, +0.0210] | 0.107 |

## medium_30 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.584 (n=1) | 0.43 | 0.31 | 0.62 | 0.72 | 0.84 | 0.572 |
| true | trained:classifier_dw (upper bound) | 0.750 (n=1) | 0.75 | 0.46 | 0.84 | 0.72 | 0.98 | 0.722 |
| gaussian | rule | 0.391 (n=1) | 0.30 | 0.26 | 0.56 | 0.47 | 0.37 | 0.500 |
| gaussian | trained:classifier_dw | 0.461 (n=1) | 0.60 | 0.24 | 0.37 | 0.41 | 0.69 | 0.607 |
| fusion:e01_crcdnet_v2 | rule | 0.447 (n=1) | 0.33 | 0.29 | 0.55 | 0.49 | 0.58 | 0.521 |
| fusion:e01_crcdnet_v2 | trained:classifier_dw | 0.427 (n=1) | 0.59 | 0.24 | 0.37 | 0.26 | 0.68 | 0.593 |
| fusion:e02_unet_d4 | rule | 0.398 (n=1) | 0.34 | 0.27 | 0.55 | 0.44 | 0.39 | 0.502 |
| fusion:e02_unet_d4 | trained:classifier_dw | 0.438 (n=1) | 0.61 | 0.24 | 0.35 | 0.30 | 0.68 | 0.598 |
| nofill | trained:classifier_dw | 0.447 (n=1) | 0.51 | 0.32 | 0.59 | 0.36 | 0.47 | 0.604 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:classifier_dw | -0.0142 | [-0.0744, +0.0458] | 0.776 |
| nofill vs fusion:e01_crcdnet_v2 | trained:classifier_dw | +0.0198 | [-0.0450, +0.0714] | 0.339 |
| fusion:e01_crcdnet_v2 vs gaussian | trained:classifier_dw | -0.0340 | [-0.0766, -0.0024] | 0.990 |
| nofill vs fusion:e02_unet_d4 | trained:classifier_dw | +0.0093 | [-0.0558, +0.0599] | 0.467 |
| fusion:e02_unet_d4 vs gaussian | trained:classifier_dw | -0.0235 | [-0.0537, +0.0106] | 0.911 |
| fusion:e01_crcdnet_v2 vs gaussian | rule | +0.0560 | [+0.0204, +0.0928] | 0.000 |
| fusion:e02_unet_d4 vs gaussian | rule | +0.0071 | [-0.0113, +0.0179] | 0.180 |

## high_60 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.588 (n=1) | 0.44 | 0.38 | 0.59 | 0.71 | 0.83 | 0.572 |
| true | trained:classifier_dw (upper bound) | 0.742 (n=1) | 0.73 | 0.48 | 0.81 | 0.71 | 0.98 | 0.722 |
| gaussian | rule | 0.388 (n=1) | 0.33 | 0.30 | 0.52 | 0.46 | 0.34 | 0.446 |
| gaussian | trained:classifier_dw | 0.400 (n=1) | 0.54 | 0.22 | 0.29 | 0.32 | 0.62 | 0.489 |
| fusion:e01_crcdnet_v2 | rule | 0.445 (n=1) | 0.34 | 0.35 | 0.51 | 0.46 | 0.56 | 0.481 |
| fusion:e01_crcdnet_v2 | trained:classifier_dw | 0.381 (n=1) | 0.55 | 0.24 | 0.30 | 0.18 | 0.63 | 0.475 |
| fusion:e02_unet_d4 | rule | 0.406 (n=1) | 0.37 | 0.31 | 0.53 | 0.43 | 0.39 | 0.456 |
| fusion:e02_unet_d4 | trained:classifier_dw | 0.385 (n=1) | 0.56 | 0.21 | 0.29 | 0.22 | 0.65 | 0.478 |
| nofill | trained:classifier_dw | 0.402 (n=1) | 0.48 | 0.33 | 0.51 | 0.31 | 0.38 | 0.498 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:classifier_dw | +0.0022 | [-0.0750, +0.0858] | 0.537 |
| nofill vs fusion:e01_crcdnet_v2 | trained:classifier_dw | +0.0211 | [-0.0543, +0.0891] | 0.322 |
| fusion:e01_crcdnet_v2 vs gaussian | trained:classifier_dw | -0.0189 | [-0.0531, +0.0181] | 0.852 |
| nofill vs fusion:e02_unet_d4 | trained:classifier_dw | +0.0175 | [-0.0466, +0.0898] | 0.374 |
| fusion:e02_unet_d4 vs gaussian | trained:classifier_dw | -0.0153 | [-0.0356, +0.0144] | 0.880 |
| fusion:e01_crcdnet_v2 vs gaussian | rule | +0.0572 | [+0.0186, +0.0968] | 0.000 |
| fusion:e02_unet_d4 vs gaussian | rule | +0.0180 | [+0.0007, +0.0386] | 0.020 |
