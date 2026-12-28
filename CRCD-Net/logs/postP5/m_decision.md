# Program M: v2 decision (post hoc, val only)

Rule: docs/experiments.md section M, 'Decision rule for a v2 model' (fixed 2026-12-20 21:52). Baseline: the Stage A winner, same seed.

| candidate | val PSNR − base, s0 / s1 (dB) | composite SSIM − base, s0 / s1 | SAR missing: fill − Gaussian (s0) | mean val PSNR | qualifies |
|---|---|---|---|---|---|
| `m1_long3k` | +0.132 / +0.052 | +0.0016 / +0.0108 | n/a | 21.733 | yes |
| `m3_long3k_sardrop` | +0.174 / +0.032 | +0.0038 / +0.0049 | +0.286 | 21.744 | yes |
| `m2_sardrop` | -0.253 / -0.168 | -0.0069 / -0.0025 | +0.144 | 21.431 | no: s0: val PSNR -0.253 dB below the baseline; s0: composite SSIM -0.0069, lower by more than 0.005; s1: val PSNR -0.168 dB below the baseline |

**v2: `m3_long3k_sardrop`.**
