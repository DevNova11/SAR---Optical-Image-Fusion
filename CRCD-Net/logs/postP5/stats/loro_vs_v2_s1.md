### v2_s1: out-of-region check (LORO pooled, 115 scenes, headline_25, region bootstrap, Holm over 3)

| claim | diff | 95% CI | clusters | p (Holm) | verdict |
|---|---|---|---|---|---|
| v2_s1 vs Gaussian fill, LORO pooled [psnr] | +0.190 | [-0.191, +0.394] | 6 | 0.815 | **noise** |
| baseline recipe (3-seed mean) vs Gaussian fill, LORO pooled [psnr] | +0.217 | [-0.227, +0.442] | 6 | 0.815 | **suggestive** |
| v2_s1 vs baseline recipe (3-seed mean), LORO pooled [psnr] | -0.027 | [-0.105, +0.086] | 6 | 0.815 | **noise** |

Rule: kept if candidate − baseline ≥ −0.1 dB (point estimate; fixed 2026-12-20): -0.027 dB → **kept**.

By held-out region (scene means, descriptive, no test; candidate ahead in 2 of 6):

| region | scenes | candidate − baseline | candidate − Gaussian | baseline − Gaussian | pooled without it |
|---|---|---|---|---|---|
| deccan_south | 22 | -0.032 | +0.400 | +0.432 | -0.026 |
| east_coast | 28 | -0.039 | +0.406 | +0.445 | -0.023 |
| gulf | 10 | +0.282 | +0.200 | -0.082 | -0.057 |
| northwest | 16 | +0.059 | -0.756 | -0.815 | -0.041 |
| tn_coast | 12 | -0.043 | +0.442 | +0.485 | -0.025 |
| western_ghats | 27 | -0.170 | +0.239 | +0.409 | +0.017 |

Post hoc; train + val only. Reconstruction of synthetic-cloud pixels, not ground truth.
