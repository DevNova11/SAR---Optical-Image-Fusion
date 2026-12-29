# Reproducing CRCD-Net: from the GEE export to the final tables

Every command runs from the `CRCD-Net/` folder. Use `python -I` (isolated mode, as the program does).
The runtimes are for the machine in `docs/environment.md`: an Intel Core Ultra 9 185H (16 cores), CPU only, one job at a time.
They come from `python -I run_all.py --dry-run` on 2026-11-24:
- measured where a job has finished;
- otherwise taken from the planners' own projections or similar finished jobs (see the "source" column).

## Overview
| step | command | runtime here |
|---|---|---|
| 0 | install: `python -m pip install -r requirements-lock.txt` | ~10 min (download) |
| 1 | GEE export (optional if `data/` is archived) | hours, network-bound (142 scenes × 3 files) |
| 2 | data + label checks: `python -I run_all.py --steps checks` | ~15 s (train/val only) |
| 3 | dry run: `python -I run_all.py --dry-run` | ~2 s |
| 4 | the program: `python -I run_all.py` (stops at each barrier) or `--keep-going` | **~150 CPU h left as of 24 Nov (~6–7 days)**; ~155 h from scratch |
| 5 | Stage E statistics: `evaluation/stats.py` | minutes |
| 6 | Stage F tables and figures: `python -I make_figures.py` | ~1–3 min |
| 7 | Phase 5 (test, once, after sign-off): `python -I run_all.py --stage P5 --phase5-confirmed` | ~3.8 h (14 jobs in `docs/final_protocol.md`) |
| 8 | post hoc analyses after Phase 5, train + val only (section 8) | ~1 h of inference; ~3.7 h for the seed-1 LORO check |

Per-stage CPU hours, as estimated by the dry run:

