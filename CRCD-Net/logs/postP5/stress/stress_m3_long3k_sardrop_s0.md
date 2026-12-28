# Stress tests: m3_long3k_sardrop_s0 on val (24 scenes)
fusion: `fusion/weights/postP5/m3_long3k_sardrop_s0.pt`; classifier: `semantics/weights/exp/c01_p2_saropt_s0.pt`
Hidden pixels of synthetic clouds; land cover vs Dynamic World weak labels (not ground truth).

| condition | scenes | hidden | model PSNR | Gauss PSNR | gain | model SSIM | Δ model PSNR vs baseline | mIoU true | mIoU no fill | mIoU Gauss fill | mIoU fusion fill | Δ mIoU no fill | Δ mIoU fusion fill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 24 | 0.30 | 21.79 | 20.95 | +0.84 | 0.509 | - | 0.594 | 0.441 | 0.358 | 0.427 | - | - |
| sar_missing_current | 24 | 0.30 | 21.24 | 20.95 | +0.29 | 0.495 | -0.56 | 0.484 | 0.116 | 0.223 | 0.219 | -0.326 | -0.208 |
| sar_shift_r1 (730 d) | 24 | 0.30 | 21.67 | 20.95 | +0.72 | 0.506 | -0.12 | 0.596 | 0.439 | 0.377 | 0.409 | -0.002 | -0.018 |
| sar_shift_r2 (1096 d) | 24 | 0.30 | 21.74 | 20.95 | +0.79 | 0.508 | -0.05 | 0.598 | 0.441 | 0.362 | 0.415 | -0.001 | -0.012 |
| sar_shift_r3 (1826 d) | 24 | 0.30 | 21.69 | 20.95 | +0.74 | 0.507 | -0.10 | 0.572 | 0.434 | 0.360 | 0.415 | -0.008 | -0.012 |
