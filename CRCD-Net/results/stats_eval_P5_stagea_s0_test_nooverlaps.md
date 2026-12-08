### eval_P5_stagea_s0_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.9241 | [+0.5698, +1.3078] | [+0.3804, +1.7144] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.07 | **real** |
| model vs gaussian_fill [ssim] | +0.0457 | [+0.0350, +0.0584] | [+0.0289, +0.0711] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.66 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0252 | [+0.0212, +0.0293] | [+0.0182, +0.0335] | 0.0002 | 0.0018 | 0.0625 | 100% | +2.61 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0457 | [+0.0268, +0.0675] | [+0.0140, +0.0932] | 0.0014 | 0.0084 | 0.188 | 80% | +0.79 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.1183 | [+0.0741, +0.1616] | [+0.0540, +0.1881] | 0.0014 | 0.0084 | 0.125 | 80% | +0.91 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0272 | [-0.0012, +0.0521] | [-0.0110, +0.0453] | 0.319 | 0.638 | 0.625 | 40% | +0.38 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0118 | [-0.0136, +0.0371] | [-0.0389, +0.0336] | 0.468 | 0.638 | 0.188 | 80% | +0.62 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0347 | [+0.0077, +0.0791] | [-0.0033, +0.0800] | 0.133 | 0.399 | 0.5 | 67% | +0.75 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0365 | [+0.0054, +0.1208] | [+0.0017, +0.2198] | 0.0204 | 0.0816 | 0.25 | 75% | +0.54 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

