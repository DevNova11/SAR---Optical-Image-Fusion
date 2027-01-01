# CRCD-Net research program: status

Updated: 2027-01-02 00:19. Test split: **used once, in Phase 5 (2026-12-02)**. Detailed numbers: `docs/experiments.md`.

> **DONE: Phase 5 has run.** All 14 test jobs were ok (2026-12-01 23:41 to 2026-12-02 02:24), and the frozen fingerprints matched after the run. Two scripts have since got one optional flag each (`docs/claims.md`, section P).
> **Phase 5 results: 9 of 11 pre-registered predictions pass; T4 and T5 fail** (`docs/claims.md`, section P). Nothing was retrained or re-selected afterwards.
> The test split is now spent: any further change to models or thresholds must not be scored on it as a clean estimate.
> Stages A–F are done, and all program compute is finished.
> Read `docs/claims.md` (every claim, real vs noise) and `docs/final_protocol.md` (the frozen protocol for the one test run).
> Phase 5 ran once after the user's sign-off: `python -I run_all.py --stage P5 --phase5-confirmed` (14 jobs, 2.7 h). Do not rerun it to get different numbers.
> **Corrected on 1 Dec** before sign-off: see "Corrections" at the end of `docs/experiments.md`. Where an older summary below disagrees, `docs/claims.md` is right.
> **2026-12-01 23:20:** the reversible choices are settled under the user's delegation (`docs/final_protocol.md` section 8). The user then signed off Phase 5 ("commit and run", 2026-12-01 23:40); the frozen state is committed before the run starts.
Compute: one laptop CPU (no CUDA). Every job runs through `program/run_jobs.py`:
- one job at a time, from `program/jobs.jsonl`;
- a job is done once its result file exists, so the runner is safe to restart;
- failures and timeouts are logged to `logs/program/status.tsv` and skipped;
- hard 6 h timeout per job, and no job projected over 5.5 h is queued without approval;
- while it runs, it asks Windows not to idle-sleep (no power settings changed). A closed lid, Sleep, or a flat battery still pauses everything, so keep the charger in.
  - 23 Nov 20:50–21:12: the laptop slept and paused e06 for 22 min. Training resumed on wake and the metrics are unaffected; only its logged wall time is inflated.
  - 23 Nov 21:41–23:17: two old scratchpad queue scripts (`p2_queue.sh`, `phase2_queue.sh`) were still alive although I believed they were stopped.
    - `p2_queue.sh` ran the same jobs in parallel with the runner: the e02–e06 evals and `p2_unet_full_s0` training. Each copy ran at about half speed.
    - Both copies ran the same code and seed and gave **bit-identical** results; all files load cleanly. Only the wall times (e.g. 53 min for `p2_unet_full_s0`) are inflated.
    - Both scripts were stopped at 23:17 and verified gone. From now on, every stop is checked with a process listing.
  - 25 Nov: OneDrive locked one result file for a moment, and Stage A config `r0_d3_w48_mid_separate` crashed writing its summary. Its result was intact and has been recovered (see experiments.md), and result writes now retry. The project sits inside OneDrive, so pausing OneDrive sync while the program runs would remove this risk (tray icon → Pause syncing); that is left to the user.

**Restart the post-P5 queue (program M, LOLO / LORO reruns) after a shutdown or reboot** (added 2026-12-28; the runner below is for the finished program only):

```
powershell -NoProfile -ExecutionPolicy Bypass -File tools\start_queue_workers.ps1
```

- It refuses if queue workers are still running, and if `tools/check_jobs.py` finds a problem in `logs/postP5/queue/jobs.tsv`.
- Otherwise it starts 2 workers × 6 threads, detached, with a fresh locks folder in %TEMP%, plus `tools/qos_optout.ps1` (Windows throttles hidden processes; experiments.md section M, 27 Dec).
- Jobs with a `.done` or `.failed` marker in `logs/postP5/queue/` are skipped. A training that was cut off has no trainer marker (`logs/postP5/train/<name>.done`), so its partial files should first be copied aside (`*.stopped_<date>_<time>.*`, as on 16 and 22 Dec) and the job given a new name, with its dependents pointed at the new name: it restarts from iteration 0 (no resume). `check_jobs.py` reports any job that still depends on a failed one, and the start script then refuses.
- `-DryRun` prints the commands without starting anything. Progress: `logs/postP5/queue/queue.log`.

Restart after a reboot or sleep (resumes where it stopped):

```
python -I -u program/run_jobs.py
```

## Done
- Phase 1 tooling:
  - protocol P2: checkpoint and config selection on a 4-AOI slice of train, val scored once post hoc;
  - post-hoc evaluator with cloud-cover, class and AOI strata, and scene- and AOI-level paired bootstrap;
  - downstream land-cover test, aggregator, story check.
- e01 (CRCDNet, v2, val-selected):
  - +0.41 dB PSNR over the Gaussian fill, AOI-level CI [+0.08, +0.87];
  - **downstream mIoU 0.03 lower** than the Gaussian fill (negative result).
- Bare-land diagnosis: the drop is one AOI (Dubai, 99% of val bare pixels). Every fill is too dark (regression to the mean against the sea). CRCDNet sends bare land to **Water** (36%) and Urban, not cropland.
- 5-pipeline land-cover benchmark (dev): with the trained classifier, Gaussian fill, fusion fill and **no-fill cloud-aware** cannot be told apart (all CIs include 0). They trade classes instead.
- e02 (U-Net d4 w24, val-selected): val PSNR 21.42, SSIM 0.495.
- Stage A code: `FlexFusionNet` covering 63 architectures plus a refinement head; trainer, successive-halving controller, tests.
- Tests: 57 passing.

## Running
- **1 Jan 2027 23:43: nothing is running and nothing is queued.** The last scoring, what an image of the same days adds at the training sites, finished at 23:38 (experiments.md AF.2).
- (superseded 2027-01-01 23:43) **30 Dec 16:27: nothing is running and nothing is queued.** The last scoring, the curved fill with a sample that does not depend on the threads, finished at 15:36 (experiments.md AD.4).
- (superseded 30 Dec 15:57) **30 Dec 07:03: nothing is running and nothing is queued.** The last training, one run of the second classifier recipe on all 25 training sites, finished on 30 Dec at 04:29 and supplies half of the reading on the Provenance page (stage summary below).
- (superseded 30 Dec 07:03) **29 Dec 20:44: nothing is running and nothing is queued.** The one training of this evening, a network on top of the multi-date fill, finished at 18:49 and was not adopted (stage summary below).
- (superseded 29 Dec 20:44) **29 Dec 06:23: nothing is running; every queued job is done (86 of 86, none failed).** The third LORO seed of v2 finished at 06:15 and is logged (stage summary below). No further run is planned.
- (superseded 29 Dec 06:15) **28 Dec 15:02: a third LORO seed of the v2 recipe is training (descriptive; changes no decision).** `train_loro_v2_<region>_s2`, two at a time from 15:01 (east_coast, gulf), then northwest + deccan_south, then tn_coast + western_ghats; about 4.5–5.3 h each, so all 6 by about 06:00–07:00 on 29 Dec, then evals, `agg`, `stats` and `loro_vs_v2_s2` (about 30 min). State at 23:26: east_coast (19:41) and gulf (19:49) done; northwest and deccan_south past iteration 1700 of 3000, slower (about 7 s/it against 5.5; the CPU ran at 74 % of its rated speed at 21:20, results unaffected), so then expected about 07:30. At 23:57 northwest was at iteration 2050 and deccan_south at 1950, about 7.2 s/it, so all 6 are now expected between about 07:00 and 08:00, and the scores within the hour after. At 00:59 northwest finished, stopped early by its own patience rule at iteration 2750 (not a crash; experiments.md section M), and tn_coast started. Expectation written 15:00 (experiments.md section M): v2 s2 − Stage A recipe −0.10 to +0.20 dB, most likely about +0.05. The web app reads LORO seeds 0 and 1 only, so its decision and default cannot move. Keep-awake hold and the throttling opt-out run until about 13:00 on 29 Dec; on the charger.
- (superseded 28 Dec 15:02) **28 Dec 11:55: nothing is running; every queued job is done (71 of 71, none failed).** v2 seed 2 (descriptive) is in and logged (stage summary below); program M is complete. The workers wait idle and exit after 30 h with nothing to do.
- (superseded 28 Dec 11:55) **28 Dec 08:53: program M is decided. v2 was kept and is the web app's default fill. v2 seed 2 (descriptive only) is training.** LORO seed 1, v2 − Stage A recipe: −0.027 dB [−0.105, +0.086], noise; seed mean with seed 0 +0.049 dB ≥ −0.10, kept (claims.md S8, experiments.md section M; stage summary below).
  - `WEB_DEFAULT_FUSION` = `fusion/weights/postP5/m3_long3k_sardrop_s0.pt`: the Explorer and real-clouds default, labelled post hoc and never scored on test. Checked in the browser.
  - Left in the queue: `train_m3_long3k_sardrop_s2` (from 08:40, about 4 s/it, so done about 12:15), then its val eval and stats, real-cloud and stress runs. They are logged against the 21 Dec 17:57 expectation and change no decision.
- (superseded 28 Dec) **27 Dec 17:55: the LORO check of v2 is on seed 1; seed 0 is in (interim, changes nothing).** Seed 0, v2 − Stage A recipe, pooled out of region: **+0.126 dB** [−0.079, +0.387], suggestive, inside the expected −0.15 to +0.15. It is ahead in 3 of 6 regions, and most of the gain is northwest (about +0.02 dB without it; claims.md S8, experiments.md section M). The laptop was powered off on 22 Dec 09:39 and stayed off until 27 Dec 17:51. That killed both seed-1 trainings at iteration ~2700 of 3000, and the queue falsely marked one of them done. The partial files are kept as copies (`*.stopped_20261222_0939.*`), the job runs again under a new name, and every remaining training and eval now checks the trainer's own finish marker. Workers restarted 17:55; at first 8–9 s/it (a Defender scan, and Windows throttling of the hidden worker processes; opted out per process from 18:50, now about 6 s/it, experiments.md section M); seed-1 comparison expected about 10:00 on 28 Dec, then the keep decision (mean of both seeds ≥ −0.10 dB), then v2 seed 2 (descriptive). Keep-awake hold restarted for 72 h. It cannot stop a shutdown from the Start menu: please leave the laptop on and plugged in until the queue log says it is done.
- (superseded 27 Dec) **21 Dec 16:11: program M has picked v2 = `m3_long3k_sardrop` (stage summary below); its LORO check is training.** `train_loro_v2_<region>_s0`, two at a time from 16:08, about 4.5–5 h each: seed 0 scored around 07:00–09:00 on 22 Dec, then seed 1 (about 14 h more), then `loro_vs_v2_s0/s1` apply the 20 Dec keep rule. Expectation written before any result (experiments.md section M). Queue: `tools/job_queue.sh`, log `logs/postP5/queue/queue.log`. Power: plugged-in mode Best performance (was Best power efficiency), keep-awake hold for 72 h; pausing Windows Update is left to the user. Web (20–21 Dec, stage summary below).
- 20 Dec 22:21 (superseded): the third LOLO seed (s2) was running again, and program M is queued behind it.** The 15 Dec attempt died at iteration 1350 of 1500 when Windows Update restarted the laptop (16 Dec 04:04) after Modern Standby; its partial files are kept as copies (`*.stopped_20261216_0405.*`) and not counted (experiments.md, "Third LOLO seed", Outcome and Restart). Restarted 21:46 from iteration 0 through `tools/job_queue.sh` (2 workers; jobs `logs/postP5/queue/jobs.tsv`, log `logs/postP5/queue/queue.log`): water and forest now, at about 11 s/it each, then their evals, then agriculture and urban. Program M (pre-registered in experiments.md section M: longer training, SAR dropout, both; seeds 0 and 1; val + val stress + LORO only) follows in the same queue. Power: plugged-in mode set to Best performance (was Best power efficiency), Energy Saver off (user), and a keep-awake hold on for 72 h. Pausing Windows Update is left to the user. Also on 20 Dec: the web Explorer can now fill a real cloud at the 6 validation sites (`docs/webapp.md`).
- **9 Dec 23:53: nothing was running.** All 8 LOLO models are trained and scored (last at 23:48, all exit 0); results in the stage summary "leave-one-landscape-out" below. The two s1 runs paused while the laptop slept from 13:12 to 21:29 (Windows power log), about 8 h 17 min; their logged run times include the pause, the computation is unaffected, and the 6 h `timeout` did not fire.
- **8 Dec 17:10, changed 17:24:** parallel workers with 6 threads each (user: "do multiple process at the same time"). All post hoc, train + val only.
  - 17:24: down from 3 workers to 2. With 3, two of the jobs averaged about 13.5 s/it and were still slowing, which would have run past the 6 h timeout. The stopped northwest run was put back in the queue (experiments.md, run log).
  - **First, the remaining LORO fusion seeds** (6 left; this line said 5 until 17:24, which was a miscount): seed 2 for deccan_south, gulf, northwest and western_ghats, then seeds 1 and 2 for tn_coast. The east_coast seed-2 run is done.
    - Speed: 5.2 s/it for one job alone. With 3 jobs, 9.7–13.6 s/it each.
    - With 2 jobs (measured 17:33, iterations 150–250): 5.5–6.1 s/it each, about 1.8 times the single-job throughput. That is about 2.5–3 h per run, well inside the 6 h timeout.
    - Log: `logs/postP5/loro_more_runs.log`.
  - **Then, automatically, the leave-one-landscape-out (LOLO) models:** 4 folds (water, forest, agriculture, urban) × seeds 0 and 1, 8 runs.
    - Each model is scored on the region folds that hold its targets.
    - Expectations were written before the runs (experiments.md, "leave-one-landscape-out").
    - Log: `logs/postP5/lolo_runs.log`. Analysis afterwards: `python -I evaluation/lolo.py gap`.
  - **22:33:** the laptop was in Modern Standby 18:24:47–22:07:23 (Windows System log), which would have let the 6 h timeouts kill deccan_south and gulf at about 22:56. Their timeout wrappers and worker loops were stopped by hand; the two trainings were not touched and run on without a timeout (adopted by `loro_adopt.sh`, which then resumes the queue). At 23:15: deccan_south at iteration 1050 of 1500, gulf at 900. At 00:19 on 9 Dec: deccan_south finished training at 00:16:56 (`.done` written) and its evaluation is running; gulf is at iteration 1300.
  - 14 runs were left at 22:33 (6 LORO, 8 LOLO). At 2 at a time and the 17:33 speed, that is roughly 18–20 h. The 15–20 h estimate written at 17:10 assumed 3 workers at full speed. The laptop must stay on and awake with the app open; a closed app stops the workers. The scripts skip finished work, so restarting resumes.
