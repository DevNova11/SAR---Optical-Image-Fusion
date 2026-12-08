### change_benchmark_P5_cc01_p2_saropt_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0563 | [+0.0052, +0.1021] | [-0.0087, +0.0993] | 0.21 | 1 | 0.25 | 43% | - | **suggestive** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | -0.0251 | [-0.0760, +0.0283] | [-0.1267, +0.0250] | 0.551 | 1 | 0.562 | 33% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0346 | [-0.0250, +0.0951] | [-0.0210, +0.1356] | 0.603 | 1 | 0.5 | 29% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0188 | [-0.0008, +0.0279] | [-0.0072, +0.0257] | 0.463 | 1 | 0.5 | 29% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0180 | [+0.0025, +0.0406] | [+0.0069, +0.0342] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0373 | [+0.0109, +0.0565] | [+0.0005, +0.0531] | 0.031 | 0.806 | 0.25 | 43% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0375 | [+0.0019, +0.0772] | [-0.0031, +0.0809] | 0.147 | 1 | 0.25 | 43% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, forest_loss (hidden) | -0.0431 | [-0.0987, +0.0040] | [-0.1616, +0.0090] | 0.297 | 1 | 0.312 | 17% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, water_change (hidden) | -0.0027 | [-0.0617, +0.0527] | [-0.0480, +0.0904] | 0.988 | 1 | 0.5 | 29% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0148 | [-0.0011, +0.0476] | [+0.0002, +0.0399] | 0.045 | 1 | 0.25 | 50% | - | **suggestive** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0046 | [-0.0679, +0.0711] | [-0.0867, +0.0588] | 0.962 | 1 | 0.625 | 40% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0445 | [-0.0546, +0.1408] | [-0.0976, +0.1676] | 0.569 | 1 | 0.25 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0104 | [-0.0033, +0.0518] | [+0.0002, +0.0120] | 0.041 | 1 | 0.25 | 50% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0141 | [-0.0086, +0.0364] | [-0.0099, +0.0317] | 0.271 | 1 | 0.875 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0183 | [-0.0041, +0.0257] | [-0.0029, +0.0229] | 0.162 | 1 | 0.75 | 29% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0044 | [-0.0122, +0.0155] | [-0.0041, +0.0387] | 0.376 | 1 | 0.5 | 33% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | -0.0094 | [-0.0675, +0.0482] | [-0.0800, +0.0355] | 0.724 | 1 | 0.625 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0261 | [-0.0601, +0.1196] | [-0.0981, +0.1491] | 0.769 | 1 | 0.25 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, urban_gain (whole) | +0.1179 | [+0.0577, +0.1554] | [+0.0159, +0.1287] | 0.016 | 0.464 | 0.438 | 43% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, forest_loss (whole) | -0.0358 | [-0.1520, +0.0471] | [-0.0781, +0.0340] | 0.293 | 1 | 0.375 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, water_change (whole) | +0.1246 | [+0.0103, +0.1870] | [-0.0219, +0.1978] | 0.614 | 1 | 0.5 | 29% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, urban_gain (whole) | +0.1310 | [+0.0497, +0.1885] | [+0.0056, +0.1451] | 0.026 | 0.702 | 0.438 | 43% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, forest_loss (whole) | -0.0282 | [-0.1313, +0.0382] | [-0.0613, +0.0236] | 0.275 | 1 | 0.438 | 33% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, water_change (whole) | +0.1588 | [+0.0057, +0.2511] | [-0.0288, +0.2755] | 0.642 | 1 | 0.5 | 29% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, urban_gain (whole) | +0.1182 | [+0.0564, +0.1618] | [+0.0198, +0.1301] | 0.022 | 0.616 | 0.562 | 43% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, forest_loss (whole) | -0.0084 | [-0.0878, +0.0369] | [-0.0300, +0.0275] | 0.516 | 1 | 0.875 | 40% | - | **noise** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, water_change (whole) | +0.1684 | [+0.0227, +0.2184] | [-0.0025, +0.2274] | 0.206 | 1 | 0.25 | 43% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, urban_gain (whole) | +0.2268 | [+0.0709, +0.2892] | [+0.0003, +0.2484] | 0.05 | 1 | 0.875 | 43% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, forest_loss (whole) | -0.0406 | [-0.1593, +0.0554] | [-0.0853, +0.0399] | 0.232 | 1 | 0.438 | 40% | - | **noise** |
| calibrated vs argmax, true, head:cc01_p2_saropt, water_change (whole) | +0.2828 | [+0.2073, +0.3610] | [-0.0035, +0.2931] | 0.061 | 1 | 0.625 | 43% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

