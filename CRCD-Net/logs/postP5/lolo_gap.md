# Leave-one-landscape-out vs leave-one-region-out, same pixels (post hoc, train + val only)

Level headline_25, 38 target scenes. Fill quality on synthetic clouds over cloud-free scenes, not ground truth. Positive LORO − LOLO = the model that never saw the landscape type does worse than the one that never saw the region.

AOI-cluster bootstrap: 10000 draws, seed 0; claims with fewer than 3 target AOIs are 'insufficient' (no test). Inputs: 51 eval files (listed in the JSON).

## Primary family (size-matched folds)

| claim (A vs B) | diff A−B | AOI 95% CI | AOIs | verdict |
|---|---|---|---|---|
| LORO model vs LOLO model, same pixels @ size-matched folds (forest + water + agriculture) [psnr] | +0.167 | [-0.025, +0.357] | 7 | **noise** |
| full model vs LOLO model, same pixels @ size-matched folds (forest + water + agriculture) [psnr] | +0.381 | [+0.154, +0.645] | 7 | **real** |
| full model vs LORO model, same pixels @ size-matched folds (forest + water + agriculture) [psnr] (reference: claims Q) | +0.214 | [+0.102, +0.339] | 7 | **real** |

## By landscape type

| claim (A vs B) | diff A−B | AOI 95% CI | AOIs | verdict |
|---|---|---|---|---|
| LORO model vs LOLO model, same pixels @ forest [psnr] | +0.083 | [-0.120, +0.314] | 3 | **noise** |
| LORO model vs LOLO model, same pixels @ water [psnr] | +0.395 | [+0.080, +0.545] | 3 | **real** |
| LORO model vs LOLO model, same pixels @ agriculture [psnr] | -0.153 | [-0.153, -0.153] | 1 | **insufficient** |
| LORO model vs LOLO model, same pixels @ urban (NOT size-matched: 13 training AOIs) [psnr] | +0.098 | [-0.550, +0.428] | 3 | **noise** |

## Per AOI (gain over the Gaussian fill, dB; seed means)

| AOI | type | region | scenes | full | LORO | LOLO | LORO − LOLO | seeds (full / LORO / LOLO) |
|---|---|---|---|---|---|---|---|---|
| custom_18p6600_81p2000 | forest | east_coast | 4 | +0.69 | +0.56 | +0.24 | +0.31 | 3 / 3 / 3 |
| godavari_delta | forest | east_coast | 4 | +0.33 | +0.11 | +0.06 | +0.06 | 3 / 3 / 3 |
| madikeri_forest_town | forest | western_ghats | 4 | +0.43 | +0.37 | +0.49 | -0.12 | 3 / 3 / 3 |
| nagarjuna_sagar | water | east_coast | 4 | +1.82 | +1.32 | +0.77 | +0.55 | 3 / 3 / 3 |
| custom_25p1181_55p1333 | water | gulf | 2 | +0.73 | +0.64 | +0.56 | +0.08 | 3 / 3 / 3 |
| dubai_islands_v2 | water | gulf | 4 | +0.47 | +0.40 | -0.00 | +0.40 | 3 / 3 / 3 |
| telangana_rural | agriculture | east_coast | 4 | +0.69 | +0.33 | +0.48 | -0.15 | 3 / 3 / 3 |
| kolar_town | urban | deccan_south | 4 | +0.82 | +0.63 | +0.21 | +0.42 | 3 / 3 / 3 |
| mandya_city | urban | deccan_south | 4 | +0.36 | +0.39 | -0.04 | +0.43 | 3 / 3 / 3 |
| jaisalmer_desert_town | urban | northwest | 4 | +0.54 | -0.05 | +0.50 | -0.55 | 3 / 3 / 3 |
