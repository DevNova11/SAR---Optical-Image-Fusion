### eval_P5_p2_crcdnet_s0_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.5248 | [+0.2992, +0.7808] | [+0.1856, +0.9374] | 0.0002 | 0.0018 | 0.0625 | 100% | +0.92 | **real** |
| model vs gaussian_fill [ssim] | +0.0281 | [+0.0195, +0.0375] | [+0.0143, +0.0466] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.31 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0142 | [+0.0096, +0.0194] | [+0.0078, +0.0210] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.23 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0180 | [+0.0016, +0.0343] | [-0.0170, +0.0395] | 0.258 | 0.775 | 0.562 | 80% | +0.23 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0216 | [-0.0300, +0.0652] | [-0.1083, +0.0768] | 0.7 | 0.796 | 0.625 | 20% | -0.18 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0135 | [-0.0035, +0.0305] | [-0.0122, +0.0275] | 0.398 | 0.796 | 0.875 | 40% | -0.13 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0210 | [+0.0031, +0.0415] | [-0.0079, +0.0406] | 0.187 | 0.769 | 0.125 | 80% | +0.77 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0162 | [-0.0134, +0.0447] | [+0.0032, +0.0266] | 0.000202 | 0.0018 | 0.25 | 100% | +1.26 | **real** |
| downstream model vs gaussian_fill [IoU Water] | +0.0179 | [+0.0040, +0.0539] | [+0.0000, +0.0642] | 0.154 | 0.769 | 0.5 | 50% | +0.62 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

