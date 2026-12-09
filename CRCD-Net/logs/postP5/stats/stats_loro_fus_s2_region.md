### loro_fus_s2_summary.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.2949 | [+0.1279, +0.4455] | [-0.0542, +0.4922] | 0.0804 | 0.965 | 0.188 | 83% | +0.34 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0275 | [+0.0230, +0.0321] | [+0.0195, +0.0351] | 0.0002 | 0.003 | 0.0312 | 100% | +1.09 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0131 | [+0.0103, +0.0159] | [+0.0081, +0.0174] | 0.0002 | 0.003 | 0.0312 | 100% | +0.85 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0041 | [-0.0072, +0.0155] | [-0.0070, +0.0164] | 0.355 | 1 | 0.0625 | 83% | +1.50 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0085 | [-0.0032, +0.0220] | [-0.0090, +0.0357] | 0.424 | 1 | 0.438 | 60% | +0.45 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0104 | [-0.0261, +0.0044] | [-0.0306, +0.0169] | 0.437 | 1 | 0.875 | 50% | -0.12 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0017 | [-0.0177, +0.0137] | [-0.0162, +0.0240] | 0.946 | 1 | 0.5 | 67% | +0.36 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0119 | [-0.0189, +0.0465] | [-0.0442, +0.0526] | 0.659 | 1 | 0.75 | 60% | +0.18 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0120 | [-0.0084, +0.0335] | [-0.0300, +0.0861] | 0.439 | 1 | 0.125 | 67% | +0.94 | **noise** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [mIoU] | -0.0469 | [-0.1102, +0.0125] | [-0.1332, +0.0687] | 0.585 | 1 | 0.281 | 67% | +0.43 | **noise** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Forest] | -0.0526 | [-0.0981, -0.0094] | [-0.1299, +0.0447] | 0.201 | 1 | 0.625 | 40% | -0.22 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Agriculture] | +0.1303 | [+0.0445, +0.2098] | [-0.0716, +0.2405] | 0.177 | 1 | 0.312 | 67% | +0.53 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Urban] | +0.1534 | [+0.0923, +0.2156] | [+0.0024, +0.3126] | 0.0456 | 0.593 | 0.312 | 67% | +0.52 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Bare Land] | -0.3527 | [-0.5443, -0.1759] | [-0.6299, +0.0130] | 0.103 | 1 | 0.375 | 17% | -0.45 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Water] | -0.1128 | [-0.2536, +0.0069] | [-0.3564, +0.1108] | 0.664 | 1 | 0.0625 | 83% | +1.19 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

