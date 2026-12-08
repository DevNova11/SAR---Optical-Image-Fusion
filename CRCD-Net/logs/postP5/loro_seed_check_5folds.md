# Is the LORO-gap model effect robust to the LORO seed? (post hoc, train + val only)

Regions with a seed-1 LORO model: gulf, northwest, east_coast, deccan_south, western_ghats. Identical pixels (25 % cloud). Holm over the claims below.

| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| LORO s1 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.0378 | [-0.0838, +0.1670] | [-0.1782, +0.2724] | 0.763 | 1 | 0.77 | 50% | +0.09 | **noise** |
| LORO s1 vs LORO s0, same pixels @ all held-out AOIs [psnr] | -0.0311 | [-0.1389, +0.0680] | [-0.2209, +0.1331] | 0.761 | 1 | 0.786 | 50% | -0.06 | **noise** |
| fullA_s0 vs LORO s1, same pixels @ unseen (val + selection) [psnr] | +0.2989 | [+0.1408, +0.4692] | [+0.0771, +0.5441] | 0.0074 | 0.0296 | 0.0312 | 90% | +0.58 | **real** |
| fullA_s0 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.3368 | [+0.1903, +0.5127] | [+0.1315, +0.6334] | 0.0004 | 0.002 | 0.00586 | 90% | +0.65 | **real** |
| fullA_s1 vs LORO s1, same pixels @ unseen (val + selection) [psnr] | +0.2962 | [+0.1674, +0.4470] | [+0.1301, +0.5119] | 0.0002 | 0.0016 | 0.00391 | 90% | +0.66 | **real** |
| fullA_s1 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.3340 | [+0.2237, +0.4662] | [+0.1693, +0.5517] | 0.0002 | 0.0016 | 0.00195 | 100% | +0.86 | **real** |
| fullA_s2 vs LORO s1, same pixels @ unseen (val + selection) [psnr] | +0.2331 | [+0.0769, +0.4134] | [+0.0312, +0.4958] | 0.0144 | 0.0432 | 0.0488 | 90% | +0.43 | **real** |
| fullA_s2 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.2709 | [+0.1445, +0.4186] | [+0.0932, +0.4939] | 0.0002 | 0.0016 | 0.00977 | 90% | +0.62 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

## Per AOI (mean PSNR gain over the Gaussian fill, dB)