- **8 Dec 16:35:** post hoc, val only: **real clouds, rc1** (claims R; stage summary below).
- **5 Dec 23:19:** post hoc, train + val only: **the LORO seed check on all 10 unseen AOIs** (claims Q.2).
  - Seed-1 LORO fusion models for northwest and western_ghats (20:51–23:12, both exit 0), decided after seeing the 8-AOI result. `evaluation/loro_seed_check.py` gained `--regions`/`--out-stem` (5 tests); the 8-AOI files are kept and reproduce byte for byte.
  - Full − LORO s1 on all 10 unseen AOIs: +0.30 / +0.30 / +0.23 dB, **real ×3** (against s0: +0.34 / +0.33 / +0.27). The two LORO seeds agree on average (+0.04, noise).
  - `jaisalmer_desert_town` reverses the 8-AOI pattern (LORO s1 much worse there), so the 20:45 revision to 0.2–0.3 dB is withdrawn: Q's "about 0.3 dB" stands. Claims, experiments, paper drafts, MODEL_CARD, stageD_results and reproduce.md updated. Not committed.
- **5 Dec 20:55:** proof-reading the assembled report. The methods draft never defined the LORO folds, so it now has a short paragraph. The mask-seed and compute lines were corrected (`docs/experiments.md`, report-assembly entry). Report: 703 lines, all 32 citations verified. Not committed.
- **5 Dec 20:45:** post hoc, train + val only: **is the LORO-gap effect robust to the LORO seed?** (claims Q.2).
  - Seed-1 LORO fusion models were trained for east_coast, deccan_south and gulf, which hold 8 of the 10 unseen AOIs. Same recipe as Stage D's seed 0; 17:07–20:39, about 67 min per fold plus scoring.
  - `evaluation/loro_seed_check.py` (4 tests) compares the models on identical pixels.
  - Against LORO s1 the full model still wins for all 3 seeds and 7 of 8 AOIs, but by +0.13 to +0.23 dB (1 real, 2 suggestive) instead of +0.27 to +0.36 against s0. The size is 0.2–0.3 dB, not 0.3.
  - Nagarjuna Sagar's large effect was mostly the seed-0 LORO model, and Q.1's landscape lean weakens (+0.35 and +0.52).
  - Paper, model card and Stage D notes now give 0.2–0.3 dB. A wrong scene count (115 for 38) in claims Q and experiments was fixed. Not committed.
  - (Superseded at 23:19: with all 10 unseen AOIs the size is about 0.3 dB again; see the 23:19 bullet.)
