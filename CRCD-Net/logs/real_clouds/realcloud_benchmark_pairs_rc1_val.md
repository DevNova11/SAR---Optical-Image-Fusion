# Real-cloud land-cover benchmark (pairs)

Caveat: pairs mode: the target is the nearest clear acquisition (t_ref), not the hidden pixels of date t. Real change, phenology, illumination and haze between t and t_ref count as error for every method; compare methods, not absolute numbers. visible_floor = the cloudy scene's visible pixels vs the reference. S2 is one acquisition and S1 a 1-3 scene median, unlike the +/-45-day training composites.

# Land-cover benchmark on val (mIoU vs Dynamic World, weak labels)
fusion: fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt, fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt, fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt, fusion/weights/exp/p2_crcdnet_s0.pt
classifier: semantics/weights/exp/c01_p2_saropt_s0.pt, semantics/weights/exp/c01_p2_saropt_s1.pt, semantics/weights/exp/c01_p2_saropt_s2.pt
Rows = fill | classifier. mean ± std over seed members (n). `nofill | rule` is N/A: the rule classifier needs complete optical.

## real (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.574 (n=1) | 0.43 | 0.35 | 0.53 | 0.84 | 0.73 | 0.579 |
| true | trained:c01_p2_saropt (upper bound) | 0.647 ± 0.100 (n=3) | 0.69 | 0.50 | 0.59 | 0.54 | 0.91 | 0.670 ± 0.074 |
| gaussian | rule | 0.374 (n=1) | 0.17 | 0.29 | 0.47 | 0.66 | 0.27 | 0.434 |
| gaussian | trained:c01_p2_saropt | 0.292 ± 0.044 (n=3) | 0.31 | 0.26 | 0.33 | 0.18 | 0.37 | 0.432 ± 0.037 |
| fusion:p2_crcdnet | rule | 0.375 (n=1) | 0.21 | 0.28 | 0.46 | 0.63 | 0.29 | 0.431 |
| fusion:p2_crcdnet | trained:c01_p2_saropt | 0.284 ± 0.027 (n=3) | 0.30 | 0.24 | 0.31 | 0.20 | 0.37 | 0.429 ± 0.024 |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | 0.359 ± 0.004 (n=3) | 0.20 | 0.29 | 0.47 | 0.55 | 0.29 | 0.423 ± 0.004 |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | 0.314 ± 0.006 (n=9) | 0.33 | 0.24 | 0.35 | 0.22 | 0.43 | 0.447 ± 0.012 |
| nofill | trained:c01_p2_saropt | 0.370 ± 0.036 (n=3) | 0.35 | 0.32 | 0.51 | 0.26 | 0.41 | 0.471 ± 0.023 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | +0.0801 | [+0.0262, +0.1334] | 0.001 |
| nofill vs fusion:p2_crcdnet | trained:c01_p2_saropt | +0.0870 | [+0.0314, +0.1412] | 0.001 |
| fusion:p2_crcdnet vs gaussian | trained:c01_p2_saropt | -0.0069 | [-0.0172, +0.0030] | 0.909 |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | +0.0569 | [+0.0071, +0.1046] | 0.011 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | trained:c01_p2_saropt | +0.0232 | [+0.0055, +0.0488] | 0.001 |
| fusion:p2_crcdnet vs gaussian | rule | +0.0002 | [-0.0198, +0.0206] | 0.534 |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian | rule | -0.0160 | [-0.0433, +0.0059] | 0.938 |

Time gap |t_ref - t| over 24 pairs: mean 4.9 d, max 10 d. Labels are Dynamic World at t_ref.
