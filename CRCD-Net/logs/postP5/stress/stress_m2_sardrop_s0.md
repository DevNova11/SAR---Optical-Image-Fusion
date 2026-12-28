# Stress tests: m2_sardrop_s0 on val (24 scenes)
fusion: `fusion/weights/postP5/m2_sardrop_s0.pt`; classifier: `semantics/weights/exp/c01_p2_saropt_s0.pt`
Hidden pixels of synthetic clouds; land cover vs Dynamic World weak labels (not ground truth).

| condition | scenes | hidden | model PSNR | Gauss PSNR | gain | model SSIM | Δ model PSNR vs baseline | mIoU true | mIoU no fill | mIoU Gauss fill | mIoU fusion fill | Δ mIoU no fill | Δ mIoU fusion fill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 24 | 0.30 | 21.36 | 20.95 | +0.41 | 0.497 | - | 0.594 | 0.441 | 0.358 | 0.420 | - | - |
| sar_missing_current | 24 | 0.30 | 21.09 | 20.95 | +0.14 | 0.492 | -0.27 | 0.484 | 0.116 | 0.223 | 0.220 | -0.326 | -0.200 |
| sar_shift_r1 (730 d) | 24 | 0.30 | 21.30 | 20.95 | +0.35 | 0.496 | -0.06 | 0.596 | 0.439 | 0.377 | 0.409 | -0.002 | -0.010 |
| sar_shift_r2 (1096 d) | 24 | 0.30 | 21.33 | 20.95 | +0.38 | 0.497 | -0.04 | 0.598 | 0.441 | 0.362 | 0.411 | -0.001 | -0.009 |
| sar_shift_r3 (1826 d) | 24 | 0.30 | 21.29 | 20.95 | +0.34 | 0.496 | -0.07 | 0.572 | 0.434 | 0.360 | 0.411 | -0.008 | -0.009 |
