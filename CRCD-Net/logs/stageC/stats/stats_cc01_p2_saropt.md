### change_benchmark_cc01_p2_saropt_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0532 | [+0.0095, +0.1107] | [+0.0099, +0.0893] | 0.001 | 0.03 | 0.0625 | 100% | - | **real** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0085 | [-0.0373, +0.0601] | [-0.0492, +0.0698] | 0.909 | 1 | 0.562 | 17% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0052 | [-0.0146, +0.0213] | [-0.0340, +0.0526] | 0.641 | 1 | 0.625 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0135 | [+0.0009, +0.0337] | [+0.0003, +0.0334] | 0.033 | 0.66 | 0.188 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, forest_loss (hidden) | +0.0237 | [+0.0032, +0.0464] | [-0.0012, +0.0501] | 0.144 | 1 | 0.562 | 50% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, argmax, water_change (hidden) | +0.0098 | [-0.0038, +0.0195] | [+0.0017, +0.0160] | 0.005 | 0.125 | 0.125 | 80% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, urban_gain (hidden) | +0.0397 | [+0.0050, +0.0796] | [+0.0099, +0.0587] | 0.005 | 0.125 | 0.125 | 80% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, forest_loss (hidden) | -0.0153 | [-0.0667, +0.0359] | [-0.0975, +0.0492] | 0.543 | 1 | 0.125 | 17% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, argmax, water_change (hidden) | -0.0046 | [-0.0202, +0.0095] | [-0.0470, +0.0398] | 0.591 | 1 | 0.75 | 40% | - | **noise** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0336 | [+0.0024, +0.0778] | [+0.0020, +0.0761] | 0.005 | 0.125 | 0.125 | 80% | - | **suggestive** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0792 | [+0.0042, +0.1572] | [-0.0210, +0.1691] | 0.617 | 1 | 0.875 | 40% | - | **suggestive** |
| nofill vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0107 | [-0.0144, +0.0471] | [-0.0134, +0.1486] | 0.467 | 1 | 0.5 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0106 | [-0.0014, +0.0309] | [-0.0021, +0.0343] | 0.549 | 1 | 0.625 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0396 | [-0.0022, +0.0667] | [-0.0149, +0.0641] | 0.57 | 1 | 0.75 | 40% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc01_p2_saropt, calibrated, water_change (hidden) | +0.0149 | [-0.0139, +0.0438] | [-0.0035, +0.0567] | 0.255 | 1 | 0.25 | 75% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, urban_gain (hidden) | +0.0230 | [+0.0021, +0.0495] | [+0.0020, +0.0425] | 0.005 | 0.125 | 0.125 | 80% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, forest_loss (hidden) | +0.0395 | [-0.0136, +0.1143] | [-0.0245, +0.1236] | 0.748 | 1 | 1 | 17% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, calibrated, water_change (hidden) | -0.0042 | [-0.0167, +0.0163] | [-0.0339, +0.0895] | 0.603 | 1 | 1 | 25% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, urban_gain (whole) | +0.0423 | [+0.0047, +0.1339] | [-0.0039, +0.1846] | 0.12 | 1 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, forest_loss (whole) | +0.0147 | [-0.0351, +0.0541] | [-0.0163, +0.0227] | 0.326 | 1 | 0.75 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc01_p2_saropt, water_change (whole) | +0.0624 | [+0.0214, +0.1739] | [+0.0101, +0.2049] | 0.005 | 0.125 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, urban_gain (whole) | +0.0513 | [+0.0061, +0.1521] | [-0.0031, +0.1819] | 0.109 | 1 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, forest_loss (whole) | +0.0072 | [-0.0333, +0.0395] | [-0.0115, +0.0149] | 0.442 | 1 | 0.625 | 50% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc01_p2_saropt, water_change (whole) | +0.0866 | [+0.0309, +0.1808] | [+0.0197, +0.1470] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, urban_gain (whole) | +0.0434 | [+0.0020, +0.1437] | [-0.0055, +0.1926] | 0.126 | 1 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, forest_loss (whole) | +0.0398 | [-0.0009, +0.0660] | [+0.0100, +0.0431] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| calibrated vs argmax, nofill, head:cc01_p2_saropt, water_change (whole) | +0.0712 | [+0.0228, +0.1936] | [+0.0090, +0.2656] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| calibrated vs argmax, true, head:cc01_p2_saropt, urban_gain (whole) | +0.0712 | [+0.0048, +0.2120] | [-0.0071, +0.2437] | 0.126 | 1 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, true, head:cc01_p2_saropt, forest_loss (whole) | +0.0224 | [-0.0228, +0.0626] | [-0.0078, +0.0358] | 0.192 | 1 | 0.938 | 50% | - | **noise** |
| calibrated vs argmax, true, head:cc01_p2_saropt, water_change (whole) | +0.1884 | [+0.0656, +0.4504] | [+0.0270, +0.5349] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

