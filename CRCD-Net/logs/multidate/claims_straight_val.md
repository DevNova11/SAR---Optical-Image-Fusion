# Claims about the multi-date fill, the straight fit (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)

### drawn clouds, 25%
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| multi-date fill vs Gaussian fill | +6.6049 | [+5.3199, +7.8876] | [+4.5126, +8.6559] | 0.0002 | 0.0014 | 0.0312 | 100% | +2.00 | **real** |
| multi-date fill vs the study's fill (mean of its 3 seeds) | +5.9183 | [+4.6838, +7.1516] | [+3.8055, +7.7920] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.86 | **real** |
| the same from earlier dates only vs Gaussian fill | +5.9472 | [+4.5421, +7.3948] | [+3.8542, +8.0084] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.85 | **real** |
| multi-date fill with radar vs without | +0.1575 | [+0.0833, +0.2352] | [+0.0578, +0.2571] | 0.0002 | 0.0014 | 0.0312 | 100% | +0.81 | **real** |
| other dates 25% cloudy too vs Gaussian fill | +5.5516 | [+4.5332, +6.5546] | [+3.8815, +6.9719] | 0.0002 | 0.0014 | 0.0312 | 100% | +2.12 | **real** |
| other dates 60% cloudy too vs Gaussian fill | +3.2683 | [+2.4119, +4.2465] | [+2.0374, +4.8136] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.36 | **real** |
| a network on top of the straight fill vs that fill | +0.1081 | [+0.0369, +0.1757] | [+0.0428, +0.1750] | 0.0002 | 0.0014 | 0.0312 | 100% | +0.61 | **real** |

### real clouds
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| multi-date fill vs Gaussian fill | +4.8083 | [+3.2484, +6.6286] | [+2.4644, +7.9546] | 0.0002 | 0.0004 | 0.0312 | 100% | +1.10 | **real** |
| multi-date fill vs the study's fill (mean of its 3 seeds) | +4.1108 | [+2.4650, +6.0481] | [+1.7267, +7.5848] | 0.0002 | 0.0004 | 0.0312 | 100% | +0.89 | **real** |

### an image of the same days
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| with it vs without, whole gap, 25% cloud | +1.1148 | [+0.7280, +1.5691] | [+0.6270, +1.6694] | 0.0002 | 0.0008 | 0.0312 | 100% | +1.02 | **real** |
| with it vs without, whole gap, 60% cloud | +1.0673 | [+0.7719, +1.3659] | [+0.7220, +1.4410] | 0.0002 | 0.0008 | 0.0312 | 100% | +1.41 | **real** |
| with it vs without, where it shows the ground, 25% | +3.0401 | [+2.2558, +3.8184] | [+2.2285, +3.9424] | 0.0002 | 0.0008 | 0.0312 | 100% | +1.50 | **real** |
| pasted in as it is vs the fill without it, same ground | -4.3917 | [-6.4015, -2.4675] | [-6.6904, -1.8714] | 0.001 | 0.001 | 0.0625 | 17% | -0.88 | **real** |

### land cover (mIoU against Dynamic World)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| class-balanced classifier: after the multi-date fill vs gap left open, 25% | +0.2440 | [+0.1761, +0.3144] | [+0.0955, +0.2994] | 0.0002 | 0.0018 | 0.0625 | 83% | +1.52 | **real** |
| the study's classifier: the same | +0.1914 | [+0.1221, +0.2543] | [+0.0947, +0.2427] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.52 | **real** |
| class-balanced classifier: the same, real clouds | +0.2765 | [+0.1911, +0.3414] | [-0.0045, +0.3405] | 0.0754 | 0.151 | 0.188 | 67% | +0.66 | **suggestive** |
| the study's classifier: the same, real clouds | +0.1612 | [+0.0950, +0.2159] | [+0.0107, +0.2148] | 0.019 | 0.057 | 0.125 | 67% | +0.84 | **suggestive** |
| updated map vs our map after the fill, 25% | +0.1099 | [+0.0770, +0.1515] | [+0.0617, +0.1981] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.55 | **real** |
| updated map vs our map after the fill, real clouds | +0.1931 | [+0.1420, +0.2430] | [+0.1267, +0.2628] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.64 | **real** |
| updated map vs the old maps alone, 25% | +0.0076 | [-0.0189, +0.0415] | [+0.0043, +0.0434] | 0.0048 | 0.0192 | 0.0938 | 83% | +0.79 | **negligible** |
| updated map vs the old maps alone, real clouds | -0.0104 | [-0.0239, +0.0070] | [-0.0247, +0.0172] | 0.8 | 0.8 | 0.312 | 67% | +0.55 | **noise** |
| updated map vs the old maps alone, 25%, earlier dates only | +0.0695 | [+0.0155, +0.1156] | [+0.0067, +0.1331] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.81 | **real** |

### the curved fit against the straight one
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 25 squares that nothing was chosen on, one other date, drawn 25% cloud | +0.3585 | [+0.2459, +0.4871] | [+0.2241, +0.5275] | 0.0002 | 0.0006 | 1e-05 | 88% | +0.83 | **real** |
| validation sites, all other dates, drawn 25% cloud | +0.3337 | [+0.0985, +0.6038] | [+0.0066, +0.7197] | 0.0446 | 0.056 | 0.219 | 67% | +0.51 | **suggestive** |
| validation sites, real clouds | +0.3522 | [+0.1018, +0.5997] | [+0.0149, +0.7011] | 0.028 | 0.056 | 0.125 | 67% | +0.56 | **suggestive** |

Land-cover scores are agreement with Dynamic World, not accuracy against ground truth.
