### change_benchmark_c01_p2_saropt_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0361 | [+0.0127, +0.0703] | [+0.0066, +0.0757] | 0.025 | 0.575 | 0.0625 | 100% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0210 | [-0.0657, +0.0347] | [-0.0749, +0.0449] | 0.522 | 1 | 0.875 | 33% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0139 | [-0.0364, +0.0089] | [-0.0199, +0.1843] | 0.557 | 1 | 0.875 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0104 | [+0.0015, +0.0276] | [+0.0013, +0.0376] | 0.005 | 0.125 | 0.125 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | +0.0325 | [+0.0070, +0.0547] | [-0.0010, +0.0559] | 0.122 | 1 | 0.188 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | +0.0123 | [+0.0023, +0.0495] | [+0.0029, +0.0850] | 0.001 | 0.03 | 0.125 | 100% | - | **negligible** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0257 | [+0.0059, +0.0499] | [-0.0235, +0.0479] | 0.29 | 1 | 0.188 | 80% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0535 | [-0.0958, -0.0013] | [-0.1159, +0.0172] | 0.298 | 1 | 0.125 | 17% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0263 | [-0.0670, -0.0073] | [-0.0586, +0.1023] | 0.135 | 1 | 1 | 25% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0284 | [+0.0081, +0.0575] | [+0.0029, +0.0635] | 0.03 | 0.639 | 0.125 | 80% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0187 | [-0.0589, +0.0536] | [-0.0724, +0.0736] | 0.643 | 1 | 0.5 | 60% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0162 | [-0.0465, +0.0282] | [-0.0268, +0.3506] | 0.593 | 1 | 0.875 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0080 | [+0.0003, +0.0224] | [+0.0000, +0.0273] | 0.054 | 1 | 0.25 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | +0.0327 | [+0.0108, +0.0505] | [-0.0019, +0.0553] | 0.106 | 1 | 0.312 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | +0.0118 | [-0.0034, +0.0654] | [-0.0010, +0.1397] | 0.132 | 1 | 0.25 | 75% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0205 | [+0.0040, +0.0423] | [-0.0194, +0.0423] | 0.298 | 1 | 0.125 | 80% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0514 | [-0.0988, +0.0174] | [-0.1168, +0.0395] | 0.542 | 1 | 0.562 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0280 | [-0.0661, -0.0062] | [-0.0598, +0.2108] | 0.206 | 1 | 0.875 | 50% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, urban_gain (whole) | +0.0124 | [+0.0051, +0.0331] | [+0.0036, +0.0539] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, forest_loss (whole) | +0.0033 | [-0.0115, +0.0153] | [-0.0121, +0.0165] | 0.569 | 1 | 0.375 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, water_change (whole) | +0.0179 | [+0.0084, +0.0384] | [+0.0144, +0.0563] | 0.033 | 0.66 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, urban_gain (whole) | +0.0091 | [+0.0035, +0.0229] | [+0.0032, +0.0407] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, forest_loss (whole) | +0.0001 | [-0.0190, +0.0173] | [-0.0178, +0.0171] | 0.954 | 1 | 0.938 | 33% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, water_change (whole) | +0.0300 | [+0.0069, +0.0478] | [+0.0221, +0.0440] | 0.029 | 0.639 | 0.5 | 75% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, urban_gain (whole) | +0.0124 | [+0.0028, +0.0359] | [+0.0013, +0.0618] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, forest_loss (whole) | -0.0068 | [-0.0182, +0.0097] | [-0.0182, +0.0162] | 0.618 | 1 | 0.688 | 50% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, water_change (whole) | +0.0178 | [+0.0064, +0.0551] | [+0.0129, +0.1389] | 0.001 | 0.03 | 0.125 | 100% | - | **negligible** |
| calibrated vs argmax, true, trained:c01_p2_saropt, urban_gain (whole) | +0.0236 | [-0.0010, +0.1084] | [-0.0003, +0.1519] | 0.057 | 1 | 0.0625 | 83% | - | **noise** |
| calibrated vs argmax, true, trained:c01_p2_saropt, forest_loss (whole) | +0.0009 | [-0.0299, +0.0343] | [-0.0245, +0.0397] | 0.993 | 1 | 0.625 | 33% | - | **noise** |
| calibrated vs argmax, true, trained:c01_p2_saropt, water_change (whole) | +0.0706 | [+0.0380, +0.0941] | [+0.0622, +0.1175] | 0.005 | 0.125 | 0.125 | 80% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

