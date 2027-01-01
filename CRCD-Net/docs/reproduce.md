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
These came after the one test run and are reported as post hoc in `docs/claims.md` (sections P.1, Q to S, and U). None of them is a clean test estimate.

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

**A fill from other dates** (val only, 2026-12-29 and 30; `docs/experiments.md` sections T and AD, `docs/claims.md` sections U and Z). Nothing is trained: `fusion/multidate.py` fits each scene by itself. `real`, `map`, `expect` and `near` need `data/real_clouds/`, the parts with a map need the classifier weights. Each writes `logs/multidate/<part>_<name>_val.json`; with these names the files are the ones the web app reads. About an hour and a half in all with `--jobs 5 --threads 4` (`C="--robust --curved"`):
```
python -I -u evaluation/multidate_eval.py fill --name T5 $C --levels low_10 headline_25 medium_30 high_60   # and --name T5_noframe --frame missing
python -I -u evaluation/multidate_eval.py fill --name T5_stray25 $C --ref-cloud headline_25       # the other dates cloudy too; T5_stray60 with high_60
python -I -u evaluation/multidate_eval.py landcover --name T5 $C
python -I -u evaluation/multidate_eval.py real --name T5 $C --clf <the three seeds of c01_p2_saropt and of c06_p2_balanced>
python -I -u evaluation/multidate_eval.py change --name T5 $C --clf <the same six>
python -I -u evaluation/multidate_eval.py map --name T5 $C --levels headline_25 high_60 --clf <the three seeds of c06_p2_balanced>
python -I -u evaluation/multidate_eval.py expect --name T5 $C --frame missing --levels low_10 headline_25 medium_30 high_60
python -I -u evaluation/multidate_eval.py near --name T5 $C --frame missing --levels headline_25 high_60   # and --name T5_across --across
python -I -u evaluation/multidate_eval.py several --name T5 $C --frame missing --levels headline_25 high_60
python -I evaluation/multidate_claims.py                                                 # verdicts -> logs/multidate/claims_val.{json,md}
```
The straight fit before it (sections T and U) is the same without `--curved`, named T2; `expect` was T3 there, `near` and `several` T4. The last command also compares the two fits, so it reads both sets and `logs/more/fills_curved.json` (below), and writes the verdicts on the straight fit to `claims_straight_val.{json,md}`.
`several` also reads the areas pulled in the web app (`data/live/`), which are not in the repository: without them it has one place instead of two. The saved T5 numbers were made before the curved fit drew its sample in the way it does now; repeated today they come out within about 0.02 dB (section AD.4, `fill` and `real` under the name T5_steady).

**The same under real clouds at the training sites** (2026-12-30; section AF). The 92 scenes come from Earth Engine (0.5 GB, 6 minutes), by the list in the repository. A classifier or network counts where it never saw the region of the site; the script picks those files (`AWAY`, `AWAY_CLF` in `evaluation/multidate_eval.py`). With `T="--split train --frame missing --levels"`:
```
python -I -u data_tools/real_cloud_export.py --from-plan evaluation/real_clouds_train.json --pairs-only --out-dir data/real_clouds_train --jobs 8
python -I -u evaluation/multidate_eval.py real --name T5 $T --robust --curved --fills regression regression_nosar    # -> logs/multidate/real_T5_train.json
python -I -u evaluation/multidate_eval.py real --name T2 $T --robust                                                 # the straight fit
python -I -u evaluation/multidate_eval.py networks --name T5 $T                                                      # the study's network and the web app's
python -I -u evaluation/multidate_eval.py map --name T5 $T --robust --curved                                         # and expect; near with --levels headline_25 high_60
python -I -u evaluation/sure_eval.py real --loro "semantics/weights/soft/b0_{region}_s*.pt"                          # the doubt map -> logs/sure/training_real.json
python -I evaluation/multidate_claims.py --split train                                                               # -> logs/multidate/claims_train.{json,md}
```
The 24 validation scenes scored the same way (the empty border left out) are the runs named T5_frame and T2_frame, without `--split train`.

