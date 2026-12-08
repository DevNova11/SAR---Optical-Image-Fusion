### change_benchmark_P5_c01_p2_saropt_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0056 | [-0.0096, +0.0246] | [-0.0080, +0.0195] | 0.764 | 1 | 0.75 | 33% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0059 | [-0.0183, +0.0042] | [-0.0073, -0.0000] | 0.043 | 0.946 | 0.375 | 20% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0168 | [-0.1155, +0.0665] | [-0.1440, +0.0911] | 0.898 | 1 | 0.5 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0135 | [-0.0049, +0.0247] | [-0.0067, +0.0184] | 0.537 | 1 | 0.75 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | +0.0137 | [-0.0004, +0.0345] | [-0.0003, +0.0200] | 0.066 | 1 | 0.375 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | +0.0272 | [+0.0127, +0.0390] | [+0.0003, +0.0313] | 0.032 | 0.832 | 0.25 | 60% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, urban_gain (hidden) | -0.0079 | [-0.0228, +0.0072] | [-0.0124, +0.0031] | 0.53 | 1 | 0.25 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0195 | [-0.0427, -0.0000] | [-0.0262, +0.0009] | 0.093 | 1 | 0.5 | 40% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0441 | [-0.1408, +0.0358] | [-0.1600, +0.0714] | 0.562 | 1 | 0.75 | 40% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | -0.0082 | [-0.0284, +0.0056] | [-0.0576, +0.0063] | 0.47 | 1 | 0.5 | 17% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0034 | [-0.0224, +0.0223] | [-0.0179, +0.0032] | 0.231 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0245 | [-0.1355, +0.0604] | [-0.1841, +0.0570] | 0.649 | 1 | 0.75 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | -0.0115 | [-0.0174, +0.0022] | [-0.0263, -0.0017] | 0.039 | 0.897 | 0.25 | 0% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | +0.0306 | [+0.0003, +0.0744] | [+0.0011, +0.0336] | 0.033 | 0.832 | 0.25 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | +0.0174 | [-0.0137, +0.0376] | [-0.0279, +0.0245] | 0.457 | 1 | 1 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0033 | [-0.0152, +0.0152] | [-0.0354, +0.0156] | 0.834 | 1 | 0.75 | 17% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0339 | [-0.0601, -0.0031] | [-0.0395, -0.0037] | 0.033 | 0.832 | 0.25 | 20% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0420 | [-0.1316, +0.0318] | [-0.1579, +0.0374] | 0.339 | 1 | 0.75 | 40% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, urban_gain (whole) | +0.0717 | [+0.0520, +0.0906] | [+0.0152, +0.0756] | 0.001 | 0.03 | 0.125 | 67% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, forest_loss (whole) | -0.0014 | [-0.0380, +0.0308] | [-0.0107, +0.0237] | 0.829 | 1 | 0.75 | 40% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, water_change (whole) | +0.0178 | [-0.0095, +0.0320] | [-0.0188, +0.0344] | 0.596 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, urban_gain (whole) | +0.0652 | [+0.0454, +0.0764] | [+0.0164, +0.0728] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, forest_loss (whole) | -0.0151 | [-0.0851, +0.0381] | [-0.0299, +0.0237] | 0.5 | 1 | 0.625 | 20% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, water_change (whole) | +0.0384 | [-0.0117, +0.0754] | [-0.0218, +0.0825] | 0.578 | 1 | 0.312 | 60% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, urban_gain (whole) | +0.0681 | [+0.0372, +0.0867] | [+0.0081, +0.0797] | 0.001 | 0.03 | 0.125 | 67% | - | **real** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, forest_loss (whole) | -0.0154 | [-0.0716, +0.0273] | [-0.0276, +0.0153] | 0.494 | 1 | 0.625 | 20% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, water_change (whole) | +0.0462 | [+0.0029, +0.0691] | [-0.0483, +0.0709] | 0.376 | 1 | 0.438 | 33% | - | **suggestive** |
| calibrated vs argmax, true, trained:c01_p2_saropt, urban_gain (whole) | +0.1015 | [-0.0115, +0.1510] | [+0.0044, +0.1152] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| calibrated vs argmax, true, trained:c01_p2_saropt, forest_loss (whole) | -0.0249 | [-0.1295, +0.0737] | [-0.0540, +0.0594] | 0.513 | 1 | 0.875 | 20% | - | **noise** |
| calibrated vs argmax, true, trained:c01_p2_saropt, water_change (whole) | +0.0501 | [+0.0237, +0.1351] | [-0.0037, +0.0849] | 0.065 | 1 | 0.938 | 67% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

