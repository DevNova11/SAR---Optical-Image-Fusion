### eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.6676 | [+0.4089, +0.9836] | [+0.3228, +1.2306] | 0.0002 | 0.0016 | 0.0312 | 100% | +0.92 | **real** |
| model vs gaussian_fill [ssim] | +0.0288 | [+0.0249, +0.0324] | [+0.0239, +0.0326] | 0.0002 | 0.0016 | 0.0312 | 100% | +3.01 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0202 | [+0.0163, +0.0241] | [+0.0153, +0.0247] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.03 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0520 | [+0.0191, +0.0949] | [+0.0109, +0.0834] | 0.0184 | 0.092 | 0.125 | 67% | +0.98 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0773 | [+0.0148, +0.1566] | [-0.0137, +0.2382] | 0.139 | 0.551 | 0.25 | 50% | +0.64 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0063 | [-0.0307, +0.0340] | [-0.0688, +0.0464] | 0.819 | 0.819 | 0.75 | 50% | +0.12 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0374 | [+0.0027, +0.0723] | [-0.0220, +0.0628] | 0.194 | 0.551 | 0.312 | 60% | +0.51 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0596 | [+0.0331, +0.0803] | [-0.1313, +0.0620] | 0.681 | - | 1 | 25% | -0.21 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0796 | [-0.0064, +0.2396] | [-0.0006, +0.2117] | 0.138 | 0.551 | 0.25 | 75% | +1.14 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

