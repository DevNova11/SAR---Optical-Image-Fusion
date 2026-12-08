# Correctness review of the queued CRCD-Net program (2026-11-24)

Scope: the code that `program/run_jobs.py` runs from `program/jobs.jsonl` (P2, Stage A, Stage B), the Stage D code
(not queued yet), and the Stage C code (finished by a parallel session; reviewed last, not edited).

Method: I read the code, then checked each suspected bug with a small reproduction on synthetic arrays, at most
2 threads. The only real-data reads were GeoTIFF headers and DW label rasters of train/val AOIs. No training ran,
and no test AOI was opened.

**Fixed: 2 findings.** Both fixes have regression tests in `tests/test_review_fixes.py` (8 tests).
`python -I -m pytest -q tests/test_stage_a.py tests/test_stage_b.py tests/test_phase2_eval.py tests/test_unet_fusion.py tests/test_stage_d.py tests/test_stage_c.py tests/test_review_fixes.py`
→ **132 passed** (the original 5 files: 104 passed before any change).

Neither fix changes a default recipe, an RNG stream, or the output of a job in `logs/program/status.tsv`.

## Summary (most severe first)

| # | Severity | Where | What | Status |
|---|---|---|---|---|
| 1 | High | `fusion/metrics.py:44`, `fusion/eval_fusion.py:85,171`, `evaluation/stage_d_common.py:150` | Hidden-pixel SSIM depends on each method's predictions **outside** the hidden region. Identical fills score +0.018 apart, 3.6× the proposed SSIM MID (0.005), and the bias favours the model over the Gaussian fill. | **fixed going forward** (25 Nov: `ssim_composite` added next to `ssim`; finished evals rescored in Stage E) |
| 2 | High | `fusion/eval_fusion.py:146` (downstream), `program/stage_c.py:73` | The downstream classifier in every P2 fusion eval is the shipped P1 `classifier_dw.pt`. It was **checkpoint-selected on val** (`meta.val_mIoU = 0.722`) and trained on the selection slice. In Stage C its slice thresholds are in-sample. | **fixed going forward** (25 Nov: `eval_fusion --clf`; rung-2 and Stage E evals use `c01_p2_saropt_s0`; Stage C `shipped` rows still need the P1 label) |
| 3 | Medium | `fusion/train_flex.py:141` → `program/stage_a.py:65` | A laptop sleep (it happened: `p2_crcdnet_s0` paused 15 h) inflates the wall-clock `sec_per_it`. `promote1`/`promote_loss`/`promote2` would then skip that config as "over the cap", silently shrinking the search. | **fixed** (F2) |
| 4 | Medium | `semantics/train_classifier.py:527`, `fusion/train_fusion.py:279` (guards) | `--eval-only --split test` loaded the frozen test AOIs with no `--phase5-confirmed` gate. | **fixed** (F1) |
| 5 | Medium | `program/run_jobs.py:113` | A job whose done file exists is "done", even if its last status is `timeout`/`fail`. A partially written JSON is then never retried, even with `--retry-failed`. | **fixed** (main session, 25 Nov: `job_state`; eval_fusion/train_flex write atomically) |
| 6 | Medium | `evaluation/diagnose_bare_land.py:57` | Class centroids keep the first 60k sampled pixels in alphabetical scene order. On the real data, the Forest/Agri/Urban centroids come from only 5 AOIs and Water from 7. | reported |
| 7 | Medium | `evaluation/landcover_benchmark.py:124` | `bench_p2` contrasts bootstrap scenes only. 24 val scenes come from 6 AOIs, so CIs and `P(diff<=0)` are too optimistic. | reported |
| 8 | Medium | `semantics/train_classifier.py:304` (c09) | Fine-tuning fills come from `p2_crcdnet_s{k}`, which trained on the same AOIs. Train-time fills are in-sample (better than at val), so c09 learns to over-trust fills. | reported |
| 9 | Low | `program/stage_a.py:121,141,172`, `program/stage_c.py:199` | Each decider writes its own done file before queueing the next decider/barrier. A kill in that window silently ends the stage ("QUEUE EMPTY"). | **fixed** (main session, 25 Nov) |
| 10 | Low | `fusion/train_flex.py:191-192`, `program/stage_a.py:86` | NaN loss before the first eval: the run writes `.done`, then crashes on `best['psnr']`. Separately, `ranked()` needs `final`, so a timed-out run is excluded, contrary to the module docstring. | reported |
| 11 | Low | `train_classifier.py:651`, `train_unet.py:239`, `train_change.py:365` | If the selection score is NaN at every eval, nothing is saved. The post-hoc step then crashes or loads a **stale** checkpoint from a previous attempt. | reported |
| 12 | Low | `program/run_jobs.py:131` | Killing the runner on Windows does not kill its child. A restart then runs the same job twice, both writing the same files. | reported |
| 13 | Low | `evaluation/classifier_benchmark.py:119` | The level-independent `true` logits are recomputed for every level (~1.7k wasted passes, ~10%). The job still fits its 6 h cap. | reported |
| 14 | Info | several | Latent or documentation items, listed below. | reported |

