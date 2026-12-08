### eval_r2_d5_w64_early__l1_ssim__refine_s1_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7959 | [+0.5479, +1.0744] | [+0.4231, +1.3450] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.27 | **real** |
| model vs gaussian_fill [ssim] | +0.0266 | [+0.0221, +0.0307] | [+0.0200, +0.0331] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.60 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0173 | [+0.0138, +0.0204] | [+0.0120, +0.0217] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.22 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0453 | [-0.0197, +0.0941] | [+0.0247, +0.0628] | 0.0252 | 0.0756 | 0.25 | 60% | +1.01 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0619 | [+0.0120, +0.1272] | [-0.0028, +0.1734] | 0.0798 | 0.16 | 0.25 | 60% | +0.64 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0322 | [+0.0113, +0.0514] | [+0.0025, +0.0606] | 0.0048 | 0.0192 | 0.25 | 80% | +0.52 | **real** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0487 | [+0.0014, +0.0939] | [-0.0173, +0.0798] | 0.231 | 0.231 | 0.375 | 75% | +0.62 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.1300 | [-0.2823, +0.0000] | [-0.1313, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2134 | [-0.0098, +0.3937] | [+0.0657, +0.2151] | 0.000203 | 0.0016 | 0.25 | 100% | +1.83 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

