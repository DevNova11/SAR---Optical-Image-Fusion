### change_benchmark_c08_p2_ftgauss_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c08_p2_ftgauss, argmax, urban_gain (hidden) | -0.0106 | [-0.0492, +0.0037] | [-0.0707, +0.0126] | 0.693 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs gaussian, trained:c08_p2_ftgauss, argmax, forest_loss (hidden) | -0.0577 | [-0.0867, -0.0190] | [-0.0892, +0.0045] | 0.115 | 1 | 0.0625 | 0% | - | **suggestive** |
| nofill vs gaussian, trained:c08_p2_ftgauss, argmax, water_change (hidden) | -0.0318 | [-0.0572, +0.0047] | [-0.0536, +0.1686] | 0.259 | 1 | 1 | 25% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, argmax, urban_gain (hidden) | +0.0197 | [+0.0013, +0.0538] | [+0.0008, +0.0621] | 0.005 | 0.135 | 0.125 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, argmax, forest_loss (hidden) | +0.0181 | [+0.0064, +0.0293] | [-0.0017, +0.0269] | 0.086 | 1 | 0.312 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, argmax, water_change (hidden) | +0.0039 | [-0.0084, +0.0413] | [-0.0018, +0.1399] | 0.583 | 1 | 0.5 | 50% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, argmax, urban_gain (hidden) | -0.0304 | [-0.0994, +0.0005] | [-0.1292, +0.0023] | 0.219 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, argmax, forest_loss (hidden) | -0.0758 | [-0.1082, -0.0319] | [-0.1081, -0.0121] | 0.004 | 0.112 | 0.0625 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, argmax, water_change (hidden) | -0.0358 | [-0.0753, -0.0077] | [-0.0626, +0.0287] | 0.101 | 1 | 0.875 | 25% | - | **suggestive** |
| nofill vs gaussian, trained:c08_p2_ftgauss, calibrated, urban_gain (hidden) | -0.0081 | [-0.0592, +0.0062] | [-0.0825, +0.0173] | 0.856 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs gaussian, trained:c08_p2_ftgauss, calibrated, forest_loss (hidden) | -0.0432 | [-0.0703, -0.0014] | [-0.0722, +0.0266] | 0.316 | 1 | 0.375 | 33% | - | **suggestive** |
| nofill vs gaussian, trained:c08_p2_ftgauss, calibrated, water_change (hidden) | -0.0270 | [-0.0582, +0.0140] | [-0.0617, +0.2059] | 0.266 | 1 | 1 | 25% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, calibrated, urban_gain (hidden) | +0.0118 | [-0.0015, +0.0390] | [-0.0009, +0.0558] | 0.126 | 1 | 0.375 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, calibrated, forest_loss (hidden) | +0.0232 | [+0.0030, +0.0377] | [-0.0089, +0.0339] | 0.403 | 1 | 0.688 | 33% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c08_p2_ftgauss, calibrated, water_change (hidden) | +0.0166 | [+0.0024, +0.0510] | [-0.0072, +0.1597] | 0.144 | 1 | 0.375 | 75% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, calibrated, urban_gain (hidden) | -0.0199 | [-0.0944, +0.0046] | [-0.1375, +0.0083] | 0.442 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, calibrated, forest_loss (hidden) | -0.0665 | [-0.1001, -0.0176] | [-0.1010, +0.0014] | 0.084 | 1 | 0.125 | 17% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, calibrated, water_change (hidden) | -0.0436 | [-0.0808, -0.0069] | [-0.0648, +0.0462] | 0.129 | 1 | 0.875 | 25% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, urban_gain (whole) | +0.0131 | [+0.0008, +0.0610] | [-0.0003, +0.0974] | 0.066 | 1 | 0.0938 | 83% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, forest_loss (whole) | +0.0080 | [-0.0099, +0.0190] | [-0.0065, +0.0169] | 0.271 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c08_p2_ftgauss, water_change (whole) | +0.0254 | [+0.0142, +0.0538] | [+0.0185, +0.1321] | 0.005 | 0.135 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c08_p2_ftgauss, urban_gain (whole) | +0.0132 | [+0.0011, +0.0560] | [+0.0003, +0.0928] | 0.03 | 0.668 | 0.0938 | 83% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c08_p2_ftgauss, forest_loss (whole) | +0.0059 | [-0.0106, +0.0177] | [-0.0057, +0.0136] | 0.265 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c08_p2_ftgauss, water_change (whole) | +0.0170 | [+0.0049, +0.0604] | [+0.0095, +0.1264] | 0.001 | 0.03 | 0.125 | 100% | - | **negligible** |
| calibrated vs argmax, nofill, trained:c08_p2_ftgauss, urban_gain (whole) | +0.0070 | [+0.0010, +0.0206] | [+0.0007, +0.0464] | 0.013 | 0.325 | 0.125 | 67% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c08_p2_ftgauss, forest_loss (whole) | -0.0013 | [-0.0104, +0.0094] | [-0.0101, +0.0156] | 0.801 | 1 | 0.312 | 67% | - | **noise** |
| calibrated vs argmax, nofill, trained:c08_p2_ftgauss, water_change (whole) | +0.0167 | [+0.0073, +0.0503] | [+0.0098, +0.1258] | 0.029 | 0.668 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, true, trained:c08_p2_ftgauss, urban_gain (whole) | +0.0332 | [+0.0038, +0.1324] | [+0.0007, +0.1827] | 0.019 | 0.456 | 0.0938 | 83% | - | **suggestive** |
| calibrated vs argmax, true, trained:c08_p2_ftgauss, forest_loss (whole) | +0.0162 | [-0.0124, +0.0415] | [-0.0064, +0.0436] | 0.213 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, true, trained:c08_p2_ftgauss, water_change (whole) | +0.0547 | [+0.0216, +0.0935] | [+0.0420, +0.1496] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

