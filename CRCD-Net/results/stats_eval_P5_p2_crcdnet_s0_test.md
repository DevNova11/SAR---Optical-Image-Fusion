### eval_P5_p2_crcdnet_s0_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4002 | [+0.1907, +0.6275] | [+0.0887, +0.7502] | 0.0074 | 0.0518 | 0.125 | 86% | +0.70 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0219 | [+0.0140, +0.0308] | [+0.0087, +0.0375] | 0.0004 | 0.0036 | 0.0469 | 86% | +0.99 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0094 | [+0.0034, +0.0152] | [-0.0004, +0.0170] | 0.0624 | 0.331 | 0.344 | 86% | +0.60 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0218 | [+0.0071, +0.0410] | [-0.0002, +0.0521] | 0.0552 | 0.331 | 0.312 | 71% | +0.41 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0109 | [-0.0170, +0.0432] | [-0.0522, +0.0621] | 0.604 | 0.816 | 0.562 | 17% | -0.17 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0104 | [-0.0061, +0.0263] | [-0.0088, +0.0234] | 0.408 | 0.816 | 0.688 | 29% | -0.20 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0292 | [+0.0086, +0.0559] | [-0.0030, +0.0492] | 0.0692 | 0.331 | 0.0938 | 71% | +0.68 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0412 | [+0.0028, +0.1050] | [+0.0070, +0.1456] | 0.0058 | 0.0464 | 0.125 | 80% | +0.61 | **real** |
| downstream model vs gaussian_fill [IoU Water] | +0.0175 | [+0.0038, +0.0494] | [-0.0087, +0.0594] | 0.154 | 0.461 | 0.75 | 33% | +0.37 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

