# Stress tests: m3_long3k_sardrop_s1 on val (24 scenes)
fusion: `fusion/weights/postP5/m3_long3k_sardrop_s1.pt`; classifier: `semantics/weights/exp/c01_p2_saropt_s1.pt`
Hidden pixels of synthetic clouds; land cover vs Dynamic World weak labels (not ground truth).

| condition | scenes | hidden | model PSNR | Gauss PSNR | gain | model SSIM | Δ model PSNR vs baseline | mIoU true | mIoU no fill | mIoU Gauss fill | mIoU fusion fill | Δ mIoU no fill | Δ mIoU fusion fill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 24 | 0.30 | 21.70 | 20.95 | +0.75 | 0.506 | - | 0.666 | 0.440 | 0.416 | 0.418 | - | - |
| sar_missing_current | 24 | 0.30 | 21.20 | 20.95 | +0.25 | 0.496 | -0.50 | 0.515 | 0.057 | 0.272 | 0.225 | -0.383 | -0.193 |
| sar_shift_r1 (730 d) | 24 | 0.30 | 21.59 | 20.95 | +0.64 | 0.503 | -0.11 | 0.667 | 0.432 | 0.411 | 0.411 | -0.008 | -0.007 |
| sar_shift_r2 (1096 d) | 24 | 0.30 | 21.65 | 20.95 | +0.70 | 0.505 | -0.05 | 0.665 | 0.435 | 0.411 | 0.411 | -0.005 | -0.007 |
| sar_shift_r3 (1826 d) | 24 | 0.30 | 21.61 | 20.95 | +0.66 | 0.505 | -0.09 | 0.661 | 0.438 | 0.405 | 0.415 | -0.002 | -0.003 |
