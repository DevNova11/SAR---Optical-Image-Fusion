### change_benchmark_cc01_p2_saropt_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0617 | [+0.0032, +0.1221] | [+0.0137, +0.0957] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0093 | [-0.0344, +0.0647] | [-0.0439, +0.0713] | 0.97 | 1 | 0.562 | 20% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0143 | [-0.0223, +0.0497] | [-0.0426, +0.1374] | 0.554 | 1 | 0.5 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0269 | [+0.0020, +0.0446] | [-0.0015, +0.0352] | 0.061 | 0.976 | 0.25 | 75% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0242 | [+0.0040, +0.0470] | [-0.0008, +0.0538] | 0.124 | 1 | 0.562 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0100 | [+0.0005, +0.0331] | [+0.0043, +0.0195] | 0.02 | 0.36 | 0.25 | 75% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0348 | [-0.0077, +0.0785] | [+0.0152, +0.0603] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, forest_loss (hidden) | -0.0149 | [-0.0640, +0.0387] | [-0.0977, +0.0507] | 0.529 | 1 | 0.125 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0043 | [-0.0483, +0.0377] | [-0.0532, +0.1183] | 0.892 | 1 | 0.75 | 50% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0543 | [+0.0040, +0.0963] | [+0.0058, +0.0834] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0792 | [+0.0038, +0.1577] | [-0.0200, +0.1692] | 0.601 | 1 | 0.875 | 40% | - | **suggestive** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0467 | [-0.0048, +0.1348] | [-0.0169, +0.3301] | 0.294 | 1 | 0.5 | 67% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0240 | [-0.0028, +0.0410] | [-0.0035, +0.0365] | 0.423 | 1 | 0.625 | 75% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0398 | [-0.0002, +0.0683] | [-0.0144, +0.0648] | 0.545 | 1 | 0.75 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0511 | [+0.0001, +0.1099] | [-0.0044, +0.0591] | 0.145 | 1 | 0.5 | 67% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0303 | [+0.0012, +0.0563] | [+0.0052, +0.0470] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0394 | [-0.0142, +0.1130] | [-0.0379, +0.1211] | 0.723 | 1 | 1 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, water_change (hidden) | -0.0044 | [-0.0558, +0.0640] | [-0.0511, +0.2784] | 0.716 | 1 | 1 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, urban_gain (whole) | +0.1502 | [+0.0949, +0.1984] | [+0.0498, +0.2035] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, forest_loss (whole) | +0.0146 | [-0.0333, +0.0539] | [-0.0191, +0.0219] | 0.33 | 1 | 0.75 | 60% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, water_change (whole) | +0.1942 | [+0.0769, +0.3038] | [+0.0584, +0.2079] | 0.02 | 0.36 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, urban_gain (whole) | +0.1587 | [+0.0927, +0.2024] | [+0.0488, +0.1926] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, forest_loss (whole) | +0.0071 | [-0.0326, +0.0384] | [-0.0117, +0.0146] | 0.478 | 1 | 0.625 | 60% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, water_change (whole) | +0.1339 | [+0.0456, +0.2418] | [+0.0514, +0.1493] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, urban_gain (whole) | +0.1587 | [+0.0939, +0.2089] | [+0.0446, +0.2120] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, forest_loss (whole) | +0.0395 | [-0.0001, +0.0653] | [+0.0098, +0.0425] | 0.001 | 0.03 | 0.0625 | 100% | - | **real** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, water_change (whole) | +0.1889 | [+0.0747, +0.2991] | [+0.0119, +0.2787] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| calibrated vs argmax, true, head:cc01_p2_saropt, urban_gain (whole) | +0.2221 | [+0.1202, +0.2559] | [+0.0379, +0.2551] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, head:cc01_p2_saropt, forest_loss (whole) | +0.0224 | [-0.0220, +0.0620] | [-0.0080, +0.0359] | 0.206 | 1 | 0.938 | 60% | - | **noise** |
| calibrated vs argmax, true, head:cc01_p2_saropt, water_change (whole) | +0.4630 | [+0.2541, +0.5750] | [+0.1632, +0.5680] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

