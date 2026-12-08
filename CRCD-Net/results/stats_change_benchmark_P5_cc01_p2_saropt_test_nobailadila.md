### change_benchmark_P5_cc01_p2_saropt_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0556 | [+0.0018, +0.1023] | [-0.0137, +0.1039] | 0.313 | 1 | 0.5 | 33% | - | **suggestive** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0179 | [-0.0250, +0.0825] | [-0.0132, +0.0297] | 0.443 | 1 | 1 | 40% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0372 | [-0.0266, +0.1028] | [-0.0226, +0.1423] | 0.573 | 1 | 0.5 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0189 | [-0.0013, +0.0283] | [-0.0093, +0.0259] | 0.463 | 1 | 0.5 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0155 | [+0.0007, +0.0378] | [+0.0023, +0.0179] | 0.005 | 0.15 | 0.125 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0374 | [+0.0103, +0.0565] | [+0.0004, +0.0530] | 0.032 | 0.84 | 0.25 | 50% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0367 | [-0.0000, +0.0760] | [-0.0051, +0.0854] | 0.265 | 1 | 0.5 | 33% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0023 | [-0.0323, +0.0483] | [-0.0270, +0.0118] | 0.908 | 1 | 0.625 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, water_change (hidden) | -0.0002 | [-0.0628, +0.0619] | [-0.0471, +0.0986] | 1 | 1 | 0.5 | 33% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0151 | [-0.0030, +0.0542] | [+0.0005, +0.0773] | 0.035 | 0.875 | 0.25 | 60% | - | **suggestive** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0396 | [-0.0477, +0.1116] | [-0.0217, +0.0669] | 0.63 | 1 | 0.875 | 50% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0449 | [-0.0543, +0.1467] | [-0.0726, +0.1703] | 0.572 | 1 | 0.25 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0107 | [-0.0043, +0.0581] | [+0.0005, +0.0122] | 0.03 | 0.84 | 0.25 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0215 | [-0.0020, +0.0435] | [-0.0011, +0.0341] | 0.171 | 1 | 0.5 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0178 | [-0.0056, +0.0242] | [-0.0047, +0.0229] | 0.183 | 1 | 0.75 | 33% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0044 | [-0.0161, +0.0192] | [-0.0054, +0.0759] | 0.406 | 1 | 0.5 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0181 | [-0.0523, +0.0812] | [-0.0379, +0.0373] | 0.636 | 1 | 0.875 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0271 | [-0.0596, +0.1284] | [-0.0758, +0.1524] | 0.746 | 1 | 0.25 | 60% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, urban_gain (whole) | +0.1231 | [+0.0629, +0.1622] | [+0.0100, +0.1307] | 0.031 | 0.84 | 0.375 | 50% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, forest_loss (whole) | -0.0249 | [-0.1597, +0.0593] | [-0.0747, +0.0356] | 0.63 | 1 | 0.75 | 40% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, water_change (whole) | +0.1244 | [+0.0069, +0.1858] | [-0.0238, +0.1976] | 0.593 | 1 | 0.5 | 33% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, urban_gain (whole) | +0.1389 | [+0.0548, +0.2061] | [-0.0003, +0.1487] | 0.064 | 1 | 0.375 | 50% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, forest_loss (whole) | -0.0214 | [-0.1425, +0.0477] | [-0.0614, +0.0241] | 0.603 | 1 | 0.875 | 40% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, water_change (whole) | +0.1595 | [+0.0040, +0.2511] | [-0.0307, +0.2772] | 0.618 | 1 | 0.5 | 33% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, urban_gain (whole) | +0.1242 | [+0.0622, +0.1724] | [+0.0176, +0.1334] | 0.017 | 0.493 | 0.375 | 50% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, forest_loss (whole) | -0.0047 | [-0.1101, +0.0484] | [-0.0342, +0.0343] | 0.849 | 1 | 0.875 | 50% | - | **noise** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, water_change (whole) | +0.1664 | [+0.0218, +0.2137] | [-0.0029, +0.2237] | 0.294 | 1 | 0.25 | 50% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, urban_gain (whole) | +0.2417 | [+0.0881, +0.3044] | [+0.0008, +0.2555] | 0.046 | 1 | 0.25 | 50% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, forest_loss (whole) | -0.0243 | [-0.1690, +0.0735] | [-0.0699, +0.0456] | 0.632 | 1 | 0.875 | 50% | - | **noise** |
| calibrated vs argmax, true, head:cc01_p2_saropt, water_change (whole) | +0.2796 | [+0.1968, +0.3605] | [-0.0029, +0.2883] | 0.06 | 1 | 0.625 | 50% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