---

## 1. SSIM on hidden pixels depends on the prediction outside the hidden region (High, not fixed)

**Where.** `fusion/metrics.py:44-52`, `fusion/eval_fusion.py:85-90` and `:171-172`, `evaluation/stage_d_common.py:150`
(also used by loro / stress / uncertainty), and `train_fusion.evaluate`.

All of them compute the SSIM map on the **full** predicted image, then average it over the hidden mask. A 7×7
window centred within 3 px of the cloud edge also sees visible pixels, so each method is judged partly on what it
outputs there:
- **model**: the network output, close to the truth there, because it is trained with a visible-L1 term;
- **gaussian_fill**: `_gaussian_fill` returns a σ=12 **blur** of the visible optical, not the visible optical itself;
- **mean_fill**: a constant.

PSNR, RMSE and SAM are per-pixel on `hm` and are unaffected. The downstream rows already composite
(`np.where(hm, pred, s2)`).

**Failure scenario.** The "SSIM gain vs Gaussian" in `eval_*_val.json`, `bootstrap_model_vs_gaussian.ssim` and
stats.py's SSIM verdicts include a boundary artifact that favours any method copying the visible pixels.

**Evidence.** Two predictions with bit-identical hidden pixels (a 200×200 textured scene, the 25% headline mask):
```python
g      = clip(_gaussian_fill(s2, vis))          # what eval_fusion scores as "gaussian_fill"
g_comp = np.where(hm[..., None], g, s2)         # same hidden values, visible = truth (what a model learns to output)
# PSNR(hidden) 29.615 vs 29.615;  SSIM(hidden) 0.6530 vs 0.6709  -> +0.018 with identical hidden predictions
```

**Not fixed.** Changing the metric would change every finished `eval_*_val.json`.

**Recommendation.** Before any SSIM claim, rescore SSIM with the visible region composited:
`ssim_map(np.where(hm[..., None], p, tgt), tgt)[hm].mean()`. Do this post hoc from the checkpoints; it is cheap and
needs only SSIM. Report it as `ssim_composite` next to the old number.

**Not affected:** Stage A ranking (PSNR first, SSIM only breaks ties) and checkpoint selection (PSNR).

## 2. The downstream classifier is val-selected and saw the selection slice (High, not fixed)

**Where.** `fusion/eval_fusion.py:146` uses `TrainedLandCoverClassifier()`, i.e. the default `semantics/weights/classifier_dw.pt`.

**Evidence.**
```
torch.load('semantics/weights/classifier_dw.pt')['meta'] -> {'iter': 2000, 'val_mIoU': 0.722, 'seed': 0}; config.protocol = None (P1)
```
This checkpoint was picked on **val**, and it trained on all of train, selection slice included.

