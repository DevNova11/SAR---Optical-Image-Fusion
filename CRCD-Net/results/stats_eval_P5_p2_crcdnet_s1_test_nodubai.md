### eval_P5_p2_crcdnet_s1_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3637 | [+0.2264, +0.5182] | [+0.1705, +0.5834] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.98 | **real** |
| model vs gaussian_fill [ssim] | +0.0222 | [+0.0137, +0.0317] | [+0.0087, +0.0415] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.95 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0100 | [+0.0070, +0.0132] | [+0.0058, +0.0142] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.26 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0131 | [+0.0015, +0.0255] | [-0.0032, +0.0328] | 0.0744 | 0.372 | 0.594 | 67% | +0.23 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0286 | [-0.0029, +0.0675] | [-0.0270, +0.0868] | 0.155 | 0.62 | 0.938 | 67% | +0.02 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0072 | [-0.0128, +0.0266] | [-0.0150, +0.0210] | 0.65 | 1 | 0.188 | 17% | -0.69 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0145 | [+0.0035, +0.0294] | [-0.0005, +0.0368] | 0.0572 | 0.343 | 0.188 | 67% | +0.59 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0013 | [-0.0341, +0.0290] | [-0.0123, +0.0128] | 0.782 | 1 | 0.75 | 25% | -0.33 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0136 | [+0.0030, +0.0428] | [+0.0000, +0.0645] | 0.173 | 0.62 | 0.5 | 40% | +0.52 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

