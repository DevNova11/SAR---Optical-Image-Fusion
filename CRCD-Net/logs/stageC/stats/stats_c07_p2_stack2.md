### change_benchmark_c07_p2_stack2_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c07_p2_stack2, argmax, urban_gain (hidden) | +0.0139 | [-0.0062, +0.0519] | [-0.0068, +0.0670] | 0.357 | 1 | 0.188 | 67% | - | **noise** |
| nofill vs gaussian, trained:c07_p2_stack2, argmax, forest_loss (hidden) | +0.0038 | [-0.0210, +0.0257] | [-0.0161, +0.0240] | 0.526 | 1 | 0.312 | 67% | - | **noise** |
| nofill vs gaussian, trained:c07_p2_stack2, argmax, water_change (hidden) | +0.0098 | [-0.0220, +0.0184] | [-0.0319, +0.0182] | 0.479 | 1 | 0.625 | 75% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, argmax, urban_gain (hidden) | +0.0000 | [-0.0043, +0.0101] | [-0.0044, +0.0178] | 0.872 | 1 | 0.25 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, argmax, forest_loss (hidden) | +0.0186 | [+0.0073, +0.0279] | [+0.0033, +0.0273] | 0.005 | 0.12 | 0.125 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, argmax, water_change (hidden) | -0.0120 | [-0.0323, +0.0008] | [-0.0163, +0.0079] | 0.252 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, argmax, urban_gain (hidden) | +0.0139 | [-0.0027, +0.0433] | [-0.0028, +0.0558] | 0.236 | 1 | 0.625 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, argmax, forest_loss (hidden) | -0.0148 | [-0.0386, +0.0130] | [-0.0323, +0.0067] | 0.459 | 1 | 0.438 | 17% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, argmax, water_change (hidden) | +0.0218 | [-0.0068, +0.0377] | [-0.0351, +0.0320] | 0.437 | 1 | 0.5 | 75% | - | **noise** |
| nofill vs gaussian, trained:c07_p2_stack2, calibrated, urban_gain (hidden) | +0.0303 | [+0.0007, +0.0746] | [+0.0080, +0.1045] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| nofill vs gaussian, trained:c07_p2_stack2, calibrated, forest_loss (hidden) | -0.0208 | [-0.0518, +0.0201] | [-0.0500, +0.0308] | 0.606 | 1 | 0.562 | 50% | - | **noise** |
| nofill vs gaussian, trained:c07_p2_stack2, calibrated, water_change (hidden) | +0.0068 | [-0.0061, +0.0292] | [+0.0028, +0.0473] | 0.001 | 0.03 | 0.125 | 100% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, calibrated, urban_gain (hidden) | +0.0030 | [-0.0022, +0.0169] | [-0.0023, +0.0295] | 0.387 | 1 | 0.25 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, calibrated, forest_loss (hidden) | +0.0253 | [+0.0038, +0.0448] | [+0.0043, +0.0359] | 0.015 | 0.345 | 0.125 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c07_p2_stack2, calibrated, water_change (hidden) | -0.0087 | [-0.0309, -0.0005] | [-0.0341, +0.0138] | 0.149 | 1 | 0.625 | 20% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, calibrated, urban_gain (hidden) | +0.0273 | [+0.0005, +0.0633] | [-0.0066, +0.0872] | 0.098 | 1 | 0.688 | 50% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, calibrated, forest_loss (hidden) | -0.0461 | [-0.0875, +0.0036] | [-0.0792, +0.0000] | 0.053 | 1 | 0.0625 | 0% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, calibrated, water_change (hidden) | +0.0155 | [+0.0001, +0.0546] | [-0.0020, +0.0792] | 0.0721 | 1 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, urban_gain (whole) | +0.0259 | [+0.0106, +0.0447] | [+0.0166, +0.0480] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, forest_loss (whole) | +0.0480 | [+0.0067, +0.0748] | [+0.0025, +0.0696] | 0.027 | 0.594 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c07_p2_stack2, water_change (whole) | -0.0557 | [-0.1332, -0.0226] | [-0.2271, +0.0075] | 0.099 | 1 | 0.75 | 40% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c07_p2_stack2, urban_gain (whole) | +0.0249 | [+0.0114, +0.0453] | [+0.0142, +0.0511] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| calibrated vs argmax, gaussian, trained:c07_p2_stack2, forest_loss (whole) | +0.0440 | [+0.0064, +0.0687] | [+0.0019, +0.0651] | 0.034 | 0.714 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c07_p2_stack2, water_change (whole) | -0.0550 | [-0.1211, -0.0216] | [-0.2001, +0.0086] | 0.075 | 1 | 0.625 | 40% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c07_p2_stack2, urban_gain (whole) | +0.0280 | [+0.0108, +0.0495] | [+0.0156, +0.0648] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| calibrated vs argmax, nofill, trained:c07_p2_stack2, forest_loss (whole) | +0.0229 | [-0.0082, +0.0479] | [-0.0019, +0.0458] | 0.12 | 1 | 0.25 | 50% | - | **noise** |
| calibrated vs argmax, nofill, trained:c07_p2_stack2, water_change (whole) | -0.0494 | [-0.0864, -0.0081] | [-0.1207, +0.0220] | 0.161 | 1 | 0.75 | 40% | - | **suggestive** |
| calibrated vs argmax, true, trained:c07_p2_stack2, urban_gain (whole) | +0.0295 | [+0.0120, +0.0724] | [+0.0089, +0.0862] | 0.001 | 0.03 | 0.0625 | 83% | - | **real** |
| calibrated vs argmax, true, trained:c07_p2_stack2, forest_loss (whole) | +0.0501 | [+0.0065, +0.0772] | [+0.0033, +0.0692] | 0.037 | 0.74 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, true, trained:c07_p2_stack2, water_change (whole) | -0.0559 | [-0.0831, +0.0140] | [-0.1194, +0.0369] | 0.182 | 1 | 0.625 | 40% | - | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

