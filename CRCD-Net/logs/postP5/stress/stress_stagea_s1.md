# Stress tests: stagea_s1 on val (24 scenes)
fusion: `fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt`; classifier: `semantics/weights/exp/c01_p2_saropt_s1.pt`
Hidden pixels of synthetic clouds; land cover vs Dynamic World weak labels (not ground truth).

| condition | scenes | hidden | model PSNR | Gauss PSNR | gain | model SSIM | Δ model PSNR vs baseline | mIoU true | mIoU no fill | mIoU Gauss fill | mIoU fusion fill | Δ mIoU no fill | Δ mIoU fusion fill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 24 | 0.30 | 21.67 | 20.95 | +0.72 | 0.501 | - | 0.666 | 0.440 | 0.416 | 0.426 | - | - |
| sar_missing_current | 24 | 0.30 | 21.00 | 20.95 | +0.05 | 0.482 | -0.66 | 0.515 | 0.057 | 0.272 | 0.192 | -0.383 | -0.234 |
| sar_shift_r1 (730 d) | 24 | 0.30 | 21.58 | 20.95 | +0.63 | 0.499 | -0.08 | 0.667 | 0.432 | 0.411 | 0.422 | -0.008 | -0.004 |
| sar_shift_r2 (1096 d) | 24 | 0.30 | 21.62 | 20.95 | +0.67 | 0.500 | -0.05 | 0.665 | 0.435 | 0.411 | 0.424 | -0.005 | -0.002 |
| sar_shift_r3 (1826 d) | 24 | 0.30 | 21.56 | 20.95 | +0.61 | 0.499 | -0.11 | 0.661 | 0.438 | 0.405 | 0.420 | -0.002 | -0.006 |