**Change over many dates** (2026-12-29; `docs/experiments.md` section V, `docs/claims.md` section V). About two minutes each on the laptop CPU; needs the scenes, the leave-one-region-out classifiers and the seeds of c06 and c01.
```
python -I -u evaluation/change_story_eval.py fit                        # 25 training sites -> logs/change_story/training.json with the four numbers
python -I -u evaluation/change_story_eval.py score --split selection    # the 4 selection sites, with numbers fitted without them
python -I -u evaluation/change_story_eval.py score --split val          # the 6 validation sites
python -I evaluation/change_story_eval.py claims                        # verdicts -> logs/change_story/claims_val.{json,md}
```
The same with the classifier's three runs averaged (section W). The web app read a site this way until 2026-12-30, and its page still does, and quotes these numbers, where the weights of the second recipe are missing (`<c06>` stands for the three files `semantics/weights/exp/c06_p2_balanced_s*.pt`):
```
python -I -u evaluation/change_story_eval.py score --split val --together --clf <c06>          # all dates -> logs/change_story/val_averaged.json
python -I -u evaluation/change_story_eval.py score --split val --together --two --clf <c06>    # the first and the last date -> val_two_dates_averaged.json
python -I evaluation/change_story_eval.py claims --together                                    # -> claims_val_averaged.{json,md}
```
Without swaps between farmland and forest, as the page reads a site once a visitor leaves them out (2026-12-30; section AB). The four numbers stay those of `training.json`, nothing is fitted:
```
python -I -u evaluation/change_story_eval.py score --apart --numbers training --split val --together --clf <c06>          # -> val_averaged_apart.json
python -I -u evaluation/change_story_eval.py score --apart --numbers training --split val --together --two --clf <c06>    # -> val_two_dates_averaged_apart.json
python -I -u evaluation/change_story_eval.py fit --apart --numbers training                                               # the training sites -> training_apart.json
```

The experiment before that, with numbers fitted for each way on networks with the web app's recipe that never saw the region (the `b0` trainings of section X). Without `--apart` the same commands count the swaps:
```
python -I -u evaluation/change_story_eval.py fit --tag b0 --loro "semantics/weights/soft/b0_{region}_s0.pt"                 # -> training_b0.json
python -I -u evaluation/change_story_eval.py fit --apart --tag b0 --loro "semantics/weights/soft/b0_{region}_s0.pt"         # -> training_b0_apart.json
python -I -u evaluation/change_story_eval.py score --apart --split val --together --tag b0 --clf <c06>                      # -> val_averaged_b0_apart.json
python -I -u evaluation/change_story_eval.py score --apart --split val --together --two --tag b0 --clf <c06>                # -> val_two_dates_averaged_b0_apart.json
python -I evaluation/change_story_eval.py claims --apart --together --tag b0                                                # -> claims_val_averaged_b0_apart.{json,md}
```

**Looking more than once** (2026-12-29; `docs/experiments.md` section W, `docs/claims.md` section W). Nothing is trained; two to five minutes each:
```
python -I -u evaluation/looks_eval.py score --split train        # 25 sites, each read by the classifier that never saw its region
python -I -u evaluation/looks_eval.py score --split selection
python -I -u evaluation/looks_eval.py score --split val --prior 0.25
python -I evaluation/looks_eval.py claims                        # verdicts -> logs/looks/claims_val.{json,md}
```

