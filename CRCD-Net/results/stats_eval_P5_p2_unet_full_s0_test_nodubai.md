### eval_P5_p2_unet_full_s0_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4836 | [+0.2964, +0.6900] | [+0.2025, +0.8976] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.97 | **real** |
| model vs gaussian_fill [ssim] | +0.0321 | [+0.0219, +0.0434] | [+0.0150, +0.0559] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.16 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0157 | [+0.0119, +0.0191] | [+0.0086, +0.0215] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.71 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0310 | [+0.0150, +0.0461] | [+0.0074, +0.0514] | 0.0004 | 0.002 | 0.125 | 83% | +0.78 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0599 | [+0.0169, +0.1147] | [+0.0312, +0.1232] | 0.0002 | 0.0018 | 0.0625 | 83% | +1.05 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0076 | [-0.0218, +0.0226] | [-0.0190, +0.0229] | 0.582 | 0.858 | 0.875 | 33% | -0.11 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0092 | [-0.0067, +0.0275] | [-0.0178, +0.0255] | 0.429 | 0.858 | 0.5 | 67% | +0.30 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0550 | [+0.0243, +0.0730] | [-0.0029, +0.0591] | 0.181 | 0.69 | 0.5 | 50% | +0.56 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0234 | [+0.0080, +0.0581] | [+0.0000, +0.0787] | 0.173 | 0.69 | 0.5 | 40% | +0.54 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

