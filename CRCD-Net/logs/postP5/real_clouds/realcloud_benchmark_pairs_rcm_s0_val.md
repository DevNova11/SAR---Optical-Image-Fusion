# Real-cloud land-cover benchmark (pairs)

Caveat: pairs mode: the target is the nearest clear acquisition (t_ref), not the hidden pixels of date t. Real change, phenology, illumination and haze between t and t_ref count as error for every method; compare methods, not absolute numbers. visible_floor = the cloudy scene's visible pixels vs the reference. S2 is one acquisition and S1 a 1-3 scene median, unlike the +/-45-day training composites.

# Land-cover benchmark on val (mIoU vs Dynamic World, weak labels)
fusion: fusion/weights/postP5/m1_long3k_s0.pt, fusion/weights/postP5/m3_long3k_sardrop_s0.pt
classifier: semantics/weights/exp/c01_p2_saropt_s0.pt
Rows = fill | classifier. mean ± std over seed members (n). `nofill | rule` is N/A: the rule classifier needs complete optical.

## real (scored on hidden pixels; last column = whole scene)
| pipeline | mIoU hidden | Forest | Agriculture | Urban | Bare Land | Water | mIoU whole scene |
|---|---|---|---|---|---|---|---|
| true | rule (upper bound) | 0.574 (n=1) | 0.43 | 0.35 | 0.53 | 0.84 | 0.73 | 0.579 |
| true | trained:c01_p2_saropt (upper bound) | 0.532 (n=1) | 0.68 | 0.50 | 0.45 | 0.17 | 0.87 | 0.585 |
| gaussian | rule | 0.374 (n=1) | 0.17 | 0.29 | 0.47 | 0.66 | 0.27 | 0.434 |
| gaussian | trained:c01_p2_saropt | 0.241 (n=1) | 0.29 | 0.25 | 0.29 | 0.07 | 0.30 | 0.391 |
| fusion:m1_long3k | rule | 0.379 (n=1) | 0.19 | 0.33 | 0.48 | 0.55 | 0.34 | 0.432 |
| fusion:m1_long3k | trained:c01_p2_saropt | 0.305 (n=1) | 0.35 | 0.25 | 0.33 | 0.16 | 0.43 | 0.428 |
| fusion:m3_long3k_sardrop | rule | 0.381 (n=1) | 0.19 | 0.33 | 0.48 | 0.58 | 0.31 | 0.436 |
| fusion:m3_long3k_sardrop | trained:c01_p2_saropt | 0.306 (n=1) | 0.34 | 0.26 | 0.34 | 0.16 | 0.44 | 0.428 |
| nofill | trained:c01_p2_saropt | 0.383 (n=1) | 0.42 | 0.32 | 0.53 | 0.27 | 0.38 | 0.474 |

| contrast (hidden px) | mIoU diff | scene 95% CI | P(diff<=0) |
|---|---|---|---|
| nofill vs gaussian | trained:c01_p2_saropt | +0.1422 | [+0.0764, +0.2220] | 0.000 |
| nofill vs fusion:m1_long3k | trained:c01_p2_saropt | +0.0786 | [+0.0401, +0.1059] | 0.000 |
| fusion:m1_long3k vs gaussian | trained:c01_p2_saropt | +0.0636 | [+0.0203, +0.1329] | 0.000 |
| nofill vs fusion:m3_long3k_sardrop | trained:c01_p2_saropt | +0.0775 | [+0.0399, +0.1050] | 0.000 |
| fusion:m3_long3k_sardrop vs gaussian | trained:c01_p2_saropt | +0.0647 | [+0.0237, +0.1334] | 0.000 |
| fusion:m1_long3k vs gaussian | rule | +0.0045 | [-0.0271, +0.0279] | 0.422 |
| fusion:m3_long3k_sardrop vs gaussian | rule | +0.0064 | [-0.0170, +0.0207] | 0.267 |

Time gap |t_ref - t| over 24 pairs: mean 4.9 d, max 10 d. Labels are Dynamic World at t_ref.
