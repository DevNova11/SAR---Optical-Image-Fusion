### eval_P5_stagea_s2_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7184 | [+0.5031, +0.9614] | [+0.3981, +1.1837] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.17 | **real** |
| model vs gaussian_fill [ssim] | +0.0372 | [+0.0264, +0.0499] | [+0.0205, +0.0625] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.19 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0189 | [+0.0153, +0.0222] | [+0.0136, +0.0235] | 0.0002 | 0.0018 | 0.0156 | 100% | +2.07 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0494 | [+0.0241, +0.0866] | [+0.0115, +0.1169] | 0.0014 | 0.007 | 0.0938 | 86% | +0.68 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0471 | [+0.0190, +0.0914] | [+0.0148, +0.1294] | 0.0004 | 0.0024 | 0.0625 | 83% | +0.80 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0270 | [+0.0033, +0.0456] | [-0.0031, +0.0431] | 0.103 | 0.206 | 0.375 | 57% | +0.41 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0322 | [-0.0041, +0.0810] | [-0.0245, +0.0897] | 0.186 | 0.206 | 0.25 | 86% | +0.51 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1092 | [+0.0292, +0.2573] | [+0.0104, +0.3642] | 0.0404 | 0.121 | 0.25 | 60% | +0.59 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0315 | [+0.0088, +0.0797] | [+0.0137, +0.1054] | 0.0036 | 0.0144 | 0.125 | 67% | +0.66 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

