# Claims about the multi-date fill (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)

### drawn clouds, 25%
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| multi-date fill vs Gaussian fill | +6.9386 | [+5.5968, +8.3038] | [+4.6281, +9.2490] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.97 | **real** |
| multi-date fill vs the study's fill (mean of its 3 seeds) | +6.2520 | [+4.9709, +7.5665] | [+4.0739, +8.3910] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.87 | **real** |
| the same from earlier dates only vs Gaussian fill | +6.3349 | [+4.8390, +7.9352] | [+3.9588, +8.7111] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.82 | **real** |
| multi-date fill with radar vs without | +0.3735 | [+0.1806, +0.6236] | [+0.1335, +0.6467] | 0.0002 | 0.0014 | 0.0625 | 83% | +0.64 | **real** |
| other dates 25% cloudy too vs Gaussian fill | +5.7840 | [+4.7391, +6.8000] | [+4.0251, +7.3697] | 0.0002 | 0.0014 | 0.0312 | 100% | +2.18 | **real** |
| other dates 60% cloudy too vs Gaussian fill | +3.3109 | [+2.4388, +4.3104] | [+2.0471, +4.9153] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.36 | **real** |
| a network on top of the straight fill vs that fill | +0.1081 | [+0.0369, +0.1757] | [+0.0428, +0.1750] | 0.0002 | 0.0014 | 0.0312 | 100% | +0.61 | **real** |

### real clouds
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| multi-date fill vs Gaussian fill | +5.1605 | [+3.6405, +6.9076] | [+2.7821, +8.1233] | 0.0002 | 0.0004 | 0.0312 | 100% | +1.22 | **real** |
| multi-date fill vs the study's fill (mean of its 3 seeds) | +4.4631 | [+2.8752, +6.3094] | [+2.0920, +7.8190] | 0.0002 | 0.0004 | 0.0312 | 100% | +1.00 | **real** |

### an image of the same days
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| with it vs without, whole gap, 25% cloud | +1.2546 | [+0.8482, +1.7328] | [+0.8041, +1.7348] | 0.0002 | 0.0008 | 0.0312 | 100% | +1.10 | **real** |
| with it vs without, whole gap, 60% cloud | +1.0454 | [+0.7463, +1.3574] | [+0.7166, +1.3811] | 0.0002 | 0.0008 | 0.0312 | 100% | +1.34 | **real** |
| with it vs without, where it shows the ground, 25% | +3.3164 | [+2.5430, +4.0595] | [+2.6875, +4.0480] | 0.0002 | 0.0008 | 0.0312 | 100% | +1.69 | **real** |
| pasted in as it is vs the fill without it, same ground | -4.5384 | [-6.5593, -2.6066] | [-6.7826, -2.0621] | 0.0006 | 0.0008 | 0.0625 | 17% | -0.90 | **real** |

### land cover (mIoU against Dynamic World)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| class-balanced classifier: after the multi-date fill vs gap left open, 25% | +0.2468 | [+0.1791, +0.3159] | [+0.0663, +0.3009] | 0.0004 | 0.0018 | 0.0625 | 83% | +1.27 | **real** |
| the study's classifier: the same | +0.1945 | [+0.1218, +0.2599] | [+0.0834, +0.2454] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.33 | **real** |
| class-balanced classifier: the same, real clouds | +0.2861 | [+0.2005, +0.3506] | [+0.0207, +0.3514] | 0.0088 | 0.0176 | 0.156 | 67% | +0.74 | **real** |
| the study's classifier: the same, real clouds | +0.1802 | [+0.1155, +0.2327] | [+0.0359, +0.2312] | 0.0002 | 0.0018 | 0.0938 | 83% | +1.04 | **real** |
| updated map vs our map after the fill, 25% | +0.1080 | [+0.0768, +0.1491] | [+0.0592, +0.2052] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.44 | **real** |
| updated map vs our map after the fill, real clouds | +0.1826 | [+0.1346, +0.2294] | [+0.1091, +0.2399] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.47 | **real** |
| updated map vs the old maps alone, 25% | +0.0084 | [-0.0179, +0.0419] | [+0.0049, +0.0409] | 0.001 | 0.003 | 0.125 | 83% | +0.77 | **negligible** |
| updated map vs the old maps alone, real clouds | -0.0107 | [-0.0243, +0.0062] | [-0.0245, +0.0196] | 0.858 | 0.858 | 0.344 | 67% | +0.49 | **noise** |
| updated map vs the old maps alone, 25%, earlier dates only | +0.0668 | [+0.0174, +0.1101] | [+0.0086, +0.1299] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.81 | **real** |

### the curved fit against the straight one
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 25 squares that nothing was chosen on, one other date, drawn 25% cloud | +0.3585 | [+0.2459, +0.4871] | [+0.2241, +0.5275] | 0.0002 | 0.0006 | 1e-05 | 88% | +0.83 | **real** |
| validation sites, all other dates, drawn 25% cloud | +0.3337 | [+0.0985, +0.6038] | [+0.0066, +0.7197] | 0.0446 | 0.056 | 0.219 | 67% | +0.51 | **suggestive** |
| validation sites, real clouds | +0.3522 | [+0.1018, +0.5997] | [+0.0149, +0.7011] | 0.028 | 0.056 | 0.125 | 67% | +0.56 | **suggestive** |

Land-cover scores are agreement with Dynamic World, not accuracy against ground truth.
