# Land-cover benchmark on val (mIoU vs Dynamic World, weak labels)
fusion: fusion\weights\exp\p2_crcdnet_s0.pt, fusion\weights\exp\p2_crcdnet_s1.pt, fusion\weights\exp\p2_crcdnet_s2.pt, fusion\weights\exp\p2_crcdnet_s3.pt, fusion\weights\exp\p2_unet_full_s0.pt
classifier: semantics\weights\exp\c01_p2_saropt_s0.pt
Rows = fill | classifier. mean ± std over seed members (n). `nofill | rule` is N/A: the rule classifier needs complete optical.

## low_10 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.583 (n=1) | 0.41 | 0.28 | 0.65 | 0.79 | 0.79 | 0.572 |
| true | trained:c01_p2_saropt (upper bound) | 0.622 (n=1) | 0.68 | 0.41 | 0.77 | 0.31 | 0.93 | 0.600 |
| gaussian | rule | 0.422 (n=1) | 0.27 | 0.23 | 0.57 | 0.56 | 0.48 | 0.549 |
| gaussian | trained:c01_p2_saropt | 0.350 (n=1) | 0.48 | 0.19 | 0.28 | 0.20 | 0.60 | 0.554 |
| fusion:p2_crcdnet | rule | 0.426 ± 0.004 (n=4) | 0.28 | 0.23 | 0.57 | 0.56 | 0.49 | 0.549 ± 0.001 |
| fusion:p2_crcdnet | trained:c01_p2_saropt | 0.414 ± 0.014 (n=4) | 0.50 | 0.19 | 0.33 | 0.39 | 0.66 | 0.564 ± 0.002 |
| fusion:p2_unet_full | rule | 0.427 (n=1) | 0.31 | 0.22 | 0.58 | 0.56 | 0.47 | 0.549 |
| fusion:p2_unet_full | trained:c01_p2_saropt | 0.396 (n=1) | 0.57 | 0.18 | 0.30 | 0.27 | 0.66 | 0.562 |
| nofill | trained:c01_p2_saropt | 0.439 (n=1) | 0.46 | 0.28 | 0.65 | 0.21 | 0.60 | 0.571 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | +0.0895 | [+0.0391, +0.1364] | 0.001 |
| nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt | +0.0254 | [-0.0088, +0.0512] | 0.076 |
| fusion:p2_crcdnet vs gaussian | trained:c01_p2_saropt | +0.0641 | [+0.0287, +0.1049] | 0.000 |
| nofill vs fusion:p2_unet_full | trained:c01_p2_saropt | +0.0437 | [+0.0059, +0.0700] | 0.012 |
| fusion:p2_unet_full vs gaussian | trained:c01_p2_saropt | +0.0458 | [+0.0099, +0.0903] | 0.005 |
| fusion:p2_crcdnet vs gaussian | rule | +0.0034 | [-0.0046, +0.0092] | 0.210 |
| fusion:p2_unet_full vs gaussian | rule | +0.0045 | [-0.0048, +0.0172] | 0.179 |

## headline_25 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.570 (n=1) | 0.44 | 0.34 | 0.59 | 0.62 | 0.85 | 0.572 |
| true | trained:c01_p2_saropt (upper bound) | 0.594 (n=1) | 0.67 | 0.41 | 0.67 | 0.26 | 0.96 | 0.600 |
| gaussian | rule | 0.388 (n=1) | 0.31 | 0.27 | 0.52 | 0.42 | 0.42 | 0.509 |
| gaussian | trained:c01_p2_saropt | 0.358 (n=1) | 0.48 | 0.20 | 0.29 | 0.17 | 0.64 | 0.515 |
| fusion:p2_crcdnet | rule | 0.396 ± 0.006 (n=4) | 0.33 | 0.27 | 0.52 | 0.40 | 0.46 | 0.511 ± 0.002 |
| fusion:p2_crcdnet | trained:c01_p2_saropt | 0.407 ± 0.013 (n=4) | 0.51 | 0.20 | 0.32 | 0.29 | 0.71 | 0.534 ± 0.005 |
| fusion:p2_unet_full | rule | 0.402 (n=1) | 0.34 | 0.25 | 0.53 | 0.41 | 0.48 | 0.513 |
| fusion:p2_unet_full | trained:c01_p2_saropt | 0.391 (n=1) | 0.55 | 0.18 | 0.30 | 0.20 | 0.72 | 0.528 |
| nofill | trained:c01_p2_saropt | 0.441 (n=1) | 0.49 | 0.31 | 0.60 | 0.15 | 0.67 | 0.548 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | +0.0838 | [+0.0180, +0.1518] | 0.004 |
| nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt | +0.0348 | [-0.0194, +0.0839] | 0.106 |
| fusion:p2_crcdnet vs gaussian | trained:c01_p2_saropt | +0.0490 | [+0.0256, +0.0799] | 0.000 |
| nofill vs fusion:p2_unet_full | trained:c01_p2_saropt | +0.0500 | [-0.0011, +0.0938] | 0.028 |
| fusion:p2_unet_full vs gaussian | trained:c01_p2_saropt | +0.0337 | [+0.0030, +0.0764] | 0.013 |
| fusion:p2_crcdnet vs gaussian | rule | +0.0078 | [+0.0002, +0.0173] | 0.022 |
| fusion:p2_unet_full vs gaussian | rule | +0.0144 | [-0.0020, +0.0341] | 0.050 |

