### change_benchmark_c08_p2_ftgauss_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c08_p2_ftgauss, argmax, urban_gain (hidden) | -0.0522 | [-0.0987, -0.0115] | [-0.0780, -0.0080] | 0.001 | 0.03 | 0.125 | 0% | - | **real** |
| nofill vs gaussian, trained:c08_p2_ftgauss, argmax, forest_loss (hidden) | -0.0584 | [-0.0873, -0.0192] | [-0.0933, +0.0043] | 0.119 | 1 | 0.0625 | 0% | - | **suggestive** |
| nofill vs gaussian, trained:c08_p2_ftgauss, argmax, water_change (hidden) | -0.0168 | [-0.0653, +0.0766] | [-0.0582, +0.2453] | 0.747 | 1 | 1 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, argmax, urban_gain (hidden) | +0.0440 | [+0.0050, +0.0818] | [+0.0050, +0.0668] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, argmax, forest_loss (hidden) | +0.0181 | [+0.0063, +0.0306] | [-0.0006, +0.0272] | 0.099 | 1 | 0.312 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, argmax, water_change (hidden) | +0.0401 | [-0.0068, +0.1286] | [-0.0020, +0.1715] | 0.384 | 1 | 0.5 | 67% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, argmax, urban_gain (hidden) | -0.0962 | [-0.1782, -0.0170] | [-0.1413, -0.0136] | 0.001 | 0.03 | 0.125 | 0% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, argmax, forest_loss (hidden) | -0.0765 | [-0.1089, -0.0320] | [-0.1081, -0.0117] | 0.003 | 0.06 | 0.0625 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, argmax, water_change (hidden) | -0.0569 | [-0.0973, +0.0018] | [-0.0634, +0.0738] | 0.392 | 1 | 1 | 33% | - | **noise** |
| nofill vs gaussian, trained:c08_p2_ftgauss, calibrated, urban_gain (hidden) | -0.0667 | [-0.1212, -0.0111] | [-0.0880, -0.0155] | 0.001 | 0.03 | 0.125 | 0% | - | **real** |
| nofill vs gaussian, trained:c08_p2_ftgauss, calibrated, forest_loss (hidden) | -0.0445 | [-0.0714, -0.0027] | [-0.0769, +0.0243] | 0.305 | 1 | 0.375 | 40% | - | **suggestive** |
| nofill vs gaussian, trained:c08_p2_ftgauss, calibrated, water_change (hidden) | -0.0137 | [-0.0661, +0.0964] | [-0.0686, +0.2589] | 0.753 | 1 | 1 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, calibrated, urban_gain (hidden) | +0.0353 | [-0.0051, +0.0676] | [-0.0051, +0.0622] | 0.11 | 1 | 0.375 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, calibrated, forest_loss (hidden) | +0.0235 | [+0.0034, +0.0385] | [-0.0084, +0.0339] | 0.406 | 1 | 0.688 | 40% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, calibrated, water_change (hidden) | +0.0440 | [-0.0117, +0.1459] | [-0.0098, +0.1792] | 0.464 | 1 | 0.75 | 67% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, calibrated, urban_gain (hidden) | -0.1020 | [-0.1867, -0.0075] | [-0.1469, -0.0124] | 0.001 | 0.03 | 0.125 | 0% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, calibrated, forest_loss (hidden) | -0.0679 | [-0.1047, -0.0191] | [-0.1016, +0.0008] | 0.069 | 1 | 0.125 | 20% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, calibrated, water_change (hidden) | -0.0578 | [-0.1088, +0.0095] | [-0.0651, +0.0797] | 0.489 | 1 | 1 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, urban_gain (whole) | +0.0830 | [+0.0459, +0.1034] | [+0.0235, +0.1015] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, forest_loss (whole) | +0.0102 | [-0.0087, +0.0219] | [-0.0036, +0.0182] | 0.108 | 1 | 0.125 | 80% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, water_change (whole) | +0.0870 | [+0.0487, +0.1263] | [+0.0329, +0.1387] | 0.02 | 0.38 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c08_p2_ftgauss, urban_gain (whole) | +0.0781 | [+0.0423, +0.0971] | [+0.0230, +0.0974] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, trained:c08_p2_ftgauss, forest_loss (whole) | +0.0081 | [-0.0104, +0.0204] | [-0.0025, +0.0155] | 0.166 | 1 | 0.125 | 80% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c08_p2_ftgauss, water_change (whole) | +0.0984 | [+0.0528, +0.1318] | [+0.0091, +0.1277] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| calibrated vs argmax, nofill, trained:c08_p2_ftgauss, urban_gain (whole) | +0.0148 | [+0.0031, +0.0360] | [+0.0008, +0.0565] | 0.02 | 0.38 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c08_p2_ftgauss, forest_loss (whole) | -0.0006 | [-0.0105, +0.0112] | [-0.0089, +0.0178] | 0.895 | 1 | 0.312 | 80% | - | **noise** |
| calibrated vs argmax, nofill, trained:c08_p2_ftgauss, water_change (whole) | +0.0770 | [+0.0351, +0.1110] | [-0.0061, +0.1305] | 0.145 | 1 | 0.5 | 67% | - | **suggestive** |
| calibrated vs argmax, true, trained:c08_p2_ftgauss, urban_gain (whole) | +0.1624 | [+0.1027, +0.1931] | [+0.0550, +0.1931] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, trained:c08_p2_ftgauss, forest_loss (whole) | +0.0189 | [-0.0117, +0.0449] | [-0.0045, +0.0504] | 0.13 | 1 | 0.125 | 80% | - | **noise** |
| calibrated vs argmax, true, trained:c08_p2_ftgauss, water_change (whole) | +0.1279 | [+0.0845, +0.1605] | [+0.0830, +0.1750] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

