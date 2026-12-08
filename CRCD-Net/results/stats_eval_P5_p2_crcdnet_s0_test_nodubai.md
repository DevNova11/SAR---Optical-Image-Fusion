### eval_P5_p2_crcdnet_s0_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4656 | [+0.2715, +0.6889] | [+0.1809, +0.8333] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.87 | **real** |
| model vs gaussian_fill [ssim] | +0.0244 | [+0.0166, +0.0329] | [+0.0116, +0.0414] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.15 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0126 | [+0.0085, +0.0172] | [+0.0067, +0.0191] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.13 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0150 | [+0.0029, +0.0293] | [-0.0060, +0.0344] | 0.155 | 0.776 | 0.625 | 67% | +0.19 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0109 | [-0.0171, +0.0434] | [-0.0522, +0.0621] | 0.601 | 0.795 | 0.562 | 17% | -0.17 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0104 | [-0.0059, +0.0259] | [-0.0086, +0.0235] | 0.397 | 0.795 | 0.688 | 33% | -0.21 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0198 | [+0.0015, +0.0406] | [-0.0126, +0.0374] | 0.231 | 0.776 | 0.188 | 67% | +0.64 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0156 | [-0.0119, +0.0411] | [+0.0004, +0.0266] | 0.0308 | 0.185 | 0.25 | 75% | +0.92 | **suggestive** |
| downstream model vs gaussian_fill [IoU Water] | +0.0185 | [+0.0047, +0.0549] | [+0.0000, +0.0640] | 0.173 | 0.776 | 0.5 | 40% | +0.55 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