## medium_30 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.584 (n=1) | 0.43 | 0.31 | 0.62 | 0.72 | 0.84 | 0.572 |
| true | trained:c01_p2_saropt (upper bound) | 0.630 (n=1) | 0.70 | 0.42 | 0.72 | 0.37 | 0.95 | 0.600 |
| gaussian | rule | 0.391 (n=1) | 0.30 | 0.26 | 0.56 | 0.47 | 0.37 | 0.500 |
| gaussian | trained:c01_p2_saropt | 0.373 (n=1) | 0.54 | 0.22 | 0.36 | 0.17 | 0.57 | 0.499 |
| fusion:p2_crcdnet | rule | 0.400 ± 0.007 (n=4) | 0.32 | 0.26 | 0.55 | 0.46 | 0.41 | 0.503 ± 0.002 |
| fusion:p2_crcdnet | trained:c01_p2_saropt | 0.404 ± 0.012 (n=4) | 0.55 | 0.22 | 0.38 | 0.25 | 0.61 | 0.512 ± 0.005 |
| fusion:p2_unet_full | rule | 0.397 (n=1) | 0.34 | 0.25 | 0.55 | 0.45 | 0.40 | 0.501 |
| fusion:p2_unet_full | trained:c01_p2_saropt | 0.403 (n=1) | 0.58 | 0.20 | 0.36 | 0.21 | 0.67 | 0.511 |
| nofill | trained:c01_p2_saropt | 0.443 (n=1) | 0.50 | 0.32 | 0.61 | 0.14 | 0.64 | 0.528 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | +0.0703 | [+0.0126, +0.1342] | 0.008 |
| nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt | +0.0395 | [-0.0116, +0.0901] | 0.062 |
| fusion:p2_crcdnet vs gaussian | trained:c01_p2_saropt | +0.0308 | [+0.0132, +0.0553] | 0.001 |
| nofill vs fusion:p2_unet_full | trained:c01_p2_saropt | +0.0405 | [-0.0075, +0.0778] | 0.048 |
| fusion:p2_unet_full vs gaussian | trained:c01_p2_saropt | +0.0298 | [+0.0007, +0.0797] | 0.023 |
| fusion:p2_crcdnet vs gaussian | rule | +0.0092 | [-0.0002, +0.0170] | 0.028 |
| fusion:p2_unet_full vs gaussian | rule | +0.0066 | [-0.0068, +0.0196] | 0.193 |

## high_60 (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.588 (n=1) | 0.44 | 0.38 | 0.59 | 0.71 | 0.83 | 0.572 |
| true | trained:c01_p2_saropt (upper bound) | 0.604 (n=1) | 0.68 | 0.44 | 0.68 | 0.29 | 0.94 | 0.600 |
| gaussian | rule | 0.388 (n=1) | 0.33 | 0.30 | 0.52 | 0.46 | 0.34 | 0.446 |
| gaussian | trained:c01_p2_saropt | 0.338 (n=1) | 0.50 | 0.20 | 0.27 | 0.17 | 0.55 | 0.421 |
| fusion:p2_crcdnet | rule | 0.402 ± 0.009 (n=4) | 0.33 | 0.30 | 0.52 | 0.45 | 0.40 | 0.454 ± 0.005 |
| fusion:p2_crcdnet | trained:c01_p2_saropt | 0.383 ± 0.018 (n=4) | 0.53 | 0.22 | 0.31 | 0.25 | 0.60 | 0.454 ± 0.013 |
| fusion:p2_unet_full | rule | 0.399 (n=1) | 0.35 | 0.28 | 0.53 | 0.44 | 0.40 | 0.451 |
| fusion:p2_unet_full | trained:c01_p2_saropt | 0.364 (n=1) | 0.55 | 0.16 | 0.29 | 0.16 | 0.65 | 0.439 |
| nofill | trained:c01_p2_saropt | 0.415 (n=1) | 0.48 | 0.35 | 0.53 | 0.09 | 0.62 | 0.475 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | +0.0769 | [+0.0111, +0.1494] | 0.012 |
| nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt | +0.0321 | [-0.0258, +0.1012] | 0.135 |
| fusion:p2_crcdnet vs gaussian | trained:c01_p2_saropt | +0.0448 | [+0.0215, +0.0776] | 0.000 |
| nofill vs fusion:p2_unet_full | trained:c01_p2_saropt | +0.0512 | [-0.0086, +0.1104] | 0.046 |
| fusion:p2_unet_full vs gaussian | trained:c01_p2_saropt | +0.0257 | [-0.0038, +0.0705] | 0.052 |
| fusion:p2_crcdnet vs gaussian | rule | +0.0136 | [+0.0002, +0.0308] | 0.023 |
| fusion:p2_unet_full vs gaussian | rule | +0.0108 | [-0.0067, +0.0343] | 0.123 |
