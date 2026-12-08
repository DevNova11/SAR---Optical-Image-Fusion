### change_benchmark_P5_c01_p2_saropt_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0051 | [-0.0098, +0.0252] | [-0.0067, +0.0189] | 0.873 | 1 | 1 | 20% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0059 | [-0.0179, +0.0046] | [-0.0073, -0.0000] | 0.03 | 0.75 | 0.375 | 20% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0141 | [-0.1256, +0.0768] | [-0.1440, +0.1033] | 0.965 | 1 | 0.5 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0143 | [-0.0057, +0.0272] | [-0.0072, +0.0185] | 0.674 | 1 | 1 | 20% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | +0.0137 | [-0.0007, +0.0337] | [-0.0003, +0.0200] | 0.075 | 1 | 0.375 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | +0.0277 | [+0.0134, +0.0387] | [+0.0004, +0.0320] | 0.024 | 0.644 | 0.25 | 75% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, urban_gain (hidden) | -0.0092 | [-0.0255, +0.0067] | [-0.0127, +0.0007] | 0.801 | 1 | 0.5 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0195 | [-0.0429, -0.0001] | [-0.0262, +0.0005] | 0.098 | 1 | 0.5 | 40% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0417 | [-0.1486, +0.0471] | [-0.1600, +0.0903] | 0.609 | 1 | 0.75 | 50% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | -0.0053 | [-0.0130, +0.0075] | [-0.0116, +0.0068] | 0.69 | 1 | 1 | 20% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0034 | [-0.0228, +0.0226] | [-0.0174, +0.0033] | 0.227 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0194 | [-0.1412, +0.0767] | [-0.1868, +0.0705] | 0.732 | 1 | 0.75 | 67% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | -0.0101 | [-0.0155, +0.0042] | [-0.0113, +0.0000] | 0.174 | 1 | 0.5 | 0% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | +0.0306 | [+0.0002, +0.0753] | [+0.0011, +0.0335] | 0.023 | 0.644 | 0.25 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | +0.0185 | [-0.0166, +0.0383] | [-0.0289, +0.0245] | 0.421 | 1 | 1 | 67% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0048 | [-0.0087, +0.0167] | [-0.0012, +0.0160] | 0.738 | 1 | 1 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0339 | [-0.0613, -0.0028] | [-0.0396, -0.0037] | 0.023 | 0.644 | 0.25 | 20% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0379 | [-0.1378, +0.0447] | [-0.1579, +0.0473] | 0.453 | 1 | 0.75 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, urban_gain (whole) | +0.0738 | [+0.0566, +0.0935] | [+0.0164, +0.0771] | 0.033 | 0.792 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, forest_loss (whole) | -0.0014 | [-0.0399, +0.0297] | [-0.0107, +0.0237] | 0.785 | 1 | 0.75 | 40% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, water_change (whole) | +0.0165 | [-0.0132, +0.0321] | [-0.0192, +0.0303] | 0.624 | 1 | 1 | 40% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, urban_gain (whole) | +0.0670 | [+0.0479, +0.0793] | [+0.0128, +0.0759] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, forest_loss (whole) | -0.0151 | [-0.0888, +0.0366] | [-0.0299, +0.0239] | 0.475 | 1 | 0.625 | 20% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, water_change (whole) | +0.0359 | [-0.0167, +0.0767] | [-0.0274, +0.0758] | 0.623 | 1 | 0.625 | 50% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, urban_gain (whole) | +0.0706 | [+0.0395, +0.0893] | [+0.0142, +0.0801] | 0.033 | 0.792 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, forest_loss (whole) | -0.0154 | [-0.0729, +0.0259] | [-0.0276, +0.0156] | 0.473 | 1 | 0.625 | 20% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, water_change (whole) | +0.0494 | [-0.0008, +0.0760] | [-0.0719, +0.0747] | 0.546 | 1 | 0.5 | 40% | - | **noise** |
| calibrated vs argmax, true, trained:c01_p2_saropt, urban_gain (whole) | +0.1037 | [-0.0134, +0.1574] | [+0.0180, +0.1159] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, trained:c01_p2_saropt, forest_loss (whole) | -0.0249 | [-0.1323, +0.0729] | [-0.0541, +0.0595] | 0.485 | 1 | 0.875 | 20% | - | **noise** |
| calibrated vs argmax, true, trained:c01_p2_saropt, water_change (whole) | +0.0489 | [+0.0213, +0.1446] | [-0.0607, +0.0773] | 0.191 | 1 | 1 | 60% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

