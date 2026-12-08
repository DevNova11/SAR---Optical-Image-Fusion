### change_benchmark_cc05_p2_storyholdout_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, head:cc05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0415 | [+0.0043, +0.0796] | [+0.0065, +0.0739] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| nofill vs gaussian, head:cc05_p2_storyholdout, argmax, forest_loss (hidden) | +0.0217 | [-0.0128, +0.0596] | [-0.0181, +0.0535] | 0.639 | 1 | 0.25 | 60% | - | **noise** |
| nofill vs gaussian, head:cc05_p2_storyholdout, argmax, water_change (hidden) | +0.0130 | [+0.0014, +0.0365] | [-0.0102, +0.0801] | 0.272 | 1 | 0.75 | 50% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0010 | [-0.0071, +0.0083] | [-0.0007, +0.0014] | 0.326 | 1 | 0.875 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, argmax, forest_loss (hidden) | +0.0111 | [-0.0078, +0.0361] | [-0.0094, +0.0351] | 0.622 | 1 | 0.688 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, argmax, water_change (hidden) | +0.0026 | [+0.0001, +0.0068] | [+0.0007, +0.0038] | 0.02 | 0.4 | 0.25 | 75% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0405 | [+0.0079, +0.0749] | [+0.0072, +0.0732] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, argmax, forest_loss (hidden) | +0.0106 | [-0.0249, +0.0470] | [-0.0472, +0.0510] | 0.817 | 1 | 0.312 | 80% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, argmax, water_change (hidden) | +0.0104 | [-0.0002, +0.0328] | [-0.0124, +0.0794] | 0.287 | 1 | 0.75 | 50% | - | **noise** |
| nofill vs gaussian, head:cc05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0125 | [-0.0237, +0.0368] | [+0.0005, +0.0219] | 0.033 | 0.561 | 0.25 | 75% | - | **suggestive** |
| nofill vs gaussian, head:cc05_p2_storyholdout, calibrated, forest_loss (hidden) | +0.0484 | [-0.0030, +0.1104] | [-0.0063, +0.0992] | 0.409 | 1 | 0.188 | 80% | - | **noise** |
| nofill vs gaussian, head:cc05_p2_storyholdout, calibrated, water_change (hidden) | +0.0685 | [-0.0002, +0.2101] | [+0.0050, +0.4277] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, calibrated, urban_gain (hidden) | -0.0005 | [-0.0130, +0.0090] | [-0.0020, +0.0016] | 0.727 | 1 | 0.5 | 25% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, calibrated, forest_loss (hidden) | +0.0111 | [-0.0058, +0.0300] | [-0.0077, +0.0309] | 0.597 | 1 | 0.625 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, calibrated, water_change (hidden) | +0.0334 | [-0.0004, +0.0754] | [+0.0000, +0.0583] | 0.646 | 1 | 1 | 25% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0131 | [-0.0113, +0.0304] | [+0.0001, +0.0239] | 0.043 | 0.688 | 0.125 | 100% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, calibrated, forest_loss (hidden) | +0.0373 | [-0.0038, +0.0908] | [-0.0160, +0.0824] | 0.219 | 1 | 0.0625 | 100% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, calibrated, water_change (hidden) | +0.0351 | [-0.0000, +0.1458] | [+0.0050, +0.3699] | 0.00404 | 0.0848 | 0.25 | 100% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, urban_gain (whole) | +0.0850 | [+0.0385, +0.1291] | [+0.0336, +0.1474] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, forest_loss (whole) | +0.0051 | [-0.0443, +0.0579] | [-0.0294, +0.0285] | 0.622 | 1 | 0.75 | 80% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, water_change (whole) | +0.1704 | [+0.0419, +0.3250] | [+0.0138, +0.1830] | 0.02 | 0.4 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc05_p2_storyholdout, urban_gain (whole) | +0.1003 | [+0.0452, +0.1393] | [+0.0267, +0.1467] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, head:cc05_p2_storyholdout, forest_loss (whole) | +0.0014 | [-0.0486, +0.0558] | [-0.0325, +0.0314] | 0.819 | 1 | 0.812 | 80% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc05_p2_storyholdout, water_change (whole) | +0.1222 | [+0.0260, +0.2757] | [+0.0113, +0.1274] | 0.02 | 0.4 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc05_p2_storyholdout, urban_gain (whole) | +0.1480 | [+0.0743, +0.1818] | [+0.0258, +0.1673] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, nofill, head:cc05_p2_storyholdout, forest_loss (whole) | +0.0096 | [-0.0343, +0.0488] | [-0.0147, +0.0301] | 0.509 | 1 | 0.5 | 60% | - | **noise** |
| calibrated vs argmax, nofill, head:cc05_p2_storyholdout, water_change (whole) | +0.2305 | [+0.0681, +0.3867] | [+0.0115, +0.3935] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| calibrated vs argmax, true, head:cc05_p2_storyholdout, urban_gain (whole) | +0.1988 | [+0.0818, +0.2450] | [+0.0178, +0.2632] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, head:cc05_p2_storyholdout, forest_loss (whole) | +0.0146 | [-0.0391, +0.0732] | [-0.0220, +0.0686] | 0.54 | 1 | 0.375 | 60% | - | **noise** |
| calibrated vs argmax, true, head:cc05_p2_storyholdout, water_change (whole) | +0.4972 | [+0.2482, +0.6244] | [+0.1309, +0.5285] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