**Other recipes for the classifier** (2026-12-29 and 30; `docs/experiments.md` section X). Six networks a recipe, each without one region `<r>` (deccan_south, east_coast, gulf, northwest, tn_coast, western_ghats); about 45 minutes each with five at a time on four threads. The weights go to `semantics/weights/soft/` (not in the repository), the logs to `logs/soft/`:
```
python -I -u semantics/train_soft.py --name b0_<r>_s0 --region <r> --iters 3000 --targets hard --ema 0 --jitter 0   # the web app's recipe
python -I -u semantics/train_soft.py --name x1_<r>_s0 --region <r> --iters 3000                                     # soft targets, averaged weights, jitter
python -I -u semantics/train_soft.py --name h1_<r>_s0 --region <r> --iters 3000 --targets hard                      # the web app's targets, averaged weights, jitter
python -I -u semantics/train_soft.py --name s1_<r>_s0 --region <r> --iters 3000 --sharpen 2                         # soft targets, sharpened, and both
python -I -u semantics/train_soft.py --name p1_<r>_s0 --region <r> --iters 3000 --targets hard --ema 0 --jitter 0 --pairs 1   # the web app's recipe on two dates at once; not trained for northwest and western_ghats
```
Side by side, with `W` for `semantics/weights/soft`; patterns joined by `&` are read together:
```
python -I -u evaluation/recipe_eval.py score --split train --recipes "b0=W/b0_{region}_s0.pt" "study=semantics/weights/stageD/loro_clf_{region}.pt" "x1=W/x1_{region}_s0.pt"
python -I -u evaluation/recipe_eval.py score --split train --name b0_h1_s1 --recipes "b0=W/b0_{region}_s0.pt" "h1=W/h1_{region}_s0.pt" "s1=W/s1_{region}_s0.pt" "b0+x1=W/b0_{region}_s0.pt&W/x1_{region}_s0.pt" "b0+h1=W/b0_{region}_s0.pt&W/h1_{region}_s0.pt" "b0+s1=W/b0_{region}_s0.pt&W/s1_{region}_s0.pt" "all=W/b0_{region}_s0.pt&W/x1_{region}_s0.pt&W/h1_{region}_s0.pt&W/s1_{region}_s0.pt"
python -I -u evaluation/recipe_eval.py score --split train --name b0_p1_four_regions --sites <the 15 sites of the other four regions> --recipes "b0=W/b0_{region}_s0.pt" "p1=W/p1_{region}_s0.pt" "b0+p1=W/b0_{region}_s0.pt&W/p1_{region}_s0.pt"
```
**The change page as it is** (2026-12-30; section X.3). Two recipes read each date, the three runs of c06 as one half and *s1*, trained once more on all 25 sites, as the other, with four numbers of their own. These are the files its page quotes; the ones that end in `_apart` leave out the swaps:
```
python -I -u semantics/train_soft.py --name s1_s0 --iters 3000 --sharpen 2                              # 25 minutes on the laptop CPU

L="--loro semantics/weights/soft/b0_{region}_s0.pt --second semantics/weights/soft/s1_{region}_s0.pt --tag b0_s1"
python -I -u evaluation/change_story_eval.py fit $L                                                     # -> training_b0_s1.json, with the four numbers
python -I -u evaluation/change_story_eval.py fit $L --apart --numbers training_b0_s1                    # -> training_b0_s1_apart.json

V="--split val --together --clf <c06> --second semantics/weights/soft/s1_s0.pt --tag b0_s1"
python -I -u evaluation/change_story_eval.py score $V                                                   # -> val_averaged_b0_s1.json
python -I -u evaluation/change_story_eval.py score $V --two                                             # -> val_two_dates_averaged_b0_s1.json
python -I -u evaluation/change_story_eval.py score $V --apart --numbers training_b0_s1                  # -> val_averaged_b0_s1_apart.json
python -I -u evaluation/change_story_eval.py score $V --two --apart --numbers training_b0_s1            # -> val_two_dates_averaged_b0_s1_apart.json
python -I evaluation/change_story_eval.py claims --together --tag b0_s1                                 # -> claims_val_averaged_b0_s1.{json,md}
```
Two more for the comparison in section X.3: the pair with the four numbers of c06 alone, and c06's recipe alone in new regions without the swaps:
```
python -I -u evaluation/change_story_eval.py score --split val --together --clf <c06> --second semantics/weights/soft/s1_s0.pt --tag with_s1 --numbers training    # -> val_averaged_with_s1.json
python -I -u evaluation/change_story_eval.py fit --loro "semantics/weights/soft/b0_{region}_s0.pt" --tag b0_no_swaps --apart --numbers training_b0                # -> training_b0_no_swaps_apart.json
```