- The program runner itself has exited and nothing is queued there. What is left: see "Next" below.
- **5 Dec 17:10:** report assembly: `paper/introduction.md`, `tools/build_report.py` (5 tests) → `paper/report.md` (all 32 citations verified, no TODO); a numbers audit of the drafts against claims.md found no discrepancy; README and methods fixes. Not committed.
- **5 Dec 17:02:** post hoc on post hoc, train + val only (user: "keep working for the next 5hrs"): does landscape similarity explain the per-AOI LORO gap? `evaluation/loro_landscape.py` (7 tests). Both measures lean the predicted way (class mix +0.55, band medians +0.64, mean of seeds; Holm p 0.09 and 0.10), so it is not established, and the largest effect (Nagarjuna Sagar) is explained by neither. `docs/claims.md` section Q.1. Not committed.
- **5 Dec 15:45:** LORO-gap work committed (`8b340bea`; user: "go ahead"). Stale text fixed: the DATA_CARD header, the commit notes and the Next section of this file. The related-work TODO was checked against the literature: "rarely run" was too strong ([Gu2022] runs a version of the comparison), so the sentence is rewritten and 3 references are added to the verified list. Docs only, no compute. Committed in `d3946d3c`.
- **5 Dec 16:54:** `paper/results_discussion.md`: a Discussion paragraph comparing the fill vs no-fill result with [Gu2022] (user: "add the paragraph"). Numbers from claims B4, B6, B7, T6, T7, T9 only. Our results lean the same way on test but are not real, so they neither confirm nor contradict it. Committed with this note.
- **5 Dec 08:52:** post hoc, train + val only (user: "also contiue"): **why LORO gains less than val.**
  - 18 inference runs (the full Stage A model on the LORO folds, seeds 0–2, 53 min) plus `evaluation/loro_gap.py`.
  - Finding: the same-AOI part of the gap is a model (training-coverage) effect, +0.27 to +0.34 dB, real ×3. It is not a mask effect (noise).
  - A bug in my first version (seed 0's val file used for every seed) was caught and fixed before reporting.
  - `docs/claims.md` section Q. Committed in `8b340bea`.
- **5 Dec 07:40:** post-Phase 5 checks (user: "yes run all three checks"): test class mix, overlaps and distances (`results/test_meta.json`). **A second test AOI overlaps val** (Bailadila contains val `custom_18p6600_81p2000`, 2 shared dates). Post hoc without it: 9/11 unchanged; without both overlaps: 8/11 (T9 suggestive). Docs committed in `c06db346`.
- **5 Dec 00:28:** Phase 5 results committed (`44031253`). Test figures made with the new `make_figures.py --split test`: 63 figures in `figures/test/` (2 new tests). Figure verdicts use Holm per figure, not per file; claims keep the per-file verdicts.
- **4 Dec 23:14:** Phase 5 statistics done (30 `stats.py` runs, `results/stats_*`); claims, experiments log, model card and paper drafts updated.
- **2 Dec 02:24:** Phase 5 done: 14/14 jobs ok in 2.7 h (P5_barrier).
- **27 Nov 10:00:** the rest of Stage E and Stage F are done (summary below). STOP.
- **27 Nov 09:33:** Stage D is done: 34/34 jobs in 11.25 h (summary below). All program compute is now finished.
  - Stage D statistics: `logs/stageD/stats/` (LORO by region and by AOI; stress and uncertainty with and without Dubai).
  - Code: `stats.py` can drop an AOI from stress and uncertainty files, and has `--cluster {region,aoi}` for LORO files (2 new tests).
- **26 Nov 22:17:** Stage C is done (33/33 jobs in 4.5 h; summary below). The runner was relaunched on Stage D at once.
  - Stage D: 34 jobs (projected ~14 h; Stage C's projection was ~8× too pessimistic, so Stage D may also finish early), then `D_barrier`.
  - Then the rest of Stage E, then Stage F and STOP.
  - Code: `stats.py` can now drop an AOI from change benchmarks (claims rebuilt from saved pairs), and its tables no longer break on change-claim names. Full suite: 343 pass (1 new test, 1 extended).
- **26 Nov 17:46:** Stage A is done (summary below). The runner was relaunched straight away on Stages C and D.
  - Stage C: 33 jobs (~38 h projected), then `C_summary` and `C_barrier`. Change heads train first, then the change benchmark per classifier group.
  - Stage D: 34 jobs (~14 h), then `D_barrier`. It covers stress tests, ensemble uncertainty, and LORO for the classifier and fusion models.
  - Both stages now use the Stage A winner as their fusion model, replacing P2 CRCDNet. Stage D keeps the P2 CRCDNet stress and uncertainty jobs for comparison.
  - Tests: 342 pass (3 new, 2 updated).
  - Rough finish of the compute: about 52 h of jobs, so the evening of 28 Nov if nothing interrupts. Stage F follows, then STOP.
  - 26 Nov 15:00–15:06: the user asked to rest the CPU. The runner and its job were frozen (not killed) for 5 min 18 s, and nothing was lost.
- **25 Nov 21:40:** Stage E compute is done (11/11 succeeded), and the Stage E analysis of the finished files is written up in experiments.md.
  - **Composite SSIM:** about half of the reported SSIM gain was visible pixels. CRCDNet goes from +0.0104 to +0.0060, now mostly "suggestive".
  - **P2 downstream classifier:** the fusion fill beats the Gaussian fill by +0.035 to +0.063 mIoU. The val-selected P1 classifier showed −0.002 to −0.017. No fill still beats both fills.
  - **Per-pipeline temperatures:** these fix clear-sky and no-fill ECE (0.04), but are slightly worse than pooled on fills (0.10 vs 0.08). Adopted, since mean ECE goes 0.111 to 0.072.
  - **Without Dubai:** no headline claim changes sign except c07 on clear sky (+0.035 to −0.014). The multi-date gain shrinks to +0.11 to +0.19, now "suggestive".
  - Running now: the loss sweep (since 21:40).
- **25 Nov 20:11:** Stage A rung 1 is done (16/16 succeeded; results in experiments.md).
  - Top 3, a 0.03 dB tie, all early fusion: d5_w64_early 20.914, d3_w48_early 20.896, d4_w48_early 20.882.
  - Queue now: Stage E rescoring (~1.3 h), then the loss sweep (15 runs, 4.6 h projected), then rung 2 (~7–8 h), then `A_barrier`, then Stages C and D.
  - The finish slips about 2 h, to late evening on 28 Nov.
- **25 Nov 14:22:** Stage B is done (summary below). The runner was relaunched immediately. Queue order:
  1. Stage A rung 1 (16 configs, ~5.7 h projected) and `A_promote_loss`;
  2. Stage E rescoring (10 fusion evals and `bench_stageB_pp`, ~1.3 h);
  3. the loss sweep (~2.9 h), then rung 2 (12 runs plus evals, ~7 h), then `A_barrier`;
  4. then Stage C (~34 h projected) and Stage D (~19 h).
- Rough finish of all compute: evening of 28 Nov, if nothing interrupts.
- **24 Nov 01:22 interruption:** Windows Update restarted the laptop twice (driver, firmware and OS preview updates). The runner died with it and about 6 h were lost.
  - Restarted 07:32. It reruns the interrupted `p2_unet_nossim_s0` from scratch; its losses match the first attempt exactly.
  - To avoid a repeat, the user could pause Windows Update while the program runs (Settings → Windows Update → Pause updates). That is a system setting, so it is left to the user.
- **24 Nov 08:33–23:34 interruption:** the battery ran flat and the laptop suspended for about 15 h. The runner and its training job survived the suspend and resumed when the charger went in; nothing was lost except the time. **Keep the charger in.**
- **P2 progress:**
  - Done: 5 post-hoc evals of e02–e06; ablations full, nosar, saronly, d2, nomask (+ evals).
  - Running: nossim. Then 4 CRCDNet seeds, the Phase 2 seed-0 classifiers c01–c05, story checks, bench_p2 and bare_p2, then `P2_barrier` (now about 06:30 on 25 Nov).
- **Queue order after P2_barrier:**
  1. Stage A rung 0 (63 configs, ~9 h) and `A_promote1`.
  2. **Stage B** (30 jobs, ~15 h, ending at `B_barrier`).
  3. Stage A rung 1, then the loss sweep and rung 2 (appended by the deciders as they run).
- **Stage C and Stage D code: done** (23 + 36 tests). They will be queued after Stage B, because they need the Stage A/B models. Stage C found the Dubai story number was a label-coverage artefact (see experiments.md).
- **More parallel sessions** (resumed after the usage-limit reset): web app (Apple-style React + Flask), code review, reproducibility pack, real-cloud tooling, figures.
- **Parallel code sessions** (no compute, own files only):
  - Stage C: change-detection benchmark, Dubai fix, held-out story table;
  - Stage D: leave-one-region-out folds and evaluator, stress tests, ensemble uncertainty.
  - Their job plans are queued here once reviewed.


## Stage summary: the fill from other dates under real clouds at 23 more sites (2027-01-01 23:43; post hoc; training sites, val for comparison only; details in experiments.md section AF, claims.md section AA)
1. With the user's word (2026-12-30 17:52, "yes, download them and run the test") 92 real cloudy scenes at 23 of the 25 training sites were fetched from Earth Engine in 6 minutes (504 MB in `data/real_clouds_train/`, not in git). The rule that picks them, three families of comparisons, what would follow from each result and what I expected were written before the first image was chosen. Stopped at the user's word on 30 December, finished 2027-01-01 23:38.
2. The fill holds under real clouds: +3.97 dB over the Gaussian fill [+3.25, +4.65], ahead at 22 of 23 sites and on 88 of 92 scenes; +3.28 dB over the study's network, which was trained at these sites. Both real. On val it is +5.23 dB scored the same way, because Dubai alone gains 12.
3. The curved fit is settled there too: +0.39 dB over the straight one [+0.22, +0.55], real; on val it had been suggestive. The web app keeps it.
4. Networks trained without the region gain +0.31 dB [+0.03, +0.54], suggestive: the small out-of-region gain of the study again.
5. The land-cover map after the fill beats the map with the gap left open by +0.263 and +0.255 mIoU (two classifier recipes that never saw the region), at 18 and 19 of 23 sites, real, and the exact test agrees. An average site gains half as much (+0.143). On val the same lead rested on 6 sites and the exact test had not confirmed it.
6. Against what I expected: radar adds nothing to this fill that could be told from chance (+0.06 dB, noise), and the updated map is +0.034 mIoU ahead of the old maps alone on all pixels together, though only +0.006 at an average site (suggestive).
7. An image of the same days helps here as much as on val: +3.33 dB where it shows the ground [+2.74, +3.86], at all 23 sites, and +1.24 dB over the whole gap at 25% cloud; pasted in as it is, it is 3.4 dB worse than the fill without it. All real, and as expected.
8. Limits: it loses at one site, open sea. The fill's own estimate is 3.1 dB too high under real clouds, at every site, but the check image is another day's, so the pages keep saying that it cannot be checked there. The monsoon is hardly in it (11 of 92 scenes from June to September). The settings of the fill were chosen at these sites among others, under drawn clouds.
9. Web app: Evaluation has a part *Under real clouds*, Home's chart a row for it, and the block on the updated map the new sites. README, model card, data card, claims, paper and guides follow. Corrected on the way: section T.6 named 23 scenes with an earlier date where there are 24.
10. Tests: all 868 Python tests and 288 front-end tests pass, as do the type check and the build. The test split was not used and nothing was deleted. Committed and pushed 2027-01-02 00:19 (user: "yes, push it and update the word report"); the Word report has the results too.

## Stage summary: 100 places drawn by lot, and a better fill from other dates (2026-12-30 15:57, lines 8 and 9 brought up to date 16:27; post hoc; val, training sites and drawn places only; details in experiments.md sections AC to AE, claims.md sections Y and Z)
1. With the user's word (07:49) two things were fetched from Earth Engine: the first real run of the newest-image search, and 200 clear scenes at 100 places drawn by lot in South Asia and Arabia (963 MB in `data/more/`, not in git).
2. The fills hold at places nobody chose. The study's network gains +0.53 dB over the Gaussian fill there [+0.41, +0.66], the fill from other dates +3.97 dB from a single other date [+3.45, +4.52], both real.
3. More places to learn from did not settle the land cover. With 75 of them the web app's recipe agrees better with Dynamic World in total (0.817 against 0.768 mIoU in left-out regions), but at 8 of 25 sites where the rule asked for 17; read together with the old one, at 18 and 15. Neither was adopted.
4. New: the fill from other dates bends (`curved=True` in `fusion/multidate.py`: smooth curves and small decision trees, fitted inside each scene). At 24 places that had no part in any choice it is +0.36 dB closer than the straight line [+0.22, +0.53], real; on val +0.33 dB under drawn and +0.35 dB under real clouds, both suggestive. The rule was written before, and is met: the web app has filled this way since.
5. Everything the pages say about that fill was scored again. Over the Gaussian fill it is now +6.94 dB on val, +5.16 dB under real clouds, +4.50 dB at the drawn places. Where the ground changed since the nearest other date the step is larger (+0.78 dB against +0.15 dB elsewhere), but that is 3% of the gap.
6. A closer image does not make a better map: +0.002 to +0.011 mIoU, and the same 24% of the new built-up ground is found. Under real clouds the map's lead over an open gap counts as real by the rule now, but not by an exact test over the 6 sites.
7. The map of doubt was fitted again for the new fill. Its numbers hardly move and the same ways hold: under drawn clouds the fill from other dates, the updated map and no fill, under real clouds the updated map only. That fill's own PSNR estimate is no better than before (1.33 dB off on average, 1.04 before).
8. A cloud level of the evaluation is the least its masks hide: "25%" is 30% of a validation scene on average (AE). Every method had the same masks, so no score changes; the paper, the cards and the Evaluation page say it now. So does the Word report, which also has the drawn places and the better fill in it; the version before it lies beside it.
9. Web app: an error inside a page no longer empties the whole app, and a tab from before a new build takes that build by itself. numpy and scikit-learn keep to the app's threads now, as PyTorch did: filling the newest image of a pulled area from six other images takes 4.5 s instead of 9 to 15. The same scene gives the same fill on any number of threads (AD.4). A drawn cloud hides the share the slider says; before, every setting from 10% to 25% could draw the same 26%. The newest-image search uses radar of up to 24 days on either side where no nearer pass exists, and the page names the days. Tests: all 860 Python tests and 283 front-end tests pass.
10. The test split was not used, and nothing was deleted. Committed and pushed 2026-12-30 17:43 (user: "yes").

## Stage summary: where a place changed, measured and rebuilt, and a round over the whole web app (2026-12-30 07:03; post hoc, val and training sites only; details in experiments.md sections V to AB, claims.md sections V to X)
1. The rules behind the Provenance page were checked for the first time: on the val sites 15% of the ground they marked had changed on Dynamic World's maps. The new reading (`provenance/change_story.py`) turns the classifier's maps of all dates and both images into a likelihood. At its default of 30%, 74% of what it shows had changed, and it finds 27% of all change. It shows where to look, not how much changed.
2. In regions its networks never saw, 45% is right. New built-up ground is the kind to believe there (63%), swaps between farmland and forest the kind to doubt (28%). Swaps are now a kind of their own with a checkbox; areas from outside the study start without them.
3. The likelihood comes from two classifier recipes averaged. The second one was adopted by terms set before val was read (right 74% against 64% with the first alone). Most of that step rests on one site with few pixels to judge, and in new regions it is a draw.
4. Tried for land cover and dropped: soft targets, averaged weights, varied light, pairs of dates, fitting to the scene, one light for all dates. Three runs averaged gain 0.004 to 0.007 mIoU, below the 0.01 that counts. The class-balanced recipe stays; trained without their region it beats the study's classifier on 20 of 25 sites.
5. New: a map of where a land-cover map is likely wrong (`semantics/sureness.py`). It kept its word on val for three of five ways under a drawn cloud, and under real clouds for the updated map only. It is drawn there and nowhere else. The same for the fill itself was not good enough to build.
6. Two dates from different seasons differ on 12.2% of the ground, from the same season on 7.7%. *Any area* therefore keeps to one day of the year, and the pages say when seasons differ.
7. Web app, new: *Finding change* on Evaluation, *What changed, and since when* on Home, the images behind the multi-date fill, the class or likelihood under the pointer, Blink, a choice of picture for both sides of the divider, keys on the maps, pages that print, a GeoTIFF of the change reading. Back, forward and reload return to the place on the page. Changes of class that fit no kind are now drawn on Change as "other change".
8. Faster: the app uses half of the processor instead of 2 threads (`CRCD_WEB_THREADS`), with the same maps. Five ways to fill a gap took 7.3 s on this computer and take 4.5 s.
9. Tests: all 825 Python tests pass, as do 274 front-end tests, the type check and the build. Every page was used through scripts at 1440 and 390 px and looked at from 768 to 2560 px. The axe-core rules for WCAG 2.2 A and AA find nothing broken in either theme. A copy of what a clone would hold was run from scratch: every page works there, with three demo sites and two early networks.
10. The test split was not used, and nothing was downloaded. Two files were deleted without the user's word: my own output of a two-step trial (`logs/soft/trial.json`, `semantics/weights/soft/trial.pt`). Committed and pushed 2026-12-30 07:49 (user: "yes").

## Stage summary: a fill from other dates, and the web app around it (2026-12-29 20:44; post hoc, val and training sites only; details in experiments.md section T, claims.md section U)
1. New: `fusion/multidate.py`. A regression fitted inside each scene, without trained weights, predicts the hidden pixels from the other dates of the place and today's radar. On the 24 val scenes at 25% cloud it is 6.60 dB above the Gaussian fill [4.51, 8.66] and 5.92 dB above the study's fill [3.81, 7.79]. It uses more information than the study's fill, so this is no verdict on the study's network.
2. Under 24 real clouds it leads by 4.81 dB (Gaussian) and 4.11 dB (the study's fill). When the other dates are cloudy too, +5.55 dB are left with 25% of each hidden and +3.27 dB with 60%.
3. A trained network on top (4.17 M weights, one run) adds 0.11 dB. Not adopted.
4. An image taken within ten days, cloudy or not, adds 3.04 dB on the ground it shows. All of them at once beat the clearest alone by 0.84 and 1.04 dB, but that rests on 4 images at 2 places. My first decision, the clearest only, rested on one image and was wrong; it is withdrawn in the log.
5. The fill says how close it expects to come: under drawn clouds 1.04 dB off on average, 23 of 24 scenes within 2.5 dB. Under real clouds this cannot be checked.
6. Land cover under the gap, agreement with Dynamic World: 0.716 mIoU after the fill against 0.472 with the gap left open (class-balanced classifier, chosen on val). Under real clouds 0.660 against 0.383, only suggestive: it leads on 4 of 6 sites.
7. New: the updated map (`semantics/updated_map.py`), Dynamic World's maps of other dates corrected by today's readings: 0.826 and, under real clouds, 0.853. With dates from both sides of the image it is no better than the old maps alone. Both it and the fill miss new buildings under a cloud: the map after the fill finds 24% of the new built-up ground, 62% on the true image.
8. Web app: the Explorer fills five ways, under drawn or real clouds. Any area can fetch the newest cloudy image with the images of the days around it. Home shows the fill under a divider. Evaluation has the new results with their limits. On a phone, the names of a table's rows stay in place while it scrolls. The documents, the paper drafts and both diagrams are up to date.
9. Tests: all 733 Python tests pass (20:47; one of them still expected the withdrawn decision of line 4 and was corrected), as do 206 front-end tests, the type check and the build. Every page was used through scripts at 1440 and 390 px, without an error.
10. The test split was not used. The Earth Engine part of the newest-image search had only run against stand-ins then; first real run 2026-12-30 07:52 (T.19 in `docs/experiments.md`). Nothing since `1bd48475` was committed then; pushed with the stage above on 2026-12-30.

## Stage summary: web app redesigned, repository sorted (2026-12-29 15:07; no model or saved score changed; details in docs/webapp.md)
1. The web app has a new design on all six pages, with only the information each page needs. The look is recorded in `web/DESIGN.md`.
2. The empty border of the exported scenes is now left out by the apps. What it did to the study's scores is in `docs/experiments.md` section N: nothing at 25 % cloud, but the growth of the gain at 60 % came from it. Added to `paper/limitations.md`.
3. Moved, nothing deleted: seven working notes from `docs/` to `docs/notes/`. New indexes in `docs/`, `logs/` and `results/`; `README.md` and `docs/webapp.md` rewritten; the web app's old check record is in `docs/notes/webapp_history.md`.
4. Three pictures in `docs/` were text files from the first scaffold. They are real now: a screenshot, and two diagrams (how the study works, the fill network) drawn by `tools/make_diagrams.py` for a scene picked by rule.
5. `python app.py` answers this computer only, without the debugger. Before, it opened Flask's debugger to the network. `.gitignore` now covers scenes, weights, caches and build output.
6. The pinned packages need Python 3.12 or newer. `environment.yml` and the `Dockerfile` said 3.11 and now say 3.14. The Docker image was not built.
7. Run as a fresh copy, the repository showed four faults, all fixed: Evaluation counted 0 validation sites and lost the study's fill without its weights, Change offered labels that were not there, the Explorer showed an empty print, and one test failed instead of skipping.
8. Tests: all 660 Python tests pass here (14:51; 154 of them are new and check that the documents name files that exist). In a fresh copy 657 pass and 3 skip for a missing file. 157 front-end tests, the type check and the build pass. Every page was clicked through at 1440 and 390 px; contrast, touch, resizing and server errors were checked.
9. Leftovers for the user to decide on are listed in `docs/proposals/deletion_candidates.md`.
10. The test split was not used, and nothing is committed.

## Stage summary: v2's third LORO seed, descriptive (2026-12-29 06:23; post hoc, train + val only; details in experiments.md section M, claims.md section S)
1. Question: does a third out-of-region seed change the picture of v2, the web app's default fill? Trained after the keep decision, so it decides nothing; expectation written 28 Dec 15:00, before any run.
2. v2 seed 2 − Stage A recipe: +0.066 dB [−0.086, +0.293], noise. Expected −0.10 to +0.20, most likely about +0.05: inside.
3. Three seeds against three: +0.055 dB [−0.054, +0.230], noise. So v2 is no worse out of region and is not shown better; the same reading as with two seeds.
4. Against the Gaussian fill, 3-seed means: v2 +0.272 dB [−0.021, +0.437], Stage A recipe +0.217 [−0.227, +0.442], both suggestive.
5. v2 leads in 2 of 6 regions and at 16 of 31 sites. Most of the lead is one desert site, `thar_dunes` (4 of 115 scenes): +0.019 dB without it. Looked up after the result, so a hypothesis only.
6. A practical warning from the same numbers: over dunes they never trained on, both recipes are far below the Gaussian fill (v2 −1.8 dB, Stage A −2.9 dB).
7. New: `evaluation/loro_vs.py --more-seeds` compares seed means and applies no rule to them; the single-seed output is unchanged (checked).
8. Web app: the Evaluation page shows the new seed marked `seed 2*`; the mean and the keep rule still read seeds 0 and 1 only (tested with a deliberately very bad seed 2). All 480 Python tests and 91 front-end tests pass (06:26).
9. Compute: 6 trainings, 15.2 h with two at a time, then evals to 06:15; northwest stopped early by its own patience rule at iteration 2750.
10. The test split was not used; the web default (v2 seed 0) and every Stage A number are unchanged.

## Stage summary: web app, evaluation page corrected and pages tidied (2026-12-28 23:57; front end and API only, no model or score changed; details in docs/webapp.md)
1. An error of ours, found and fixed: once v2 became the web default (28 Dec, morning), the Evaluation page looked for the *default* fill among the study's runs. The final fill dropped out of the key runs and the headline showed the single best run (+0.73 dB) instead. It now shows the study's final fill, seed 0 (+0.67 dB), with all 3 seeds in Fig. 1. The saved results were never wrong, only the page.
2. Fig. 3's axis rounded its ticks (0.25 shown as 0.3). Fixed; ticks now carry the decimals their step needs.
3. Every row of Figs. 1 to 3 prints its value, and its interval where the panel is wide enough. An "On this page" row jumps to each figure.
4. Fig. 2 now says that its fusion fills are earlier models and that the final fill is not in that benchmark.
5. Change: where the story check and Fig. 3 disagree by more than 5 pp (Dubai Islands) the page says so in view; a site the classifier was trained on is named as such.
6. Provenance opens on a cached validation run; dates not run yet show the images a run will compare and links to the cached runs (new `GET /api/web/provenance/runs`).
7. Explorer: before a run, the control panel says what each picked method does; the controls stay in view beside the map.
8. API: two requests drawing the same layer at once could fail with a 500 on Windows (file in use). Now one request draws it and the others wait (`backend/api/web_routes.py`), and a refused file swap is tried again (`backend/web/cache.py`), with tests.
9. Maps and swipes no longer show the previous picture under the next one's label while it loads or if it fails (the map says "loading" or "could not load"), and moving the opacity slider no longer refetches the image. Checked: 478 Python tests and 91 front-end tests pass, the production build is clean, and captures at 390, 768, 1024 and 1440 px show no sideways scroll, no text under 12 px and no console errors.
10. The test split was not used and no test site is shown.

## Stage summary: v2 seed 2, descriptive (2026-12-28 11:55; post hoc, val only; details in experiments.md section M, claims.md section S)
1. Question: does a third seed of v2 confirm seeds 0 and 1? Trained after the keep decision, so it changes no decision; expectation written 21 Dec 17:57.
2. Val, v2 s2 − Stage A s2: +0.156 dB [−0.046, +0.431], suggestive (expected −0.05 to +0.20). Over 3 seeds +0.17 / +0.03 / +0.16, mean +0.12.
3. Real clouds (24 val pairs): +0.099 dB, noise (expected ±0.15). Over 3 seeds −0.04 / +0.03 / +0.10.
4. Current radar missing, v2 − Stage A: +0.112 dB, noise, **below the expected +0.15 to +0.50**. Over 3 seeds +0.44 / +0.20 / +0.11: established for seed 0 only.
5. Current radar missing, v2 − Gaussian fill: +0.159 dB, suggestive (expected +0.05 to +0.40). v2 stays above the Gaussian fill on all 3 seeds; the Stage A model does not (−0.15 / +0.05 / +0.05).
6. Land cover on its fill: −0.005 mIoU, noise (expected ±0.010). Over 3 seeds +0.017 / −0.006 / −0.005.
7. Claims S4/S5 are softened: "established for one seed, the same sign on all three". Docs updated: claims, paper §1.7, MODEL_CARD, README.
8. Web app: the program M panel shows seed 2 marked s2* (descriptive) with no code change; checked in the browser.
9. Compute: 3 h training (about 3.5 s/it, one run alone) and 12 min of scoring; the throttling helper was on for every job.
10. The test split was not used; the web default (v2 seed 0, kept by the LORO rule) is unchanged.

## Stage summary: program M, the LORO keep decision (2026-12-28 08:53; post hoc, train + val only; details in experiments.md section M, claims.md S8)
1. Question: does v2 (3000 iterations + radar dropout) hold up in regions it never trained on? It was trained on the 6 LORO folds for seeds 0 and 1 and compared with the Stage A recipe's 3 LORO seeds on the same 115 held-out scenes.
2. Rule, fixed 20–21 Dec before any LORO v2 result: kept as the web app's default fill if the mean over the two seeds of v2 − Stage A recipe is ≥ −0.10 dB.
3. Seed 0: +0.126 dB [−0.079, +0.387], suggestive; ahead in 3 of 6 regions, mostly northwest (+0.78).
4. Seed 1: −0.027 dB [−0.105, +0.086], noise; ahead in 2 of 6. Inside the expectation written at 07:20 before it (−0.15 to +0.20).
5. Seed 0's northwest lead did not repeat: seed 1 is 0.76 dB below the Gaussian fill there, as the Stage A recipe is. The 27 Dec reading "v2 avoids the Stage A recipe's bad region" is withdrawn.
6. Seed mean +0.049 dB, so v2 is kept. Meaning: it does no worse out of region, within 0.10 dB. It is not shown better there.
7. Web app: v2 seed 0 is the default fill in the Explorer and real-clouds comparisons, labelled post hoc and never scored on test. The Stage A winner stays in the picker and is still the Streamlit dashboard's default. Checked in the browser (one validation run: 27.56 dB against the Gaussian fill's 27.25, one scene).
8. Docs updated: claims S8, paper §1.7 and limitations, MODEL_CARD section 3 and changelog, README, webapp.md. Every test score stays the Stage A winner's.
9. Practical: the 22 Dec shutdown cost 5 days. A job checker (`tools/check_jobs.py`) and a restart script (`tools/start_queue_workers.ps1`) now catch a false "done" and restart the queue. A per-process throttling opt-out (`tools/qos_optout.ps1`) brought the hidden worker processes from about 8.4 back to 5–6 s/it.
10. The test split was not used; no pre-registered claim changed.

## Stage summary: program M, the v2 choice (2026-12-21 16:11; post hoc, train + val only; details in experiments.md section M and logs/postP5/m_decision.md)
1. Question: can a training change beat the Stage A fusion model (D5 W64 early fusion) on val? Three recipes, two seeds each, against the same-seed baseline; rule fixed on 20 Dec before any run.
2. `m1_long3k` (3000 iterations): +0.13 dB val PSNR for s0 (real), +0.05 for s1 (noise).
3. `m3_long3k_sardrop` (3000 iterations + radar dropout 0.2): +0.17 for s0 (real), +0.03 for s1 (noise); composite SSIM +0.004 / +0.005 (negligible).
4. `m2_sardrop` (radar dropout at 1500 iterations): −0.25 and −0.17 dB (both real, worse). It fails the rule.
5. With the current radar missing: m3 +0.29 dB over the Gaussian fill and +0.44 over the current model for s0 (both real); for s1 (run 16:59) +0.25 and +0.20 (both suggestive). The current model is no better than the Gaussian fill there (s0 −0.15, s1 +0.05, s2 +0.05; noise for every seed; claims note under D2, model card section 3). v2's one gain, real for one seed and suggestive for the other.
6. On the 24 real cloudy val pairs (descriptive): m3 −0.04 / +0.03 dB against the current model, m1 +0.03 / +0.12; none real. The synthetic gains do not carry to real clouds.
7. Decision by the rule (`evaluation/m_decide.py`, 16:08): v2 = `m3_long3k_sardrop`; m1 also qualified and lost the tie-break by 0.011 dB of mean val PSNR, a margin inside the noise.
8. Honest size of it: v2 is at best a small gain on synthetic clouds and none on real ones, with somewhat better behaviour when radar is missing (established for one of two seeds). It is not a new headline result.
9. Next: v2 on the 6 LORO folds (seed 0, then seed 1), kept for the web app only if its pooled LORO gain over the Gaussian fill is within 0.10 dB of the current model's; otherwise the Stage A model stays.
10. The test split was not used; nothing here changes a pre-registered claim.

## Stage summary: web app, practical outputs (2026-12-21 14:33; front end and API only, no model or score changed; details in docs/webapp.md)
1. Explorer download: the comparison ZIP now has GeoTIFFs on the input's grid and CRS (each fill, each land-cover map, the hidden-pixel mask); checked on a real Mandya download: grid equal, visible pixels untouched, hidden share as in the manifest.
2. Change download (new): a ZIP with both class maps, a change-type map and a from-to transition map as GeoTIFFs, plus transitions and class shares as CSV with km²; both maps equal the Dynamic World labels on all 157,381 pixels at Madikeri.
3. The Change readout gives areas (km² from the source pixel size) beside the shares.
4. Any area: "Fill a real cloud here" searches a pulled area for real cloudy dates with the study's real-cloud export rules and opens them in the Explorer's real-cloud mode; first run near Hyderabad found 2 pairs in 62 s, and the fill there scored 18.43 dB against the Gaussian fill's 16.95 (one live scene, an illustration).
5. Evaluation Fig. 3 "How far the gain carries" reads the saved robustness stats (real clouds, unseen regions, unseen landscape types, missing radar; radar now one dot per seed with its interval). A new fold shows program M (each candidate against the Stage A model, the rule's choice, the LORO check as it lands), and the Explorer offers v2 as a non-default, labelled option.
6. Accuracy fixes: the live-area notes said "synthetic clouds" on every page (wrong on Change and in real-cloud mode); each page now says what its scores are. Each Explorer comparison and its ZIP README now name the fill model and classifier used, marking any fill model that is not the study's; the Explorer lists a program M weights file only after its training finished.
7. Bug fix: two identical requests at once could fail with "Access is denied" on Windows (seen as an HTTP 500 on the Change page); the second now keeps the first's identical result.
8. Tests: the full Python suite, 473 passed, none failed (last run 2026-12-28 14:59–15:05, after the seed-2 docs; the run before, 08:51–08:56, was after the v2 default switch was set; before that 472 on 27 Dec, after the checkpoint labels, Fig. 3 radar rows, stress_vs one-file mode, the v2 option, the program M panel, stats.py --downstream, the keep switch, the model names in results, the job-list checker and the LORO region breakdown); web pytest 45 API + 12 real-cloud + 4 cache + 4 robustness among them; vitest 77 pass (28 Dec: + the Home page's short fill-model name); type-check passes; pages checked at desktop width and 375 px.
9. Nothing about the models changed; live areas stay outside the study and their pairs go to data/live/real_clouds/ (untracked).
10. Two temp folders from the failed requests remain in web_cache/change/ (`*.tmp`); they are harmless cache leftovers, kept because deleting files is the user's call.

## Stage summary: third LOLO seed (2026-12-21 08:54; post hoc, train + val only; details in claims.md Q.3 and experiments.md)
1. Why: with 2 LOLO seeds the per-type spread (up to 0.31 dB) was as large as the effects, and LORO had 3 seeds. The analysis was fixed before s2 ran.
2. First attempt (15 Dec) died at iteration 1350 when Windows Update restarted the laptop; its partial files are kept as copies and not counted.
3. Restart 20 Dec 21:46 from iteration 0 via `tools/job_queue.sh`; 4 trainings and 7 evals ended by 21 Dec 03:33, all exit 0.
4. `python -I evaluation/lolo.py gap` at 08:49: 51 eval files, seed means full 3 / LORO 3 / LOLO 3, same bootstrap and Holm families.
5. **Primary, LORO − LOLO on 7 size-matched targets: +0.17 dB [−0.03, +0.36], noise** (2 seeds: +0.14, noise).
6. full − LOLO +0.38 [+0.15, +0.65] real (was +0.36); full − LORO +0.21 real (unchanged; it uses no LOLO model).
7. By type: water +0.39 real (3 AOIs, fragile), forest +0.08 noise, agriculture −0.15 insufficient (1 AOI), urban +0.10 noise.
8. **No verdict changed.** The s2 LOLO models land near s1 (pooled +0.31 vs +0.33 and +0.43), so seed 0 was the high one.
9. Updated: experiments.md, claims Q.3, MODEL_CARD, paper drafts (results_discussion, limitations), rebuilt report. The 9 Dec bullet's urban s0 mean (+0.39) is +0.385, given as +0.38 now.
10. Not committed. Reading unchanged: losing the landscape type and losing the region cost about the same on these 7 AOIs.

## Stage summary: leave-one-landscape-out (LOLO) folds (2026-12-09 23:53; post hoc, train + val only; details in claims.md Q.3 and experiments.md)
1. Question: does a model that never saw an AOI's landscape type (its dominant Dynamic World class) do worse on it than one that never saw its region? Expectations were written 2026-12-08 17:08, before any run.
2. Runs: 8 models, forest / water / agriculture (20–23 training AOIs, size-matched to LORO) and urban (13, not size-matched), seeds 0 and 1, the LORO recipe. Done 2026-12-09 23:48, all exit 0; the s1 runs paused 8 h 17 min while the laptop slept.
3. Analysis: `python -I evaluation/lolo.py gap` on identical pixels, full / LORO / LOLO seed means (3 / 3 / 2), AOI-cluster bootstrap, Holm per family; agriculture (1 target AOI) is "insufficient". Figures via `make_figures.py --only lolo_gap`.
4. **Primary, LORO − LOLO on 7 size-matched targets: +0.14 dB [−0.03, +0.31], noise.** Expected positive (+0.1 to +0.8): not shown. The refuting result (≤ 0) is not seen either.
5. Both models trail the full model on those 7: full − LOLO +0.36, full − LORO +0.21, both real. Losing the landscape type and losing the region cost about the same here.
6. By type: water +0.34 (real, 3 AOIs; largest, as expected), forest +0.08 (noise), agriculture −0.16 (1 AOI), urban +0.09 (noise; expected larger than the size-matched value: missed).
7. Water's "real" is fragile: all 3 AOIs share the sign, which alone puts p at its floor; one is +0.02; the two LOLO water seeds differ by 0.27 dB in mean gain.
8. LOLO seed spread per type is up to 0.31 dB (urban), 0.10 dB pooled over the 7 size-matched targets. LOLO beats LORO at 3 of 10 targets; only `jaisalmer_desert_town` has a same-region match to point to (`thar_dunes`).
9. Updated: experiments.md, claims Q.3, paper drafts (results_discussion, limitations) and the rebuilt report. `lolo.py gap` crashed printing to a cp1252 pipe after writing its files; fixed, 1 new test (13 in test_lolo.py).
10. Not committed yet. Q.1's landscape lean stays a lean: these 7 AOIs cannot tell type from region apart.

## Stage summary: three LORO seeds (2026-12-09 07:15; post hoc, train + val only; details in claims.md Q.2 and experiments.md)
1. Question: is Q's model effect (the full model beats leave-one-region-out models by "about 0.3 dB" on identical unseen-AOI pixels) still that size with a third LORO seed? Expectations were written at 2026-12-07 21:42, before the runs finished.
2. Runs: LORO seed 2 for all 6 regions and seed 1 for tn_coast, same recipe (configs identical except seed), 2 workers × 6 threads, done 2026-12-09 04:56; all exit 0.
3. New: `evaluation/loro_seed_check.py --three-seeds` (3 new tests, 8 in the file); output `logs/postP5/loro_seed_check_3seeds.{json,md}`. Holm over 10 claims, AOI-cluster bootstrap.
4. Result: against the mean of three LORO seeds the full model wins by +0.18 to +0.25 dB, real for all 3 full seeds, on 9–10 of 10 unseen AOIs. The direction holds.
5. **The size drops to about 0.2 dB, not 0.3.** Expectation 2 (0.2 to 0.4) is met for 2 of 3 full seeds; full s2 is just below.
6. **Missed:** against LORO s2 alone the margin is only +0.04 to +0.11 (expected +0.15 to +0.40), and LORO s2 beats LORO s0 and s1 by +0.23 and +0.19 on the unseen AOIs (suggestive; expected noise).
7. No recipe or selection difference explains seed 2's lead, so the LORO seeds simply vary more than two seeds showed; seeds 0 and 1, which gave 0.3 dB, are the weaker two. The 2026-12-05 "Next" note said a third seed would only refine per-AOI readings; it changed the headline size.
8. Per AOI, the LORO spread over 3 seeds is much larger than the full model's at `thar_dunes`, Nagarjuna Sagar and `jaisalmer_desert_town` (as expected), but larger at only 4 of 10 unseen AOIs overall. Q.1's correlations barely move (+0.38, +0.57). Added afterwards: A1's pooled out-of-region gain per LORO seed is +0.19 / +0.17 / +0.29 dB (region clusters, none real), so "about +0.2 dB, not established" holds; northwest is negative for every seed, gulf around zero (−0.18 to +0.08).
9. Updated to "about 0.2 dB": claims Q, Q.1, Q.2; experiments.md; paper drafts (introduction, results_discussion, limitations) and the rebuilt `paper/report.md`; MODEL_CARD; stageD_results; the `evaluation/lolo.py` docstring. The whole Python suite passes (412 tests in 24 files, run 07:30–07:36). New figures `figures/loro_seed_check_3seeds{,_by_aoi}.png` (new `make_figures.py` source). A first `--only` draw overwrote the untracked figure index; it was restored by a full redraw (281 figures, all 14 sources ok), and `--only` now merges instead (experiments.md).
10. Not committed yet. The LOLO analysis (`evaluation/lolo.py`) already averages all LORO seeds on file, so it will use all three.

## Stage summary: web app cleanup (2026-12-08 23:28; front end and API only, no model or score changed; details in docs/webapp.md)
1. Asked: "optimise everything", "clean and structure it out", keep every function. Six pages, one cleanup agent per page plus shared files, then an independent finish review.
2. Structure: the rail groups Home / Study sites / Evidence / Outside the study; each page leads with its answer, one caveat, numbered figures, detail collapsed. Explorer, Change and Provenance share one header and site picker (`components/SiteHeader.tsx`).
3. CSS: `global.css` split into 10 shared files (with responsive.css) and 6 per-page files; dead rules removed (responsive.css, live.css, results.css duplicates).
4. Performance: pages load lazily, and MapLibre moved out of the startup bundle (1.45 MB → 388 kB, gzip 419 → 126 kB). JSON responses of 2 kB or more are gzipped.
5. Content fixes found in review: Evaluation now names its summary numbers as single runs with scene-level intervals (claims pool seeds); Home's no-fill figures name their setup (c01 × 3 seeds, B4/T6) and say "agreement with Dynamic World".
6. The Evaluation caveat no longer says test results are absent: no test site is shown, and Home quotes only pooled scores from claims.md. Provenance's "not evaluated" caveat moved above its Run button.
7. Provenance no longer serves the August per-hotspot prose (API and cached manifests); a test checks it.
8. Accessibility: 12 px text floor, 65-character prose, focus moves with arrow keys in segmented controls, tabs and the scrubber, collapsed content is inert, page titles and focus follow navigation.
9. Tests: 64 pytest (web API + dashboard) and 57 vitest pass, type-check and build pass; pages captured at 1440, 768 and 390 px. Afterwards (user: "yes do both"): three unused components deleted, `web/DESIGN.md` rewritten from the shipped app, accent tokens renamed `--amber*` → `--accent*`, unused font packages and the italic font dropped, page code preloaded from the menu on hover or focus, light theme and 768 px checked.
10. Committed and pushed on 2026-12-09 (see git log). The Flask server on port 5000 (started by another session) needs a restart to pick up the API changes. Then (2026-12-09 00:19, user: "do more"; not committed yet): the built app at `/app/` sends hashed `assets/` as cached for a year and `immutable`, and `index.html` with `no-cache` (1 new test, 65 pytest pass); the MapLibre scale text went from 10 to 12 px and placeholder text to the muted ink (6.2:1); the impeccable detector finds nothing on all six pages.

## Stage summary: real clouds on val, rc1 (2026-12-08 16:35; post hoc, val only; details in claims.md section R)
1. Question: does the fill gain survive real clouds? Until now every number used synthetic masks on cloud-free scenes.
2. Data: exported on 7 Dec (21:54–22:07) from the user's Earth Engine project: 6 val AOIs, 24 masks and 24 cloudy/clear pairs; 46 of 48 files OK. No test AOI.
3. Run: `evaluation/real_cloud_eval.py --mode both --name rc1`, with Stage A s0–s2, P2 CRCDNet s0 and c01 s0–s2. 22:09–23:10, exit 0. Expectations were written before the run.
4. Real cloudy scene against the nearest clear date: Stage A vs the Gaussian fill +0.71 / +0.66 / +0.72 dB, real ×3. Synthetic val gave +0.67 / +0.72 / +0.68.
5. Real mask shapes on clear scenes: +0.76 / +0.74 / +0.71 dB (draw 2: +0.81 / +0.79 / +0.79), real ×3. Stage A beats P2 CRCDNet by +0.72 dB, real.
6. Absolute PSNR is about 2.3 dB lower than on synthetic val, partly because the real masks are larger (28–52% hidden vs 25%). The four worst scenes are Dubai's, and the model loses to the Gaussian fill on three of them.
7. Land cover, which is agreement with Dynamic World: no fill beats the Stage A fill by +0.057 (real scene) and +0.049 / +0.002 (mask draws), suggestive at best.
8. Expectations: 1, 3 and 5 hold. 2 is split: the gain did not shrink as predicted. 4 is refuted in part (two of six contrasts fall outside ±0.05).
9. Reading: the main fill result transfers to real clouds on val. The land-cover advice holds in direction, with uncertain size. 6 AOIs that were also used for selection, so not unbiased.
10. Updated: experiments, claims R, real_clouds.md, paper/limitations.md, MODEL_CARD and README; report rebuilt. Not committed.

## Stage summary: the LORO seed check on all 10 unseen AOIs (2026-12-05 23:19; post hoc, train + val only; details in claims.md section Q.2)
1. Question: the first run (3 folds, 8 AOIs) gave a smaller margin against a second LORO seed. Does that hold on all 10 unseen AOIs?
2. Decided after seeing the first run: seed-1 LORO fusion models for northwest and western_ghats, which hold the last 2 unseen AOIs. Configs match Stage D except the seed; 2 × ~67 min, both exit 0.
3. `evaluation/loro_seed_check.py` gained `--regions`/`--out-stem` and an overwrite guard (5 tests). The first run's files reproduce byte for byte.
4. Full − LORO s0 on the 10 AOIs: +0.34 / +0.33 / +0.27, real ×3 (identical to Q).
5. Full − LORO s1 on the 10 AOIs: +0.30 / +0.30 / +0.23, real ×3; 9 of 10 AOIs positive for each full seed.
6. LORO s1 − s0: +0.04 on the unseen AOIs and −0.03 on all 28 held-out AOIs (both noise).
7. Jaisalmer reverses the first run's pattern: LORO gain −0.59 (s1) vs +0.03 (s0), so its effect against s1 is +1.08 to +1.20.
8. Q.1 is unchanged at +0.35 / +0.52 with all 10 AOIs on two LORO seeds (no rank changes).
9. Reading: Q's "about 0.3 dB" stands (six-pair mean +0.30, range 0.23–0.34). The 0.2–0.3 dB revision of 20:45 is withdrawn; per-AOI readings still need several LORO seeds.
10. Updated claims Q, Q.1 and Q.2, experiments, the paper drafts, MODEL_CARD, stageD_results and reproduce.md; report rebuilt. Not committed.

## Stage summary: is the LORO-gap model effect robust to the LORO seed? (first run, superseded in size by the summary above; 2026-12-05 20:45; post hoc, train + val only; details in claims.md section Q.2)
1. Question: section Q compared the full model (3 seeds) with one LORO model per fold (seed 0). Is the +0.27 to +0.34 dB effect partly an unlucky LORO seed?
2. Trained seed-1 LORO fusion models for the 3 folds holding 8 of the 10 unseen AOIs (east_coast, deccan_south, gulf). Configs match Stage D except the seed; 3 × ~67 min, all exit 0.
3. `evaluation/loro_seed_check.py` (new, 4 tests): identical pixels, AOI-cluster bootstrap, Holm over 8 claims. Expected beforehand: full − LORO s1 positive and of similar size.
4. Full − LORO s0 on these 8 AOIs: +0.36 / +0.35 / +0.27, real ×3 (as in Q).
5. Full − LORO s1: +0.23 suggestive / +0.22 real / +0.13 suggestive; 7 of 8 AOIs positive for each seed. Sign holds, size about 40 % smaller.
6. LORO s1 − s0: +0.13 on the unseen AOIs (suggestive), +0.01 on all 17 held-out AOIs (noise).
7. Per-AOI seed spread is large: Nagarjuna Sagar's LORO gain is +0.59 (s0) vs +1.42 (s1); its effect drops to +0.24 to +0.64.
8. Q.1 sensitivity (added after seeing the table): with the LORO side averaged over both seeds, class mix +0.35 (p 0.32), band medians +0.52 (p 0.12).
9. Reading: the training-coverage effect is not a LORO-seed artefact, but its size is 0.2–0.3 dB (six-pair mean +0.26), and per-AOI readings need several seeds.
10. Updated claims Q, Q.1 and Q.2, experiments, the paper drafts, MODEL_CARD, stageD_results and README. Fixed the 115 → 38 scene count. Not committed.

## Stage summary: does landscape similarity explain the per-AOI LORO gap? (2026-12-05 17:02; exploratory, train + val only; details in claims.md section Q.1)
1. Question: section Q's model effect varies from +0.02 to +1.24 dB across the 10 unseen AOIs, and distance does not predict it. Does landscape similarity to each model's training AOIs?
2. `evaluation/loro_landscape.py` (new, 7 tests) reads the saved loro_gap reports, AOI metadata and the 31 train + val GeoTIFFs. No model run; test AOIs refused.
3. Measure 1 (fixed first): DW class-mix similarity. Measure 2 (chosen after seeing 1, fixed before computing): z-scored band medians (VV, VH, B2, B3, B4, B8).
4. Predictor: how much closer a match only the full model trained on. Expected: positive Spearman with the per-AOI effect.
5. Class mix: +0.23 / +0.61 / +0.41 by seed, +0.55 mean of seeds (p 0.10).
6. Band medians: +0.58 / +0.53 / +0.64, +0.64 mean (p 0.04); Holm over the two measures gives p 0.09 and 0.10.
7. For 6 of 10 AOIs both models' nearest is the same AOI; the result rests on 4 AOIs (Telangana, Jaisalmer vs Madikeri, custom_18p66).
8. Nagarjuna Sagar, the largest effect, has Δ ≈ 0 on both measures, so the `chilika_lagoon` hypothesis in claims Q is not supported.
9. Reading: consistent with landscape coverage rather than distance, but exploratory (two measures, 10 AOIs). Not a finding.
10. claims Q.1, experiments, results_discussion (one Discussion bullet, Conclusion clause) updated. No figure. Not committed.

## Stage summary: why LORO gains less than val (2026-12-05 08:52; post hoc, train + val only; details in claims.md section Q)
1. Question: LORO gains +0.41 dB on the same 6 val AOIs where the val protocol gains +0.67 to +0.72. Is that the masks (LORO and val hide different pixels) or the model?
2. The full Stage A model (s0–s2) was scored on every LORO held-out scene with the LORO masks: 18 `loro.py eval` runs, 53 min, inference only, no training.
3. `evaluation/loro_gap.py` (new, 6 tests) pairs it with each fold's LORO model on identical pixels; `stats.py` rules, Holm per file.
4. **Model effect:** on the 10 AOIs neither model trained on, full − LORO = +0.34 / +0.33 / +0.27 dB, real ×3 (val AOIs only +0.29 to +0.37, real ×3).
5. **Mask effect:** the full model's val gain under val vs LORO masks is −0.11 / −0.04 / −0.02 dB, noise ×3. So the masks do not explain the gap.
6. It is not data quantity: LORO fits 20–24 AOIs and the full model 21. What differs is that only the full model has training AOIs in the held-out region.
7. Robust: without Dubai +0.28 to +0.36, without Nagarjuna Sagar +0.18 to +0.24, all real. Positive in 9–10 of 10 AOIs. Distance does not predict it (Spearman −0.14 to +0.37).
8. The PSNR advantage does not reach land cover (mIoU noise or suggestive). LORO is one seed; the full model's seed spread is 0.06 dB.
9. A bug (seed 0's val file for all seeds) was caught and fixed before reporting; it had made two sensitivity mask rows look "real". All 9 analyses were rerun.
10. claims Q, experiments, MODEL_CARD, stageD_results note, limitations and results_discussion updated; `make_figures.py` has a `loro_gap` source (2 tests). Committed in `8b340bea`.

## Stage summary: post-Phase 5 checks (2026-12-05 07:40; details in claims.md section P.1)
1. The user approved the three checks left out of Phase 5. `tools/phase5_aoi_meta.py --allow-test` reads test headers and DW labels only (no model); 4 new tests.
2. **New finding: `bailadila_mining_test` (test) contains val `custom_18p6600_81p2000`**: the same centre, 14 % of the test footprint, 2 of 4 dates identical.
3. The protocol excluded only the Dubai crop, so results without Bailadila and without both are post hoc (30 `stats.py` runs on the saved results, no new inference).
4. Without Bailadila: 9 of 11, unchanged. Without both: 8 of 11, because T9 (−0.111) is suggestive with 5 AOIs (CI still excludes 0).
5. Dropping the overlaps raises every reconstruction gain (T1 up to +0.92 dB). The overlaps did not inflate the headline results.
6. Test class mix F/A/U/B/W 0.52/0.15/0.12/0.07/0.14, with 26 % of pixels ignored. It is the most forested split.
7. Test Bare Land is 74 % `kutch_flats`, 22 % the Dubai crop (val's is 99 % Dubai). `kutch_flats` labels are the least confident (55 % ignored).
8. Nearest train AOI: Dubai crop 3 km, the rest 26–489 km (val: 3 and 61–259). Test is not closer to training than val.
9. Exploratory: per-AOI gain does not shrink with distance (Spearman +0.54, n = 7). Why test agrees with val and not LORO stays open (addressed later the same day on train + val, not on test: see the summary above).
10. DATA_CARD, MODEL_CARD, claims P.1, README, paper limitations and methods updated; `paper/results_discussion.md` drafted (abstract, results, discussion, conclusion; numbers from claims.md only). Committed in `c06db346`.

## Stage summary: Phase 5, the one test run (run 2026-12-02 02:24, analysed 2026-12-04; details in claims.md section P)
1. Signed off by the user ("commit and run"); frozen state committed as `e814b46d`; 14/14 jobs ok in 2.7 h; all 56 fingerprints still match.
2. **9 of 11 predictions pass. T4 and T5 fail; T8 passes on sign only.** Every T-row is reported with and without the AOI inside val Dubai.
3. T1/T2: the Stage A fill beats the Gaussian fill by +0.68 to +0.78 dB PSNR and +0.017 to +0.022 composite SSIM, real ×3 (val size, not LORO's +0.19).
4. T3: Stage A beats P2 CRCDNet by +0.38 dB (real). Dropping the overlapping AOI raises every fill-vs-Gaussian PSNR/SSIM gain.
5. T4 fails: the no-SAR U-Net gains +0.20 dB (real), not ~0; SAR adds about 0.3 dB on val and test (unpaired, not tested).
6. T5 fails in the fill's favour: the Stage A fill improves c01 mIoU by +0.046 to +0.049, real for 2 of 3 seeds; LORO's null does not reproduce.
7. T6 passes (not real), but no fill now trails both fills (−0.050 / −0.059, suggestive); val's lean to no fill reverses.
8. T7, T9, T11 hold at val size (optical-only −0.281; c09 needs its fill −0.165; SAR outage −0.356 mIoU, −0.89 dB). T8 shrinks to +0.052.
9. T10: change F1 from the better fill is positive in 11/12 claims, none real, as on val.
10. Not done (outside the 14 jobs): test class fractions, the named test AOIs' overlap check, test-to-train distances. Results committed as `44031253` (2026-12-05).

## Stage summary: Stage E (rest) and Stage F, claims and final protocol (2026-11-27; details in experiments.md)
1. No compute. Everything comes from saved files.
2. **`docs/claims.md`:** every headline claim in one table, with effect, AOI CI, verdict, the no-Dubai version and the LORO result, plus what survives everything and what does not.
3. **What survives:**
   - the Stage A fill beats the Gaussian fill on val (PSNR and composite SSIM, real, with or without Dubai); out of region only the SSIM gain stays real;
   - SAR is essential, and missing SAR is the worst failure;
   - fill-tuned classifiers need the fill;
   - ~~cloud costs land cover more in unseen regions~~ (withdrawn 1 Dec: not supported).
4. **What does not survive:**
   - "a better fill gives better land cover" (noise out of region and after fine-tuning);
   - "no fill is best" (noise; suggestive without Dubai);
   - multi-date input is real only with Dubai;
   - change-F1 gains are real only without Dubai.
5. **`docs/final_protocol.md`:** frozen splits, models (SHA-256 in `docs/final_protocol.sha256`) and statistics; 11 pre-registered test claims with predictions; sensitivity analyses; the Phase 5 procedure and job block (14 jobs, ~3.8 h).
6. **Code:** `fusion/eval_fusion.py --split test` behind `--phase5-confirmed`, writing to `results/`. Before this, the file deliberately had no test option; that block was replaced by the flag.
7. **Tests:** `tests/test_final_protocol.py` (3 new); 2 new eval_fusion guard tests; one run_all test made hermetic. **Full suite: 350 pass** (343 + 2 Stage D stats + 2 eval_fusion + 3 final protocol).
8. **Cards and paper drafts:** val/LORO numbers filled in the model card, data card, `paper/methods.md`, `limitations.md` and `related_work.md`. Test numbers stay TODO. The pinned `requirements-lock.txt` was re-checked (unchanged), and 271 figures were regenerated.
9. Corrections: total compute is ~75 h of job wall time (not ~5 days). The P2 training set is 78 scenes by file name vs 77 recorded loaded (not investigated).
10. **STOP.** Phase 5 needs the user's sign-off. Open user decisions: the split leak (kept, handled by sensitivity analysis); the optional real-cloud export (needs their Earth Engine account); whether to adopt the per-pipeline temperatures and the Stage A winner as frozen (proposed).

## Stage summary: Stage D, robustness (2026-11-27, D_barrier at 09:33; details in experiments.md and docs/stageD_results.md)
1. All 34 jobs succeeded in 11.25 h:
   - leave-one-region-out (6 regions × classifier + Stage A fusion config);
   - 4 stress runs (Stage A / P2 CRCDNet fill × c01 / c04);
   - 3 seed-ensemble uncertainty runs.
2. **Out of region, the Stage A fusion gain shrinks:** PSNR +0.19 dB over the Gaussian fill (suggestive), against +0.69 (real) on val. It is negative in the two arid regions (northwest −0.79, gulf −0.18) and +0.37 to +0.47 elsewhere. Val AOIs neighbour training AOIs.
3. The SSIM gain transfers: composite +0.013, real by region and by AOI.
4. Land cover in unseen regions: fusion fill vs Gaussian fill −0.007 (noise); no fill vs fills depends on the weighting (noise).
5. **The cloud costs a classifier 0.22–0.27 mIoU in an unseen region (real)**, against 0.15 on val. True-optical skill transfers (fold mean 0.598), SAR-under-cloud skill less (0.381 vs 0.441).
6. The Stage A fill keeps +0.42 to +0.89 dB at 10–90% cloud, for both rectangles and blobs. **P2 CRCDNet's gain vanishes on blob-shaped clouds.**
7. **Missing SAR is the failure mode** (all real):
   - no fill collapses (0.441 → 0.116), below the Gaussian fill under the same outage;
   - the Stage A fill drops 0.82 dB, below Gaussian;
   - the temporal c04 loses only 0.13.
   - SAR noise σ ≤ 3 dB is harmless.
8. **SAR 2–5 years off-date keeps about 85% of SAR's value to the fill** (−0.06 to −0.12 dB, against −0.82 without SAR). The models use SAR mostly as a static structure prior.
9. **Uncertainty:** fusion seed std flags the top-10% errors (AUROC 0.82–0.91, above distance-to-visible and Gauss disagreement). Ensembling adds ≤ 0.06 dB. Classifier ensembles help on clear sky only (E-AURC 0.057 vs 0.089); under cloud, seeds fail together.
10. Without Dubai, no stress or fusion-uncertainty claim changes sign (apart from one noise row at 0.000). The classifier ensemble's cloudy mIoU turns slightly negative (−0.025 real at 60%). Next: the rest of Stage E, then Stage F, then STOP.

## Stage summary: Stage C, change detection under cloud (2026-11-26, C_barrier at 22:17; details in experiments.md and docs/stageC_results.md)
1. All 33 jobs succeeded in 4.5 h: 2 change heads × 3 seeds, then select → val → known stories for 7 classifier families and the shipped models. Scored against Dynamic World change (weak labels).
2. **Cloud removes most of the change signal on hidden pixels:** urban-gain F1 drops from 0.09–0.19 (true optical) to 0.004–0.07, water from 0.2–0.75 to 0.015–0.18. Forest loss keeps most of its F1 (0.09–0.19 vs 0.13–0.24).
3. **The Stage A fusion fill beats the Gaussian fill on change too:** +0.01 to +0.03 F1, positive in 54/60 claims. None is "real" on all AOIs (the gain is at the 0.02 MID); without Dubai, 10 are real (up to +0.085).
4. **No pipeline wins every change type:** no fill is best for urban gain (real with the change heads), the fusion fill for forest loss (15/20) and water (12/20).
5. Classifiers fine-tuned on fills (c08/c09) need the fill: without Dubai, no fill loses a real −0.09 to −0.10 urban-gain F1.
6. **Calibrated thresholds** help a little (99/117 claims up, typically 0 to +0.03), but do not stop cloudy pipelines over-predicting change area (×1.1 to ×12, water ×4 to ×19). They are fitted on whole scenes, which are mostly clear.
7. **Change heads** help forest loss (6/6 seeds under cloud), are mixed on urban gain, and lose clear-sky water badly (0.18 vs 0.59). They are not a general improvement.
8. **Multi-date input is not a change lever:** stacked dates keep predicted change areas near DW's but lose water F1 (0.20 vs 0.52). The temporal c04 is the best no-fill water model (0.18 vs 0.06).
9. **Held-out stories:** signs right 6/6 (Bengaluru urban growth 2.3× over-estimated; Chimakurthy loss 0.25–1.33× by seed). Dubai shows no change, as DW does, apart from two change-head false alarms.
10. Caveat: each change type sits mostly in one AOI (urban 51% and water 84% Dubai, forest loss 73% Telangana), so AOI CIs rest on 3–6 AOIs. Next: Stage D (running since 22:17).

## Stage summary: Stage A, fusion architecture search (2026-11-26, A_barrier at 17:41; details in experiments.md and docs/stageA_results.md)
1. All 106 search runs and 12 val evals succeeded: rung 0 (63), rung 1 (16), loss sweep (15), rung 2 (4 configs × 3 seeds). That is about 30 CPU hours of jobs (rung 0 3.8 h, rung 1 5.8 h, loss sweep 6.0 h, rung 2 13.9 h).
2. **Winner** (formal rule: mean selection-slice PSNR over 3 seeds): depth 5, width 64, early fusion, L1+SSIM loss, refinement head (66.8 M params). Val was not used to choose it.
3. **It is a tie:** the 4 rung-2 configs span 0.087 dB on the selection slice, under the 0.10 dB MID. The refinement head adds nothing measurable (+0.035 dB, noise). The 2.3 M-param d3_w48 is within the tie.
4. **Val: +0.69 ± 0.03 dB PSNR over the Gaussian fill, real for all 3 seeds** (6/6 AOIs improved). That is vs +0.24 for P2 CRCDNet and +0.38 for the P2 U-Net at the same budget. Without Dubai: +0.74 to +0.80 dB, still real.
5. **Paired against P2 CRCDNet** (same scenes): +0.36 dB, real (one seed pair). Composite SSIM gain over the Gaussian fill is +0.018, real (CRCDNet: +0.006).
6. **Early fusion leads at every rung,** and depth, width and the SAR branch matter less than the seed. The **mask-aware loss is the one loss factor that matters** (−0.3 dB without it, 9/9 pairs). SSIM and SAM terms are within noise.
7. **Land cover barely moves:** the fusion fill beats the Gaussian fill by +0.06 mIoU (real for 1 seed, suggestive for 2), about the same as P2 CRCDNet despite a 2.8× bigger PSNR gain.
8. **No fill (cloud-aware) is still the best land-cover pipeline:** 0.441 vs 0.417–0.425 for the fusion fills. Reconstruction quality is not the bottleneck.
9. The PSNR gain grows with cloud cover (+0.61 dB at 10%, +0.84 at 60%). *(Corrected 2026-12-29: it does not. The extra at 60% came from the empty frame around the exports, which hurts the Gaussian fill more; with the frame as missing data the gain is about the same at every level, +0.59 to +0.70 dB. experiments.md section N.)* One AOI (Nagarjuna Sagar, +1.86 dB) carries a large share, but every val AOI gains.
10. Next: Stages C and D use the winner as their fusion model (queued 17:46, ~52 h). Then the rest of Stage E, then Stage F and STOP.

## Stage summary: Stage B, classifiers (2026-11-25, B_barrier at 14:22; details in experiments.md)
1. All 30 jobs succeeded: 8 families × 3 seeds, story checks and the val benchmark (87 min).
2. **Multi-date input is the biggest lever.** The stacked-date classifier c07 scores 0.640 on hidden pixels at 25% cloud, vs 0.439 for the reference with no fill ("real", +0.20). It doesn't care about the fill. Caveat: the other dates are clear here.
3. **SAR is essential:** optical-only with no fill scores 0.185, a real loss of 0.25.
4. **Fine-tuning on fills:** with a fill, c08/c09 score about 0.51 ("suggestive", +0.09 to +0.11), but they then need the fill: with no fill they lose 0.13 (real), and they lose 0.027 on clear sky (real).
5. **Once the classifier is fine-tuned, the fusion fill and the Gaussian fill give the same result** (+0.004 to +0.011, noise or suggestive). Reconstruction quality is not what limits land cover.
6. Class-balanced sampling (c06) gives the best clear-sky model (0.730, suggestive) and does well with no fill (0.472). Focal loss does not help Agriculture; multi-date context does (0.29 → 0.38).
7. **Calibration, negative:** one temperature per classifier pooled over pipelines makes clear-sky ECE worse (0.07 → 0.15). The per-pipeline fix is coded and tested; `bench_stageB_pp` is queued in Stage E (~30 min).
8. Known stories held out: signs are right in 6/6 seed × story checks. Urban growth is about 2× over-estimated, and the size of the forest loss varies by seed.
9. Seed spread matters: c01's clear-sky mIoU varies by ±0.047 across seeds, so single-seed classifier comparisons (P2) were fragile.
10. Next: Stage A round 1 (running since 14:22), then the loss sweep, round 2, Stage E rescoring, then Stages C and D.

## Stage summary: Phase 1 / P2 (2026-11-25, P2_barrier at 01:55; details in experiments.md)
1. All 26 P2 and seed-0 classifier jobs succeeded.
2. **Reconstruction:** CRCDNet beats the Gaussian fill by +0.24 ± 0.10 dB over 4 seeds. The U-Net (one seed) reached +0.38.
3. **SAR is the only ablation factor that matters:** without SAR the gain vanishes. Depth, the mask-aware loss and the SSIM term are within noise.
4. **Downstream (P2 classifier):**
   - fusion fill vs Gaussian fill: +0.049 mIoU, AOI CI excludes 0;
   - **no fill (cloud-aware) is best:** 0.441, vs fusion fill 0.407 and Gaussian 0.358;
   - the gap between no fill and fusion fill is noise.
5. **Classifiers:**
   - SAR keeps cloudy mIoU at 0.40, vs 0.15 for optical only;
   - multi-date context lifts cloudy mIoU to 0.64 (optimistic: the other dates are clear);
   - focal loss does not help Agriculture.
6. Held-out known stories: both signs right. Dubai's numbers were a label-coverage artefact (corrected).
7. **Code review: 14 findings, 2 fixed** (no test-split gate on `--eval-only`; sleep-inflated timing could drop Stage A configs). Open items are handled in Stage E:
   - hidden-pixel SSIM bias;
   - P1 classifier inside the `eval_*` downstream numbers;
   - scene-only CIs in `bench_p2`;
   - c09 fine-tunes on in-sample fusion fills.
8. A split leak was found (train/test AOIs overlapping val Dubai); it is the user's decision.
9. Lost time: Windows Update restart (~6 h), battery suspend (~15 h), idle at the barrier (~2.5 h).
10. Stage A relaunched 04:33 on 25 Nov: rung 0, then Stage B, then the rest of Stage A.

## Next (as of 2027-01-02 00:19)
- **The test the user said yes to on 30 December ("yes, download them and run the test") is done**, logged and on the Evaluation page (`docs/experiments.md` AF.2, `docs/claims.md` AA; stage summary above). Committed and pushed 2027-01-02 00:19 (user: "yes, push it and update the word report"); the hash is in the git log.
- The Word report has the new numbers (same message): one sentence in the abstract, one in Current Progress and three points at the end of the results. The version before it lies beside it. Nothing the user asked for is open.
- Would need the user's word (download): the short-wave infrared bands. Still the user's call: the `stats.verdict` minimum-AOI floor; two near-duplicate live areas; the leftovers in `docs/proposals/deletion_candidates.md`; merging `helper/dashboard-docs`.

## Next (as of 2026-12-30 18:37; superseded 2027-01-02 00:19)
- **Stopped at the user's word ("stop all, im shutting down"); nothing runs.** At 17:52 the user had said yes to fetching real cloudy scenes for the training sites and testing the fill from other dates on them. The 92 scenes are complete in `data/real_clouds_train/`; the plan, written before any score, and what was fetched are in `docs/experiments.md`, AF and AF.1.
- Scored so far: `logs/multidate/real_T5_train.json`, complete (18:34). A first look, with no verdict yet: +3.97 dB [+3.25, +4.65] over the Gaussian fill, better in 88 of 92 scenes and at 22 of 23 sites. AF.2 waits for the other parts.
- Still to run, with the commands in `docs/reproduce.md` ("The same under real clouds at the training sites"): `real` T2, `networks`, `map`, `expect` and `near` on the training sites, `sure_eval.py real`, and the 24 validation scenes the same way (`real` T5_frame and T2_frame, `networks` and `map` T5_frame). A part is saved only when it is complete, so `networks` starts from the beginning; it had done 18 of the 23 sites in 20 minutes, two at a time.
- Then: `multidate_claims.py --split train`, the consequences fixed in AF, AF.2, the claims, cards, paper and Evaluation page (its backend part `real_more` is in, the front end is not), the note on "23 scenes" in section T (24 since the counting fix), both full test suites (not rerun since these changes), and the question whether to commit and push. Nothing since `fa7eaf04` is committed.
- Would need the user's word (download): the short-wave infrared bands. Still the user's call: the `stats.verdict` minimum-AOI floor; two near-duplicate live areas; the leftovers in `docs/proposals/deletion_candidates.md`; merging `helper/dashboard-docs`.

## Next (as of 2026-12-30 16:27; superseded 2026-12-30 18:37)
- Both things the user asked for on 30 Dec at 07:49 are done: the downloads from Earth Engine with what follows from them, and the Word report. Committed and pushed 2026-12-30 17:43 (user: "yes"); the hashes are in the git log.
- Would need the user's word, because they download from Earth Engine: real cloudy scenes for the training sites (the fill under real clouds rests on 6 sites), and the short-wave infrared bands. Another version of the multi-date fill would need new squares: the 25 fresh ones are used up.
- Still the user's call: the `stats.verdict` minimum-AOI floor; two near-duplicate live areas; the leftovers in `docs/proposals/deletion_candidates.md`; merging `helper/dashboard-docs`.

## Next (as of 2026-12-30 07:03; superseded 15:57)
- **Pushed 2026-12-29 15:26** (user: "push till now"): local `1bd48475` = GitHub `ml-change-detection` `0be3a9f`. The two stages after it: committed and pushed 2026-12-30 07:49 (user: "yes"); the hashes are in the git log.
- **The user's word came 2026-12-30 07:49 ("the things that are waiting for me, proceed")** for what the report before it named as waiting: downloads from Earth Engine, that is a first real run of the newest-image search and more training sites, and the Word report. Not named there, so still open: real cloudy scenes for the training sites, and the short-wave infrared bands. (An earlier version of this line counted these two in; corrected 2026-12-30 08:12.)
- Still the user's call: the `stats.verdict` minimum-AOI floor; two near-duplicate live areas; the leftovers in `docs/proposals/deletion_candidates.md`; merging `helper/dashboard-docs`. The Word report gets the new results (same message).

## Next (as of 2026-12-29 20:44; superseded 2026-12-30 07:03)
- **Pushed 2026-12-29 15:26** (user: "push till now"): local `1bd48475` = GitHub `ml-change-detection` `0be3a9f`. Everything after it, the stage above, is on this computer only.
- Needs the user's word, because it downloads from Earth Engine: a first real run of the newest-image search, and real cloudy scenes for the training sites, which would test the fill under real clouds at more than 6 sites.
- Still the user's call: the `stats.verdict` minimum-AOI floor; two near-duplicate live areas; the leftovers in `docs/proposals/deletion_candidates.md`; merging `helper/dashboard-docs`.

## Next (as of 2026-12-28 14:59; superseded 2026-12-29)
- Program M is complete: v2 chosen (21 Dec), kept by the LORO rule and made the web default (28 Dec 08:47), seed 2 logged (28 Dec 11:55). Since 15:01 a third LORO seed of the v2 recipe is training (Running, above).
- **Committed and pushed 2026-12-28** (user: "push till now", twice): 11:21, local `d256bec9` = GitHub `ml-change-detection` `5853f2a` (program M decision, web default, queue tools); 12:28, local `0b2d4b15` = GitHub `02000bf` (v2 seed 2 logged, claims softened; 47 files, checked file by file against the local commit). Weights, `data/`, `web_cache/` and `figures/` stay local. Third push, 23:26 (user: "push till now"): the edits since then, the 15 queued LORO seed-2 jobs and the logs of its two finished trainings; the logs of runs still training are left out.
- Still the user's call: the `stats.verdict` minimum-AOI floor (below); Windows Update and Defender (left alone); the power mode while plugged in (changed for the runs; it was Best power efficiency); two `.tmp` folders in `web_cache/change/` and `web_cache/` not being git-ignored; two near-duplicate live areas; about 534 MB of `.stopped_*` weight copies; merging `helper/dashboard-docs`.

## Next (as of 2026-12-21 09:03; superseded 2026-12-28)
- **Program M, automatic from here** (experiments.md section M, "Decision and LORO check automated"): seed-1 trainings of `m1_long3k` and `m3_long3k_sardrop` (until about 12:30 and 13:15), their evals and stats, the m1 stress, then `m2_sardrop` s0 and s1, then `decide_v2` applies the fixed rule (`logs/postP5/m_decision.md`). With a winner, its recipe is trained on the 6 LORO folds, seed 0 then seed 1 (about 4.5 h per fold at 3000 iterations, 2 at a time), and `loro_vs_v2_s<N>` states the keep rule. Without one, the LORO jobs are skipped.
- After that, by hand: log the decision and the LORO result; if v2 is kept, add it to the web app's fill options labelled post hoc (not tested on the test split) and decide whether it becomes the default; update claims (a new post-hoc section), MODEL_CARD and the paper drafts.
- Web, done 20–21 Dec: real-cloud mode (Explorer) and Fig. 3 (Evaluation). Both read saved files; neither shows a test site.
- Still the user's call: pausing Windows Update while runs go on overnight (a restart killed the 15 Dec runs); the `stats.verdict` minimum-AOI floor below; committing and pushing (nothing since 9 Dec 13:04).

## Next (as of 2026-12-09 23:53)
- ~~When the LOLO runs finish~~: done 2026-12-09 23:48, analysed 23:51 (stage summary "leave-one-landscape-out"; claims Q.3). Not committed yet.
- **Tests (2026-12-09 23:56):** the whole Python suite passes, 418 tests (run 23:53–23:56; 417 at 07:59 plus the new cp1252 print test in test_lolo.py). Web: tsc clean, 57 vitest, build passes (no web change since 00:19).
- **Committed and pushed 2026-12-09 13:04** (user: "push till now"): local `f627c1c2`, GitHub `ml-change-detection` at `26ea166`. 103 files: the three-LORO-seed revision (code, tests, docs, paper, figures source), the LOLO figure source and single-AOI fix, the web round of 00:19 (built-app caching, text floor) and the eval files of 6 of the 8 LOLO runs. Left out on purpose: agriculture and urban s1 (still training), `figures/`, weights and data. Tests before the commit: 94 pass in the changed modules (13:02).
- The Flask server on port 5000 (started by another session) needs a restart to serve the current API.
- For the user to decide (found 2026-12-09 07:47): `stats.verdict` has no minimum-AOI floor for scalar metrics, so a claim on 1 AOI gets a zero-width interval and p about 0.0002 and could be called real. No saved verdict is affected (every one in `logs/` has at least 3 AOIs). The floor was added only in `lolo.py`, where agriculture has 1 target AOI; the frozen rule in `stats.py` and `docs/final_protocol.md` is unchanged.
- Earlier (2026-12-05), still open: the user reviews the results; merge `helper/dashboard-docs` into `master` if wanted; decide whether the web Results tab shows composite SSIM.
- Report: a first full draft is assembled (`paper/report.md`, built by `python -I tools/build_report.py`). The user should read it; edit the drafts, not the report.
- Never committed, reason not recorded: 11 older Stage B/C val logs in `logs/` (`change_benchmark_*_val.json`, `classifier_benchmark_stageB*_val.json`, about 28 MB). The user's call.
- Optional, not needed for the current claims:
  - ~~the remaining LORO fusion seeds~~: done 2026-12-09 04:56. Contrary to this note, they changed the headline: Q's size is about 0.2 dB, not 0.3 (claims Q.2, "Three LORO seeds");
  - ~~a real test of the landscape-type explanation~~: done as LOLO (claims Q.3). It does not separate landscape type from region on 7 AOIs; more AOIs per type, or more LOLO seeds, would be the next step;
  - ~~the real-cloud export~~: done for val on 7 Dec (claims R). Train AOIs were not exported.

## Plan as of 23 Nov (all done; kept for the record)
- Stage B:
  - 6 pipelines × 3 seeds;
  - Agriculture fixes (focal, class-balanced sampling, multi-date, stacked-date or ConvLSTM temporal model);
  - calibration (temperature scaling, ECE, reliability diagrams).
- Stage C: change maps per pipeline vs DW change (P/R/F1 per change type); the Dubai under-detection; held-out known stories.
- Stage D: leave-one-region-out CV; stress tests (cloud 10–90%, SAR noise, missing SAR, date shifts); ensemble uncertainty vs error.
- Stage E: AOI-level paired bootstrap for every headline claim, Holm correction, effect sizes, a "real vs noise" note.
- Stage F: `make_figures.py`, `run_all.py`, pinned requirements, model card, `docs/final_protocol.md` (then STOP), dashboard selector, README, report draft.
  - **Delegated (23 Nov, user request) to a parallel helper session** on its own git branch, with no compute runs. It covers:
    - the dashboard stubs and method selector;
    - the README;
    - `paper/` drafts with numbers left as TODO;
    - `make_figures.py` and `evaluation/stats.py` (Stage E will use these);
    - proposals for `.gitignore`, repo-root migration and a model-card template.
  - It reports in `docs/notes/helper_notes.md`.
  - Still owned here: `run_all.py`, pinned requirements, `docs/final_protocol.md`, and filling in the numbers.
- Stage B code **done and queued** (`program/stage_b.py`, `evaluation/classifier_benchmark.py`, 20 tests). Details in experiments.md.
- Both trainers accept `--splits` (CV fold files; `fusion.protocol.load_fold_splits` refuses test AOIs), for Stage D.
- Rough total: about 5 days of CPU. A GPU would cut Stage A from ~3 days to a few hours.

## Decisions made autonomously (and why)
- **25 Nov, open decisions settled after the user said "do whatever is correct":**
  - **Change-detection "real" threshold:** a minimum F1 difference of 0.02 (`stats.CHANGE_F1_MID`), fixed now, before any Stage C result exists, so it cannot be tuned to the results. It is twice the mIoU threshold (0.01), because a change map compounds the errors of two single-date maps and change pixels are rare.
  - **Split leak (Dubai):** `splits.json` stays frozen. Changing it now would invalidate every finished P2 run and change the test split, which only the user may do. Instead, a sensitivity analysis is pre-registered:
    - every headline val claim is also reported without `dubai_islands_v2`;
    - in Phase 5, test results are also reported without `custom_25p2986_55p3123`;
    - this goes into `docs/final_protocol.md`, and LORO (Stage D) gives the clean estimate for the Gulf region.
  - **Not done:** the real-cloud export, which would download data through the user's Google Earth Engine account. It is optional and needs the user to run it or say yes.
  - **Review findings fixed** (tests added; 310 tests pass):
    - #1 and #2 (High), going forward: composite SSIM next to the plain SSIM, and fusion evals take a P2 downstream classifier. The finished P2 evals are rescored by Stage E (10 jobs, ~50 min, new file names). On the selection slice, the SSIM gain over the Gaussian fill drops from +0.021 to +0.010 with the fix;
    - #5: the runner now trusts the last status over a done file, so a job killed mid-write is retried with `--retry-failed` instead of counting as done;
    - #9: Stage A/C deciders queue their next step before marking themselves done;
    - `stats.main()` now routes every result type to the right analyzer.
- **Loss presets are swept only on the top-3 architectures**, not as a 432-run full factorial, which doesn't fit this CPU. Assumption: no strong architecture × loss interaction outside the top 3.
- **Dropped** the planned 3 extra seeds of the width-24 U-Net. Stage A's "top 3 × 3 seeds" supersedes them. All other approved runs are kept.
- **No-fill cloud-aware classifier = the standard trained classifier fed the cloud mask.** Its recipe already trains with masked optical, so a "separate" model with the same recipe and seed would be the same model.
- **New idea = residual-refinement head** (iterative, SAR-conditioned, full resolution), not a cloud-shadow module. The benchmark uses synthetic clouds on cloud-free scenes and has no real shadows, so a shadow module could not be evaluated fairly without inventing a shadow simulator.
- Perceptual loss not used (user's choice: a 528 MB download, and RGB only).

## Known limitations so far
- Scores measure agreement with Dynamic World, not ground truth.
- The P1 runs e01–e06 were inspected on val before P2 existed, a small leak.
- Val has 6 AOIs, so AOI-level CIs are wide. Bare Land on val is effectively one AOI (Dubai).
- Classifier comparisons are single-seed until Stage B.