**Failure scenario.**
- The downstream mIoU in every P2 fusion eval is optimistic on val: `eval_p2_*` (done), `eval_r2_*` (Stage A) and
  Stage D LORO without `--clf-ckpt`. That contradicts protocol.py's "val then stays a fair estimate".
- Contrasts between fills (same classifier on both sides) are much less affected.
- Stage C queues a `shipped` group (`program/stage_c.py:73`). Its calibrated thresholds are fit on slice AOIs that
  this model trained on (in-sample), then scored on val. `change_benchmark.fit_thresholds` flags this only inside
  the JSON (`warning_models_trained_on_slice`).

**Recommendation.**
- Quote downstream numbers from `bench_p2` / `bench_stageB`, which use the P2 `c01_p2_saropt`.
- Treat `eval_fusion`'s downstream block as diagnostic only.
- Label Stage C `shipped` rows "P1 reference (val-selected; thresholds in-sample)".
- For future fusion evals, pass a P2 classifier. A `--clf` option on eval_fusion would change no finished output.

## 3. A laptop sleep can make Stage A drop a promoted config (Medium, FIXED: F2)

**Evidence: it already happened.** In `logs/program/p2_crcdnet_s0.log`, one 25-iteration interval took **54,078 s**
(median 16 s). The job ran 08:13→23:40 and finished `ok`, even though `max_hours=6`. The `subprocess.run` timeout
did not fire: on Windows, wait timeouts do not count time asleep. `keep_awake` blocks idle sleep, but not a
closed lid or a manual sleep.

The training is deterministic, so `p2_crcdnet_s0` itself is fine. But `train_flex` wrote
`sec_per_it = wall-clock train time / iters`, and `stage_a.projected_hours` extrapolates from it:
- one such sleep in a 150-iteration rung-0 run → `sec_per_it ≈ 361 s`;
- projected rung 1 ≈ 107 h > `MAX_H = 5.5` h;
- the config goes to `skipped_over_cap.json` instead of being promoted. The search shrinks silently.

The same happens through `seconds` for the eval-time estimate, and for `stage_d.est_fus_train`.

**Fix (minimal).**
- `fusion/train_flex.py`: `robust_timing()` writes `sec_per_it` = the **median** per-iteration time, plus
  `sec_per_it_mean` (the raw value) and `eval_sec` (median evaluation time).
- `program/stage_a.projected_hours` uses `eval_sec` when present. Older summaries use the old formula unchanged.
- No RNG, recipe or ranking change. No Stage A job has run yet.

**Verify.** `tests/test_review_fixes.py::test_robust_timing_ignores_one_sleep_spike`, `::test_projection_with_robust_timing_stays_under_the_cap` and `::test_projection_of_old_summaries_is_unchanged`.

**Still open.** The 6 h cap does not count sleep, and every wall-clock `seconds` field includes it. Read
"hours" in the logs with that in mind.

## 4. `--eval-only --split test` had no Phase 5 gate (Medium, FIXED: F1)

**Where.**
- `semantics/train_classifier.py` (line numbers before the fix: 505/548): `choices=["val","test"]`, then `load_labeled_store(..., splits["test"])`.
- `fusion/train_fusion.py` (before the fix: 274/287): the same.

Every other tool refuses test without `--phase5-confirmed` (eval_fusion, classifier/landcover/change benchmarks,
Stage D). The docstrings even advertised the unguarded command.

**Fix.** Both scripts now exit right after argument parsing if `--split test` comes without `--phase5-confirmed`,
before any checkpoint or scene is loaded. The docstrings now show the flag. No queued job passes `--split`.

**Verify.** `tests/test_review_fixes.py::test_eval_only_test_split_needs_phase5_flag` (both scripts; the data
loaders are patched to raise, so the test fails if anything is read). Also `::test_phase5_flag_lets_the_guard_pass`
and `::test_val_eval_only_is_not_affected`.

## 5. The runner trusts a done file over a failed/timed-out status (Medium, not fixed)

