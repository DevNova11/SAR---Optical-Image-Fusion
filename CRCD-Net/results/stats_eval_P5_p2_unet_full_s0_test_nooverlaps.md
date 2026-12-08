### eval_P5_p2_unet_full_s0_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.5607 | [+0.3563, +0.7904] | [+0.2569, +1.0170] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.10 | **real** |
| model vs gaussian_fill [ssim] | +0.0377 | [+0.0273, +0.0498] | [+0.0220, +0.0636] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.40 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0187 | [+0.0159, +0.0211] | [+0.0133, +0.0225] | 0.0002 | 0.0018 | 0.0625 | 100% | +2.96 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0398 | [+0.0191, +0.0542] | [+0.0173, +0.0559] | 0.0014 | 0.0084 | 0.188 | 80% | +0.84 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.1070 | [+0.0478, +0.1505] | [+0.0320, +0.1317] | 0.0014 | 0.0084 | 0.125 | 80% | +1.07 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0058 | [-0.0307, +0.0256] | [-0.0235, +0.0247] | 0.722 | 0.953 | 0.875 | 40% | +0.06 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0089 | [-0.0072, +0.0272] | [-0.0189, +0.0256] | 0.476 | 0.953 | 0.625 | 60% | +0.30 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0554 | [+0.0234, +0.0752] | [-0.0040, +0.0592] | 0.133 | 0.532 | 0.5 | 67% | +0.66 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0217 | [+0.0060, +0.0541] | [+0.0000, +0.0764] | 0.154 | 0.532 | 0.5 | 50% | +0.61 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

