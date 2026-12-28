# Stress tests: stagea_s2 on val (24 scenes)
fusion: `fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt`; classifier: `semantics/weights/exp/c01_p2_saropt_s2.pt`
Hidden pixels of synthetic clouds; land cover vs Dynamic World weak labels (not ground truth).

| condition | scenes | hidden | model PSNR | Gauss PSNR | gain | model SSIM | Δ model PSNR vs baseline | mIoU true | mIoU no fill | mIoU Gauss fill | mIoU fusion fill | Δ mIoU no fill | Δ mIoU fusion fill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 24 | 0.30 | 21.63 | 20.95 | +0.68 | 0.503 | - | 0.681 | 0.435 | 0.416 | 0.422 | - | - |
| sar_missing_current | 24 | 0.30 | 21.00 | 20.95 | +0.05 | 0.484 | -0.63 | 0.598 | 0.079 | 0.311 | 0.230 | -0.356 | -0.192 |
| sar_shift_r1 (730 d) | 24 | 0.30 | 21.56 | 20.95 | +0.61 | 0.501 | -0.07 | 0.681 | 0.405 | 0.420 | 0.414 | -0.030 | -0.008 |
| sar_shift_r2 (1096 d) | 24 | 0.30 | 21.58 | 20.95 | +0.63 | 0.501 | -0.05 | 0.678 | 0.406 | 0.412 | 0.415 | -0.029 | -0.007 |
| sar_shift_r3 (1826 d) | 24 | 0.30 | 21.53 | 20.95 | +0.58 | 0.501 | -0.10 | 0.682 | 0.439 | 0.406 | 0.421 | +0.004 | -0.002 |
