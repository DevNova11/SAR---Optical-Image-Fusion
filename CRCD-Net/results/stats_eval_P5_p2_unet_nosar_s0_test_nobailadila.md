### eval_P5_p2_unet_nosar_s0_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.2120 | [+0.1298, +0.2901] | [+0.1366, +0.2774] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.06 | **real** |
| model vs gaussian_fill [ssim] | +0.0297 | [+0.0200, +0.0411] | [+0.0168, +0.0522] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.13 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0112 | [+0.0064, +0.0146] | [+0.0063, +0.0145] | 0.0006 | 0.0036 | 0.0625 | 83% | +1.06 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0407 | [+0.0101, +0.0853] | [+0.0108, +0.1252] | 0.0002 | 0.0018 | 0.0938 | 83% | +0.53 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0706 | [+0.0316, +0.0999] | [+0.0349, +0.0881] | 0.0038 | 0.019 | 0.125 | 80% | +1.10 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0034 | [-0.0220, +0.0213] | [-0.0094, +0.0093] | 0.53 | 1 | 0.625 | 33% | +0.29 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0177 | [-0.0202, +0.0809] | [-0.0267, +0.1340] | 0.83 | 1 | 0.75 | 33% | +0.14 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1119 | [+0.0109, +0.2923] | [-0.0020, +0.4502] | 0.102 | 0.407 | 0.375 | 75% | +0.52 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | -0.0003 | [-0.0081, +0.0090] | [-0.0107, +0.0279] | 0.414 | 1 | 0.875 | 40% | +0.33 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

