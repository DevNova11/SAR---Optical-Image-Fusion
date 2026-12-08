### eval_P5_p2_crcdnet_s3_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7579 | [+0.4668, +1.0834] | [+0.3403, +1.2740] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.04 | **real** |
| model vs gaussian_fill [ssim] | +0.0286 | [+0.0193, +0.0387] | [+0.0154, +0.0478] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.24 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0154 | [+0.0106, +0.0208] | [+0.0104, +0.0202] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.28 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0166 | [+0.0005, +0.0330] | [-0.0179, +0.0396] | 0.243 | 0.82 | 0.625 | 60% | +0.30 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0292 | [-0.0235, +0.0752] | [-0.1061, +0.0833] | 0.557 | 1 | 0.875 | 40% | -0.13 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0195 | [+0.0002, +0.0372] | [-0.0042, +0.0289] | 0.137 | 0.82 | 0.625 | 40% | +0.33 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0167 | [+0.0011, +0.0307] | [-0.0157, +0.0395] | 0.171 | 0.82 | 0.0625 | 100% | +0.91 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0188 | [-0.0548, +0.0097] | [-0.0322, +0.0071] | 0.513 | 1 | 0.5 | 33% | -0.70 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0364 | [+0.0202, +0.0822] | [+0.0000, +0.0926] | 0.154 | 0.82 | 0.5 | 50% | +0.69 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

