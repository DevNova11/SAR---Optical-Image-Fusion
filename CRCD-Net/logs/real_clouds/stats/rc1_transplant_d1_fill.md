### realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val.json (transplant_d1)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.8091 | [+0.4116, +1.2641] | [+0.1616, +1.6969] | 0.003 | 0.012 | 0.0625 | 83% | +0.74 | **real** |
| model vs gaussian_fill [ssim] | +0.0316 | [+0.0219, +0.0411] | [+0.0158, +0.0479] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.28 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0393 | [+0.0160, +0.0893] | [+0.0143, +0.0868] | 0.0004 | 0.002 | 0.0312 | 100% | +1.16 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0971 | [+0.0392, +0.1729] | [+0.0088, +0.2361] | 0.0146 | 0.0438 | 0.125 | 67% | +0.76 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0019 | [-0.0271, +0.0337] | [-0.0375, +0.0486] | 0.731 | 0.919 | 0.125 | 67% | +0.80 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0246 | [-0.0040, +0.0522] | [-0.0230, +0.0462] | 0.459 | 0.919 | 0.25 | 67% | +0.59 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0421 | [-0.0323, +0.1974] | [-0.0498, +0.0427] | 0.681 | - | 1 | 25% | -0.05 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0309 | [+0.0008, +0.1814] | [+0.0006, +0.3103] | 0.0002 | 0.0014 | 0.125 | 100% | +1.03 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s1_val.json (transplant_d1)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7896 | [+0.4619, +1.1560] | [+0.2535, +1.5006] | 0.0002 | 0.0014 | 0.0625 | 83% | +0.89 | **real** |
| model vs gaussian_fill [ssim] | +0.0337 | [+0.0247, +0.0425] | [+0.0196, +0.0496] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.48 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0582 | [+0.0342, +0.1077] | [+0.0286, +0.1040] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.16 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0879 | [+0.0360, +0.1552] | [+0.0043, +0.2113] | 0.0264 | 0.106 | 0.125 | 67% | +0.67 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0160 | [-0.0082, +0.0417] | [-0.0198, +0.0583] | 0.287 | 0.32 | 0.0625 | 83% | +0.86 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0479 | [+0.0129, +0.0810] | [-0.0073, +0.0733] | 0.133 | 0.32 | 0.125 | 67% | +0.87 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0963 | [+0.0445, +0.2384] | [-0.0181, +0.0978] | 0.681 | - | 1 | 25% | +0.44 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0429 | [+0.0036, +0.2071] | [-0.0006, +0.3026] | 0.107 | 0.32 | 0.25 | 75% | +1.08 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s2_val.json (transplant_d1)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7852 | [+0.4986, +1.1106] | [+0.3161, +1.4084] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.01 | **real** |
| model vs gaussian_fill [ssim] | +0.0350 | [+0.0262, +0.0435] | [+0.0213, +0.0499] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.57 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0558 | [+0.0318, +0.1044] | [+0.0226, +0.1067] | 0.0002 | 0.0014 | 0.0312 | 100% | +0.94 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0947 | [+0.0372, +0.1710] | [+0.0047, +0.2413] | 0.0176 | 0.0528 | 0.125 | 67% | +0.70 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0110 | [-0.0234, +0.0466] | [-0.0391, +0.0661] | 0.535 | 0.535 | 0.0625 | 83% | +0.85 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0351 | [+0.0066, +0.0629] | [-0.0116, +0.0525] | 0.227 | 0.455 | 0.125 | 67% | +0.82 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0926 | [+0.0401, +0.2134] | [-0.0236, +0.0939] | 0.681 | - | 1 | 25% | +0.40 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0455 | [+0.0067, +0.2056] | [+0.0021, +0.2789] | 0.0002 | 0.0014 | 0.125 | 100% | +0.81 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_transplant_rc1_p2_crcdnet_s0_val.json (transplant_d1)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1000 | [-0.0182, +0.2197] | [-0.1179, +0.3276] | 0.385 | 1 | 0.469 | 67% | +0.33 | **noise** |
| model vs gaussian_fill [ssim] | +0.0030 | [-0.0042, +0.0092] | [-0.0112, +0.0135] | 0.574 | 1 | 0.656 | 83% | +0.18 | **noise** |
| downstream model vs gaussian_fill [mIoU] | +0.0155 | [+0.0058, +0.0257] | [-0.0094, +0.0214] | 0.484 | 1 | 0.5 | 50% | +0.27 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | -0.0132 | [-0.0356, +0.0027] | [-0.0521, +0.0070] | 0.273 | 1 | 0.438 | 33% | -0.48 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0001 | [-0.0104, +0.0117] | [-0.0078, +0.0067] | 0.882 | 1 | 0.812 | 17% | -0.13 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0199 | [+0.0024, +0.0389] | [-0.0078, +0.0395] | 0.299 | 1 | 0.312 | 50% | +0.57 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0655 | [+0.0375, +0.1009] | [-0.0218, +0.0702] | 0.681 | - | 1 | 25% | +0.30 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0054 | [-0.0000, +0.0215] | [-0.0019, +0.0188] | 0.133 | 0.932 | 0.375 | 75% | +0.64 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

