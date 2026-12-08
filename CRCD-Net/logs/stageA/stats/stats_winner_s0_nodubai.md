### eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7494 | [+0.4577, +1.0966] | [+0.3510, +1.4073] | 0.0002 | 0.0016 | 0.0625 | 100% | +0.98 | **real** |
| model vs gaussian_fill [ssim] | +0.0292 | [+0.0250, +0.0333] | [+0.0231, +0.0331] | 0.0002 | 0.0016 | 0.0625 | 100% | +3.01 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0201 | [+0.0164, +0.0242] | [+0.0141, +0.0257] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.16 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0428 | [-0.0198, +0.0909] | [+0.0167, +0.0722] | 0.0252 | 0.101 | 0.25 | 60% | +0.92 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0790 | [+0.0170, +0.1601] | [-0.0108, +0.2406] | 0.116 | 0.347 | 0.25 | 60% | +0.73 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0277 | [+0.0061, +0.0525] | [-0.0144, +0.0529] | 0.152 | 0.347 | 0.75 | 60% | +0.12 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0281 | [-0.0203, +0.0739] | [-0.0255, +0.0606] | 0.598 | 0.598 | 0.625 | 50% | +0.30 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.1300 | [-0.2823, +0.0000] | [-0.1313, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2092 | [-0.0172, +0.3923] | [+0.0679, +0.2117] | 0.000203 | 0.0016 | 0.25 | 100% | +1.94 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

