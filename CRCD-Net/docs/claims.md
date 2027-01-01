# Headline claims: real vs noise (Stage E, consolidated 2026-11-27; Phase 5 test results added 2026-12-04)
Every headline claim of the research program in one place: effect, AOI-cluster 95% CI, verdict, the pre-registered no-Dubai sensitivity analysis, and the out-of-region (LORO) check where it exists.
All numbers come from saved files via `evaluation/stats.py` (no compute). The source of each row is in the last column.
**Test results (the one Phase 5 run) are in section P.** Sections A–D are val and LORO only. Section Q (post hoc, train + val only) explains the LORO vs val gap; Q.3 compares it with folds held out by landscape type. **Sections U, Y, Z and AA (post hoc) are mostly about the multi-date fill, which is not a model of the study: on val, at 100 places drawn by lot, with a curved relation, and under real clouds at 23 training sites.**

**How to read a verdict** (`evaluation/stats.py`, RULE):
- AOI-cluster paired bootstrap (10,000 resamples, seed 0; change-benchmark claims use that benchmark's 2,000) with Holm correction within each file's claim family.
- Minimum meaningful differences (MIDs): 0.10 dB PSNR, 0.005 SSIM, 0.01 mIoU / IoU, 0.02 change F1. Marked **PROPOSED, needs the user's sign-off** in `stats.py`. The change-F1 MID was fixed before any Stage C result.
- **real** = all three hold: Holm-adjusted AOI-cluster p < 0.05, |effect| ≥ the MID, and the sign agrees in ≥ 2/3 of AOIs (4 of 6 on val), so one AOI cannot carry it.
- **negligible** = the p and sign conditions hold, but the effect is under the MID.
- **suggestive** = not the above, but the unadjusted AOI p or the scene-level p is < 0.05.
- **noise** = none of these.
- **insufficient** = a per-class claim whose class is in fewer than 3 AOIs (Q.3: a landscape-type claim with fewer than 3 target AOIs; no test, not in the Holm family).

**Common caveats:**
- val has 6 AOIs (5 without Dubai), so the CIs are wide.
- Land-cover and change scores are agreement with Dynamic World (DW) weak labels.
- Reconstruction is scored on synthetic clouds over cloud-free scenes.
- The test split appears only in section P (Phase 5, run once after sign-off).

Default setting: 25% synthetic cloud, hidden pixels, val, P2 protocol. A cloud level is the least a mask hides: whole rectangles are laid until it is passed, so 10, 25, 30 and 60% hide 16, 30, 35 and 62% of a validation scene on average.

## A. Reconstruction (fusion fill vs Gaussian fill)

| # | claim | diff | AOI 95% CI | verdict (6 AOIs) | without Dubai | out of region (LORO, 6 regions) | source |
|---|---|---|---|---|---|---|---|
| A1 | Stage A winner beats the Gaussian fill, PSNR (seeds 0 / 1 / 2) | +0.67 / +0.72 / +0.68 dB | s0 [+0.32, +1.23] | **real** ×3 (6/6 AOIs) | +0.75 / +0.80 / +0.74, real ×3 | **+0.19 dB, suggestive** (region CI [−0.24, +0.42]); northwest −0.79, gulf −0.18. Over three LORO seeds (Q.2, post hoc): +0.19 / +0.17 / +0.29, none real; northwest negative for all, gulf −0.18 to +0.08 | `logs/stageA/stats/stats_winner_s*.md`, `logs/stageD/stats/stats_loro_fus_region.md` |
| A2 | Stage A winner, composite SSIM | +0.020 / +0.017 / +0.018 | s0 [+0.015, +0.025] | **real** ×3 | real ×3 | **+0.013, real** (post hoc, LORO seeds 1 / 2: +0.012 suggestive / +0.013 real; Q.2) | same |
| A3 | Stage A winner vs P2 CRCDNet, PSNR (s0 vs s0, same scenes) | +0.36 dB | [+0.08, +0.72] | **real** | (not run) | – | `stats_winner_s0_vs_p2crcdnet_s0.md` |
| A4 | P2 CRCDNet beats the Gaussian fill, PSNR (s0–s3) | +0.30 / +0.12 / +0.21 / +0.35 | s0 [+0.08, +0.57] | real / noise / suggestive / suggestive | real / noise / real / suggestive | – | `logs/stageE/stats_eval_E{,_nodubai}.md` |
| A5 | P2 CRCDNet, composite SSIM (s0–s3) | +0.007 / +0.006 / +0.005 / +0.005 | s0 [+0.001, +0.013] | real / suggestive ×3 | real / suggestive ×3 | – | same |
| A6 | SAR is what makes the fill work: U-Net with vs without SAR | +0.38 vs +0.08 dB | full [+0.15, +0.74]; no SAR [−0.17, +0.28] | real vs **noise** | real vs suggestive | – | same |
| A7 | SAR alone cannot fill (U-Net SAR only) | −3.29 dB | [−6.32, −0.68] | real (worse) | suggestive | – | same |
| A8 | Plain hidden-pixel SSIM overstates the gain (review finding 1) | CRCDNet +0.0104 → +0.0060 composite | – | method correction | – | – | experiments.md, Stage E §1 |
| A9 | Stage A winner keeps its gain at 10–90% cloud, rectangles and blobs (descriptive, 1 seed) | +0.42 to +0.89 dB | – | not tested (unpaired) | – | – | `logs/stageD/stress_stagea_c01.md` |
| A10 | P2 CRCDNet loses its gain on blob-shaped clouds (descriptive) | −0.08 to +0.14 dB (rect +0.23 to +0.49) | – | not tested (unpaired) | – | – | `logs/stageD/stress_p2crcdnet_c01.md` |
| A11 | Seed ensembling improves the fill | +0.02 to +0.06 dB | e.g. [+0.034, +0.055] | **negligible** (< MID) | negligible | – | `logs/stageD/stats/stats_uncertainty_*.md` |

## B. Land cover under cloud (hidden-pixel mIoU vs DW)

| # | claim | diff | AOI 95% CI | verdict | without Dubai | LORO | source |
|---|---|---|---|---|---|---|---|
| B1 | Fusion fill beats the Gaussian fill with the untuned c01 (Stage A winner s0 / s1 / s2) | +0.052 / +0.064 / +0.061 | s1 [+0.024, +0.086] | suggestive / **real** / suggestive | suggestive ×3 | **−0.007, noise** | `stats_winner_s*.md`, `stats_loro_fus_region.md` |
| B2 | Same with P2 CRCDNet (s0–s3) | +0.035 / +0.041 / +0.057 / +0.063 | s0 [+0.012, +0.046] | real / suggestive / suggestive / real | real / noise / noise / real | – | `stats_eval_E{,_nodubai}.md` |
| B3 | Same over 3 c01 seeds (P2 CRCDNet fill) | +0.023 | [+0.004, +0.031] | suggestive | suggestive (+0.018) | – | `logs/stageE/stats_stageB{,_nodubai}.md` |
| B4 | No fill (cloud-aware) vs fusion fill, c01 × 3 seeds | +0.020 | [−0.052, +0.115] | noise | +0.054 suggestive | no fill vs Gaussian −0.047, noise (fold means 0.381 / 0.363 / 0.342) | same; `stats_loro_fus_region.md` |
| B5 | Once a classifier is fine-tuned on fills (c09), fusion vs Gaussian fill | +0.011 | [−0.005, +0.021] | suggestive | noise | – | `stats_stageB.md` |
| B6 | …and it then needs the fill: c09 no fill vs fusion fill | −0.139 | [−0.154, −0.069] | **real** | −0.104 real | – | same |
| B7 | **SAR is essential:** optical-only c02 vs c01, no fill | −0.253 | [−0.268, −0.133] | **real** | −0.265 suggestive | – | same |
| B8 | **Multi-date input:** c07 stacked dates vs c01, no fill | +0.199 | [+0.072, +0.246] | **real** | +0.109 suggestive | – | same |
| B9 | c04 temporal context vs c01, no fill | +0.192 | [+0.040, +0.236] | suggestive | +0.085 suggestive | – | same |
| B10 | c07 vs c01 on clear sky | +0.035 | [−0.055, +0.047] | suggestive | **−0.014 real** (sign flips) | – | same |
| B11 | The cloud costs a classifier mIoU: no fill vs true optical | −0.153 (val, c01 s0) | – | – | – | **−0.269 pooled, real** (fold gap 0.217 ± 0.103) | `stats_loro_clf_region.md` |
| B12 | Classifier seed ensemble vs one member, clear sky | +0.072 | [+0.007, +0.079] | real | +0.012 real | – | `stats_uncertainty_c01_p2_saropt{,_nodubai}.md` |
| B13 | Classifier seed ensemble vs one member, 25% / 60% cloud | +0.009 / +0.004 | [−0.018, +0.020] | noise | −0.017 suggestive / **−0.025 real** | – | same |
| B14 | Per-pipeline temperatures improve calibration (descriptive) | mean ECE 0.111 → 0.072 | – | not tested | – | – | experiments.md, Stage E §3 |

## C. Change detection under cloud (hidden-pixel F1 vs DW change, 25% cloud on the later date)

| # | claim | diff | verdict | without Dubai | source |
|---|---|---|---|---|---|
| C1 | Stage A fusion fill beats the Gaussian fill | +0.01 to +0.03 F1, positive in 54/60 claims | 0 real (mostly suggestive) | 57/60 positive, **10 real** (up to +0.085) | `logs/stageC/stats/stats_*{,_nodubai}.md` |
| C2 | No fill vs fusion fill: urban gain | no fill better in 14/20 | suggestive / noise | **real** for the change heads (cc01 +0.030 to +0.035, cc05 +0.040) | same |
| C3 | No fill vs fusion fill: forest loss / water | fusion fill better in 15/20 / 12/20 | suggestive / noise | c08/c09 urban: no fill −0.085 to −0.102 real | same |
| C4 | Calibrated thresholds vs argmax (whole region) | up in 99/117 claims, typically 0 to +0.03 | **12 real** | 41 real | same |
| C5 | Cloud removes most of the change signal: urban F1 0.09–0.19 → 0.004–0.07, water 0.2–0.75 → 0.015–0.18 | descriptive | – | – | `docs/stageC_results.md` |
| C6 | Calibration does not fix area over-prediction on hidden pixels (×1.1 to ×12; water ×4 to ×19) | descriptive | – | – | same |

## D. Robustness (paired stress claims vs the same scenes without stress; Stage A fill s0, classifier c01 s0)

| # | claim | diff | AOI 95% CI | verdict | without Dubai | source |
|---|---|---|---|---|---|---|
| D1 | **Missing current-date SAR**, no-fill classifier | −0.326 mIoU (0.441 → 0.116) | [−0.347, −0.183] | **real** | −0.345 real | `logs/stageD/stats/stats_stress_stagea_c01{,_nodubai}.md` |
| D2 | Missing current SAR, fusion fill PSNR | −0.82 dB (now −0.15 below Gaussian) | [−1.77, −0.25] | **real** | −0.84 real | same |
| D3 | Missing current SAR, P2 CRCDNet fill PSNR | −0.25 dB (still +0.05 over Gaussian) | [−0.58, −0.06] | real | −0.31 real | `stats_stress_p2crcdnet_c01*.md` |
| D4 | Missing current SAR, temporal c04 no fill | −0.128 mIoU | [−0.171, −0.066] | real | −0.139 real | `stats_stress_stagea_c04temporal*.md` |
| D5 | SAR noise σ = 3 dB, fusion fill PSNR / no-fill mIoU | −0.03 dB / +0.009 | [−0.07, +0.01] / [+0.003, +0.014] | noise / negligible | noise / real (+0.010) | `stats_stress_stagea_c01*.md` |
| D6 | SAR from the nearest other date (~2 yr), fusion fill PSNR | −0.12 dB | [−0.22, −0.04] | real (just over the MID) | −0.12 real | same |
| D7 | SAR 3 yr / 5 yr away, fusion fill PSNR | −0.06 / −0.11 dB | [−0.12, +0.00] / [−0.26, +0.03] | noise / noise | noise / suggestive | same |
| D8 | SAR 2–5 yr away, no-fill mIoU | −0.002 / −0.001 / −0.008 | – | noise ×3 | 5 yr −0.021 real | same |
| D9 | Fusion seed std flags the top-10% errors (descriptive) | AUROC 0.82–0.91, vs 0.73–0.76 distance-to-visible and 0.81–0.84 Gaussian disagreement | – | not tested | – | `logs/stageD/uncertainty_*.md` |

**D2, all seeds (post hoc, 2026-12-21, val only).** D2 is seed 0. Rerun for seeds 1 and 2 of the Stage A fill (`evaluation/stress_test.py`, same settings, classifier c01 of the same seed), the fill with the current SAR missing ends −0.15 [−0.59, +0.21] / +0.05 [−0.29, +0.37] / +0.05 [−0.31, +0.38] dB against the Gaussian fill for seeds 0 / 1 / 2, noise for every seed (AOI-cluster bootstrap, Holm over the 2 conditions of each seed's file; `evaluation/stress_vs.py` one-file mode, `logs/postP5/stats/stress_fill_stagea_s<N>.json`). The fill's gain needs the current radar image. Radar on, the same runs give +0.668 / +0.716 / +0.676, equal to the saved val scores.

## What survives (real on all AOIs and without Dubai)
- The Stage A fusion model beats the Gaussian fill on val: PSNR and composite SSIM, all 3 seeds (A1, A2). In LORO only the SSIM gain is real (LORO seed 0; post hoc, seeds 1 and 2: composite SSIM suggestive and real, PSNR never real; Q.2). **On test both are real for all 3 seeds, at val size (+0.68 to +0.78 dB; T1, T2), and it beats P2 CRCDNet (T3).**
- Classifiers fine-tuned on fills depend on the fill (B6). **Holds on test (T9).**
- Zeroing SAR at inference is the worst stress tested (D1–D4). **Holds on test (T11).**

## What holds only in part
- **The gain does not grow with cloud cover (A1, post hoc 2026-12-29, val).** As scored it is +0.56 to +0.67 dB at 10 % cloud and +0.78 to +0.90 at 60 %. The extra at 60 % comes from an empty frame around the exports, which the Gaussian fill smears into its gaps. With the frame as missing data the gain is about the same at every level (+0.59 to +0.70 dB, real for all 3 seeds). The headline at 25 % hardly moves: +0.68 / +0.66 / +0.66 against +0.67 / +0.72 / +0.68 (experiments.md, section N; no claim or verdict changes).
- **LORO vs val (A1).** On the **same 6 val AOIs**, LORO still gives +0.41 dB (val protocol +0.67 to +0.72); on the 25 train AOIs it gives +0.13. So of the ~0.50 dB drop, about 0.28 is same-AOI and 0.22 is the different AOI mix. One AOI, Nagarjuna Sagar (+1.86 → +0.59), makes up most of the same-AOI part; the other five average +0.45 (val) vs +0.37 (LORO). Dubai hardly changes (+0.30 → +0.27). The two runs also use different cloud masks, so this was indicative only. **Post hoc on identical pixels (section Q): the same-AOI part is a model effect, not a mask effect.** On AOIs neither model trained on, the full Stage A model beats the LORO fold models by +0.27 to +0.34 dB (real, 3 seeds); the masks change the gain by −0.11 to −0.02 dB (noise). The negative LORO regions (northwest −0.79, gulf −0.18) have AOI CIs that include 0. Only Dubai is near training data (3 km); the other five val AOIs are 61–259 km from the nearest train AOI. The earlier explanation "val AOIs neighbour training AOIs" was wrong.
- **SAR is essential (A6, B7).** Real on all AOIs. Without Dubai, the optical-only classifier's loss (B7) is only suggestive, and the no-SAR U-Net still gains +0.18 dB (suggestive), so its gain does not "vanish". **On test the no-SAR U-Net gains +0.20 dB, real (T4 fails).** What holds on val and test is that SAR adds about 0.3 dB (+0.38 vs +0.08 on val, +0.48 vs +0.20 on test; an unpaired difference, not tested). The optical-only classifier's loss holds on test (T7, −0.281 real).
- **The cloud costs mIoU (B11).** Real in LORO. But "more in unseen regions" is **not supported**: the −0.153 is seed 0 only, whose true-optical score is low (0.594; 3-seed mean 0.647). On the same 6 AOIs, no fill scores 0.426 (LORO) vs 0.441 (val).
- **Multi-date input (B8).** Real on all AOIs, suggestive without Dubai, and slightly worse on clear sky without Dubai (B10). **On test only +0.052, suggestive (T8 passes on sign only).**
- **Change F1 from a better fill (C1).** Real only without Dubai, and only in some claims. **On test 11 of 12 claims are positive and none is real (T10).**
- **"A better fill gives better land cover" (B1–B3).** Positive on val, noise in LORO (on the same 6 AOIs LORO gives 0.453 vs 0.460). **On test it is positive again: +0.046 to +0.049 with the untuned c01 s0, real for 2 of 3 fusion seeds, also without the overlapping AOI (T5 fails: predicted at most 1).** Pooled over 3 c01 seeds it is +0.036, suggestive. Once the classifier is fine-tuned on fills it is suggestive on val (B5) and +0.025 to +0.027 on test (c08 real, c09 suggestive). So it holds on val and test but not in held-out regions.

## What does not survive
- "No fill is the best land-cover pipeline": noise on all val AOIs; **suggestive without Dubai** (+0.054 over the fusion fill, B4); not reproduced in LORO. **On test no fill is behind both fills** (−0.050 vs the P2 CRCDNet fill, −0.059 vs the Stage A fill, both suggestive; T6).
- Seed ensembles do not improve accuracy under cloud (A11, B13).

**SAR caveat (D1–D8).** "SAR missing" sets SAR to the train mean, a scene-wide input unlike anything in training, so −0.82 dB likely overstates what SAR is worth (the U-Net trained without SAR gains 0.30 dB less than with it). The "85 %" and "static structure prior" readings are hypotheses, not results.

*Corrected 2026-12-01: see "Corrections" at the end of `docs/experiments.md`.*

## P. Phase 5: the one test run (7 AOIs, 26 scenes, 25% cloud, hidden pixels)
- **Run:** 2026-12-01 23:41 to 2026-12-02 02:24. All 14 jobs ok (`logs/program/status.tsv`). All 56 fingerprints in `docs/final_protocol.sha256` still matched after the run. Two scripts were changed later, on 28 Dec: `fusion/eval_fusion.py` and `evaluation/stats.py` each got one optional flag for post-hoc validation runs (`--out-dir`, `--downstream`). None of the 14 test commands uses them. The code that ran is in commit `e814b46d`; the other 54 files still match.
- **Statistics:** computed on 2026-12-04. `results/stats_<file>.{md,json}`, and `results/stats_<file>_nodubai.*` without `custom_25p2986_55p3123` (the test AOI inside val Dubai).
- Same rule as above: 10,000 AOI-cluster resamples (change 2,000), Holm per file, and "real" needs ≥ 2/3 of the 7 AOIs to agree.
- Nothing was retrained, re-selected or re-thresholded after seeing test.
- **9 of 11 predictions pass; T4 and T5 fail.** T8 passes on sign only.

| # | claim | prediction | test (7 AOIs) | without the overlapping AOI (6) | val | LORO | result |
|---|---|---|---|---|---|---|---|
| T1 | Stage A fill vs Gaussian fill, PSNR (s0 / s1 / s2) | ≥ +0.10 dB, all 3 seeds | +0.78 / +0.68 / +0.72 dB, **real ×3** (s0 [+0.33, +1.40]) | +0.85 / +0.74 / +0.75, real ×3 | +0.67 / +0.72 / +0.68, real ×3 | +0.19, suggestive | **pass** |
| T2 | same, composite SSIM | ≥ +0.005 and real for ≥ 2 of 3 | +0.022 / +0.017 / +0.019, **real ×3** (s0 [+0.016, +0.029]) | +0.023 / +0.018 / +0.020, real ×3 | +0.020 / +0.017 / +0.018, real ×3 | +0.013, real | **pass** |
| T3 | Stage A s0 vs P2 CRCDNet s0, PSNR | positive | +0.38 dB, **real** [+0.13, +0.69] | +0.39, real | +0.36, real | – | **pass** |
| T4 | U-Net with SAR / without SAR, each vs the Gaussian fill, PSNR | with SAR positive; without SAR ~0 | +0.48 real [+0.22, +0.86] / **+0.20 real** [+0.14, +0.26], 7/7 AOIs up | +0.48 / +0.20, real both | +0.38 real / +0.08 noise | – | **fail**: the no-SAR U-Net is not ~0 |
| T5 | Stage A fill vs Gaussian fill, downstream mIoU (c01 s0; fusion s0 / s1 / s2) | real for at most 1 of 3 | +0.048 **real** / +0.046 suggestive / +0.049 **real** | +0.033 real / +0.023 suggestive / +0.031 real | +0.052 / +0.064 / +0.061 (1 of 3 real) | −0.007, noise | **fail**: 2 of 3 real |
| T6 | No fill vs P2 CRCDNet fill, mIoU (c01 × 3) | not real (two-sided) | −0.050, suggestive [−0.108, +0.033] | −0.056, suggestive | +0.020, noise (+0.054 suggestive without Dubai) | not reproduced | **pass**; sign opposite to val |
| T7 | c02 optical-only vs c01, no fill | negative, large | −0.281, **real** [−0.309, −0.081], 0/7 AOIs up | −0.287, suggestive | −0.253, real | – | **pass** |
| T8 | c07 stacked dates vs c01, no fill | positive | +0.052, suggestive [−0.006, +0.150] | +0.066, suggestive | +0.199, real | – | **pass (sign only)**; a quarter of val, not real |
| T9 | c09 (tuned on P2 CRCDNet fills): no fill vs P2 CRCDNet fill | negative, real | −0.165, **real** [−0.238, −0.059] | −0.165, real | −0.139, real | – | **pass** |
| T10 | Change F1, Stage A fill vs Gaussian fill (c01, cc01 × argmax / calibrated × 3 classes) | ≥ 9 of 12 positive | **11/12 positive** (−0.010 to +0.037); 0 real, 1 negligible | 11/12 positive, 0 real | 12/12 positive, 0 real (3 real without Dubai) | – | **pass** |
| T11 | Missing current SAR: no-fill mIoU / fill PSNR vs the same scenes with SAR | negative, large | −0.356 **real** [−0.421, −0.149] / −0.89 dB **real** [−1.93, −0.19] | −0.337 suggestive / −0.97 real | −0.326 / −0.82, real | – | **pass** |

T10's negative claim is c01 + calibrated thresholds, urban gain (−0.010, suggestive). The negligible one is cc01 argmax, forest loss: +0.018, Holm p 0.03, under the 0.02 MID.

**Reading**
1. **The reconstruction gain holds on test at val size**: T1 to T3 pass, and test agrees with val rather than with LORO's +0.19.
   - Per AOI (s0 / s1 / s2), the median gain is +0.58 / +0.54 / +0.56 dB. One AOI, KRS reservoir, gains +1.9 to +2.4 dB, like Nagarjuna Sagar on val (also a reservoir).
   - The lowest gain is in the AOI that overlaps Dubai (−0.12 / −0.01 / +0.31). Dropping it raises every fill-vs-Gaussian PSNR and composite-SSIM gain (all 9 fusion evals), so the overlap did not inflate the reconstruction results (it does lower the mIoU gains, T5).
   - Why test sides with val and not with LORO is **not tested**. It is not that test sits closer to training: its AOIs are as far from the training AOIs as val's or farther (section P.1).
2. **T4 fails.** Without SAR the U-Net still beats the Gaussian fill on test (+0.20 dB, real, 7/7 AOIs). So "SAR is what makes the fill work" is too strong. What holds on both splits is that SAR adds about 0.3 dB (an unpaired difference, not tested).
3. **T5 fails in the fill's favour.** With the untuned c01 s0, the Stage A fill beats the Gaussian fill on mIoU for all 3 fusion seeds (+0.046 to +0.049), real for 2 of them, also without the overlapping AOI.
   - LORO's null result does not reproduce on test.
   - With the 3 c01 seeds pooled (`classifier_benchmark_P5_stagea_test`, a secondary file) it is +0.036, suggestive.
   - With P2 CRCDNet fills it is +0.022 to +0.041 per seed, suggestive ×4.
4. **No fill does not beat a fill on test.** It is −0.050 vs the P2 CRCDNet fill (T6), −0.059 vs the Stage A fill and −0.023 vs the Gaussian fill (noise). Val's lean towards no fill without Dubai (+0.054) reverses.
5. **Multi-date input shrinks to a quarter of val** (+0.052, suggestive). T8 passes only because its prediction was the sign.
6. **SAR outage is still the worst failure** (T11). The fill drops to 0.11 dB below the Gaussian fill (val 0.15).
   - The classifier with the Stage A fill falls further than no fill (−0.381 vs −0.356).
   - Under the outage the Gaussian fill is the best pipeline (mIoU 0.319 vs 0.230 with the fusion fill and 0.200 with no fill).
7. **Test is easier than val** for land cover (c01 s0): true optical 0.655, Stage A fill 0.611, Gaussian fill 0.563 and no fill 0.555. On val these are 0.594 / 0.410 / 0.358 / 0.441. Absolute scores are not comparable across splits; the paired differences are.

### P.1 Post hoc (2026-12-05): what the test split is made of, and a second overlap with val
Run on the user's request after Phase 5: `python -I tools/phase5_aoi_meta.py --allow-test` reads the test S2 headers and DW labels (no model, no prediction) and writes `results/test_meta.json`. It uses the same rules as `evaluation/folds/aoi_meta.json` (bbox from the first S2 header; DW merged classes, top probability ≥ 0.5, all dates). None of this is pre-registered.

**A second test AOI overlaps val.** `bailadila_mining_test` contains val `custom_18p6600_81p2000` wholly: the same centre, 14 % of the test footprint. 2 of their 4 dates are identical (2018-02-01, 2023-02-01).
- The protocol knew only the Dubai crop, so the pre-registered "without overlap" column drops one AOI, not two.
- No Phase 5 model was trained or selected on val (selection used the train selection slice), so this is not a training leak. It means part of one test AOI repeats val ground, often on the same dates, and the predictions were written after seeing val.

Post-hoc statistics: `results/stats_<file>_nobailadila.*` and `results/stats_<file>_nooverlaps.*` (without both). Same tests, rules and Holm families as above.

| # | prediction | without Bailadila (6 AOIs) | without both overlapping AOIs (5) | result (6 / 5) |
|---|---|---|---|---|
| T1 | ≥ +0.10 dB, all 3 seeds | +0.83 / +0.73 / +0.75, real ×3 | +0.92 / +0.80 / +0.79, real ×3 | pass / pass |
| T2 | ≥ +0.005 and real for ≥ 2 of 3 | +0.025 / +0.019 / +0.021, real ×3 | +0.025 / +0.020 / +0.022, real ×3 | pass / pass |
| T3 | positive | +0.39, real | +0.40, real | pass / pass |
| T4 | with SAR positive; without SAR ~0 | +0.55 / +0.21, real both | +0.56 / +0.22, real both | fail / fail |
| T5 | real for at most 1 of 3 | +0.062 real / +0.050 suggestive / +0.060 real | +0.046 real / +0.027 suggestive / +0.041 real | fail / fail |
| T6 | not real | −0.023, noise | −0.030, noise | pass / pass |
| T7 | negative, large | −0.303, real | −0.310, real | pass / pass |
| T8 | positive | +0.068, suggestive | +0.083, suggestive | pass / pass (sign only) |
| T9 | negative, real | −0.112, real | −0.111, **suggestive** [−0.147, −0.013], Holm p 0.18 | pass / **fail** |
| T10 | ≥ 9 of 12 positive | 11/12 positive, 0 real | 11/12 positive, 0 real | pass / pass |
| T11 | negative, large | −0.381 real / −0.91 dB suggestive | −0.362 real / −1.01 dB real | pass / pass |

- **Without Bailadila the verdicts are unchanged (9 of 11).** Without both overlapping AOIs, 8 of 11 pass. T9 loses "real" with 5 AOIs, though its AOI CI still excludes 0 and its sign holds in 4 of 5 AOIs (the fifth is 0.000).
- Dropping the overlaps raises every reconstruction gain (T1–T4) and the multi-date gain (T8). The mIoU gains (T5) move both ways. So the overlaps did not inflate the headline results.

**What test is made of** (pooled over 26 scenes, 3.30 M labelled pixels): Forest / Agriculture / Urban / Bare Land / Water = 0.52 / 0.15 / 0.12 / 0.07 / 0.14, with 26 % of pixels ignored.
- Test is the most forested split (train 0.30, val 0.27); 59 % of its Forest is in Bailadila.
- Bare Land is 74 % `kutch_flats` and 22 % the Dubai crop, so unlike val (99 % Dubai) it is mostly not the Gulf. `kutch_flats` has the least confident labels: 55 % of its pixels are ignored.
- Water is 93 % `krs_reservoir`. KRS also has the largest reconstruction gain (+1.9 to +2.4 dB), as the reservoir Nagarjuna Sagar does on val.

**Distance to training does not explain why test agrees with val.** Centre distance to the nearest train AOI:
- Dubai crop 3 km, `custom_12p9532_80p1416` 26 km, `krs_reservoir` 62 km, `bailadila_mining_test` 241 km, `hyderabad_outskirts` 245 km, `kutch_flats` 353 km, `parbhani_rural` 489 km.
- Val by the same method: Dubai 3 km, the others 61–259 km. So test is no closer to training than val.
- Exploratory (Stage A s0, 7 AOIs): the two AOIs nearest training have the two smallest gains (−0.12 and +0.18 dB). The Spearman correlation between gain and distance is +0.54, not significant with 7 AOIs. Nothing here suggests that test gains come from nearness to training.

## Q. Post hoc (2026-12-05): why LORO gains less than val (train + val only)

The A1 comparison ("LORO vs val" above) was indicative only, because LORO and the val protocol hide different pixels of the same scenes. This check removes that confound.
- The full Stage A model (seeds 0–2) was scored on every LORO held-out scene with the LORO masks: `evaluation/loro.py eval --name fullA_s<N>`, 18 runs, no training.
- `evaluation/loro_gap.py` then compares it with each fold's LORO model on the same pixels, and the full model with itself under val vs LORO masks.
- Not pre-registered. The test split is not read.
- "Unseen" means the 6 val AOIs plus the 4 selection-slice AOIs; neither model trained on them. The slice did pick the full model's checkpoint, so the val-only row is the cleanest.
- The LORO fold models existed for seed 0 only, so the seeds vary only the full side. A second LORO seed was trained later for the 5 folds that hold the unseen AOIs (Q.2): against it the effect is +0.23 to +0.30 dB, real for all three full seeds. **A third LORO seed for all 6 folds (Q.2, 2026-12-09) brings the size down:** against the mean of the three LORO seeds the effect is +0.18 to +0.25 dB, real for all three full seeds; against seed 2 alone +0.04 to +0.11.
- Files: `logs/postP5/loro_gap_fullA_s<N>[_without_<aoi>].{json,md}`. Figures: `figures/loro_gap_fullA_s<N>.png` and `figures/loro_gap_fullA_s<N>_by_aoi.png`.

| claim (PSNR, dB, unless stated; AOI 95 % CI) | s0 | s1 | s2 |
|---|---|---|---|
| full − LORO model, same pixels, unseen (10 AOIs, 38 scenes; corrected 2026-12-05 from "115", the count of all held-out scenes) | +0.34 [+0.13, +0.63], real | +0.33 [+0.17, +0.55], real | +0.27 [+0.09, +0.49], real |
| … val AOIs only (6) | +0.37 [+0.06, +0.83], real | +0.34 [+0.11, +0.69], real | +0.29 [+0.06, +0.62], real |
| … selection AOIs only (4) | +0.28, real | +0.32, real | +0.24, real |
| … composite SSIM, unseen | +0.007, real | +0.004, negligible | +0.005, real |
| full model's gain, val masks − LORO masks (6 val AOIs, 24 scenes) | −0.11 [−0.25, +0.01], noise | −0.04 [−0.16, +0.06], noise | −0.02 [−0.09, +0.05], noise |
| downstream mIoU, full fill − LORO fill (fold's LORO classifier), unseen | +0.001, noise | +0.016, suggestive | +0.013, noise |
| without Dubai: full − LORO, unseen | +0.35, real | +0.36, real | +0.28, real |
| without Nagarjuna Sagar: full − LORO, unseen | +0.20, real | +0.24, real | +0.18, real |

- **The same-AOI part of the LORO drop is a model effect, not a mask effect.** On the 6 val AOIs:
  - the full model gains +0.67 / +0.72 / +0.68 dB over the Gaussian fill with val masks;
  - it gains +0.78 / +0.75 / +0.70 with LORO masks;
  - the LORO models gain +0.41 with LORO masks.
  - So the masks do not lower the gain (LORO masks raise it slightly; noise). The full model is simply better on the same pixels.
- **It is not training-set size.** The LORO models fit 20–24 AOIs (including 3–6 val AOIs from other regions); the full model fits 21.
  - What differs is coverage: the full model has training AOIs in every region, a LORO model none in its held-out one.
- **The effect is broad but uneven.**
  - It is positive in 9 / 10 / 9 of the 10 unseen AOIs (median +0.23 / +0.30 / +0.15).
  - Nagarjuna Sagar is the largest (+1.47 / +1.17 / +1.07). Without it the effect is +0.18 to +0.24, still real for all seeds.
  - Much of Nagarjuna Sagar's effect is the seed-0 LORO model: against a second LORO seed it is +0.64 / +0.34 / +0.24 (Q.2). At `jaisalmer_desert_town` it is the other way round: +1.08 to +1.20 against the second seed. Against the mean of three LORO seeds the two are the largest effects: `jaisalmer_desert_town` +0.58, Nagarjuna Sagar +0.51 (mean of full seeds; Q.2).
- **Distance does not predict the per-AOI size (exploratory).** The Spearman correlation with the extra distance to the LORO model's nearest training AOI is +0.37 / −0.14 / +0.12 (10 AOIs, p ≥ 0.29).
  - Hypothesis: what matters is landscape type within the region. For example, the full model trained on `chilika_lagoon` (east coast), and the east-coast LORO model did not; that could help on the reservoir Nagarjuna Sagar. Tested later (Q.1, exploratory): it leans the predicted way across AOIs, but not for Nagarjuna Sagar.
- **Seed spread is small.** The full model's gain on unseen AOIs ranges over 0.06 dB across seeds (+0.64 to +0.71), far less than the effect (0.27–0.34 dB here; about 0.2 dB against the mean of three LORO seeds, Q.2).
  - LORO's own seed spread was not measured here (one model per fold). Measured later for the 5 folds with unseen AOIs (Q.2): per AOI it looks larger than the full model's (two seeds against three, so only roughly), but over the 10 unseen AOIs the two LORO seeds agree on average (+0.04 dB, noise), and against the second seed the effect is +0.23 to +0.30 dB. A third LORO seed (2026-12-09) is better than both by about 0.2 dB on these AOIs (suggestive), so the LORO side's seed spread is larger than two seeds showed.
- **Sanity check:** on the 21 train AOIs, which only the full model trained on, the difference is +0.61 to +0.66 dB, about twice the unseen-AOI effect.
- **The PSNR advantage does not reach land cover.** Downstream mIoU is noise or suggestive for every seed, as in A vs B.
- **What this means for "why test agrees with val".**
  - Val and test are scored with a model whose training set covers all six regions. LORO measures transfer to a region with no training data.
  - On identical pixels that difference alone is worth about 0.2 dB on the same AOIs: +0.18 to +0.25 against the mean of three LORO seeds (Q.2, revised 2026-12-09 from "about 0.3 dB", which came from +0.27 to +0.34 against the seed-0 LORO models and +0.23 to +0.30 against seed 1). The rest of the pooled LORO drop is the AOI mix: LORO pools 25 train AOIs, where its gain is +0.13.
  - This is the most likely reason the test gains are val-sized. It cannot be checked on test, which is spent.

### Q.1 Post hoc on post hoc (2026-12-05): does landscape similarity explain the per-AOI effect? (exploratory)

- Question: Q found that distance does not predict which unseen AOIs gain most from the full model. Does landscape similarity? For each of the 10 unseen AOIs: how much closer is the most similar AOI the full model trained on than the most similar AOI its LORO model trained on?
- `evaluation/loro_landscape.py` (7 tests) reads the saved `loro_gap` reports, `evaluation/folds/aoi_meta.json` and the S1/S2 GeoTIFFs of the 31 train + val AOIs. No model is run and no test file is opened. Files: `logs/postP5/loro_landscape.{json,md}`; band medians cached in `logs/postP5/loro_landscape_features.json`.
- Two measures of "similar", each fixed before it was computed:
  1. **Class mix:** the Dynamic World Forest / Agriculture / Urban / Bare / Water fractions, compared by histogram intersection (Δsim, higher = the full model saw a closer match).
  2. **Band medians:** the median VV, VH, B2, B3, B4 and B8 over all valid pixels and dates, z-scored across the 31 AOIs, compared by Euclidean distance (Δspec = LORO distance − full distance). This one was chosen **after** seeing measure 1.
- Expected: a positive Spearman correlation with the per-AOI model effect. With 10 AOIs this is exploratory: no verdict words, two-sided p values.

| Spearman(model effect, Δ), 10 AOIs | s0 | s1 | s2 | mean of seeds | without Nagarjuna Sagar | without Dubai |
|---|---|---|---|---|---|---|
| 1. class mix (Δsim) | +0.23 (p 0.53) | +0.61 (p 0.06) | +0.41 (p 0.24) | +0.55 (p 0.10) | +0.65 (p 0.06) | +0.52 (p 0.15) |
| 2. band medians (Δspec) | +0.58 (p 0.08) | +0.53 (p 0.11) | +0.64 (p 0.04) | +0.64 (p 0.04) | +0.75 (p 0.02) | +0.62 (p 0.07) |

- **Both measures lean the predicted way; neither establishes it.** Holm over the two measures (mean of seeds) gives p 0.09 and 0.10. Water fraction alone does not predict the effect (+0.17, p 0.64).
- **Four AOIs carry the band-median result.** For the other 6, both models' nearest training AOI is the same, so Δspec = 0.
  - `telangana_rural` (+0.34 dB) and `jaisalmer_desert_town` (+0.51): only the full model trained on a closer AOI in their own region (`chimakurthy_quarry`, `thar_dunes`).
  - `madikeri_forest_town` (+0.04) and `custom_18p6600_81p2000` (+0.09), the two smallest effects: each is the other's nearest match. Both are val AOIs, so only the LORO models trained on them.
- **The largest effect is not explained.** Nagarjuna Sagar (+1.24, mean of seeds) has Δ ≈ 0 on both measures.
  - By class mix, the full model's nearest is `chilika_lagoon` (0.62), but the LORO model saw a Dubai AOI almost as similar (0.60).
  - By band medians, both models' nearest is `bandipur_dry_forest`.
  - So the `chilika_lagoon` hypothesis in Q is not supported. Whatever helps the full model there is not captured by class fractions or band medians.
- **Reading.** This is consistent with landscape coverage rather than distance, but two measures were tried on 10 AOIs. Do not report it as a finding. A real test needs several AOIs per landscape type, or folds held out by landscape type instead of by region.
- **It weakens with a second LORO seed (Q.2; added after seeing Q.2's per-AOI table).** With the LORO side averaged over seeds 0 and 1 (8 of the 10 AOIs in Q.2's first run, all 10 after its second, with the same correlations), class mix gives +0.35 (p 0.32) and band medians +0.52 (p 0.12); without Nagarjuna Sagar +0.43 and +0.60. Both stay positive, but part of the lean above was the seed-0 LORO models' per-AOI noise. With three LORO seeds (Q.2, 2026-12-09): +0.38 (p 0.28) and +0.57 (p 0.09); without Nagarjuna Sagar +0.44 and +0.60. Little change.

### Q.2 Post hoc (2026-12-05; third LORO seed added 2026-12-09): is the Q model effect robust to the LORO model's seed?

- Question: Q compared the full model (3 seeds) with one LORO model per fold (seed 0), so the LORO side's seed spread was unknown. Is the effect partly an unlucky LORO seed?
- Seed-1 LORO fusion models were trained in two runs, for the 5 folds that hold Q's 10 unseen AOIs:
  - first run (17:07–20:39): east_coast (4 unseen AOIs), deccan_south (2) and gulf (2);
  - second run (20:51–23:12), decided after seeing the first run's result: northwest (`jaisalmer_desert_town`) and western_ghats (`madikeri_forest_town`). tn_coast holds no unseen AOI and has no seed-1 model.
  - Same recipe as Stage D's `D_loro_fus_<region>`: the logged configs match except `seed` (split v2, P2, 1,500 iterations, the same selection AOIs). About 67 min of training plus 2–4 min of scoring per fold.
  - Each model was scored on its held-out region with the LORO masks, as in Stage D.
- `evaluation/loro_seed_check.py` (5 tests) compares the models on identical pixels, with Holm over the 8 claims of each run. Not pre-registered; the test split is not read.
- Files: `logs/postP5/loro_seed_check.{json,md}` (first run, 3 folds), `logs/postP5/loro_seed_check_5folds.{json,md}` (5 folds), `logs/postP5/loro_fus_s1_<region>.json`, `logs/postP5/train/`, `logs/postP5/loro_s1_runs.log`. Weights: `fusion/weights/postP5/` (not in git).
- Expected, written before the first run finished: full − LORO s1 stays positive and of similar size to full − LORO s0.

| claim (PSNR, dB; AOI 95 % CI) | full s0 | full s1 | full s2 |
|---|---|---|---|
| **all 10 unseen AOIs (38 scenes, 5 folds):** full − LORO s0 (identical to Q) | +0.34 [+0.13, +0.63], real | +0.33 [+0.17, +0.55], real | +0.27 [+0.09, +0.49], real |
| **all 10 unseen AOIs:** full − LORO s1 | +0.30 [+0.08, +0.54], real | +0.30 [+0.13, +0.51], real | +0.23 [+0.03, +0.50], real |
| first run, 8 unseen AOIs of 3 folds (30 scenes): full − LORO s0 | +0.36 [+0.12, +0.72], real | +0.35 [+0.16, +0.61], real | +0.27 [+0.08, +0.53], real |
| first run, 8 unseen AOIs: full − LORO s1 | +0.23 [+0.03, +0.42], suggestive | +0.22 [+0.10, +0.33], real | +0.13 [−0.004, +0.28], suggestive |

| claim (PSNR, dB; AOI 95 % CI) | result |
|---|---|
| LORO s1 − LORO s0, all 10 unseen AOIs (38 scenes) | +0.04 [−0.18, +0.27], noise; 5 of 10 AOIs higher |
| LORO s1 − LORO s0, all 28 held-out AOIs of the 5 regions (103 scenes) | −0.03 [−0.22, +0.13], noise; 14 of 28 higher |
| first run: LORO s1 − LORO s0, 8 unseen AOIs (30 scenes) | +0.13 [−0.05, +0.37], suggestive; 5 of 8 higher |
| first run: LORO s1 − LORO s0, 17 held-out AOIs of 3 regions (60 scenes) | +0.01 [−0.13, +0.16], noise |

- **On all 10 unseen AOIs the expectation holds, in sign and roughly in size.**
  - Against the second LORO seed the full model wins for all three of its seeds, on 9 of 10 AOIs each, and all three are real.
  - The margin is +0.23 to +0.30 dB (mean 0.28) against LORO s1 and +0.27 to +0.34 (mean 0.31) against LORO s0, about 12 % smaller.
  - Over the six seed pairs it is +0.23 to +0.34 dB, mean +0.30 (arithmetic on the point estimates, not tested).
  - So Q's "about 0.3 dB" stands. (Revised to about 0.2 dB on 2026-12-09, when a third LORO seed was added; see "Three LORO seeds" below.)
- **The first run gave a smaller margin, and this section said so at 20:45.** On its 8 AOIs the margin against LORO s1 was +0.13 to +0.23 (real for 1 of 3 full seeds), and Q's size was revised to 0.2–0.3 dB here, in the paper drafts, the model card and the Stage D notes. That revision is withdrawn (23:19).
  - The two added AOIs explain the difference. At `jaisalmer_desert_town` the second LORO seed is much worse than the first (gain over the Gaussian fill −0.59 against +0.03), so the effect there is +1.08 to +1.20 dB against s1 and +0.46 to +0.58 against s0. At `madikeri_forest_town` the two seeds agree (+0.39 both).
  - So the first run's shrinkage came from which AOIs had a second seed, not from a smaller effect. Over the 10 AOIs the two LORO seeds are equal on average.
- **Disclosure.** The second run was decided after seeing the first run's smaller margin. It completes the set Q is about (all 10 unseen AOIs) rather than choosing AOIs, and both runs are reported, but a first run that had matched the expectation might not have been extended.
- **LORO s1 is neither better nor worse overall.** It differs from s0 by +0.04 dB on the 10 unseen AOIs and −0.03 dB on all 28 held-out AOIs (both noise; about half the AOIs each way).
- **The per-AOI seed spread is large for the LORO models.**
  - The LORO gain moves between the two seeds by 1.72 dB at `thar_dunes` (−2.26 and −3.98), 0.84 at `ludhiana_city`, 0.83 at Nagarjuna Sagar (+0.59 and +1.42), 0.62 at `jaisalmer_desert_town` and 0.50 at `anantapur_city` (+0.91 and +0.41).
  - The full model's gain at one AOI varies by at most 0.41 dB across its 3 seeds (`punjab_rural`; Nagarjuna Sagar 0.40).
  - So a per-AOI effect read from one LORO seed is unreliable. That includes Q's per-AOI table and Q.1.
- **Nagarjuna Sagar's large effect was mostly the seed-0 LORO model.** Against LORO s1 it is +0.64 / +0.34 / +0.24 (Q: +1.47 / +1.17 / +1.07). Averaged over both LORO seeds it is +0.82, level with `jaisalmer_desert_town` (+0.81).
- **Q.1 weakens (exploratory, added after seeing the first run's per-AOI table).** With the LORO side averaged over seeds 0 and 1 for all 10 AOIs: class mix +0.35 (p 0.32), band medians +0.52 (p 0.12), down from +0.55 and +0.64. These equal the first run's values (8 AOIs with two seeds) because no AOI changes rank. See Q.1.
- **What this changed (2026-12-05).**
  - Q stood in direction and size: on identical pixels, a model trained without the AOI's region gains about 0.3 dB less (+0.23 to +0.34 over two LORO seeds and three full seeds), and the masks do not matter. **The size is revised to about 0.2 dB below.**
  - Per-AOI readings, including Nagarjuna Sagar's and Q.1's, need more than one LORO seed.
  - Not covered then: seed 1 for tn_coast and a third LORO seed for any fold. Both were run later (below).

#### Three LORO seeds (2026-12-09)

- Seed-2 LORO models for all 6 folds and seed 1 for tn_coast were trained from 2026-12-07 21:42 to 2026-12-09 04:56. Same recipe: the logged configs are identical except `seed`. They ran 6 threads each, 2 at a time.
- Expectations were written at 21:42, before any of these runs finished (experiments.md, "the remaining LORO fusion seeds").
- `evaluation/loro_seed_check.py --three-seeds` (8 tests in the file) uses LORO seeds 0–2 for all 6 regions, identical pixels, and Holm over 10 claims. Not pre-registered; the test split is not read. Files: `logs/postP5/loro_seed_check_3seeds.{json,md}`. Figures: `figures/loro_seed_check_3seeds.png` (the claims) and `figures/loro_seed_check_3seeds_by_aoi.png` (per-AOI gain of each LORO seed and the full model).

| claim (PSNR, dB, 10 unseen AOIs, 38 scenes; AOI 95 % CI) | full s0 | full s1 | full s2 |
|---|---|---|---|
| **full − LORO mean of seeds 0–2** (per scene, the mean PSNR of the 3 LORO models) | +0.25 [+0.10, +0.41], real | +0.25 [+0.14, +0.35], real | +0.18 [+0.06, +0.32], real |
| full − LORO s2 | +0.11 [+0.03, +0.18], suggestive | +0.11 [+0.01, +0.20], suggestive | +0.04 [−0.06, +0.13], noise |

| claim (PSNR, dB; AOI 95 % CI) | result |
|---|---|
| LORO s2 − LORO s0, 10 unseen AOIs | +0.23 [+0.03, +0.52], suggestive; 6 of 10 AOIs higher |
| LORO s2 − LORO s1, 10 unseen AOIs | +0.19 [+0.003, +0.43], suggestive; 6 of 10 higher |
| LORO s2 − LORO s0 and − LORO s1, all 31 held-out AOIs of the 6 regions (115 scenes) | +0.10 [−0.01, +0.24] and +0.13 [−0.005, +0.30], both suggestive |

- **Q's direction holds; its size is about 0.2 dB, not 0.3.**
  - Against the mean of three LORO seeds, the full model wins for all three of its seeds (all real), on 9 / 10 / 9 of the 10 unseen AOIs.
  - The margin is +0.18 to +0.25 dB, mean +0.23. Expected was about 0.3 (0.2 to 0.4); one of the three falls below that range.
- **Against the third LORO seed alone the effect is small: +0.04 to +0.11 dB** (two suggestive, one noise). Expected was +0.15 to +0.40.
  - Over the nine seed pairs it runs from +0.04 to +0.34 dB, mean +0.23 (arithmetic, not tested).
  - Seeds 0 and 1, which gave "about 0.3 dB", are the two weaker LORO seeds on these AOIs.
- **LORO seed 2 beats seeds 0 and 1 by about 0.2 dB on the unseen AOIs (suggestive). The expectation was noise.**
  - Its config matches theirs except `seed`, and on the selection slice it was not consistently better: highest in 2 of 6 regions, by 0.003 and 0.03 dB, and up to 0.19 dB below the best elsewhere (experiments.md).
  - So this reads as seed-to-seed variation that two seeds understated. "The two LORO seeds agree on average" (above) holds for seeds 0 and 1, not for the LORO model in general.
  - From the spread of the three seeds, a 3-seed mean is still uncertain by roughly 0.07 dB (its standard error; rough).
- **Per AOI, LORO's seed spread is larger than the full model's at some AOIs, not all.** With 3 seeds on both sides:
  - As expected, it is much larger at Nagarjuna Sagar (1.36 against 0.40 dB), `jaisalmer_desert_town` (1.00 against 0.11) and `thar_dunes` (1.72 against 0.05).
  - Over the 10 unseen AOIs it is larger at only 4 (median 0.19 against 0.15 dB), and at 18 of the 31 held-out AOIs (median 0.21 against 0.13).
- **Per AOI against the LORO seed mean:** `jaisalmer_desert_town` (+0.58) and Nagarjuna Sagar (+0.51) are the largest (mean of the full seeds). `mandya_city` is the one AOI below zero (−0.03).
- **Q.1 barely moves** with the LORO side averaged over 3 seeds: class mix +0.38 (p 0.28), band medians +0.57 (p 0.09).
- **The pooled out-of-region gain (A1's LORO column) per LORO seed.** Added after seeing the result above, with no expectation written; reported as it came out.
  - Seeds 1 and 2 were pooled over all 31 held-out AOIs exactly as Stage D pooled seed 0: `python -I evaluation/loro.py aggregate --name fus_s<N> --in-dir logs/postP5`, then `python -I evaluation/stats.py logs/postP5/loro_fus_s<N>_summary.json --cluster region --per-class` (6 region clusters, the same 15-claim family as Stage D). Files: `logs/postP5/loro_fus_s{1,2}_summary.{json,md}`, `logs/postP5/stats/stats_loro_fus_s{1,2}_region.{json,md}`.

| LORO model, all 31 held-out AOIs (115 scenes), region CI | PSNR gain over the Gaussian fill | composite SSIM gain | downstream mIoU, model fill − Gaussian fill |
|---|---|---|---|
| seed 0 (Stage D, claim A1) | +0.19 [−0.24, +0.42], suggestive | +0.013, real | −0.007, noise |
| seed 1 | +0.17 [−0.39, +0.45], noise | +0.012, suggestive | −0.006, noise |
| seed 2 | +0.29 [−0.05, +0.49], suggestive | +0.013, real | +0.004, noise |

  - **A1's out-of-region reading holds for every LORO seed:** the gain is about +0.2 dB (+0.17 to +0.29, mean +0.22, arithmetic) and is not established for any seed.
  - Per region (PSNR gain, seeds 0 / 1 / 2): northwest −0.79 / −1.14 / −0.51, negative for all three; gulf −0.18 / −0.14 / +0.08, so around zero rather than clearly negative; the other four regions +0.34 to +0.54 for every seed.
- **What this changes.** Q now reads: on identical pixels, a model trained without the AOI's region gains **about 0.2 dB less** (+0.18 to +0.25 against the mean of three LORO seeds, real for all three full seeds), and the masks do not matter. One LORO seed cannot size the effect: per seed it ranges from +0.04 to +0.34 dB.

### Q.3 Post hoc (2026-12-09): does a model that never saw the landscape type do worse than one that never saw the region? (LOLO, train + val only)

- Question: Q.1 leaned towards landscape similarity, not distance. Folds held out by landscape type (an AOI's dominant Dynamic World class) test that directly: a LOLO model trains on the 31 train + val AOIs minus every AOI of one type. Expectations were written before any run (experiments.md, "leave-one-landscape-out").
- 12 models: forest, water, agriculture (training-set sizes 20, 22, 23, inside LORO's 20–24) and urban (13, not size-matched), seeds 0, 1 and 2, the LORO recipe (seed 2 added 2026-12-21; the analysis was fixed before it ran and is unchanged). Each is scored on the region folds that hold its targets, so full, LORO and LOLO models are compared on identical pixels. `evaluation/lolo.py` (13 tests). Files: `logs/postP5/lolo_gap.{json,md}`; figures `figures/lolo_gap.png`, `figures/lolo_gap_by_aoi.png`.
- Targets: the 10 unseen AOIs of Q. Model PSNR is a seed mean on each side (full 3, LORO 3, LOLO 3; 51 eval files). Claims on fewer than 3 AOIs are "insufficient" (agriculture: 1 AOI).

| claim (PSNR, dB; AOI 95 % CI; Holm per family) | diff | verdict |
|---|---|---|
| **LORO − LOLO, 7 size-matched targets (primary)** | +0.17 [−0.03, +0.36] | noise |
| full − LOLO, same 7 | +0.38 [+0.15, +0.65] | real |
| full − LORO, same 7 (as Q) | +0.21 [+0.10, +0.34] | real |
| LORO − LOLO, forest (3 AOIs) | +0.08 [−0.12, +0.31] | noise |
| LORO − LOLO, water (3 AOIs) | +0.39 [+0.08, +0.55] | real, fragile (below) |
| LORO − LOLO, agriculture (1 AOI) | −0.15 | insufficient |
| LORO − LOLO, urban (3 AOIs, 13 training AOIs) | +0.10 [−0.55, +0.43] | noise |

With 2 LOLO seeds (9 Dec) the same rows were +0.14 [−0.03, +0.31] noise, +0.36 real, +0.21 real, +0.08 noise, +0.34 real, −0.16 insufficient, +0.09 noise. The third seed changed no verdict.

- **Removing a landscape type does not clearly cost more than removing a region.** On the 7 size-matched targets both cost against the full model (+0.38 and +0.21 dB, real), and their difference, +0.17 (AOI p, Holm, 0.094; 5 of 7 AOIs positive), is noise. The expectation (+0.1 to +0.8, positive) is not shown; the refuting result (≤ 0) is not seen either. Q.1's lean stays a lean.
- **Water is the exception, and a fragile one.** Never seeing water costs 0.39 dB more than never seeing the region (Nagarjuna Sagar +0.55, `dubai_islands_v2` +0.40, `custom_25p1181_55p1333` +0.08). It is "real" because all 3 AOIs share the sign: with 3 AOIs that alone puts p at its floor. The three LOLO water seeds give +0.61 / +0.34 / +0.31 dB mean gain. Water being the largest of the size-matched types was predicted.
- **Urban (expected larger than the size-matched value): missed.** +0.10, noise: `kolar_town` +0.42 and `mandya_city` +0.43, but `jaisalmer_desert_town` −0.55. The LOLO urban model trained on `thar_dunes` (northwest, bare), Jaisalmer's closer match in Q.1, which the northwest LORO model lacked.
- **LOLO wins at 3 of the 10 targets** (`jaisalmer_desert_town`, `telangana_rural` −0.15, `madikeri_forest_town` −0.12). Only Jaisalmer has a same-region match to point to.
- **Seed spread.** Mean gain on the targets, seeds 0 / 1 / 2: water +0.61 / +0.34 / +0.31, urban +0.38 / +0.08 / +0.21, forest +0.28 / +0.25 / +0.26, agriculture +0.43 / +0.54 / +0.48; pooled over the 7 size-matched targets +0.43 / +0.33 / +0.31. The third seed sits near the second, so seed 0 was the high one; per type the seeds still differ by up to 0.31 dB.
- **What this changes.** Q's reading "the full model covers every region" becomes "the full model covers every region *and* every landscape type". Losing either costs roughly 0.2–0.4 dB on unseen AOIs, and these 7 AOIs cannot tell the two apart, with 3 seeds as with 2. Not pre-registered; the test split is not read.

## R. Post hoc (2026-12-08): real clouds on val, rc1 (val only, 6 AOIs; details in experiments.md, "real clouds on val, rc1")

The first numbers under real clouds. The masks and scenes were exported on 2026-12-07 from the user's Earth Engine project: 6 val AOIs, 24 masks and 24 cloudy/clear pairs, no test AOI. The expectations were written before the run. Stats: `logs/real_clouds/stats/rc1_*.md`, AOI-cluster bootstrap, Holm per file.

| # | claim | diff | AOI 95% CI (s0) | verdict |
|---|---|---|---|---|
| R1 | Stage A winner beats the Gaussian fill, PSNR, **real cloudy scene** scored against the nearest clear date (s0 / s1 / s2) | +0.71 / +0.66 / +0.72 dB | [+0.11, +1.40] | **real** ×3 |
| R2 | Same, **real mask shapes** cut into clear val scenes (draw 1 / draw 2, s0) | +0.76 / +0.81 dB (s1, s2: +0.74 / +0.71 and +0.79 / +0.79) | [+0.22, +1.48] | **real** ×3 per draw |
| R3 | Stage A winner vs P2 CRCDNet, PSNR, real mask shapes (s0 vs s0) | +0.72 dB | [+0.21, +1.33] | **real** |
| R4 | P2 CRCDNet beats the Gaussian fill, PSNR (real scene / real mask shapes) | +0.34 / +0.04 dB | [+0.01, +0.65] / – | suggestive / noise |
| R5 | No fill vs the Stage A fill, land cover mIoU, c01 (real scene / mask shapes draw 1 / draw 2) | +0.057 / +0.049 / +0.002 | [−0.012, +0.092] / [+0.002, +0.059] / [−0.065, +0.038] | suggestive / suggestive / noise |
| R6 | No fill vs the Gaussian fill, mIoU, c01 (same three) | +0.080 / +0.093 / +0.032 | [+0.013, +0.118] / [+0.019, +0.138] / [−0.017, +0.082] | suggestive / suggestive / noise |

Land-cover scores are **agreement with Dynamic World, not ground truth**.

- **What holds.** The fill gain over the Gaussian fill (A1, +0.67 to +0.72 dB on synthetic val) survives real cloud shapes and a real cloudy acquisition at about the same size.
  - Both methods lose about 2.3 dB of absolute PSNR on real scenes: Stage A s0 19.31 dB against 21.62 synthetic. Part of that is the larger masks, which hide 28–52% of each scene, 47% on average, against 25–34% and 30% for the synthetic ones. (Corrected 2026-12-30 16:15 from "against 25% synthetic".)
- **What I got wrong.** I expected the gain on real scenes to shrink to +0.0 to +0.5 dB, with at least one seed's CI including 0. It did not shrink.
- **Land cover.** The advice not to fill before classifying holds in direction, and it may be larger under real mask shapes than on synthetic val (+0.020, noise). It is only suggestive, and the second mask draw shrinks it to noise. I expected ±0.05; two of six contrasts fall outside.
- **Where it fails.** The four worst scenes are the four `dubai_islands_v2` pairs (6.5–11.5 dB). Averaged over seeds, the model loses to the Gaussian fill on three of them: the two with under 35% cover and the two with a 10-day gap, which share one scene. In transplant mode it also loses on three scenes, all Dubai. (Corrected 2026-12-08 17:11 from "the model loses on all four".)
- **Not covered.**
  - Composite SSIM: `real_cloud_eval.py` does not compute it.
  - Train AOIs and the test split were not run.
  - The val AOIs were used for model selection, so this checks that the gain survives real clouds. It is not an unbiased estimate.

## S. Post hoc (2026-12-20/28): program M, a search for a better fill (val and LORO only; details in experiments.md section M)

After the one test run, three recipe changes were tried on the Stage A winner (D5 W64 early fusion, refine head, L1 + SSIM, 1500 iterations): **3000 iterations** (`m1_long3k`), **radar dropout 0.2 at 1500 iterations** (`m2_sardrop`, the current-date SAR zeroed for 20% of training patches) and **both** (`m3_long3k_sardrop`). Each was trained for seeds 0 and 1 and compared with the Stage A model of the same seed on identical val pixels. The candidates, expectations and a decision rule were written on 2026-12-20 21:52, before any run. Under that rule `m3_long3k_sardrop` became **v2** (2026-12-21 16:08). No candidate was scored on test, and the Stage A winner remains the model of every claim in sections A–R. Rows S1–S8 are candidate − the same-seed Stage A model unless stated. Stats: `logs/postP5/stats/` (val `stats_<cand>_s<N>_vs_base`, Holm over 3 metrics; real clouds `rcm_pairs_*`, Holm over 2; radar missing `stress_vs_*`, Holm over 6). Written 2026-12-21 18:02.

| # | claim | diff (s0 / s1) | AOI 95% CI (s0 / s1) | verdict (s0 / s1) |
|---|---|---|---|---|
| S1 | **v2** vs Stage A, val PSNR, synthetic 25% cloud | +0.174 / +0.032 dB | [+0.058, +0.308] / [−0.047, +0.112] | **real** / noise |
| S2 | v2 vs Stage A, val composite SSIM | +0.004 / +0.005 | [+0.001, +0.006] / [+0.002, +0.008] | negligible / negligible |
| S3 | v2 vs Stage A, PSNR, the 24 real cloudy val pairs, scored against the nearest clear date | −0.039 / +0.030 dB | [−0.251, +0.240] / [+0.011, +0.051] | noise / negligible |
| S4 | v2 vs the Gaussian fill, val PSNR, **current-date radar missing** | +0.286 / +0.249 dB | [+0.125, +0.455] / [+0.009, +0.489] | **real** / suggestive |
| S5 | v2 vs Stage A, val PSNR, current-date radar missing | +0.437 / +0.196 dB | [+0.176, +0.809] / [−0.070, +0.524] | **real** / suggestive |
| S6 | 3000 iterations alone (`m1_long3k`) vs Stage A, val PSNR | +0.132 / +0.052 dB | [+0.045, +0.233] / [−0.177, +0.391] | **real** / noise |
| S7 | radar dropout alone at 1500 iterations (`m2_sardrop`) vs Stage A, val PSNR | −0.253 / −0.168 dB | [−0.573, −0.047] / [−0.344, −0.054] | **real** ×2 (worse) |
| S8 | v2 recipe vs the Stage A recipe (its 3 LORO seeds, scene mean), pooled LORO PSNR gain over the Gaussian fill, region bootstrap (115 scenes, 6 regions) | +0.126 / −0.027 dB (mean +0.049: **kept**) | [−0.079, +0.387] / [−0.105, +0.086] | suggestive / noise |
| S9 | v2 vs Stage A, **land cover** on each fill (classifier c01 s0, mIoU on the hidden pixels, val 25%; added 2026-12-21 18:06) | +0.017 / −0.006 | [−0.004, +0.026] / [−0.012, +0.010] | suggestive / noise |

- **What holds.** v2's one clear gain is without the current radar (S4, S5), established for seed 0 and of the same sign on seeds 1 and 2 (seed 2 below). There the Stage A model is no better than the Gaussian fill on any seed (−0.15 / +0.05 / +0.05 dB, noise; note under D2), while v2 stays above it. With the radar present the gain over Stage A is small and depends on the seed (S1). On real clouds it is zero within ±0.05 dB (S3), and both models keep their gain over the Gaussian fill there (v2 +0.67 / +0.69 dB, real; Stage A R1).
- **The two ingredients.** Longer training helps on seed 0 only (S6). Dropout alone costs accuracy (S7); with twice the iterations it costs nothing measurable (S1). The rule picked v2 over `m1_long3k` by 0.011 dB of mean val PSNR, far inside the noise; its tie-break is the mean, so the choice stands, and the radar-missing gain (S4, S5; `m1_long3k` +0.05 over the Gaussian fill, noise) is the practical difference between them.
- **What I got wrong.** I expected dropout alone to cost −0.15 to +0.05 dB on val; it cost −0.25 and −0.17 (S7). I expected it to lift the radar-missing fill at least +0.2 dB above the Gaussian fill; `m2_sardrop` s0 reached +0.14. The combination did better than the sum I expected (its val gain is not reduced by the dropout).
- **What decides whether v2 is used.** The LORO keep rule (fixed 2026-12-20; seed mean fixed 2026-12-21 17:31, before any LORO v2 result): v2 becomes the web app's default fill only if the mean over its two LORO seeds of S8 is ≥ −0.10 dB. I expected S8 between −0.15 and +0.15 dB and put about 2 in 3 on "kept". **Applied 2026-12-28 08:47: seed mean +0.049 dB, so v2 is kept and is the web app's default fill** (Explorer and real-clouds comparisons; post hoc, never scored on test; every test score stays the Stage A winner's).
- **Seed 0 out of region (interim, 2026-12-27).** +0.126 dB (S8), inside the expected range. It is ahead in 3 of 6 held-out regions, and most of the pooled gain is northwest. There the Stage A recipe is 0.82 dB below the Gaussian fill and v2 roughly matches it. Without northwest the difference is about +0.02 dB (experiments.md, section M). So far: v2 does not lose out of region; it is not shown to be better there. Seed 1 decides with it.
- **Seed 1 out of region, and the decision (2026-12-28).** −0.027 dB [−0.105, +0.086], noise (S8), inside the expected range (−0.15 to +0.20, written before the result). It is ahead in 2 of 6 regions. **Seed 0's northwest result did not repeat:** v2 seed 1 there is 0.76 dB below the Gaussian fill, like the Stage A recipe, so the reading "v2 avoids the Stage A recipe's bad region" is withdrawn. Seed mean +0.049 dB ≥ −0.10: kept. The claim is only that v2 does no worse out of region than the Stage A recipe, within 0.10 dB; it is not shown better (both intervals include 0, and regions change sign between seeds).
- **Seed 2 out of region (descriptive, after the decision; 2026-12-29).** +0.066 dB [−0.086, +0.293], noise, inside the expected range (−0.10 to +0.20, most likely about +0.05, written before the run). Three seeds of v2 against three of the Stage A recipe: **+0.055 dB [−0.054, +0.230], noise**; v2 vs the Gaussian fill +0.272 [−0.021, +0.437], suggestive (Stage A recipe +0.217 [−0.227, +0.442]). So the reading of S8 stands: no worse, not shown better.
  - v2 leads in 2 of 6 regions on the seed mean, and most of the lead is one site: `thar_dunes` (4 of 115 scenes), where v2 is 1.05 dB better and ahead on all 3 seeds. Without it the difference is +0.019 dB. This was looked up after the result, so it is a hypothesis (radar dropout may help on dunes), not a claim.
  - Both recipes are far below the Gaussian fill on those dunes when the region is held out (v2 −1.82 dB, Stage A −2.87 dB): neither should be used there untrained.
  - Changes no decision; the rule reads seeds 0 and 1.
- **Land cover.** v2's fill changes land-cover agreement by +0.017 (s0, suggestive) and −0.006 (s1, noise) mIoU against the Stage A fill (S9; `stats.py --vs --downstream`, added for this). The signs differ between seeds, as for S1, so v2 does not measurably change land cover. I expected −0.010 to +0.010 for both seeds; seed 0 is above that range. Agreement with Dynamic World, not ground truth.
- **Seed 2 (descriptive, after the decision; 2026-12-28).** v2 s2 − Stage A s2: val +0.156 dB [−0.046, +0.431] suggestive; real clouds +0.099 [−0.081, +0.314] noise; current radar missing +0.112 [−0.082, +0.338] noise, and v2 s2 − Gaussian there +0.159 [−0.112, +0.430] suggestive; land cover −0.005 mIoU [−0.008, +0.004] noise.
  - Means over the 3 seeds: val +0.12; real clouds +0.03; radar missing +0.25 over Stage A and +0.23 over the Gaussian fill; land cover +0.002 mIoU.
  - The radar-missing lead over the Stage A model shrinks seed by seed (+0.44 real, +0.20 suggestive, +0.11 noise); I had expected +0.15 to +0.50 for seed 2. What holds on all 3 seeds: with the current radar missing, v2 stays above the Gaussian fill (+0.16 to +0.29 dB) and the Stage A model does not (−0.15 to +0.05).
  - Changes no decision.
- **Not covered.** The test split (spent), change detection with v2, land cover under real clouds and with the radar missing, and train AOIs.

## U. Post hoc (2026-12-29): a gap filled from other dates (val only; details in experiments.md section T)

The study's fill sees one date: the cloudy image, its radar and the visible ground around the gap. The **multi-date fill** (`fusion/multidate.py`) also sees the place on other dates. It has no trained weights: inside each scene a ridge regression learns, on the visible ground, how today's image follows from the other dates and today's radar, and is then applied under the cloud. It uses more information than the study's fill, so these rows do not say that the study's network is a poor use of *its* inputs. (Letter U, not T: T1 to T11 are the predictions of Phase 5.)

**These rows are of the first version, the straight line.** Since 2026-12-30 the web app fills with a relation that may bend; section Z has the same rows for that one.

Verdicts by the same rule as above, computed by `evaluation/multidate_claims.py` from the saved rows (`logs/multidate/claims_straight_val.{json,md}`; AOI-cluster bootstrap, Holm within each of four families: drawn clouds 7 claims, real clouds 2, images of the same days 4, land cover 9). 24 scenes at 6 sites, 18 where only earlier dates count. The families were put together after the results were known.

| # | claim | diff | AOI 95% CI | verdict |
|---|---|---|---|---|
| U1 | multi-date fill vs the Gaussian fill, PSNR, drawn 25% cloud | +6.60 dB | [+4.51, +8.66] | **real** |
| U2 | multi-date fill vs the study's fill (mean of its 3 seeds), same scenes and clouds | +5.92 dB | [+3.81, +7.79] | **real** |
| U3 | U1 with earlier dates only, as on the day itself (18 scenes) | +5.95 dB | [+3.85, +8.01] | **real** |
| U4 | U1 when the other dates are cloudy too (25% / 60% of each hidden) | +5.55 / +3.27 dB | [+3.88, +6.97] / [+2.04, +4.81] | **real** / **real** |
| U5 | the radar's share: multi-date fill with vs without radar | +0.16 dB | [+0.06, +0.26] | **real**, small |
| U6 | a trained network on top of the fill vs the fill (one training run) | +0.11 dB | [+0.04, +0.18] | **real**, barely above the 0.10 dB that count; not adopted |
| U7 | the 24 **real cloudy scenes**, against the nearest clear image: vs the Gaussian fill / vs the study's fill | +4.81 / +4.11 dB | [+2.46, +7.95] / [+1.73, +7.58] | **real** / **real** |
| U8 | with vs without an image 2 to 10 days away, itself partly cloudy (25% / 60% cloud, whole gap) | +1.11 / +1.07 dB | [+0.63, +1.67] / [+0.72, +1.44] | **real** / **real** |
| U9 | U8 on the hidden ground that this image shows | +3.04 dB | [+2.23, +3.94] | **real** |
| U10 | that image pasted in as it is vs the fill without it, same ground | −4.39 dB | [−6.69, −1.87] | **real** (worse) |
| U11 | all images of the same days at once vs the clearest one only (4 images at 2 places, 3 clouds each; 25% / 60%) | +0.84 / +1.04 dB | – | no test: 2 places |
| U12 | land cover, mIoU: after the multi-date fill vs gap left open, 25% (class-balanced / the study's classifier) | +0.244 / +0.191 | [+0.095, +0.299] / [+0.095, +0.243] | **real** / **real** |
| U13 | U12 under real clouds (class-balanced / the study's classifier) | +0.277 / +0.161 | [−0.004, +0.340] / [+0.011, +0.215] | suggestive / suggestive |
| U14 | the updated map (old maps, corrected by today's readings) vs our map after the fill (25% / real clouds) | +0.110 / +0.193 | [+0.062, +0.198] / [+0.127, +0.263] | **real** / **real** |
| U15 | the updated map vs the old maps alone (25% / real clouds) | +0.008 / −0.010 | [+0.004, +0.043] / [−0.025, +0.017] | negligible / noise |
| U16 | U15 with earlier dates only, 25% (18 scenes) | +0.070 | [+0.007, +0.133] | **real** |

Land-cover scores are **agreement with Dynamic World, not ground truth**. For the updated map input and reference are the same product at different dates, so its lead over our own maps (U14) says less about the ground than it seems.

- **What holds.** Other dates of the same place are worth far more under a cloud than any network of this study: about 6 dB with drawn clouds and 4 dB with real ones, and ahead at every one of the 6 sites. The advice of the study, "do not fill before classifying" (section B, R5), holds for fills from a single date only (U12).
- **What holds only in part.** Under real clouds the land-cover map after the fill leads on 4 of 6 sites (U13). At Mandya and Telangana, towns among fields, leaving the gap open does as well (class-balanced classifier −0.07 and −0.01 mIoU); Dubai carries much of the mean (without it +0.10 [−0.02, +0.19]). The updated map leads our map after the fill at all 6 sites, also there (U14).
- **What it costs.** It needs clear, or mostly clear, images of the place from other times. With other dates that are 60% cloudy half of the gain is gone (U4).
- **The fill can say how good it is.** Its own misfit on the visible ground tells the PSNR under a drawn 25% cloud to 1.04 dB on average [0.69, 1.46], within 2.5 dB in 23 of 24 scenes. Under real clouds this cannot be checked: the nearest clear image is another day's, and the estimate lies 3.3 dB above what is measured against it.
- **What it does not do.** It shows the ground as the other dates know it. New built-up ground under a cloud is mostly lost: 24% is found, against 62% on the true image (class-balanced classifier). The updated map finds 23% of the changed ground, and 9% with earlier dates only.
- **What I got wrong.** Other dates that are cloudy too cost more than I expected. A network was to add +0.3 to +1.0 dB and added 0.11. I expected images up to six months away to help by 0.5 dB or more; from 75 days on they add 0.1 to 0.2 dB, and between 11 and 74 days there are only 3 pairs to go by. And I first decided that only the clearest image of the same days should count, from one image at one site; three of four images say the opposite (U11).
- **One season.** 20 of the 24 validation images are of a 1 February. On 16 of the 24 validation scenes all other dates are of the same time of year (within 30 days), on 4 none is. Those four gain as much (+6.8 dB), but they are two sites. Section Y measures the fill with one date from another part of the year at 97 places drawn by lot: +3.97 dB.
- **Not covered.** The test split (spent), a monsoon series in which every date is cloudy, and U11 beyond two places. The haze step was chosen on simulated haze and two real scenes, the class-balanced classifier on val.

## V. Post hoc (2026-12-29): where a place changed, and how likely that is (val only; details in experiments.md section V)

The web app's Provenance page ran on hand-set rules from August that nobody had checked. The **change reading** (`provenance/change_story.py`) replaces them there. It weighs, for every pixel, "one class on all dates" against "another class from some date on", using the classifier's probabilities on every date, averages that over 20 m, adds how far the optical and the radar image moved, and turns it into a likelihood with four numbers fitted on the 25 training sites. Compared with Dynamic World: did its class change too between the site's first and last date, on pixels where it is sure of both?

Verdicts by the same rule as above, one family of seven (Holm), fixed before the validation run (`evaluation/change_story_eval.py claims`, `logs/change_story/claims_val.{json,md}`). Classifier c06, mean of its three runs; 6 sites, 5 of them with change.

| # | claim | diff | AOI 95% CI | verdict |
|---|---|---|---|---|
| V1 | change reading vs the hand-set rules, average precision (0.399 vs 0.168) | +0.230 | [+0.099, +0.414] | **real** |
| V2 | pixels shown at 30% likelihood vs pixels the rules flag, F1 (0.310 vs 0.194) | +0.116 | [−0.026, +0.295] | noise |
| V3 | hotspots that hold up, the same two (mean over sites) | +0.406 | [+0.234, +0.526] | **real** |
| V4 | change reading vs comparing two trained maps, average precision (0.399 vs 0.363) | +0.036 | [−0.013, +0.087] | noise |
| V5 | all dates vs the first and the last only, average precision | −0.024 | [−0.069, +0.018] | noise |
| V6 | evidence averaged over 20 m vs single pixels, average precision | +0.057 | [+0.020, +0.110] | **real** |
| V7 | with vs without the change in the two images, average precision | +0.004 | [−0.043, +0.037] | noise |

| shown | share of the site | right: of it changed too | found: of all changed, shown | hotspots a site | hotspots that hold up | same first date |
|---|---|---|---|---|---|---|
| by the hand-set rules | 14.9% | 15% | 42% | 211 | 13% | 68% |
| 15% likely or more | 6.4% | 45% | 37% | 69 | 39% | 82% |
| 30% likely or more (the page's default) | 3.0% | 60% | 27% | 39 | 61% | 88% |
| 50% likely or more | 1.7% | 71% | 19% | 22 | 78% | 92% |

- **What holds.** What the page shows now is right about four times as often as what the rules flagged, and so are its hotspots. The likelihood can be read as one, or a little better: where it says 30 to 40%, 44% had changed; where it says over 80%, 91%.
- **What it costs.** It shows about a quarter of what changed. The rules found 42%, by flagging a seventh of every site. By F1, which weighs both, the lead is noise (V2). It answers "where should I look?", not "how much changed?".
- **What does not hold.** Reading all dates does not find change better than reading the first and the last (V5); it is there for the date, which agrees with Dynamic World's for 88% of the pixels shown. Against simply comparing two trained maps the gain in ranking is noise (V4).
- **As the page reads today (since 2026-12-30, section X).** Two recipes of the classifier read every date: the three runs of c06 count one half, one run of a second recipe the other. At the 30% bar the page shows 2.3% of a site; 74% of that changed too, it finds 27% of what changed, and 78% of its 28 hotspots a site hold up. Verdicts again: V1 +0.268 [+0.121, +0.472] and V3 +0.615 [+0.528, +0.665] are real; V6, real with c06 alone, is +0.046 [−0.003, +0.103] and counts as noise, like the rest. Where it says 30 to 40%, 52% had changed: it says too little rather than too much.
- **With the three runs of c06 alone** (section W, experiments.md V.3) it was 64% right, 26% found and 69% of 33 hotspots; V1 +0.240, V3 +0.543 and V6 +0.050 were real.
- **With the first and the last date only** it shows 1.5% of a site at the 30% bar, 85% of it right, and finds 24% (c06 alone: 1.6%, 81% and 23%).
- **Not covered.** The test split (spent). Any other choice of dates than all of a site's, or its first and last. Pixels where Dynamic World is unsure on one of the dates (0% to 59% of a site). The classifier was picked on these six sites, though not trained on them, and Dynamic World's own labels flicker: at two sites it changes 13% and 20% of the pixels, mostly between Agriculture and Forest.

## W. Post hoc (2026-12-29): looking at a scene more than once (val only; details in experiments.md section W)

The classifier c06 was trained three times. Do its three runs together agree better with Dynamic World than one alone, and does it help to show them the scene mirrored as well, or to ask what they saw on the other dates? One family of seven, fixed before the one validation run (`evaluation/looks_eval.py claims`, `logs/looks/claims_val.{json,md}`).

| # | claim | diff | AOI 95% CI | verdict |
|---|---|---|---|---|
| W1 | three runs vs one, clear images, mIoU (0.759 vs 0.754) | +0.006 | [+0.003, +0.032] | negligible |
| W2 | three runs vs one, 25% hidden and filled (0.720 vs 0.716) | +0.004 | [+0.002, +0.030] | negligible |
| W3 | three runs vs one, 60% hidden and filled (0.763 vs 0.756) | +0.007 | [+0.005, +0.026] | negligible |
| W4 | with the mirror image vs without, clear images | +0.000 | [−0.000, +0.002] | noise |
| W5 | with the other dates' readings vs without, 25% | +0.003 | [−0.000, +0.013] | noise |
| W6 | with the other dates' readings vs without, 60% | +0.003 | [−0.001, +0.014] | noise |
| W7 | three runs vs one, the change reading's average precision (0.409 vs 0.399) | +0.010 | [+0.001, +0.018] | suggestive |

- **What it means.** Three runs are ahead on every site, by less than the 0.01 the study calls a difference that matters. The land-cover maps of the web app therefore keep one run, which is three times as fast.
- **Where it is used.** The change reading does average the three runs (rule fixed before the run: at least 3 points more right, at most 2 points less found, average precision not lower). At the 30% bar what it shows is right 64% of the time instead of 60%, and 69% of its hotspots hold up instead of 61%; it finds 26% of what changed instead of 27%.
- **Not covered.** The test split. More than three runs. Runs of different recipes together are in section X.

## X. Post hoc (2026-12-29 and 30): what else was tried, and what can be believed (details in experiments.md sections X to Z, AA and AB)

The table is a record, not a family of verdicts. Where it says "new regions", the 25 training sites were each read by networks that never saw their region, one training run of each kind. The validation sites were read once for each row that names them. AP is the average precision of the change reading.

| tried | set against | result | consequence |
|---|---|---|---|
| the web app's classifier recipe (c06), new regions | the study's leave-one-region-out classifiers | clear images 0.765 against 0.736 mIoU, ahead at 20 of 25 sites; AP 0.369 against 0.320 | c06, picked on val, holds up on 25 other sites |
| learning Dynamic World's probabilities instead of its class, averaged weights, varied light (*x1*), new regions | c06's recipe | 0.753 against 0.765 mIoU; farmland 0.334 against 0.443 IoU | dropped |
| the same with the class as before (*h1*), or with the probabilities sharpened (*s1*), new regions | c06's recipe | 0.753 and 0.754 against 0.765 mIoU | both dropped for land cover |
| c06's recipe and *s1* read together, new regions | c06's recipe alone | mIoU 0.767 against 0.765; AP 0.390 against 0.369, ahead at 16 of 21 sites | nothing for land cover, on to val for change |
| the same pair, val | three runs of c06 | at 30%: right 74% against 64%, found 27% against 26%; AP 0.437 against 0.409 (+0.028 [+0.012, +0.041]) | **met the terms set beforehand; Provenance reads with the pair** |
| training on two dates at once (*p1*), 15 sites in new regions | c06's recipe | AP 0.354 against 0.423, mIoU 0.593 against 0.671 | dropped, two of six trainings ended early |
| normalisation taken from the scene on show, new regions | the study's classifiers | −0.04 to −0.50 mIoU | dropped |
| all dates of a site brought to the same light, new regions | the same | +0.007 mIoU, −0.013 AP | dropped |
| a map of the fill's likely error, 13 training sites | the best possible one | the tenth it trusts least holds 23% of the squared error (at best 55%) | not built |
| a map of where the land cover is likely wrong ("doubt"), val | holds if in every tenth what it says is within 10 points of what is so | under drawn clouds it holds for the multi-date fill, the updated map and, just, no fill; under real clouds for the updated map only; it fails after the Gaussian fill | shown where it holds, nowhere else |
| swaps between farmland and forest left out, new regions | counted | right 61% against 45%, found 25% against 29% | a kind of its own with a checkbox; outside the study the page starts without them |
| the same, val | counted | right 74% both ways, found 26% against 27% | the study's sites start with them |
| two dates in different seasons | two dates in the same season | Dynamic World's class differs on 12.2% of the ground against 7.7%, more at 5 of 6 sites | *Any area* keeps to one day of the year, and the pages say when seasons differ |

- **What the pair is worth.** Average precision is the steady sign: ahead at four of five validation sites. The ten points of "right" flatter it: most of them come from Nagarjuna Sagar, where few of the pixels shown can be judged; without that site it is three. In regions neither network has seen it is a draw. *s1* also saw four more sites in training than c06's runs did, so recipe and sites cannot be told apart.
- **Which change to believe in a new region.** At 30% or more, 63% of what is called new built-up land had changed for Dynamic World too, and 28% of what is called a swap between farmland and forest. The other kinds are too rare at most sites to give a share that means much.
- **What was expected and did not come.** The new recipe was to gain 0.005 to 0.02 mIoU, and pairs of dates 0.02 to 0.05 AP; both lost. The pair was thought not to be enough, and was.
- **Not covered.** The test split. A second seed of any new recipe. Places outside India and the United Arab Emirates.

## Y. Post hoc (2026-12-30): 100 places drawn by lot (details in experiments.md section AC)

The sites of the study were picked by hand, with many towns and little bare ground or open water, and 90 of the 116 images of its training and validation sites are of a 1 February. So 100 squares of 4.4 km were drawn by lot in South Asia and Arabia, 16 to 24 for each of the five land covers, each with two clear dates from different parts of the year (`evaluation/more_sites.json`; draw fixed before any image was seen). No network had seen them when this was measured. Drawn cloud of 25%, hidden pixels only. The multi-date fill is the straight line of section U. One family of four, Holm; `python -I evaluation/more_eval.py claims`, `logs/more/claims_fills.{json,md}`.

| # | claim | diff | 95% CI over places | verdict |
|---|---|---|---|---|
| Y1 | the study's network (mean of its 3 seeds) vs the Gaussian fill, PSNR, 200 scenes at 100 places | +0.53 dB | [+0.41, +0.66] | **real** |
| Y2 | the web app's network *v2* (mean of its 3 seeds) vs the Gaussian fill, same scenes | +0.61 dB | [+0.48, +0.75] | **real** |
| Y3 | the multi-date fill with one other date vs the Gaussian fill, 194 scenes at 97 places | +3.97 dB | [+3.45, +4.52] | **real** |
| Y4 | the multi-date fill with one other date vs the study's network, same scenes | +3.45 dB | [+2.95, +3.99] | **real** |

- **What holds.** Both fills keep their lead at places nobody chose, for every kind of land cover: the study's network by +0.28 dB (bare ground) to +1.22 dB (water), the multi-date fill by +2.81 dB (farmland) to +6.14 dB (water). The network's lead does not shrink with the distance to its training sites (+0.55 dB within 200 km, +0.54 dB beyond 400 km).
- **What it does not say.** It does not overturn the leave-one-region-out result of section A (+0.17 to +0.29 dB, not established): there a whole region is missing from training, here all six regions are in it. Nor does it reach beyond South Asia and Arabia.
- **How far U1 reaches.** The multi-date fill gained +6.60 dB on validation. There it has up to three other dates, and on 16 of the 24 scenes all of them are of the same time of year. From the nearest one alone it was +5.18 dB, and here, with one date from another part of the year, it is +3.97 dB (+4.50 dB with the curved fit of section Z). For a place of one's own the last number is the one to expect.
- **Its own estimate** of the PSNR lay within 2.5 dB of the measured value on 85% of the 194 scenes.
- **Land cover there** (described, not tested; the web app's classifier c06, 75 of the squares, 150 scenes). On clear images 0.70 mIoU against Dynamic World, against 0.75 on validation. Under a 25% cloud 0.66 after the multi-date fill and 0.50 with the gap left open: +0.163 [+0.113, +0.214] over 73 places. So U12 holds with one date of another season too, except where forest is the main cover (12 places, −0.013 [−0.103, +0.066]). The classifier is weakest on farmland (IoU 0.49) and forest (0.57), and takes one for the other.
- **Do 75 more places to learn from improve the land cover? Not reliably, so they were not adopted** (AC.2; the 25 training sites, each read by networks that never saw its region, two seeds, one family of six). With the squares the web app's recipe reaches 0.817 mIoU on clear images against 0.768 without (+0.048 [−0.026, +0.126], suggestive), and 0.769 against 0.740 after the fill of a 25% cloud (+0.028 [−0.049, +0.115], noise). It is ahead at 8 and 10 of the 25 sites; the rule fixed beforehand asked for 17. Almost all of the gain comes from one site (+0.003 on clear images without it): the farmland of rural Punjab, which the network without the north-west takes for forest half of the time. In the Cauvery delta the squares make the same mistake more frequent, from 37% of the farmland to 73%. `logs/soft/claims_ac2_train.{json,md}`
  - Read together, the old and the new network come closer: +0.055 mIoU [+0.006, +0.116] on clear images at 18 of 25 sites, +0.052 [+0.006, +0.113] after the 25% fill at 15 of 25 (both suggestive). That is still two sites short of the same rule, so this was not adopted either (AC.2b, `logs/soft/claims_ac2b_train.{json,md}`).

## Z. Post hoc (2026-12-30): the fill from other dates with a curved fit (val and places drawn by lot; details in experiments.md section AD)

The fill of section U draws a straight line from the other dates to today's image. From one season to another that relation bends: fields turn green while forest and roofs stay as they are. The **curved fit** (`curved=True` in `fusion/multidate.py`) takes the mean of smooth curves and of small decision trees, both fitted to the same visible pixels, and gives the haze around a cloud inputs of its own, which are left out of the fill. Nothing is trained beforehand here either, and where fewer than 25,000 pixels are visible the fit stays straight.

Its settings were chosen on the 25 training sites and on 75 of the squares of section Y. The other 25 squares and the validation sites were read once, with the code frozen and the rule written down before: adopted if it gains at least 0.10 dB on the 25 squares, at least suggestive, and loses no more than 0.10 dB on validation, drawn or real. The rule is met, and the web app has filled this way since. One family of three, Holm; `python -I evaluation/multidate_claims.py`, `logs/multidate/claims_val.{json,md}`.

| # | claim | diff | 95% CI over places | verdict |
|---|---|---|---|---|
| Z1 | curved vs straight fit, PSNR, 25 squares that nothing was chosen on (48 scenes at 24 places), one other date, drawn 25% cloud | +0.36 dB | [+0.22, +0.53] | **real** |
| Z2 | the same on the 6 validation sites (24 scenes), all other dates | +0.33 dB | [+0.01, +0.72] | suggestive |
| Z3 | the same under the 24 real clouds | +0.35 dB | [+0.01, +0.70] | suggestive |

**The rows of sections U and Y again, with the curved fit.** Same scenes, clouds, families and rule; no decision hung on them. U6 is missing: its network was trained on top of the straight fill. The places drawn by lot include the 75 its settings were chosen on; on the 25 others it gains +4.66 dB over the Gaussian fill, where the straight fit gains +4.30.

| row | what | straight fit | curved fit | 95% CI, curved | verdict, curved |
|---|---|---|---|---|---|
| U1 | vs the Gaussian fill, drawn 25% cloud | +6.60 dB | +6.94 dB | [+4.63, +9.25] | **real** |
| U2 | vs the study's fill | +5.92 dB | +6.25 dB | [+4.07, +8.39] | **real** |
| U3 | U1 with earlier dates only (18 scenes) | +5.95 dB | +6.33 dB | [+3.96, +8.71] | **real** |
| U4 | U1 when the other dates are cloudy too (25% / 60%) | +5.55 / +3.27 dB | +5.78 / +3.31 dB | [+4.03, +7.37] / [+2.05, +4.92] | **real** / **real** |
| U5 | the radar's share | +0.16 dB | +0.37 dB | [+0.13, +0.65] | **real** |
| U7 | 24 real clouds: vs the Gaussian fill / vs the study's fill | +4.81 / +4.11 dB | +5.16 / +4.46 dB | [+2.78, +8.12] / [+2.09, +7.82] | **real** / **real** |
| U8 | with vs without an image 2 to 10 days away (25% / 60%) | +1.11 / +1.07 dB | +1.25 / +1.05 dB | [+0.80, +1.73] / [+0.72, +1.38] | **real** / **real** |
| U9 | U8 on the ground it shows | +3.04 dB | +3.32 dB | [+2.69, +4.05] | **real** |
| U10 | that image pasted in as it is, same ground | −4.39 dB | −4.54 dB | [−6.78, −2.06] | **real** (worse) |
| U11 | all images of the same days at once vs the clearest one only (4 images at 2 places; 25% / 60%) | +0.84 / +1.04 dB | +0.60 / +0.79 dB | – | no test: 2 places |
| U12 | land cover after the fill vs gap left open, 25% (class-balanced / the study's classifier) | +0.244 / +0.191 | +0.247 / +0.194 | [+0.066, +0.301] / [+0.083, +0.245] | **real** / **real** |
| U13 | U12 under real clouds | +0.277 / +0.161 | +0.286 / +0.180 | [+0.021, +0.351] / [+0.036, +0.231] | **real** / **real** (was suggestive / suggestive) |
| U14 | the updated map vs our map after the fill (25% / real clouds) | +0.110 / +0.193 | +0.108 / +0.183 | [+0.059, +0.205] / [+0.109, +0.240] | **real** / **real** |
| U15 | the updated map vs the old maps alone (25% / real clouds) | +0.008 / −0.010 | +0.008 / −0.011 | [+0.005, +0.041] / [−0.024, +0.020] | negligible / noise |
| U16 | U15 with earlier dates only, 25% (18 scenes) | +0.070 | +0.067 | [+0.009, +0.130] | **real** |
| Y3 | 97 places drawn by lot, one other date: vs the Gaussian fill | +3.97 dB | +4.50 dB | [+3.95, +5.06] | **real** |
| Y4 | Y3 vs the study's fill | +3.45 dB | +3.98 dB | [+3.46, +4.52] | **real** |

- **What holds.** A closer image at places that had no part in any choice, at 21 of 24 of them and on 43 of 48 scenes. Every lead of section U over another fill stays and is a little larger. The radar image is worth more to the curves than to the line (+0.37 against +0.16 dB).
- **What holds only in part.** On validation the gain is as large but not established: 4 of 6 sites are ahead, with drawn and with real clouds. Under drawn clouds most of it comes from Nagarjuna Sagar (+1.13 dB) and Dubai (+0.65), under real ones from Madikeri (+1.11) and again Nagarjuna Sagar (+0.64).
- **Where it gains.** More on ground whose class in Dynamic World is another one than on the nearest other date: +0.78 dB there, at all 6 sites, and +0.15 dB elsewhere, at 3 of 6 (25% cloud; +0.75 and +0.20 at 60%; described, not tested). But that ground is 3% of the gap, and only a third of the squared error the curves take away lies on it; two thirds lie on ground that kept its class. New buildings are missed as before all the same: 24% of the new built-up ground is found, against 62% on the true image.
- **What it does not do: better maps.** After the curved fit the land-cover map agrees with Dynamic World by +0.002 mIoU more under a drawn cloud, by +0.011 under real ones and by +0.004 [−0.002, +0.011] at 73 of the places drawn by lot. The updated map stays the same. The two rows U13 are now real by the rule, but an exact sign-flip test over the 6 sites does not agree (p = 0.16 and 0.09, unadjusted), and the weak spots are the old ones: at Mandya and Telangana the gap left open does as well with the class-balanced classifier (−0.04 and −0.02 mIoU), and Dubai carries much of the mean (without it +0.125 [+0.000, +0.204]).
- **Its own estimate is no better than before** and a little too hopeful: under a drawn 25% cloud on validation it is 1.33 dB off on average (1.04 with the straight line), 0.55 dB too high, and within 2.5 dB on 22 of 24 scenes (23 with the line). At the places drawn by lot it is within 2.5 dB on 167 of 194 scenes (164 with the line).
- **What I expected**, written before the check: +0.4 to +0.9 dB on the squares (it is +0.36, less), 0 to +0.3 dB on validation (+0.33, a little more), +0.3 to +1.0 dB under real clouds (+0.35, the low end). The first trials had promised more: +0.59 dB on the 75 squares its settings were chosen on.
- **What it costs.** 2.7 to 3.3 seconds a scene on four threads instead of 0.4 to 0.9.
- **What is used up.** The 25 squares. A next version of this fill needs places nobody has looked at.

## AA. Post hoc (2027-01-01): the fill from other dates under real clouds at 23 training sites (details in experiments.md section AF)

What sections R, U and Z say about real clouds rests on 24 scenes at the 6 validation sites, and two of those results were weak: the lead of the curved fit (Z3) and the lead of the land-cover map (U13). On 30 December, 92 more real cloudy scenes were fetched, at 23 of the 25 training sites, by the rule that had chosen the validation scenes. Families, consequences and expectations were written down before any image was chosen.

Is it fair at training sites? The fill from other dates learns inside each scene and has no weights. Its settings were chosen at these sites among others, but under drawn clouds. Of the study's network and of the classifiers, only versions trained without the region count; AA2 is the one exception, and there the network has the advantage. The reference is a clear image at most 5 days away, the empty border is left out, and every other date within 60 days of that image as well. Three families (AA1 to AA5, AA6 to AA8, AA9 to AA11), Holm within each; `python -I evaluation/multidate_claims.py --split train`, `logs/multidate/claims_train.{json,md}`.

| # | claim | diff | 95% CI over sites | sites ahead | verdict |
|---|---|---|---|---|---|
| AA1 | fill from other dates vs the Gaussian fill, PSNR, 92 real cloudy scenes | +3.97 dB | [+3.25, +4.65] | 22 of 23 | **real** |
| AA2 | the same vs the study's network as it is, which was trained at these sites (mean of 3 seeds) | +3.28 dB | [+2.62, +3.93] | 22 of 23 | **real** |
| AA3 | the study's network trained without the region (mean of 3 seeds) vs the Gaussian fill | +0.31 dB | [+0.03, +0.54] | 19 of 23 | suggestive |
| AA4 | the curved fit vs the straight one | +0.39 dB | [+0.22, +0.55] | 19 of 23 | **real** |
| AA5 | the radar's share in the fill from other dates | +0.06 dB | [−0.03, +0.17] | 12 of 23 | noise |
| AA6 | land cover after that fill vs gap left open (class-balanced / the study's classifier), 87 scenes | +0.263 / +0.255 | [+0.113, +0.364] / [+0.107, +0.334] | 18 / 19 of 23 | **real** / **real** |
| AA7 | the updated map vs our map after the fill | +0.121 | [+0.052, +0.230] | 21 of 23 | **real** |
| AA8 | the updated map vs the old maps alone | +0.034 | [+0.010, +0.059] | 15 of 23 | suggestive |
| AA9 | with vs without an image of the same days, whole gap, drawn cloud (25% / 60%) | +1.24 / +1.37 dB | [+1.01, +1.47] / [+1.10, +1.64] | 22 / 22 of 23 | **real** / **real** |
| AA10 | the same on the ground that image shows, 25% | +3.33 dB | [+2.74, +3.86] | 23 of 23 | **real** |
| AA11 | that image pasted in as it is, same ground | −3.43 dB | [−5.29, −1.84] | 4 of 23 | **real** (worse) |

- **What holds.** The fill from other dates is closer than the Gaussian fill on 88 of 92 scenes, and closer than the study's network even at sites that network was trained on. The curved fit is now established under real clouds. So is the lead of the land-cover map over the gap left open: an exact sign-flip test over the sites agrees this time (p < 0.0001 for both classifiers), and the fixed consequence follows, the pages may go on saying it. An image of the same days helps as much as on validation, at every site where it shows the ground, and still has to be fitted first.
- **What holds only in part.** The study's network gains +0.31 dB in regions it never saw, suggestive: as out of region before (A1), smaller than where it was trained (+0.69 dB [+0.52, +0.86] on the same scenes, described). The land-cover lead is +0.263 mIoU on all pixels together but +0.143 for an average site, and at 5 sites the map after the fill is behind. The updated map gains +0.034 over the old maps alone on all pixels together and +0.006 for an average site (exact p 0.63).
- **What does not hold.** Radar adds nothing to the fill from other dates here that could be told from chance. Under drawn clouds its share was +0.37 dB (U5).
- **Smaller than on validation, and why.** With the same scoring the validation scenes give +5.23 dB. One site, Dubai, gains 12 dB there; without it they give +3.89 dB.
- **Where it loses.** At one site, open sea with two other dates only (−0.29 dB).
- **Its own estimate** is 3.1 dB too high, as on validation, because the reference is another day's. Ground that lay open on both days differs between them too: the fill is 1.2 dB further off than that.
- **The doubt map** of section X holds for the updated map again. It holds here for the other ways of filling as well, which had failed on validation. By the rule fixed before, that changes nothing: it is shown under real clouds for the updated map only.
- **What I expected**, written before any image: all of it came about as foretold except AA5 (+0.1 to +0.4 dB expected) and AA8 (within 0.02 of nothing). The gain from an image of the same days is among what was foretold (+3 dB where it shows the ground).
- **What it does not say.** In 28 of the 92 scenes the mask lies on thin haze at most. They were chosen by a rule and none was taken out; on the other 64 the gain is +3.79 dB. Only 11 scenes are from June to September, because a clear image within 15 days is needed, so the monsoon is hardly tested. All sites are in India and the United Arab Emirates. The test sites were not touched.
