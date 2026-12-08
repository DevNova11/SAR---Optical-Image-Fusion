### change_benchmark_P5_cc01_p2_saropt_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0519 | [-0.0028, +0.1010] | [-0.0189, +0.0929] | 0.674 | 1 | 1 | 20% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0179 | [-0.0262, +0.0820] | [-0.0128, +0.0301] | 0.446 | 1 | 1 | 40% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0390 | [-0.0231, +0.1048] | [-0.0200, +0.1483] | 0.576 | 1 | 0.5 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0191 | [-0.0018, +0.0288] | [-0.0109, +0.0262] | 0.674 | 1 | 1 | 20% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0155 | [+0.0005, +0.0391] | [+0.0023, +0.0179] | 0.001 | 0.03 | 0.125 | 80% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0380 | [+0.0102, +0.0575] | [+0.0006, +0.0539] | 0.024 | 0.696 | 0.25 | 60% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0328 | [-0.0041, +0.0733] | [-0.0079, +0.0696] | 0.675 | 1 | 1 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0023 | [-0.0322, +0.0450] | [-0.0270, +0.0122] | 0.925 | 1 | 0.625 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0010 | [-0.0622, +0.0626] | [-0.0471, +0.1034] | 0.941 | 1 | 0.5 | 40% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0125 | [-0.0062, +0.0499] | [+0.0000, +0.0213] | 0.175 | 1 | 0.5 | 50% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0396 | [-0.0498, +0.1090] | [-0.0217, +0.0635] | 0.611 | 1 | 0.875 | 50% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0450 | [-0.0598, +0.1500] | [-0.0725, +0.1722] | 0.547 | 1 | 0.25 | 75% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0110 | [-0.0049, +0.0623] | [+0.0000, +0.0123] | 0.174 | 1 | 0.5 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0215 | [-0.0029, +0.0430] | [-0.0011, +0.0329] | 0.162 | 1 | 0.5 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0183 | [-0.0062, +0.0254] | [-0.0034, +0.0233] | 0.164 | 1 | 0.75 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0015 | [-0.0220, +0.0083] | [-0.0054, +0.0096] | 1 | 1 | 1 | 25% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0181 | [-0.0527, +0.0818] | [-0.0381, +0.0373] | 0.613 | 1 | 0.875 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0267 | [-0.0639, +0.1309] | [-0.0766, +0.1534] | 0.731 | 1 | 0.25 | 75% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, urban_gain (whole) | +0.1247 | [+0.0664, +0.1637] | [+0.0180, +0.1312] | 0.033 | 0.924 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, forest_loss (whole) | -0.0249 | [-0.1657, +0.0578] | [-0.0746, +0.0356] | 0.608 | 1 | 0.75 | 40% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, water_change (whole) | +0.1247 | [+0.0051, +0.1900] | [-0.0273, +0.1989] | 0.608 | 1 | 0.5 | 40% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, urban_gain (whole) | +0.1413 | [+0.0560, +0.2080] | [+0.0057, +0.1500] | 0.033 | 0.924 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, forest_loss (whole) | -0.0214 | [-0.1467, +0.0461] | [-0.0613, +0.0241] | 0.566 | 1 | 0.875 | 40% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, water_change (whole) | +0.1603 | [+0.0011, +0.2574] | [-0.0334, +0.2788] | 0.624 | 1 | 0.5 | 40% | - | **noise** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, urban_gain (whole) | +0.1266 | [+0.0668, +0.1738] | [+0.0205, +0.1335] | 0.033 | 0.924 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, forest_loss (whole) | -0.0047 | [-0.1131, +0.0470] | [-0.0342, +0.0310] | 0.811 | 1 | 0.875 | 50% | - | **noise** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, water_change (whole) | +0.1654 | [+0.0194, +0.2123] | [-0.0034, +0.2217] | 0.286 | 1 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, urban_gain (whole) | +0.2453 | [+0.0954, +0.3071] | [+0.0063, +0.2571] | 0.033 | 0.924 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, forest_loss (whole) | -0.0243 | [-0.1752, +0.0734] | [-0.0699, +0.0443] | 0.612 | 1 | 0.875 | 50% | - | **noise** |
| calibrated vs argmax, true, head:cc01_p2_saropt, water_change (whole) | +0.2787 | [+0.2065, +0.3714] | [-0.0225, +0.2872] | 0.108 | 1 | 0.625 | 60% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

