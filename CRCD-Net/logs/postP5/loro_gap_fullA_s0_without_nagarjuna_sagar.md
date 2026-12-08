# LORO vs val gap: full Stage A model (`fullA_s0`) vs the LORO fold models

Post hoc (2026-12-05), train + val only. 111 held-out scenes paired on identical pixels (25 % cloud); 20 val scenes for the mask comparison. Holm over the claims below. Excluded AOIs: nagarjuna_sagar. Full checkpoint `r2_d5_w64_early__l1_ssim__refine_s0`; val masks from `logs/eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json`. 'Unseen' = val + selection AOIs: neither model trained on them, but the selection slice picked the full model's checkpoint, so the val-only rows are the cleanest. The LORO fold models are one seed (0).

| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| full vs LORO model, same pixels @ unseen (val + selection) [psnr] | +0.2035 | [+0.1205, +0.2948] | [+0.1023, +0.3016] | 0.0002 | 0.0024 | 0.0117 | 89% | +0.77 | **real** |
| full vs LORO model, same pixels @ unseen (val + selection) [ssim_composite] | +0.0069 | [+0.0047, +0.0094] | [+0.0038, +0.0106] | 0.0002 | 0.0024 | 0.00781 | 89% | +0.98 | **real** |
| full model vs gaussian_fill, LORO masks @ unseen (val + selection) [psnr] | +0.5495 | [+0.4345, +0.6692] | [+0.4135, +0.6872] | 0.0002 | 0.0024 | 0.00391 | 100% | +1.56 | **real** |
| LORO model vs gaussian_fill, LORO masks @ unseen (val + selection) [psnr] | +0.3460 | [+0.2514, +0.4441] | [+0.2192, +0.4798] | 0.0002 | 0.0024 | 0.00391 | 100% | +1.18 | **real** |
| downstream full fill vs LORO fill (fold's LORO classifier) @ unseen (val + selection) [mIoU] | +0.0018 | [-0.0231, +0.0244] | [-0.0466, +0.0169] | 0.945 | 0.945 | 0.738 | 44% | -0.12 | **noise** |
| full vs LORO model, same pixels @ val [psnr] | +0.1516 | [+0.0466, +0.2625] | [+0.0215, +0.2817] | 0.0194 | 0.0582 | 0.188 | 80% | +0.59 | **suggestive** |
| full vs LORO model, same pixels @ val [ssim_composite] | +0.0057 | [+0.0033, +0.0085] | [+0.0018, +0.0105] | 0.0014 | 0.0056 | 0.125 | 80% | +0.92 | **real** |
| full vs LORO model, same pixels @ selection [psnr] | +0.2777 | [+0.1658, +0.4273] | [+0.1554, +0.4070] | 0.0002 | 0.0024 | 0.125 | 100% | +1.06 | **real** |
| full vs LORO model, same pixels @ selection [ssim_composite] | +0.0087 | [+0.0051, +0.0134] | [+0.0045, +0.0143] | 0.0002 | 0.0024 | 0.125 | 100% | +1.07 | **real** |
| full vs LORO model, same pixels @ train (full model in sample) [psnr] | +0.6447 | [+0.4233, +0.8929] | [+0.2751, +1.0936] | 0.0002 | 0.0024 | 0.0001 | 86% | +0.60 | **real** |
| full vs LORO model, same pixels @ train (full model in sample) [ssim_composite] | +0.0101 | [+0.0077, +0.0128] | [+0.0058, +0.0149] | 0.0002 | 0.0024 | 1e-05 | 100% | +0.88 | **real** |
| full model gain over gaussian_fill: val masks vs LORO masks @ val [psnr] | -0.1304 | [-0.2988, +0.0293] | [-0.2852, +0.0179] | 0.131 | 0.262 | 0.25 | 20% | -0.34 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

## Per AOI (mean PSNR gain over the Gaussian fill, dB)

| AOI | group | LORO region | full model, val masks | full model, LORO masks | LORO model, LORO masks | nearest training AOI, full / LORO model (km) |
|---|---|---|---|---|---|---|
| mandya_city | val | deccan_south | +0.347 | +0.201 | +0.257 | 88 / 94 |
| custom_18p6600_81p2000 | val | east_coast | +0.423 | +0.782 | +0.599 | 274 / 586 |
| telangana_rural | val | east_coast | +0.629 | +0.702 | +0.355 | 259 / 405 |
| dubai_islands_v2 | val | gulf | +0.258 | +0.533 | +0.267 | 3 / 1530 |
| madikeri_forest_town | val | western_ghats | +0.319 | +0.410 | +0.392 | 61 / 126 |
| kolar_town | selection | deccan_south | – | +0.813 | +0.578 | 54 / 188 |
| godavari_delta | selection | east_coast | – | +0.327 | +0.106 | 158 / 472 |
| custom_25p1181_55p1333 | selection | gulf | – | +0.816 | +0.714 | 28 / 1552 |
| jaisalmer_desert_town | selection | northwest | – | +0.494 | +0.030 | 36 / 1277 |
| anantapur_city | train | deccan_south | – | +0.797 | +0.909 |  |
| bengaluru_sarjapur | train | deccan_south | – | +0.670 | +0.434 |  |
| custom_12p7400_77p8300 | train | deccan_south | – | +0.699 | +0.544 |  |
| sandur_mining | train | deccan_south | – | +0.557 | -0.095 |  |
| chilika_lagoon | train | east_coast | – | +3.319 | -0.168 |  |
| chimakurthy_quarry | train | east_coast | – | +1.614 | +0.717 |  |
| guntur_city | train | east_coast | – | +0.459 | +0.368 |  |
| custom_25p2900_55p3400 | train | gulf | – | +0.250 | +0.162 |  |
| custom_25p3333_55p2681 | train | gulf | – | -0.124 | -2.309 |  |
| ludhiana_city | train | northwest | – | +0.395 | -1.024 |  |
| punjab_rural | train | northwest | – | +1.157 | +0.086 |  |
| thar_dunes | train | northwest | – | +0.159 | -2.262 |  |
| cauvery_rural | train | tn_coast | – | +0.289 | +0.007 |  |
| chennai_oragadam | train | tn_coast | – | +1.587 | +1.253 |  |
| thanjavur_city | train | tn_coast | – | +0.246 | +0.140 |  |
| bandipur_dry_forest | train | western_ghats | – | +0.574 | +0.549 |  |
| custom_11p0100_76p9505 | train | western_ghats | – | +0.655 | +0.685 |  |
| custom_11p0104_76p6499 | train | western_ghats | – | +0.346 | +0.301 |  |
| custom_11p0104_76p9499 | train | western_ghats | – | +0.340 | +0.363 |  |
| nagarhole_forest | train | western_ghats | – | +0.206 | -0.017 |  |
| ooty_town | train | western_ghats | – | +0.418 | +0.309 |  |

Exploratory: Spearman of the per-AOI model effect (full minus LORO gain) vs the extra distance to the LORO model's nearest training AOI = +0.50 (p 0.17, 9 AOIs).
