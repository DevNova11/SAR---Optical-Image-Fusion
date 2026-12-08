### eval_P5_stagea_s1_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.6803 | [+0.4454, +0.9328] | [+0.3397, +1.1441] | 0.0002 | 0.0018 | 0.0312 | 86% | +1.05 | **real** |
| model vs gaussian_fill [ssim] | +0.0354 | [+0.0250, +0.0477] | [+0.0195, +0.0596] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.17 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0174 | [+0.0135, +0.0209] | [+0.0125, +0.0215] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.78 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0455 | [+0.0166, +0.0855] | [+0.0045, +0.1293] | 0.012 | 0.06 | 0.156 | 71% | +0.57 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0237 | [+0.0015, +0.0536] | [+0.0005, +0.0687] | 0.0488 | 0.162 | 0.5 | 67% | +0.40 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0187 | [-0.0003, +0.0364] | [-0.0038, +0.0316] | 0.137 | 0.218 | 0.438 | 43% | +0.33 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0464 | [+0.0083, +0.0986] | [-0.0137, +0.1170] | 0.109 | 0.218 | 0.0781 | 86% | +0.81 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1008 | [+0.0045, +0.2623] | [+0.0063, +0.4050] | 0.0404 | 0.162 | 0.25 | 60% | +0.57 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0378 | [+0.0105, +0.1070] | [+0.0137, +0.1891] | 0.0036 | 0.0216 | 0.125 | 67% | +0.51 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

