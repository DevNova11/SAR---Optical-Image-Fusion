# Real clouds and shadows: export and evaluation

Status (2026-12-08): **val has been exported and evaluated once (rc1).** The export ran 2026-12-07 21:54–22:07 from your Earth Engine project: 6 val AOIs, 24 masks and 24 cloudy/clear pairs (46 of 48 files; the 2 failures are Dynamic World labels for two `madikeri_forest_town` pairs). The evaluation ran 22:09–23:10.
- Results: `docs/experiments.md` ("real clouds on val, rc1") and `docs/claims.md` section R.
- The Stage A gain over the Gaussian fill holds on real cloudy scenes (+0.66 to +0.72 dB, real ×3) and under real mask shapes (+0.71 to +0.81 dB).
- Train AOIs were not exported then; that came on 2026-12-30 (next paragraph). The test split stays untouched.

Status (2026-12-30): **the training sites have been exported too**, 92 cloudy/clear pairs at 23 sites, 18:04 to 18:10 with eight sites at a time (504 MB; 4 pairs without Dynamic World labels). They went to a folder of their own, `data/real_clouds_train/`, so that everything that reads the 24 validation pairs stays as it is. They serve one test, the fill from other dates under real clouds at more places (`docs/experiments.md`, section AF). The same scenes can be fetched again from the list in the repository:

```powershell
python -I -u data_tools/real_cloud_export.py --from-plan evaluation/real_clouds_train.json --pairs-only --out-dir data/real_clouds_train --jobs 8
```

Result (2027-01-01): at these 23 sites the fill from other dates gains +3.97 dB over the Gaussian fill, ahead on 88 of 92 scenes (real), and the study's network, trained without the region, +0.31 dB (suggestive). The land-cover map after the fill beats the map with the gap left open by +0.263 and +0.255 mIoU (real). All of it is in `docs/experiments.md`, AF.2, and `docs/claims.md`, section AA.

Status (2026-11-24, kept for the record): the tooling is built and tested. You run the export yourself, with your own GEE project.

| file | role |
|---|---|
| `data_tools/real_cloud_export.py` | GEE export of real cloud/shadow masks and cloudy/clear pairs (train + val AOIs only) |
| `evaluation/real_cloud_eval.py` | fusion fills and land-cover pipelines under real masks; output readable by `evaluation/stats.py` |
| `tests/test_real_cloud.py` | a mocked `ee` for the planner, a fake `geemap` for the grid resampling, synthetic GeoTIFFs for the evaluation (10 s) |

Live areas (2026-12-21): the web app's Any area page can run the same scan, pair rules and export for an area it
has pulled (`backend/web/live.py` `find_real_pairs`, which calls this tool's `scan_candidates`, `plan_dates` and
`run_export`). Those pairs go to `data/live/real_clouds/`, never to `data/real_clouds/`, and are outside the study:
nothing computed on them is evidence. The CLI and its train/val-only planner are unchanged.

## Why it matters

Apart from this evaluation, every CRCD-Net number hides **synthetic** rectangles or blobs on **cloud-free** ±45-day composites.
`README.md`, `paper/limitations.md` and the model card all name this as the main gap. Real clouds differ in four ways:

1. **Shape.** Real clouds are fragmented, with soft edges and buffered cloud shadows, not clean rectangles.
2. **Mask errors.** Thin cirrus, haze and missed cloud edges stay in the "visible" optical, and they reach the
   Gaussian fill, the fusion context prior and the cloud-aware classifier.
3. **Shadows.** Cloud shadows darken pixels next to clouds. Our synthetic setup never contains a shadow.
4. **No perfect target.** The truth under a real cloud is unknown. The closest substitute is a clear acquisition
   a few days away.

Reviewers will ask two questions. Does the ~0.4 dB fusion-over-Gaussian gain survive real masks? Does the result
"no fill + cloud-aware classifier is as good as filling" still hold? This tooling answers both, on val, without
touching test.

## What the export writes (`data/real_clouds/`, new folder; nothing in `data/` itself changes)

