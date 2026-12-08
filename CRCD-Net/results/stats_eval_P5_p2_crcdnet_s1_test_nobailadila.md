### eval_P5_p2_crcdnet_s1_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3466 | [+0.1575, +0.5345] | [+0.0786, +0.5834] | 0.0168 | 0.13 | 0.188 | 83% | +0.75 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0236 | [+0.0147, +0.0339] | [+0.0092, +0.0431] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.99 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0085 | [+0.0032, +0.0133] | [-0.0008, +0.0142] | 0.0704 | 0.371 | 0.375 | 83% | +0.68 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0403 | [+0.0092, +0.0805] | [-0.0015, +0.1175] | 0.0618 | 0.371 | 0.312 | 67% | +0.47 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0475 | [-0.0101, +0.0953] | [-0.1045, +0.1041] | 0.403 | 0.969 | 1 | 60% | -0.01 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0073 | [-0.0147, +0.0294] | [-0.0159, +0.0239] | 0.669 | 0.969 | 0.375 | 17% | -0.52 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0435 | [+0.0090, +0.1007] | [+0.0062, +0.1399] | 0.0162 | 0.13 | 0.0625 | 83% | +0.87 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0906 | [-0.0119, +0.2559] | [-0.0112, +0.4156] | 0.323 | 0.969 | 0.75 | 50% | +0.49 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0128 | [+0.0023, +0.0390] | [-0.0152, +0.0589] | 0.173 | 0.69 | 0.5 | 40% | +0.48 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

