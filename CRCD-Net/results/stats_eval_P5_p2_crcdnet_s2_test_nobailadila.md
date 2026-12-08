### eval_P5_p2_crcdnet_s2_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3648 | [+0.1584, +0.5521] | [+0.0256, +0.5913] | 0.0294 | 0.235 | 0.281 | 83% | +0.75 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0232 | [+0.0143, +0.0335] | [+0.0091, +0.0423] | 0.0002 | 0.0018 | 0.0625 | 83% | +0.98 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0087 | [+0.0026, +0.0140] | [-0.0021, +0.0145] | 0.103 | 0.427 | 0.438 | 83% | +0.61 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0383 | [+0.0060, +0.0820] | [-0.0046, +0.1132] | 0.0848 | 0.427 | 0.5 | 50% | +0.41 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0236 | [-0.0315, +0.0740] | [-0.0945, +0.0751] | 0.716 | 0.716 | 0.625 | 20% | -0.18 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0243 | [-0.0052, +0.0602] | [-0.0146, +0.0410] | 0.218 | 0.474 | 0.875 | 33% | +0.13 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0370 | [+0.0042, +0.0969] | [+0.0012, +0.1331] | 0.0388 | 0.272 | 0.0625 | 83% | +0.72 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0971 | [-0.0037, +0.2656] | [-0.0098, +0.4233] | 0.158 | 0.474 | 0.625 | 75% | +0.48 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0095 | [+0.0014, +0.0271] | [+0.0000, +0.0275] | 0.0712 | 0.427 | 0.25 | 60% | +0.84 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

