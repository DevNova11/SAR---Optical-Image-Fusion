### eval_P5_stagea_s1_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7374 | [+0.5050, +0.9954] | [+0.4094, +1.2388] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.18 | **real** |
| model vs gaussian_fill [ssim] | +0.0364 | [+0.0253, +0.0493] | [+0.0194, +0.0633] | 0.0002 | 0.0018 | 0.0312 | 100% | +1.17 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0179 | [+0.0147, +0.0209] | [+0.0129, +0.0224] | 0.0002 | 0.0018 | 0.0312 | 100% | +2.30 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0229 | [+0.0086, +0.0447] | [-0.0005, +0.0673] | 0.0534 | 0.227 | 0.312 | 67% | +0.44 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0237 | [+0.0015, +0.0535] | [+0.0005, +0.0686] | 0.0454 | 0.227 | 0.5 | 67% | +0.40 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0188 | [-0.0002, +0.0366] | [-0.0035, +0.0320] | 0.128 | 0.383 | 0.438 | 50% | +0.35 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0187 | [-0.0057, +0.0455] | [-0.0271, +0.0425] | 0.358 | 0.383 | 0.156 | 83% | +0.68 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0152 | [-0.0109, +0.0528] | [-0.0035, +0.0710] | 0.181 | 0.383 | 0.5 | 50% | +0.50 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0382 | [+0.0104, +0.1149] | [+0.0030, +0.2037] | 0.029 | 0.174 | 0.25 | 60% | +0.49 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

