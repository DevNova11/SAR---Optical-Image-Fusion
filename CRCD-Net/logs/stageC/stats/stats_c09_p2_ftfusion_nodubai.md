### change_benchmark_c09_p2_ftfusion_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, trained:c09_p2_ftfusion, argmax, urban_gain (hidden) | -0.0493 | [-0.1023, -0.0073] | [-0.0822, -0.0031] | 0.001 | 0.03 | 0.125 | 0% | - | **real** |
| nofill vs gaussian, trained:c09_p2_ftfusion, argmax, forest_loss (hidden) | -0.0569 | [-0.0892, -0.0165] | [-0.0979, +0.0100] | 0.134 | 1 | 0.188 | 20% | - | **suggestive** |
| nofill vs gaussian, trained:c09_p2_ftfusion, argmax, water_change (hidden) | -0.0095 | [-0.0648, +0.0857] | [-0.0538, +0.2567] | 0.753 | 1 | 1 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, argmax, urban_gain (hidden) | +0.0358 | [+0.0051, +0.0645] | [+0.0053, +0.0506] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, argmax, forest_loss (hidden) | +0.0171 | [+0.0043, +0.0284] | [-0.0019, +0.0272] | 0.12 | 1 | 0.312 | 80% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, argmax, water_change (hidden) | +0.0421 | [-0.0053, +0.1283] | [+0.0028, +0.1566] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, argmax, urban_gain (hidden) | -0.0851 | [-0.1629, -0.0138] | [-0.1294, -0.0085] | 0.001 | 0.03 | 0.125 | 0% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, argmax, forest_loss (hidden) | -0.0739 | [-0.1073, -0.0295] | [-0.1138, -0.0082] | 0.01 | 0.2 | 0.0625 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, argmax, water_change (hidden) | -0.0516 | [-0.0911, +0.0070] | [-0.0598, +0.1001] | 0.489 | 1 | 1 | 33% | - | **noise** |
| nofill vs gaussian, trained:c09_p2_ftfusion, calibrated, urban_gain (hidden) | -0.0570 | [-0.1084, -0.0104] | [-0.0818, -0.0101] | 0.001 | 0.03 | 0.125 | 0% | - | **real** |
| nofill vs gaussian, trained:c09_p2_ftfusion, calibrated, forest_loss (hidden) | -0.0443 | [-0.0711, -0.0044] | [-0.0761, +0.0243] | 0.324 | 1 | 0.25 | 20% | - | **suggestive** |
| nofill vs gaussian, trained:c09_p2_ftfusion, calibrated, water_change (hidden) | -0.0201 | [-0.0939, +0.1264] | [-0.0962, +0.3159] | 0.891 | 1 | 1 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, calibrated, urban_gain (hidden) | +0.0308 | [-0.0055, +0.0612] | [+0.0000, +0.0530] | 0.041 | 0.738 | 0.25 | 60% | - | **suggestive** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, calibrated, forest_loss (hidden) | +0.0124 | [-0.0012, +0.0291] | [-0.0070, +0.0316] | 0.461 | 1 | 0.625 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, trained:c09_p2_ftfusion, calibrated, water_change (hidden) | +0.0491 | [-0.0290, +0.1855] | [-0.0274, +0.2574] | 0.488 | 1 | 0.75 | 67% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, calibrated, urban_gain (hidden) | -0.0878 | [-0.1664, -0.0082] | [-0.1306, -0.0122] | 0.001 | 0.03 | 0.125 | 0% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, calibrated, forest_loss (hidden) | -0.0567 | [-0.0845, -0.0210] | [-0.0789, +0.0023] | 0.079 | 1 | 0.0625 | 0% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, calibrated, water_change (hidden) | -0.0692 | [-0.1214, +0.0085] | [-0.0809, +0.0585] | 0.516 | 1 | 0.75 | 33% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, urban_gain (whole) | +0.0633 | [+0.0345, +0.0808] | [+0.0181, +0.0838] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, forest_loss (whole) | +0.0005 | [-0.0131, +0.0164] | [-0.0150, +0.0215] | 0.909 | 1 | 0.5 | 60% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, trained:c09_p2_ftfusion, water_change (whole) | +0.1025 | [+0.0574, +0.1455] | [-0.0099, +0.1410] | 0.145 | 1 | 0.5 | 67% | - | **suggestive** |
| calibrated vs argmax, gaussian, trained:c09_p2_ftfusion, urban_gain (whole) | +0.0578 | [+0.0318, +0.0732] | [+0.0176, +0.0743] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, gaussian, trained:c09_p2_ftfusion, forest_loss (whole) | +0.0077 | [-0.0077, +0.0195] | [-0.0045, +0.0197] | 0.219 | 1 | 0.0625 | 100% | - | **noise** |
| calibrated vs argmax, gaussian, trained:c09_p2_ftfusion, water_change (whole) | +0.1233 | [+0.0526, +0.1648] | [-0.0383, +0.1331] | 0.145 | 1 | 0.5 | 67% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c09_p2_ftfusion, urban_gain (whole) | +0.0099 | [+0.0028, +0.0225] | [+0.0003, +0.0373] | 0.026 | 0.494 | 0.125 | 80% | - | **suggestive** |
| calibrated vs argmax, nofill, trained:c09_p2_ftfusion, forest_loss (whole) | +0.0010 | [-0.0082, +0.0126] | [-0.0058, +0.0206] | 0.983 | 1 | 0.0625 | 100% | - | **noise** |
| calibrated vs argmax, nofill, trained:c09_p2_ftfusion, water_change (whole) | +0.0783 | [+0.0330, +0.1203] | [-0.0329, +0.1281] | 0.145 | 1 | 0.5 | 67% | - | **suggestive** |
| calibrated vs argmax, true, trained:c09_p2_ftfusion, urban_gain (whole) | +0.1526 | [+0.0912, +0.1843] | [+0.0464, +0.1882] | 0.001 | 0.03 | 0.125 | 80% | - | **real** |
| calibrated vs argmax, true, trained:c09_p2_ftfusion, forest_loss (whole) | +0.0159 | [-0.0113, +0.0402] | [-0.0072, +0.0505] | 0.213 | 1 | 0.125 | 80% | - | **noise** |
| calibrated vs argmax, true, trained:c09_p2_ftfusion, water_change (whole) | +0.1220 | [+0.0799, +0.1539] | [+0.0889, +0.1625] | 0.00101 | 0.03 | 0.25 | 100% | - | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

