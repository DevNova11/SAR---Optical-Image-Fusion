### change_benchmark_cc05_p2_storyholdout_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| nofill vs gaussian, head:cc05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0347 | [+0.0077, +0.0666] | [+0.0078, +0.0635] | 0.001 | 0.03 | 0.0625 | 100% | - | **real** |
| nofill vs gaussian, head:cc05_p2_storyholdout, argmax, forest_loss (hidden) | +0.0235 | [-0.0125, +0.0619] | [-0.0147, +0.0585] | 0.591 | 1 | 0.25 | 60% | - | **noise** |
| nofill vs gaussian, head:cc05_p2_storyholdout, argmax, water_change (hidden) | +0.0167 | [-0.0028, +0.0339] | [-0.0036, +0.0347] | 0.075 | 1 | 0.375 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0024 | [-0.0016, +0.0067] | [-0.0002, +0.0027] | 0.082 | 1 | 0.438 | 60% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, argmax, forest_loss (hidden) | +0.0122 | [-0.0073, +0.0362] | [-0.0090, +0.0368] | 0.625 | 1 | 0.688 | 50% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, argmax, water_change (hidden) | +0.0139 | [-0.0038, +0.0324] | [+0.0008, +0.0234] | 0.005 | 0.125 | 0.125 | 80% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, argmax, urban_gain (hidden) | +0.0323 | [+0.0074, +0.0618] | [+0.0066, +0.0632] | 0.001 | 0.03 | 0.0625 | 100% | - | **real** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, argmax, forest_loss (hidden) | +0.0113 | [-0.0255, +0.0470] | [-0.0445, +0.0523] | 0.856 | 1 | 0.312 | 80% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, argmax, water_change (hidden) | +0.0028 | [-0.0047, +0.0139] | [-0.0107, +0.0339] | 0.636 | 1 | 0.75 | 40% | - | **noise** |
| nofill vs gaussian, head:cc05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0081 | [-0.0110, +0.0279] | [+0.0006, +0.0200] | 0.005 | 0.125 | 0.25 | 60% | - | **suggestive** |
| nofill vs gaussian, head:cc05_p2_storyholdout, calibrated, forest_loss (hidden) | +0.0486 | [-0.0033, +0.1101] | [-0.0065, +0.0998] | 0.397 | 1 | 0.188 | 80% | - | **noise** |
| nofill vs gaussian, head:cc05_p2_storyholdout, calibrated, water_change (hidden) | +0.0299 | [+0.0023, +0.0834] | [+0.0111, +0.2271] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0016 | [-0.0042, +0.0067] | [-0.0016, +0.0017] | 0.497 | 1 | 0.5 | 20% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, calibrated, forest_loss (hidden) | +0.0112 | [-0.0058, +0.0296] | [-0.0077, +0.0309] | 0.626 | 1 | 0.625 | 33% | - | **noise** |
| fusion:r2_d5_w64_early__l1_ssim__refine vs gaussian, head:cc05_p2_storyholdout, calibrated, water_change (hidden) | +0.0164 | [-0.0002, +0.0429] | [+0.0000, +0.0558] | 0.186 | 1 | 0.5 | 40% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, calibrated, urban_gain (hidden) | +0.0064 | [-0.0072, +0.0228] | [+0.0004, +0.0217] | 0.014 | 0.322 | 0.125 | 80% | - | **suggestive** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, calibrated, forest_loss (hidden) | +0.0374 | [-0.0027, +0.0897] | [-0.0152, +0.0825] | 0.221 | 1 | 0.0625 | 100% | - | **noise** |
| nofill vs fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, calibrated, water_change (hidden) | +0.0135 | [+0.0007, +0.0452] | [+0.0067, +0.1716] | 0.00401 | 0.104 | 0.125 | 100% | - | **suggestive** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, urban_gain (whole) | +0.0079 | [-0.0051, +0.0543] | [-0.0040, +0.1355] | 0.378 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, forest_loss (whole) | +0.0101 | [-0.0362, +0.0611] | [-0.0241, +0.0320] | 0.534 | 1 | 0.75 | 67% | - | **noise** |
| calibrated vs argmax, fusion:r2_d5_w64_early__l1_ssim__refine, head:cc05_p2_storyholdout, water_change (whole) | +0.0691 | [+0.0060, +0.1965] | [-0.0046, +0.1804] | 0.136 | 1 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, gaussian, head:cc05_p2_storyholdout, urban_gain (whole) | +0.0085 | [-0.0050, +0.0616] | [-0.0040, +0.1308] | 0.354 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc05_p2_storyholdout, forest_loss (whole) | +0.0066 | [-0.0410, +0.0580] | [-0.0264, +0.0367] | 0.622 | 1 | 0.812 | 67% | - | **noise** |
| calibrated vs argmax, gaussian, head:cc05_p2_storyholdout, water_change (whole) | +0.0828 | [+0.0128, +0.1999] | [-0.0023, +0.1253] | 0.087 | 1 | 0.25 | 60% | - | **suggestive** |
| calibrated vs argmax, nofill, head:cc05_p2_storyholdout, urban_gain (whole) | +0.0068 | [-0.0086, +0.0853] | [-0.0068, +0.1652] | 0.611 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, nofill, head:cc05_p2_storyholdout, forest_loss (whole) | +0.0139 | [-0.0263, +0.0528] | [-0.0112, +0.0336] | 0.303 | 1 | 0.5 | 50% | - | **noise** |
| calibrated vs argmax, nofill, head:cc05_p2_storyholdout, water_change (whole) | +0.0800 | [+0.0178, +0.2311] | [+0.0052, +0.3553] | 0.001 | 0.03 | 0.125 | 100% | - | **real** |
| calibrated vs argmax, true, head:cc05_p2_storyholdout, urban_gain (whole) | +0.0062 | [-0.0128, +0.1099] | [-0.0113, +0.2458] | 0.672 | 1 | 0.125 | 67% | - | **noise** |
| calibrated vs argmax, true, head:cc05_p2_storyholdout, forest_loss (whole) | +0.0212 | [-0.0305, +0.0800] | [-0.0162, +0.0743] | 0.345 | 1 | 0.375 | 50% | - | **noise** |
| calibrated vs argmax, true, head:cc05_p2_storyholdout, water_change (whole) | +0.1957 | [+0.0413, +0.5183] | [+0.0030, +0.5256] | 0.025 | 0.551 | 0.25 | 75% | - | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

