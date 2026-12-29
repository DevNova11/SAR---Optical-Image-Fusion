### v2 (3-seed mean): out-of-region check (LORO pooled, 115 scenes, headline_25, region bootstrap, Holm over 3)

| claim | diff | 95% CI | clusters | p (Holm) | verdict |
|---|---|---|---|---|---|
| v2 (3-seed mean) vs Gaussian fill, LORO pooled [psnr] | +0.272 | [-0.021, +0.437] | 6 | 0.178 | **suggestive** |
| baseline recipe (3-seed mean) vs Gaussian fill, LORO pooled [psnr] | +0.217 | [-0.227, +0.442] | 6 | 0.553 | **suggestive** |
| v2 (3-seed mean) vs baseline recipe (3-seed mean), LORO pooled [psnr] | +0.055 | [-0.054, +0.230] | 6 | 0.553 | **noise** |

Descriptive: the candidate is the scene mean of 3 seeds; no rule is applied to it.

By held-out region (scene means, descriptive, no test; candidate ahead in 2 of 6):

| region | scenes | candidate − baseline | candidate − Gaussian | baseline − Gaussian | pooled without it |
|---|---|---|---|---|---|
| deccan_south | 22 | -0.018 | +0.414 | +0.432 | +0.072 |
| east_coast | 28 | +0.060 | +0.505 | +0.445 | +0.053 |
| gulf | 10 | -0.044 | -0.126 | -0.082 | +0.064 |
| northwest | 16 | +0.501 | -0.314 | -0.815 | -0.017 |
| tn_coast | 12 | -0.102 | +0.384 | +0.485 | +0.073 |
| western_ghats | 27 | -0.049 | +0.360 | +0.409 | +0.087 |

Post hoc; train + val only. Reconstruction of synthetic-cloud pixels, not ground truth.