| AOI | group | region | loro_s0 | loro_s1 | fullA_s0 | fullA_s1 | fullA_s2 |
|---|---|---|---|---|---|---|---|
| mandya_city | val | deccan_south | +0.257 | +0.523 | +0.201 | +0.555 | +0.320 |
| custom_18p6600_81p2000 | val | east_coast | +0.599 | +0.494 | +0.782 | +0.644 | +0.633 |
| nagarjuna_sagar | val | east_coast | +0.590 | +1.419 | +2.059 | +1.755 | +1.661 |
| telangana_rural | val | east_coast | +0.355 | +0.165 | +0.702 | +0.658 | +0.709 |
| dubai_islands_v2 | val | gulf | +0.267 | +0.410 | +0.533 | +0.405 | +0.466 |
| madikeri_forest_town | val | western_ghats | +0.392 | +0.386 | +0.410 | +0.492 | +0.397 |
| kolar_town | selection | deccan_south | +0.578 | +0.652 | +0.813 | +0.902 | +0.760 |
| godavari_delta | selection | east_coast | +0.106 | +0.135 | +0.327 | +0.429 | +0.222 |
| custom_25p1181_55p1333 | selection | gulf | +0.714 | +0.590 | +0.816 | +0.716 | +0.662 |
| jaisalmer_desert_town | selection | northwest | +0.030 | -0.589 | +0.494 | +0.505 | +0.607 |
| anantapur_city | train | deccan_south | +0.909 | +0.408 | +0.797 | +0.767 | +0.476 |
| bengaluru_sarjapur | train | deccan_south | +0.434 | +0.500 | +0.670 | +0.722 | +0.736 |
| custom_12p7400_77p8300 | train | deccan_south | +0.544 | +0.459 | +0.699 | +0.779 | +0.739 |
| sandur_mining | train | deccan_south | -0.095 | -0.395 | +0.557 | +0.485 | +0.498 |
| chilika_lagoon | train | east_coast | -0.168 | -0.304 | +3.319 | +3.099 | +3.320 |
| chimakurthy_quarry | train | east_coast | +0.717 | +0.784 | +1.614 | +1.604 | +1.485 |
| guntur_city | train | east_coast | +0.368 | +0.333 | +0.459 | +0.567 | +0.472 |
| custom_25p2900_55p3400 | train | gulf | +0.162 | -0.026 | +0.250 | +0.360 | +0.262 |
| custom_25p3333_55p2681 | train | gulf | -2.309 | -2.104 | -0.124 | -0.488 | -0.148 |
| ludhiana_city | train | northwest | -1.024 | -0.182 | +0.395 | +0.361 | +0.294 |
| punjab_rural | train | northwest | +0.086 | +0.183 | +1.157 | +1.567 | +1.393 |
| thar_dunes | train | northwest | -2.262 | -3.981 | +0.159 | +0.133 | +0.187 |
| bandipur_dry_forest | train | western_ghats | +0.549 | +0.684 | +0.574 | +0.675 | +0.620 |
| custom_11p0100_76p9505 | train | western_ghats | +0.685 | +0.627 | +0.655 | +0.682 | +0.485 |
| custom_11p0104_76p6499 | train | western_ghats | +0.301 | +0.577 | +0.346 | +0.435 | +0.523 |
| custom_11p0104_76p9499 | train | western_ghats | +0.363 | +0.300 | +0.340 | +0.495 | +0.422 |
| nagarhole_forest | train | western_ghats | -0.017 | +0.278 | +0.206 | +0.179 | +0.155 |
| ooty_town | train | western_ghats | +0.309 | +0.367 | +0.418 | +0.515 | +0.450 |

## Section Q.1 with the LORO side averaged over seeds 0 and 1 (exploratory; added after seeing the table above)

10 of 10 AOIs have two LORO seeds. Spearman rho (two-sided p) of the mean-of-full-seeds effect against each similarity measure.

| | delta_sim | delta_spec |
|---|---|---|
| mean of seeds | +0.35 (p 0.32) | +0.52 (p 0.12) |
| without nagarjuna_sagar (mean of seeds) | +0.43 (p 0.25) | +0.60 (p 0.09) |
| without dubai_islands_v2 (mean of seeds) | +0.30 (p 0.43) | +0.55 (p 0.13) |

| AOI | region | LORO seeds | delta_sim | delta_spec | effect vs LORO s0 | effect vs LORO mean |
|---|---|---|---|---|---|---|
| nagarjuna_sagar | east_coast | 2 | +0.015 | +0.000 | +1.235 | +0.821 |
| jaisalmer_desert_town | northwest | 2 | +0.019 | +0.153 | +0.505 | +0.815 |
| telangana_rural | east_coast | 2 | +0.274 | +0.335 | +0.335 | +0.430 |
| kolar_town | deccan_south | 2 | +0.135 | +0.000 | +0.247 | +0.210 |
| godavari_delta | east_coast | 2 | +0.219 | +0.000 | +0.220 | +0.206 |
| custom_18p6600_81p2000 | east_coast | 2 | +0.000 | -0.147 | +0.087 | +0.140 |
| dubai_islands_v2 | gulf | 2 | +0.003 | +0.000 | +0.201 | +0.129 |
| custom_25p1181_55p1333 | gulf | 2 | +0.003 | +0.000 | +0.017 | +0.079 |
| madikeri_forest_town | western_ghats | 2 | +0.005 | -0.141 | +0.041 | +0.044 |
| mandya_city | deccan_south | 2 | +0.052 | +0.000 | +0.101 | -0.031 |
