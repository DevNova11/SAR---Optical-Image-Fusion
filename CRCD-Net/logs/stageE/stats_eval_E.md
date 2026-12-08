### eval_E_p2_crcdnet_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3030 | [+0.1644, +0.4524] | [+0.0784, +0.5742] | 0.0002 | 0.0016 | 0.0625 | 83% | +0.82 | **real** |
| model vs gaussian_fill [ssim] | +0.0122 | [+0.0085, +0.0159] | [+0.0061, +0.0182] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.29 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0074 | [+0.0040, +0.0111] | [+0.0015, +0.0134] | 0.0118 | 0.0472 | 0.125 | 67% | +0.82 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0353 | [+0.0185, +0.0585] | [+0.0121, +0.0459] | 0.0006 | 0.003 | 0.0938 | 83% | +1.09 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0258 | [-0.0058, +0.0654] | [-0.0100, +0.0689] | 0.221 | 0.443 | 0.625 | 50% | +0.26 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0063 | [-0.0049, +0.0160] | [-0.0152, +0.0195] | 0.801 | 0.801 | 0.812 | 50% | +0.29 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0309 | [+0.0111, +0.0541] | [+0.0046, +0.0430] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.30 | **real** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0664 | [+0.0507, +0.0854] | [-0.0037, +0.0674] | 0.275 | - | 0.5 | 50% | +0.75 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0469 | [+0.0004, +0.1367] | [+0.0014, +0.1198] | 0.0301 | 0.0902 | 0.25 | 75% | +0.62 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_crcdnet_s1_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1230 | [-0.0157, +0.2479] | [-0.1253, +0.3367] | 0.312 | 0.936 | 0.375 | 67% | +0.36 | **noise** |
| model vs gaussian_fill [ssim] | +0.0111 | [+0.0079, +0.0144] | [+0.0054, +0.0163] | 0.0002 | 0.0016 | 0.0625 | 83% | +1.35 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0062 | [+0.0034, +0.0090] | [+0.0013, +0.0108] | 0.01 | 0.07 | 0.0938 | 83% | +0.86 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0411 | [+0.0187, +0.0750] | [+0.0091, +0.0519] | 0.0242 | 0.145 | 0.156 | 83% | +0.85 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0306 | [+0.0016, +0.0673] | [-0.0022, +0.0701] | 0.0828 | 0.414 | 0.188 | 67% | +0.60 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0127 | [-0.0475, +0.0056] | [-0.0853, +0.0081] | 0.535 | 1 | 0.375 | 33% | -0.50 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0366 | [+0.0123, +0.0614] | [-0.0099, +0.0569] | 0.169 | 0.674 | 0.312 | 60% | +0.66 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1056 | [+0.0576, +0.1948] | [-0.0304, +0.1089] | 0.681 | - | 1 | 25% | +0.38 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0454 | [-0.0044, +0.1344] | [-0.0054, +0.1220] | 0.517 | 1 | 0.5 | 50% | +0.60 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_crcdnet_s2_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.2074 | [+0.0769, +0.3334] | [+0.0021, +0.4109] | 0.0454 | 0.227 | 0.188 | 67% | +0.64 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0098 | [+0.0062, +0.0133] | [+0.0036, +0.0157] | 0.0008 | 0.0064 | 0.0625 | 83% | +1.07 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0054 | [+0.0024, +0.0083] | [+0.0006, +0.0101] | 0.0264 | 0.185 | 0.125 | 67% | +0.72 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0571 | [+0.0288, +0.0898] | [-0.0010, +0.0749] | 0.0588 | 0.235 | 0.281 | 67% | +0.59 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0260 | [-0.0149, +0.0787] | [-0.0220, +0.0986] | 0.493 | 1 | 0.625 | 50% | +0.29 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0053 | [-0.0326, +0.0091] | [-0.0612, +0.0135] | 0.582 | 1 | 0.938 | 33% | +0.19 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0115 | [-0.0106, +0.0349] | [-0.0209, +0.0509] | 0.69 | 1 | 0.875 | 40% | +0.12 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1678 | [+0.1093, +0.2301] | [-0.0032, +0.1708] | 0.281 | - | 0.5 | 50% | +0.53 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0853 | [+0.0032, +0.2144] | [+0.0083, +0.1944] | 0.0301 | 0.185 | 0.25 | 75% | +0.58 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_crcdnet_s3_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3459 | [+0.1089, +0.5876] | [-0.0747, +0.7802] | 0.113 | 0.426 | 0.219 | 83% | +0.57 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0083 | [+0.0035, +0.0132] | [-0.0003, +0.0165] | 0.0612 | 0.306 | 0.156 | 83% | +0.68 | **suggestive** |
| model vs gaussian_fill [ssim_composite] | +0.0051 | [+0.0009, +0.0095] | [-0.0022, +0.0120] | 0.169 | 0.426 | 0.25 | 67% | +0.46 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0626 | [+0.0333, +0.1068] | [+0.0229, +0.0845] | 0.0002 | 0.0016 | 0.0625 | 83% | +0.97 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0479 | [+0.0021, +0.1087] | [+0.0006, +0.1310] | 0.0266 | 0.16 | 0.5 | 33% | +0.56 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0129 | [-0.0006, +0.0259] | [-0.0057, +0.0258] | 0.396 | 0.426 | 0.562 | 50% | +0.39 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0428 | [+0.0188, +0.0681] | [+0.0151, +0.0608] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.78 | **real** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1232 | [+0.0845, +0.2128] | [+0.0000, +0.1246] | 0.174 | - | 0.5 | 50% | +0.71 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0862 | [+0.0021, +0.2468] | [-0.0000, +0.2225] | 0.107 | 0.426 | 0.25 | 75% | +0.69 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_d2_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4436 | [+0.2875, +0.6160] | [+0.2182, +0.7766] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.07 | **real** |
| model vs gaussian_fill [ssim] | +0.0183 | [+0.0136, +0.0226] | [+0.0100, +0.0259] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.59 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0096 | [+0.0057, +0.0133] | [+0.0024, +0.0160] | 0.0126 | 0.063 | 0.0938 | 83% | +0.99 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0457 | [+0.0147, +0.0879] | [+0.0090, +0.0674] | 0.006 | 0.036 | 0.188 | 67% | +0.79 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0678 | [+0.0152, +0.1322] | [-0.0063, +0.1563] | 0.0938 | 0.375 | 0.188 | 67% | +0.74 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0081 | [-0.0037, +0.0244] | [-0.0045, +0.0434] | 0.221 | 0.664 | 0.625 | 50% | +0.34 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0174 | [-0.0131, +0.0471] | [-0.0348, +0.0512] | 0.578 | 1 | 0.938 | 60% | +0.03 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0554 | [+0.0291, +0.1012] | [-0.1313, +0.0578] | 0.681 | - | 1 | 25% | -0.23 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0794 | [-0.0174, +0.2367] | [-0.0102, +0.2165] | 0.512 | 1 | 0.5 | 50% | +0.57 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_full_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3792 | [+0.2065, +0.5743] | [+0.1489, +0.7358] | 0.0002 | 0.0016 | 0.0312 | 100% | +0.82 | **real** |
| model vs gaussian_fill [ssim] | +0.0198 | [+0.0161, +0.0233] | [+0.0139, +0.0254] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.18 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0115 | [+0.0085, +0.0143] | [+0.0067, +0.0162] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.57 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0337 | [+0.0034, +0.0767] | [-0.0054, +0.0707] | 0.121 | 0.52 | 0.156 | 83% | +0.67 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0717 | [+0.0174, +0.1387] | [-0.0100, +0.1961] | 0.104 | 0.52 | 0.188 | 67% | +0.68 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0195 | [-0.0531, +0.0029] | [-0.0925, +0.0157] | 0.389 | 1 | 0.625 | 33% | -0.23 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0091 | [-0.0173, +0.0338] | [-0.0428, +0.0290] | 0.628 | 1 | 1 | 60% | -0.06 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0297 | [+0.0083, +0.0704] | [-0.0656, +0.0309] | 0.681 | - | 1 | 25% | -0.03 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0776 | [-0.0093, +0.2419] | [-0.0096, +0.2136] | 0.512 | 1 | 0.5 | 50% | +0.66 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_nomask_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3368 | [+0.2278, +0.4609] | [+0.1733, +0.5811] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.13 | **real** |
| model vs gaussian_fill [ssim] | +0.0182 | [+0.0147, +0.0218] | [+0.0120, +0.0242] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.01 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0101 | [+0.0075, +0.0126] | [+0.0056, +0.0144] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.56 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0579 | [+0.0263, +0.0983] | [+0.0140, +0.0850] | 0.0046 | 0.023 | 0.156 | 83% | +0.73 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0573 | [+0.0056, +0.1221] | [-0.0157, +0.1766] | 0.169 | 0.675 | 0.188 | 67% | +0.59 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0104 | [-0.0024, +0.0262] | [-0.0100, +0.0411] | 0.344 | 1 | 0.375 | 67% | +0.46 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0187 | [-0.0085, +0.0426] | [-0.0382, +0.0411] | 0.4 | 1 | 0.875 | 40% | -0.03 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1181 | [+0.0836, +0.1695] | [-0.0660, +0.1207] | 0.681 | - | 1 | 25% | +0.25 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0849 | [-0.0081, +0.2419] | [-0.0056, +0.2243] | 0.516 | 1 | 0.5 | 50% | +0.63 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_nosar_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.0770 | [-0.0590, +0.2020] | [-0.1682, +0.2818] | 0.516 | 1 | 0.594 | 67% | +0.23 | **noise** |
| model vs gaussian_fill [ssim] | +0.0180 | [+0.0149, +0.0210] | [+0.0126, +0.0226] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.28 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0094 | [+0.0067, +0.0119] | [+0.0046, +0.0132] | 0.0002 | 0.0016 | 0.0625 | 83% | +1.40 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0029 | [-0.0155, +0.0318] | [-0.0177, +0.0196] | 0.883 | 1 | 0.625 | 50% | +0.18 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0029 | [-0.0161, +0.0267] | [-0.0270, +0.0467] | 0.828 | 1 | 0.312 | 67% | +0.37 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0391 | [-0.0990, -0.0017] | [-0.1692, +0.0195] | 0.439 | 1 | 0.75 | 33% | -0.09 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0003 | [-0.0273, +0.0304] | [-0.0464, +0.0647] | 0.964 | 1 | 1 | 40% | -0.01 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0772 | [+0.0157, +0.1905] | [+0.0000, +0.0781] | 0.2 | - | 0.5 | 50% | +0.79 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | -0.0267 | [-0.0553, +0.0000] | [-0.0423, -0.0055] | 0.0301 | 0.18 | 0.25 | 0% | -0.75 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_nossim_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4664 | [+0.3159, +0.6371] | [+0.2409, +0.8134] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.15 | **real** |
| model vs gaussian_fill [ssim] | +0.0184 | [+0.0148, +0.0218] | [+0.0124, +0.0242] | 0.0002 | 0.0016 | 0.0312 | 100% | +2.08 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0106 | [+0.0081, +0.0130] | [+0.0063, +0.0148] | 0.0002 | 0.0016 | 0.0312 | 100% | +1.71 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0546 | [+0.0230, +0.0961] | [+0.0168, +0.0761] | 0.0046 | 0.023 | 0.156 | 83% | +0.80 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0560 | [+0.0069, +0.1182] | [-0.0105, +0.1590] | 0.14 | 0.561 | 0.188 | 67% | +0.61 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0099 | [-0.0021, +0.0224] | [-0.0091, +0.0324] | 0.271 | 0.561 | 0.312 | 67% | +0.47 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0215 | [-0.0047, +0.0444] | [-0.0329, +0.0450] | 0.378 | 0.561 | 0.812 | 60% | +0.06 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.1014 | [+0.0652, +0.1631] | [-0.1203, +0.1042] | 0.681 | - | 1 | 25% | -0.04 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.0844 | [-0.0067, +0.2388] | [-0.0002, +0.2121] | 0.171 | 0.561 | 0.5 | 50% | +0.77 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_saronly_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | -3.2852 | [-4.9068, -1.8525] | [-6.3241, -0.6840] | 0.0078 | 0.039 | 0.125 | 33% | -0.85 | **real** |
| model vs gaussian_fill [ssim] | -0.0819 | [-0.1230, -0.0450] | [-0.1628, -0.0154] | 0.0092 | 0.039 | 0.125 | 33% | -0.82 | **real** |
| model vs gaussian_fill [ssim_composite] | -0.0944 | [-0.1409, -0.0530] | [-0.1874, -0.0199] | 0.0044 | 0.0264 | 0.125 | 33% | -0.84 | **real** |
| downstream model vs gaussian_fill [mIoU] | -0.2389 | [-0.2905, -0.1876] | [-0.2977, -0.0857] | 0.0002 | 0.0016 | 0.0312 | 0% | -1.32 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | -0.4096 | [-0.5379, -0.2741] | [-0.6108, -0.1368] | 0.0002 | 0.0016 | 0.0625 | 0% | -0.90 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0995 | [-0.1887, -0.0314] | [-0.2787, +0.0038] | 0.0712 | 0.142 | 0.781 | 67% | +0.12 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.1028 | [+0.0274, +0.1779] | [-0.0396, +0.2075] | 0.109 | 0.142 | 0.125 | 80% | +0.74 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.1571 | [-0.2967, -0.0414] | [-0.1571, +0.0000] | 0.174 | - | 0.5 | 0% | -0.86 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | -0.6310 | [-0.7213, -0.5455] | [-0.7064, -0.1103] | 0.0301 | 0.0902 | 0.25 | 0% | -1.04 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

