# CRCD-Net final protocol (proposed 2026-11-27, corrected 2026-12-01, signed off and frozen 2026-12-01 23:40)

**Status:** written at the end of Stage F, after all program compute (Stages A–E).
- **The v2 test split has not been used in this program**, and no checkpoint, threshold, temperature or claim here was chosen with it. The older v1 split is not recorded, so v1-era checkpoints may have seen some v2 test AOIs. None of them is in Phase 5.
- Phase 5 runs **once**, and only after the user's explicit sign-off: `python -I run_all.py --stage P5 --phase5-confirmed`. Until then this file is a proposal the user may change.
- After sign-off, nothing in sections 1–3 changes.

Evidence behind every choice:
- `docs/claims.md`: all headline claims, real vs noise;
- `docs/experiments.md`: every run;
- `docs/stageA_results.md`, `docs/stageC_results.md`, `docs/stageD_results.md`;
- `docs/program_status.md`: stage summaries and the decisions log.

## 1. What is frozen

### 1.1 Data, splits, labels
- **Splits:** `evaluation/splits.json` v2, frozen since 23 Nov: 25 train AOIs (92 scenes), 6 val (24), 7 test (26, counted by file name only).
- **Selection slice:** `evaluation/fusion_selection.json`, 4 train AOIs. Every checkpoint, configuration, temperature and change threshold was chosen on it (protocol P2). Val was scored once, post hoc.
- **LORO folds:** `evaluation/folds/` (6 regions over train+val; no test AOI is in any fold).
- **Labels:** Dynamic World (DW), 5 classes: Forest, Agriculture, Urban, Bare Land, Water. **DW is a weak label, not ground truth.** Change labels are DW change between two dates (urban gain, forest loss, water change).
- **Clouds:** synthetic masks on cloud-free scenes (`fusion/eval_fusion.py` LEVELS).
  - Headline: 25% hidden, mask seed 1234+i.
  - Strata: 10 / 30 / 60%.
  - Change: cloud on the later date (`t2`) or on both dates.
  - Scores are on hidden pixels. Composite SSIM (truth outside the cloud, prediction inside) replaces plain hidden-pixel SSIM (review finding 1).
- **The known split leak stays as it is** (`docs/experiments.md`, "Split v2 spatial-overlap leak"):
  - train `custom_25p2900_55p3400` / `custom_25p3333_55p2681` overlap val `dubai_islands_v2`;
  - test `custom_25p2986_55p3123` lies inside `dubai_islands_v2` (other dates).
  - It is handled by the sensitivity analysis in §3, not by changing the split.

### 1.2 Models (checkpoints are fingerprinted in `docs/final_protocol.sha256`)

| role | checkpoint(s) | how it was chosen |
|---|---|---|
| **Fusion model (primary)** | `fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s{0,1,2}.pt` (66.8 M params) | Stage A successive halving (63 → 16 → 4 configs × 3 seeds); best mean selection-slice PSNR over 3 seeds. It is a tie within 0.087 dB with the other rung-2 configs. |
| Fusion comparison | `fusion/weights/exp/p2_crcdnet_s{0..3}.pt` | P2 CRCDNet (the original architecture), 4 seeds |
| SAR ablation | `fusion/weights/exp/p2_unet_{full,nosar}_s0.pt` | P2 U-Net with and without SAR, same budget |
| Baseline fill | Gaussian fill (no weights) | `fusion/eval_fusion.py` |
| **Land-cover classifier (reference)** | `semantics/weights/exp/c01_p2_saropt_s{0,1,2}.pt` | default recipe (SAR + optical, trained with masked optical). Fed the cloud mask, it *is* the no-fill cloud-aware pipeline. Seed 0 is the downstream classifier of every fusion eval. |
| Classifier variants | `c02_p2_optonly`, `c03_p2_focal`, `c04_p2_temporal`, `c06_p2_balanced`, `c07_p2_stack2`, `c08_p2_ftgauss`, `c09_p2_ftfusion` (`_s{0,1,2}`) | Stage B (selection-slice checkpointing) |
| Change heads | `semantics/weights/exp/cc01_p2_saropt_s{0,1,2}.pt` | Stage C |
| Calibration | one temperature per (classifier, pipeline group), fitted on the selection slice (`--temp-per-pipeline`) | Stage E: mean ECE 0.111 → 0.072 on val |
| Change thresholds | `logs/change_thresholds_{c01,cc01}_p2_saropt.json` (whole region, selection slice) | Stage C |

