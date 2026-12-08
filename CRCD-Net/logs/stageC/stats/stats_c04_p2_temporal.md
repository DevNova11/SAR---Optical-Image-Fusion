### change_benchmark_c04_p2_temporal_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c04_p2_temporal, argmax, urban_gain (hidden) | +0.0434 | [+0.0061, +0.0962] | [+0.0003, +0.1081] | 0.044 | 0.84 | 0.438 | 60% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, argmax, forest_loss (hidden) | -0.0439 | [-0.0678, -0.0073] | [-0.0704, +0.0034] | 0.12 | 1 | 0.312 | 17% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, argmax, water_change (hidden) | +0.0503 | [-0.0083, +0.0790] | [-0.0289, +0.1222] | 0.239 | 1 | 0.25 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, argmax, urban_gain (hidden) | +0.0129 | [+0.0022, +0.0285] | [+0.0001, +0.0342] | 0.049 | 0.882 | 0.125 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, argmax, forest_loss (hidden) | +0.0166 | [+0.0043, +0.0327] | [+0.0061, +0.0347] | 0.005 | 0.14 | 0.125 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, argmax, water_change (hidden) | -0.0076 | [-0.0202, +0.0040] | [-0.0119, +0.0375] | 0.485 | 1 | 0.875 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, argmax, urban_gain (hidden) | +0.0305 | [-0.0048, +0.0780] | [-0.0307, +0.0883] | 0.417 | 1 | 0.688 | 60% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, argmax, forest_loss (hidden) | -0.0604 | [-0.0833, -0.0264] | [-0.0955, -0.0063] | 0.007 | 0.182 | 0.0625 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, argmax, water_change (hidden) | +0.0580 | [+0.0086, +0.0867] | [-0.0171, +0.0848] | 0.206 | 1 | 0.25 | 60% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, calibrated, urban_gain (hidden) | +0.0418 | [+0.0058, +0.0857] | [+0.0010, +0.0793] | 0.017 | 0.357 | 0.438 | 60% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, calibrated, forest_loss (hidden) | -0.0639 | [-0.0944, -0.0192] | [-0.1016, +0.0010] | 0.053 | 0.901 | 0.125 | 17% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, calibrated, water_change (hidden) | +0.0302 | [-0.0111, +0.0503] | [-0.0267, +0.1619] | 0.182 | 1 | 0.5 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, calibrated, urban_gain (hidden) | +0.0132 | [+0.0025, +0.0255] | [+0.0017, +0.0202] | 0.01 | 0.25 | 0.125 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, calibrated, forest_loss (hidden) | +0.0108 | [+0.0014, +0.0219] | [+0.0045, +0.0189] | 0.005 | 0.14 | 0.125 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, calibrated, water_change (hidden) | -0.0068 | [-0.0225, +0.0066] | [-0.0094, +0.0358] | 0.503 | 1 | 0.875 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, calibrated, urban_gain (hidden) | +0.0287 | [-0.0024, +0.0656] | [-0.0093, +0.0617] | 0.278 | 1 | 0.5 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, calibrated, forest_loss (hidden) | -0.0747 | [-0.1040, -0.0305] | [-0.1129, -0.0088] | 0.013 | 0.299 | 0.125 | 17% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, calibrated, water_change (hidden) | +0.0370 | [+0.0065, +0.0549] | [-0.0191, +0.1260] | 0.182 | 1 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, urban_gain (whole) | +0.0086 | [-0.0042, +0.0206] | [-0.0021, +0.0264] | 0.103 | 1 | 0.562 | 67% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, forest_loss (whole) | +0.0187 | [+0.0032, +0.0376] | [+0.0003, +0.0370] | 0.042 | 0.84 | 0.188 | 67% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, water_change (whole) | -0.0005 | [-0.0059, +0.0144] | [-0.0043, +0.0453] | 0.996 | 1 | 0.25 | 60% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c04_p2_temporal, urban_gain (whole) | +0.0089 | [-0.0020, +0.0199] | [-0.0006, +0.0264] | 0.074 | 1 | 0.375 | 67% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c04_p2_temporal, forest_loss (whole) | +0.0199 | [+0.0044, +0.0390] | [+0.0023, +0.0391] | 0.011 | 0.264 | 0.188 | 67% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c04_p2_temporal, water_change (whole) | +0.0024 | [-0.0029, +0.0192] | [-0.0018, +0.0431] | 0.436 | 1 | 0.25 | 60% | - | **noise** |
| calibrated vs argmax, nofill, trained:c04_p2_temporal, urban_gain (whole) | +0.0128 | [+0.0039, +0.0384] | [+0.0025, +0.0463] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, nofill, trained:c04_p2_temporal, forest_loss (whole) | +0.0030 | [-0.0115, +0.0253] | [-0.0128, +0.0325] | 0.56 | 1 | 0.188 | 67% | - | **noise** |
| calibrated vs argmax, nofill, trained:c04_p2_temporal, water_change (whole) | -0.0319 | [-0.0480, -0.0010] | [-0.0435, +0.0752] | 0.47 | 1 | 0.75 | 40% | - | **suggestive** |
| calibrated vs argmax, true, trained:c04_p2_temporal, urban_gain (whole) | +0.0170 | [+0.0021, +0.0669] | [+0.0022, +0.0962] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, true, trained:c04_p2_temporal, forest_loss (whole) | +0.0312 | [+0.0112, +0.0518] | [+0.0021, +0.0517] | 0.013 | 0.299 | 0.0625 | 83% | - | **suggestive** |
| calibrated vs argmax, true, trained:c04_p2_temporal, water_change (whole) | +0.0088 | [-0.0100, +0.0397] | [-0.0060, +0.1066] | 0.371 | 1 | 0.5 | 40% | - | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

