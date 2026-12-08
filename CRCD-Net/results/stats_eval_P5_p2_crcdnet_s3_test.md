### eval_P5_p2_crcdnet_s3_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.5739 | [+0.3139, +0.8656] | [+0.1704, +1.0384] | 0.0018 | 0.0162 | 0.0781 | 86% | +0.78 | **real** |
| model vs gaussian_fill [ssim] | +0.0211 | [+0.0124, +0.0307] | [+0.0062, +0.0384] | 0.0022 | 0.0176 | 0.0625 | 71% | +0.87 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0097 | [+0.0040, +0.0157] | [+0.0007, +0.0171] | 0.0356 | 0.249 | 0.219 | 71% | +0.63 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0413 | [+0.0076, +0.0874] | [+0.0003, +0.1279] | 0.0444 | 0.266 | 0.297 | 71% | +0.44 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0134 | [-0.0130, +0.0462] | [-0.0450, +0.0700] | 0.566 | 0.97 | 0.812 | 33% | -0.13 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0140 | [-0.0033, +0.0298] | [-0.0073, +0.0262] | 0.243 | 0.728 | 0.938 | 33% | +0.08 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0500 | [+0.0095, +0.1157] | [-0.0053, +0.1592] | 0.0776 | 0.388 | 0.0469 | 86% | +0.78 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0934 | [-0.0277, +0.2895] | [-0.0266, +0.4778] | 0.485 | 0.97 | 0.562 | 60% | +0.44 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0355 | [+0.0194, +0.0764] | [-0.0094, +0.0845] | 0.154 | 0.615 | 0.25 | 50% | +0.56 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

