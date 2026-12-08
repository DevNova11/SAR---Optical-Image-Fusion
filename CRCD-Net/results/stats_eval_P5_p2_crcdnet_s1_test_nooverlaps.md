### eval_P5_p2_crcdnet_s1_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4244 | [+0.2803, +0.5893] | [+0.2269, +0.6345] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.15 | **real** |
| model vs gaussian_fill [ssim] | +0.0259 | [+0.0166, +0.0368] | [+0.0114, +0.0480] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.09 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0116 | [+0.0085, +0.0151] | [+0.0083, +0.0158] | 0.0002 | 0.0018 | 0.0625 | 100% | +1.52 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0165 | [+0.0001, +0.0318] | [-0.0182, +0.0370] | 0.246 | 0.983 | 0.625 | 60% | +0.24 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0475 | [-0.0096, +0.0945] | [-0.1045, +0.1041] | 0.394 | 1 | 1 | 60% | -0.01 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0074 | [-0.0150, +0.0298] | [-0.0160, +0.0240] | 0.662 | 1 | 0.375 | 20% | -0.57 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0143 | [+0.0030, +0.0292] | [-0.0005, +0.0413] | 0.0706 | 0.424 | 0.125 | 80% | +0.71 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0002 | [-0.0383, +0.0288] | [-0.0123, +0.0117] | 0.933 | 1 | 0.75 | 33% | -0.37 | **noise** |
| downstream model vs gaussian_fill [IoU Water] | +0.0133 | [+0.0029, +0.0430] | [+0.0000, +0.0650] | 0.154 | 0.769 | 0.5 | 50% | +0.59 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

