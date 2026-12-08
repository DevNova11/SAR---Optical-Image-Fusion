### eval_P5_p2_unet_nosar_s0_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1998 | [+0.1270, +0.2700] | [+0.1359, +0.2635] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.07 | **real** |
| model vs gaussian_fill [ssim] | +0.0266 | [+0.0180, +0.0367] | [+0.0142, +0.0468] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.05 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0105 | [+0.0061, +0.0135] | [+0.0063, +0.0135] | 0.0002 | 0.0018 | 0.0312 | 86% | +1.05 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0327 | [+0.0048, +0.0749] | [+0.0021, +0.1120] | 0.0122 | 0.061 | 0.0781 | 86% | +0.49 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0329 | [+0.0078, +0.0688] | [+0.0114, +0.0816] | 0.0004 | 0.0024 | 0.0625 | 83% | +1.00 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0028 | [-0.0184, +0.0185] | [-0.0061, +0.0087] | 0.523 | 1 | 0.75 | 29% | +0.16 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0171 | [-0.0204, +0.0813] | [-0.0268, +0.1295] | 0.821 | 1 | 0.75 | 29% | +0.13 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1108 | [+0.0121, +0.2834] | [-0.0019, +0.4353] | 0.138 | 0.554 | 0.375 | 60% | +0.46 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0000 | [-0.0076, +0.0095] | [-0.0105, +0.0309] | 0.575 | 1 | 0.875 | 33% | +0.30 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

