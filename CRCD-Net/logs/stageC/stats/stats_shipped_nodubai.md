### change_benchmark_shipped_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, argmax, urban_gain (hidden) | +0.0091 | [+0.0007, +0.0164] | [-0.0048, +0.0155] | 0.119 | 1 | 0.875 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, argmax, forest_loss (hidden) | +0.0153 | [+0.0063, +0.0235] | [+0.0014, +0.0232] | 0.001 | 0.045 | 0.0625 | 100% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, argmax, water_change (hidden) | +0.0143 | [+0.0000, +0.0374] | [+0.0000, +0.0228] | 0.145 | 1 | 0.5 | 67% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, calibrated, urban_gain (hidden) | +0.0278 | [-0.0027, +0.0423] | [+0.0082, +0.0315] | 0.001 | 0.045 | 0.125 | 80% | - | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, calibrated, forest_loss (hidden) | +0.0268 | [+0.0101, +0.0468] | [+0.0038, +0.0460] | 0.03 | 0.96 | 0.188 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, rule, calibrated, water_change (hidden) | +0.0029 | [+0.0000, +0.0084] | [-0.0567, +0.0034] | 0.66 | 1 | 1 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, rule, urban_gain (whole) | +0.0280 | [+0.0069, +0.0497] | [+0.0091, +0.0703] | 0.006 | 0.228 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, rule, forest_loss (whole) | +0.0322 | [+0.0018, +0.0794] | [+0.0029, +0.0584] | 0.007 | 0.259 | 0.188 | 80% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, rule, water_change (whole) | -0.0156 | [-0.0308, +0.0354] | [-0.0300, +0.0977] | 0.707 | 1 | 1 | 33% | - | **noise** |
| calibrated vs argmax, gaussian, rule, urban_gain (whole) | +0.0201 | [+0.0034, +0.0436] | [+0.0030, +0.0660] | 0.001 | 0.045 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, rule, forest_loss (whole) | +0.0232 | [-0.0032, +0.0633] | [-0.0039, +0.0418] | 0.146 | 1 | 0.438 | 60% | - | **noise** |
| calibrated vs argmax, gaussian, rule, water_change (whole) | +0.0122 | [-0.0002, +0.0555] | [+0.0000, +0.1152] | 0.145 | 1 | 0.5 | 67% | - | **noise** |
| calibrated vs argmax, true, rule, urban_gain (whole) | +0.0124 | [-0.0005, +0.0342] | [-0.0017, +0.0534] | 0.137 | 1 | 0.5 | 40% | - | **noise** |
| calibrated vs argmax, true, rule, forest_loss (whole) | +0.0357 | [+0.0010, +0.0933] | [-0.0001, +0.0660] | 0.06 | 1 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, true, rule, water_change (whole) | +0.0230 | [+0.0016, +0.0492] | [-0.0064, +0.0326] | 0.148 | 1 | 0.75 | 67% | - | **suggestive** |
| nofill vs gaussian, trained:classifier_dw, argmax, urban_gain (hidden) | +0.0466 | [+0.0085, +0.0927] | [+0.0082, +0.1004] | 0.001 | 0.045 | 0.125 | 100% | - | **real** |
| nofill vs gaussian, trained:classifier_dw, argmax, forest_loss (hidden) | +0.0017 | [-0.0498, +0.0690] | [-0.0631, +0.0785] | 0.991 | 1 | 0.625 | 80% | - | **noise** |
| nofill vs gaussian, trained:classifier_dw, argmax, water_change (hidden) | -0.0698 | [-0.1616, +0.0211] | [-0.0990, +0.3310] | 0.516 | 1 | 1 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, argmax, urban_gain (hidden) | +0.0191 | [-0.0034, +0.0405] | [-0.0030, +0.0596] | 0.144 | 1 | 0.5 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, argmax, forest_loss (hidden) | +0.0295 | [-0.0051, +0.0616] | [-0.0117, +0.0600] | 0.521 | 1 | 0.375 | 80% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, argmax, water_change (hidden) | +0.0127 | [-0.0219, +0.0533] | [-0.0196, +0.0689] | 0.522 | 1 | 0.75 | 67% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, argmax, urban_gain (hidden) | +0.0275 | [-0.0077, +0.0637] | [-0.0268, +0.0615] | 0.117 | 1 | 0.125 | 100% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, argmax, forest_loss (hidden) | -0.0278 | [-0.0717, +0.0344] | [-0.0831, +0.0423] | 0.795 | 1 | 0.812 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, argmax, water_change (hidden) | -0.0825 | [-0.1846, +0.0077] | [-0.0930, +0.2621] | 0.516 | 1 | 1 | 33% | - | **noise** |
| nofill vs gaussian, trained:classifier_dw, calibrated, urban_gain (hidden) | +0.0417 | [+0.0046, +0.0903] | [+0.0100, +0.1193] | 0.024 | 0.816 | 0.25 | 75% | - | **suggestive** |
| nofill vs gaussian, trained:classifier_dw, calibrated, forest_loss (hidden) | -0.0093 | [-0.0434, +0.0603] | [-0.0526, +0.0870] | 0.587 | 1 | 0.875 | 40% | - | **noise** |
| nofill vs gaussian, trained:classifier_dw, calibrated, water_change (hidden) | -0.0308 | [-0.1026, +0.0587] | [-0.0805, +0.3667] | 0.664 | 1 | 0.75 | 67% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, calibrated, urban_gain (hidden) | +0.0187 | [-0.0013, +0.0399] | [-0.0035, +0.0494] | 0.125 | 1 | 0.375 | 75% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, calibrated, forest_loss (hidden) | +0.0271 | [-0.0035, +0.0487] | [-0.0181, +0.0484] | 0.593 | 1 | 0.938 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:classifier_dw, calibrated, water_change (hidden) | +0.0465 | [+0.0007, +0.1317] | [-0.0112, +0.1105] | 0.126 | 1 | 0.75 | 67% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, calibrated, urban_gain (hidden) | +0.0230 | [-0.0066, +0.0604] | [-0.0101, +0.0766] | 0.11 | 1 | 0.125 | 100% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, calibrated, forest_loss (hidden) | -0.0363 | [-0.0814, +0.0356] | [-0.0921, +0.0650] | 0.513 | 1 | 1 | 20% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, calibrated, water_change (hidden) | -0.0773 | [-0.1723, +0.0004] | [-0.0859, +0.2562] | 0.516 | 1 | 1 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, urban_gain (whole) | +0.0448 | [+0.0283, +0.0596] | [+0.0264, +0.0543] | 0.001 | 0.045 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, forest_loss (whole) | -0.0283 | [-0.0602, +0.0071] | [-0.0519, +0.0176] | 0.193 | 1 | 0.688 | 40% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:classifier_dw, water_change (whole) | +0.0154 | [-0.0055, +0.0492] | [-0.0188, +0.0582] | 0.483 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, gaussian, trained:classifier_dw, urban_gain (whole) | +0.0499 | [+0.0319, +0.0636] | [+0.0285, +0.0652] | 0.001 | 0.045 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, trained:classifier_dw, forest_loss (whole) | -0.0352 | [-0.0698, +0.0054] | [-0.0553, +0.0161] | 0.193 | 1 | 0.625 | 40% | - | **noise** |
| calibrated vs argmax, gaussian, trained:classifier_dw, water_change (whole) | +0.1158 | [+0.0041, +0.1779] | [-0.0441, +0.2046] | 0.145 | 1 | 0.5 | 67% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:classifier_dw, urban_gain (whole) | +0.0453 | [+0.0211, +0.0655] | [+0.0064, +0.0637] | 0.003 | 0.117 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:classifier_dw, forest_loss (whole) | -0.0403 | [-0.0638, -0.0132] | [-0.0540, -0.0049] | 0.017 | 0.612 | 0.312 | 20% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:classifier_dw, water_change (whole) | -0.0035 | [-0.0118, +0.0336] | [-0.0069, +0.0975] | 0.817 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, true, trained:classifier_dw, urban_gain (whole) | +0.1046 | [+0.0592, +0.1454] | [+0.0483, +0.1259] | 0.024 | 0.816 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, true, trained:classifier_dw, forest_loss (whole) | -0.0226 | [-0.0634, +0.0272] | [-0.0546, +0.0419] | 0.395 | 1 | 0.875 | 40% | - | **noise** |
| calibrated vs argmax, true, trained:classifier_dw, water_change (whole) | +0.0902 | [+0.0514, +0.1340] | [+0.0337, +0.1537] | 0.02 | 0.7 | 0.25 | 75% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

