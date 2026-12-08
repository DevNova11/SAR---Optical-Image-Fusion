### eval_P5_stagea_s1_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.8011 | [+0.5329, +1.0924] | [+0.4074, +1.3798] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.21 | **real** |
| model vs gaussian_fill [ssim] | +0.0414 | [+0.0291, +0.0560] | [+0.0240, +0.0718] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.30 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0199 | [+0.0170, +0.0226] | [+0.0155, +0.0229] | 0.0002 | 0.0018 | 0.0625 | 100% | +2.99 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0265 | [+0.0074, +0.0503] | [-0.0027, +0.0812] | 0.136 | 0.665 | 0.375 | 60% | +0.46 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0438 | [+0.0015, +0.0827] | [-0.0145, +0.0780] | 0.166 | 0.665 | 0.625 | 60% | +0.40 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0217 | [-0.0006, +0.0423] | [-0.0078, +0.0348] | 0.158 | 0.665 | 0.5 | 40% | +0.33 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0178 | [-0.0079, +0.0441] | [-0.0311, +0.0420] | 0.382 | 0.665 | 0.188 | 80% | +0.74 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0131 | [-0.0148, +0.0523] | [-0.0051, +0.0977] | 0.133 | 0.665 | 0.5 | 67% | +0.58 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0364 | [+0.0080, +0.1122] | [+0.0030, +0.2012] | 0.0204 | 0.122 | 0.25 | 75% | +0.56 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