### 1.3 Statistics (unchanged from Stages A–E)
- `evaluation/stats.py`: paired bootstrap over scenes and over AOI clusters (10,000 resamples, seed 0; change benchmarks 2,000), Holm within each file's claim family, and an exact AOI sign-flip p.
- MIDs: 0.10 dB PSNR, 0.005 SSIM / composite SSIM, 0.01 mIoU / IoU, 0.02 change F1. `stats.py` marks these PROPOSED; accepted as they are on 2026-12-01 under the user's delegation (section 8).
- Verdicts: real / negligible / suggestive / noise / insufficient; the rule is in `docs/claims.md` and the `stats.py` docstring.
- **With 7 test AOIs, the smallest two-sided sign-flip p is 2/128 = 0.016.** A family of more than 3 claims can therefore rarely pass Holm on the sign-flip test. The AOI-bootstrap p is the one the rule uses.

## 2. Pre-registered Phase 5 claims
Each claim is re-tested with the same models, mask rule and statistics as on val, except T10 (a subset: c01 and cc01 only). A prediction **fails** if the sign is wrong or its stated condition is not met. A test result that disagrees with the prediction is reported as such; nothing is re-selected, retrained or re-thresholded after seeing test.

| # | claim (test, 25% cloud, hidden pixels) | val evidence | LORO | prediction for test | file → command |
|---|---|---|---|---|---|
| T1 | Stage A fill beats the Gaussian fill on PSNR (3 seeds) | +0.67 to +0.72 dB, real ×3 | +0.19, suggestive (+0.41 on the 6 val AOIs) | ≥ +0.10 dB for all 3 seeds | `results/eval_P5_stagea_s*_test.json` → `stats.py <file>` |
| T2 | …and on composite SSIM | +0.017 to +0.020, real ×3 | +0.013, real | ≥ +0.005 and real for at least 2 of 3 seeds | same |
| T3 | Stage A fill vs P2 CRCDNet, PSNR (s0 vs s0) | +0.36 dB, real | – | positive | `stats.py results/eval_P5_stagea_s0_test.json --vs results/eval_P5_p2_crcdnet_s0_test.json` |
| T4 | SAR makes the fill work: U-Net full vs no-SAR, each vs the Gaussian fill | +0.38 real vs +0.08 noise | – | full positive; no-SAR ~0 | `results/eval_P5_p2_unet_{full,nosar}_s0_test.json` |
| T5 | Fusion fill vs Gaussian fill, downstream mIoU (c01 s0) | +0.05 to +0.06 (1 of 3 real) | −0.007, noise | real for at most 1 of 3 seeds | `eval_P5_stagea_s*` (downstream rows) |
| T6 | No fill (cloud-aware) vs P2 CRCDNet fusion fill, mIoU (c01 × 3) | +0.020, noise (+0.054 suggestive without Dubai) | not reproduced | not real (two-sided) | `results/classifier_benchmark_P5_test.json` |
| T7 | SAR is essential: c02 optical-only vs c01, no fill | −0.253, real | – | negative, large | same |
| T8 | Multi-date input: c07 vs c01, no fill | +0.199, real (+0.109 suggestive without Dubai) | – | positive | same |
| T9 | Fine-tuned c09 (tuned on P2 CRCDNet fills) needs a fill: no fill vs P2 CRCDNet fill | −0.139, real | – | negative, real | same |
| T10 | Change F1, Stage A fill vs Gaussian fill (c01, cc01 heads: 12 claims) | 12/12 positive, +0.008 to +0.040, 0 real (3 real without Dubai) | – | positive in at least 9 of 12 | `results/change_benchmark_P5_*_test.json` |
| T11 | Missing current SAR: no-fill mIoU and fill PSNR vs the same scenes with SAR | −0.326 mIoU, −0.82 dB, real | – | negative, large | `results/stress_P5_stagea_c01_test.json` |

