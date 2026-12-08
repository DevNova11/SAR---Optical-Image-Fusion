### eval_P5_stagea_s1_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7277 | [+0.4600, +1.0238] | [+0.3327, +1.2618] | 0.0002 | 0.0018 | 0.0625 | 83% | +1.06 | **real** |
| model vs gaussian_fill [ssim] | +0.0398 | [+0.0285, +0.0533] | [+0.0237, +0.0663] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.28 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0191 | [+0.0151, +0.0227] | [+0.0148, +0.0224] | 0.0002 | 0.0018 | 0.0312 | 100% | +2.00 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0497 | [+0.0184, +0.0914] | [+0.0023, +0.1391] | 0.0368 | 0.147 | 0.188 | 67% | +0.61 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0438 | [+0.0015, +0.0835] | [-0.0145, +0.0780] | 0.183 | 0.366 | 0.625 | 60% | +0.40 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0215 | [-0.0009, +0.0421] | [-0.0081, +0.0347] | 0.183 | 0.366 | 0.5 | 33% | +0.30 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0461 | [+0.0078, +0.0985] | [-0.0155, +0.1238] | 0.117 | 0.352 | 0.0938 | 83% | +0.89 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1011 | [+0.0030, +0.2664] | [+0.0053, +0.4175] | 0.0294 | 0.147 | 0.25 | 75% | +0.65 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0360 | [+0.0096, +0.1029] | [+0.0136, +0.1885] | 0.0036 | 0.0216 | 0.125 | 80% | +0.56 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

