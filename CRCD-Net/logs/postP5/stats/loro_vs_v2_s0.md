### v2_s0: out-of-region check (LORO pooled, 115 scenes, headline_25, region bootstrap, Holm over 3)

| claim | diff | 95% CI | clusters | p (Holm) | verdict |
|---|---|---|---|---|---|
| v2_s0 vs Gaussian fill, LORO pooled [psnr] | +0.343 | [+0.056, +0.523] | 6 | 0.0684 | **suggestive** |
| baseline recipe (3-seed mean) vs Gaussian fill, LORO pooled [psnr] | +0.217 | [-0.227, +0.442] | 6 | 0.544 | **suggestive** |
| v2_s0 vs baseline recipe (3-seed mean), LORO pooled [psnr] | +0.126 | [-0.079, +0.387] | 6 | 0.544 | **suggestive** |

Rule: kept if candidate − baseline ≥ −0.1 dB (point estimate; fixed 2026-12-20): +0.126 dB → **kept**.

By held-out region (scene means, descriptive, no test; candidate ahead in 3 of 6):

| region | scenes | candidate − baseline | candidate − Gaussian | baseline − Gaussian | pooled without it |
|---|---|---|---|---|---|
| deccan_south | 22 | +0.017 | +0.449 | +0.432 | +0.151 |
| east_coast | 28 | +0.218 | +0.663 | +0.445 | +0.096 |
| gulf | 10 | -0.229 | -0.311 | -0.082 | +0.159 |
| northwest | 16 | +0.780 | -0.035 | -0.815 | +0.020 |
| tn_coast | 12 | -0.114 | +0.371 | +0.485 | +0.153 |
| western_ghats | 27 | -0.032 | +0.377 | +0.409 | +0.174 |

Post hoc; train + val only. Reconstruction of synthetic-cloud pixels, not ground truth.
