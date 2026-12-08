### eval_P5_p2_crcdnet_s0_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4422 | [+0.1999, +0.7055] | [+0.0680, +0.8412] | 0.0176 | 0.123 | 0.188 | 83% | +0.72 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0248 | [+0.0159, +0.0345] | [+0.0097, +0.0419] | 0.0006 | 0.0048 | 0.0625 | 83% | +1.08 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0102 | [+0.0032, +0.0170] | [-0.0017, +0.0187] | 0.1 | 0.5 | 0.375 | 83% | +0.61 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0249 | [+0.0066, +0.0462] | [-0.0061, +0.0600] | 0.131 | 0.524 | 0.281 | 83% | +0.46 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0216 | [-0.0295, +0.0654] | [-0.1083, +0.0768] | 0.716 | 0.79 | 0.625 | 20% | -0.18 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0135 | [-0.0033, +0.0305] | [-0.0123, +0.0277] | 0.395 | 0.79 | 0.875 | 33% | -0.12 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0305 | [+0.0097, +0.0569] | [-0.0007, +0.0522] | 0.0518 | 0.311 | 0.0625 | 83% | +0.80 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0421 | [+0.0024, +0.1083] | [+0.0082, +0.1506] | 0.0002 | 0.0018 | 0.125 | 100% | +0.71 | **real** |
| downstream model vs gaussian_fill [IoU Water] | +0.0168 | [+0.0028, +0.0490] | [-0.0162, +0.0596] | 0.173 | 0.524 | 0.75 | 40% | +0.40 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