**Where.** `program/run_jobs.py:113`: `if is_done(job) or status == "ok": continue`. `is_done` only checks that
the file exists.

Several jobs write their done file non-atomically, or before they finish:
- `eval_fusion.py:276`, `landcover_benchmark.py:211`, `classifier_benchmark.py:488`: the JSON is written straight to the done path;
- `change_benchmark.py:628`: the thresholds file (the C_sel done file) is written before the main JSON;
- `train_flex.py:191`: `.done`, then a possible crash (finding 10).

**Failure scenario.** The job is killed while writing, by its timeout, by a sleep/shutdown, or by a manual stop.
The runner logs `timeout`/`fail`, but on the next pass the truncated file counts as done. The job is never rerun,
**even with `--retry-failed`**, and consumers crash or skip it.

**Evidence** (temp dir, the real `run_jobs.main` with patched paths):
```
eval_x   timeout   (wrote '{"levels": {' to its done file, then hung past max_hours)
consumer fail:1    (json.load on the truncated file)
eval_x is_done on the next pass: True -> never retried, even with --retry-failed
```

**Recommendation** (main session; the runner semantics are yours, and a runner may be live):
- write done files atomically and last (`tmp` + `os.replace`, as `stage_d_common.write_json` does);
- in `run_jobs`, when a job ends in `fail`/`timeout`, rename an existing done file to `<done>.partial`.

## 6. `diagnose_bare_land` centroids come from the first few AOIs alphabetically (Medium, not fixed)

**Where.** `evaluation/diagnose_bare_land.py:57-58`:
```python
X = {c: np.concatenate(v)[:per_class] ...}   # per_class=60_000
```
Each scene contributes up to 4000 pixels, in sorted order, so only the first ~15 scenes count.

**Evidence.**
- Synthetic (25 AOIs × 4 dates, the last 5 AOIs bright bare): the Bare centroid is 0.100; the all-scene mean is 0.160.
- **Real train data** (DW rasters only):
  - Forest, Agriculture and Urban centroids come from 5 AOIs only: anantapur, bandipur, bengaluru, cauvery, chennai.
  - Water comes from 7 AOIs.
  - Bare uses all 16 AOIs that have it.

  So Punjab/Ludhiana agriculture, Gulf urban, and the Ghats and Nagarhole forests never enter the centroids that
  the nearest-centroid and drift-direction tables measure against.

**Not fixed.** `bare_land_p1` was produced by this code, so a fix would break p1↔p2 comparability. The diagnosis
is not a headline number.

**Recommendation.** Before `bare_p2` runs (if the p2 diagnosis matters more than comparability with p1), replace
the truncation with `x[rng.choice(len(x), min(len(x), per_class), replace=False)]`.

## 7. `landcover_benchmark` CIs are scene-level only (Medium, not fixed)

**Where.** `evaluation/landcover_benchmark.py:124` `bootstrap_diff`: the bootstrap resamples scenes.

The 24 val scenes are 6 AOIs × 4 dates of the same ground, so `bench_p2`'s `ci95` and `p_le_0` are too narrow.
`classifier_benchmark` and `change_benchmark` already use AOI clusters (`evaluation/stats.py`).

**Recommendation.** Quote `bench_p2` contrasts through `stats.compare_cm` on its per-scene confusion matrices
(the raw JSON keeps them). Do not quote the md's `P(diff<=0)`.

## 8. c09 fine-tunes on in-sample fusion fills (Medium, methodological, not fixed)

**Where.** `semantics/train_classifier.py:304` (`filled_patch` with `--fill fusion/weights/exp/p2_crcdnet_s{k}.pt`).

The fusion model trained on exactly the AOIs and patches that c09 fine-tunes on. Its training-time fills are
therefore better than the fills it gives on val:
- c09 is taught to trust fused pixels more than they deserve;
- "fine-tuning on fusion fills helps" partly measures this mismatch.

