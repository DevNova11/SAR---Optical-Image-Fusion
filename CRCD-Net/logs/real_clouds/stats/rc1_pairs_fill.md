### realcloud_eval_pairs_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val.json (real)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7128 | [+0.3846, +1.0465] | [+0.1057, +1.3966] | 0.01 | 0.04 | 0.0625 | 83% | +0.84 | **real** |
| model vs gaussian_fill [ssim] | +0.0221 | [+0.0122, +0.0314] | [+0.0087, +0.0349] | 0.0016 | 0.008 | 0.0625 | 83% | +0.88 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0603 | [+0.0183, +0.1277] | [+0.0238, +0.1174] | 0.0002 | 0.0014 | 0.0625 | 83% | +1.11 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0494 | [+0.0119, +0.1168] | [+0.0047, +0.1439] | 0.0136 | 0.0408 | 0.25 | 60% | +0.62 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0025 | [-0.0296, +0.0279] | [-0.0331, +0.0236] | 0.851 | 1 | 0.562 | 67% | +0.31 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0240 | [-0.0161, +0.0537] | [-0.0332, +0.0603] | 0.539 | 1 | 0.562 | 50% | +0.31 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1000 | [+0.0376, +0.1584] | [-0.0425, +0.1035] | 0.536 | - | 0.75 | 50% | +0.26 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.1306 | [+0.0098, +0.4243] | [+0.0092, +0.5109] | 0.0002 | 0.0014 | 0.125 | 100% | +1.02 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_pairs_rc1_r2_d5_w64_early__l1_ssim__refine_s1_val.json (real)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.6563 | [+0.3660, +0.9572] | [+0.1362, +1.2677] | 0.0114 | 0.0456 | 0.0938 | 83% | +0.87 | **real** |
| model vs gaussian_fill [ssim] | +0.0218 | [+0.0129, +0.0304] | [+0.0095, +0.0340] | 0.0002 | 0.0014 | 0.0312 | 100% | +0.97 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0749 | [+0.0312, +0.1396] | [+0.0268, +0.1219] | 0.0002 | 0.0014 | 0.0625 | 83% | +1.03 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0456 | [+0.0050, +0.1123] | [-0.0004, +0.1358] | 0.0628 | 0.188 | 0.438 | 60% | +0.55 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0105 | [-0.0449, +0.0201] | [-0.0582, +0.0251] | 0.624 | 1 | 0.562 | 67% | +0.27 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0477 | [-0.0070, +0.0872] | [-0.0335, +0.1053] | 0.527 | 1 | 0.5 | 50% | +0.38 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1605 | [+0.1050, +0.2258] | [-0.0080, +0.1650] | 0.68 | - | 1 | 25% | +0.48 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.1312 | [+0.0103, +0.4189] | [+0.0096, +0.4971] | 0.0002 | 0.0014 | 0.125 | 100% | +0.92 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_pairs_rc1_r2_d5_w64_early__l1_ssim__refine_s2_val.json (real)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.7232 | [+0.4828, +0.9714] | [+0.3014, +1.1899] | 0.0002 | 0.0014 | 0.0625 | 83% | +1.16 | **real** |
| model vs gaussian_fill [ssim] | +0.0238 | [+0.0153, +0.0325] | [+0.0115, +0.0369] | 0.0002 | 0.0014 | 0.0312 | 100% | +1.07 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0670 | [+0.0265, +0.1307] | [+0.0196, +0.1171] | 0.0002 | 0.0014 | 0.0625 | 83% | +0.84 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0476 | [+0.0094, +0.1102] | [+0.0020, +0.1533] | 0.0368 | 0.11 | 0.375 | 60% | +0.50 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0063 | [-0.0383, +0.0234] | [-0.0515, +0.0249] | 0.754 | 0.754 | 0.594 | 67% | +0.33 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0399 | [+0.0043, +0.0675] | [-0.0133, +0.0667] | 0.354 | 0.709 | 0.375 | 50% | +0.40 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1268 | [+0.0822, +0.1942] | [-0.0216, +0.1306] | 0.536 | - | 0.75 | 50% | +0.42 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.1269 | [+0.0084, +0.4056] | [+0.0079, +0.4817] | 0.0002 | 0.0014 | 0.125 | 100% | +0.75 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### realcloud_eval_pairs_rc1_p2_crcdnet_s0_val.json (real)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3376 | [+0.1442, +0.5346] | [+0.0102, +0.6462] | 0.0464 | 0.278 | 0.125 | 67% | +0.68 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0086 | [+0.0018, +0.0148] | [-0.0023, +0.0172] | 0.122 | 0.609 | 0.219 | 83% | +0.52 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0115 | [-0.0041, +0.0220] | [-0.0196, +0.0223] | 0.599 | 1 | 0.938 | 50% | -0.05 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | -0.0071 | [-0.0262, +0.0144] | [-0.0340, +0.0233] | 0.632 | 1 | 0.375 | 40% | -0.34 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0183 | [-0.0269, -0.0094] | [-0.0228, -0.0055] | 0.0016 | 0.0112 | 0.281 | 17% | -0.61 | **real** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0069 | [-0.0284, +0.0344] | [-0.0436, +0.0449] | 0.772 | 1 | 0.562 | 50% | +0.25 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0768 | [+0.0208, +0.1003] | [-0.0088, +0.0793] | 0.536 | - | 0.75 | 50% | +0.49 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | -0.0007 | [-0.0030, +0.0034] | [-0.0172, +0.0033] | 0.657 | 1 | 0.75 | 25% | -0.44 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