Secondary rows (reported, not headline): every other row those files produce, including per-class IoU, the 10/30/60% strata, calibration (ECE/NLL), change area ratios, SAR noise, SAR date shift, and cloud cover 10–90%.

## 3. Pre-registered sensitivity analyses
1. **Every headline test claim is also reported without `custom_25p2986_55p3123`** (the test AOI inside val Dubai): `stats.py <file> --exclude-aoi custom_25p2986_55p3123`. This works for all the Phase 5 file types, including change benchmarks (rebuilt from raw pairs) and stress files.
2. The val numbers are quoted both with and without `dubai_islands_v2`, as in `docs/claims.md`.
3. **LORO is quoted next to val and test** for T1, T2, T5 and T6. On the **same 6 val AOIs**, LORO still gives +0.41 dB (val protocol +0.67 to +0.72); on the 25 train AOIs it gives +0.13. So of the ~0.50 dB drop, about 0.28 is same-AOI and 0.22 is the different AOI mix. One AOI, Nagarjuna Sagar (+1.86 → +0.59), makes up most of the same-AOI part; the other five average +0.45 (val) vs +0.37 (LORO). Dubai hardly changes (+0.30 → +0.27). The two runs also use different cloud masks, so this is indicative only. Only Dubai is near training data (3 km); the other five val AOIs are 61–259 km from the nearest train AOI. The earlier explanation "val AOIs neighbour training AOIs" was wrong.
4. For 7 AOIs, also report the per-AOI differences (the `effect.aoi_mean_diff` / `aoi_diff` fields), so a single AOI driving a result is visible.

## 4. Phase 5 procedure
1. The user reviews this file and signs off (in chat, in their own words). Any change happens before step 2.
2. Check the frozen inputs. Every line must say OK:
   ```
   python -I -c "import hashlib;[print('OK' if hashlib.sha256(open(p,'rb').read()).hexdigest()==h else 'CHANGED', p) for h,p in (l.split() for l in open('docs/final_protocol.sha256'))]"
   ```
   (In Git Bash, `sha256sum -c docs/final_protocol.sha256` does the same.)
3. `python -I run_all.py --steps checks`: the data checks. Test files are counted, not opened.
4. `python -I run_all.py --stage P5 --phase5-confirmed`: runs the 14 jobs below, one at a time. Outputs go to `results/`, never `logs/`. Projected ~3.8 CPU h on this laptop (val equivalents: 4–6 min per fusion eval, 48 min for each of the two classifier benchmarks, 8–12 min per change benchmark, 44 min for the stress test; test has 26 scenes vs 24).
5. If a job fails, fix only the cause (disk, crash) and rerun the same command; all runs are deterministic. A job is never rerun to get a different number.
6. Statistics:
   - `python -I evaluation/stats.py results/<file>.json --json-out results/stats_<file>.json` for each file;
   - then again with `--exclude-aoi custom_25p2986_55p3123`;
   - T3 with `--vs`, as above.
7. Report every T-row with its verdict, with and without the overlapping AOI, next to val and LORO, **including the ones that fail**. Update `docs/claims.md`, `docs/MODEL_CARD.md` and the paper drafts from these files only.

