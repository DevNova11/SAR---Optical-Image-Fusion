### change_benchmark_P5_c01_p2_saropt_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0157 | [-0.0062, +0.0456] | [-0.0060, +0.1399] | 0.248 | 1 | 0.5 | 33% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0476 | [-0.0923, -0.0022] | [-0.1080, -0.0052] | 0.008 | 0.216 | 0.188 | 17% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0148 | [-0.1187, +0.0764] | [-0.1440, +0.0956] | 0.939 | 1 | 0.5 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0138 | [-0.0034, +0.0245] | [-0.0066, +0.0183] | 0.447 | 1 | 0.75 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | +0.0106 | [+0.0005, +0.0242] | [+0.0014, +0.0176] | 0.016 | 0.416 | 0.188 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | +0.0288 | [+0.0137, +0.0409] | [+0.0005, +0.0332] | 0.032 | 0.704 | 0.25 | 60% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0019 | [-0.0182, +0.0354] | [-0.0120, +0.1338] | 0.611 | 1 | 0.25 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0582 | [-0.1067, -0.0052] | [-0.1124, -0.0111] | 0.019 | 0.456 | 0.25 | 33% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0436 | [-0.1442, +0.0433] | [-0.1607, +0.0725] | 0.581 | 1 | 0.75 | 40% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0029 | [-0.0090, +0.0293] | [-0.0105, +0.0824] | 0.609 | 1 | 0.75 | 33% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0527 | [-0.0871, -0.0012] | [-0.1106, +0.0009] | 0.066 | 1 | 0.0625 | 0% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0194 | [-0.1373, +0.0711] | [-0.1852, +0.0574] | 0.695 | 1 | 0.75 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | -0.0091 | [-0.0147, +0.0039] | [-0.0110, +0.0022] | 0.17 | 1 | 0.5 | 17% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | +0.0199 | [-0.0030, +0.0562] | [+0.0022, +0.0322] | 0.033 | 0.704 | 0.25 | 50% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | +0.0189 | [-0.0136, +0.0388] | [-0.0277, +0.0250] | 0.456 | 1 | 1 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0121 | [-0.0044, +0.0333] | [-0.0012, +0.0801] | 0.208 | 1 | 0.5 | 33% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0727 | [-0.1188, -0.0109] | [-0.1137, -0.0251] | 0.006 | 0.168 | 0.125 | 17% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0383 | [-0.1333, +0.0378] | [-0.1576, +0.0407] | 0.42 | 1 | 0.75 | 40% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, urban_gain (whole) | +0.0665 | [+0.0438, +0.0842] | [+0.0186, +0.0754] | 0.005 | 0.145 | 0.25 | 50% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, forest_loss (whole) | -0.0019 | [-0.0353, +0.0247] | [-0.0098, +0.0212] | 0.871 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, water_change (whole) | +0.0193 | [-0.0103, +0.0358] | [-0.0188, +0.0409] | 0.622 | 1 | 1 | 33% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, urban_gain (whole) | +0.0591 | [+0.0346, +0.0719] | [+0.0107, +0.0704] | 0.017 | 0.425 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, forest_loss (whole) | -0.0103 | [-0.0680, +0.0297] | [-0.0285, +0.0175] | 0.628 | 1 | 0.812 | 33% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, water_change (whole) | +0.0400 | [-0.0131, +0.0798] | [-0.0244, +0.0894] | 0.622 | 1 | 0.625 | 40% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, urban_gain (whole) | +0.0640 | [+0.0325, +0.0828] | [+0.0068, +0.0797] | 0.024 | 0.552 | 0.375 | 50% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, forest_loss (whole) | -0.0137 | [-0.0595, +0.0210] | [-0.0262, +0.0123] | 0.622 | 1 | 0.688 | 33% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, water_change (whole) | +0.0538 | [+0.0028, +0.0794] | [-0.0474, +0.0782] | 0.481 | 1 | 0.5 | 33% | - | **suggestive** |
| calibrated vs argmax, true, trained:c01_p2_saropt, urban_gain (whole) | +0.1047 | [+0.0081, +0.1566] | [+0.0801, +0.1784] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| calibrated vs argmax, true, trained:c01_p2_saropt, forest_loss (whole) | -0.0199 | [-0.0961, +0.0662] | [-0.0506, +0.0520] | 0.635 | 1 | 0.875 | 33% | - | **noise** |
| calibrated vs argmax, true, trained:c01_p2_saropt, water_change (whole) | +0.0591 | [+0.0286, +0.1690] | [-0.0113, +0.1438] | 0.091 | 1 | 1 | 50% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

