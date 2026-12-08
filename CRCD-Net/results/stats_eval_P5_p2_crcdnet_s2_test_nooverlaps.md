### eval_P5_p2_crcdnet_s2_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4683 | [+0.3321, +0.6117] | [+0.2662, +0.6603] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.43 | **real** |
| model vs gaussian_fill [ssim] | +0.0258 | [+0.0166, +0.0363] | [+0.0120, +0.0475] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.10 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0123 | [+0.0094, +0.0158] | [+0.0094, +0.0155] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.63 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0142 | [-0.0032, +0.0307] | [-0.0185, +0.0244] | 0.343 | 1 | 1 | 40% | +0.03 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0236 | [-0.0319, +0.0730] | [-0.0945, +0.0751] | 0.7 | 1 | 0.625 | 20% | -0.18 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0243 | [-0.0055, +0.0601] | [-0.0146, +0.0409] | 0.195 | 0.877 | 0.875 | 40% | +0.14 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0080 | [-0.0009, +0.0190] | [-0.0055, +0.0323] | 0.146 | 0.877 | 0.125 | 80% | +0.57 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0062 | [-0.0253, +0.0243] | [-0.0181, +0.0103] | 0.538 | 1 | 1 | 67% | -0.24 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0090 | [+0.0004, +0.0279] | [+0.0000, +0.0285] | 0.154 | 0.877 | 0.5 | 50% | +0.62 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

