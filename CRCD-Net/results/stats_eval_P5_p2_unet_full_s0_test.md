### eval_P5_p2_unet_full_s0_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4788 | [+0.3060, +0.6726] | [+0.2214, +0.8609] | 0.0002 | 0.0018 | 0.0156 | 100% | +0.98 | **real** |
| model vs gaussian_fill [ssim] | +0.0315 | [+0.0221, +0.0422] | [+0.0157, +0.0531] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.18 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0154 | [+0.0118, +0.0187] | [+0.0089, +0.0208] | 0.0002 | 0.0018 | 0.0156 | 100% | +1.66 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0332 | [+0.0171, +0.0501] | [+0.0172, +0.0576] | 0.0002 | 0.0018 | 0.0625 | 86% | +0.91 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0599 | [+0.0163, +0.1148] | [+0.0312, +0.1240] | 0.0004 | 0.002 | 0.0625 | 83% | +1.05 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0074 | [-0.0216, +0.0224] | [-0.0191, +0.0227] | 0.601 | 0.601 | 0.875 | 29% | -0.10 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0137 | [-0.0012, +0.0310] | [-0.0113, +0.0253] | 0.196 | 0.392 | 0.375 | 71% | +0.35 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0604 | [+0.0333, +0.0939] | [+0.0011, +0.1028] | 0.0408 | 0.154 | 0.25 | 60% | +0.71 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0248 | [+0.0096, +0.0590] | [+0.0134, +0.0844] | 0.0386 | 0.154 | 0.25 | 50% | +0.73 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

