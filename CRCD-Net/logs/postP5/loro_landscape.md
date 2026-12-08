# LORO gap vs landscape similarity (exploratory, post hoc)

Question: does land-cover similarity to the training AOIs explain the per-AOI LORO model effect?  
Predictor: delta_sim = s_full - s_loro (histogram intersection of DW class mixes; see module docstring).  
Model effect = full-model gain minus LORO-model gain over the Gaussian fill, same pixels (dB PSNR, from `loro_gap_<full>.json`). Train + val only; the test split is not read. 10 AOIs: |rho| > ~0.65 is needed for p < 0.05.

| AOI | group | region | water | nearest (full model) | s_full | nearest (LORO model) | s_loro | delta_sim | effect fullA_s0 | effect fullA_s1 | effect fullA_s2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| telangana_rural | val | east_coast | 0.00 | chimakurthy_quarry | 0.90 | chennai_oragadam | 0.63 | +0.27 | +0.35 | +0.30 | +0.35 |
| godavari_delta | selection | east_coast | 0.08 | chimakurthy_quarry | 0.90 | chennai_oragadam | 0.68 | +0.22 | +0.22 | +0.32 | +0.12 |
| kolar_town | selection | deccan_south | 0.01 | ooty_town | 0.90 | chennai_oragadam | 0.77 | +0.14 | +0.24 | +0.32 | +0.18 |
| mandya_city | val | deccan_south | 0.02 | bengaluru_sarjapur | 0.87 | thanjavur_city | 0.81 | +0.05 | -0.06 | +0.30 | +0.06 |
| jaisalmer_desert_town | selection | northwest | 0.00 | ludhiana_city | 0.66 | bengaluru_sarjapur | 0.64 | +0.02 | +0.46 | +0.47 | +0.58 |
| nagarjuna_sagar | val | east_coast | 0.60 | chilika_lagoon | 0.62 | custom_25p3333_55p2681 | 0.60 | +0.01 | +1.47 | +1.17 | +1.07 |
| madikeri_forest_town | val | western_ghats | 0.00 | bandipur_dry_forest | 0.74 | custom_18p6600_81p2000 | 0.73 | +0.01 | +0.02 | +0.10 | +0.01 |
| custom_25p1181_55p1333 | selection | gulf | 0.54 | custom_25p3333_55p2681 | 0.54 | chilika_lagoon | 0.54 | +0.00 | +0.10 | +0.00 | -0.05 |
| dubai_islands_v2 | val | gulf | 0.43 | custom_25p3333_55p2681 | 0.43 | chilika_lagoon | 0.43 | +0.00 | +0.27 | +0.14 | +0.20 |
| custom_18p6600_81p2000 | val | east_coast | 0.00 | nagarhole_forest | 0.99 | nagarhole_forest | 0.99 | +0.00 | +0.18 | +0.04 | +0.03 |

**Primary (fixed before computing): Spearman(model effect, delta_sim), expected > 0**

- fullA_s0: +0.23 (p 0.53, n 10)
- fullA_s1: +0.61 (p 0.06, n 10)
- fullA_s2: +0.41 (p 0.24, n 10)
- mean of seeds: +0.55 (p 0.10, n 10)

Sensitivity (mean of seeds):

- without nagarjuna_sagar: +0.65 (p 0.06, n 9)
- without dubai_islands_v2: +0.52 (p 0.15, n 9)

Secondary, descriptive (mean of seeds vs the AOI's own value):

- water: +0.17 (p 0.64, n 10)
- sim_full: +0.05 (p 0.89, n 10)
- sim_loro: -0.20 (p 0.58, n 10)

## Second measure: spectral distance (added after the class-mix result; post hoc on post hoc)

Predictor: delta_spec = d_loro - d_full (Euclidean distance between z-scored band medians VV, VH, B2, B3, B4, B8; post hoc on post hoc, see module docstring). Expected > 0.

| AOI | nearest (full model) | d_full | nearest (LORO model) | d_loro | delta_spec | mean effect |
|---|---|---|---|---|---|---|
| telangana_rural | chimakurthy_quarry | 0.63 | mandya_city | 0.96 | +0.34 | +0.34 |
| jaisalmer_desert_town | thar_dunes | 1.96 | dubai_islands_v2 | 2.11 | +0.15 | +0.51 |
| custom_25p1181_55p1333 | custom_11p0100_76p9505 | 0.88 | custom_11p0100_76p9505 | 0.88 | +0.00 | +0.02 |
| dubai_islands_v2 | thar_dunes | 1.87 | thar_dunes | 1.87 | +0.00 | +0.20 |
| godavari_delta | bandipur_dry_forest | 0.43 | bandipur_dry_forest | 0.43 | +0.00 | +0.22 |
| nagarjuna_sagar | bandipur_dry_forest | 1.03 | bandipur_dry_forest | 1.03 | +0.00 | +1.24 |
| kolar_town | thanjavur_city | 0.66 | thanjavur_city | 0.66 | +0.00 | +0.25 |
| mandya_city | thanjavur_city | 0.62 | thanjavur_city | 0.62 | +0.00 | +0.10 |
| madikeri_forest_town | custom_11p0104_76p6499 | 0.60 | custom_18p6600_81p2000 | 0.46 | -0.14 | +0.04 |
| custom_18p6600_81p2000 | custom_11p0104_76p6499 | 0.60 | madikeri_forest_town | 0.46 | -0.15 | +0.09 |

- fullA_s0: +0.58 (p 0.08, n 10)
- fullA_s1: +0.53 (p 0.11, n 10)
- fullA_s2: +0.64 (p 0.04, n 10)
- mean of seeds: +0.64 (p 0.04, n 10)
- without nagarjuna_sagar (mean of seeds): +0.75 (p 0.02, n 9)
- without dubai_islands_v2 (mean of seeds): +0.62 (p 0.07, n 9)
