# The LORO-gap model effect with three LORO seeds (post hoc, train + val only)

Regions with LORO seeds 0, 1 and 2: gulf, northwest, east_coast, deccan_south, western_ghats, tn_coast. Identical pixels (25 % cloud). 'LORO mean of s0-s2' is, per scene, the mean PSNR of the three LORO models. Holm over the claims below.

| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| LORO s2 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.2277 | [+0.0899, +0.3937] | [+0.0278, +0.5217] | 0.013 | 0.0798 | 0.084 | 60% | +0.47 | **suggestive** |
| LORO s2 vs LORO s1, same pixels @ unseen (val + selection) [psnr] | +0.1899 | [+0.0687, +0.3300] | [+0.0028, +0.4272] | 0.0458 | 0.194 | 0.141 | 60% | +0.46 | **suggestive** |
| LORO s2 vs LORO s0, same pixels @ all held-out AOIs [psnr] | +0.1047 | [+0.0216, +0.1919] | [-0.0075, +0.2407] | 0.0688 | 0.194 | 0.0519 | 61% | +0.22 | **suggestive** |
| LORO s2 vs LORO s1, same pixels @ all held-out AOIs [psnr] | +0.1285 | [+0.0351, +0.2391] | [-0.0049, +0.2990] | 0.0626 | 0.194 | 0.0533 | 58% | +0.23 | **suggestive** |
| fullA_s0 vs LORO s2, same pixels @ unseen (val + selection) [psnr] | +0.1091 | [-0.0205, +0.2354] | [+0.0250, +0.1794] | 0.0114 | 0.0798 | 0.0254 | 90% | +0.27 | **suggestive** |
| fullA_s0 vs LORO mean of s0-s2, same pixels @ unseen (val + selection) [psnr] | +0.2482 | [+0.1276, +0.3862] | [+0.0958, +0.4095] | 0.0014 | 0.0112 | 0.0137 | 90% | +0.61 | **real** |
| fullA_s1 vs LORO s2, same pixels @ unseen (val + selection) [psnr] | +0.1063 | [-0.0154, +0.2254] | [+0.0052, +0.1995] | 0.0388 | 0.194 | 0.0664 | 80% | +0.28 | **suggestive** |
| fullA_s1 vs LORO mean of s0-s2, same pixels @ unseen (val + selection) [psnr] | +0.2455 | [+0.1555, +0.3542] | [+0.1431, +0.3505] | 0.0002 | 0.002 | 0.00195 | 100% | +0.77 | **real** |
| fullA_s2 vs LORO s2, same pixels @ unseen (val + selection) [psnr] | +0.0432 | [-0.0866, +0.1648] | [-0.0554, +0.1298] | 0.372 | 0.372 | 0.355 | 70% | +0.11 | **noise** |
| fullA_s2 vs LORO mean of s0-s2, same pixels @ unseen (val + selection) [psnr] | +0.1824 | [+0.0691, +0.3118] | [+0.0619, +0.3230] | 0.001 | 0.009 | 0.0117 | 90% | +0.47 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

## Per AOI (mean PSNR gain over the Gaussian fill, dB; spread = max - min over each model's 3 seeds)

