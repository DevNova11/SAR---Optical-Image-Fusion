### eval_P5_stagea_s0_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.8539 | [+0.5579, +1.1838] | [+0.4134, +1.5229] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.06 | **real** |
| model vs gaussian_fill [ssim] | +0.0404 | [+0.0302, +0.0517] | [+0.0232, +0.0643] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.44 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0227 | [+0.0185, +0.0269] | [+0.0156, +0.0306] | 0.0002 | 0.0018 | 0.0312 | 100% | +2.13 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0326 | [+0.0158, +0.0553] | [+0.0052, +0.0804] | 0.0002 | 0.0018 | 0.156 | 83% | +0.72 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0544 | [+0.0199, +0.1086] | [+0.0164, +0.1558] | 0.0002 | 0.0018 | 0.0625 | 83% | +0.82 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0220 | [-0.0001, +0.0427] | [-0.0069, +0.0426] | 0.26 | 0.542 | 0.5 | 50% | +0.38 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0128 | [-0.0117, +0.0390] | [-0.0349, +0.0343] | 0.408 | 0.542 | 0.156 | 83% | +0.57 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0356 | [+0.0091, +0.0771] | [-0.0028, +0.0557] | 0.181 | 0.542 | 0.5 | 50% | +0.63 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0383 | [+0.0078, +0.1240] | [+0.0017, +0.2222] | 0.0254 | 0.102 | 0.25 | 75% | +0.54 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

