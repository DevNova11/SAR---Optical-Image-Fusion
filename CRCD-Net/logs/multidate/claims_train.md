# Claims about the multi-date fill (post hoc, real clouds at training sites, with models that never saw the region except where a line says so; verdicts by the rule in evaluation/stats.py)

### fills
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| multi-date fill vs Gaussian fill | +3.9706 | [+3.5189, +4.4161] | [+3.2466, +4.6452] | 0.0002 | 0.001 | 1e-05 | 96% | +1.78 | **real** |
| multi-date fill vs the study's fill (mean of its 3 seeds, trained on these sites) | +3.2831 | [+2.8479, +3.7083] | [+2.6213, +3.9283] | 0.0002 | 0.001 | 1e-05 | 96% | +1.54 | **real** |
| the study's fill trained without the region (mean of 3 seeds) vs Gaussian fill | +0.3124 | [+0.1340, +0.4678] | [+0.0317, +0.5351] | 0.0324 | 0.0648 | 0.0272 | 83% | +0.38 | **suggestive** |
| the curved fit vs the straight one | +0.3884 | [+0.2393, +0.5373] | [+0.2241, +0.5536] | 0.0002 | 0.001 | 0.00019 | 83% | +0.53 | **real** |
| multi-date fill with radar vs without | +0.0646 | [-0.0209, +0.1519] | [-0.0281, +0.1728] | 0.202 | 0.202 | 0.254 | 52% | +0.15 | **noise** |

### land cover (mIoU against Dynamic World)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| class-balanced recipe: after the multi-date fill vs gap left open | +0.2631 | [+0.1625, +0.3423] | [+0.1134, +0.3642] | 0.0002 | 0.0008 | 7e-05 | 78% | +0.84 | **real** |
| the study's recipe: the same | +0.2547 | [+0.1548, +0.3305] | [+0.1067, +0.3336] | 0.0002 | 0.0008 | 0.0001 | 83% | +0.81 | **real** |
| updated map vs our map after the fill | +0.1212 | [+0.0423, +0.2150] | [+0.0521, +0.2303] | 0.0004 | 0.0008 | 3e-05 | 91% | +1.32 | **real** |
| updated map vs the old maps alone | +0.0344 | [+0.0157, +0.0535] | [+0.0097, +0.0594] | 0.006 | 0.006 | 0.629 | 65% | +0.10 | **suggestive** |

### an image of the same days
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| with it vs without, whole gap, 25% cloud | +1.2439 | [+1.0446, +1.4479] | [+1.0110, +1.4737] | 0.0002 | 0.0008 | 1e-05 | 96% | +1.26 | **real** |
| with it vs without, whole gap, 60% cloud | +1.3703 | [+1.1902, +1.5663] | [+1.1039, +1.6400] | 0.0002 | 0.0008 | 1e-05 | 96% | +1.49 | **real** |
| with it vs without, where it shows the ground, 25% | +3.3306 | [+2.8624, +3.8025] | [+2.7423, +3.8618] | 0.0002 | 0.0008 | 1e-05 | 100% | +1.45 | **real** |
| pasted in as it is vs the fill without it, same ground | -3.4343 | [-4.5356, -2.4039] | [-5.2856, -1.8440] | 0.0002 | 0.0008 | 9e-05 | 17% | -0.65 | **real** |

Land-cover scores are agreement with Dynamic World, not accuracy against ground truth.
