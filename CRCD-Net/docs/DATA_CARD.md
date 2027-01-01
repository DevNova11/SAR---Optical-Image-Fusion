# Data card: CRCD-Net Sentinel-1/2 + Dynamic World AOI set (split v2)

> Companion to `docs/MODEL_CARD.md`. This card holds no model results: those are in `docs/MODEL_CARD.md` and `docs/claims.md`.
> Train and val counts come from file names, GeoTIFF headers and the Dynamic World label files. Test-AOI headers and labels were read only after Phase 5, on 2026-12-05, at the user's request (`tools/phase5_aoi_meta.py`, `results/test_meta.json`).

## 1. Summary
| field | value |
|---|---|
| what | Co-registered Sentinel-1 (VV, VH) and Sentinel-2 (B2, B3, B4, B8) composites, plus Dynamic World class probabilities, for 38 areas of interest (AOIs) in India and the UAE, at 2–7 dates each |
| files | `data/{aoi}_{date}_{S1,S2,DW}.tif`: 142 scenes (426 GeoTIFFs) |
| grid | per-AOI UTM zone (auto-detected), 10 m pixels. S1, S2 and DW share one exact grid (CRS, transform, shape). |
| AOI size | most AOIs ~4.4 km square (±0.02°). `custom_*` AOIs ~2 km (~203 × 203 px). `dubai_islands_v2` ~7 × 8 km (716 × 785 px). |
| split | `evaluation/splits.json` **v2**, by whole AOI (never by patch): **25 train / 6 val / 7 test**. Every split contains all 5 classes. |
| selection slice (P2) | `evaluation/fusion_selection.json`: 4 train AOIs (14 scenes) used only for checkpoint and config selection |
| contract | `DATA_CONTRACT.md`. Band order `[VV, VH, B2, B3, B4, B8]`, float32, nodata −9999. S2 is reflectance 0–1, S1 is dB. |
| licence / terms | Copernicus Sentinel data (free, full and open). Dynamic World (CC-BY 4.0, Google / WRI). Accessed through Google Earth Engine. Check terms before redistributing. |

| split | AOIs | scenes | complete S1+S2+DW |
|---|---|---|---|
| train | 25 (21 for P2 training + 4 selection) | 92 | 92 |
| val | 6 | 24 | 24 |
| test (frozen) | 7 | 26 (counted by name) | 26 |

## 2. How it was made (`gee_data_collection.py`, `pull_training_aois.py`, `semantics/dw_labels.py`)
- **Sentinel-2:** `COPERNICUS/S2_SR_HARMONIZED`, ±45 days around the requested date, scenes with `CLOUDY_PIXEL_PERCENTAGE` < 40.
  - Each scene is masked with s2cloudless (`COPERNICUS/S2_CLOUD_PROBABILITY`) and the SCL shadow/cirrus classes, then a median composite is taken.
  - Bands are B2, B3, B4 and B8.
- **Sentinel-1:** `COPERNICUS/S1_GRD` IW, VV + VH, from the same window.
  - One orbit pass is used (whichever has more scenes), to avoid mixing geometries.
  - 7×7 focal-mean speckle filter in linear units, then a median composite in dB.
- **Dynamic World:** `GOOGLE/DYNAMICWORLD/V1`.
  - The nearest scene to the date that has at least half the AOI valid.
  - The 9 class probabilities are stored as uint8 (prob × 200, nodata 255) and nearest-resampled onto the exact S2 grid.
- **Merged classes:** Forest = trees + shrub_and_scrub; Agriculture = grass + crops + flooded_vegetation; Urban = built; Bare Land = bare + snow_and_ice; Water = water.
  - Merged probabilities are **summed**.
  - A pixel is ignored when its merged top probability is < 0.5.
