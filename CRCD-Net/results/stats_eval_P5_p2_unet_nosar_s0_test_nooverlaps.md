### eval_P5_p2_unet_nosar_s0_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.2184 | [+0.1577, +0.2793] | [+0.1354, +0.2904] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.52 | **real** |
| model vs gaussian_fill [ssim] | +0.0312 | [+0.0212, +0.0433] | [+0.0172, +0.0567] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.18 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0128 | [+0.0114, +0.0142] | [+0.0111, +0.0155] | 0.0002 | 0.0018 | 0.0625 | 100% | +3.90 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0160 | [+0.0027, +0.0271] | [+0.0091, +0.0226] | 0.0014 | 0.0084 | 0.188 | 80% | +0.80 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0706 | [+0.0317, +0.1003] | [+0.0349, +0.0881] | 0.0014 | 0.0084 | 0.125 | 80% | +1.10 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0036 | [-0.0216, +0.0220] | [-0.0086, +0.0095] | 0.49 | 1 | 0.625 | 40% | +0.31 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0116 | [-0.0310, +0.0101] | [-0.0293, +0.0253] | 0.54 | 1 | 0.562 | 20% | -0.31 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0197 | [+0.0015, +0.0493] | [-0.0049, +0.0235] | 0.396 | 1 | 0.75 | 67% | +0.45 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | -0.0022 | [-0.0094, +0.0050] | [-0.0106, +0.0007] | 0.154 | 0.616 | 0.5 | 25% | -0.63 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

