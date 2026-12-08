### eval_P5_stagea_s2_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7528 | [+0.5208, +1.0130] | [+0.4099, +1.2605] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.20 | **real** |
| model vs gaussian_fill [ssim] | +0.0391 | [+0.0277, +0.0521] | [+0.0212, +0.0668] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.23 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0201 | [+0.0169, +0.0229] | [+0.0149, +0.0246] | 0.0002 | 0.0018 | 0.0312 | 100% | +2.66 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0308 | [+0.0164, +0.0488] | [+0.0050, +0.0569] | 0.0032 | 0.016 | 0.188 | 83% | +0.64 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0471 | [+0.0193, +0.0907] | [+0.0156, +0.1292] | 0.0002 | 0.0018 | 0.0625 | 83% | +0.80 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0272 | [+0.0035, +0.0458] | [-0.0029, +0.0435] | 0.106 | 0.317 | 0.375 | 67% | +0.44 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0084 | [-0.0168, +0.0354] | [-0.0387, +0.0318] | 0.569 | 0.569 | 0.5 | 83% | +0.32 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0402 | [+0.0110, +0.0746] | [-0.0015, +0.0511] | 0.181 | 0.361 | 0.5 | 50% | +0.72 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0309 | [+0.0077, +0.0825] | [+0.0018, +0.1061] | 0.029 | 0.116 | 0.25 | 60% | +0.53 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

