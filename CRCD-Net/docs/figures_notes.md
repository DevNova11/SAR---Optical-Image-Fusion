# Report figures: Stage A to D (figures session, 2026-11-25; nothing committed)

1. **What exists.** `python -I make_figures.py` now draws every stage from the JSON in `logs/`, with no training or inference. It writes 12 sources to `figures/`, and every PNG has a CSV of its numbers beside it. A source with no input files yet is skipped, and the skip is recorded in `figures/manifest.json`. On today's real logs it wrote 64 outputs: the 26 Phase 1 outputs, the files the running program has added since, and the first 2 Stage A rung-0 runs.
2. **Stage B** (`classifier_benchmark_<name>_val.json`):
   - mIoU vs cloud level per family and pipeline;
   - per-class IoU forest with AOI-cluster CIs;
   - reliability grid before/after temperature scaling;
   - ECE bars and a temperature table;
   - verdict matrices (family vs ref, pipeline vs pipeline, per class) and contrast forests;
   - confusion matrices of the reference family.
3. **Stage A** (`logs/stageA/`): rungs, successive halving, a leaderboard by fusion point/depth/width/SAR branch, the loss sweep (delta vs `l1_ssim`), and rung-2 seed spread with the refinement head vs plain. A post-hoc val panel appears once `eval_r2_*` files exist. Ranking mirrors `program/stage_a.ranked`/`promote2`, uses the `promote*.json` markers when present, and marks runs over the time cap.
4. **Stage C** (`change_benchmark_<name>_val.json`, `change_thresholds_*.json`, `change_stories_*.json`):
   - F1 with AOI CIs and precision/recall per change type × pipeline × model, with argmax and calibrated modes;
   - area ratio, a verdict matrix, average precision, a table of every block, and a thresholds table;
   - known-story net Δ vs DW, gross-area ratio, and a per-date timeline. `_select` benchmark files are not drawn.
5. **Stage D** (`logs/stageD/`):
   - LORO: per-region gain with AOI CIs, downstream mIoU, gain by level, classifier per-class heatmap, clean SAR-only, claims (region clusters), and a table;
   - stress: curves for cloud 10–90% (rectangles and blobs), SAR noise, missing SAR and date shift / far context; paired-delta forests; a table;
   - uncertainty: binned std vs error, controls, risk–coverage with oracle, entropy bins, AUROC heatmaps, and ensemble-vs-single tables.
6. **New `evaluation/stats.py` adapters:**
   - `analyze_classifier_benchmark`: reproduces the benchmark's own contrasts exactly (tested);
   - `analyze_loro`: cluster by region or AOI;
   - `analyze_stress`: only conditions with the same mask as the baseline, paired by scene;
   - `analyze_uncertainty`;
   - `analyze_change_benchmark`: applies the verdict rule to Stage C's stored contrasts, on copies.
7. **Guards.** A file is refused if its `split` is test, or if a LORO or story file contains a test AOI (from `splits.json`, names only). Refusal is per file; a source fails only when every file was refused. Partial outputs draw what they can. Fold files without an aggregate add a note: run `loro.py aggregate --name X`.
8. **Tests: 68 pass** (`python -I -m pytest -q tests/test_make_figures.py tests/test_stats.py`, ~100 s, no torch).
   - The synthetic Stage A–D files are produced by each stage's own code with stubbed models: `classifier_benchmark.run`/`aggregate`, `stage_a.promote*` (ROOT moved to a temp dir, job queueing replaced by no-ops), `change_benchmark`/`change_stories.run`, `loro`/`stress_test`/`uncertainty` runners.
   - Preview: `make_all(<dir>/logs)` in the test file.
9. **Need sign-off or a look:**
   - Stage C verdicts use a PROPOSED minimum F1 difference of 0.02 (`stats.CHANGE_F1_MID`).
   - With 6 AOIs, AOI-cluster CIs of pooled mIoU are skewed low: the point sits near the top of the CI (real logs: 0.71 in [0.55, 0.73]). With synthetic IoU near 1, the CI can even exclude the point. Consider describing this in the write-up.
10. **Fixed 25 Nov (main session, `stats.result_kind`):** `stats.main()` (the CLI, outside the adapters section) still sends classifier-benchmark files to `analyze_benchmark`, which finds no rows there. It should call `analyze_classifier_benchmark`.