Selection on the slice, where fills are out-of-sample, partly guards against it. c08 (Gaussian fill, untrained)
does not have the issue.

**Recommendation.** Say so when interpreting c09. A clean variant would need fills from a fusion model that did
not see the patch (e.g. a 2-fold split of train), which is new compute.

## 9. A decider marks itself done before queueing the next step (Low, not fixed)

**Where.**
- `program/stage_a.py:121-122`, `:141-142`, `:172-174`;
- `program/stage_c.py:199-201`.

Each writes `logs/stageA/promoteX.json` (its own done file) and only then calls `decider(next)` / `add("A_barrier")`.

**Failure scenario.** A kill between the two lines. On restart the decider is "done", so the next rung is never
queued and no barrier fires. The runner reaches "QUEUE EMPTY", and Stage A or C silently stops.

**Recommendation.** Swap the order: queue the next decider and barrier first, `mark()` last. `add()` is idempotent,
so a rerun is harmless.

## 10. train_flex NaN path and timed-out runs (Low, not fixed)

**NaN path.** With a non-finite loss before the first eval (rung 0 has `--eval-every 0`):
1. `write_summary(final=True)` creates `.done`;
2. `print(... best['psnr'])` raises a TypeError (`best is None`);
3. the status is `fail:1`, but finding 5 makes it "done".

`ranked()` drops it (`select` is None), so the config disappears from the rung with only a `fail` line in status.tsv.

**Timed-out runs.** `ranked()` requires `final`, so a run killed by its 6 h timeout is never ranked. The module
docstring says such a run "still leaves its best result".

**Recommendation.** Decide which behaviour is intended, then make the code and the docstring agree.

## 11. Stale checkpoint if nothing is ever saved (Low, not fixed)

**Where.** `semantics/train_classifier.py:651`, `fusion/train_unet.py:239`, `semantics/train_change.py:365` reload
the output checkpoint after training.

If the selection score is NaN at every eval, nothing is saved. A rerun after an earlier attempt then loads **that
attempt's** checkpoint, and its post-hoc val looks valid. This is unlikely (the slice has labels for every class),
but cheap to guard: delete or rename `out` at start-up, or assert `ck["meta"]["seed"] == a.seed` and a fresh mtime.

## 12. Runner child survives a runner kill (Low, not fixed)

`subprocess.run` children are not in a job object. If the runner is killed (task stop / `taskkill` without `/T`),
the training continues as an orphan. A restarted runner, whose lock PID is gone, starts the same job again, and two
processes write the same checkpoint and JSON.

**Recommendation.** Stop the runner with `taskkill /T /PID <pid>`, or check for orphans before restarting.

## 13. classifier_benchmark recomputes `true` per level (Low, efficiency only)

**Where.** `evaluation/classifier_benchmark.py:119`, inside the level loop (`:271-280`).

The `true` logits do not depend on the level. That is 24 classifiers × 24 scenes × 3 extra levels ≈ 1.7k wasted
passes out of ~18.5k.

**Timing.** Measured 0.35 s per 448×440 pass at 2 threads, so `bench_stageB` is ≤ ~2.5 h even at 2 threads. That
is within its 6 h cap, so no change is needed now.

## 14. Info / latent items

**Two different "cloudy mIoU"s.** `train_classifier.evaluate` uses masks with seed 77+i and 30–50% cover over the
labelled store. The benchmarks use `level_mask`. The `val.trained_cloudy` in `logs/c0*_*.json` is therefore not
comparable to any benchmark level; label it as such.

**LORO trains on val AOIs** (by design; Stage D). LORO results must not drive a choice that is later scored on val.
`change_stories.eligibility` treats every val AOI as "held out from every classifier", which is false for a
`weights/stageD` LORO checkpoint. Stage C only globs `weights/exp`, so this is latent.

**Known split leak** (found by the Stage D session; repeated here):
- train AOIs `custom_25p2900_55p3400` and `custom_25p3333_55p2681` overlap val `dubai_islands_v2`;
- test `custom_25p2986_55p3123` lies inside `dubai_islands_v2`;
- so the Dubai val/test numbers are not spatially independent.

