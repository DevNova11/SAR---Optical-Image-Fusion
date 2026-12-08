### eval_r2_d5_w64_early__l1_ssim__refine_s1_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7164 | [+0.4955, +0.9644] | [+0.3917, +1.1971] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.20 | **real** |
| model vs gaussian_fill [ssim] | +0.0255 | [+0.0216, +0.0292] | [+0.0200, +0.0310] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.63 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0167 | [+0.0137, +0.0195] | [+0.0123, +0.0206] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.26 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0643 | [+0.0308, +0.1116] | [+0.0241, +0.0859] | 0.005 | 0.025 | 0.125 | 67% | +1.17 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0597 | [+0.0088, +0.1237] | [-0.0063, +0.1688] | 0.117 | 0.351 | 0.25 | 50% | +0.57 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0146 | [-0.0169, +0.0382] | [-0.0494, +0.0495] | 0.627 | 0.752 | 0.25 | 67% | +0.47 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0551 | [+0.0204, +0.0899] | [-0.0020, +0.0795] | 0.065 | 0.26 | 0.188 | 80% | +0.83 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1107 | [+0.0699, +0.1894] | [-0.1313, +0.1145] | 0.681 | - | 1 | 25% | -0.04 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0813 | [-0.0078, +0.2461] | [-0.0059, +0.2151] | 0.376 | 0.752 | 0.25 | 75% | +1.08 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

