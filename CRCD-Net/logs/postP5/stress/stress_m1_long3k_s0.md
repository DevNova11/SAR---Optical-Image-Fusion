# Stress tests: m1_long3k_s0 on val (24 scenes)
fusion: `fusion/weights/postP5/m1_long3k_s0.pt`; classifier: `semantics/weights/exp/c01_p2_saropt_s0.pt`
Hidden pixels of synthetic clouds; land cover vs Dynamic World weak labels (not ground truth).

| condition | scenes | hidden | model PSNR | Gauss PSNR | gain | model SSIM | Δ model PSNR vs baseline | mIoU true | mIoU no fill | mIoU Gauss fill | mIoU fusion fill | Δ mIoU no fill | Δ mIoU fusion fill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 24 | 0.30 | 21.75 | 20.95 | +0.80 | 0.507 | - | 0.594 | 0.441 | 0.358 | 0.419 | - | - |
| sar_missing_current | 24 | 0.30 | 21.00 | 20.95 | +0.05 | 0.480 | -0.75 | 0.484 | 0.116 | 0.223 | 0.188 | -0.326 | -0.231 |
| sar_shift_r1 (730 d) | 24 | 0.30 | 21.61 | 20.95 | +0.66 | 0.503 | -0.13 | 0.596 | 0.439 | 0.377 | 0.404 | -0.002 | -0.015 |
| sar_shift_r2 (1096 d) | 24 | 0.30 | 21.69 | 20.95 | +0.74 | 0.505 | -0.06 | 0.598 | 0.441 | 0.362 | 0.408 | -0.001 | -0.011 |
| sar_shift_r3 (1826 d) | 24 | 0.30 | 21.62 | 20.95 | +0.67 | 0.505 | -0.13 | 0.572 | 0.434 | 0.360 | 0.416 | -0.008 | -0.003 |
