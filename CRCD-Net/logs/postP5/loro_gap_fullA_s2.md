# LORO vs val gap: full Stage A model (`fullA_s2`) vs the LORO fold models

Post hoc (2026-12-05), train + val only. 115 held-out scenes paired on identical pixels (25 % cloud); 24 val scenes for the mask comparison. Holm over the claims below. Full checkpoint `r2_d5_w64_early__l1_ssim__refine_s2`; val masks from `logs/eval_r2_d5_w64_early__l1_ssim__refine_s2_val.json`. 'Unseen' = val + selection AOIs: neither model trained on them, but the selection slice picked the full model's checkpoint, so the val-only rows are the cleanest. The LORO fold models are one seed (0).

| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| full vs LORO model, same pixels @ unseen (val + selection) [psnr] | +0.2709 | [+0.1445, +0.4186] | [+0.0932, +0.4939] | 0.0002 | 0.0024 | 0.00977 | 90% | +0.62 | **real** |
| full vs LORO model, same pixels @ unseen (val + selection) [ssim_composite] | +0.0053 | [+0.0038, +0.0069] | [+0.0030, +0.0077] | 0.0002 | 0.0024 | 0.00391 | 90% | +1.07 | **real** |
| full model vs gaussian_fill, LORO masks @ unseen (val + selection) [psnr] | +0.6426 | [+0.4969, +0.8104] | [+0.4388, +0.9183] | 0.0002 | 0.0024 | 0.00195 | 100% | +1.26 | **real** |
| LORO model vs gaussian_fill, LORO masks @ unseen (val + selection) [psnr] | +0.3716 | [+0.2809, +0.4641] | [+0.2451, +0.5014] | 0.0002 | 0.0024 | 0.00195 | 100% | +1.26 | **real** |
| downstream full fill vs LORO fill (fold's LORO classifier) @ unseen (val + selection) [mIoU] | +0.0128 | [-0.0081, +0.0296] | [-0.0248, +0.0220] | 0.518 | 1 | 0.648 | 30% | -0.16 | **noise** |
| full vs LORO model, same pixels @ val [psnr] | +0.2877 | [+0.1350, +0.4808] | [+0.0567, +0.6154] | 0.0002 | 0.0024 | 0.0312 | 100% | +0.64 | **real** |
| full vs LORO model, same pixels @ val [ssim_composite] | +0.0046 | [+0.0028, +0.0063] | [+0.0020, +0.0073] | 0.0004 | 0.0024 | 0.0625 | 83% | +1.02 | **negligible** |
| full vs LORO model, same pixels @ selection [psnr] | +0.2422 | [+0.0381, +0.4779] | [+0.0415, +0.4776] | 0.009 | 0.027 | 0.25 | 75% | +0.55 | **real** |
| full vs LORO model, same pixels @ selection [ssim_composite] | +0.0065 | [+0.0039, +0.0095] | [+0.0028, +0.0103] | 0.0002 | 0.0024 | 0.125 | 100% | +1.15 | **real** |
| full vs LORO model, same pixels @ train (full model in sample) [psnr] | +0.6058 | [+0.3721, +0.8629] | [+0.2135, +1.0749] | 0.0002 | 0.0024 | 0.00143 | 86% | +0.54 | **real** |
| full vs LORO model, same pixels @ train (full model in sample) [ssim_composite] | +0.0097 | [+0.0072, +0.0125] | [+0.0053, +0.0147] | 0.0002 | 0.0024 | 2e-05 | 95% | +0.82 | **real** |
| full model gain over gaussian_fill: val masks vs LORO masks @ val [psnr] | -0.0217 | [-0.1828, +0.1461] | [-0.0898, +0.0485] | 0.602 | 1 | 0.625 | 50% | -0.05 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

## Per AOI (mean PSNR gain over the Gaussian fill, dB)

| AOI | group | LORO region | full model, val masks | full model, LORO masks | LORO model, LORO masks | nearest training AOI, full / LORO model (km) |
|---|---|---|---|---|---|---|
| mandya_city | val | deccan_south | +0.414 | +0.320 | +0.257 | 88 / 94 |
| custom_18p6600_81p2000 | val | east_coast | +0.527 | +0.633 | +0.599 | 274 / 586 |
| nagarjuna_sagar | val | east_coast | +1.700 | +1.661 | +0.590 | 125 / 279 |
| telangana_rural | val | east_coast | +0.774 | +0.709 | +0.355 | 259 / 405 |
| dubai_islands_v2 | val | gulf | +0.335 | +0.466 | +0.267 | 3 / 1530 |
| madikeri_forest_town | val | western_ghats | +0.305 | +0.397 | +0.392 | 61 / 126 |
| kolar_town | selection | deccan_south | – | +0.760 | +0.578 | 54 / 188 |
| godavari_delta | selection | east_coast | – | +0.222 | +0.106 | 158 / 472 |
| custom_25p1181_55p1333 | selection | gulf | – | +0.662 | +0.714 | 28 / 1552 |
| jaisalmer_desert_town | selection | northwest | – | +0.607 | +0.030 | 36 / 1277 |
| anantapur_city | train | deccan_south | – | +0.476 | +0.909 |  |
| bengaluru_sarjapur | train | deccan_south | – | +0.736 | +0.434 |  |
| custom_12p7400_77p8300 | train | deccan_south | – | +0.739 | +0.544 |  |
| sandur_mining | train | deccan_south | – | +0.498 | -0.095 |  |
| chilika_lagoon | train | east_coast | – | +3.320 | -0.168 |  |
| chimakurthy_quarry | train | east_coast | – | +1.485 | +0.717 |  |
| guntur_city | train | east_coast | – | +0.472 | +0.368 |  |
| custom_25p2900_55p3400 | train | gulf | – | +0.262 | +0.162 |  |
| custom_25p3333_55p2681 | train | gulf | – | -0.148 | -2.309 |  |
| ludhiana_city | train | northwest | – | +0.294 | -1.024 |  |
| punjab_rural | train | northwest | – | +1.393 | +0.086 |  |
| thar_dunes | train | northwest | – | +0.187 | -2.262 |  |
| cauvery_rural | train | tn_coast | – | +0.378 | +0.007 |  |
| chennai_oragadam | train | tn_coast | – | +1.200 | +1.253 |  |
| thanjavur_city | train | tn_coast | – | +0.187 | +0.140 |  |
| bandipur_dry_forest | train | western_ghats | – | +0.620 | +0.549 |  |
| custom_11p0100_76p9505 | train | western_ghats | – | +0.485 | +0.685 |  |
| custom_11p0104_76p6499 | train | western_ghats | – | +0.523 | +0.301 |  |
| custom_11p0104_76p9499 | train | western_ghats | – | +0.422 | +0.363 |  |
| nagarhole_forest | train | western_ghats | – | +0.155 | -0.017 |  |
| ooty_town | train | western_ghats | – | +0.450 | +0.309 |  |

Exploratory: Spearman of the per-AOI model effect (full minus LORO gain) vs the extra distance to the LORO model's nearest training AOI = +0.12 (p 0.75, 10 AOIs).