```phase5-jobs
{"id": "P5_eval_stagea_s0", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt", "--name", "P5_stagea_s0", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_stagea_s0_test.json", "max_hours": 0.5}
{"id": "P5_eval_stagea_s1", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt", "--name", "P5_stagea_s1", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_stagea_s1_test.json", "max_hours": 0.5}
{"id": "P5_eval_stagea_s2", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt", "--name", "P5_stagea_s2", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_stagea_s2_test.json", "max_hours": 0.5}
{"id": "P5_eval_p2crcdnet_s0", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/exp/p2_crcdnet_s0.pt", "--name", "P5_p2_crcdnet_s0", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_p2_crcdnet_s0_test.json", "max_hours": 0.5}
{"id": "P5_eval_p2crcdnet_s1", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/exp/p2_crcdnet_s1.pt", "--name", "P5_p2_crcdnet_s1", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_p2_crcdnet_s1_test.json", "max_hours": 0.5}
{"id": "P5_eval_p2crcdnet_s2", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/exp/p2_crcdnet_s2.pt", "--name", "P5_p2_crcdnet_s2", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_p2_crcdnet_s2_test.json", "max_hours": 0.5}
{"id": "P5_eval_p2crcdnet_s3", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/exp/p2_crcdnet_s3.pt", "--name", "P5_p2_crcdnet_s3", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_p2_crcdnet_s3_test.json", "max_hours": 0.5}
{"id": "P5_eval_unet_full_s0", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/exp/p2_unet_full_s0.pt", "--name", "P5_p2_unet_full_s0", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_p2_unet_full_s0_test.json", "max_hours": 0.5}
{"id": "P5_eval_unet_nosar_s0", "stage": "P5", "cmd": ["python", "-I", "-u", "fusion/eval_fusion.py", "--ckpt", "fusion/weights/exp/p2_unet_nosar_s0.pt", "--name", "P5_p2_unet_nosar_s0", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt"], "done": "results/eval_P5_p2_unet_nosar_s0_test.json", "max_hours": 0.5}
{"id": "P5_bench_clf", "stage": "P5", "cmd": ["python", "-I", "-u", "evaluation/classifier_benchmark.py", "--name", "P5", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt", "semantics/weights/exp/c01_p2_saropt_s1.pt", "semantics/weights/exp/c01_p2_saropt_s2.pt", "semantics/weights/exp/c02_p2_optonly_s0.pt", "semantics/weights/exp/c02_p2_optonly_s1.pt", "semantics/weights/exp/c02_p2_optonly_s2.pt", "semantics/weights/exp/c03_p2_focal_s0.pt", "semantics/weights/exp/c03_p2_focal_s1.pt", "semantics/weights/exp/c03_p2_focal_s2.pt", "semantics/weights/exp/c04_p2_temporal_s0.pt", "semantics/weights/exp/c04_p2_temporal_s1.pt", "semantics/weights/exp/c04_p2_temporal_s2.pt", "semantics/weights/exp/c06_p2_balanced_s0.pt", "semantics/weights/exp/c06_p2_balanced_s1.pt", "semantics/weights/exp/c06_p2_balanced_s2.pt", "semantics/weights/exp/c07_p2_stack2_s0.pt", "semantics/weights/exp/c07_p2_stack2_s1.pt", "semantics/weights/exp/c07_p2_stack2_s2.pt", "semantics/weights/exp/c08_p2_ftgauss_s0.pt", "semantics/weights/exp/c08_p2_ftgauss_s1.pt", "semantics/weights/exp/c08_p2_ftgauss_s2.pt", "semantics/weights/exp/c09_p2_ftfusion_s0.pt", "semantics/weights/exp/c09_p2_ftfusion_s1.pt", "semantics/weights/exp/c09_p2_ftfusion_s2.pt", "--fusion", "fusion/weights/exp/p2_crcdnet_s0.pt", "fusion/weights/exp/p2_crcdnet_s1.pt", "fusion/weights/exp/p2_crcdnet_s2.pt", "fusion/weights/exp/p2_crcdnet_s3.pt", "--ref", "c01_p2_saropt", "--levels", "headline_25", "--temp-per-pipeline"], "done": "results/classifier_benchmark_P5_test.json", "max_hours": 2}
{"id": "P5_bench_clf_stagea", "stage": "P5", "cmd": ["python", "-I", "-u", "evaluation/classifier_benchmark.py", "--name", "P5_stagea", "--split", "test", "--phase5-confirmed", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt", "semantics/weights/exp/c01_p2_saropt_s1.pt", "semantics/weights/exp/c01_p2_saropt_s2.pt", "semantics/weights/exp/c02_p2_optonly_s0.pt", "semantics/weights/exp/c02_p2_optonly_s1.pt", "semantics/weights/exp/c02_p2_optonly_s2.pt", "semantics/weights/exp/c03_p2_focal_s0.pt", "semantics/weights/exp/c03_p2_focal_s1.pt", "semantics/weights/exp/c03_p2_focal_s2.pt", "semantics/weights/exp/c04_p2_temporal_s0.pt", "semantics/weights/exp/c04_p2_temporal_s1.pt", "semantics/weights/exp/c04_p2_temporal_s2.pt", "semantics/weights/exp/c06_p2_balanced_s0.pt", "semantics/weights/exp/c06_p2_balanced_s1.pt", "semantics/weights/exp/c06_p2_balanced_s2.pt", "semantics/weights/exp/c07_p2_stack2_s0.pt", "semantics/weights/exp/c07_p2_stack2_s1.pt", "semantics/weights/exp/c07_p2_stack2_s2.pt", "semantics/weights/exp/c08_p2_ftgauss_s0.pt", "semantics/weights/exp/c08_p2_ftgauss_s1.pt", "semantics/weights/exp/c08_p2_ftgauss_s2.pt", "semantics/weights/exp/c09_p2_ftfusion_s0.pt", "semantics/weights/exp/c09_p2_ftfusion_s1.pt", "semantics/weights/exp/c09_p2_ftfusion_s2.pt", "--fusion", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt", "--ref", "c01_p2_saropt", "--levels", "headline_25", "--temp-per-pipeline"], "done": "results/classifier_benchmark_P5_stagea_test.json", "max_hours": 2}
{"id": "P5_change_c01", "stage": "P5", "cmd": ["python", "-I", "-u", "evaluation/change_benchmark.py", "--name", "P5_c01_p2_saropt", "--split", "test", "--phase5-confirmed", "--levels", "headline_25", "high_60", "--scenarios", "t2", "both", "--clf", "semantics/weights/exp/c01_p2_saropt_s0.pt", "semantics/weights/exp/c01_p2_saropt_s1.pt", "semantics/weights/exp/c01_p2_saropt_s2.pt", "--fusion", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt", "--thresholds", "logs/change_thresholds_c01_p2_saropt.json", "--no-rule"], "done": "results/change_benchmark_P5_c01_p2_saropt_test.json", "max_hours": 1}
{"id": "P5_change_cc01", "stage": "P5", "cmd": ["python", "-I", "-u", "evaluation/change_benchmark.py", "--name", "P5_cc01_p2_saropt", "--split", "test", "--phase5-confirmed", "--levels", "headline_25", "high_60", "--scenarios", "t2", "both", "--head", "semantics/weights/exp/cc01_p2_saropt_s0.pt", "semantics/weights/exp/cc01_p2_saropt_s1.pt", "semantics/weights/exp/cc01_p2_saropt_s2.pt", "--fusion", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s1.pt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s2.pt", "--thresholds", "logs/change_thresholds_cc01_p2_saropt.json", "--no-rule"], "done": "results/change_benchmark_P5_cc01_p2_saropt_test.json", "max_hours": 1}
{"id": "P5_stress_stagea_c01", "stage": "P5", "cmd": ["python", "-I", "-u", "evaluation/stress_test.py", "--name", "P5_stagea_c01", "--split", "test", "--phase5-confirmed", "--fusion-ckpt", "fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt", "--clf-ckpt", "semantics/weights/exp/c01_p2_saropt_s0.pt", "--out-dir", "results"], "done": "results/stress_P5_stagea_c01_test.json", "max_hours": 1.5}
```

