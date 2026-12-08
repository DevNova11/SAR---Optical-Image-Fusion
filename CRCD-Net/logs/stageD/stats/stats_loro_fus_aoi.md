### loro_fus_summary.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1902 | [+0.0223, +0.3381] | [-0.0804, +0.4068] | 0.151 | 1 | 0.271 | 81% | +0.22 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0274 | [+0.0226, +0.0325] | [+0.0183, +0.0374] | 0.0002 | 0.003 | 2e-05 | 90% | +1.01 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0130 | [+0.0100, +0.0159] | [+0.0076, +0.0181] | 0.0002 | 0.003 | 9e-05 | 90% | +0.81 | **real** |
| downstream model vs gaussian_fill [mIoU] | -0.0065 | [-0.0145, +0.0037] | [-0.0169, +0.0213] | 0.399 | 1 | 0.0941 | 52% | +0.31 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0058 | [-0.0057, +0.0189] | [-0.0124, +0.0264] | 0.513 | 1 | 0.0266 | 56% | +0.39 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0001 | [-0.0092, +0.0090] | [-0.0166, +0.0146] | 0.997 | 1 | 0.794 | 36% | -0.05 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0004 | [-0.0116, +0.0142] | [-0.0092, +0.0150] | 0.971 | 1 | 0.55 | 38% | +0.15 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0444 | [-0.0689, -0.0097] | [-0.0753, +0.0603] | 0.264 | 1 | 0.685 | 17% | +0.09 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0059 | [-0.0176, +0.0298] | [-0.0385, +0.0513] | 0.578 | 1 | 0.0869 | 65% | +0.35 | **noise** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [mIoU] | -0.0469 | [-0.1102, +0.0125] | [-0.1524, +0.0567] | 0.463 | 1 | 0.246 | 58% | +0.21 | **noise** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Forest] | -0.0526 | [-0.0981, -0.0094] | [-0.1331, +0.0182] | 0.147 | 1 | 0.383 | 41% | -0.17 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Agriculture] | +0.1303 | [+0.0445, +0.2098] | [-0.0190, +0.2430] | 0.0874 | 0.961 | 0.0182 | 57% | +0.45 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Urban] | +0.1534 | [+0.0923, +0.2156] | [+0.0477, +0.2618] | 0.0044 | 0.0572 | 0.00161 | 65% | +0.65 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Bare Land] | -0.3527 | [-0.5443, -0.1759] | [-0.6397, +0.0001] | 0.0512 | 0.614 | 0.22 | 24% | -0.32 | **suggestive** |
| downstream cloud_masked_sar_fallback vs gaussian_fill [IoU Water] | -0.1128 | [-0.2536, +0.0069] | [-0.3645, +0.0693] | 0.449 | 1 | 0.209 | 50% | +0.28 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

