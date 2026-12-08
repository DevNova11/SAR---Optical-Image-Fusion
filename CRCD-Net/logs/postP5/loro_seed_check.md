# Is the LORO-gap model effect robust to the LORO seed? (post hoc, train + val only)

Regions with a seed-1 LORO model: gulf, east_coast, deccan_south. Identical pixels (25 % cloud). Holm over the claims below.

| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| LORO s1 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.1312 | [+0.0179, +0.2658] | [-0.0542, +0.3676] | 0.218 | 0.437 | 0.43 | 62% | +0.37 | **suggestive** |
| LORO s1 vs LORO s0, same pixels @ all held-out AOIs [psnr] | +0.0074 | [-0.0931, +0.1035] | [-0.1275, +0.1635] | 0.959 | 0.959 | 0.991 | 47% | +0.02 | **noise** |
| fullA_s0 vs LORO s1, same pixels @ unseen (val + selection) [psnr] | +0.2311 | [+0.0784, +0.4005] | [+0.0298, +0.4234] | 0.031 | 0.124 | 0.0703 | 88% | +0.50 | **suggestive** |
| fullA_s0 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.3622 | [+0.1941, +0.5771] | [+0.1229, +0.7194] | 0.0002 | 0.0016 | 0.0156 | 88% | +0.66 | **real** |
| fullA_s1 vs LORO s1, same pixels @ unseen (val + selection) [psnr] | +0.2153 | [+0.1023, +0.3487] | [+0.1032, +0.3279] | 0.0002 | 0.0016 | 0.0156 | 88% | +0.62 | **real** |
| fullA_s1 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.3464 | [+0.2194, +0.5042] | [+0.1566, +0.6109] | 0.0002 | 0.0016 | 0.00781 | 100% | +0.85 | **real** |
| fullA_s2 vs LORO s1, same pixels @ unseen (val + selection) [psnr] | +0.1345 | [+0.0076, +0.2730] | [-0.0039, +0.2836] | 0.0554 | 0.166 | 0.109 | 88% | +0.35 | **suggestive** |
| fullA_s2 vs LORO s0, same pixels @ unseen (val + selection) [psnr] | +0.2656 | [+0.1412, +0.4237] | [+0.0821, +0.5251] | 0.0002 | 0.0016 | 0.0234 | 88% | +0.65 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

## Per AOI (mean PSNR gain over the Gaussian fill, dB)

| AOI | group | region | loro_s0 | loro_s1 | fullA_s0 | fullA_s1 | fullA_s2 |
|---|---|---|---|---|---|---|---|
| mandya_city | val | deccan_south | +0.257 | +0.523 | +0.201 | +0.555 | +0.320 |
| custom_18p6600_81p2000 | val | east_coast | +0.599 | +0.494 | +0.782 | +0.644 | +0.633 |
| nagarjuna_sagar | val | east_coast | +0.590 | +1.419 | +2.059 | +1.755 | +1.661 |
| telangana_rural | val | east_coast | +0.355 | +0.165 | +0.702 | +0.658 | +0.709 |
| dubai_islands_v2 | val | gulf | +0.267 | +0.410 | +0.533 | +0.405 | +0.466 |
| kolar_town | selection | deccan_south | +0.578 | +0.652 | +0.813 | +0.902 | +0.760 |
| godavari_delta | selection | east_coast | +0.106 | +0.135 | +0.327 | +0.429 | +0.222 |
| custom_25p1181_55p1333 | selection | gulf | +0.714 | +0.590 | +0.816 | +0.716 | +0.662 |
| anantapur_city | train | deccan_south | +0.909 | +0.408 | +0.797 | +0.767 | +0.476 |
| bengaluru_sarjapur | train | deccan_south | +0.434 | +0.500 | +0.670 | +0.722 | +0.736 |
| custom_12p7400_77p8300 | train | deccan_south | +0.544 | +0.459 | +0.699 | +0.779 | +0.739 |
| sandur_mining | train | deccan_south | -0.095 | -0.395 | +0.557 | +0.485 | +0.498 |
| chilika_lagoon | train | east_coast | -0.168 | -0.304 | +3.319 | +3.099 | +3.320 |
| chimakurthy_quarry | train | east_coast | +0.717 | +0.784 | +1.614 | +1.604 | +1.485 |
| guntur_city | train | east_coast | +0.368 | +0.333 | +0.459 | +0.567 | +0.472 |
| custom_25p2900_55p3400 | train | gulf | +0.162 | -0.026 | +0.250 | +0.360 | +0.262 |
| custom_25p3333_55p2681 | train | gulf | -2.309 | -2.104 | -0.124 | -0.488 | -0.148 |

## Section Q.1 with the LORO side averaged over seeds 0 and 1 (exploratory; added after seeing the table above)

8 of 10 AOIs have two LORO seeds; the others keep seed 0. Spearman rho (two-sided p) of the mean-of-full-seeds effect against each similarity measure.

| | delta_sim | delta_spec |
|---|---|---|
| mean of seeds | +0.35 (p 0.32) | +0.52 (p 0.12) |
| without nagarjuna_sagar (mean of seeds) | +0.43 (p 0.25) | +0.60 (p 0.09) |
| without dubai_islands_v2 (mean of seeds) | +0.30 (p 0.43) | +0.55 (p 0.13) |

| AOI | region | LORO seeds | delta_sim | delta_spec | effect vs LORO s0 | effect vs LORO mean |
|---|---|---|---|---|---|---|
| nagarjuna_sagar | east_coast | 2 | +0.015 | +0.000 | +1.235 | +0.821 |
| jaisalmer_desert_town | northwest | 1 | +0.019 | +0.153 | +0.505 | +0.505 |
| telangana_rural | east_coast | 2 | +0.274 | +0.335 | +0.335 | +0.430 |
| kolar_town | deccan_south | 2 | +0.135 | +0.000 | +0.247 | +0.210 |
| godavari_delta | east_coast | 2 | +0.219 | +0.000 | +0.220 | +0.206 |
| custom_18p6600_81p2000 | east_coast | 2 | +0.000 | -0.147 | +0.087 | +0.140 |
| dubai_islands_v2 | gulf | 2 | +0.003 | +0.000 | +0.201 | +0.129 |
| custom_25p1181_55p1333 | gulf | 2 | +0.003 | +0.000 | +0.017 | +0.079 |
| madikeri_forest_town | western_ghats | 1 | +0.005 | -0.141 | +0.041 | +0.041 |
| mandya_city | deccan_south | 2 | +0.052 | +0.000 | +0.101 | -0.031 |