`change_stories` already reports an `outside_train` region for this.

**Latent crash: missing DW labels.** `story_check.py:120` unpacks `load_dw_labels` without a None check. Today
every train/val scene has a DW raster (checked: 31 AOIs, all S1/S2/DW present).

**Latent context mismatch.** Stacked-date and temporal context is built from the *labelled* store in the trainer
but from the *full* store in the benchmarks. These differ only if a scene lacks DW labels. None does, and every
AOI has a single grid across its dates (header check), so the contexts are identical today.

**Queue order** (not a bug, but it matters for babysitting the runner):
- `P2_barrier` exits the runner before Stage A rung 0.
- `A_promote1` appends rung 1 **after** `B_barrier`, so the runner also exits at `B_barrier`, before Stage A
  rung 1 has run. Restart it after each barrier.

## Checked and found correct

**Default recipe and RNG.** The default classifier recipe consumes the RNG exactly as at HEAD (`git show HEAD:`
diff of `make_batch` and `main`). The new arms use separate generators:
- `ClassBalancedSampler(seed)` and `StackedDates(seed+7919)` for their set-up;
- fills draw from the main RNG only when `--fill` is set.

**Leakage paths.**
- `p2_splits` enforces selection ⊂ train.
- val is loaded once, post hoc (classifier, U-Net, CRCDNet, change head).
- Stage A never loads val.
- Calibration temperatures and Stage C thresholds are fit on `select`; the same split is refused for scoring.
- c05 / cc05 keep the story AOIs out, and the selection slice does not contain them.
- `load_fold_splits` refuses test AOIs.
- test is refused without `--phase5-confirmed` in eval_fusion (no option at all), classifier/landcover/change
  benchmarks, change_stories, stress/uncertainty/loro, and now train_classifier and train_fusion.

**Masks.** `level_mask(shape, index in the sorted split store, level)` is identical across eval_fusion,
landcover_benchmark, classifier_benchmark, diagnose_bare_land, the stress baseline, uncertainty and
change_benchmark. `lean_evaluate` matches `train_fusion.evaluate` (seed 1234+i, 25%).

**Metrics.**
- PSNR (data range 0.5 = `S2_SCALE`), RMSE, SAM.
- mIoU over classes present in the labels.
- ECE: the right-closed bins of `Reliability` equal the trainer's `ece`; `merge` and `from_dict` round-trip.
- Temperature fit: NLL grid plus refinement.
- AUROC (Mann-Whitney, ties ½), risk-coverage/AURC/E-AURC.
- Change P/R/F1, the threshold bin grid and step AP.
- Bootstrap percentile CIs.

**Successive halving.**
- 63 configs → `ceil(0.25·63) = 16` promoted.
- top 3 × 5 non-default loss presets.
- top 3 (arch, loss) × 3 seeds, plus the refine head on the winner.
- rung evals at 200/400/600 and 250…1500, with no duplicate final eval.
- `projected_hours` patch scaling is correct.

**Inputs.**
- fusion `x_opt` layout: the prior is in channels 5:9, and FlexFusionNet de-normalises it with buffers saved in the checkpoint.
- padding to `2^(depth-1)`.
- the cross-attention reshapes are correct.
- the validity channel and "fills treated as observed" match between the trainer (`--fill`) and all benchmarks.
- the change-head no-fill inputs match `train_change`'s training views.

**Job dependencies.** `c01_s1/s2` come before `c08/c09`, and `p2_crcdnet_s0..3` before `c09` and the benchmarks.
A missing checkpoint fails fast at load time, not after hours.

**stats.py API.** `bench_stageB` aggregation uses stats.py (`scene_weights`, `cluster_weights`, `miou_batch`,
`compare_cm`, `family_verdicts`). The current file still provides them; `tests/test_stage_b.py` aggregate tests pass.
