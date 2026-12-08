### eval_P5_p2_crcdnet_s2_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3220 | [+0.1397, +0.4855] | [+0.0372, +0.5496] | 0.023 | 0.184 | 0.234 | 86% | +0.70 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0202 | [+0.0122, +0.0294] | [+0.0074, +0.0377] | 0.0002 | 0.0018 | 0.0312 | 86% | +0.88 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0077 | [+0.0024, +0.0123] | [-0.0008, +0.0133] | 0.0696 | 0.334 | 0.406 | 86% | +0.59 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0360 | [+0.0070, +0.0764] | [+0.0016, +0.1069] | 0.0332 | 0.232 | 0.5 | 43% | +0.38 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0171 | [-0.0106, +0.0490] | [-0.0529, +0.0631] | 0.366 | 0.46 | 0.688 | 33% | -0.16 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0215 | [-0.0046, +0.0537] | [-0.0092, +0.0372] | 0.221 | 0.46 | 0.875 | 29% | +0.09 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0360 | [+0.0037, +0.0948] | [-0.0005, +0.1300] | 0.0522 | 0.313 | 0.156 | 71% | +0.63 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0951 | [-0.0034, +0.2589] | [-0.0064, +0.4070] | 0.153 | 0.46 | 0.625 | 60% | +0.43 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0100 | [+0.0019, +0.0284] | [+0.0000, +0.0286] | 0.0668 | 0.334 | 0.25 | 50% | +0.73 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

