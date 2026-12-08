### change_benchmark_c04_p2_temporal_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c04_p2_temporal, argmax, urban_gain (hidden) | +0.0369 | [+0.0037, +0.0950] | [-0.0066, +0.1205] | 0.145 | 1 | 0.375 | 75% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, argmax, forest_loss (hidden) | -0.0450 | [-0.0728, -0.0083] | [-0.0680, +0.0029] | 0.094 | 1 | 0.312 | 20% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, argmax, water_change (hidden) | +0.0206 | [-0.0588, +0.1029] | [-0.0367, +0.1436] | 0.673 | 1 | 0.5 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, argmax, urban_gain (hidden) | +0.0258 | [+0.0131, +0.0421] | [+0.0095, +0.0398] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, argmax, forest_loss (hidden) | +0.0161 | [+0.0035, +0.0322] | [+0.0063, +0.0325] | 0.003 | 0.072 | 0.125 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, argmax, water_change (hidden) | +0.0073 | [-0.0321, +0.0445] | [-0.0166, +0.0412] | 0.656 | 1 | 0.75 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, argmax, urban_gain (hidden) | +0.0112 | [-0.0299, +0.0726] | [-0.0464, +0.0990] | 0.707 | 1 | 0.75 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, argmax, forest_loss (hidden) | -0.0611 | [-0.0853, -0.0276] | [-0.0913, -0.0070] | 0.01 | 0.23 | 0.0625 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, argmax, water_change (hidden) | +0.0133 | [-0.0289, +0.0678] | [-0.0201, +0.1023] | 0.602 | 1 | 0.5 | 50% | - | **noise** |
| nofill vs gaussian, trained:c04_p2_temporal, calibrated, urban_gain (hidden) | +0.0309 | [-0.0014, +0.0685] | [+0.0002, +0.0757] | 0.036 | 0.595 | 0.375 | 75% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, calibrated, forest_loss (hidden) | -0.0666 | [-0.0984, -0.0197] | [-0.1040, -0.0036] | 0.035 | 0.595 | 0.125 | 20% | - | **suggestive** |
| nofill vs gaussian, trained:c04_p2_temporal, calibrated, water_change (hidden) | +0.0270 | [-0.0354, +0.1236] | [-0.0318, +0.2060] | 0.536 | 1 | 0.75 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, calibrated, urban_gain (hidden) | +0.0170 | [+0.0016, +0.0332] | [+0.0145, +0.0203] | 0.001 | 0.03 | 0.125 | 100% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, calibrated, forest_loss (hidden) | +0.0101 | [-0.0000, +0.0216] | [+0.0045, +0.0170] | 0.001 | 0.03 | 0.125 | 80% | - | **negligible** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c04_p2_temporal, calibrated, water_change (hidden) | +0.0064 | [-0.0220, +0.0354] | [-0.0111, +0.0409] | 0.632 | 1 | 0.75 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, calibrated, urban_gain (hidden) | +0.0139 | [-0.0223, +0.0513] | [-0.0186, +0.0554] | 0.451 | 1 | 0.5 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, calibrated, forest_loss (hidden) | -0.0767 | [-0.1090, -0.0340] | [-0.1153, -0.0115] | 0.01 | 0.23 | 0.125 | 20% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, calibrated, water_change (hidden) | +0.0207 | [-0.0221, +0.0936] | [-0.0207, +0.1650] | 0.536 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, urban_gain (whole) | +0.0120 | [-0.0043, +0.0288] | [-0.0050, +0.0315] | 0.399 | 1 | 0.625 | 60% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, forest_loss (whole) | +0.0208 | [+0.0041, +0.0405] | [+0.0006, +0.0394] | 0.019 | 0.38 | 0.188 | 80% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c04_p2_temporal, water_change (whole) | +0.0241 | [+0.0055, +0.0521] | [+0.0050, +0.0518] | 0.02 | 0.38 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c04_p2_temporal, urban_gain (whole) | +0.0136 | [-0.0032, +0.0299] | [-0.0052, +0.0324] | 0.257 | 1 | 0.5 | 60% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c04_p2_temporal, forest_loss (whole) | +0.0221 | [+0.0054, +0.0420] | [+0.0028, +0.0414] | 0.002 | 0.05 | 0.188 | 80% | - | **real** |
| calibrated vs argmax, gaussian, trained:c04_p2_temporal, water_change (whole) | +0.0297 | [+0.0080, +0.0555] | [+0.0204, +0.0442] | 0.02 | 0.38 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c04_p2_temporal, urban_gain (whole) | +0.0452 | [+0.0317, +0.0528] | [+0.0267, +0.0475] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, nofill, trained:c04_p2_temporal, forest_loss (whole) | +0.0036 | [-0.0113, +0.0262] | [-0.0142, +0.0354] | 0.567 | 1 | 0.188 | 80% | - | **noise** |
| calibrated vs argmax, nofill, trained:c04_p2_temporal, water_change (whole) | +0.0105 | [-0.0209, +0.0610] | [-0.0367, +0.0779] | 0.673 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, true, trained:c04_p2_temporal, urban_gain (whole) | +0.0842 | [+0.0529, +0.1039] | [+0.0465, +0.1023] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, trained:c04_p2_temporal, forest_loss (whole) | +0.0332 | [+0.0132, +0.0549] | [+0.0025, +0.0544] | 0.01 | 0.23 | 0.0625 | 100% | - | **suggestive** |
| calibrated vs argmax, true, trained:c04_p2_temporal, water_change (whole) | +0.0482 | [+0.0115, +0.0935] | [-0.0066, +0.1176] | 0.144 | 1 | 0.5 | 50% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

