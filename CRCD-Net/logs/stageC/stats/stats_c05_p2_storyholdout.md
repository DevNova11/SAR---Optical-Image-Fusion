### change_benchmark_c05_p2_storyholdout_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0191 | [+0.0072, +0.0353] | [+0.0012, +0.0407] | 0.022 | 0.572 | 0.125 | 67% | - | **suggestive** |
| nofill vs gaussian, trained:c05_p2_storyholdout, argmax, forest_loss (hidden) | -0.0160 | [-0.0415, +0.0280] | [-0.0484, +0.0349] | 0.736 | 1 | 0.25 | 60% | - | **noise** |
| nofill vs gaussian, trained:c05_p2_storyholdout, argmax, water_change (hidden) | -0.0126 | [-0.0438, +0.0019] | [-0.0332, +0.2257] | 0.403 | 1 | 0.875 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0065 | [+0.0007, +0.0175] | [+0.0002, +0.0287] | 0.022 | 0.572 | 0.25 | 50% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, argmax, forest_loss (hidden) | +0.0172 | [+0.0027, +0.0285] | [-0.0020, +0.0260] | 0.291 | 1 | 0.375 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, argmax, water_change (hidden) | +0.0066 | [-0.0058, +0.0467] | [-0.0038, +0.0815] | 0.342 | 1 | 0.375 | 75% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0127 | [-0.0006, +0.0254] | [-0.0163, +0.0291] | 0.479 | 1 | 0.25 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, argmax, forest_loss (hidden) | -0.0331 | [-0.0600, +0.0108] | [-0.0695, +0.0197] | 0.724 | 1 | 0.438 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, argmax, water_change (hidden) | -0.0192 | [-0.0791, -0.0013] | [-0.0896, +0.1447] | 0.172 | 1 | 0.875 | 50% | - | **suggestive** |
| nofill vs gaussian, trained:c05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0150 | [+0.0041, +0.0319] | [-0.0008, +0.0395] | 0.092 | 1 | 0.125 | 80% | - | **suggestive** |
| nofill vs gaussian, trained:c05_p2_storyholdout, calibrated, forest_loss (hidden) | -0.0249 | [-0.0474, +0.0167] | [-0.0534, +0.0307] | 0.521 | 1 | 1 | 33% | - | **noise** |
| nofill vs gaussian, trained:c05_p2_storyholdout, calibrated, water_change (hidden) | -0.0167 | [-0.0478, +0.0042] | [-0.0792, +0.2921] | 0.403 | 1 | 1 | 25% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0051 | [-0.0000, +0.0149] | [-0.0001, +0.0230] | 0.096 | 1 | 0.375 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, calibrated, forest_loss (hidden) | +0.0176 | [+0.0027, +0.0303] | [-0.0070, +0.0279] | 0.316 | 1 | 0.5 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c05_p2_storyholdout, calibrated, water_change (hidden) | +0.0064 | [-0.0050, +0.0528] | [-0.0034, +0.1255] | 0.491 | 1 | 0.625 | 75% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0099 | [-0.0007, +0.0231] | [-0.0165, +0.0268] | 0.432 | 1 | 0.125 | 67% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, calibrated, forest_loss (hidden) | -0.0426 | [-0.0656, -0.0038] | [-0.0763, +0.0070] | 0.245 | 1 | 0.188 | 17% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, calibrated, water_change (hidden) | -0.0231 | [-0.0797, -0.0050] | [-0.0976, +0.1666] | 0.144 | 1 | 1 | 25% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, urban_gain (whole) | +0.0087 | [+0.0013, +0.0259] | [+0.0048, +0.0383] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, forest_loss (whole) | +0.0072 | [-0.0085, +0.0250] | [-0.0090, +0.0281] | 0.323 | 1 | 0.25 | 67% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c05_p2_storyholdout, water_change (whole) | +0.0231 | [+0.0105, +0.0496] | [+0.0143, +0.0722] | 0.033 | 0.759 | 0.375 | 60% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c05_p2_storyholdout, urban_gain (whole) | +0.0087 | [+0.0018, +0.0286] | [+0.0040, +0.0463] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, gaussian, trained:c05_p2_storyholdout, forest_loss (whole) | +0.0055 | [-0.0078, +0.0197] | [-0.0079, +0.0237] | 0.359 | 1 | 0.25 | 67% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c05_p2_storyholdout, water_change (whole) | +0.0345 | [+0.0136, +0.0826] | [+0.0186, +0.1509] | 0.029 | 0.697 | 0.375 | 75% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c05_p2_storyholdout, urban_gain (whole) | +0.0107 | [+0.0017, +0.0310] | [+0.0028, +0.0454] | 0.003 | 0.081 | 0.0625 | 83% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c05_p2_storyholdout, forest_loss (whole) | +0.0004 | [-0.0105, +0.0163] | [-0.0083, +0.0241] | 0.672 | 1 | 0.25 | 50% | - | **noise** |
| calibrated vs argmax, nofill, trained:c05_p2_storyholdout, water_change (whole) | +0.0080 | [+0.0012, +0.0260] | [+0.0036, +0.1089] | 0.033 | 0.759 | 0.625 | 60% | - | **suggestive** |
| calibrated vs argmax, true, trained:c05_p2_storyholdout, urban_gain (whole) | +0.0169 | [-0.0049, +0.0860] | [-0.0010, +0.1213] | 0.112 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, true, trained:c05_p2_storyholdout, forest_loss (whole) | +0.0034 | [-0.0089, +0.0174] | [-0.0096, +0.0222] | 0.498 | 1 | 0.25 | 67% | - | **noise** |
| calibrated vs argmax, true, trained:c05_p2_storyholdout, water_change (whole) | +0.1192 | [+0.0710, +0.1501] | [+0.1068, +0.1642] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

