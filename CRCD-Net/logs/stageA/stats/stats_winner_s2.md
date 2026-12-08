### eval_r2_d5_w64_early__l1_ssim__refine_s2_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.6759 | [+0.4712, +0.9075] | [+0.3746, +1.1036] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.22 | **real** |
| model vs gaussian_fill [ssim] | +0.0268 | [+0.0232, +0.0303] | [+0.0219, +0.0319] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.99 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0180 | [+0.0151, +0.0210] | [+0.0142, +0.0218] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.42 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0611 | [+0.0251, +0.1081] | [+0.0100, +0.0913] | 0.0154 | 0.077 | 0.125 | 67% | +0.95 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0587 | [-0.0006, +0.1358] | [-0.0154, +0.2118] | 0.277 | 0.832 | 0.375 | 50% | +0.51 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0140 | [-0.0333, +0.0483] | [-0.0795, +0.0673] | 0.805 | 0.916 | 0.688 | 50% | +0.27 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0456 | [+0.0100, +0.0804] | [-0.0192, +0.0738] | 0.17 | 0.679 | 0.25 | 60% | +0.57 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1088 | [+0.0737, +0.1757] | [-0.1313, +0.1120] | 0.681 | - | 1 | 25% | -0.05 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0781 | [-0.0126, +0.2394] | [-0.0106, +0.2100] | 0.458 | 0.916 | 0.375 | 75% | +0.72 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