| path | content |
|---|---|
| `masks/{aoi}_{t}_CLOUD.tif` | uint8, nodata 255. Bands: `cloud_prob` (s2cloudless 0–100), `cloud` (prob ≥ 40 or SCL cirrus: the main pipeline's own rule), `shadow` (clouds projected up to 2 km along the solar azimuth over dark-NIR non-water pixels, plus SCL shadow), `hide` (cloud ∪ shadow, opened and buffered 50 m: **the realistic hide mask**), `scl` |
| `pairs/{aoi}_{t}_S2.tif` | the cloudy S2 SR scene at t (20–80 % AOI cover). B2/B3/B4/B8 reflectance, **not** cloud-masked |
| `pairs/{aoi}_{t}_S2REF.tif` | nearest clear S2 SR within ±15 d (cover ≤ 2 %), its own residual cloud set to NODATA. This is the reference |
| `pairs/{aoi}_{t}_S1.tif` | S1 GRD near t: `build_s1_composite` (IW, one pass, median, 7×7 speckle filter, dB) over ±6 d (±12 d if empty; for the web app's newest image ±24 d if that is empty too) |
| `pairs/{aoi}_{t}_DW.tif` | Dynamic World at t_ref (labels), in `semantics/dw_labels.py`'s format |
| `plan.json`, `manifest.json` | scene ids, cover/shadow fractions, the time gap, S1 dates, status of each file |
| `near/{aoi}_{date}_S2.tif`, `near/{aoi}_{date}_CLOUD.tif` | only for the web app's search for the newest image (Any area; `data/live/real_clouds/`): up to four images of the ten days to either side, with their own cloud masks. They go into the multi-date fill, a clear one too, so such a scene has no `S2REF` and is not scored |

Everything uses the same conventions as the existing exports (`DATA_CONTRACT.md`): band order, float32,
`NODATA = -9999`, 10 m. Every raster is resampled (nearest) onto the **exact grid of the AOI's existing**
`data/{aoi}_{date}_S2.tif`, so:

- masks transplant pixel for pixel;
- `validate_export.py` passes;
- the existing loaders read the pairs unchanged: `fusion.train_fusion.load_store("data/real_clouds/pairs", aois)`
  and `load_dw_labels(aoi, t, "data/real_clouds/pairs")`.

Test AOIs are refused before any file or GEE call, with no override.

## How to run the export (you, with your GEE project)

The script never calls `ee.Authenticate()`. Authenticate once yourself if you have not already
(`earthengine authenticate`). It uses `gee_data_collection.EE_PROJECT` unless you pass `--project`.

```powershell
python -I data_tools/real_cloud_export.py --dry-run --offline
```
No GEE call. Prints the AOIs, grids, and upper bounds for size and time.

```powershell
python -I data_tools/real_cloud_export.py --dry-run --splits val --plan-out data/real_clouds/plan_val.json
```
GEE metadata only: cover statistics per image, S1 availability. Prints the exact dates and gaps. Exports nothing.

```powershell
python -I data_tools/real_cloud_export.py --from-plan data/real_clouds/plan_val.json
```
Exports exactly the reviewed val plan.

```powershell
python -I data_tools/real_cloud_export.py --splits train
```
Train masks and pairs, two a site. (The 92 pairs of 2026-12-30 are four a site; the command is at the top.)

It is resumable: existing files are skipped, failures are logged in `manifest.json`, and the loop keeps going.
Useful knobs:

- `--max-pairs-val`, `--max-masks-val` (defaults 4 and 8; for train, 2 and 4);
- `--start` / `--end` (default 2018–2024);
- `--cover-lo` / `--cover-hi`, `--ref-window-days`, `--s1-window-days`;
- `--masks-only`, `--pairs-only`;
- `--jobs`: sites planned and fetched at a time (default 1).

### Expected size and time (from the offline dry run; upper bounds)

| scope | AOIs | masks | pairs | downloads | uncompressed | time at 15 s/download + scan |
|---|---|---|---|---|---|---|
| val | 6 | ≤ 48 | ≤ 24 | 144 | ≤ 310 MB | ~45 min |
| train | 25 | ≤ 100 | ≤ 50 | 300 | ≤ 420 MB | ~1.8 h |
| total | 31 | ≤ 148 | ≤ 74 | 444 | ≤ 731 MB | ~2.5 h |

- **Disk.** Files are written with deflate, so expect roughly 0.3–0.5 GB on disk in total.
  `dubai_islands_v2` (716×785 px) alone is ~40 % of the val volume.
- **Run time.** The real run is usually shorter, because the counts above are caps.
- **Yield.** Expect fewer pairs than the caps. A pair needs a 20–80 % cloudy date with a ≤ 2 % clear date within
  ±15 d. That is common around the monsoon edges (Jun and Oct–Nov) and in coastal AOIs. It is rare over Thar or
  Dubai, which are seldom partly cloudy. The online dry run shows the real yield; check it before exporting.
- **Scan cost.** Each AOI-year costs one small GEE request: 7 per AOI by default.

## How to evaluate (CPU; run when the program frees the machine)

```powershell
python -I -u evaluation/real_cloud_eval.py --mode both --name rc1 --fusion fusion/weights/exp/p2_crcdnet_s0.pt fusion/weights/exp/p2_crcdnet_s1.pt fusion/weights/exp/p2_crcdnet_s2.pt fusion/weights/exp/p2_crcdnet_s3.pt --clf semantics/weights/exp/c01_p2_saropt_s0.pt semantics/weights/exp/c01_p2_saropt_s1.pt semantics/weights/exp/c01_p2_saropt_s2.pt --draws 2 --threads 4
```

### `--mode pairs`: real cloudy input

- **Input:** the cloudy scene at t with its real mask, plus S1 near t.
- **Target:** the clear acquisition at t_ref. **Labels:** Dynamic World at t_ref. Level name: `real`.
- **Caveat** (printed in every output): the target is a different acquisition. Real change, phenology,
  illumination and haze between t and t_ref count as error for every method, so absolute PSNR is lower than on
  synthetic masks. Compare methods, not absolute numbers.
- Each row carries `gap_days`, and each level reports `by_gap`.
- `visible_floor` compares the cloudy scene's own clear pixels with the reference. Fills cannot be judged much
  beyond that floor.

### `--mode transplant`: real mask shapes on the existing clear val scenes

- Masks come from the same AOI when available, else from any train/val AOI, mirrored and cropped to fit.
- **Target:** the true clear optical, with no time gap. Level names: `transplant`, plus `transplant_d1` …
  with `--draws`.
- This isolates the effect of mask **shape**. The hidden pixels are still clean: no haze, no real shadow darkening.

### Pipelines (both modes)

These mirror `evaluation/landcover_benchmark.py`:

- `gaussian | ...`
- `fusion:<cfg> | ...`
- `nofill | trained:<clf>` (the cloud-aware classifier, optical marked missing)
- `true | ...` (upper bound)

Each is run with the rule classifier and with each trained classifier. In pairs mode every masked input pixel is
replaced before classification, so cloud values never reach a classifier as "visible" optical. A test checks this.

### Outputs

Default folder: `logs/real_clouds/`, or `results/real_clouds/` for test. Both formats are readable by
`evaluation/stats.py`.

- `realcloud_eval_<mode>_<name>_<fusion>_<split>.json/.md` uses the `fusion/eval_fusion.py` format, one file per
  fusion checkpoint. Per-scene rows hold `aoi`, `date`, `level`, the model, gaussian and mean fills with
  PSNR/SSIM/RMSE/SAM, and `downstream_cm`.
- `realcloud_benchmark_<mode>_<name>_<split>.json/.md` uses the landcover-benchmark format (`{"raw", "aggregate"}`).
  Per-scene rows hold 5×5 `hidden` and `whole` confusion matrices for each pipeline.

```powershell
python -I evaluation/stats.py logs/real_clouds/realcloud_benchmark_pairs_rc1_val.json logs/real_clouds/realcloud_eval_pairs_rc1_p2_crcdnet_s0_val.json --level real
```

```powershell
python -I evaluation/stats.py logs/real_clouds/realcloud_benchmark_transplant_rc1_val.json --level transplant
```

### Split guard

`--split val` is the default, and `select` (the P2 slice) is also allowed. `--split test` refuses without
`--phase5-confirmed`, before any file is opened. Masks are only ever read from train/val AOIs, and test AOIs are
never exported.

### Cost and check

- **Cost:** a smoke run on one real val scene took 17 s for both modes, 1 fusion checkpoint, 1 classifier and
  2 threads (model loading included).
- **Full val estimate:** with 4 fusion seeds, 3 classifier seeds and `--draws 2`, about 72 scene-mask items ×
  ~20 s, so roughly **0.5 h at 4 threads**.
- **Check:** with the reference set to the same clear scene, pairs-mode and transplant-mode numbers matched
  exactly. That shows no cloud pixel leaks into the fills.

## How it plugs into the main program

These jobs were proposed on 2026-11-24 and never queued: the evaluation was run by hand on 2026-12-07, with the Stage A
winner added, and its statistics are in `logs/real_clouds/stats/` (`rc1_pairs_*`, `rc1_transplant_*`), not under the
names below. The proposal is kept as it was written. **They are not added**: `program/` and `program/jobs.jsonl` were not touched. Queue them
after the val export exists and after the Stage A/B checkpoints below exist. The checkpoint names are the ones the
queued `bench_stageB` job uses. On 2026-11-24 only `p2_crcdnet_s0` and `s1` existed; s2 and s3 were still in
training. Until all four exist, list the seeds that do, swap in the Stage A winner, or use
`fusion/weights/exp/p2_unet_full_s0.pt`, which is what the smoke test used.

```python
from program.jobs import PY, add

FUSION = [f"fusion/weights/exp/p2_crcdnet_s{s}.pt" for s in range(4)]
CLF = [f"semantics/weights/exp/c01_p2_saropt_s{s}.pt" for s in range(3)]
add("realcloud_rc1", "RC",
    PY + ["evaluation/real_cloud_eval.py", "--mode", "both", "--name", "rc1", "--fusion", *FUSION,
          "--clf", *CLF, "--draws", "2", "--threads", "4"],
    done="logs/real_clouds/realcloud_benchmark_transplant_rc1_val.json", max_hours=2,
    note="real-cloud eval (docs/real_clouds.md); needs data/real_clouds/ from data_tools/real_cloud_export.py")
add("realcloud_rc1_stats_real", "RC",
    PY + ["evaluation/stats.py", "logs/real_clouds/realcloud_benchmark_pairs_rc1_val.json",
          "logs/real_clouds/realcloud_eval_pairs_rc1_p2_crcdnet_s0_val.json", "--level", "real",
          "--json-out", "logs/real_clouds/stats_rc1_real.json"],
    done="logs/real_clouds/stats_rc1_real.json", max_hours=0.2)
add("realcloud_rc1_stats_transplant", "RC",
    PY + ["evaluation/stats.py", "logs/real_clouds/realcloud_benchmark_transplant_rc1_val.json",
          "--level", "transplant", "--json-out", "logs/real_clouds/stats_rc1_transplant.json"],
    done="logs/real_clouds/stats_rc1_transplant.json", max_hours=0.2)
add("RC_barrier", "RC", barrier=True, note="real-cloud results: agent writes the summary into docs/real_clouds.md")
```

`--mode both` skips pairs cleanly when none were exported, and the transplant file is the `done` marker. Drop the
`stats_real` job if the export found no pairs.

### How to read the result

- **Fusion gain survives.** If fusion beats Gaussian under `transplant` and `real`, report it as "holds under real
  cloud geometry and real cloudy inputs". Give the sign-flip p as well: with 6 val AOIs, Holm can rarely pass.
- **Fusion gain gone.** If it disappears, the synthetic-mask gain is a mask-shape artefact. `by_cover`, the
  shadow share and the per-class table show where.
- **Downstream.** For the `nofill vs gaussian` and `nofill vs fusion` contrasts, the expectation set by the
  synthetic runs is "no-fill ≥ fill". Real masks with residual haze are the case most likely to change that.

## Limits to state alongside any result

- **Masks are model output.** s2cloudless plus a geometric shadow projection is not ground truth. Missed haze stays
  "visible"; that is part of the realism. Over-masking bright urban or desert pixels is possible, and the `scl` band
  and `cloud_prob` allow a check. It happens: in 7 of the 24 validation scenes and 28 of the 92 training scenes the image
  under the mask is hardly another one than on the clear day (`docs/experiments.md`, AF.1).
- **Domain shift.** S2 here is a single acquisition and S1 a 1–3 scene median. The models were trained on ±45-day
  medians.
- **Labels and target.** Pair labels are Dynamic World at t_ref, which are weak labels. The ±15-day gap is real
  noise on the target.
- **SAM floor.** `fusion.metrics.sam` gives ~2° even for identical images on scenes with all-zero-reflectance
  pixels. telangana_rural 2018 has 4,292 such valid pixels, and each scores 90°. This affects every SAM number in
  the project, not just these.
- **Few AOIs.** Val has 6 AOIs, so the AOI-level tests have little power (see `evaluation/stats.py` RULE).

## Summary (10 lines)

1. CRCD-Net has only been evaluated on synthetic clouds over cloud-free composites; this closes that gap on val.
2. `data_tools/real_cloud_export.py` exports real s2cloudless cloud + projected-shadow masks for train/val AOIs.
3. It also exports cloudy/clear pairs: cloudy S2 at t, nearest clear S2 within ±15 d, S1 near t, DW at t_ref.
4. All rasters sit on each AOI's existing grid and contract, so the existing loaders and validator read them.
5. You run it with your own GEE project; `--dry-run --offline` gives ≤731 MB / ~2.5 h (val alone ≤310 MB / ~45 min).
6. `evaluation/real_cloud_eval.py` scores Gaussian, fusion, no-fill and true-optical pipelines under real masks.
7. Pairs mode uses the near-date clear scene as target and reports the time gap and a visible-pixel noise floor.
8. Transplant mode puts real mask shapes on the clear val scenes, with no time gap.
9. Outputs mirror eval_fusion / landcover_benchmark, so `evaluation/stats.py` reads them (`--level real|transplant`).
10. Test AOIs are never exported, and `--split test` refuses without `--phase5-confirmed`; jobs are proposed above, not queued.