| AOI | group | region | loro_s0 | loro_s1 | loro_s2 | fullA_s0 | fullA_s1 | fullA_s2 | LORO spread | full spread |
|---|---|---|---|---|---|---|---|---|---|---|
| mandya_city | val | deccan_south | +0.257 | +0.523 | +0.389 | +0.201 | +0.555 | +0.320 | 0.266 | 0.354 |
| custom_18p6600_81p2000 | val | east_coast | +0.599 | +0.494 | +0.577 | +0.782 | +0.644 | +0.633 | 0.105 | 0.149 |
| nagarjuna_sagar | val | east_coast | +0.590 | +1.419 | +1.951 | +2.059 | +1.755 | +1.661 | 1.361 | 0.399 |
| telangana_rural | val | east_coast | +0.355 | +0.165 | +0.472 | +0.702 | +0.658 | +0.709 | 0.307 | 0.051 |
| dubai_islands_v2 | val | gulf | +0.267 | +0.410 | +0.518 | +0.533 | +0.405 | +0.466 | 0.251 | 0.128 |
| madikeri_forest_town | val | western_ghats | +0.392 | +0.386 | +0.326 | +0.410 | +0.492 | +0.397 | 0.065 | 0.094 |
| kolar_town | selection | deccan_south | +0.578 | +0.652 | +0.647 | +0.813 | +0.902 | +0.760 | 0.074 | 0.142 |
| godavari_delta | selection | east_coast | +0.106 | +0.135 | +0.098 | +0.327 | +0.429 | +0.222 | 0.037 | 0.208 |
| custom_25p1181_55p1333 | selection | gulf | +0.714 | +0.590 | +0.603 | +0.816 | +0.716 | +0.662 | 0.124 | 0.154 |
| jaisalmer_desert_town | selection | northwest | +0.030 | -0.589 | +0.415 | +0.494 | +0.505 | +0.607 | 1.003 | 0.112 |
| anantapur_city | train | deccan_south | +0.909 | +0.408 | +0.866 | +0.797 | +0.767 | +0.476 | 0.501 | 0.321 |
| bengaluru_sarjapur | train | deccan_south | +0.434 | +0.500 | +0.566 | +0.670 | +0.722 | +0.736 | 0.131 | 0.066 |
| custom_12p7400_77p8300 | train | deccan_south | +0.544 | +0.459 | +0.462 | +0.699 | +0.779 | +0.739 | 0.085 | 0.081 |
| sandur_mining | train | deccan_south | -0.095 | -0.395 | +0.150 | +0.557 | +0.485 | +0.498 | 0.545 | 0.071 |
| chilika_lagoon | train | east_coast | -0.168 | -0.304 | -0.641 | +3.319 | +3.099 | +3.320 | 0.473 | 0.221 |
| chimakurthy_quarry | train | east_coast | +0.717 | +0.784 | +0.900 | +1.614 | +1.604 | +1.485 | 0.183 | 0.130 |
| guntur_city | train | east_coast | +0.368 | +0.333 | +0.405 | +0.459 | +0.567 | +0.472 | 0.071 | 0.109 |
| custom_25p2900_55p3400 | train | gulf | +0.162 | -0.026 | +0.179 | +0.250 | +0.360 | +0.262 | 0.205 | 0.110 |
| custom_25p3333_55p2681 | train | gulf | -2.309 | -2.104 | -1.427 | -0.124 | -0.488 | -0.148 | 0.881 | 0.364 |
| ludhiana_city | train | northwest | -1.024 | -0.182 | -0.351 | +0.395 | +0.361 | +0.294 | 0.842 | 0.100 |
| punjab_rural | train | northwest | +0.086 | +0.183 | +0.253 | +1.157 | +1.567 | +1.393 | 0.167 | 0.410 |
| thar_dunes | train | northwest | -2.262 | -3.981 | -2.356 | +0.159 | +0.133 | +0.187 | 1.719 | 0.054 |
| cauvery_rural | train | tn_coast | +0.007 | +0.041 | +0.034 | +0.289 | +0.370 | +0.378 | 0.035 | 0.088 |
| chennai_oragadam | train | tn_coast | +1.253 | +1.338 | +1.294 | +1.587 | +1.364 | +1.200 | 0.085 | 0.387 |
| thanjavur_city | train | tn_coast | +0.140 | +0.139 | +0.121 | +0.246 | +0.287 | +0.187 | 0.019 | 0.101 |
| bandipur_dry_forest | train | western_ghats | +0.549 | +0.684 | +0.446 | +0.574 | +0.675 | +0.620 | 0.238 | 0.101 |
| custom_11p0100_76p9505 | train | western_ghats | +0.685 | +0.627 | +0.338 | +0.655 | +0.682 | +0.485 | 0.347 | 0.198 |
| custom_11p0104_76p6499 | train | western_ghats | +0.301 | +0.577 | +0.462 | +0.346 | +0.435 | +0.523 | 0.276 | 0.176 |
| custom_11p0104_76p9499 | train | western_ghats | +0.363 | +0.300 | +0.346 | +0.340 | +0.495 | +0.422 | 0.063 | 0.156 |
| nagarhole_forest | train | western_ghats | -0.017 | +0.278 | +0.118 | +0.206 | +0.179 | +0.155 | 0.294 | 0.051 |
| ooty_town | train | western_ghats | +0.309 | +0.367 | +0.379 | +0.418 | +0.515 | +0.450 | 0.070 | 0.097 |

| AOIs | n | LORO spread larger | median LORO spread | median full spread |
|---|---|---|---|---|
| unseen | 10 | 4 | 0.187 | 0.146 |
| all held-out | 31 | 18 | 0.205 | 0.128 |

## Section Q.1 with the LORO side averaged over seeds 0, 1 and 2 (exploratory)

10 of 10 AOIs have three LORO seeds. Spearman rho (two-sided p) of the mean-of-full-seeds effect against each similarity measure.

| | delta_sim | delta_spec |
|---|---|---|
| mean of seeds | +0.38 (p 0.28) | +0.57 (p 0.09) |
| without nagarjuna_sagar (mean of seeds) | +0.44 (p 0.23) | +0.60 (p 0.09) |
| without dubai_islands_v2 (mean of seeds) | +0.33 (p 0.38) | +0.60 (p 0.09) |
