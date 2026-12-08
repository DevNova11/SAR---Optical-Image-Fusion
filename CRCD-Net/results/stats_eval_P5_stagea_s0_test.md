### eval_P5_stagea_s0_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7787 | [+0.4864, +1.1059] | [+0.3274, +1.3980] | 0.0002 | 0.0018 | 0.0312 | 86% | +0.95 | **real** |
| model vs gaussian_fill [ssim] | +0.0396 | [+0.0299, +0.0505] | [+0.0237, +0.0606] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.44 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0223 | [+0.0175, +0.0270] | [+0.0157, +0.0295] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.77 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0484 | [+0.0249, +0.0801] | [+0.0116, +0.1198] | 0.0002 | 0.0018 | 0.0781 | 86% | +0.84 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0544 | [+0.0196, +0.1092] | [+0.0154, +0.1558] | 0.0004 | 0.002 | 0.0625 | 83% | +0.82 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0220 | [-0.0004, +0.0432] | [-0.0067, +0.0422] | 0.25 | 0.272 | 0.5 | 43% | +0.36 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0350 | [+0.0013, +0.0777] | [-0.0188, +0.0876] | 0.136 | 0.272 | 0.0781 | 86% | +0.73 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0942 | [+0.0254, +0.2102] | [+0.0108, +0.3106] | 0.0404 | 0.121 | 0.25 | 60% | +0.61 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0366 | [+0.0068, +0.1139] | [+0.0027, +0.2063] | 0.0132 | 0.0528 | 0.375 | 60% | +0.45 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

