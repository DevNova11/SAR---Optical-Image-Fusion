### change_benchmark_P5_c01_p2_saropt_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0160 | [-0.0056, +0.0459] | [-0.0073, +0.1217] | 0.242 | 1 | 0.375 | 43% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0476 | [-0.0901, -0.0013] | [-0.1080, -0.0052] | 0.007 | 0.182 | 0.188 | 17% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0174 | [-0.1142, +0.0652] | [-0.1536, +0.0830] | 0.893 | 1 | 0.5 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0132 | [-0.0028, +0.0238] | [-0.0057, +0.0178] | 0.426 | 1 | 0.625 | 43% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | +0.0106 | [+0.0004, +0.0244] | [+0.0017, +0.0178] | 0.017 | 0.425 | 0.188 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | +0.0283 | [+0.0134, +0.0401] | [+0.0004, +0.0325] | 0.031 | 0.667 | 0.25 | 50% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0028 | [-0.0165, +0.0338] | [-0.0110, +0.1153] | 0.659 | 1 | 0.125 | 57% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0582 | [-0.1044, -0.0055] | [-0.1124, -0.0111] | 0.019 | 0.456 | 0.25 | 33% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0457 | [-0.1424, +0.0344] | [-0.1747, +0.0583] | 0.557 | 1 | 0.75 | 33% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0001 | [-0.0176, +0.0243] | [-0.0419, +0.0568] | 0.867 | 1 | 0.875 | 29% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0527 | [-0.0878, -0.0008] | [-0.1102, +0.0025] | 0.095 | 1 | 0.0625 | 0% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0245 | [-0.1372, +0.0613] | [-0.1838, +0.0529] | 0.655 | 1 | 0.75 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | -0.0104 | [-0.0158, +0.0020] | [-0.0210, -0.0007] | 0.046 | 0.874 | 0.25 | 14% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | +0.0199 | [-0.0030, +0.0562] | [+0.0021, +0.0323] | 0.034 | 0.68 | 0.25 | 50% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | +0.0178 | [-0.0138, +0.0369] | [-0.0265, +0.0248] | 0.458 | 1 | 1 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0105 | [-0.0087, +0.0309] | [-0.0228, +0.0604] | 0.305 | 1 | 0.75 | 29% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0727 | [-0.1177, -0.0120] | [-0.1126, -0.0252] | 0.006 | 0.168 | 0.125 | 17% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0423 | [-0.1317, +0.0318] | [-0.1576, +0.0309] | 0.335 | 1 | 0.75 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, urban_gain (whole) | +0.0648 | [+0.0427, +0.0806] | [+0.0171, +0.0739] | 0.001 | 0.03 | 0.125 | 57% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, forest_loss (whole) | -0.0019 | [-0.0350, +0.0247] | [-0.0100, +0.0216] | 0.898 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, water_change (whole) | +0.0204 | [-0.0062, +0.0355] | [-0.0175, +0.0415] | 0.578 | 1 | 0.5 | 43% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, urban_gain (whole) | +0.0577 | [+0.0345, +0.0702] | [+0.0138, +0.0687] | 0.006 | 0.168 | 0.0625 | 71% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, forest_loss (whole) | -0.0103 | [-0.0686, +0.0291] | [-0.0287, +0.0194] | 0.632 | 1 | 0.812 | 33% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, water_change (whole) | +0.0423 | [-0.0074, +0.0787] | [-0.0208, +0.0940] | 0.565 | 1 | 0.312 | 50% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, urban_gain (whole) | +0.0619 | [+0.0306, +0.0802] | [+0.0040, +0.0774] | 0.029 | 0.667 | 0.25 | 57% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, forest_loss (whole) | -0.0137 | [-0.0584, +0.0204] | [-0.0262, +0.0134] | 0.629 | 1 | 0.688 | 33% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, water_change (whole) | +0.0503 | [+0.0063, +0.0735] | [-0.0345, +0.0759] | 0.309 | 1 | 0.438 | 29% | - | **suggestive** |
| calibrated vs argmax, true, trained:c01_p2_saropt, urban_gain (whole) | +0.1027 | [+0.0071, +0.1500] | [+0.0754, +0.1574] | 0.001 | 0.03 | 0.0312 | 86% | - | **real** |
| calibrated vs argmax, true, trained:c01_p2_saropt, forest_loss (whole) | -0.0199 | [-0.0974, +0.0632] | [-0.0507, +0.0521] | 0.644 | 1 | 0.875 | 33% | - | **noise** |
| calibrated vs argmax, true, trained:c01_p2_saropt, water_change (whole) | +0.0599 | [+0.0290, +0.1521] | [+0.0204, +0.1548] | 0.03 | 0.667 | 0.938 | 57% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

