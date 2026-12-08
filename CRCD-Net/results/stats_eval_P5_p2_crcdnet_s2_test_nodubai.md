### eval_P5_p2_crcdnet_s2_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4047 | [+0.2764, +0.5391] | [+0.2202, +0.5952] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.22 | **real** |
| model vs gaussian_fill [ssim] | +0.0221 | [+0.0138, +0.0315] | [+0.0091, +0.0413] | 0.0002 | 0.0018 | 0.0312 | 100% | +0.96 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0107 | [+0.0078, +0.0140] | [+0.0067, +0.0145] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.36 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0124 | [+0.0004, +0.0252] | [-0.0052, +0.0232] | 0.123 | 0.74 | 1 | 33% | +0.03 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0171 | [-0.0104, +0.0489] | [-0.0493, +0.0618] | 0.356 | 0.863 | 0.688 | 33% | -0.16 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0215 | [-0.0045, +0.0534] | [-0.0093, +0.0371] | 0.216 | 0.863 | 0.875 | 33% | +0.10 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0075 | [-0.0011, +0.0187] | [-0.0074, +0.0272] | 0.18 | 0.863 | 0.312 | 67% | +0.48 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0061 | [-0.0226, +0.0229] | [-0.0117, +0.0103] | 0.536 | 0.863 | 1 | 50% | -0.22 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0095 | [+0.0010, +0.0284] | [+0.0000, +0.0285] | 0.173 | 0.863 | 0.5 | 40% | +0.54 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

