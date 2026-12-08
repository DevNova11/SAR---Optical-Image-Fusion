### eval_E_p2_crcdnet_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3650 | [+0.2196, +0.5241] | [+0.1151, +0.6504] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.01 | **real** |
| model vs gaussian_fill [ssim] | +0.0142 | [+0.0105, +0.0181] | [+0.0079, +0.0198] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.58 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0095 | [+0.0062, +0.0133] | [+0.0042, +0.0150] | 0.0014 | 0.007 | 0.125 | 80% | +1.13 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0383 | [+0.0084, +0.0590] | [+0.0048, +0.0496] | 0.0014 | 0.007 | 0.188 | 80% | +0.91 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0256 | [-0.0061, +0.0639] | [-0.0082, +0.0684] | 0.234 | 0.468 | 0.625 | 60% | +0.29 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0108 | [+0.0014, +0.0207] | [-0.0015, +0.0244] | 0.377 | 0.468 | 0.812 | 60% | +0.31 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0279 | [+0.0001, +0.0563] | [+0.0030, +0.0430] | 0.0002 | 0.0016 | 0.125 | 100% | +1.07 | **real** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0104 | [-0.0750, +0.0680] | [-0.0039, +0.0290] | 0.862 | - | 1 | 33% | +0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.1168 | [-0.0006, +0.2178] | [+0.0000, +0.1201] | 0.133 | 0.399 | 0.5 | 67% | +0.73 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_crcdnet_s1_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1522 | [-0.0082, +0.2944] | [-0.1657, +0.3825] | 0.326 | 0.977 | 0.375 | 80% | +0.42 | **noise** |
| model vs gaussian_fill [ssim] | +0.0122 | [+0.0085, +0.0158] | [+0.0052, +0.0180] | 0.0014 | 0.0112 | 0.125 | 80% | +1.43 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0073 | [+0.0042, +0.0104] | [+0.0018, +0.0118] | 0.0128 | 0.0896 | 0.125 | 80% | +1.00 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0301 | [-0.0010, +0.0524] | [-0.0005, +0.0417] | 0.0938 | 0.545 | 0.312 | 80% | +0.68 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0304 | [+0.0015, +0.0668] | [-0.0024, +0.0698] | 0.0908 | 0.545 | 0.188 | 80% | +0.67 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0031 | [-0.0069, +0.0130] | [-0.0100, +0.0121] | 0.49 | 0.98 | 0.375 | 40% | -0.56 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0260 | [-0.0058, +0.0556] | [-0.0111, +0.0482] | 0.577 | 0.98 | 0.625 | 50% | +0.42 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0256 | [-0.0797, +0.0250] | [-0.0305, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.1167 | [-0.0062, +0.2079] | [+0.0000, +0.1229] | 0.133 | 0.545 | 0.5 | 67% | +0.76 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_crcdnet_s2_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.2798 | [+0.1573, +0.4002] | [+0.0866, +0.4696] | 0.0058 | 0.0406 | 0.125 | 80% | +0.97 | **real** |
| model vs gaussian_fill [ssim] | +0.0113 | [+0.0073, +0.0152] | [+0.0038, +0.0174] | 0.0014 | 0.0112 | 0.125 | 80% | +1.23 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0069 | [+0.0040, +0.0100] | [+0.0016, +0.0112] | 0.0128 | 0.0768 | 0.125 | 80% | +0.99 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0424 | [-0.0032, +0.0748] | [-0.0050, +0.0557] | 0.215 | 0.644 | 0.562 | 60% | +0.39 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0259 | [-0.0149, +0.0770] | [-0.0204, +0.1007] | 0.494 | 0.987 | 0.625 | 60% | +0.31 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0072 | [-0.0002, +0.0148] | [-0.0025, +0.0181] | 0.602 | 0.987 | 0.938 | 40% | +0.21 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0111 | [-0.0267, +0.0081] | [-0.0216, -0.0050] | 0.023 | 0.115 | 0.375 | 25% | -0.80 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0016 | [-0.0668, +0.0431] | [-0.0032, +0.0069] | 0.868 | - | 1 | 33% | +0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.1885 | [-0.0056, +0.3381] | [+0.0000, +0.1949] | 0.133 | 0.532 | 0.5 | 67% | +0.64 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_crcdnet_s3_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4025 | [+0.1273, +0.6785] | [-0.1281, +0.8900] | 0.132 | 0.405 | 0.25 | 80% | +0.61 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0096 | [+0.0040, +0.0152] | [-0.0003, +0.0180] | 0.085 | 0.405 | 0.188 | 80% | +0.74 | **suggestive** |
| model vs gaussian_fill [ssim_composite] | +0.0065 | [+0.0016, +0.0115] | [-0.0020, +0.0138] | 0.128 | 0.405 | 0.25 | 80% | +0.56 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | +0.0687 | [+0.0196, +0.0954] | [+0.0086, +0.0836] | 0.0014 | 0.0098 | 0.125 | 80% | +0.81 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0478 | [+0.0017, +0.1083] | [+0.0005, +0.1315] | 0.0304 | 0.182 | 0.5 | 40% | +0.63 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0168 | [+0.0041, +0.0304] | [-0.0002, +0.0305] | 0.081 | 0.405 | 0.562 | 60% | +0.42 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0320 | [+0.0021, +0.0641] | [+0.0129, +0.0424] | 0.0002 | 0.0016 | 0.125 | 100% | +2.26 | **real** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0307 | [-0.0608, +0.1193] | [+0.0000, +0.0426] | 0.647 | - | 1 | 33% | +0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2161 | [+0.0122, +0.3877] | [+0.0000, +0.2230] | 0.133 | 0.405 | 0.5 | 67% | +0.84 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_d2_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.4845 | [+0.3057, +0.6778] | [+0.2031, +0.8743] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.09 | **real** |
| model vs gaussian_fill [ssim] | +0.0216 | [+0.0177, +0.0254] | [+0.0154, +0.0278] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.39 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0128 | [+0.0098, +0.0157] | [+0.0079, +0.0172] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.88 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0375 | [-0.0285, +0.0880] | [+0.0070, +0.0557] | 0.0252 | 0.126 | 0.25 | 60% | +0.75 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0698 | [+0.0176, +0.1348] | [-0.0051, +0.1610] | 0.0574 | 0.172 | 0.188 | 80% | +0.86 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0115 | [+0.0010, +0.0291] | [+0.0010, +0.0525] | 0.0362 | 0.145 | 0.625 | 60% | +0.37 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0230 | [-0.0241, +0.0635] | [-0.0464, +0.0593] | 0.612 | 0.612 | 1 | 50% | -0.00 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.1300 | [-0.2823, +0.0000] | [-0.1313, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2134 | [-0.0046, +0.3909] | [+0.0000, +0.2172] | 0.133 | 0.266 | 0.5 | 67% | +0.72 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_full_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3926 | [+0.1928, +0.6209] | [+0.1230, +0.8206] | 0.0002 | 0.0016 | 0.0625 | 100% | +0.77 | **real** |
| model vs gaussian_fill [ssim] | +0.0220 | [+0.0183, +0.0254] | [+0.0161, +0.0267] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.68 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0131 | [+0.0102, +0.0159] | [+0.0081, +0.0173] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.94 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0457 | [-0.0076, +0.0826] | [-0.0018, +0.0744] | 0.0964 | 0.482 | 0.188 | 80% | +0.67 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0726 | [+0.0188, +0.1407] | [-0.0095, +0.1934] | 0.104 | 0.482 | 0.188 | 80% | +0.77 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0021 | [-0.0140, +0.0157] | [-0.0114, +0.0345] | 0.895 | 1 | 0.625 | 40% | -0.25 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0007 | [-0.0372, +0.0350] | [-0.0447, +0.0286] | 0.922 | 1 | 0.75 | 50% | -0.23 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0533 | [-0.1835, +0.0125] | [-0.0656, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2108 | [+0.0033, +0.3820] | [+0.0000, +0.2141] | 0.133 | 0.482 | 0.5 | 67% | +0.86 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_nomask_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.3784 | [+0.2563, +0.5153] | [+0.2009, +0.6534] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.22 | **real** |
| model vs gaussian_fill [ssim] | +0.0206 | [+0.0174, +0.0240] | [+0.0150, +0.0263] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.64 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0120 | [+0.0098, +0.0142] | [+0.0086, +0.0155] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.33 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0484 | [-0.0160, +0.0918] | [+0.0006, +0.0733] | 0.024 | 0.096 | 0.312 | 80% | +0.59 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0590 | [+0.0081, +0.1262] | [-0.0121, +0.1804] | 0.149 | 0.399 | 0.188 | 80% | +0.66 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0161 | [+0.0042, +0.0343] | [+0.0012, +0.0573] | 0.0014 | 0.007 | 0.375 | 80% | +0.51 | **real** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0079 | [-0.0308, +0.0419] | [-0.0398, +0.0371] | 0.773 | 0.773 | 0.5 | 25% | -0.31 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.0583 | [-0.1748, +0.0000] | [-0.0660, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2172 | [+0.0050, +0.3898] | [+0.0000, +0.2248] | 0.133 | 0.399 | 0.5 | 67% | +0.78 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_nosar_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.1832 | [+0.0983, +0.2735] | [+0.0390, +0.3360] | 0.0092 | 0.0552 | 0.188 | 80% | +0.90 | **suggestive** |
| model vs gaussian_fill [ssim] | +0.0205 | [+0.0180, +0.0230] | [+0.0175, +0.0235] | 0.0002 | 0.0016 | 0.0625 | 100% | +3.53 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0116 | [+0.0097, +0.0134] | [+0.0093, +0.0141] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.63 | **real** |
| downstream model vs gaussian_fill [mIoU] | -0.0024 | [-0.0181, +0.0247] | [-0.0145, +0.0121] | 0.781 | 1 | 0.938 | 40% | -0.08 | **noise** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0033 | [-0.0154, +0.0270] | [-0.0261, +0.0467] | 0.797 | 1 | 0.312 | 80% | +0.40 | **noise** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0014 | [-0.0058, +0.0153] | [-0.0093, +0.0298] | 0.75 | 1 | 0.75 | 40% | -0.10 | **noise** |
| downstream model vs gaussian_fill [IoU Urban] | -0.0318 | [-0.0452, -0.0209] | [-0.0528, -0.0022] | 0.0252 | 0.126 | 0.375 | 25% | -0.73 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | +0.0234 | [-0.0411, +0.1441] | [+0.0000, +0.0401] | 0.686 | - | 1 | 33% | +0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | -0.0082 | [-0.0125, +0.0017] | [-0.0085, +0.0000] | 0.133 | 0.532 | 0.5 | 0% | -1.12 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_nossim_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | +0.5198 | [+0.3516, +0.7066] | [+0.2497, +0.8838] | 0.0002 | 0.0016 | 0.0625 | 100% | +1.22 | **real** |
| model vs gaussian_fill [ssim] | +0.0204 | [+0.0169, +0.0238] | [+0.0143, +0.0259] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.52 | **real** |
| model vs gaussian_fill [ssim_composite] | +0.0121 | [+0.0096, +0.0144] | [+0.0079, +0.0154] | 0.0002 | 0.0016 | 0.0625 | 100% | +2.16 | **real** |
| downstream model vs gaussian_fill [mIoU] | +0.0362 | [-0.0306, +0.0851] | [+0.0018, +0.0573] | 0.024 | 0.096 | 0.312 | 80% | +0.66 | **suggestive** |
| downstream model vs gaussian_fill [IoU Forest] | +0.0579 | [+0.0095, +0.1217] | [-0.0068, +0.1667] | 0.111 | 0.334 | 0.188 | 80% | +0.68 | **suggestive** |
| downstream model vs gaussian_fill [IoU Agriculture] | +0.0150 | [+0.0045, +0.0287] | [+0.0021, +0.0447] | 0.0048 | 0.024 | 0.312 | 80% | +0.52 | **real** |
| downstream model vs gaussian_fill [IoU Urban] | +0.0168 | [-0.0232, +0.0496] | [-0.0375, +0.0483] | 0.628 | 0.628 | 1 | 50% | -0.11 | **noise** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.1197 | [-0.2713, +0.0000] | [-0.1205, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | +0.2108 | [-0.0071, +0.3884] | [+0.0000, +0.2123] | 0.133 | 0.334 | 0.5 | 67% | +0.98 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### eval_E_p2_unet_saronly_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| model vs gaussian_fill [psnr] | -3.4908 | [-5.3807, -1.7503] | [-7.1276, -0.2796] | 0.0232 | 0.12 | 0.25 | 40% | -0.83 | **suggestive** |
| model vs gaussian_fill [ssim] | -0.0920 | [-0.1388, -0.0493] | [-0.1797, -0.0122] | 0.02 | 0.12 | 0.25 | 40% | -0.87 | **suggestive** |
| model vs gaussian_fill [ssim_composite] | -0.1047 | [-0.1579, -0.0562] | [-0.2067, -0.0153] | 0.02 | 0.12 | 0.25 | 40% | -0.87 | **suggestive** |
| downstream model vs gaussian_fill [mIoU] | -0.2291 | [-0.2956, -0.1624] | [-0.2701, -0.0629] | 0.0002 | 0.0016 | 0.0625 | 0% | -1.14 | **real** |
| downstream model vs gaussian_fill [IoU Forest] | -0.3973 | [-0.5320, -0.2561] | [-0.5991, -0.1225] | 0.0002 | 0.0016 | 0.0625 | 0% | -1.07 | **real** |
| downstream model vs gaussian_fill [IoU Agriculture] | -0.0466 | [-0.1102, -0.0037] | [-0.1527, +0.0178] | 0.249 | 0.399 | 0.812 | 60% | +0.13 | **suggestive** |
| downstream model vs gaussian_fill [IoU Urban] | +0.1079 | [+0.0194, +0.1917] | [-0.0729, +0.2378] | 0.199 | 0.399 | 0.25 | 75% | +0.67 | **suggestive** |
| downstream model vs gaussian_fill [IoU Bare Land] | -0.1300 | [-0.2823, +0.0000] | [-0.1313, +0.0000] | 0.647 | - | 1 | 0% | -0.58 | **insufficient** |
| downstream model vs gaussian_fill [IoU Water] | -0.6794 | [-0.8739, -0.4762] | [-0.7079, +0.0000] | 0.133 | 0.399 | 0.5 | 0% | -0.74 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

