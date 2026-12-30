# The fills at 100 places drawn by lot (post hoc; docs/experiments.md, section AD.3; verdicts by the rule in evaluation/stats.py)

| claim | scenes | difference in dB [95% interval over sites] | sites ahead | p (Holm) | verdict |
|---|---|---|---|---|---|
| the study's network against the Gaussian fill | 200 | +0.53 [+0.41, +0.66] | 86 of 100 | 0.001 | **real** |
| the web app's network against the Gaussian fill | 200 | +0.61 [+0.48, +0.75] | 92 of 100 | 0.001 | **real** |
| the multi-date fill, one other date, against the Gaussian fill | 194 | +4.50 [+3.95, +5.06] | 96 of 97 | 0.001 | **real** |
| the multi-date fill, one other date, against the study's network | 194 | +3.98 [+3.46, +4.52] | 95 of 97 | 0.001 | **real** |

| places | the study's network | the web app's network | the multi-date fill |
|---|---|---|---|
| all | +0.53 [+0.41, +0.66], ahead on 84% of 200 | +0.61 [+0.48, +0.74], ahead on 88% of 200 | +4.50 [+3.95, +5.06], ahead on 98% of 194 |
| Agriculture | +0.51 [+0.36, +0.66], ahead on 90% of 48 | +0.59 [+0.44, +0.74], ahead on 94% of 48 | +3.12 [+2.48, +3.82], ahead on 98% of 48 |
| Urban | +0.29 [+0.14, +0.45], ahead on 81% of 32 | +0.34 [+0.19, +0.51], ahead on 81% of 32 | +3.57 [+2.66, +4.56], ahead on 100% of 32 |
| Forest | +0.39 [+0.24, +0.54], ahead on 88% of 34 | +0.50 [+0.35, +0.63], ahead on 88% of 34 | +3.98 [+2.99, +5.06], ahead on 100% of 32 |
| Water | +1.22 [+0.79, +1.66], ahead on 87% of 38 | +1.27 [+0.78, +1.76], ahead on 87% of 38 | +7.20 [+5.55, +8.88], ahead on 97% of 34 |
| Bare Land | +0.28 [+0.13, +0.43], ahead on 77% of 48 | +0.37 [+0.21, +0.54], ahead on 85% of 48 | +4.92 [+3.91, +5.99], ahead on 98% of 48 |
| South Asia | +0.62 [+0.48, +0.77], ahead on 89% of 156 | +0.70 [+0.56, +0.85], ahead on 90% of 156 | +3.86 [+3.36, +4.42], ahead on 98% of 152 |
| Arabia | +0.23 [+0.05, +0.43], ahead on 68% of 44 | +0.30 [+0.10, +0.50], ahead on 77% of 44 | +6.78 [+5.48, +8.15], ahead on 100% of 42 |
| December to mid-March | +0.52 [+0.39, +0.66], ahead on 82% of 100 | +0.61 [+0.46, +0.76], ahead on 87% of 100 | +4.29 [+3.74, +4.85], ahead on 99% of 97 |
| April to November | +0.55 [+0.41, +0.69], ahead on 87% of 100 | +0.62 [+0.48, +0.76], ahead on 88% of 100 | +4.70 [+4.11, +5.36], ahead on 98% of 97 |
| set aside | +0.60 [+0.37, +0.86], ahead on 86% of 50 | +0.72 [+0.47, +0.99], ahead on 90% of 50 | +4.66 [+3.69, +5.80], ahead on 100% of 48 |

The multi-date fill's own expectation held within 2.5 dB on 86% of 194 scenes; 6% came out worse than that. Median difference +0.2 dB.
Seasons, validation: of 24 scenes, 16 have only other dates of the same time of year (30 days), 4 have none of it.
Seasons, drawn: of 200 scenes, 2 have only other dates of the same time of year (30 days), 198 have none of it.

Mean PSNR in dB: gaussian 22.63, study 23.17, v2 23.25, multidate 27.17.
