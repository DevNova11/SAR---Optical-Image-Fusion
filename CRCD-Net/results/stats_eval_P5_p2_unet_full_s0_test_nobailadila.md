### eval_P5_p2_unet_full_s0_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.5479 | [+0.3591, +0.7639] | [+0.2739, +0.9628] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.11 | **real** |
| model vs gaussian_fill [ssim] | +0.0365 | [+0.0270, +0.0477] | [+0.0222, +0.0589] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.41 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0180 | [+0.0151, +0.0207] | [+0.0132, +0.0217] | 0.0002 | 0.0018 | 0.0312 | 100% | +2.59 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0420 | [+0.0223, +0.0588] | [+0.0216, +0.0637] | 0.0002 | 0.0018 | 0.0938 | 83% | +0.99 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.1070 | [+0.0487, +0.1517] | [+0.0320, +0.1318] | 0.0038 | 0.019 | 0.125 | 80% | +1.07 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0056 | [-0.0295, +0.0259] | [-0.0246, +0.0246] | 0.717 | 0.717 | 0.875 | 33% | +0.06 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0135 | [-0.0015, +0.0305] | [-0.0119, +0.0258] | 0.228 | 0.456 | 0.438 | 67% | +0.35 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0607 | [+0.0334, +0.0959] | [+0.0033, +0.1060] | 0.0296 | 0.117 | 0.25 | 75% | +0.84 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0231 | [+0.0081, +0.0540] | [+0.0133, +0.0748] | 0.0292 | 0.117 | 0.25 | 60% | +0.84 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

