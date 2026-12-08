### loro_fus_summary.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1902 | [+0.0223, +0.3381] | [-0.2445, +0.4167] | 0.322 | 1 | 0.594 | 67% | +0.22 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0274 | [+0.0226, +0.0325] | [+0.0171, +0.0363] | 0.0002 | 0.003 | 0.0312 | 100% | +1.01 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0130 | [+0.0100, +0.0159] | [+0.0064, +0.0177] | 0.001 | 0.014 | 0.0625 | 83% | +0.81 | **real** |
| downstream model vs gaussian_fill [mIoU] | -0.0065 | [-0.0145, +0.0037] | [-0.0138, +0.0117] | 0.294 | 1 | 0.156 | 67% | +0.75 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0058 | [-0.0057, +0.0189] | [-0.0123, +0.0298] | 0.537 | 1 | 0.438 | 60% | +0.30 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0001 | [-0.0092, +0.0090] | [-0.0155, +0.0104] | 0.953 | 1 | 0.375 | 50% | +0.37 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0004 | [-0.0116, +0.0142] | [-0.0073, +0.0194] | 0.99 | 1 | 0.906 | 50% | +0.23 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0444 | [-0.0689, -0.0097] | [-0.0722, +0.0110] | 0.173 | 1 | 0.5 | 33% | -0.47 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0059 | [-0.0176, +0.0298] | [-0.0325, +0.1036] | 0.532 | 1 | 0.0625 | 83% | +0.86 | **noise** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [mIoU] | -0.0469 | [-0.1102, +0.0125] | [-0.1332, +0.0687] | 0.585 | 1 | 0.281 | 67% | +0.43 | **noise** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Forest] | -0.0526 | [-0.0981, -0.0094] | [-0.1299, +0.0447] | 0.201 | 1 | 0.625 | 40% | -0.22 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Agriculture] | +0.1303 | [+0.0445, +0.2098] | [-0.0716, +0.2405] | 0.177 | 1 | 0.312 | 67% | +0.53 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Urban] | +0.1534 | [+0.0923, +0.2156] | [+0.0024, +0.3126] | 0.0456 | 0.593 | 0.312 | 67% | +0.52 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Bare Land] | -0.3527 | [-0.5443, -0.1759] | [-0.6299, +0.0130] | 0.103 | 1 | 0.375 | 17% | -0.45 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Water] | -0.1128 | [-0.2536, +0.0069] | [-0.3564, +0.1108] | 0.664 | 1 | 0.0625 | 83% | +1.19 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

