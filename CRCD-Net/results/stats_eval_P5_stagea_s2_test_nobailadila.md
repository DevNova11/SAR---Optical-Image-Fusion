### eval_P5_stagea_s2_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7476 | [+0.4884, +1.0356] | [+0.3726, +1.2917] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.12 | **real** |
| model vs gaussian_fill [ssim] | +0.0416 | [+0.0297, +0.0556] | [+0.0238, +0.0686] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.29 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0206 | [+0.0167, +0.0238] | [+0.0152, +0.0246] | 0.0002 | 0.0018 | 0.0312 | 100% | +2.33 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0597 | [+0.0326, +0.0993] | [+0.0177, +0.1266] | 0.0002 | 0.0018 | 0.125 | 83% | +0.74 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0949 | [+0.0571, +0.1379] | [+0.0268, +0.1481] | 0.0038 | 0.018 | 0.125 | 80% | +0.87 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0316 | [+0.0042, +0.0526] | [-0.0085, +0.0471] | 0.122 | 0.243 | 0.5 | 50% | +0.42 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0318 | [-0.0043, +0.0823] | [-0.0261, +0.0948] | 0.212 | 0.243 | 0.281 | 83% | +0.53 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1101 | [+0.0289, +0.2650] | [+0.0219, +0.3742] | 0.0294 | 0.0883 | 0.25 | 75% | +0.68 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0299 | [+0.0077, +0.0752] | [+0.0135, +0.1010] | 0.0036 | 0.018 | 0.125 | 80% | +0.75 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