| stage | jobs | what | est. CPU h |
|---|---|---|---|
| P2 | 26 | post-hoc evals of e02–e06, 6 one-factor U-Net ablations, CRCDNet × 4 seeds (+ evals) | ~6 real compute (measured ~4.3 h for 17 jobs; p2_crcdnet_s0's logged 15.4 h includes laptop sleep) |
| A | 64 queued + ~59 projected | rung 0 (63 configs × 150 it) → rung 1 (top 16 × 600 it) → loss sweep (top 3 × 5 losses) → rung 2 (top 3 × 3 seeds + refinement head × 3, 1500 it) | ~67 |
| B | 40 | 9 classifier arms × 3 seeds, story checks, B0 benchmark + bare-land diagnosis, then the Stage B benchmark with calibration | ~21 |
| C | 1 decider + ~35 projected | change heads (2 bases × 3 seeds, ~4 h each), then per classifier group: selection-slice thresholds, val benchmark, held-out stories | ~38 |
| D | 31 | LORO: 6 folds × (classifier + fusion), stress tests, seed-ensemble uncertainty | ~22 |
| **total** | | | **~150 left** |

`python -I run_all.py --dry-run` prints the per-job table. `--brief` gives per-stage totals only, and `--json` gives machine-readable output.

## 0. Environment
```
python -m pip install -r requirements-lock.txt
python -I -m pytest -q tests/test_run_all.py
```
See `docs/environment.md` for versions, and the proposed diffs for `requirements.txt` and `environment.yml`.
Bit-identical numbers need the same torch/MKL build and CPU instruction set. Expect agreement to about 1e-5 elsewhere.

## 1. Export the data from Google Earth Engine (skip if you have the archived `data/`)
GEE collections are reprocessed over time, so a re-export is **not guaranteed to match** the files the program used. The archived `data/` folder is the input of record. Keep a copy, with its file list.

1. Authenticate once:
   ```
   python -c "import ee; ee.Authenticate()"
   ```
   The project ID is `gee_data_collection.EE_PROJECT`. A service account in Streamlit secrets also works.
2. S1 + S2 composites:
   - `python -u pull_training_aois.py` pulls the 8 screened rural AOIs (`pull_training_aois.AOIS`; 4 dry-season dates; resumable).
   - The other 30 AOIs were pulled with `gee_data_collection.collect_pair(aoi_geometry, date1, date2, name)`. That covers the original demo AOIs and the dashboard's custom-AOI pull (`dashboard/Home.py` names them `custom_<lat>_<lon>`, with `p` for the decimal point).
   - Their names and dates are the file names in `data/`. The footprint of each AOI is in `evaluation/folds/aoi_meta.json` (train/val only).
   - **Gap:** there is no single script that re-exports all 38 AOIs. See `docs/notes/repro_notes.md`.
3. Dynamic World labels for every cached scene (skips existing files):
   ```
   python -I -m semantics.dw_labels
   ```
4. Do not edit `evaluation/splits.json` (v2, frozen) or `evaluation/fusion_selection.json`.

## 2. Check the data
```
python -I run_all.py --steps checks
```
- `validate_export.validate_geotiff_pair` runs on every **train/val** S1+S2 pair: CRS, grid, shape, NaNs, constant bands, nodata fraction.
- The DW files (9 uint8 bands, nodata 255) are checked against the S2 grid, from headers.
- Test AOIs are only counted by file name.
- Expected result: 116 scenes OK, 0 problems, 1 warning (`custom_11p0104_76p6499` 2021-08-20, 89 % nodata, used as exported). Add `--strict-nodata` to make that warning an error.

## 3. Look before you run
```
python -I run_all.py --dry-run                 # every job, state, estimated CPU h, origin
python -I run_all.py --dry-run --stage B,C     # just some stages
python -I run_all.py --status                  # what has run (logs/program/status.tsv), is a runner alive?
```
The dry run never executes anything. To list what each planner would add, it runs the planners against a scratch copy of `program/jobs.jsonl` and checks the real file is unchanged.

## 4. Run the program
```
python -I run_all.py              # checks -> planners -> runner; stops at the next barrier
python -I run_all.py --keep-going # replans after each barrier and continues until the queue is empty
```
- **Planners** (idempotent by job id, appended in this order):
  1. `program/plan_initial.py`: P2, B0 and Stage A rung 0;
  2. `program/stage_a.py plan`;
  3. `program/stage_b.py plan`;
  4. `program/stage_c.py plan`: one `C_queue` decider, which queues the Stage C jobs once the Stage B classifiers exist;
  5. `program/stage_d.py plan --from-stage-a`: only after Stage A has written `logs/stageA/promote2.json`. Pass `--stage-d-default` to queue it earlier with the default LORO fusion.
- **Runner:** `python -I -u program/run_jobs.py`. It runs one job at a time, in file order, with a 6 h timeout per job, and logs to `logs/program/<id>.log`.
  - A job is done when its result file exists.
  - The deciders `A_promote1`, `A_promote_loss`, `A_promote2` and `C_queue` append the next rung while it runs.
- **Barriers** (`P2_barrier`, `B_barrier`, `A_barrier`, `C_barrier`, `D_barrier`) stop the runner, so the stage summary can be written:
  - `docs/stageA_results.md` and `docs/stageC_results.md` are written by their summary deciders;
  - the P2, B and D write-ups are done by the agent.
  - Rerun `python -I run_all.py` to continue.
- **Refusals (exit 3):**
  - a runner is already active;
  - the next segment contains a Phase 5 test job and `--phase5-confirmed` was not given;
  - `--stage X` is given but the next segment in file order also has other stages.
- Approximate order of the remaining work on this machine (24 Nov):
  1. P2 to `P2_barrier`: ~7 h;
  2. Stage A rung 0: ~9 h;
  3. Stage B to `B_barrier`: ~21 h;
  4. Stage A rungs 1, loss sweep and 2: ~58 h;
  5. Stage C: ~38 h;
  6. Stage D: ~22 h.

### Resume after a reboot, sleep or crash
```
python -I run_all.py --status            # runner alive? last finished job? next job? failures?
python -I run_all.py --steps plan,run    # resume (skips the data checks); or simply: python -I -u program/run_jobs.py
```
- The interrupted job has no result file, so it **reruns from scratch**. Completed jobs are skipped. A stale `program/.runner.lock` is detected by its pid and ignored.
- A failed or timed-out job is skipped on later passes. Rerun it with `python -I run_all.py --steps run --retry-failed` after reading `logs/program/<id>.log`.
- **Sleep:** the runner asks Windows not to idle-sleep, but a closed lid, Sleep, or a flat battery still pause everything, so keep the charger in.
  - The timeout clock does not advance during sleep, so a slept-through job logs an inflated wall time. Example: `p2_crcdnet_s0` logged 15.4 h against e01's 0.5 h for the same recipe. `run_all.py` marks such times `measured*` and does not reuse them as estimates.
- **Windows Update** restarted the laptop twice on 24 Nov. Pausing updates while the program runs is the user's call (Settings → Windows Update → Pause updates).

## 5. Stage E: statistics
For each headline claim, an AOI-level paired bootstrap, Holm/BH correction, effect sizes and the real-vs-noise rule:
```
python -I evaluation/stats.py logs/eval_<A>_val.json --vs logs/eval_<B>_val.json --level headline_25 --json-out logs/stats_<A>_vs_<B>.json
python -I evaluation/stats.py logs/landcover_benchmark_<name>_val.json --per-class
python -I fusion/summarize_fusion.py --names <run> <run> ...      # mean ± std over seeds
```
The minimum important differences in `evaluation/stats.py` (`RULE`) are proposals. Get sign-off before quoting verdicts.

## 6. Stage F: final tables and figures
```
python -I make_figures.py          # figures/*.png + a CSV of the plotted numbers next to each, figures/manifest.json
python -I make_figures.py --list   # which result files exist and what each makes
```
- Model and data cards: `docs/MODEL_CARD.md` and `docs/DATA_CARD.md`. Val and LORO numbers are filled (27 Nov); the test numbers come from the Phase 5 outputs.
- `docs/final_protocol.md` fixes the exact checkpoints (fingerprinted in `docs/final_protocol.sha256`), seeds, pre-registered claims and test commands.

## 7. Phase 5: the test split, once, after sign-off
```
python -I run_all.py --stage P5 --phase5-confirmed
python -I make_figures.py --allow-test
```
- Without `--phase5-confirmed`, `--stage P5` is refused at once.
- With the flag, `run_all.py` reads the ```phase5-jobs block of `docs/final_protocol.md`: one JSON job per line, in the `jobs.jsonl` format. Every command there must itself carry `--phase5-confirmed`.
- The jobs are appended as stage `P5` with a `P5_barrier`, then run. Test outputs go to `results/`.
- Known gaps:
  - `fusion/eval_fusion.py` has no test split;
  - `semantics/train_classifier.py --eval-only --split test` has no `--phase5-confirmed` guard of its own. `run_all.py` still refuses it as a Phase 5 job.

## 8. After Phase 5: post hoc analyses (not pre-registered)
These came after the one test run and are reported as post hoc in `docs/claims.md` (sections P.1, Q, Q.1 and Q.2). None of them is a clean test estimate.

**Describing the test split** (user-approved, 2026-12-05). Reads test GeoTIFF headers and Dynamic World labels only; no model:
```
python -I tools/phase5_aoi_meta.py --allow-test        # -> results/test_meta.json
```
The post hoc statistics without the overlapping test AOIs are the pre-registered `stats.py` commands of `docs/final_protocol.md` with `--exclude-aoi bailadila_mining_test` (and `--exclude-aoi custom_25p2986_55p3123`).

**Why LORO gains less than val** (train + val only). Score the full Stage A model on every LORO fold with the LORO masks (18 runs, inference only, about 3 min each), then compare:
```
python -I -u evaluation/loro.py eval --kind fusion --ckpt fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s<N>.pt --region <r> --name fullA_s<N> --clf-ckpt semantics/weights/stageD/loro_clf_<r>.pt --out-dir logs/postP5
python -I evaluation/loro_gap.py --full fullA_s<N> [--exclude-aoi dubai_islands_v2 | --exclude-aoi nagarjuna_sagar]
python -I evaluation/loro_landscape.py                 # exploratory, section Q.1 (reads the 31 train + val GeoTIFFs)
```

**The LORO seed check** (train + val only). Seed-1 LORO fusion models for the 5 folds that hold unseen AOIs (east_coast, deccan_south and gulf first, then northwest and western_ghats; about 67 min each on the laptop CPU), the same recipe as Stage D's `D_loro_fus_<r>` apart from `--seed 1` and the output folders, then their LORO evals and the comparison:
```
python -I -u fusion/train_flex.py --name loro_fus_s1_<r> --depth 5 --base 64 --fusion early --sar-branch separate --loss l1_ssim --head refine --iters 1500 --patch 128 --eval-every 250 --seed 1 --splits evaluation/folds/loro_<r>.json --select-file evaluation/folds/loro_<r>_select.json --json-dir logs/postP5/train --weights-dir fusion/weights/postP5
python -I -u evaluation/loro.py eval --kind fusion --ckpt fusion/weights/postP5/loro_fus_s1_<r>.pt --region <r> --name fus_s1 --clf-ckpt semantics/weights/stageD/loro_clf_<r>.pt --out-dir logs/postP5
python -I evaluation/loro_seed_check.py --regions east_coast deccan_south gulf          # first run -> logs/postP5/loro_seed_check.{json,md}
python -I evaluation/loro_seed_check.py --out-stem logs/postP5/loro_seed_check_5folds   # all 5 folds
```

**Three LORO seeds** (train + val only, 2026-12-07 to 09). The same two commands with `<seed>` = 2 for all six folds and `<seed>` = 1 for tn_coast (`--name loro_fus_s<seed>_<r>`, `--seed <seed>`, and `--name fus_s<seed>` in the eval). East_coast seed 2 ran alone with the default thread count; the other six ran two at a time with `OMP_NUM_THREADS=6 MKL_NUM_THREADS=6`, about 2.1 h each. Then:
```
python -I evaluation/loro_seed_check.py --three-seeds                                    # -> logs/postP5/loro_seed_check_3seeds.{json,md}
python -I evaluation/loro.py aggregate --name fus_s<seed> --in-dir logs/postP5           # pooled out-of-region gain per LORO seed
python -I evaluation/stats.py logs/postP5/loro_fus_s<seed>_summary.json --cluster region --per-class --json-out logs/postP5/stats/stats_loro_fus_s<seed>_region.json
python -I make_figures.py --only loro_seed_check                                         # figures/loro_seed_check*.png
```

**Leave-one-landscape-out (LOLO) folds** (train + val only, started 2026-12-08; experiments.md has the fold rules and the expectations). For each landscape type `<t>` in water, forest, agriculture and urban, and seeds 0 and 1: train on the 31 train + val AOIs minus that type, then score on every region fold that holds one of its targets, with that region's LORO masks (forest: east_coast, western_ghats; water: east_coast, gulf; agriculture: east_coast; urban: deccan_south, northwest). Two ran at a time with `OMP_NUM_THREADS=6 MKL_NUM_THREADS=6`.
```
python -I evaluation/lolo.py build                     # evaluation/folds/lolo_<t>.json, lolo_<t>_select.json, lolo_types.json (refuses to overwrite different content)
python -I -u fusion/train_flex.py --name lolo_fus_<t>_s<seed> --depth 5 --base 64 --fusion early --sar-branch separate --loss l1_ssim --head refine --iters 1500 --patch 128 --eval-every 250 --seed <seed> --splits evaluation/folds/lolo_<t>.json --select-file evaluation/folds/lolo_<t>_select.json --json-dir logs/postP5/train --weights-dir fusion/weights/postP5
python -I -u evaluation/loro.py eval --kind fusion --ckpt fusion/weights/postP5/lolo_fus_<t>_s<seed>.pt --region <r> --name lolo_<t>_s<seed> --clf-ckpt semantics/weights/stageD/loro_clf_<r>.pt --out-dir logs/postP5
python -I evaluation/lolo.py gap                       # -> logs/postP5/lolo_gap.{json,md}; full, LORO and LOLO are each a seed mean
python -I make_figures.py --only lolo_gap              # figures/lolo_gap.png, figures/lolo_gap_by_aoi.png
```

**The report.** `python -I tools/build_report.py` assembles `paper/report.md` from the drafts in `paper/`, and refuses if a citation is not verified or a TODO is left.
