### eval_P5_p2_crcdnet_s1_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3026 | [+0.1337, +0.4678] | [+0.0701, +0.5246] | 0.0116 | 0.0928 | 0.141 | 86% | +0.68 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0205 | [+0.0125, +0.0299] | [+0.0075, +0.0384] | 0.0002 | 0.0018 | 0.0156 | 100% | +0.88 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0075 | [+0.0028, +0.0117] | [-0.0000, +0.0129] | 0.0514 | 0.257 | 0.328 | 86% | +0.63 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0363 | [+0.0084, +0.0733] | [+0.0033, +0.1078] | 0.0166 | 0.101 | 0.297 | 71% | +0.44 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0286 | [-0.0026, +0.0666] | [-0.0323, +0.0899] | 0.173 | 0.645 | 0.938 | 67% | +0.02 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0072 | [-0.0129, +0.0266] | [-0.0151, +0.0208] | 0.671 | 0.671 | 0.188 | 14% | -0.62 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0432 | [+0.0091, +0.0992] | [+0.0062, +0.1366] | 0.0144 | 0.101 | 0.0938 | 71% | +0.74 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0896 | [-0.0108, +0.2495] | [-0.0079, +0.4026] | 0.263 | 0.645 | 0.75 | 40% | +0.44 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0131 | [+0.0028, +0.0389] | [-0.0110, +0.0582] | 0.161 | 0.645 | 0.5 | 33% | +0.43 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

