### change_benchmark_c09_p2_ftfusion_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c09_p2_ftfusion, argmax, urban_gain (hidden) | -0.0121 | [-0.0510, +0.0026] | [-0.0740, +0.0085] | 0.649 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs gaussian, trained:c09_p2_ftfusion, argmax, forest_loss (hidden) | -0.0568 | [-0.0909, -0.0170] | [-0.0962, +0.0109] | 0.137 | 1 | 0.188 | 17% | - | **suggestive** |
| nofill vs gaussian, trained:c09_p2_ftfusion, argmax, water_change (hidden) | -0.0276 | [-0.0516, +0.0103] | [-0.0491, +0.1790] | 0.266 | 1 | 1 | 25% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, argmax, urban_gain (hidden) | +0.0169 | [+0.0015, +0.0433] | [+0.0010, +0.0481] | 0.005 | 0.13 | 0.125 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, argmax, forest_loss (hidden) | +0.0170 | [+0.0043, +0.0271] | [-0.0018, +0.0262] | 0.123 | 1 | 0.312 | 67% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, argmax, water_change (hidden) | +0.0112 | [-0.0019, +0.0500] | [+0.0031, +0.1301] | 0.001 | 0.03 | 0.125 | 100% | - | **negligible** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, argmax, urban_gain (hidden) | -0.0290 | [-0.0932, -0.0001] | [-0.1216, +0.0015] | 0.187 | 1 | 0.125 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, argmax, forest_loss (hidden) | -0.0738 | [-0.1079, -0.0289] | [-0.1119, -0.0071] | 0.011 | 0.264 | 0.0625 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, argmax, water_change (hidden) | -0.0388 | [-0.0735, -0.0064] | [-0.0577, +0.0489] | 0.129 | 1 | 1 | 25% | - | **suggestive** |
| nofill vs gaussian, trained:c09_p2_ftfusion, calibrated, urban_gain (hidden) | -0.0098 | [-0.0515, +0.0037] | [-0.0764, +0.0115] | 0.681 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs gaussian, trained:c09_p2_ftfusion, calibrated, forest_loss (hidden) | -0.0440 | [-0.0706, -0.0046] | [-0.0732, +0.0268] | 0.294 | 1 | 0.25 | 17% | - | **suggestive** |
| nofill vs gaussian, trained:c09_p2_ftfusion, calibrated, water_change (hidden) | -0.0222 | [-0.0522, +0.0226] | [-0.0839, +0.2546] | 0.292 | 1 | 1 | 25% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, calibrated, urban_gain (hidden) | +0.0105 | [-0.0020, +0.0356] | [+0.0001, +0.0508] | 0.048 | 0.912 | 0.25 | 50% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, calibrated, forest_loss (hidden) | +0.0125 | [-0.0009, +0.0287] | [-0.0076, +0.0313] | 0.484 | 1 | 0.625 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, calibrated, water_change (hidden) | +0.0245 | [+0.0064, +0.0687] | [-0.0214, +0.2180] | 0.155 | 1 | 0.625 | 75% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, calibrated, urban_gain (hidden) | -0.0203 | [-0.0853, +0.0027] | [-0.1262, +0.0048] | 0.336 | 1 | 0.125 | 0% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, calibrated, forest_loss (hidden) | -0.0565 | [-0.0828, -0.0204] | [-0.0843, +0.0007] | 0.063 | 1 | 0.0625 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, calibrated, water_change (hidden) | -0.0467 | [-0.0885, -0.0077] | [-0.0787, +0.0366] | 0.144 | 1 | 0.625 | 25% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, urban_gain (whole) | +0.0120 | [+0.0020, +0.0481] | [+0.0011, +0.0783] | 0.001 | 0.03 | 0.0625 | 83% | - | **negligible** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, forest_loss (whole) | -0.0004 | [-0.0139, +0.0142] | [-0.0143, +0.0196] | 0.986 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, water_change (whole) | +0.0349 | [+0.0206, +0.0720] | [+0.0252, +0.1400] | 0.029 | 0.639 | 0.25 | 75% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c09_p2_ftfusion, urban_gain (whole) | +0.0121 | [+0.0024, +0.0434] | [+0.0015, +0.0701] | 0.003 | 0.081 | 0.0625 | 83% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c09_p2_ftfusion, forest_loss (whole) | +0.0062 | [-0.0079, +0.0175] | [-0.0048, +0.0178] | 0.319 | 1 | 0.0625 | 83% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c09_p2_ftfusion, water_change (whole) | +0.0226 | [+0.0068, +0.0804] | [+0.0131, +0.1322] | 0.029 | 0.639 | 0.375 | 75% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c09_p2_ftfusion, urban_gain (whole) | +0.0057 | [+0.0017, +0.0138] | [+0.0012, +0.0282] | 0.008 | 0.2 | 0.0625 | 83% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c09_p2_ftfusion, forest_loss (whole) | +0.0005 | [-0.0079, +0.0109] | [-0.0063, +0.0190] | 0.993 | 1 | 0.0625 | 83% | - | **noise** |
| calibrated vs argmax, nofill, trained:c09_p2_ftfusion, water_change (whole) | +0.0194 | [+0.0084, +0.0545] | [+0.0113, +0.1248] | 0.029 | 0.639 | 0.375 | 75% | - | **suggestive** |
| calibrated vs argmax, true, trained:c09_p2_ftfusion, urban_gain (whole) | +0.0286 | [+0.0023, +0.1253] | [+0.0003, +0.1738] | 0.025 | 0.575 | 0.0938 | 83% | - | **suggestive** |
| calibrated vs argmax, true, trained:c09_p2_ftfusion, forest_loss (whole) | +0.0138 | [-0.0111, +0.0373] | [-0.0080, +0.0444] | 0.245 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, true, trained:c09_p2_ftfusion, water_change (whole) | +0.0492 | [+0.0202, +0.0840] | [+0.0378, +0.1416] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

