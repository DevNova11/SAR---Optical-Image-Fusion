### eval_P5_p2_crcdnet_s3_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.6658 | [+0.3749, +0.9895] | [+0.2211, +1.1801] | 0.0036 | 0.0288 | 0.0938 | 83% | +0.88 | **real** |
| model vs gaussian_fill [ssim] | +0.0256 | [+0.0164, +0.0358] | [+0.0111, +0.0431] | 0.0002 | 0.0018 | 0.0625 | 83% | +1.07 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0121 | [+0.0058, +0.0186] | [+0.0021, +0.0188] | 0.0212 | 0.148 | 0.219 | 83% | +0.77 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0462 | [+0.0097, +0.0950] | [-0.0031, +0.1360] | 0.0708 | 0.354 | 0.312 | 67% | +0.48 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0292 | [-0.0229, +0.0760] | [-0.1061, +0.0833] | 0.562 | 1 | 0.875 | 40% | -0.13 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0195 | [-0.0001, +0.0369] | [-0.0043, +0.0294] | 0.154 | 0.614 | 0.625 | 40% | +0.33 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0521 | [+0.0116, +0.1213] | [-0.0005, +0.1708] | 0.052 | 0.312 | 0.0312 | 100% | +0.91 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0945 | [-0.0299, +0.3001] | [-0.0283, +0.4965] | 0.536 | 1 | 0.875 | 50% | +0.48 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0355 | [+0.0193, +0.0768] | [-0.0117, +0.0861] | 0.155 | 0.614 | 0.25 | 60% | +0.62 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

