### v2_s0: out-of-region check (LORO pooled, 115 scenes, headline_25, region bootstrap, Holm over 3)

| claim | diff | 95% CI | clusters | p (Holm) | verdict |
|---|---|---|---|---|---|
| v2_s0 vs Gaussian fill, LORO pooled [psnr] | +0.343 | [+0.056, +0.523] | 6 | 0.0684 | **suggestive** |
| baseline recipe (3-seed mean) vs Gaussian fill, LORO pooled [psnr] | +0.217 | [-0.227, +0.442] | 6 | 0.544 | **suggestive** |
| v2_s0 vs baseline recipe (3-seed mean), LORO pooled [psnr] | +0.126 | [-0.079, +0.387] | 6 | 0.544 | **suggestive** |

Rule: kept if candidate − baseline ≥ −0.1 dB (point estimate; fixed 2026-12-20): +0.126 dB → **kept**.
Post hoc; train + val only. Reconstruction of synthetic-cloud pixels, not ground truth.
