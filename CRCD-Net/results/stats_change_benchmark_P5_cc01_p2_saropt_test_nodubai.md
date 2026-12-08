### change_benchmark_P5_cc01_p2_saropt_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0526 | [+0.0005, +0.0986] | [-0.0136, +0.0929] | 0.407 | 1 | 0.5 | 33% | - | **suggestive** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | -0.0251 | [-0.0780, +0.0277] | [-0.1295, +0.0247] | 0.537 | 1 | 0.562 | 33% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0363 | [-0.0214, +0.0986] | [-0.0219, +0.1412] | 0.581 | 1 | 0.5 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0189 | [-0.0017, +0.0280] | [-0.0088, +0.0259] | 0.677 | 1 | 1 | 17% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0180 | [+0.0023, +0.0395] | [+0.0070, +0.0321] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0378 | [+0.0102, +0.0564] | [+0.0006, +0.0536] | 0.032 | 0.832 | 0.25 | 50% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0337 | [-0.0006, +0.0718] | [-0.0051, +0.0707] | 0.304 | 1 | 0.5 | 33% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, forest_loss (hidden) | -0.0431 | [-0.1033, +0.0025] | [-0.1639, +0.0090] | 0.321 | 1 | 0.312 | 17% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, water_change (hidden) | -0.0016 | [-0.0622, +0.0581] | [-0.0478, +0.0965] | 0.986 | 1 | 0.5 | 33% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0124 | [-0.0031, +0.0451] | [+0.0000, +0.0204] | 0.175 | 1 | 0.5 | 40% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0046 | [-0.0714, +0.0717] | [-0.0896, +0.0559] | 0.951 | 1 | 0.625 | 40% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0446 | [-0.0545, +0.1393] | [-0.0715, +0.1686] | 0.572 | 1 | 0.25 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0106 | [-0.0036, +0.0556] | [+0.0000, +0.0122] | 0.17 | 1 | 0.5 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0141 | [-0.0089, +0.0359] | [-0.0100, +0.0306] | 0.259 | 1 | 0.875 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0188 | [-0.0034, +0.0256] | [-0.0021, +0.0233] | 0.142 | 1 | 0.75 | 33% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0018 | [-0.0169, +0.0076] | [-0.0055, +0.0092] | 0.927 | 1 | 1 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | -0.0094 | [-0.0700, +0.0484] | [-0.0799, +0.0353] | 0.69 | 1 | 0.625 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0257 | [-0.0599, +0.1204] | [-0.0758, +0.1496] | 0.748 | 1 | 0.25 | 60% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, urban_gain (whole) | +0.1195 | [+0.0591, +0.1570] | [+0.0186, +0.1305] | 0.018 | 0.522 | 0.375 | 50% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, forest_loss (whole) | -0.0358 | [-0.1512, +0.0470] | [-0.0779, +0.0341] | 0.3 | 1 | 0.375 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, water_change (whole) | +0.1249 | [+0.0041, +0.1905] | [-0.0240, +0.1986] | 0.594 | 1 | 0.5 | 33% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, urban_gain (whole) | +0.1333 | [+0.0476, +0.1934] | [+0.0095, +0.1486] | 0.018 | 0.522 | 0.375 | 50% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, forest_loss (whole) | -0.0282 | [-0.1316, +0.0380] | [-0.0609, +0.0232] | 0.273 | 1 | 0.438 | 33% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, water_change (whole) | +0.1596 | [+0.0000, +0.2520] | [-0.0301, +0.2771] | 0.618 | 1 | 0.5 | 33% | - | **noise** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, urban_gain (whole) | +0.1205 | [+0.0586, +0.1640] | [+0.0214, +0.1324] | 0.019 | 0.522 | 0.375 | 50% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, forest_loss (whole) | -0.0084 | [-0.0904, +0.0376] | [-0.0298, +0.0275] | 0.517 | 1 | 0.875 | 40% | - | **noise** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, water_change (whole) | +0.1676 | [+0.0155, +0.2136] | [-0.0030, +0.2268] | 0.259 | 1 | 0.25 | 50% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, urban_gain (whole) | +0.2301 | [+0.0744, +0.2924] | [+0.0063, +0.2512] | 0.039 | 0.975 | 0.875 | 50% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, forest_loss (whole) | -0.0406 | [-0.1604, +0.0553] | [-0.0853, +0.0417] | 0.225 | 1 | 0.438 | 40% | - | **noise** |
| calibrated vs argmax, true, head:cc01_p2_saropt, water_change (whole) | +0.2820 | [+0.2062, +0.3631] | [-0.0000, +0.2925] | 0.055 | 1 | 0.625 | 50% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

