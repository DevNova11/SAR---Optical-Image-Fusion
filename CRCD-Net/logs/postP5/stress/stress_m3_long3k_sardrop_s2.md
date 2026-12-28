# Stress tests: m3_long3k_sardrop_s2 on val (24 scenes)
fusion: `fusion/weights/postP5/m3_long3k_sardrop_s2.pt`; classifier: `semantics/weights/exp/c01_p2_saropt_s2.pt`
Hidden pixels of synthetic clouds; land cover vs Dynamic World weak labels (not ground truth).

| condition | scenes | hidden | model PSNR | Gauss PSNR | gain | model SSIM | Δ model PSNR vs baseline | mIoU true | mIoU no fill | mIoU Gauss fill | mIoU fusion fill | Δ mIoU no fill | Δ mIoU fusion fill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 24 | 0.30 | 21.78 | 20.95 | +0.83 | 0.508 | - | 0.681 | 0.435 | 0.416 | 0.407 | - | - |
| sar_missing_current | 24 | 0.30 | 21.11 | 20.95 | +0.16 | 0.494 | -0.67 | 0.598 | 0.079 | 0.311 | 0.298 | -0.356 | -0.110 |
| sar_shift_r1 (730 d) | 24 | 0.30 | 21.70 | 20.95 | +0.75 | 0.506 | -0.08 | 0.681 | 0.405 | 0.420 | 0.397 | -0.030 | -0.010 |
| sar_shift_r2 (1096 d) | 24 | 0.30 | 21.72 | 20.95 | +0.77 | 0.506 | -0.06 | 0.678 | 0.406 | 0.412 | 0.399 | -0.029 | -0.009 |
| sar_shift_r3 (1826 d) | 24 | 0.30 | 21.69 | 20.95 | +0.74 | 0.507 | -0.09 | 0.682 | 0.439 | 0.406 | 0.409 | +0.004 | +0.001 |
