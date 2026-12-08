### eval_P5_p2_unet_nosar_s0_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.2041 | [+0.1493, +0.2586] | [+0.1350, +0.2688] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.49 | **real** |
| model vs gaussian_fill [ssim] | +0.0276 | [+0.0187, +0.0382] | [+0.0143, +0.0499] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.08 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0117 | [+0.0101, +0.0132] | [+0.0089, +0.0145] | 0.0002 | 0.0018 | 0.0312 | 100% | +2.94 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0086 | [-0.0013, +0.0191] | [+0.0000, +0.0206] | 0.0466 | 0.233 | 0.156 | 83% | +0.74 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0329 | [+0.0075, +0.0682] | [+0.0116, +0.0812] | 0.0002 | 0.0018 | 0.0625 | 83% | +1.00 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0030 | [-0.0186, +0.0182] | [-0.0059, +0.0088] | 0.489 | 1 | 0.75 | 33% | +0.17 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0117 | [-0.0310, +0.0094] | [-0.0295, +0.0248] | 0.497 | 1 | 0.531 | 17% | -0.28 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0207 | [+0.0023, +0.0486] | [-0.0034, +0.0243] | 0.475 | 1 | 0.75 | 50% | +0.40 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | -0.0018 | [-0.0086, +0.0065] | [-0.0103, +0.0007] | 0.173 | 0.69 | 0.5 | 20% | -0.55 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

