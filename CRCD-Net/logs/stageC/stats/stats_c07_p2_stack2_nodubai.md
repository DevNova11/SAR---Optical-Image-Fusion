### change_benchmark_c07_p2_stack2_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c07_p2_stack2, argmax, urban_gain (hidden) | +0.0459 | [+0.0021, +0.0825] | [+0.0028, +0.0746] | 0.008 | 0.184 | 0.125 | 80% | - | **suggestive** |
| nofill vs gaussian, trained:c07_p2_stack2, argmax, forest_loss (hidden) | +0.0045 | [-0.0195, +0.0269] | [-0.0122, +0.0252] | 0.507 | 1 | 0.312 | 80% | - | **noise** |
| nofill vs gaussian, trained:c07_p2_stack2, argmax, water_change (hidden) | -0.0092 | [-0.0514, +0.0383] | [-0.0357, +0.0388] | 0.793 | 1 | 0.75 | 67% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, argmax, urban_gain (hidden) | +0.0115 | [+0.0018, +0.0200] | [+0.0026, +0.0228] | 0.024 | 0.483 | 0.25 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, argmax, forest_loss (hidden) | +0.0192 | [+0.0082, +0.0293] | [+0.0041, +0.0279] | 0.001 | 0.03 | 0.125 | 80% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, argmax, water_change (hidden) | -0.0024 | [-0.0380, +0.0279] | [-0.0081, +0.0126] | 0.73 | 1 | 0.25 | 0% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, argmax, urban_gain (hidden) | +0.0344 | [-0.0022, +0.0678] | [-0.0060, +0.0627] | 0.174 | 1 | 0.625 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, argmax, forest_loss (hidden) | -0.0147 | [-0.0390, +0.0133] | [-0.0324, +0.0071] | 0.452 | 1 | 0.438 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, argmax, water_change (hidden) | -0.0067 | [-0.0551, +0.0455] | [-0.0354, +0.0395] | 0.893 | 1 | 0.75 | 67% | - | **noise** |
| nofill vs gaussian, trained:c07_p2_stack2, calibrated, urban_gain (hidden) | +0.0654 | [+0.0131, +0.1175] | [+0.0049, +0.1228] | 0.023 | 0.483 | 0.125 | 80% | - | **suggestive** |
| nofill vs gaussian, trained:c07_p2_stack2, calibrated, forest_loss (hidden) | -0.0207 | [-0.0533, +0.0243] | [-0.0519, +0.0405] | 0.628 | 1 | 0.562 | 60% | - | **noise** |
| nofill vs gaussian, trained:c07_p2_stack2, calibrated, water_change (hidden) | +0.0357 | [+0.0010, +0.1048] | [+0.0091, +0.0492] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, calibrated, urban_gain (hidden) | +0.0179 | [-0.0008, +0.0391] | [+0.0013, +0.0395] | 0.038 | 0.646 | 0.25 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, calibrated, forest_loss (hidden) | +0.0268 | [+0.0042, +0.0472] | [+0.0050, +0.0380] | 0.003 | 0.072 | 0.125 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, calibrated, water_change (hidden) | -0.0268 | [-0.0674, +0.0331] | [-0.0357, +0.0201] | 0.534 | 1 | 0.75 | 25% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, calibrated, urban_gain (hidden) | +0.0476 | [+0.0011, +0.0935] | [-0.0225, +0.1064] | 0.373 | 1 | 0.875 | 40% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, calibrated, forest_loss (hidden) | -0.0475 | [-0.0928, +0.0041] | [-0.0767, +0.0023] | 0.057 | 0.912 | 0.0625 | 0% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, calibrated, water_change (hidden) | +0.0625 | [+0.0006, +0.1535] | [-0.0105, +0.0849] | 0.269 | 1 | 0.5 | 67% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, urban_gain (whole) | +0.0376 | [+0.0147, +0.0641] | [+0.0208, +0.0518] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, forest_loss (whole) | +0.0504 | [+0.0068, +0.0758] | [+0.0053, +0.0718] | 0.025 | 0.483 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, water_change (whole) | -0.1654 | [-0.2340, -0.0123] | [-0.2549, +0.0352] | 0.393 | 1 | 1 | 50% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c07_p2_stack2, urban_gain (whole) | +0.0431 | [+0.0223, +0.0644] | [+0.0258, +0.0556] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, trained:c07_p2_stack2, forest_loss (whole) | +0.0462 | [+0.0062, +0.0697] | [+0.0040, +0.0668] | 0.031 | 0.558 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c07_p2_stack2, water_change (whole) | -0.1390 | [-0.2116, -0.0020] | [-0.2312, +0.0257] | 0.325 | 1 | 1 | 50% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c07_p2_stack2, urban_gain (whole) | +0.0447 | [+0.0178, +0.0736] | [+0.0066, +0.0744] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, nofill, trained:c07_p2_stack2, forest_loss (whole) | +0.0246 | [-0.0082, +0.0510] | [-0.0007, +0.0488] | 0.086 | 1 | 0.25 | 60% | - | **noise** |
| calibrated vs argmax, nofill, trained:c07_p2_stack2, water_change (whole) | -0.0665 | [-0.1456, +0.0428] | [-0.1459, +0.0344] | 0.647 | 1 | 1 | 50% | - | **noise** |
| calibrated vs argmax, true, trained:c07_p2_stack2, urban_gain (whole) | +0.0745 | [+0.0414, +0.0964] | [+0.0458, +0.0933] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, trained:c07_p2_stack2, forest_loss (whole) | +0.0528 | [+0.0066, +0.0796] | [+0.0057, +0.0711] | 0.02 | 0.44 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, true, trained:c07_p2_stack2, water_change (whole) | -0.0459 | [-0.1262, +0.0579] | [-0.1420, +0.0412] | 0.677 | 1 | 1 | 50% | - | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

