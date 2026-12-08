### realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val.json (transplant)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7599 | [+0.4466, +1.1250] | [+0.2227, +1.4802] | 0.0012 | 0.006 | 0.0625 | 83% | +0.88 | **real** |
| model vs gaussian_fill [ssim] | +0.0339 | [+0.0271, +0.0410] | [+0.0242, +0.0433] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.90 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.1003 | [+0.0342, +0.1759] | [+0.0202, +0.1859] | 0.0046 | 0.0184 | 0.125 | 67% | +0.89 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0980 | [+0.0186, +0.2047] | [-0.0024, +0.2829] | 0.0778 | 0.233 | 0.25 | 50% | +0.67 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0437 | [-0.0127, +0.0985] | [-0.0435, +0.1205] | 0.31 | 0.31 | 0.0625 | 83% | +1.03 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0541 | [+0.0116, +0.0871] | [-0.0026, +0.0894] | 0.102 | 0.233 | 0.25 | 60% | +0.79 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0656 | [+0.0232, +0.1185] | [+0.0000, +0.0660] | 0.176 | - | 0.5 | 40% | +0.48 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2401 | [+0.0211, +0.5452] | [+0.0173, +0.5906] | 0.0002 | 0.0014 | 0.125 | 100% | +0.85 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s1_val.json (transplant)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7368 | [+0.4874, +1.0164] | [+0.3056, +1.3247] | 0.0002 | 0.0014 | 0.0625 | 83% | +1.08 | **real** |
| model vs gaussian_fill [ssim] | +0.0342 | [+0.0279, +0.0409] | [+0.0250, +0.0432] | 0.0002 | 0.0014 | 0.0312 | 100% | +2.05 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.1091 | [+0.0438, +0.1838] | [+0.0289, +0.1849] | 0.0002 | 0.0014 | 0.0312 | 100% | +0.93 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0976 | [+0.0229, +0.1967] | [+0.0064, +0.2635] | 0.0322 | 0.0644 | 0.188 | 67% | +0.64 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0493 | [-0.0053, +0.1030] | [-0.0348, +0.1212] | 0.223 | 0.223 | 0.0625 | 83% | +1.03 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0711 | [+0.0298, +0.1036] | [+0.0165, +0.1129] | 0.0002 | 0.0014 | 0.0625 | 100% | +1.02 | **real** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0907 | [+0.0460, +0.1529] | [+0.0000, +0.0917] | 0.176 | - | 0.5 | 40% | +0.47 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2369 | [+0.0167, +0.5413] | [+0.0080, +0.5899] | 0.0002 | 0.0014 | 0.125 | 100% | +0.84 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s2_val.json (transplant)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7126 | [+0.4827, +0.9761] | [+0.3292, +1.2637] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.12 | **real** |
| model vs gaussian_fill [ssim] | +0.0356 | [+0.0295, +0.0423] | [+0.0265, +0.0448] | 0.0002 | 0.0014 | 0.0312 | 100% | +2.16 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.1002 | [+0.0377, +0.1714] | [+0.0209, +0.1743] | 0.0002 | 0.0014 | 0.0312 | 100% | +0.90 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0853 | [+0.0145, +0.1754] | [-0.0005, +0.2440] | 0.0556 | 0.111 | 0.188 | 67% | +0.67 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0418 | [-0.0166, +0.0954] | [-0.0506, +0.1145] | 0.315 | 0.315 | 0.0625 | 83% | +1.15 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0638 | [+0.0205, +0.0977] | [+0.0021, +0.1010] | 0.031 | 0.093 | 0.188 | 80% | +0.78 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0849 | [+0.0411, +0.1484] | [+0.0000, +0.0863] | 0.176 | - | 0.5 | 40% | +0.49 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2252 | [+0.0156, +0.5156] | [+0.0095, +0.5584] | 0.0002 | 0.0014 | 0.125 | 100% | +0.75 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_transplant_rc1_p2_crcdnet_s0_val.json (transplant)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.0445 | [-0.0634, +0.1543] | [-0.1583, +0.2216] | 0.624 | 1 | 0.656 | 67% | +0.16 | **noise** |
| model vs gaussian_fill [ssim] | +0.0033 | [-0.0042, +0.0098] | [-0.0118, +0.0130] | 0.576 | 1 | 0.719 | 83% | +0.18 | **noise** |
| downstream model vs gaussian_fill [mIoU] | +0.0208 | [+0.0102, +0.0303] | [+0.0040, +0.0273] | 0.0106 | 0.0636 | 0.25 | 50% | +0.65 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0039 | [-0.0189, +0.0240] | [-0.0344, +0.0326] | 0.946 | 1 | 0.75 | 33% | -0.18 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0011 | [-0.0109, +0.0126] | [-0.0094, +0.0111] | 0.932 | 1 | 0.625 | 50% | +0.32 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0498 | [+0.0202, +0.0767] | [+0.0247, +0.0617] | 0.0002 | 0.0014 | 0.0625 | 100% | +1.95 | **real** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0465 | [+0.0342, +0.0565] | [+0.0000, +0.0486] | 0.176 | - | 0.5 | 40% | +0.46 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0029 | [-0.0021, +0.0113] | [-0.0012, +0.0162] | 0.46 | 1 | 0.25 | 75% | +0.72 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

