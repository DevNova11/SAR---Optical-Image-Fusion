### v2_s2: out-of-region check (LORO pooled, 115 scenes, headline_25, region bootstrap, Holm over 3)

| claim | diff | 95% CI | clusters | p (Holm) | verdict |
|---|---|---|---|---|---|
| v2_s2 vs Gaussian fill, LORO pooled [psnr] | +0.284 | [+0.028, +0.434] | 6 | 0.136 | **suggestive** |
| baseline recipe (3-seed mean) vs Gaussian fill, LORO pooled [psnr] | +0.217 | [-0.227, +0.442] | 6 | 0.553 | **suggestive** |
| v2_s2 vs baseline recipe (3-seed mean), LORO pooled [psnr] | +0.066 | [-0.086, +0.293] | 6 | 0.574 | **noise** |

Rule: kept if candidate − baseline ≥ −0.1 dB (point estimate; fixed 2026-12-20): +0.066 dB → **kept**.

By held-out region (scene means, descriptive, no test; candidate ahead in 3 of 6):

| region | scenes | candidate − baseline | candidate − Gaussian | baseline − Gaussian | pooled without it |
|---|---|---|---|---|---|
| deccan_south | 22 | -0.040 | +0.392 | +0.432 | +0.091 |
| east_coast | 28 | +0.001 | +0.446 | +0.445 | +0.087 |
| gulf | 10 | -0.186 | -0.268 | -0.082 | +0.090 |
| northwest | 16 | +0.663 | -0.151 | -0.815 | -0.030 |
| tn_coast | 12 | -0.148 | +0.338 | +0.485 | +0.091 |
| western_ghats | 27 | +0.055 | +0.464 | +0.409 | +0.070 |

Post hoc; train + val only. Reconstruction of synthetic-cloud pixels, not ground truth.
