### eval_r2_d5_w64_early__l1_ssim__refine_s2_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7441 | [+0.5169, +1.0014] | [+0.3932, +1.2355] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.29 | **real** |
| model vs gaussian_fill [ssim] | +0.0276 | [+0.0236, +0.0316] | [+0.0217, +0.0333] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.93 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0184 | [+0.0152, +0.0216] | [+0.0136, +0.0226] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.45 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0435 | [-0.0207, +0.0912] | [+0.0095, +0.0673] | 0.0252 | 0.101 | 0.25 | 60% | +0.80 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0613 | [+0.0021, +0.1396] | [-0.0124, +0.2118] | 0.218 | 0.437 | 0.375 | 60% | +0.56 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0444 | [+0.0155, +0.0699] | [-0.0117, +0.0748] | 0.127 | 0.38 | 0.688 | 60% | +0.29 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0327 | [-0.0146, +0.0771] | [-0.0266, +0.0653] | 0.596 | 0.596 | 0.5 | 50% | +0.35 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.1300 | [-0.2823, +0.0000] | [-0.1313, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2090 | [-0.0133, +0.3896] | [+0.0036, +0.2100] | 0.000203 | 0.0016 | 0.25 | 100% | +0.98 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

