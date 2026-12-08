### eval_P5_stagea_s0_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.8289 | [+0.4808, +1.2128] | [+0.2924, +1.5479] | 0.0004 | 0.0024 | 0.0625 | 83% | +0.94 | **real** |
| model vs gaussian_fill [ssim] | +0.0443 | [+0.0342, +0.0561] | [+0.0286, +0.0672] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.62 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0245 | [+0.0194, +0.0295] | [+0.0179, +0.0321] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.99 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0619 | [+0.0373, +0.0947] | [+0.0198, +0.1360] | 0.0002 | 0.0018 | 0.0938 | 83% | +0.94 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.1183 | [+0.0741, +0.1622] | [+0.0540, +0.1882] | 0.0038 | 0.019 | 0.125 | 80% | +0.91 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0272 | [-0.0005, +0.0514] | [-0.0108, +0.0458] | 0.31 | 0.31 | 0.625 | 33% | +0.35 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0345 | [+0.0009, +0.0778] | [-0.0199, +0.0955] | 0.14 | 0.28 | 0.0938 | 83% | +0.80 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0948 | [+0.0244, +0.2176] | [+0.0202, +0.3193] | 0.0294 | 0.118 | 0.25 | 75% | +0.70 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0349 | [+0.0051, +0.1095] | [+0.0019, +0.2063] | 0.031 | 0.118 | 0.375 | 60% | +0.45 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