## 5. Deviations from the original plan (all logged when they happened)
- Protocol P1 → P2 (23 Nov): the P1 runs e01–e06 were inspected on val before P2 existed. That is a small leak, so their numbers are not headline claims.
- Stage A: losses were swept only on the top-3 architectures, not the full factorial (CPU budget). The refinement head (the new idea) adds nothing measurable (+0.035 dB, noise).
- A cloud-shadow module and a perceptual loss were not built: no real shadows in the benchmark, and a 528 MB download (user's choice).
- Calibration: per-pipeline temperatures were adopted after the pooled temperature made clear-sky ECE worse (Stage B, negative finding).
- Real-cloud evaluation (`data_tools/real_cloud_export.py`) was not run: it needs the user's Earth Engine account.
- The split leak was found on 24 Nov. `splits.json` was not changed; the sensitivity analysis was pre-registered on 25 Nov.
- Classifier seed spread (±0.047 clean mIoU for c01) makes single-seed classifier comparisons fragile. Phase 5 uses 3 seeds wherever val did.

- `fusion/eval_fusion.py` **deliberately had no test option**. Stage F replaced that block with the same `--phase5-confirmed` guard the other evaluators use, because Phase 5 needs a reconstruction command. The user can ask for the block to be restored.
- The main evaluation code is fingerprinted too (added 2026-12-01), so a later edit to it shows up in step 2 of section 4.

## 6. Known limitations (carried into the model card and the paper)
- Weak labels (DW) and synthetic clouds throughout. There are no real clouds, real shadows or ground-truth land cover.
- Val has 6 AOIs (5 without Dubai) and test 7, so the AOI-level CIs are wide. Bare Land is effectively one AOI on val.
- The LORO PSNR gain is smaller than val's. Only Dubai is near training data (3 km); the other five val AOIs are 61–259 km from the nearest train AOI. The earlier explanation "val AOIs neighbour training AOIs" was wrong.
- The no-fill pipeline collapses when SAR is zeroed (0.441 → 0.116 mIoU). "SAR missing" sets SAR to the train mean, a scene-wide input unlike anything in training, so −0.82 dB likely overstates what SAR is worth (the U-Net trained without SAR gains 0.30 dB less than with it). The "85 %" and "static structure prior" readings are hypotheses, not results.
- The multi-date classifiers assume the other dates are clear, which is optimistic.
- One CPU laptop: Stage A used a reduced budget (1500 iterations at rung 2), so the absolute PSNR is not state of the art. The comparisons are at equal budget.

## 7. Reproduction
- Environment: `requirements-lock.txt` (pinned; torch CPU), machine details in `docs/environment.md`.
- Everything from the exported data: `python -I run_all.py` (`--dry-run` lists every job and its CPU-hour estimate; `--status` shows the queue). The step-by-step guide is in `docs/reproduce.md`.
- Seeds:
  - training seeds are in the job ids (`_s0`, `_s1`, …);
  - mask seeds: headline 1234+i; stress rect/blob/noise seeds are recorded in each stress file;
  - bootstrap seed 0.
- Full program compute: about 75 h of job wall time (`logs/program/status.tsv`, one job at a time, 23–27 Nov). Elapsed time was about 3.5 days, including about 1 day lost to sleep, battery and Windows Update interruptions (`docs/program_status.md`).

## 8. Decisions before Phase 5 (2026-12-01 23:20)
Asked to choose, the user replied "do whatever is oprefereable". That was taken to settle the reversible choices:
- **Stage A winner frozen as the main fusion model** (a tie with the other finalists; nothing beats it).
- **MIDs accepted** as proposed; they are not changed after seeing test.
- **Per-pipeline temperatures** kept, as chosen in Stage E.
- **The guarded test option in `fusion/eval_fusion.py` stays.**
- The real-cloud export is not run (it needs the user's Earth Engine account).

It was not taken as sign-off for the test run. Asked about that separately, the user replied **"commit and run"** (2026-12-01 23:40): that is the Phase 5 sign-off. Sections 1-3 are frozen from here.
