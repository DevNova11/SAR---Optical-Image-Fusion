### loro_fus_s1_summary.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1664 | [-0.0538, +0.3552] | [-0.3887, +0.4526] | 0.46 | 1 | 0.781 | 67% | +0.15 | **noise** |
| model vs gaussian_fill [ssim] | +0.0265 | [+0.0208, +0.0320] | [+0.0132, +0.0373] | 0.0004 | 0.006 | 0.0625 | 83% | +0.86 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0117 | [+0.0074, +0.0155] | [+0.0009, +0.0183] | 0.0304 | 0.426 | 0.0938 | 83% | +0.52 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | -0.0057 | [-0.0197, +0.0066] | [-0.0297, +0.0160] | 0.78 | 1 | 0.125 | 83% | +0.86 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0014 | [-0.0103, +0.0148] | [-0.0115, +0.0220] | 0.82 | 1 | 0.562 | 60% | +0.32 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0013 | [-0.0159, +0.0148] | [-0.0284, +0.0288] | 0.876 | 1 | 0.812 | 50% | +0.16 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0066 | [-0.0232, +0.0096] | [-0.0225, +0.0224] | 0.657 | 1 | 0.781 | 67% | +0.16 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0373 | [-0.0771, -0.0022] | [-0.0985, +0.0308] | 0.211 | 1 | 0.875 | 33% | -0.19 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0153 | [-0.0163, +0.0429] | [-0.0414, +0.0864] | 0.389 | 1 | 0.0625 | 83% | +0.97 | **noise** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [mIoU] | -0.0469 | [-0.1102, +0.0125] | [-0.1332, +0.0687] | 0.585 | 1 | 0.281 | 67% | +0.43 | **noise** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Forest] | -0.0526 | [-0.0981, -0.0094] | [-0.1299, +0.0447] | 0.201 | 1 | 0.625 | 40% | -0.22 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Agriculture] | +0.1303 | [+0.0445, +0.2098] | [-0.0716, +0.2405] | 0.177 | 1 | 0.312 | 67% | +0.53 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Urban] | +0.1534 | [+0.0923, +0.2156] | [+0.0024, +0.3126] | 0.0456 | 0.593 | 0.312 | 67% | +0.52 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Bare Land] | -0.3527 | [-0.5443, -0.1759] | [-0.6299, +0.0130] | 0.103 | 1 | 0.375 | 17% | -0.45 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Water] | -0.1128 | [-0.2536, +0.0069] | [-0.3564, +0.1108] | 0.664 | 1 | 0.0625 | 83% | +1.19 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

