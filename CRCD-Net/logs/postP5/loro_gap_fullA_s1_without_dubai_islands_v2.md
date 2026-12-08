# LORO vs val gap: full Stage A model (`fullA_s1`) vs the LORO fold models

Post hoc (2026-12-05), train + val only. 111 held-out scenes paired on identical pixels (25 % cloud); 20 val scenes for the mask comparison. Holm over the claims below. Excluded AOIs: dubai_islands_v2. Full checkpoint `r2_d5_w64_early__l1_ssim__refine_s1`; val masks from `logs/eval_r2_d5_w64_early__l1_ssim__refine_s1_val.json`. 'Unseen' = val + selection AOIs: neither model trained on them, but the selection slice picked the full model's checkpoint, so the val-only rows are the cleanest. The LORO fold models are one seed (0).

| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| full vs LORO model, same pixels @ unseen (val + selection) [psnr] | +0.3572 | [+0.2352, +0.5034] | [+0.1768, +0.5966] | 0.0002 | 0.0024 | 0.00391 | 100% | +0.89 | **real** |
| full vs LORO model, same pixels @ unseen (val + selection) [ssim_composite] | +0.0041 | [+0.0027, +0.0058] | [+0.0021, +0.0062] | 0.0002 | 0.0024 | 0.0117 | 89% | +0.88 | **negligible** |
| full model vs gaussian_fill, LORO masks @ unseen (val + selection) [psnr] | +0.7411 | [+0.5930, +0.9147] | [+0.5384, +1.0442] | 0.0002 | 0.0024 | 0.00391 | 100% | +1.53 | **real** |
| LORO model vs gaussian_fill, LORO masks @ unseen (val + selection) [psnr] | +0.3839 | [+0.2853, +0.4855] | [+0.2435, +0.5226] | 0.0002 | 0.0024 | 0.00391 | 100% | +1.26 | **real** |
| downstream full fill vs LORO fill (fold's LORO classifier) @ unseen (val + selection) [mIoU] | +0.0068 | [-0.0055, +0.0221] | [-0.0066, +0.0319] | 0.384 | 0.767 | 0.219 | 67% | +0.42 | **noise** |
| full vs LORO model, same pixels @ val [psnr] | +0.3825 | [+0.1991, +0.6045] | [+0.1076, +0.7802] | 0.0002 | 0.0024 | 0.0625 | 100% | +0.80 | **real** |
| full vs LORO model, same pixels @ val [ssim_composite] | +0.0025 | [+0.0008, +0.0041] | [+0.0000, +0.0046] | 0.0452 | 0.136 | 0.188 | 80% | +0.65 | **suggestive** |
| full vs LORO model, same pixels @ selection [psnr] | +0.3210 | [+0.1881, +0.4598] | [+0.1313, +0.4368] | 0.0002 | 0.0024 | 0.125 | 100% | +1.19 | **real** |
| full vs LORO model, same pixels @ selection [ssim_composite] | +0.0065 | [+0.0043, +0.0093] | [+0.0045, +0.0092] | 0.0002 | 0.0024 | 0.125 | 100% | +1.33 | **real** |
| full vs LORO model, same pixels @ train (full model in sample) [psnr] | +0.6620 | [+0.4486, +0.8976] | [+0.3057, +1.0864] | 0.0002 | 0.0024 | 3e-05 | 90% | +0.65 | **real** |
| full vs LORO model, same pixels @ train (full model in sample) [ssim_composite] | +0.0093 | [+0.0069, +0.0121] | [+0.0050, +0.0141] | 0.0002 | 0.0024 | 3e-05 | 90% | +0.81 | **real** |
| full model gain over gaussian_fill: val masks vs LORO masks @ val [psnr] | -0.0250 | [-0.2064, +0.1640] | [-0.1733, +0.0922] | 0.807 | 0.807 | 0.875 | 60% | -0.06 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

## Per AOI (mean PSNR gain over the Gaussian fill, dB)

| AOI | group | LORO region | full model, val masks | full model, LORO masks | LORO model, LORO masks | nearest training AOI, full / LORO model (km) |
|---|---|---|---|---|---|---|
| mandya_city | val | deccan_south | +0.611 | +0.555 | +0.257 | 88 / 94 |
| custom_18p6600_81p2000 | val | east_coast | +0.350 | +0.644 | +0.599 | 274 / 586 |
| nagarjuna_sagar | val | east_coast | +1.853 | +1.755 | +0.590 | 125 / 279 |
| telangana_rural | val | east_coast | +0.764 | +0.658 | +0.355 | 259 / 405 |
| madikeri_forest_town | val | western_ghats | +0.403 | +0.492 | +0.392 | 61 / 126 |
| kolar_town | selection | deccan_south | – | +0.902 | +0.578 | 54 / 188 |
| godavari_delta | selection | east_coast | – | +0.429 | +0.106 | 158 / 472 |
| custom_25p1181_55p1333 | selection | gulf | – | +0.716 | +0.714 | 28 / 1552 |
| jaisalmer_desert_town | selection | northwest | – | +0.505 | +0.030 | 36 / 1277 |
| anantapur_city | train | deccan_south | – | +0.767 | +0.909 |  |
| bengaluru_sarjapur | train | deccan_south | – | +0.722 | +0.434 |  |
| custom_12p7400_77p8300 | train | deccan_south | – | +0.779 | +0.544 |  |
| sandur_mining | train | deccan_south | – | +0.485 | -0.095 |  |
| chilika_lagoon | train | east_coast | – | +3.099 | -0.168 |  |
| chimakurthy_quarry | train | east_coast | – | +1.604 | +0.717 |  |
| guntur_city | train | east_coast | – | +0.567 | +0.368 |  |
| custom_25p2900_55p3400 | train | gulf | – | +0.360 | +0.162 |  |
| custom_25p3333_55p2681 | train | gulf | – | -0.488 | -2.309 |  |
| ludhiana_city | train | northwest | – | +0.361 | -1.024 |  |
| punjab_rural | train | northwest | – | +1.567 | +0.086 |  |
| thar_dunes | train | northwest | – | +0.133 | -2.262 |  |
| cauvery_rural | train | tn_coast | – | +0.370 | +0.007 |  |
| chennai_oragadam | train | tn_coast | – | +1.364 | +1.253 |  |
| thanjavur_city | train | tn_coast | – | +0.287 | +0.140 |  |
| bandipur_dry_forest | train | western_ghats | – | +0.675 | +0.549 |  |
| custom_11p0100_76p9505 | train | western_ghats | – | +0.682 | +0.685 |  |
| custom_11p0104_76p6499 | train | western_ghats | – | +0.435 | +0.301 |  |
| custom_11p0104_76p9499 | train | western_ghats | – | +0.495 | +0.363 |  |
| nagarhole_forest | train | western_ghats | – | +0.179 | -0.017 |  |
| ooty_town | train | western_ghats | – | +0.515 | +0.309 |  |

Exploratory: Spearman of the per-AOI model effect (full minus LORO gain) vs the extra distance to the LORO model's nearest training AOI = -0.03 (p 0.93, 9 AOIs).