**The classifier fitted to the scene it reads** (2026-12-29; section Y). Nothing is trained:
```
python -I -u evaluation/adapt_eval.py score --split train        # -> logs/looks/
```

**Does the land-cover map know where it is wrong?** (2026-12-29 and 30; section Z). Needs the *b0* networks above and the three seeds of c06:
```
python -I -u evaluation/sure_eval.py fit --loro "semantics/weights/soft/b0_{region}_s0.pt"                  # 25 training sites -> logs/sure/training.json with two numbers a way
python -I -u evaluation/sure_eval.py score --clf "semantics/weights/exp/c06_p2_balanced_s{run}.pt"          # the 6 validation sites -> logs/sure/val.json
```

**More places, drawn by lot** (2026-12-30; section AC). The draw is done once and its list is in the repository; the images are not. Fetching them needs an Earth Engine account and took 14 minutes with eight at a time:
```
python -I -u data_tools/more_sites.py pull --jobs 8              # -> data/more/ (200 scenes, 0.96 GB; goes on where it stopped)
python -I    data_tools/more_sites.py check                      # scenes, visible ground and classes of what arrived
```
What the models of before do there, about 70 and 25 minutes:
```
python -I -u evaluation/more_eval.py score --jobs 1 --threads 8  # the fills on all 100 squares -> logs/more/fills.json
python -I    evaluation/more_eval.py claims                      # verdicts -> logs/more/claims_fills.{json,md}
python -I -u evaluation/recipe_eval.py score --split learn --name ac1 --recipes "c06=semantics/weights/exp/c06_p2_balanced_s{run}.pt"   # the land cover on the 75
```
The web app's fill of today, the curved fit (section AD). Its settings were chosen on the 75 squares to learn from, so the 25 fresh ones judge it (`evaluation/multidate_claims.py`, above):
```
python -I -u evaluation/more_eval.py curved --jobs 5 --threads 4                  # the 25 fresh squares, both fits -> logs/more/fills_curved.json
python -I -u evaluation/more_eval.py curved --places learn --jobs 5 --threads 4   # the other 75 -> logs/more/fills_curved_learn.json
python -I    evaluation/more_eval.py claims --fill curved                         # all 100 -> logs/more/claims_fills_curved.{json,md}, which the web app reads
python -I -u evaluation/recipe_eval.py score --split learn --name ad3 --curved --recipes "c06=semantics/weights/exp/c06_p2_balanced_s{run}.pt"   # the land cover on the 75 after it
```
The web app's recipe with and without the 75 new places, each region left out in turn, two seeds (`W` as above; about 40 minutes for three at a time). The rule was not met, so nothing in the web app uses these weights:
```
python -I -u semantics/train_soft.py --name b0_<r>_s1 --region <r> --seed 1 --iters 3000 --targets hard --ema 0 --jitter 0
python -I -u semantics/train_soft.py --name m1_<r>_s<0|1> --region <r> --seed <0|1> --iters 3000 --targets hard --ema 0 --jitter 0 --more
python -I -u evaluation/recipe_eval.py score --split train --name ac2 --recipes "b0=W/b0_{region}_s{run}.pt" "m1=W/m1_{region}_s{run}.pt"
python -I    evaluation/recipe_eval.py claims --split train --name ac2
python -I -u evaluation/recipe_eval.py score --split train --name ac2b --recipes "b0=W/b0_{region}_s{run}.pt" "m1=W/m1_{region}_s{run}.pt" "b0+b0=W/b0_{region}_s0.pt&W/b0_{region}_s1.pt" "b0+m1=W/b0_{region}_s{run}.pt&W/m1_{region}_s{run}.pt"   # both networks read together
```

**The report.** `python -I tools/build_report.py` assembles `paper/report.md` from the drafts in `paper/`, and refuses if a citation is not verified or a TODO is left.
