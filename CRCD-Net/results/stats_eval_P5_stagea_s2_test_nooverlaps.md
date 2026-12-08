### eval_P5_stagea_s2_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7919 | [+0.5156, +1.0914] | [+0.3858, +1.3913] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.16 | **real** |
| model vs gaussian_fill [ssim] | +0.0442 | [+0.0317, +0.0591] | [+0.0262, +0.0754] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.36 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0221 | [+0.0193, +0.0246] | [+0.0177, +0.0253] | 0.0002 | 0.0018 | 0.0625 | 100% | +3.51 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0406 | [+0.0239, +0.0585] | [+0.0110, +0.0663] | 0.0048 | 0.024 | 0.25 | 80% | +0.69 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0949 | [+0.0569, +0.1377] | [+0.0268, +0.1475] | 0.0014 | 0.0084 | 0.125 | 80% | +0.87 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0319 | [+0.0042, +0.0534] | [-0.0084, +0.0478] | 0.0976 | 0.293 | 0.5 | 60% | +0.47 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0075 | [-0.0185, +0.0345] | [-0.0427, +0.0312] | 0.64 | 0.64 | 0.562 | 80% | +0.32 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0395 | [+0.0089, +0.0764] | [-0.0018, +0.0729] | 0.133 | 0.293 | 0.5 | 67% | +0.90 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0293 | [+0.0058, +0.0786] | [+0.0019, +0.1041] | 0.0204 | 0.0816 | 0.25 | 75% | +0.60 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

