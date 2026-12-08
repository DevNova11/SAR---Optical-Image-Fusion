### eval_P5_p2_crcdnet_s3_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.6430 | [+0.3761, +0.9423] | [+0.2421, +1.1359] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.89 | **real** |
| model vs gaussian_fill [ssim] | +0.0232 | [+0.0142, +0.0328] | [+0.0081, +0.0422] | 0.0002 | 0.0018 | 0.0625 | 83% | +0.96 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0123 | [+0.0073, +0.0176] | [+0.0050, +0.0187] | 0.0002 | 0.0018 | 0.0625 | 83% | +0.94 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0124 | [+0.0013, +0.0264] | [-0.0041, +0.0338] | 0.169 | 1 | 0.594 | 67% | +0.28 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0134 | [-0.0130, +0.0470] | [-0.0450, +0.0676] | 0.566 | 1 | 0.812 | 33% | -0.13 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0140 | [-0.0032, +0.0294] | [-0.0073, +0.0266] | 0.228 | 1 | 0.938 | 33% | +0.08 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0150 | [-0.0016, +0.0288] | [-0.0190, +0.0338] | 0.256 | 1 | 0.0938 | 83% | +0.75 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0169 | [-0.0493, +0.0121] | [-0.0322, +0.0138] | 0.65 | 1 | 1 | 50% | -0.05 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0364 | [+0.0200, +0.0820] | [+0.0000, +0.0911] | 0.173 | 1 | 0.5 | 40% | +0.60 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

