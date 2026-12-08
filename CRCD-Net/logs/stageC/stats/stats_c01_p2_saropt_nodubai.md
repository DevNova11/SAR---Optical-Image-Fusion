### change_benchmark_c01_p2_saropt_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0299 | [+0.0014, +0.0774] | [-0.0021, +0.0790] | 0.077 | 1 | 0.125 | 100% | - | **suggestive** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0211 | [-0.0620, +0.0342] | [-0.0826, +0.0443] | 0.521 | 1 | 0.875 | 40% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | +0.0211 | [-0.0519, +0.1093] | [-0.0072, +0.2885] | 0.488 | 1 | 0.75 | 67% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0285 | [+0.0062, +0.0458] | [+0.0104, +0.0476] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, forest_loss (hidden) | +0.0325 | [+0.0066, +0.0564] | [-0.0010, +0.0559] | 0.106 | 1 | 0.188 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, argmax, water_change (hidden) | +0.0672 | [+0.0008, +0.1469] | [+0.0082, +0.0925] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, urban_gain (hidden) | +0.0014 | [-0.0293, +0.0433] | [-0.0436, +0.0470] | 0.789 | 1 | 0.25 | 75% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, forest_loss (hidden) | -0.0536 | [-0.0987, +0.0015] | [-0.1082, +0.0146] | 0.27 | 1 | 0.125 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, argmax, water_change (hidden) | -0.0461 | [-0.1040, +0.0205] | [-0.0612, +0.1960] | 0.493 | 1 | 1 | 33% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0179 | [-0.0021, +0.0589] | [-0.0025, +0.0722] | 0.096 | 1 | 0.125 | 100% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0187 | [-0.0582, +0.0534] | [-0.0724, +0.0751] | 0.628 | 1 | 0.5 | 60% | - | **noise** |
| nofill vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | +0.0462 | [-0.0684, +0.2089] | [-0.0110, +0.4401] | 0.488 | 1 | 0.75 | 67% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | +0.0193 | [-0.0006, +0.0342] | [-0.0011, +0.0335] | 0.082 | 1 | 0.25 | 75% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | +0.0327 | [+0.0118, +0.0532] | [-0.0009, +0.0578] | 0.074 | 1 | 0.312 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c01_p2_saropt, calibrated, water_change (hidden) | +0.0847 | [-0.0037, +0.2046] | [+0.0020, +0.1573] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, urban_gain (hidden) | -0.0014 | [-0.0249, +0.0351] | [-0.0347, +0.0453] | 0.884 | 1 | 0.125 | 100% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, forest_loss (hidden) | -0.0514 | [-0.1009, +0.0192] | [-0.1116, +0.0403] | 0.543 | 1 | 0.562 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, calibrated, water_change (hidden) | -0.0385 | [-0.0953, +0.0613] | [-0.0635, +0.2829] | 0.707 | 1 | 0.75 | 67% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, urban_gain (whole) | +0.0434 | [+0.0263, +0.0587] | [+0.0251, +0.0600] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, forest_loss (whole) | +0.0043 | [-0.0118, +0.0166] | [-0.0117, +0.0170] | 0.48 | 1 | 0.375 | 60% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c01_p2_saropt, water_change (whole) | +0.0417 | [+0.0171, +0.0751] | [-0.0050, +0.0577] | 0.163 | 1 | 0.5 | 50% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, urban_gain (whole) | +0.0274 | [+0.0106, +0.0417] | [+0.0038, +0.0461] | 0.023 | 0.506 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, forest_loss (whole) | +0.0013 | [-0.0188, +0.0182] | [-0.0173, +0.0186] | 0.9 | 1 | 0.938 | 40% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c01_p2_saropt, water_change (whole) | +0.0380 | [-0.0125, +0.1040] | [-0.0305, +0.0466] | 0.145 | 1 | 0.75 | 67% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, urban_gain (whole) | +0.0401 | [+0.0199, +0.0614] | [+0.0081, +0.0672] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, forest_loss (whole) | -0.0065 | [-0.0178, +0.0114] | [-0.0187, +0.0180] | 0.691 | 1 | 0.688 | 60% | - | **noise** |
| calibrated vs argmax, nofill, trained:c01_p2_saropt, water_change (whole) | +0.0466 | [+0.0161, +0.1060] | [+0.0155, +0.1412] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| calibrated vs argmax, true, trained:c01_p2_saropt, urban_gain (whole) | +0.1326 | [+0.0951, +0.1587] | [+0.0919, +0.1587] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, trained:c01_p2_saropt, forest_loss (whole) | +0.0027 | [-0.0300, +0.0378] | [-0.0283, +0.0435] | 0.945 | 1 | 0.625 | 40% | - | **noise** |
| calibrated vs argmax, true, trained:c01_p2_saropt, water_change (whole) | +0.1110 | [+0.0731, +0.1428] | [+0.0815, +0.1186] | 0.02 | 0.46 | 0.25 | 75% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

