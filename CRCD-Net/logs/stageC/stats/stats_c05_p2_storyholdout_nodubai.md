### change_benchmark_c05_p2_storyholdout_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0105 | [-0.0032, +0.0379] | [-0.0023, +0.0568] | 0.095 | 1 | 0.125 | 80% | - | **noise** |
| nofill vs gaussian, trained:c05_p2_storyholdout, argmax, forest_loss (hidden) | -0.0160 | [-0.0404, +0.0264] | [-0.0484, +0.0348] | 0.745 | 1 | 0.25 | 60% | - | **noise** |
| nofill vs gaussian, trained:c05_p2_storyholdout, argmax, water_change (hidden) | -0.0157 | [-0.1145, +0.0611] | [-0.0357, +0.3033] | 0.891 | 1 | 0.75 | 67% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0172 | [+0.0006, +0.0294] | [+0.0000, +0.0363] | 0.032 | 0.736 | 0.25 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, argmax, forest_loss (hidden) | +0.0172 | [+0.0029, +0.0295] | [-0.0018, +0.0262] | 0.302 | 1 | 0.375 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, argmax, water_change (hidden) | +0.0642 | [+0.0004, +0.1508] | [+0.0020, +0.0911] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, argmax, urban_gain (hidden) | -0.0067 | [-0.0182, +0.0173] | [-0.0173, +0.0337] | 0.737 | 1 | 0.25 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, argmax, forest_loss (hidden) | -0.0331 | [-0.0605, +0.0073] | [-0.0658, +0.0199] | 0.723 | 1 | 0.438 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, argmax, water_change (hidden) | -0.0799 | [-0.1777, +0.0073] | [-0.0929, +0.2122] | 0.66 | 1 | 0.75 | 67% | - | **noise** |
| nofill vs gaussian, trained:c05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0080 | [-0.0022, +0.0343] | [-0.0030, +0.0526] | 0.246 | 1 | 0.125 | 100% | - | **noise** |
| nofill vs gaussian, trained:c05_p2_storyholdout, calibrated, forest_loss (hidden) | -0.0250 | [-0.0467, +0.0157] | [-0.0531, +0.0303] | 0.521 | 1 | 1 | 40% | - | **noise** |
| nofill vs gaussian, trained:c05_p2_storyholdout, calibrated, water_change (hidden) | -0.0254 | [-0.1161, +0.0818] | [-0.0916, +0.3955] | 0.891 | 1 | 1 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0137 | [-0.0024, +0.0254] | [-0.0036, +0.0291] | 0.13 | 1 | 0.375 | 75% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, calibrated, forest_loss (hidden) | +0.0176 | [+0.0026, +0.0310] | [-0.0065, +0.0282] | 0.265 | 1 | 0.5 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, calibrated, water_change (hidden) | +0.0619 | [-0.0006, +0.1665] | [+0.0006, +0.1390] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, calibrated, urban_gain (hidden) | -0.0057 | [-0.0188, +0.0175] | [-0.0227, +0.0389] | 0.843 | 1 | 0.125 | 80% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, calibrated, forest_loss (hidden) | -0.0426 | [-0.0653, -0.0038] | [-0.0731, +0.0069] | 0.244 | 1 | 0.188 | 20% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, calibrated, water_change (hidden) | -0.0873 | [-0.1999, +0.0051] | [-0.0996, +0.2565] | 0.516 | 1 | 1 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, urban_gain (whole) | +0.0292 | [+0.0163, +0.0419] | [+0.0119, +0.0430] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, forest_loss (whole) | +0.0075 | [-0.0089, +0.0253] | [-0.0090, +0.0278] | 0.389 | 1 | 0.25 | 80% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, water_change (whole) | +0.0592 | [+0.0221, +0.1037] | [-0.0180, +0.0802] | 0.163 | 1 | 0.5 | 50% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c05_p2_storyholdout, urban_gain (whole) | +0.0376 | [+0.0234, +0.0485] | [+0.0174, +0.0503] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, trained:c05_p2_storyholdout, forest_loss (whole) | +0.0058 | [-0.0078, +0.0209] | [-0.0093, +0.0243] | 0.443 | 1 | 0.25 | 80% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c05_p2_storyholdout, water_change (whole) | +0.1018 | [+0.0119, +0.1967] | [-0.0390, +0.1720] | 0.145 | 1 | 0.5 | 67% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c05_p2_storyholdout, urban_gain (whole) | +0.0298 | [+0.0128, +0.0469] | [+0.0056, +0.0542] | 0.008 | 0.192 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c05_p2_storyholdout, forest_loss (whole) | +0.0005 | [-0.0101, +0.0173] | [-0.0079, +0.0253] | 0.654 | 1 | 0.25 | 60% | - | **noise** |
| calibrated vs argmax, nofill, trained:c05_p2_storyholdout, water_change (whole) | +0.0184 | [+0.0048, +0.0570] | [-0.0248, +0.1313] | 0.163 | 1 | 0.75 | 50% | - | **suggestive** |
| calibrated vs argmax, true, trained:c05_p2_storyholdout, urban_gain (whole) | +0.1071 | [+0.0675, +0.1356] | [+0.0621, +0.1249] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, trained:c05_p2_storyholdout, forest_loss (whole) | +0.0037 | [-0.0091, +0.0189] | [-0.0117, +0.0228] | 0.521 | 1 | 0.25 | 80% | - | **noise** |
| calibrated vs argmax, true, trained:c05_p2_storyholdout, water_change (whole) | +0.1522 | [+0.1029, +0.1866] | [+0.0499, +0.1708] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