- **Dates:** mostly dry season (Jan–Mar), about 2 years apart (2016–2025). Some AOIs have monsoon or other-season dates, e.g. 2018-06, 2020-10, 2021-08.
- **AOI choice:**
  - The 15 original AOIs were demo and known-story sites.
  - 8 rural AOIs were screened against ESA WorldCover (≥ 40 % of the intended class) before pulling.
  - `custom_*` AOIs were pulled through the dashboard's custom-AOI option (`dashboard/Home.py`), which names them by centre latitude/longitude.
  - City coordinates used as "farmland" came out 50–95 % built and were renamed `*_city` / `*_town`.

## 3. Labels are weak
Dynamic World is a **pretrained model**, not human ground truth. Every land-cover or change number in this project measures **agreement with DW**. DW itself errs, especially on:
- bare vs built in desert cities;
- seasonal agriculture vs grass;
- shallow or turbid water.

## 4. Known issues (stated honestly)
1. **Spatial overlap between splits (found 2026-11-24; test checked from its headers on 2026-12-05).** Train/val overlaps were verified from the GeoTIFF header bounds. Test footprints were read from their S2 headers only after Phase 5, at the user's request (`tools/phase5_aoi_meta.py`, `results/test_meta.json`).

   | AOI (split) | overlaps | share of the first AOI's footprint |
   |---|---|---|
   | `custom_25p2900_55p3400` (train) | `dubai_islands_v2` (val) | **91 %** (= 7 % of Dubai) |
   | `custom_25p3333_55p2681` (train) | `dubai_islands_v2` (val) | 6 % |
   | `custom_25p2986_55p3123` (**test**) | `dubai_islands_v2` (val) | **100 %**: the same centre (25.2985–25.2986 N, 55.3123 E), a ~2 km crop of the 7 × 8 km val AOI |
   | `bailadila_mining_test` (**test**) | `custom_18p6600_81p2000` (val) | **14 %**: the same centre; the ~2 km val AOI lies wholly inside the ~5.4 km test AOI, and 2 of their 4 dates are identical (2018-02-01, 2023-02-01). Found 2026-12-05, after Phase 5 |
   | `custom_11p0100_76p9505` (train) | `custom_11p0104_76p9499` (train) | 94 % (the same Coimbatore scene twice; not a cross-split leak) |

   - The test crop's dates (2017-02, 2022-02) differ from val's (2016-02, 2018-06, 2020-10, 2023-02). So it is the same ground, not the same pixels.
   - Train `custom_25p2900_55p3400` shares the 2017-02-01 date with the test crop, but their footprints do not overlap (about 3 km apart).
   - Consequences:
     - the Dubai val numbers are not independent of training;
     - the Dubai test AOI is not independent of val;
     - part of the Bailadila test AOI is val ground, on 2 of its 4 dates the same dates, so it is not independent of val either;
     - Bare Land on val is ~99 % Dubai.
   - Recommendation: report val and test with and without the Gulf AOIs. Stage D's LORO keeps all four Gulf AOIs in one `gulf` fold.
   - **All seven test footprints (header check, 2026-12-05):** apart from the two test rows above, no test AOI overlaps a train or val AOI or lies within 10 km of one (LORO's buffer). The Dubai crop is also within 10 km of two train AOIs (`custom_25p2900_55p3400` 3 km, `custom_25p3333_55p2681` 6 km, centre to centre).
   - Centre distance to the nearest train AOI: Dubai crop 3 km, `custom_12p9532_80p1416` 26 km (`chennai_oragadam`), `krs_reservoir` 62 km, `bailadila_mining_test` 241 km, `hyderabad_outskirts` 245 km, `kutch_flats` 353 km, `parbhani_rural` 489 km. Val by the same method: Dubai 3 km, the other five 61–259 km. So test is not closer to training than val.
   - Phase 5's pre-registered sensitivity analysis dropped only the Dubai crop. Results without Bailadila, and without both, are post hoc (`docs/claims.md`, section P.1).
2. **High-nodata scene:** `custom_11p0104_76p6499`, 2021-08-20 (train). Its S1/S2 pair is 89 % nodata, which fails `validate_export.py`'s 60 % gate. It was used as exported. `run_all.py` reports it as a warning.
3. **Class imbalance:** Bare Land is rare in train (7 % of labelled pixels) and concentrated in one val AOI. Val is much wetter and barer than train: Water 25 % vs 8 %, Bare Land 14 % vs 7 % (table in section 6). Test (counted 2026-12-05, after Phase 5) is the most forested split: Forest 52 %, 59 % of it in Bailadila. Its Bare Land (7 %) is 74 % `kutch_flats` and 22 % the Dubai crop, and its Water (14 %) is 93 % `krs_reservoir`. In `kutch_flats` 55 % of pixels are ignored (DW top probability < 0.5).
4. **Re-export is not bit-stable:** GEE collections are reprocessed over time. The exported `data/` is the frozen input of record.
5. **Synthetic clouds:** evaluation hides pixels of cloud-free composites. The data set has no real cloud or shadow labels. Real cloudy scenes were fetched beside it (section 8).
6. **An empty frame around every scene (found 2026-12-29).** Where the resampled picture does not reach the edge of its grid, the export holds exact zeros in every band of both sensors instead of −9999, a few pixels wide.
   - The 116 train and val scenes: 1.5 % of the valid pixels on average, at most 13.7 % (`custom_11p0104_76p6499` 2021-08-20); val 1.2 %, at most 2.5 %. The test scenes were not checked; the same export code made them.
   - The study's valid mask counts the frame as ground, in training and in scoring. On val this does not make the headline gain: at 25 % cloud it is +0.66 to +0.68 dB with the frame as missing data, against +0.67 to +0.72 as scored (`docs/experiments.md`, section N).
   - `utils/frame.py` finds the frame. The web app and the Streamlit dashboard leave it out; the study's scripts do not, so that the registered results can be reproduced.

## 5. AOI list
- **Train (25):** anantapur_city, bandipur_dry_forest, bengaluru_sarjapur, cauvery_rural, chennai_oragadam, chilika_lagoon, chimakurthy_quarry, custom_11p0100_76p9505, custom_11p0104_76p6499, custom_11p0104_76p9499, custom_12p7400_77p8300, custom_25p1181_55p1333 *(selection)*, custom_25p2900_55p3400, custom_25p3333_55p2681, godavari_delta *(selection)*, guntur_city, jaisalmer_desert_town *(selection)*, kolar_town *(selection)*, ludhiana_city, nagarhole_forest, ooty_town, punjab_rural, sandur_mining, thanjavur_city, thar_dunes.
- **Val (6):** custom_18p6600_81p2000, dubai_islands_v2, madikeri_forest_town, mandya_city, nagarjuna_sagar, telangana_rural.
- **Test (7, used once in Phase 5 on 2026-12-02):** bailadila_mining_test, custom_12p9532_80p1416, custom_25p2986_55p3123, hyderabad_outskirts, krs_reservoir, kutch_flats, parbhani_rural.
- **LORO regions (Stage D, train + val only):** deccan_south, east_coast, gulf, northwest, tn_coast, western_ghats (`evaluation/folds/`).

## 6. Statistics
From `evaluation/folds/aoi_meta.json` (Stage D; train + val only, all dates, DW merged top probability ≥ 0.5). The test column is from `results/test_meta.json` (same rules; computed once on 2026-12-05, after Phase 5, at the user's request).

| quantity | train (25 AOIs) | of which P2 training (21 AOIs, selection slice removed) | val (6 AOIs) | test (7 AOIs) |
|---|---|---|---|---|
| scenes (AOI × date, by file name) | 92 | 78 (`experiments.md` records 77 loaded for P2 training) | 24 | 26 |
| labelled pixels (DW top p ≥ 0.5) | 11.05 M | 9.73 M | 3.76 M | 3.30 M |
| class fractions F / A / U / B / W | 0.30 / 0.17 / 0.37 / 0.07 / 0.08 | 0.30 / 0.17 / 0.37 / 0.07 / 0.09 | 0.27 / 0.09 / 0.25 / 0.14 / 0.25 | 0.52 / 0.15 / 0.12 / 0.07 / 0.14 |
| ignored-pixel fraction | not stored (`aoi_meta.json` keeps labelled counts only) | | | 0.26 (by AOI 0.03 to 0.55; `kutch_flats` highest) |

## 7. The 100 squares drawn by lot (not part of the split; 2026-12-30)
Drawn, fetched and used after the study (`docs/experiments.md`, section AC). They change nothing above: the split, the study's models and its one test run do not know them.

| field | value |
|---|---|
| what | the same three exports, by the same code, for 100 squares over South Asia (78) and Arabia (22), two dates each: 200 scenes, 600 GeoTIFFs, 0.96 GB |
| files | `data/more/more_<lat>_<lon>_<date>_{S1,S2,DW}.tif`, git-ignored; the list with each square's role, main cover and dates is `evaluation/more_sites.json` |
| how drawn | `data_tools/more_sites.py`, seed 2026: random points of each class on ESA WorldCover, kept where that class is the largest in the square (35 to 90% of it) and the square lies at least 25 km from every site of the study and 50 km from every other square |
| size | ±0.02°, about 4.4 km square (444 to 453 × 380 to 444 pixels) |
| roles | 75 *learn* (farmland 19, bare ground 19, water 14, forest 12, built-up 11), 25 *fresh* (5 of each), for one last comparison |
| sure pixels F / A / U / B / W | learn 0.23 / 0.15 / 0.13 / 0.31 / 0.18, fresh 0.29 / 0.16 / 0.12 / 0.28 / 0.16 |
| dates | one from December to mid-March, one from April to November (2018 to 2025; at 96 squares from different years) |

- **What they have been used for.** The fills were scored on all 100 (AC.1), the web app's classifier on the 75 *learn* squares (AC.1). The *learn* squares were then trained on, for a classifier that was not adopted (AC.2), and the settings of the curved fit were chosen on them and on the 25 training sites (AD.1). The 25 *fresh* squares served once more, as the last check of that fit (AD.2). No classifier has read them yet.
- **They have no place names.** A name is its coordinates; nobody has looked up what lies there.
- **Labels are as weak as before**: Dynamic World again, and it is unsure of 28% of the visible pixels (41% in farmland squares).
- **Two dates only.** A fill from other dates has one image to go on, from another season. Most of the study's training and validation sites (24 of 31) offer three. At three squares the two dates are 90 days or less apart and share photos; there one does not fill the other.

## 8. Real cloudy scenes (not part of the split's scenes; 2026-12-07 and 2026-12-30)
Single acquisitions with their own clouds, each with a clear image a few days away to check against ([guide](real_clouds.md)). No network or classifier has learned from them.

| field | validation sites | training sites |
|---|---|---|
| scenes | 24 at 6 sites | 92 at 23 sites |
| fetched | 2026-12-07 | 2026-12-30, with the user's word |
| files | `data/real_clouds/` (191 MB) | `data/real_clouds_train/` (504 MB); the list is `evaluation/real_clouds_train.json` |
| hidden by the mask | 47% on average | 50% on average, 35 to 67% |
| days to the clear image | 2, 5 or 10 | 2 or 5 |
| masks over a cloud one can see | 17 of 24 | 64 of 92 |
| with Dynamic World labels | 22 | 88 |

- **Chosen by one rule, not by hand** (`data_tools/real_cloud_export.py`): 2018 to 2024, 20 to 80% under cloud or shadow, a clear image (at most 2%) within 15 days, radar within 12, the shortest gap first, then the cover nearest to 50%, at least 20 days apart, at most 4 a site.
- **Two training sites are left out**: `custom_11p0104_76p9499` is 94% the same ground as `custom_11p0100_76p9505`, and `custom_25p2900_55p3400` lies 91% inside the validation site in Dubai.
- **A mask is not a cloud.** In 3 of 10 scenes the image under the mask is hardly another one than on the clear day (less than 0.05 apart in the blue band): thin haze at most, or a wrong mask. In `chilika_lagoon` 2021-01-27 it is the other way round: all is white and half of it is masked.
- Like all images here, they are never in git.
