### change_benchmark_shipped_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, argmax, urban_gain (hidden) | +0.0070 | [+0.0002, +0.0138] | [-0.0020, +0.0137] | 0.134 | 1 | 0.875 | 50% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, argmax, forest_loss (hidden) | +0.0152 | [+0.0066, +0.0228] | [+0.0014, +0.0241] | 0.001 | 0.045 | 0.0625 | 83% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, argmax, water_change (hidden) | +0.0191 | [+0.0007, +0.0452] | [+0.0021, +0.0296] | 0.029 | 1 | 0.25 | 75% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, calibrated, urban_gain (hidden) | +0.0139 | [+0.0016, +0.0296] | [+0.0049, +0.0298] | 0.001 | 0.045 | 0.0625 | 83% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, calibrated, forest_loss (hidden) | +0.0264 | [+0.0099, +0.0458] | [+0.0016, +0.0439] | 0.038 | 1 | 0.188 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, calibrated, water_change (hidden) | +0.0060 | [-0.0000, +0.0101] | [-0.0398, +0.0066] | 0.172 | 1 | 1 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, rule, urban_gain (whole) | +0.0079 | [-0.0008, +0.0296] | [-0.0029, +0.0537] | 0.116 | 1 | 0.188 | 67% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, rule, forest_loss (whole) | +0.0314 | [+0.0012, +0.0775] | [+0.0018, +0.0528] | 0.021 | 0.819 | 0.188 | 67% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, rule, water_change (whole) | -0.0181 | [-0.0392, +0.0040] | [-0.0285, +0.0897] | 0.206 | 1 | 1 | 25% | - | **noise** |
| calibrated vs argmax, gaussian, rule, urban_gain (whole) | +0.0081 | [-0.0003, +0.0264] | [-0.0028, +0.0483] | 0.129 | 1 | 0.0625 | 83% | - | **noise** |
| calibrated vs argmax, gaussian, rule, forest_loss (whole) | +0.0227 | [-0.0031, +0.0611] | [-0.0044, +0.0382] | 0.171 | 1 | 0.438 | 50% | - | **noise** |
| calibrated vs argmax, gaussian, rule, water_change (whole) | -0.0086 | [-0.0233, +0.0097] | [-0.0170, +0.1045] | 0.71 | 1 | 0.75 | 50% | - | **noise** |
| calibrated vs argmax, true, rule, urban_gain (whole) | +0.0071 | [+0.0003, +0.0200] | [-0.0005, +0.0406] | 0.094 | 1 | 0.312 | 50% | - | **suggestive** |
| calibrated vs argmax, true, rule, forest_loss (whole) | +0.0346 | [+0.0004, +0.0900] | [-0.0022, +0.0631] | 0.072 | 1 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, true, rule, water_change (whole) | +0.0061 | [-0.0078, +0.0511] | [-0.0006, +0.0311] | 0.137 | 1 | 0.75 | 50% | - | **noise** |
| nofill vs gaussian, trained:classifier_dw, argmax, urban_gain (hidden) | +0.0382 | [+0.0121, +0.0735] | [+0.0101, +0.0841] | 0.005 | 0.2 | 0.125 | 80% | - | **suggestive** |
| nofill vs gaussian, trained:classifier_dw, argmax, forest_loss (hidden) | +0.0017 | [-0.0508, +0.0677] | [-0.0559, +0.0747] | 0.99 | 1 | 0.625 | 80% | - | **noise** |
| nofill vs gaussian, trained:classifier_dw, argmax, water_change (hidden) | -0.0199 | [-0.0828, +0.0017] | [-0.0921, +0.2384] | 0.256 | 1 | 1 | 25% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, argmax, urban_gain (hidden) | +0.0057 | [-0.0013, +0.0215] | [-0.0017, +0.0394] | 0.162 | 1 | 0.5 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, argmax, forest_loss (hidden) | +0.0295 | [-0.0047, +0.0604] | [-0.0109, +0.0600] | 0.517 | 1 | 0.375 | 80% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, argmax, water_change (hidden) | -0.0041 | [-0.0152, +0.0121] | [-0.0162, +0.0596] | 0.659 | 1 | 0.875 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, argmax, urban_gain (hidden) | +0.0325 | [+0.0111, +0.0596] | [+0.0023, +0.0581] | 0.035 | 1 | 0.0625 | 100% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, argmax, forest_loss (hidden) | -0.0278 | [-0.0713, +0.0347] | [-0.0915, +0.0448] | 0.785 | 1 | 0.812 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, argmax, water_change (hidden) | -0.0158 | [-0.0827, +0.0108] | [-0.0903, +0.1788] | 0.626 | 1 | 0.75 | 50% | - | **noise** |
| nofill vs gaussian, trained:classifier_dw, calibrated, urban_gain (hidden) | +0.0324 | [+0.0049, +0.0694] | [+0.0051, +0.0841] | 0.032 | 1 | 0.25 | 60% | - | **suggestive** |
| nofill vs gaussian, trained:classifier_dw, calibrated, forest_loss (hidden) | -0.0093 | [-0.0441, +0.0613] | [-0.0549, +0.0870] | 0.661 | 1 | 0.875 | 40% | - | **noise** |
| nofill vs gaussian, trained:classifier_dw, calibrated, water_change (hidden) | -0.0399 | [-0.1070, +0.0019] | [-0.0638, +0.2844] | 0.179 | 1 | 0.875 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, calibrated, urban_gain (hidden) | +0.0062 | [+0.0002, +0.0202] | [-0.0003, +0.0361] | 0.063 | 1 | 0.312 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, calibrated, forest_loss (hidden) | +0.0271 | [-0.0051, +0.0476] | [-0.0185, +0.0484] | 0.605 | 1 | 0.938 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, calibrated, water_change (hidden) | -0.0267 | [-0.0605, +0.0294] | [-0.0373, +0.1064] | 0.678 | 1 | 0.875 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, calibrated, urban_gain (hidden) | +0.0262 | [+0.0033, +0.0548] | [+0.0002, +0.0589] | 0.049 | 1 | 0.125 | 80% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, calibrated, forest_loss (hidden) | -0.0363 | [-0.0821, +0.0365] | [-0.0953, +0.0615] | 0.507 | 1 | 1 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, calibrated, water_change (hidden) | -0.0132 | [-0.0757, +0.0123] | [-0.0842, +0.1780] | 0.626 | 1 | 0.75 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, urban_gain (whole) | +0.0138 | [+0.0037, +0.0381] | [+0.0044, +0.0509] | 0.001 | 0.045 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, forest_loss (whole) | -0.0283 | [-0.0598, +0.0072] | [-0.0538, +0.0181] | 0.212 | 1 | 0.688 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, water_change (whole) | -0.0095 | [-0.0176, +0.0028] | [-0.0136, +0.0560] | 0.563 | 1 | 0.625 | 40% | - | **noise** |
| calibrated vs argmax, gaussian, trained:classifier_dw, urban_gain (whole) | +0.0160 | [+0.0041, +0.0432] | [+0.0048, +0.0595] | 0.001 | 0.045 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, gaussian, trained:classifier_dw, forest_loss (whole) | -0.0352 | [-0.0704, +0.0070] | [-0.0558, +0.0166] | 0.209 | 1 | 0.625 | 33% | - | **noise** |
| calibrated vs argmax, gaussian, trained:classifier_dw, water_change (whole) | +0.0989 | [+0.0245, +0.1249] | [+0.0429, +0.1660] | 0.029 | 1 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:classifier_dw, urban_gain (whole) | +0.0154 | [+0.0008, +0.0473] | [+0.0010, +0.0624] | 0.001 | 0.045 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, nofill, trained:classifier_dw, forest_loss (whole) | -0.0403 | [-0.0638, -0.0123] | [-0.0567, -0.0044] | 0.027 | 1 | 0.312 | 17% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:classifier_dw, water_change (whole) | -0.0043 | [-0.0118, -0.0004] | [-0.0065, +0.0925] | 0.293 | 1 | 0.5 | 40% | - | **suggestive** |
| calibrated vs argmax, true, trained:classifier_dw, urban_gain (whole) | +0.0041 | [-0.0185, +0.0951] | [-0.0170, +0.1150] | 0.757 | 1 | 0.25 | 50% | - | **noise** |
| calibrated vs argmax, true, trained:classifier_dw, forest_loss (whole) | -0.0225 | [-0.0644, +0.0279] | [-0.0529, +0.0450] | 0.389 | 1 | 0.875 | 33% | - | **noise** |
| calibrated vs argmax, true, trained:classifier_dw, water_change (whole) | -0.0106 | [-0.0364, +0.0535] | [-0.0450, +0.1274] | 0.883 | 1 | 0.375 | 60% | - | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

