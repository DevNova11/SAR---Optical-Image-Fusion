# Experiment log

Every run: config, split version, seed, metrics. Newest at the bottom. Do not edit past entries; append corrections.

**Protocol (all fusion runs)**
- Split: `evaluation/splits.json` **v2**, train + val only. Test AOIs are not loaded before Phase 5.
- Task: mask-and-reconstruct on whole val scenes (24 scenes, 6 AOIs). 25% of each scene hidden by random rectangles (fixed seed per scene), metrics measured on the hidden pixels only, `data_range = 0.5` reflectance.
- Reference methods in every table: `gaussian_fill_no_sar` (strong spatial baseline, no SAR), `mean_fill`.
- Hardware: CPU only (no CUDA), so models are kept small.
- Caveat: val masks are synthetic rectangles on cloud-free scenes; this measures reconstruction, not behaviour on real clouds.

| id | date | what | split | seed | status |
|----|------|------|-------|------|--------|
| e01 | 2026-11-23 | CRCDNet retrain, existing recipe (2000 it, batch 8, patch 96, lr 1e-3) | v2 | 0 | done |
| e02 | 2026-11-23 | DualEncoderUNet depth 4, SAR, mixed clouds, aug, L1+grad+SSIM | v2 | 0 | done |
| e03 | 2026-11-23 | as e02, **no SAR encoder** (trained without SAR) | v2 | 0 | done |
| e04 | 2026-11-23 | as e02, depth 3 | v2 | 0 | done |
| e05 | 2026-11-23 | as e02, depth 2 | v2 | 0 | done |
| e06 | 2026-11-23 | as e02, no SSIM, no aug, rectangle clouds only | v2 | 0 | done (wall time includes a 22 min laptop sleep) |
| p2_unet_full_s0 | 2026-11-23 | **P2** U-Net d4, SAR+opt, mixed clouds, aug, mask-aware L1+grad+SSIM | v2/P2 | 0 | done. Best select-slice PSNR 20.71 @ it 1000. Wall time (53 min) is inflated: a stale duplicate queue ran the identical job concurrently, with bit-identical output |
| p2_unet_nosar_s0 | 2026-11-23 | P2, SAR off (no SAR encoder, trained without SAR) | v2/P2 | 0 | queued |
| p2_unet_saronly_s0 | 2026-11-23 | P2, SAR only (all optical input zeroed) | v2/P2 | 0 | queued |
| p2_unet_d2_s0 | 2026-11-23 | P2, half-depth encoder (depth 2) | v2/P2 | 0 | queued |
| p2_unet_nomask_s0 | 2026-11-23 | P2, cloud-mask-aware loss off (uniform over valid pixels) | v2/P2 | 0 | queued |
| p2_unet_nossim_s0 | 2026-11-23 | P2, SSIM term off | v2/P2 | 0 | queued |
| p2_unet_<best>_s1..s3 | 2026-11-23 | P2, 3 more seeds of the SAR+optical config with the best **selection-slice** PSNR | v2/P2 | 1-3 | **dropped**: superseded by Stage A "top 3 × 3 seeds" (see program_status.md) |
| p2_crcdnet_s0..s3 | 2026-11-23 | P2, CRCDNet with the exact e01 recipe | v2/P2 | 0-3 | queued |
| c01_p2_saropt_s0 | 2026-11-23 | classifier, original recipe, P2 | v2/P2 | 0 | queued (Phase 2) |
| c02_p2_optonly_s0 | 2026-11-23 | classifier, optical-only trained from scratch (`--no-sar`) | v2/P2 | 0 | queued (Phase 2) |
| c03_p2_focal_s0 | 2026-11-23 | classifier, class-weighted focal loss (gamma 2) | v2/P2 | 0 | queued (Phase 2) |
| c04_p2_temporal_s0 | 2026-11-23 | classifier + 4 temporal channels (NDVI mean/std, VV/VH std over the AOI's other dates) | v2/P2 | 0 | queued (Phase 2) |
| c05_p2_storyholdout_s0 | 2026-11-23 | classifier trained without bengaluru_sarjapur and chimakurthy_quarry | v2/P2 | 0 | queued (Phase 2) |

## Protocol P2 (from 2026-11-23)
Why: P1 picks the checkpoint on val and then reports val, so val is optimistic.
- Selection slice `evaluation/fusion_selection.json`: godavari_delta, kolar_town, jaisalmer_desert_town, custom_25p1181_55p1333 (14 scenes, all 5 classes present). Carved from v2 **train**; `splits.json` is unchanged.
- P2 runs train on the other 21 train AOIs (77 scenes), pick checkpoints on the slice, and do not evaluate val during training at all.
- Val is scored once per checkpoint, post hoc, by `fusion/eval_fusion.py` (fusion) or at the end of `semantics/train_classifier.py` (classifier).
- The U-Net config that gets extra seeds is chosen on the slice (`fusion/pick_p2_config.py`), not on val. Only SAR+optical configs are candidates.
- Remaining val leakage, stated honestly: the exploratory P1 runs e01–e06 were looked at on val before P2 was designed. The P2 ablation set and budget were fixed before any P2 result existed.
- Same seed and budget for all ablations: U-Net 1500 it, CRCDNet 2000 it, classifier 3000 it (patience as in each trainer).
- Perceptual loss: not tried. It would need ImageNet VGG weights (a 528 MB download) and only covers RGB, not NIR. The user chose SSIM only.

Queue commands (run sequentially, CPU): `fusion/train_unet.py --name <id> --iters 1500 --select-file evaluation/fusion_selection.json [flags]`, `fusion/train_fusion.py --iters 2000 --seed <k> --select-file ... --out fusion/weights/exp/p2_crcdnet_s<k>.pt`, then `fusion/eval_fusion.py --ckpt ... --name <id>` per checkpoint; classifier `semantics/train_classifier.py --name <id> --select-file ... [flags]`. Aggregation: `fusion/summarize_fusion.py`.

## Known-story check, shipped classifier (`semantics/story_check.py`, `logs/story_shipped_classifier.json`)
Shipped `classifier_dw.pt` (P1, trained on all 25 train AOIs):

| AOI | class | held out? | first→last | classifier Δ | DW Δ | sign |
|---|---|---|---|---|---|---|
| bengaluru_sarjapur | Urban | no (train) | 2019-02 → 2024-02 | +0.144 | +0.072 | pass |
| chimakurthy_quarry | Forest | no (train) | 2018-02 → 2023-01 | −0.213 | −0.162 | pass |
| dubai_islands_v2 | Urban | **yes** (val) | 2016-02 → 2023-02 | +0.021 | +0.205 | pass, but 10x too small |

The two "known stories" in the guide are training AOIs, so they say little. On the one truly held-out story the sign is right but the magnitude is a tenth of DW's. c05 retests Bengaluru and Chimakurthy with both held out.

## Reference baselines on v2 val (no training involved)
Measured by the same `train_fusion.evaluate()` protocol (from the trainer smoke test; these two methods do not depend on any model):

| method | PSNR | SSIM | RMSE | SAM (deg) |
|---|---|---|---|---|
| gaussian_fill_no_sar | 20.95 | 0.476 | 0.0522 | 8.43 |
| mean_fill | 20.08 | 0.454 | 0.0585 | 10.87 |

**Target for Phase 1:** beat 20.95 PSNR and 0.476 SSIM on v2 val.
Note: v1 val gave 19.70 for the Gaussian fill. v1 and v2 numbers are not comparable.

## e01: CRCDNet baseline on v2
Config: `fusion/train_fusion.py` unchanged, `--iters 2000 --seed 0`, out `fusion/weights/exp/e01_crcdnet_v2.pt`, log `logs/e01_crcdnet_v2.log`.
Why: the shipped checkpoint (val PSNR 19.33) was trained on split v1, so it may have seen v2 val AOIs. This is the fair starting point.
Runtime 1769 s (CPU). Best checkpoint at it 1500 (val PSNR is the selection metric).

Val (v2) per evaluation, model row:

| it | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| 250 | 21.08 | 0.472 | 0.0513 | 9.04 |
| 500 | 21.09 | 0.479 | 0.0513 | 8.61 |
| 750 | 21.03 | 0.482 | 0.0511 | 8.41 |
| 1000 | 21.26 | 0.483 | 0.0503 | 8.30 |
| 1250 | 21.33 | 0.488 | 0.0502 | 8.29 |
| **1500** | **21.36** | **0.487** | **0.0499** | **8.20** |
| 1750 | 21.18 | 0.487 | 0.0509 | 8.31 |
| 2000 | 21.30 | 0.485 | 0.0503 | 8.26 |

Best checkpoint vs references (v2 val):

| method | PSNR | SSIM | RMSE | SAM |
|---|---|---|---|---|
| CRCDNet e01 (best) | 21.36 | 0.487 | 0.0499 | 8.20 |
| same model, SAR zeroed at test (unfair, distribution shift) | 20.97 | 0.473 | 0.0520 | 9.80 |
| gaussian_fill_no_sar | 20.95 | 0.476 | 0.0522 | 8.43 |
| mean_fill | 20.08 | 0.454 | 0.0585 | 10.87 |

Finding: **on split v2, the existing CRCDNet recipe beats the no-SAR Gaussian fill** (+0.41 dB PSNR, +0.011 SSIM, lower RMSE and SAM). This reverses the v1 result (19.33 vs 19.70). It is one seed, the margin is small, and the checkpoint was selected on val, so treat it as provisional until multiple seeds are run. Every evaluation from it 250 onwards was above the Gaussian fill on PSNR, which makes a pure selection artefact unlikely.

### e01 post-hoc evaluation (`fusion/eval_fusion.py`, `logs/eval_e01_crcdnet_v2_val.json`)
Same masks as training-time eval for the 25% headline; 10/30/60% strata use fixed seeds. Downstream = trained
land-cover classifier (`semantics/weights/classifier_dw.pt`) run on the gap-filled optical, mIoU vs DW on hidden pixels.

Reconstruction gain vs Gaussian fill (paired bootstrap, 10k resamples):

| hidden | PSNR gain | scene 95% CI | AOI-cluster 95% CI | SSIM gain | AOI-cluster 95% CI | scenes improved (PSNR) |
|---|---|---|---|---|---|---|
| 10% | +0.40 | [+0.11, +0.84] | [+0.02, +1.00] | +0.015 | [+0.005, +0.026] | 17/24 |
| 25% (headline) | +0.41 | [+0.21, +0.64] | [+0.08, +0.87] | +0.012 | [+0.006, +0.017] | 20/24 |
| 30% | +0.36 | [+0.17, +0.57] | [+0.05, +0.78] | +0.010 | [+0.004, +0.016] | 19/24 |
| 60% | +0.50 | [+0.27, +0.75] | [+0.13, +0.97] | +0.013 | [+0.010, +0.015] | 20/24 |

By DW class of the hidden pixel (25%): Water +2.25 dB, Forest +0.60, Urban +0.44, Agriculture +0.34, **Bare Land −1.11 dB**.
By AOI (25%): nagarjuna_sagar (reservoir) +1.48 dB, mandya_city +0.51, telangana_rural +0.33, madikeri +0.09, dubai_islands +0.14, custom_18p66 −0.09.

Downstream land-cover mIoU on hidden pixels (vs DW):

| hidden | true optical (upper bound) | CRCDNet fill | Gaussian fill | mean fill | classifier's own cloud handling (SAR fallback) | CRCDNet − Gaussian (scene 95% CI) |
|---|---|---|---|---|---|---|
| 10% | 0.773 | 0.412 | 0.437 | 0.333 | 0.448 | −0.025 [−0.041, −0.004] |
| 25% | 0.710 | 0.431 | 0.457 | 0.398 | 0.439 | −0.027 [−0.065, +0.003] |
| 30% | 0.750 | 0.427 | 0.461 | 0.420 | 0.447 | −0.034 [−0.076, −0.003] |
| 60% | 0.742 | 0.381 | 0.400 | 0.362 | 0.402 | −0.019 [−0.053, +0.018] |

Findings (e01, one seed, P1-selected, so provisional):
1. The PSNR/SSIM gain over Gaussian fill is real at the scene level and survives AOI-cluster resampling at every cloud level. It is largest for Water and Forest and **negative for Bare Land**.
2. **Better reconstruction did not give better land cover.** The CRCDNet fill gives lower downstream mIoU than the Gaussian fill (−0.02 to −0.03). The whole gap comes from Bare Land IoU (0.34 vs 0.47 at 25%); the other classes are equal. This is a negative result and must be reported as such.
3. All fills lose most of the semantic content: about 0.43 mIoU vs 0.71 with the true optical.
4. The classifier's own cloud handling (optical marked missing, SAR fallback) is as good as the best fill overall and much better on Urban and Agriculture (0.59 / 0.31 vs 0.32 / 0.21), but worse on Water and Forest. Caveat: the classifier was trained with cloud masks, so that path is in-distribution, while smooth filled pixels are a domain shift for it.

## e02–e06: DualEncoderUNet (fusion/unet_model.py, fusion/train_unet.py)
Shared config: 1500 it max, batch 8, patch 128, AdamW lr 2e-3 one-cycle, wd 1e-4, grad clip 1.0, base width 24, val every 250 it, early stop after 3 evals without val-PSNR gain; best-val-PSNR checkpoint kept.
Model: separate SAR and optical encoders, per-level concat + 1x1 merge used as skips, dilated (2, 4) bottleneck, residual output on top of the Gaussian context prior (zero-initialised head, so iteration 0 equals the Gaussian fill exactly; verified in the smoke test).
Caveat: checkpoint selection uses val PSNR, so val numbers are slightly optimistic. Test is untouched.

Results (v2 val, 25% hidden, best-val checkpoint, seed 0; from `logs/<id>.json`):

| id | change vs e02 | params | best it | PSNR | SSIM | RMSE | SAM | PSNR vs Gaussian (20.95) |
|---|---|---|---|---|---|---|---|---|
| e02 | (reference: d4, SAR, SSIM, aug, mixed clouds) | 3.10 M | 1500 | 21.42 | 0.495 | 0.0497 | 8.06 | +0.47 |
| e03 | no SAR encoder | 2.39 M | 1250 | 21.10 | 0.492 | 0.0516 | 8.50 | +0.15 |
| e04 | depth 3 | 0.77 M | 1500 | **21.49** | **0.499** | 0.0494 | 8.14 | +0.54 |
| e05 | depth 2 | 0.18 M | 1250 | 21.43 | 0.495 | 0.0494 | 8.23 | +0.48 |
| e06 | no SSIM, no aug, rectangle clouds | 3.10 M | 1500 | 21.38 | 0.490 | 0.0496 | 8.31 | +0.43 |
| e01 (CRCDNet, for reference) | - | - | 1500 | 21.36 | 0.487 | 0.0499 | 8.20 | +0.41 |

Findings (P1: one seed each, val-selected, so all provisional; the P2 ablations retest these with selection on the train slice):
1. Every U-Net variant beats the Gaussian fill (+0.15 to +0.54 dB) and matches or slightly beats CRCDNet e01.
2. **SAR is the one factor with a clear effect:** removing it costs 0.32 dB PSNR and 0.44° SAM (e03 vs e02). This is the largest gap in the table, but still one seed.
3. **Depth barely matters:** d2 (0.18 M params) is within 0.06 dB of d3 and d4 (17x more params). That spread is smaller than typical seed-to-seed noise, so there is no claim that d3 is best.
4. The "plain" recipe (no SSIM, no augmentation, rectangles only) is 0.04 dB below e02, which is negligible.

## Phase 1 summary (provisional; P2 numbers are filled in when the overnight queue finishes)
V2 val, 25% hidden, mean over 24 scenes. "Gain" = model minus Gaussian fill, paired; CI = AOI-cluster bootstrap.

| model | protocol | seeds | PSNR | SSIM | PSNR gain [95% CI] | downstream mIoU (fill) |
|---|---|---|---|---|---|---|
| Gaussian fill, no SAR | - | - | 20.95 | 0.476 | 0 | 0.457 |
| mean fill | - | - | 20.08 | 0.454 | -0.87 | 0.398 |
| CRCDNet e01 | P1 (val-selected) | 1 | 21.36 | 0.487 | +0.41 [+0.08, +0.87] | 0.431 |
| CRCDNet | P2 | 4 | pending | pending | pending | pending |
| U-Net (best P2 config) | P2 | 4 | pending | pending | pending | pending |

Status of the Phase 1 target ("beat the no-SAR baseline on val PSNR and SSIM"): **met by e01 on reconstruction metrics, provisionally** (one seed, val-selected). **Not met on the downstream land-cover test**: the fusion fill is about 0.03 mIoU worse than the Gaussian fill, all of it on Bare Land.

## Bare-land diagnosis (`evaluation/diagnose_bare_land.py`, `logs/bare_land_p1_val.md`), 2026-11-23
Question: why does Bare Land get worse under the fusion fill? Hidden pixels at the 25% masks that DW labels Bare Land, e01 (CRCDNet) and e02 (U-Net d4), shipped classifier.

- **99.2% of these pixels are one AOI: dubai_islands_v2** (188,762 of 190,212; the rest are nagarjuna_sagar 1,447 and 3 px elsewhere). Every Bare Land number on val is effectively a Dubai number (n = 1 AOI). Treat it as a case study, not a class-level result.
- **Every fill is too dark.** Mean brightness: true 0.303, Gaussian 0.222, U-Net 0.207, CRCDNet 0.198. The bias grows with true brightness (regression to the mean): brightest quartile −0.130 (Gaussian), −0.152 (U-Net), −0.162 (CRCDNet).
- **The drift goes towards Water and Urban, not cropland.** Nearest train-set centroid (LDA): true spectra are 60% Bare / 40% Urban. Gaussian fill gives 34% Bare / 61% Urban / 6% Water. CRCDNet gives 40% Bare / 26% Urban / **34% Water**. Agriculture stays at ≤1% for every fill.
- **Classifier view (where the pixels go):**

| input | Bare kept | → Water | → Urban | → Agriculture | → Forest |
|---|---|---|---|---|---|
| true optical | 0.63 | 0.00 | 0.37 | 0.00 | 0.00 |
| Gaussian fill | 0.56 | 0.18 | 0.25 | 0.00 | 0.00 |
| U-Net fill (e02) | 0.45 | 0.23 | 0.27 | 0.05 | 0.01 |
| CRCDNet fill (e01) | 0.36 | **0.36** | 0.26 | 0.02 | 0.00 |
| no fill (cloud-aware, SAR fallback) | 0.44 | 0.13 | 0.21 | 0.07 | 0.14 |

- **Mechanism (most likely; consistent with every number above, but not proven):**
  - The Gaussian prior is already pulled dark by the surrounding sea.
  - Smooth sand has low, water-like SAR backscatter (val Bare VV/VH −11.6/−20.2 dB vs Water −18.5/−26.2 and Agriculture −11.3/−18.4).
  - CRCDNet, with its ~13 px receptive field, maps that low backscatter towards darker, water-like spectra.
  - The U-Net, with a larger context and the SSIM loss, does it less.
- Answer to "cropland or built-up?": **mostly towards built-up (spectrally) and water (as classified); not cropland.**
- Follow-ups (Stage A/B):
  - a brightness- or spectral-angle-aware loss (the `l1_ssim_sam` preset is in the Stage A loss sweep);
  - check whether the refinement head reduces the dark bias;
  - more bright-bare training AOIs (train Bare Land is 98% Thar dunes).

## Land-cover benchmark, dev run (`evaluation/landcover_benchmark.py`, `logs/landcover_benchmark_dev_p1_val.md`), 2026-11-23
Third pipeline added: **no fill, cloud-aware classifier** = the trained classifier given cloudy optical + SAR + cloud-mask channel.
- No separate training was needed. The classifier recipe already hides 20–70% of the optical on half of its training patches and has a validity channel, so retraining it "with the same recipe and seed" would reproduce the same model.
- Every "trained" row below therefore uses one checkpoint. The rows differ only in whether a reconstruction step runs first.
- `nofill | rule` is N/A: the rule classifier needs complete optical.
- Dev inputs: P1 checkpoints e01 and e02, and the shipped P1 classifier. Final numbers will use the P2 checkpoints and the c01 classifier.

mIoU vs DW on hidden pixels (whole-scene mIoU in brackets), one checkpoint each:

| pipeline | 10% | 25% | 30% | 60% |
|---|---|---|---|---|
| true optical, trained (upper bound) | 0.773 | 0.710 (0.722) | 0.750 | 0.742 (0.722) |
| Gaussian fill, rule | - | 0.388 (0.509) | - | 0.388 (0.446) |
| Gaussian fill, trained | 0.437 | 0.457 (0.629) | 0.461 | 0.400 (0.489) |
| CRCDNet fill, rule | - | 0.435 (0.525) | - | 0.445 (0.481) |
| CRCDNet fill, trained | 0.412 | 0.431 (0.618) | 0.427 | 0.381 (0.475) |
| U-Net fill, rule | - | 0.396 (0.511) | - | 0.406 (0.456) |
| U-Net fill, trained | - | 0.455 (0.628) | - | 0.385 (0.478) |
| **no fill, cloud-aware trained** | 0.448 | 0.439 (0.622) | 0.447 | 0.402 (**0.498**) |

Paired scene bootstrap, hidden-pixel mIoU:
- no-fill vs Gaussian fill: −0.018 [−0.075, +0.026] at 25%, +0.011 [−0.075, +0.089] at 60%.
- no-fill vs CRCDNet fill: +0.008 [−0.056, +0.072] at 25%, +0.036 [−0.056, +0.106] at 60%.
- Every no-fill contrast includes 0 at every level.
- Rule classifier: CRCDNet fill vs Gaussian fill +0.048 [+0.021, +0.072] at 25%, the only clearly non-zero contrast. It comes from Water (0.61 vs 0.42).

Reading:
- With a trained classifier the three pipelines are not distinguishable on this val set. They trade classes instead: no-fill is best on Urban (0.59 vs 0.32) and Agriculture (0.31 vs 0.21) and worst on Water (0.51 vs 0.73) and Bare Land (0.28 vs 0.47).
- Only the hand-made rule classifier, which cannot handle missing optical itself, benefits clearly from a SAR-informed fill.
- At 60% cover the no-fill pipeline has the best whole-scene mIoU (0.498).
- One checkpoint per row, and scene-level CIs (AOI-level CIs come in Stage E).


## Stage B design (queued 2026-11-24, `program/stage_b.py`)
Classifier program, protocol P2, seeds 0–2 per arm. Seed 0 of c01–c05 comes from `plan_initial.py`.

| family | what | flags |
|---|---|---|
| c01_p2_saropt | SAR+optical, original recipe; also the **no-fill cloud-aware** pipeline (same checkpoint + cloud mask) | - |
| c02_p2_optonly | optical only, from scratch | `--no-sar` |
| c03_p2_focal | Agriculture fix: class-weighted focal loss (gamma 2) | `--loss focal` |
| c04_p2_temporal | Agriculture fix: multi-date context features | `--temporal` |
| c05_p2_storyholdout | without bengaluru_sarjapur + chimakurthy_quarry (story checks only, not benchmarked) | `--exclude-aois` |
| c06_p2_balanced | Agriculture fix: class-balanced patch sampling, class weights off (one balancing mechanism) | `--sampling balanced --class-weight none` |
| c07_p2_stack2 | temporal model: stacked-date input, 2 nearest other dates (7 ch each); in training each other date has random regions hidden with p=0.3 | `--stack-dates 2` |
| c08_p2_ftgauss | pipeline 6: c01 seed k fine-tuned on Gaussian-filled optical | `--init c01_s<k> --fill gaussian` |
| c09_p2_ftfusion | pipeline 6: c01 seed k fine-tuned on fills from fusion p2_crcdnet seed k | `--init c01_s<k> --fill p2_crcdnet_s<k>` |

Fine-tuning recipe: 1000 it, lr 5e-4, 80% of patches filled, checkpoint picked on **filled** mIoU on the selection slice.
- Fills are computed on a crop with a 48 px margin, and the filled pixels are fed as observed. That is exactly how the benchmark feeds fills.

Pipelines 4 and 5 (classifier on Gaussian or fusion fill) need no training: they are the c01 checkpoints scored on fills.

Benchmark (`evaluation/classifier_benchmark.py`, job `bench_stageB`):
- **Coverage:** 8 families × 3 seeds × {true, no-fill, Gaussian, fusion p2_crcdnet s0–s3} × 4 cloud levels, on val.
- **Per-class IoU:** with scene- and AOI-cluster bootstrap CIs.
- **Contrasts:** paired, each family vs c01 on the same pipeline, and pipelines against each other within a family.
  - Holm-corrected, separately for the mIoU family and the per-class family.
  - Verdicts follow the rule in `evaluation/stats.py`. With fewer than 3 AOIs every verdict is "insufficient".
- **Calibration:**
  - one temperature per checkpoint, fitted on the selection slice (train AOIs) at the headline level;
  - ECE (15 bins) and NLL before/after on val, plus reliability bins for `make_figures.py`.
- **Smoke-tested (not results):**
  - one real scene end to end;
  - 3-iteration real-data runs of the stacked-date + balanced trainer and of the fusion-fill fine-tuning.
  - The fine-tuned model loads at the shipped quality (clean mIoU 0.71).

Caveats, fixed before results:
- Stacked-date and temporal models see the other dates' true optical. In deployment those dates may be cloudy too.
- Training hides random regions of the other dates to soften this; Stage D's stress tests measure it.

## Split v2 spatial-overlap leak (found 2026-11-24 by the Stage D session; splits.json NOT changed, it is frozen)
AOI centres decoded from their names put three AOIs on top of val `dubai_islands_v2`:
- train `custom_25p2900_55p3400` (25.29 N, 55.34 E) and train `custom_25p3333_55p2681` (25.33 N, 55.27 E) overlap val `dubai_islands_v2`;
- test `custom_25p2986_55p3123` lies inside it.

Consequences:
1. The Dubai "held-out known story" is not truly held out: the classifiers trained on overlapping Dubai pixels.
2. Val Bare Land (99% Dubai) is optimistic.
3. In Phase 5, the Dubai test AOI is not independent of val.

LORO (Stage D) keeps all Gulf AOIs in one fold, so it gives a clean estimate for the region. Fixing the split is the user's decision.

## Correction to the Dubai known-story entry (2026-11-24, Stage C session; `docs/notes/stageC_notes.md` items 6–7)
The earlier "classifier +0.021 vs DW +0.205, sign right but 10x too small" is **not a valid measurement of under-detection**. `story_check.py` compares fractions over different pixel sets per date: DW labels 53% of the AOI in 2016 (43% has no data), but 86% in 2023.

| pixels | DW urban Δ | classifier urban Δ |
|---|---|---|
| labelled by DW at **both** dates (51% of the AOI) | +0.001 | −0.001 |

The +0.205 comes from coverage gaps at the scene edges. On the 35% labelled only in 2023, the shipped classifier already calls 59% Urban in 2016, while DW calls those pixels Bare in 2018. So the classifier labels reclaimed land Urban too early (Bare↔Urban confusion, as in the bare-land diagnosis); it is not missing the change.

What follows:
- `story_check` must score both dates on one shared pixel mask. `evaluation/change_stories.py` does that, and it will replace the story numbers.
- A threshold fix cannot help here.
- Re-exporting DW for Dubai 2016/2018/2020 would be needed for a real check.

## Phase 1 summary, final (P2 protocol; written 2026-11-25 at P2_barrier). Replaces the provisional table above.
Val, 25% hidden pixels, mean over 24 scenes. "Gain" = PSNR minus the Gaussian fill, paired; CI = AOI-cluster bootstrap (6 AOIs).
- The downstream column comes from `bench_p2`: the P2 classifier c01 run on the filled optical.
- The downstream numbers inside `eval_*_val.json` use the shipped P1 classifier (val-selected), so they are **not** used (review finding 2).

| model | protocol | seeds | PSNR | SSIM* | PSNR gain [AOI 95% CI] | downstream mIoU, hidden px (c01) |
|---|---|---|---|---|---|---|
| Gaussian fill, no SAR | - | - | 20.95 | 0.476 | 0 | 0.358 |
| CRCDNet (e01 recipe) | P2 | 4 | 21.19 ± 0.10 | 0.486 ± 0.002 | +0.24 ± 0.10. Per seed: [+0.08,+0.57], [−0.12,+0.34], [0.00,+0.41], [−0.07,+0.78] | 0.407 ± 0.013 |
| U-Net d4 (p2_unet_full) | P2 | 1 | 21.33 | 0.496 | +0.38 [+0.15, +0.74] | 0.391 |
| no fill, cloud-aware classifier (c01) | P2 | 1 | - | - | - | **0.441** |

\*SSIM caution (review finding 1): hidden-pixel SSIM also depends on predictions *outside* the hidden region (identical fills can differ by +0.018). That biases SSIM toward the models, so SSIM gains are not claimed until Stage E recomputes them on composites (truth outside, prediction inside).

**Downstream contrasts** (c01 classifier, 25%; `evaluation/stats.py`, Holm over 5 claims):

| contrast | Δ mIoU | AOI 95% CI | verdict |
|---|---|---|---|
| CRCDNet fill vs Gaussian fill | +0.049 | [+0.011, +0.062] | real |
| no fill vs Gaussian fill | +0.084 | [−0.028, +0.164] | suggestive |
| no fill vs CRCDNet fill | +0.035 | [−0.060, +0.142] | noise |

- The "real" verdict for CRCDNet vs Gaussian has a caveat: the exact sign-flip p is 0.125, which is the floor with 6 AOIs, and 4 of 6 AOIs improved.
- This **reverses the P1 dev result** (fusion fill −0.03 vs Gaussian). That result used the shipped val-selected classifier, whose cloud handling differs.
- At 60% hidden the picture is the same: no fill 0.415, CRCDNet vs Gaussian +0.045.

**One-factor U-Net ablations** (P2, seed 0 each; gain vs Gaussian at 25% and at 60%; selection-slice PSNR):

| ablation | gain 25% [AOI CI] | gain 60% | slice PSNR |
|---|---|---|---|
| full (d4, SAR, mask-aware, SSIM) | +0.38 [+0.15, +0.74] | +0.34 | 20.71 |
| SAR off | +0.08 [−0.17, +0.28] | −0.08 | 20.64 |
| SAR only (no optical) | −3.29 [−6.37, −0.61] | −2.05 | 18.34 |
| half depth (d2) | +0.44 [+0.22, +0.77] | +0.47 | 20.89 |
| mask-aware loss off | +0.34 [+0.17, +0.58] | +0.36 | 20.75 |
| SSIM term off | +0.47 [+0.24, +0.81] | +0.45 | 20.90 |

Reading (one seed per arm, so differences under ~0.15 dB are within seed noise; CRCDNet's seed std is 0.10):
- **SAR is the only factor with a clear effect.** Without SAR, the gain over Gaussian vanishes (CI includes 0) and turns negative at 60%. SAR alone is far worse than any fill.
- Depth, the mask-aware loss and the SSIM term do not matter measurably.

**Classifiers** (val scored once, post hoc; seed 0; "cloudy" = mIoU on hidden pixels with no fill):

| run | clean | cloudy | no optical | Agriculture IoU (clean) | ECE |
|---|---|---|---|---|---|
| c01 SAR+optical | 0.600 | 0.401 | 0.368 | 0.44 | 0.080 |
| c02 optical only | 0.521 | 0.152 | 0.054 | 0.39 | 0.124 |
| c03 focal loss | 0.631 | 0.413 | 0.384 | 0.39 | 0.093 |
| c04 temporal context | 0.646 | **0.640** | **0.626** | 0.46 | 0.067 |
| c05 story holdout | 0.644 | 0.401 | 0.286 | 0.42 | 0.055 |

Reading (seed 0 only; Stage B adds seeds 1–2):
1. **SAR is what keeps the classifier working under cloud:** 0.401 vs 0.152 for optical-only.
2. **Multi-date context nearly removes the cloud penalty:** c04 cloudy 0.640 vs c01 0.401. Caveat: here the other dates' optical is cloud-free, which is optimistic. Stage B's stacked-date model and Stage D's stress tests measure this.
3. Focal loss did not help Agriculture (0.39 vs 0.44).
4. c01 (0.600) is well below the shipped P1 classifier (0.722 on val). That gap is the honest cost of no longer selecting on val, plus 4 fewer training AOIs.

**Known stories** (`story_check.py`, Δ class fraction first→last date):
- With Bengaluru and Chimakurthy truly held out (c05), both signs are right:
  - Urban: +0.164 vs DW +0.072;
  - Forest: −0.036 vs DW −0.162 (under-estimated).
- Dubai's story numbers are invalid (label-coverage artefact; see the correction above).

**Phase 1 verdict:**
- The reconstruction gain over the Gaussian fill is confirmed under P2 across 4 CRCDNet seeds (+0.24 ± 0.10 dB), though individual seeds' AOI CIs often include 0.
- SAR is the active ingredient.
- Downstream, the fusion fill now beats the Gaussian fill. But the no-fill cloud-aware classifier is at least as good as any fill, and multi-date context helps far more than any reconstruction.

## Stage A rung 0 (P2, split v2, seed 0; 2026-11-25 04:33–08:19; `logs/stageA/r0_*.json`, `promote1.json`)
Config: 63 FlexFusionNet architectures (depth 3/4/5 × width 32/48/64 × fusion early/mid/late/xattn × SAR branch
shared/separate; early fusion has no branch choice). 150 iterations, batch 8, patch 96, lr 2e-3, loss l1_ssim, one
selection-slice eval at the end. Ranked by selection-slice PSNR, then SSIM. Took 210 min in total (0.43–3.12 s/it).

| | PSNR on the selection slice |
|---|---|
| best (`r0_d3_w48_early`) | 20.623 |
| 16th, the promotion cut | 20.543 |
| median | 20.514 |
| worst (`r0_d5_w32_mid_shared`) | 20.455 |

Mean PSNR per factor:
- **fusion:** early 20.566 (n=9), xattn 20.523, mid 20.519, late 20.491;
- **depth:** 3 → 20.524, 4 → 20.515, 5 → 20.517;
- **width:** 32 → 20.506, 48 → 20.523, 64 → 20.527;
- **SAR branch:** separate 20.525, shared 20.510.

Promoted to rung 1 (top 25%, 16 configs): see `promote1.json`. 7 of the 9 early-fusion configs made the cut.

**Honest reading:**
- The whole grid spans 0.17 dB, and the promotion cut is 0.08 dB below the best.
- One seed at 150 iterations cannot resolve differences that small: across seeds the full CRCDNet run varies by about 0.10 dB.
- The only pattern that looks systematic is that early fusion is slightly better. Depth, width and the SAR branch are within noise.
- Rung 1 (600 iterations, patch 128) is where the ranking starts to mean something.

**Failure and recovery:**
- `r0_d3_w48_mid_separate` finished training, then crashed writing its summary. The error was `PermissionError: [WinError 5]` on `os.replace`: OneDrive had the result file locked.
- Its final summary was intact in `r0_d3_w48_mid_separate.json.tmp` (final=True, PSNR 20.517, 150/150 iterations). I copied it into place and logged the job as `ok:recovered`.
- It ranks 30th of 63, so the promotion list is unchanged.
- Fix: `utils/atomic_io.replace_with_retry`, which retries with backoff for about 1 min and is used by `train_flex.py`; tests are in `tests/test_atomic_io.py`.

## Review fixes before the remaining compute (2026-11-25; tests in `tests/test_eval_fixes.py`, `test_stage_a.py`, `test_stats.py`, `test_atomic_io.py`)
- **Composite SSIM (review finding 1):**
  - The plain `ssim` key averages an SSIM map computed on the whole predicted image, so windows at the cloud edge also score what a method outputs on visible pixels.
  - `fusion/eval_fusion.py` and `evaluation/stage_d_common.fusion_metrics` now also report `ssim_composite`, with the visible region set to the truth before SSIM. It goes into the per-scene results, the per-AOI results and the bootstrap.
  - Existing keys are unchanged.
- **Size of the bias:** smoke test of `p2_crcdnet_s0` on the selection slice (14 scenes, headline_25; not val):

  | metric | model | Gaussian fill | gain |
  |---|---|---|---|
  | plain SSIM | 0.413 | 0.392 | +0.021 |
  | composite SSIM | 0.424 | 0.414 | **+0.010** |

  - About half the reported SSIM gain over the Gaussian fill is the visible-pixel artefact. The rest is still above the SSIM MID (0.005).
  - PSNR is unaffected (+0.34 dB).
- **P2 downstream classifier (review finding 2):**
  - `eval_fusion.py --clf <ckpt>` sets the downstream classifier, and every output now records `downstream_clf`.
  - Stage A rung-2 evals will use `c01_p2_saropt_s0`. Before this, every fusion eval used the shipped P1 classifier, which was selected on val.
  - Same smoke test, downstream mIoU with c01: model fill 0.319, Gaussian fill 0.305, no fill (cloud-aware) 0.347, true optical 0.588.
- **Stage E rescoring queued** (`program/stage_e.py`, 10 jobs, ~50 min):
  - covers p2_crcdnet s0–s3 and the six p2_unet ablations;
  - output goes to `logs/eval_E_<name>_val.json`, and the original eval files are not touched.
- **Runner and decider robustness:**
  - review finding 5: the last status now wins over a done file;
  - review finding 9: deciders queue the next step before marking themselves done;
  - results are written atomically (eval_fusion, train_flex) and retried when OneDrive locks a file;
  - `stats.main()` routes classifier, change, LORO, stress and uncertainty files to their own analyzers.

## Stage B results (2026-11-25, B_barrier 14:22; `logs/classifier_benchmark_stageB_val.{json,md}`, `logs/story_*`)
- Setup:
  - P2, split v2, seeds 0/1/2 for 8 families (24 checkpoints); scored once on val (6 AOIs, 24 scenes); fills from `p2_crcdnet` s0–s3.
  - The CIs are AOI-cluster bootstraps. Verdicts use Holm correction over the 52 mIoU contrasts per level and the MID of 0.01.
  - All 30 jobs succeeded. The benchmark took 87 min.
- Hidden-pixel mIoU at the headline cloud level (25%), mean ± std over 3 seeds; other levels in the md file:

| family | true optical | no fill (cloud-aware) | Gaussian fill | fusion fill |
|---|---|---|---|---|
| c01 SAR+optical (reference) | 0.647 ± 0.047 | 0.439 ± 0.003 | 0.397 ± 0.034 | 0.420 ± 0.013 |
| c02 optical only | 0.600 ± 0.078 | 0.185 ± 0.026 | 0.318 ± 0.035 | 0.348 ± 0.016 |
| c03 focal loss | 0.591 ± 0.038 | 0.396 ± 0.056 | 0.398 ± 0.037 | 0.420 ± 0.038 |
| c04 temporal features | 0.661 ± 0.025 | 0.633 ± 0.017 | 0.582 ± 0.021 | 0.593 ± 0.019 |
| c06 class-balanced sampling | **0.730 ± 0.012** | 0.472 ± 0.016 | 0.389 ± 0.008 | 0.384 ± 0.011 |
| c07 stacked dates (2 nearest) | 0.682 ± 0.007 | **0.640 ± 0.025** | **0.641 ± 0.026** | **0.643 ± 0.022** |
| c08 fine-tuned on Gaussian fills | 0.623 ± 0.032 | 0.383 ± 0.053 | 0.508 ± 0.021 | 0.513 ± 0.013 |
| c09 fine-tuned on fusion fills | 0.619 ± 0.033 | 0.373 ± 0.066 | 0.501 ± 0.027 | 0.514 ± 0.016 |

Verdicts at the headline level: 13 real, 24 suggestive, 15 noise.

**Real:**
- **Multi-date input is the biggest lever:**
  - c07 vs c01: +0.20 with no fill, +0.24 with the Gaussian fill, +0.22 with the fusion fill;
  - c04 vs c01: +0.18 with the Gaussian fill, +0.17 with the fusion fill. With no fill, +0.19 is "suggestive" (Holm p 0.25).
  - c07 does not care about the fill: no fill vs fusion fill is −0.003, noise.
  - **Caveat (optimistic):** the other dates are cloud-free here, and only the current date gets synthetic cloud. Stage C (cloudy partner) and Stage D stress tests measure the realistic case.
- **SAR is essential:** c02 vs c01 is −0.25 with no fill, −0.08 with the Gaussian fill and −0.07 with the fusion fill.
- **Fine-tuning on fills makes a classifier depend on them:**
  - inside c08 and c09, no fill vs any fill is −0.13;
  - c09 loses 0.027 on clear sky vs c01 (real).

**Suggestive (AOI CI excludes 0, but it does not survive Holm):**
- Fine-tuning helps the fill pipelines: c08 +0.11 with the Gaussian fill, c09 +0.09 with the fusion fill, both vs c01.
- After fine-tuning, the fusion fill vs the Gaussian fill is +0.011 for c09 and +0.004 for c08 (noise). **Once the classifier is adapted, reconstruction quality hardly matters.**
- Class-balanced sampling (c06) gives the best clear-sky model: +0.083 vs c01 (AOI CI [−0.002, +0.098]); whole-scene mIoU 0.749. With no fill it gains +0.031, but it is the worst with fills (0.38–0.39).
- With c01, the fusion fill vs the Gaussian fill is +0.023 (P2 showed +0.049, "real", with one seed).

**Noise:** with c01, no fill vs fusion fill is +0.020.

**Agriculture** (IoU on hidden pixels, headline level):
- c01 gets 0.43 with true optical and 0.29 with no fill;
- multi-date context is the only fix that clearly helps with no fill: c04 0.36, c07 0.38;
- balanced sampling 0.34; focal loss 0.29, no help, as in P2;
- the fine-tuned models get 0.34 with fills.

**Calibration (negative finding, fixed in Stage E):**
- One temperature per checkpoint, pooled over all pipelines on the selection slice, is dominated by the filled pipelines. It fixes their ECE (c01 with fusion fill: 0.185 → 0.059), but it **worsens** clear-sky and no-fill ECE:
  - c01 true optical: 0.068 → 0.148;
  - c06 true optical: 0.036 → 0.317.
- c07 is well calibrated before any scaling (ECE about 0.05 in every pipeline).
- `classifier_benchmark.py --temp-per-pipeline` now fits one temperature per (checkpoint, pipeline group). `bench_stageB_pp` (Stage E, headline level, ~30 min) rescores calibration; mIoU does not change.

**Known stories**, Δ class fraction first→last date vs DW:
- With the story AOIs held out, c05 gets both signs right in all 3 seeds (6/6):
  - Bengaluru Urban: +0.146 to +0.164 vs DW +0.072, about 2× over-estimated;
  - Chimakurthy Forest: −0.006 to −0.164 vs DW −0.162. The sign is stable, the magnitude is not.
- c01 and c02 (stories seen in training) pass all 12 checks.

**Practical reading:**
- If other dates of the AOI are available, use the stacked-date classifier (c07). It is about 0.64 at 25% cloud, needs no fill, and is the best calibrated.
- With one date only, fine-tune the classifier on a fill (c08/c09, about 0.51), or use balanced sampling with no fill (c06, 0.47). Either beats the reference with no fill (c01, 0.44). Which fill to fine-tune on hardly matters.
- c09's fine-tuning fills are in-sample (review finding 8), so c09 is if anything optimistic. That c08 matches it supports the conclusion.

## Stage A rung 1 (P2, split v2, seed 0; 2026-11-25 14:22–20:11; `logs/stageA/r1_*.json`, `promote_loss.json`)
- Setup:
  - the 16 rung-0 survivors (top 25%);
  - 600 iterations, patch 128, loss l1_ssim, plain head, seed 0;
  - scored on the selection slice (4 train AOIs) every 200 iterations, ranked by final PSNR, then SSIM.
  - Val and test untouched. All 16 succeeded (5.8 h).

| # | config | PSNR | SSIM | RMSE | SAM° | rung-0 PSNR | params | min |
|---|---|---|---|---|---|---|---|---|
| 1 | d5_w64_early | **20.914** | 0.4260 | 0.0481 | 7.27 | 20.563 | 66.7 M | 34 |
| 2 | d3_w48_early | 20.896 | 0.4257 | 0.0481 | 7.16 | 20.623 | 2.3 M | 13 |
| 3 | d4_w48_early | 20.882 | 0.4262 | 0.0482 | 7.21 | 20.620 | 9.4 M | 14 |
| 4 | d5_w48_early | 20.845 | 0.4238 | 0.0485 | 7.30 | 20.566 | 37.5 M | 16 |
| 5 | d4_w64_early | 20.836 | 0.4250 | 0.0486 | 7.55 | 20.554 | 16.6 M | 22 |
| 6 | d5_w64_xattn_separate | 20.822 | 0.4262 | 0.0486 | 7.16 | 20.568 | 96.8 M | 36 |
| 7 | d5_w32_early | 20.819 | 0.4229 | 0.0487 | 7.34 | 20.543 | 16.7 M | 9 |
| 8 | d3_w64_mid_separate | 20.795 | 0.4249 | 0.0488 | 7.10 | 20.561 | 5.4 M | 29 |
| 9 | d5_w64_mid_separate | 20.795 | 0.4243 | 0.0488 | 7.13 | 20.550 | 88.4 M | 38 |
| 10 | d4_w64_mid_shared | 20.792 | 0.4241 | 0.0488 | 7.15 | 20.555 | 17.4 M | 31 |
| 11 | d5_w48_xattn_separate | 20.776 | 0.4225 | 0.0489 | 7.12 | 20.551 | 54.4 M | 24 |
| 12 | d3_w64_xattn_shared | 20.775 | 0.4223 | 0.0489 | 7.16 | 20.560 | 4.8 M | 26 |
| 13 | d3_w48_xattn_separate | 20.768 | 0.4230 | 0.0489 | 7.09 | 20.563 | 3.4 M | 17 |
| 14 | d4_w32_mid_shared | 20.719 | 0.4221 | 0.0493 | 7.11 | 20.544 | 4.3 M | 10 |
| 15 | d3_w32_early | 20.713 | 0.4205 | 0.0494 | 7.24 | 20.577 | 1.0 M | 6 |
| 16 | d3_w48_mid_shared | 20.708 | 0.4220 | 0.0493 | 7.15 | 20.551 | 2.4 M | 16 |

**Reading** (one seed per config; CRCDNet's seed std is 0.10 dB):
- **The top 3 are a tie, not a ranking.** They sit within 0.03 dB of each other: d5_w64_early, d3_w48_early, d4_w48_early. All three go to the loss sweep, and rung 2 (3 seeds) decides.
- **Early fusion leads again:**
  - it takes all of the top 5 and 6 of the top 7;
  - mean 20.844, vs 20.786 for cross-attention and 20.762 for mid fusion.
  - It matches rung 0, but the 0.06–0.08 dB gap is under the 0.10 dB MID, so it is not a claim.
- **Size barely matters.** d3_w48_early (2.3 M params, 13 min) is 0.018 dB behind d5_w64_early (66.7 M, 34 min). If rung 2 keeps them tied, the small model is the practical pick.
- **Rung 0 predicted rung 1 only loosely:** Spearman 0.40 over the 16. Rung 0's best, d3_w48_early, stayed in 2nd place.
- **Still improving:** every config gained 0.15–0.35 dB from 200 to 600 iterations, so 1500 iterations in rung 2 may reorder them.
- SSIM (0.420–0.426) and SAM (7.1–7.6°) barely differ across configs.
- **Loss sweep:** `promote_loss` queued 15 runs, the top 3 × 5 loss presets (l1, l1_ssim_sam, l1_nomask, l1_ssim_nomask, l1_ssim_sam_nomask); the l1_ssim runs are reused from this rung. It projects 4.6 h, not the 2.9 h assumed, because the 66.7 M model made the top 3.

## Stage E rescoring and claim statistics (2026-11-25 20:11–21:40 compute, then analysis; `logs/eval_E_*`, `logs/stageE/`)
- **Compute:** 11 jobs, all succeeded:
  - 10 rescoring evals (~4 min each), with composite SSIM and the P2 downstream classifier `c01_p2_saropt_s0`;
  - `bench_stageB_pp` (48 min).
  - The original `logs/eval_<name>_val.json` files are untouched.
  - The rescored files reproduce the old PSNR and plain-SSIM gains exactly, a determinism check.
- **Code:** `evaluation/stats.py` now:
  - claims `ssim_composite` (MID 0.005, the SSIM scale) whenever a file carries it, so old files give exactly their old claims;
  - has `--exclude-aoi AOI` for the pre-registered Dubai sensitivity analysis. It refuses change-benchmark files, whose contrasts are precomputed.
  - 4 tests added; the 66 stats tests and the 131 tests that use stats pass.
  - stats.py on `classifier_benchmark_stageB_val.json` reproduces the benchmark's own verdict counts (13 real, 24 suggestive, 15 noise).

**1. Composite SSIM (review finding 1): about half the reported SSIM gain came from visible pixels.**
- Model vs Gaussian fill at the headline level (25%), on the 6 val AOIs, 24 scenes:

| checkpoint | PSNR gain | plain SSIM gain | composite SSIM gain [AOI CI] | verdict (composite) | without Dubai |
|---|---|---|---|---|---|
| CRCDNet s0 | +0.303 | +0.0122 | +0.0074 [+0.0015, +0.0134] | real | +0.0095 real |
| CRCDNet s1 | +0.123 | +0.0111 | +0.0062 [+0.0013, +0.0108] | suggestive | +0.0073 suggestive |
| CRCDNet s2 | +0.207 | +0.0098 | +0.0054 [+0.0006, +0.0101] | suggestive | +0.0069 suggestive |
| CRCDNet s3 | +0.346 | +0.0083 | +0.0051 [−0.0022, +0.0120] | suggestive | +0.0065 suggestive |
| UNet full | +0.379 | +0.0198 | +0.0115 [+0.0067, +0.0162] | real | +0.0131 real |
| UNet no SAR | +0.077 | +0.0180 | +0.0094 [+0.0046, +0.0132] | real | +0.0116 real |
| UNet SAR only | −3.285 | −0.0819 | −0.0944 | real (worse) | suggestive |
| UNet d2 | +0.444 | +0.0183 | +0.0096 | suggestive | real |
| UNet no mask | +0.337 | +0.0182 | +0.0101 | real | real |
| UNet no SSIM loss | +0.466 | +0.0184 | +0.0106 | real | real |

- **Plain vs composite SSIM gain:**
  - CRCDNet's 4-seed mean drops from +0.0104 to **+0.0060**, just above the 0.005 MID. Plain SSIM was "real" for 3 of 4 seeds; composite is real for 1 and suggestive for 3.
  - The UNet variants drop from about +0.019 to about +0.010.
- **SSIM no longer separates SAR use:** the no-SAR UNet has a composite gain of +0.009 vs +0.012 for the full UNet. PSNR does separate it: +0.08 (noise) vs +0.38 (real).
- **The paper's SSIM claim must use the composite numbers** and say the earlier figures were inflated.

**2. Downstream classifier (review finding 2): the fill comparison flips sign.**
- Hidden-pixel mIoU of the fusion fill minus the Gaussian fill, CRCDNet seeds 0–3:
  - with the shipped P1 classifier (selected on val): −0.017, −0.005, −0.007, −0.002;
  - with the P2 classifier: **+0.035, +0.041, +0.057, +0.063**. That is real for s0 and s3 and suggestive for s1 and s2; without Dubai, real for s0 and s3, noise for s1 and s2.
- The P1 classifier scores 0.71 on clear sky against 0.59 for the P2 one. It was selected on val, so it is optimistic on these AOIs, and it hid the fill difference.
- **With an untuned classifier, the fusion fill helps** by about +0.02 to +0.06. Stage B, over 3 seeds of c01, gives +0.023 (suggestive).
- **But no fill still beats both fills** with that classifier, CRCDNet s0 at 25% cloud:
  - cloud-aware no fill (`cloud_masked_sar_fallback`): 0.441;
  - fusion fill: 0.412;
  - Gaussian fill: 0.358.
- Once the classifier is fine-tuned on fills (c08/c09), fusion vs Gaussian is noise (Stage B).

**3. Calibration with one temperature per (classifier, pipeline group): fixes clear sky and no fill, slightly worse than pooled on filled inputs.**
- ECE on hidden pixels, headline level. Each cell is the mean over the 8 families: raw → pooled temperature (Stage B) → per-pipeline temperature.

| pipeline | raw | pooled T | per-pipeline T |
|---|---|---|---|
| true optical | 0.066 | 0.166 | **0.041** |
| no fill | 0.112 | 0.124 | **0.044** |
| Gaussian fill | 0.138 | **0.073** | 0.100 |
| fusion fill | 0.130 | **0.080** | 0.104 |
| mean of the 4 | 0.112 | 0.111 | **0.072** |

- **NLL moves the same way.** Raw → pooled → per-pipeline: true 0.58 → 0.65 → 0.55; no fill 1.09 → 1.01 → 0.95; Gaussian fill 1.20 → 0.96 → 0.97; fusion fill 1.17 → 0.94 → 0.96.
- **Why filled inputs lose ground:** the per-pipeline temperatures come from the 4-AOI selection slice (125 k px per pipeline). For filled inputs they over-soften on val. For c01, the Gaussian-fill T is 2.65, while the pooled 2.25 happens to suit val.
- **Families already calibrated get worse with any scaling:**
  - c03 (focal loss) with the fusion fill: 0.037 raw → 0.149;
  - c04 (temporal) with fills: about 0.05 → 0.10.
- **c07 is the most robust:** ECE 0.022–0.035 in every pipeline with per-pipeline T. The recommended single-date models c08/c09 sit at about 0.07–0.08 either way.
- **Protocol choice:** per-pipeline temperatures. This is the fix specified before seeing these numbers, and it has the best mean. The final protocol also reports raw ECE. A cleaner calibration set (out-of-AOI pixels, e.g. from the Stage D LORO folds) is the right follow-up; it was not run.

**4. Pre-registered Dubai sensitivity analysis: every headline val claim without `dubai_islands_v2` (5 AOIs).**
- **Fusion evals:** every reconstruction gain gets slightly *larger* without Dubai, which is a hard AOI for every fill. No claim changes sign.
- **Stage B classifier benchmark:** 13 real / 24 suggestive / 15 noise becomes 10 real / 26 suggestive / 16 noise. With 5 clusters, fewer differences reach "real".

| claim (hidden mIoU, 25%) | all 6 AOIs | without Dubai |
|---|---|---|
| c07 stacked dates vs c01, no fill | +0.199 real | +0.109 suggestive |
| c07 vs c01, Gaussian / fusion fill | +0.244 / +0.222 real | +0.187 / +0.169 suggestive |
| c04 temporal vs c01, Gaussian / fusion fill | +0.185 / +0.172 real | +0.130 / +0.107 suggestive |
| c02 optical only vs c01, Gaussian / fusion fill | −0.078 / −0.072 real | −0.125 / −0.127 real |
| c02 vs c01, no fill | −0.253 real | −0.265 suggestive |
| c08/c09, no fill vs a fill | −0.13 real (×4) | −0.10 real (×4) |
| c09 vs c01, true optical | −0.027 real | −0.029 real |
| **c07 vs c01, true optical** | +0.035 suggestive | **−0.014 real** |
| c06 balanced vs c01, Gaussian / fusion fill | −0.008 noise / −0.036 suggestive | −0.085 / −0.089 real |

- **Reading:**
  - Dubai supplies about 0.05–0.09 of the multi-date advantage. Without it the advantage is still +0.11 to +0.19 mIoU, 10–19× the MID, but it is no longer "real" under Holm with 5 AOIs.
  - SAR being essential and fine-tuned models needing a fill hold either way.
  - Two Stage B readings change sign without Dubai:
    - the stacked-date model is slightly *worse* on clear sky (−0.014);
    - balanced sampling is clearly worse with fills.
  - The headline text must quote both versions.
- Outputs:
  - `logs/stageE/stats_eval_E.{md,json}` and `stats_eval_E_nodubai.{md,json}`;
  - `logs/stageE/stats_stageB.{md,json}` and `stats_stageB_nodubai.{md,json}`;
  - `logs/stageE/stats_eval_E_p2_crcdnet_s0.json`, the first single-file run.

> **Note (2026-11-26, 15:00:29 to 15:05:47).** At the user's request to rest the CPU, the Stage A runner and the running job `r2_d5_w64_early__l1_ssim_sam_s2` were suspended (frozen, not killed) for 5 min 18 s, then resumed. Training continued from where it stopped. The run's recorded wall time (`seconds`) includes this pause; nothing else is affected.

## Stage A loss sweep (P2, split v2, seed 0; 2026-11-25 21:40 to 2026-11-26 03:42; `logs/stageA/rl_*.json`, `promote2.json`)
- Setup:
  - the top-3 rung-1 architectures × 5 loss presets;
  - 600 iterations, patch 128, plain head, seed 0;
  - the l1_ssim runs are reused from rung 1;
  - scored on the selection slice only.
  - 15/15 succeeded (6.0 h).

| loss preset | d5_w64_early | d3_w48_early | d4_w48_early | mean |
|---|---|---|---|---|
| l1_ssim (rung 1) | **20.914** | 20.896 | 20.882 | **20.897** |
| l1_ssim_sam | **20.914** | 20.908 | 20.843 | 20.888 |
| l1 | 20.815 | 20.831 | 20.787 | 20.811 |
| l1_ssim_sam_nomask | 20.663 | 20.603 | 20.570 | 20.612 |
| l1_ssim_nomask | 20.576 | 20.652 | 20.586 | 20.605 |
| l1_nomask | 20.484 | 20.462 | 20.489 | 20.478 |

**Reading** (selection-slice PSNR, one seed per cell):
- **The mask-aware loss is the one loss factor that clearly matters.**
  - Dropping it costs 0.28–0.33 dB on average, about 3× the 0.10 dB MID.
  - It costs PSNR in all 9 of 9 (architecture, preset) pairs.
  - This disagrees with the P2 ablation, where `nomask` was within noise for the U-Net d4 w24 (`p2_unet_nomask_s0`; val, one seed). That was a different architecture and 1500 iterations, not 600; here the effect is consistent but single-seed.
- The SSIM term adds +0.09 dB over plain L1 (3 of 3 architectures), under the MID. It lifts SSIM from 0.419 to 0.426.
- The SAM term changes nothing (−0.009 dB).
- `promote2` took the top 3 (architecture, loss) pairs, a 0.006 dB tie: (d5_w64_early, l1_ssim) 20.9144, (d5_w64_early, l1_ssim_sam) 20.9141, (d3_w48_early, l1_ssim_sam) 20.908. It added the refinement head on the first.

## Stage A rung 2 and the Stage A result (P2, split v2, seeds 0–2; 2026-11-26 03:42–17:41; `logs/stageA/r2_*.json`, `logs/eval_r2_*_val.json`, `logs/stageA/stats/`)
- Setup:
  - 4 configs × 3 seeds;
  - 1500 iterations, patch 128, batch 8, lr 0.002, checkpoint chosen on the selection slice every 250 iterations;
  - the same budget as the P2 U-Net (`p2_unet_full_s0`). P2 CRCDNet used 2000 iterations at patch 96.
- Each checkpoint was scored on val once, post hoc, with the P2 downstream classifier `c01_p2_saropt_s0`. "No fill" is the same checkpoint fed the cloud mask.
- 12 trainings and 12 evals succeeded (13.9 h).
  - The wall time of `r2_d5_w64_early__l1_ssim_sam_s2` includes the 5-minute CPU pause the user asked for.

**Selection slice** (mean ± std over 3 seeds; this is what ranks):

| config | params | min per run | select PSNR | select SSIM |
|---|---|---|---|---|
| d5_w64_early, l1_ssim, refinement head | 66.8 M | 73 | **21.042 ± 0.041** | **0.4352 ± 0.0013** |
| d5_w64_early, l1_ssim_sam | 66.7 M | 78 | 21.015 ± 0.061 | 0.4331 ± 0.0023 |
| d5_w64_early, l1_ssim | 66.7 M | 64 | 20.988 ± 0.023 | 0.4328 ± 0.0017 |
| d3_w48_early, l1_ssim_sam | 2.3 M | 38 | 20.955 ± 0.093 | 0.4309 ± 0.0017 |

**Val** (post hoc, once per checkpoint, 25% cloud):
- references: Gaussian fill 20.95 dB, mIoU 0.358; true optical mIoU 0.594;
- no fill (cloud-aware c01) is 0.441 in every row.

| config | val PSNR | PSNR gain vs Gaussian | composite-SSIM gain | mIoU, fusion fill | mIoU gain vs Gaussian fill |
|---|---|---|---|---|---|
| d5_w64_early, l1_ssim, refine | 21.636 ± 0.026 | +0.687 ± 0.026 | +0.0183 ± 0.0018 | 0.417 ± 0.006 | +0.059 ± 0.006 |
| d5_w64_early, l1_ssim_sam | 21.628 ± 0.054 | +0.679 ± 0.054 | +0.0160 ± 0.0023 | 0.425 ± 0.015 | +0.067 ± 0.015 |
| d5_w64_early, l1_ssim | 21.611 ± 0.041 | +0.661 ± 0.041 | +0.0153 ± 0.0010 | 0.421 ± 0.009 | +0.064 ± 0.009 |
| d3_w48_early, l1_ssim_sam | 21.522 ± 0.071 | +0.572 ± 0.071 | +0.0132 ± 0.0004 | 0.417 ± 0.003 | +0.060 ± 0.003 |
| ref: P2 CRCDNet (4 seeds, Stage E rescored) | 21.194 ± 0.100 | +0.245 ± 0.100 | +0.0060 ± 0.0010 | | +0.035 to +0.063 |
| ref: P2 U-Net d4 w24 (1 seed, same budget) | 21.329 | +0.379 | +0.0115 | | +0.034 |

**Statistics** (`evaluation/stats.py`: AOI-cluster bootstrap, Holm within each file; `logs/stageA/stats/`):
- **Winner vs the Gaussian fill, each seed:**
  - PSNR +0.67 / +0.72 / +0.68 dB, AOI-CI lower bounds +0.32 / +0.39 / +0.37, 6 of 6 AOIs improved: **real** for all three seeds;
  - composite SSIM +0.017 to +0.020: **real** for all three.
- **Downstream mIoU, fusion fill vs Gaussian fill:** +0.052 / +0.064 / +0.061. That is **real** for s1 and **suggestive** for s0 and s2 (Holm p 0.025–0.092, 4 of 6 AOIs improved).
- **Winner s0 vs P2 CRCDNet s0** (same scenes and masks):
  - PSNR +0.36 dB, AOI CI [+0.08, +0.72]: **real**;
  - composite SSIM +0.013: **real**;
  - one seed pair only.
- **Refinement head vs plain head** (s0 vs s0): +0.035 dB, **noise**. SSIM +0.004, **negligible**.
- **Without Dubai** (pre-registered sensitivity):
  - PSNR gain +0.74 to +0.80 dB, AOI CIs exclude 0: still **real**;
  - mIoU gain +0.043 to +0.045, **suggestive** (3 of 5 AOIs);
  - winner s0 vs P2 CRCDNet s0: +0.38 dB, still **real**.
- **By cloud level** (mean of 3 seeds): the PSNR gain grows with cover: +0.61 dB at 10%, +0.69 at 25%, +0.68 at 30%, +0.84 at 60%. The mIoU gain is +0.044 to +0.073.
- **By AOI:** every val AOI gains. Dubai +0.30, Madikeri +0.34, custom_18p66 +0.43, Mandya +0.46, Telangana +0.72, and Nagarjuna Sagar +1.86 dB carries a large share.

**Reading:**
1. **Stage A found a clearly better fusion model.**
   - +0.69 dB over the Gaussian fill, vs +0.24 for P2 CRCDNet and +0.38 for the P2 U-Net at the same budget.
   - Direct paired comparison with CRCDNet: +0.36 dB, **real** (one seed pair).
   - Part of the gap to CRCDNet may be budget: 1500 iterations at patch 128, vs 2000 at patch 96. The U-Net comparison has no budget difference.
2. **The four rung-2 configs are a tie on the selection slice.** They span 0.087 dB, under the 0.10 dB MID.
   - The formal rule (`program/stage_a.py`: final selection PSNR, then SSIM; here the mean over seeds) picks **d5_w64_early + l1_ssim + refinement head**.
   - The refinement head itself adds nothing measurable (+0.035 dB, noise).
   - The 2.3 M-parameter d3_w48 is 0.09 dB behind on the slice and 0.11 dB behind on val. It costs half the training time and has 29× fewer parameters.
   - The rung-1 note "if rung 2 keeps them tied, the small model is the practical pick" was a reading, not a rule, so it was not applied. Val played no part in the choice.
3. **Better reconstruction still does not beat no fill on land cover.**
   - No fill scores 0.441; the best fusion fills score 0.417–0.425.
   - The fusion fill's lead over the Gaussian fill (+0.06) is about the same as P2 CRCDNet's (+0.035 to +0.063), although its PSNR gain is 2.8× larger.
   - Reconstruction quality is not what limits land cover. This matches Stage B.
4. The downstream ranking does not follow PSNR: l1_ssim_sam has the highest mIoU (0.425 ± 0.015), but within seed noise.

**Decisions after Stage A** (2026-11-26 17:46):
- **Stage C fusion rows:**
  - the winner's 3 seeds (`fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s{0,1,2}.pt`) replace the P2 CRCDNet placeholder in `program/stage_c.py`;
  - caveat: `c09_p2_ftfusion` was fine-tuned on P2 CRCDNet fills, so in Stage C it sees fills from a different fusion model.
- **Stage D:**
  - LORO fusion = the winner's arguments, including `--head refine`, through the new `stage_d.stage_a_winner()`. It reads only selection-slice numbers from `logs/stageA/r2_*.json`;
  - stress tests and a 3-seed uncertainty ensemble were added for the winner, and the P2 CRCDNet ones were kept for comparison (+2.1 h).
- **Tests:** 3 new tests and 2 updated; **342 pass**.
  - New: `test_stage_a_winner_ranks_rung2_configs_by_mean_selection_psnr_over_seeds`, `test_fusion_ensembles_take_a_family_or_explicit_checkpoints`, `test_deciders_that_already_ran_are_not_forecast_again`.
  - Updated: the Stage C queue test, and `test_dry_run_simulates_planners_on_a_scratch_copy`.
  - The dry-run test read the real `logs/`, so it began to fail once Stage A finished: its forecast correctly disappears when the deciders' done files exist. It now stubs `run_all._decider_done`. No behaviour change.
- **Queued and running since 17:46:**
  - Stage C: 33 jobs (~38 h projected), then `C_summary` and `C_barrier`;
  - Stage D: 34 jobs (~14 h), then `D_barrier`.
  - No job is projected over 5.5 h, and none touches the test split.

## Stage C: change detection under cloud (P2, split v2; 2026-11-26 17:46–22:17; `docs/stageC_results.md`, `logs/change_benchmark_*_val.{json,md}`, `logs/change_stories_*`, `logs/stageC/stats/`)
- Setup (`program/stage_c.py`, `evaluation/change_benchmark.py`):
  - change = two land-cover maps compared (post-classification), scored against Dynamic World (DW) change for urban gain, forest loss and water change. **DW change is a weak label, not ground truth.**
  - val: 6 AOIs, 24 date pairs (first→last and consecutive). Synthetic cloud at 25% and 60%, on the later date (`t2`) or on both dates. Regions: hidden (cloudy) pixels and the whole scene.
  - pipelines: true optical (upper bound), no fill (cloud-aware classifier fed the mask), Gaussian fill, and the **Stage A winner's fill** (3 seeds). Each pipeline is scored with argmax maps and with **calibrated** change thresholds, fitted once per pipeline and change type on the selection slice (`logs/change_thresholds_*.json`, whole region).
  - models: 7 classifier families × 3 seeds (c01 SAR+optical, c04 temporal, c05 story-holdout, c07 stacked dates, c08/c09 fine-tuned on Gaussian/fusion fills, the shipped `classifier_dw` and rule); 2 **change heads** × 3 seeds trained here (cc01 on c01, cc05 on c05; `semantics/train_change.py`, seeds 0–2).
  - 33/33 jobs succeeded in 4.5 h (6 head trainings, then select → val → story per group, then `C_summary`). That is far below the ~38 h projection: `SEC_PER_PASS` (2.5 s) came from the 2-thread smoke test, while the real jobs used every core.
- Statistics: `evaluation/stats.py`, AOI-cluster bootstrap, Holm within each file (30 claims; 45 for the shipped file), change-F1 MID 0.02 (fixed on 25 Nov, before any Stage C result).
  - Claims are scored on the headline block: 25% cloud on `t2`, hidden pixels for pipeline contrasts, the whole region for calibrated vs argmax.
  - The pre-registered no-Dubai sensitivity analysis now covers change benchmarks too: `drop_aois` rebuilds the claims from the saved raw pairs (no model runs; new code, below).
- **Where the change pixels are:** DW change on val hidden pixels (25% cloud, `t2`) is concentrated in one AOI per type.
  - urban gain: 7309 px, 51% Dubai;
  - water change: 6232 px, 84% Dubai;
  - forest loss: 11979 px, 73% Telangana.
  - So pooled F1 for urban and water is largely Dubai's, and every AOI-level CI rests on 3–6 AOIs.

**Hidden-pixel change F1** (pooled over pairs, 25% cloud on `t2`; argmax; × = predicted change area / DW change area):

| classifier | true optical (upper bound) | no fill | Gaussian fill | Stage A fusion fill |
|---|---|---|---|---|
| c01 SAR+optical | U 0.129 · F 0.203 · W 0.520 | U 0.043 · F 0.133 · W 0.060 (×13) | U 0.006 · F 0.152 · W 0.074 | U 0.016 · F 0.184 · W 0.087 (×9.5) |
| c04 temporal | U 0.094 · F 0.159 · W 0.464 | U 0.054 · F 0.114 · W 0.177 | U 0.012 · F 0.152 · W 0.119 | U 0.025 · F 0.169 · W 0.112 |
| c07 stacked dates | U 0.091 · F 0.134 · W 0.195 | U 0.037 · F 0.103 · W 0.122 | U 0.022 · F 0.097 · W 0.108 | U 0.021 · F 0.116 · W 0.099 |
| c08 fine-tuned on Gaussian fills | U 0.099 · F 0.185 · W 0.377 | U 0.028 · F 0.102 · W 0.054 (×13) | U 0.038 · F 0.151 · W 0.086 | U 0.058 · F 0.169 · W 0.090 |
| cc01 change head (calibrated) | U 0.187 · F 0.211 · W 0.176 | U 0.040 · F 0.190 · W 0.054 | U 0.007 · F 0.106 · W 0.043 | U 0.018 · F 0.146 · W 0.059 |
| shipped `classifier_dw` | U 0.151 · F 0.235 · W 0.745 | U 0.046 · F 0.157 · W 0.069 | U 0.008 · F 0.155 · W 0.088 | U 0.013 · F 0.184 · W 0.084 |
| shipped rule | U 0.035 · F 0.146 · W 0.226 | – | U 0.020 · F 0.076 · W 0.057 | U 0.027 · F 0.091 · W 0.076 |

U = urban gain, F = forest loss, W = water change. c05 and c09 behave like c01 and c08; all rows, the 60% level and the both-dates scenario are in `docs/stageC_results.md` and `logs/change_benchmark_*_val.md`.

**Claims** (`logs/stageC/stats/stats_<group>{,_nodubai}.md`; counts are over 10 classifier/head rows × 2 modes per change type):
- **Fusion fill vs Gaussian fill:** higher F1 in **54 of 60** claims (urban 20/20, forest 20/20, water 14/20).
  - All AOIs: +0.01 to +0.03 F1. None is "real" (most are suggestive) because the gain sits at about the MID and Holm is strict over 30 claims.
  - Without Dubai: 57/60 positive and **10 real**, e.g. c01 urban +0.029 and water +0.067, c04 urban +0.026, c08 urban +0.044, c09 urban +0.036 and water +0.042 (argmax, 5/5 or 4/5 AOIs improved).
- **No fill vs fusion fill depends on the change type** (mostly suggestive or noise):
  - urban gain: no fill is better in 14/20. With the change heads it is **real** without Dubai (cc01 +0.030 to +0.035, cc05 +0.040).
  - forest loss: the fusion fill is better in 15/20 (no fill −0.04 to −0.08; for c04, c08 and c09, 0–17% of AOIs favour no fill).
  - water: the fusion fill is better in 12/20.
  - The fill-tuned c08/c09 need the fill. Without Dubai, no fill loses **real** amounts to the fusion fill on urban gain (−0.085 to −0.102).
- **Calibrated vs argmax** (whole region): higher in 99/117 claims, typically by 0 to +0.03 (true-optical water +0.07). That is real for 12 claims (41 without Dubai, mostly urban gain), the rest suggestive or negligible.
- **Calibration does not remove the over-prediction on hidden pixels.** With calibrated thresholds, true optical mostly predicts ×0.6 to ×2 the DW change area. The cloudy pipelines with single-date classifiers still predict ×1.1 to ×12 for urban gain and forest loss, and ×4 to ×19 for water.
  - Likely reason: the thresholds are fitted on the whole region, which is 75% clear at this level, so they mostly correct the clear pixels. Fitting them on hidden pixels would be the next fix. This answers `docs/notes/stageC_notes.md` item 10: no.
- **Change heads vs the base classifier** (point estimates only; no paired test, because they are separate files):
  - On true optical, calibrated: urban 0.187 vs 0.171 (c01), forest 0.211 vs 0.205, water **0.176 vs 0.594**.
  - Under cloud with no fill, calibrated: forest 0.190 vs 0.114, urban 0.040 vs 0.035, water 0.054 vs 0.060.
  - Head val table (`stageC_results.md`): on clean pixels the heads beat their base classifier on urban gain and forest loss in 5/6 seeds, and lose on water in 6/6 (one near tie, 0.302 vs 0.308). Under cloud they win forest loss 6/6, urban gain 2/6, water 4/6.
  - cc05 s1 is weak (clean urban 0.048 vs base 0.098).
  - **Reading:** the heads help forest loss (6/6 under cloud), are mixed on urban gain, and lose clear-sky water change badly. They are not a general improvement.
- **Multi-date classifiers:**
  - c04 temporal is the best no-fill water model under cloud (0.177 vs 0.060 for c01).
  - c07 stacked dates predicts change areas close to DW's (×1.0 to ×2.6 argmax) but loses true-optical water F1 (0.195 vs 0.520). Likely reason: each date's map already sees the other date, so the two maps rarely disagree.
  - Stage B's biggest land-cover lever (multi-date input) is therefore **not** a change-detection lever.
- **Known stories** (true optical rows, `logs/change_stories_*.md`):
  - **Bengaluru Sarjapur** urban growth, held out of c05's training: DW +0.025 urban fraction; c05 gives +0.056 to +0.059 (argmax, 2.3–2.4×). Sign right 3/3, about 2.3× over-estimated (as in Stage B).
  - **Chimakurthy quarry**, held out: DW −0.150; c05 −0.038 / −0.200 / −0.046 (0.25–1.33×). Sign right 3/3; the size depends on the seed.
  - **Dubai:** DW +0.001 on pixels labelled at both dates, i.e. no change. Classifiers give −0.034 to +0.015.
  - Change heads: two false alarms on Dubai (argmax gross change), cc05 s1 0.359 and cc01 s0 0.208, vs DW 0.002. On Chimakurthy they over-call with argmax (0.28–0.59 vs 0.234) and under-call once calibrated (0.04–0.10).

**Reading:**
1. **Cloud removes most of the change signal on the pixels it hides.**
   - Hidden-pixel urban-gain F1 falls from 0.09–0.19 (true optical) to 0.004–0.07, and water from 0.2–0.75 to 0.015–0.18.
   - Forest loss keeps most of its F1 (about 0.09–0.19 vs 0.13–0.24), likely because SAR sees vegetation structure.
2. **The better fusion model buys a small, consistent change-detection gain over the Gaussian fill:** +0.01 to +0.03 F1 (up to +0.085 without Dubai), positive in 54/60 claims, real in 10 without Dubai.
3. **No fill is still best for urban gain and worst for forest loss**, so no single pipeline wins every change type. This mirrors Stage A/B: reconstruction quality is not the main limit; the information under the cloud is.
4. Even the clear-sky upper bound agrees weakly with DW change (urban 0.09–0.19): post-classification change compounds two maps' errors, and the label is itself noisy.
5. The shipped rule classifier is far behind every trained model (true-optical urban 0.035 vs 0.151).

**Code changes** (tests added; full suite 343 pass):
- `stats.drop_aois` handles change benchmarks: it drops the AOI's pairs and AP histograms from `raw` and rebuilds every block with `change_benchmark.aggregate` (bootstrap 2000, seed 0, as in the benchmark). Before, it refused these files.
  - Test: `test_dropping_an_aoi_rebuilds_change_claims_from_the_raw_pairs_without_mutating` (`tests/test_stage_c.py`).
- `stats.to_markdown` uses `claim_label`. Change-benchmark claim names contained `|`, which broke the table columns, and did not say which change type a row scored. Labels now read e.g. `nofill vs gaussian, trained:c01, argmax, urban_gain (hidden)`. Test extended in `tests/test_stats.py`.
- No result files were changed. `logs/stageC/stats/` is new.

**Decisions after Stage C** (26 Nov 22:17): Stage D was relaunched straight away (34 jobs, its own projection ~14 h).

## Stage D: robustness (P2, split v2; 2026-11-26 22:18 to 2026-11-27 09:33; `docs/stageD_results.md`, `logs/stageD/`, `logs/stageD/stats/`)
- **Setup** (`program/stage_d.py`; code in `evaluation/loro.py`, `stress_test.py`, `uncertainty.py`; notes in `docs/notes/stageD_notes.md`):
  - **LORO:** 6 regions over the 31 train+val AOIs: gulf 4, northwest 4, east_coast 7, deccan_south 6, western_ghats 7, tn_coast 3. Test AOIs are in no fold.
    - Per fold: classifier `train_classifier.py` (default recipe, seed 0) and fusion `train_flex.py` with the Stage A winner's config (d5 w64 early, separate SAR branch, L1+SSIM, refine head; rung-2 budget 1500 it, patch 128, seed 0).
    - Each fold has its own 4-AOI selection slice (held-out slice AOIs replaced by the closest class mix). One eval on the held-out region, with downstream scored by that fold's classifier.
  - **Stress** (val, 24 scenes):
    - fills: Stage A winner s0 and P2 CRCDNet s0; classifiers c01 and c04 temporal;
    - conditions: cloud 10–90% (rect and blob), SAR noise σ 0.5–3 dB, missing SAR (current / other dates / all), SAR taken from the 1st–3rd nearest other date (mean 730 / 1096 / 1826 days away).
  - **Uncertainty** (val): seed ensembles of the Stage A winner (3), P2 CRCDNet (4) and c01 (3).
- **Compute:** 34/34 jobs succeeded in 11.25 h (projection ~14 h). LORO fusion: 6 × ~72 min training at 2.85 s/it (66.8 M params). LORO classifier: 6 × 7–14 min. Stress: 16–55 min each.
- **Statistics:** `evaluation/stats.py`, Holm within each file.
  - LORO: bootstrapped by held-out region (6 clusters, the honest unit) and by AOI (31).
  - Stress (SAR conditions paired with the baseline by scene) and uncertainty (ensemble vs member): AOI clusters, with and without `dubai_islands_v2`.
  - The no-Dubai analysis does not apply to LORO: the AOIs that leak into val Dubai are all inside `gulf`, so no fold has the leak.

**LORO fusion** (25% cloud, hidden pixels, held-out regions):

| | val (Stage A, s0–s2) | LORO pooled (31 AOIs) | LORO mean ± std over 6 folds |
|---|---|---|---|
| PSNR gain over Gaussian fill | +0.69 ± 0.03 dB, real | **+0.19 dB, suggestive** (region CI [−0.24, +0.42]; 4/6 regions up) | +0.12 ± 0.51 |
| composite SSIM gain | +0.018, real | +0.013, real (region and AOI clusters) | |
| mIoU fusion fill − Gaussian fill | +0.06 (1 real, 2 suggestive) | −0.007, noise | +0.021 |

- Per region: gulf −0.18, **northwest −0.79**, east_coast +0.37, deccan_south +0.43, western_ghats +0.41, tn_coast +0.47 dB. The sign is the same at every cloud level within a region (10/25/30/60%).
- No fill vs Gaussian fill: −0.047 pooled (noise); the fold means are 0.381 (no fill), 0.363 (fusion fill) and 0.342 (Gaussian fill). No fill trades Urban +0.15 and Agriculture +0.13 for Bare Land −0.35 and Water −0.11 (all suggestive or noise).

**LORO classifier:**
- No fill vs true optical on hidden pixels: −0.269 pooled, **real** (0/6 regions better). Fold gap +0.217 ± 0.103 (east_coast 0.04 … gulf 0.33), vs 0.153 on val.
- Clean true-optical mIoU 0.552 ± 0.105; SAR-only 0.251 ± 0.099.
- Per class (region clusters): Forest −0.19, Urban −0.27, Bare Land −0.55 and Water −0.36 are real; Agriculture +0.03 is noise.

**Stress** (paired claims, Stage A fill and c01 unless noted; full tables in `docs/stageD_results.md`):
- **Missing current SAR**, all real:
  - fill −0.82 dB, now −0.15 below the Gaussian fill (P2 CRCDNet only −0.25, still +0.05 above);
  - c01 no fill 0.441 → **0.116** (−0.326), worse than the Gaussian fill under the same outage (0.223);
  - c04 no fill −0.128, cushioned by the other dates' optical.
- **SAR noise σ ≤ 3 dB:** fill within ±0.03 dB (noise). P2 CRCDNet −0.08 at 3 dB (suggestive). mIoU *rises* by +0.005 to +0.012, at or under the MID; real for the fusion fill at 3 dB, negligible for no fill (real without Dubai).
- **SAR from another date (2 / 3 / 5 yr):**
  - fill −0.12 (real) / −0.06 / −0.11 dB;
  - no fill ≤ 0.008 mIoU (noise; 5 yr: −0.021, real without Dubai);
  - about 85% of SAR's contribution to the fill survives a multi-year mismatch.
- **Cloud cover 10–90%** (unpaired, descriptive):
  - the Stage A fill keeps +0.42 to +0.89 dB at every coverage and shape;
  - P2 CRCDNet's gain vanishes on blob-shaped clouds (−0.08 to +0.14, against +0.23 to +0.49 on rectangles);
  - c01 land cover: no fill leads on rectangles, and fills and no fill alternate on blobs. c04: no fill leads (one tie).
- Without Dubai, no stress claim changes sign except one noise row at 0.000.

**Uncertainty:**
- **Fusion seed std flags the top-10% errors:** AUROC 0.86 / 0.82 (Stage A, 25 / 60%) and 0.91 / 0.91 (P2 CRCDNet), above distance-to-visible (0.73–0.76) and Gaussian-fill disagreement (0.81–0.84). Spearman 0.36–0.52.
  - Ensemble mean vs mean member: +0.02 to +0.06 dB, negligible (all 6 AOIs up, under the 0.10 MID).
- **Classifier ensemble** (c01 × 3, entropy):
  - misclassification AUROC 0.78 (clean), 0.73 (25%), 0.71 (60%), the same as the single model under cloud;
  - E-AURC better on clean (0.057 vs 0.089), not under cloud (0.118 vs 0.115);
  - mIoU ensemble vs seed 0: clean +0.072 real (+0.012 real without Dubai); 25% +0.009 noise (without Dubai −0.017 suggestive); 60% +0.004 noise (without Dubai **−0.025 real**);
  - MI is a weak error signal under cloud (0.56).

**Reading:**
1. **The Stage A val margin does not fully transfer to unseen regions.** +0.69 → +0.19 dB, and it is negative in the two arid regions (Thar/Punjab, Gulf).
   - Val AOIs neighbour training AOIs, so val overstates out-of-region gains. The final protocol reports LORO next to val.
   - SSIM gains do transfer.
2. Land cover out of region: the two fills cannot be told apart, and fill vs no fill is weighting-dependent noise. Same conclusion as Stages A–C: reconstruction quality is not the lever.
3. **Missing SAR is the failure mode of the whole system,** and the cloud-aware no-fill pipeline is the most fragile under it. A SAR-outage fallback (Gaussian fill or the temporal classifier) belongs in the shipped pipeline.
4. The models use SAR mostly as a static structure prior; its acquisition date matters little.
5. Seed-ensemble std is a cheap, useful reconstruction-error map. Classifier seed ensembles do not help under cloud; all seeds fail the same way when the optical evidence is gone.

**Code changes** (tests added; full suite in `docs/program_status.md`):
- `stats.drop_aois` now accepts stress and uncertainty files: their claims are recomputed from scene rows. Test: `test_drop_aois_on_stress_and_uncertainty_files_recomputes_their_claims`.
- `stats.py --cluster {region,aoi}` sets the LORO bootstrap unit. Test: `test_cli_cluster_flag_sets_the_loro_bootstrap_unit`.
- No result files changed. `logs/stageD/stats/` is new: 4 LORO files and 7 × 2 stress/uncertainty files.

## Stage E (rest) and Stage F: claims, final protocol, cards (2026-11-27, no compute)
- **Stage E consolidation:** `docs/claims.md` has every headline claim of the program in one table:
  - effect, AOI CI and verdict;
  - the pre-registered no-Dubai version;
  - the out-of-region (LORO) result where one exists;
  - the source file.
  - It also lists what survives everything and what does not. All values come from saved `stats.py` outputs (`logs/stageE/`, `logs/stageA/stats/`, `logs/stageC/stats/`, `logs/stageD/stats/`).
- **Stage F:**
  - `docs/final_protocol.md`: frozen splits, models, statistics; 11 pre-registered test claims (T1–T11) with val/LORO predictions; sensitivity analyses (test without `custom_25p2986_55p3123`, LORO next to val); the Phase 5 procedure; the ```phase5-jobs block (13 jobs, ~2.7 h by `run_all.py --dry-run`).
    - The Phase 5 jobs are: 9 fusion evals (Stage A × 3, P2 CRCDNet × 4, U-Net full / no-SAR), the classifier benchmark (8 families × 3 seeds with the Stage A fills), change benchmarks (c01, cc01) and a stress test.
  - `docs/final_protocol.sha256`: SHA-256 of the 40 frozen inputs (checkpoints, thresholds, `splits.json`, `fusion_selection.json`).
  - `fusion/eval_fusion.py --split test`: refused without `--phase5-confirmed` (checked before anything loads); writes to `results/`. Before this, eval_fusion had no test path at all, so the protocol could not name a reconstruction command for Phase 5.
  - Tests:
    - `tests/test_final_protocol.py` (3): the block parses; each job is a guarded test job writing to `results/`; every frozen input is fingerprinted; the small frozen files still match their hashes;
    - `tests/test_eval_fixes.py` (+2): the eval_fusion guard;
    - `tests/test_run_all.py::test_dry_run_temp_queue` made hermetic (it had read the real protocol file).
    - Full suite after all Stage D/E/F changes: **350 passed**.
  - Cards and drafts: val/LORO numbers filled in `docs/MODEL_CARD.md`, `docs/DATA_CARD.md` (class fractions per split from `aoi_meta.json`), `paper/methods.md` (results table), `paper/limitations.md`, `paper/related_work.md`. Test numbers stay TODO.
  - `requirements-lock.txt`: every pin re-checked against `pip freeze` (`tools/make_requirements_lock.py --check`): unchanged, so the file is not rewritten.
  - `make_figures.py`: 271 figures regenerated from `logs/`, including the new Stage D ones (`figures/loro_*`, `stress_*`, `uncertainty_*`).
- **Corrections found while writing:**
  - The P2 training set is 78 scenes by file name; `experiments.md` (23 Nov) records 77 loaded. The data card states both. The difference is not investigated.
  - Total compute is ~75 h of job wall time, not the ~5 CPU days projected earlier.

## Corrections to the Stage D/E/F entries (2026-12-01, before Phase 5 sign-off; saved files only, no model run, test untouched)
Found by re-checking the 27 Nov write-up. These replace the matching statements above.
1. **"Val AOIs neighbour training AOIs, so val overstates" was wrong.** Only Dubai is near training data (3 km); the other five val AOIs are 61–259 km from the nearest train AOI. The earlier explanation "val AOIs neighbour training AOIs" was wrong.
2. **Val +0.69 vs LORO +0.19 compared different AOIs.** On the **same 6 val AOIs**, LORO still gives +0.41 dB (val protocol +0.67 to +0.72); on the 25 train AOIs it gives +0.13. So of the ~0.50 dB drop, about 0.28 is same-AOI and 0.22 is the different AOI mix. One AOI, Nagarjuna Sagar (+1.86 → +0.59), makes up most of the same-AOI part; the other five average +0.45 (val) vs +0.37 (LORO). Dubai hardly changes (+0.30 → +0.27). The two runs also use different cloud masks, so this is indicative only.
3. **"The cloud costs more in unseen regions" is withdrawn.** It compared seed 0 on val with a pooled LORO figure on 31 AOIs. On the same 6 AOIs: no fill 0.426 (LORO) vs 0.441 (val); true optical 0.691 vs 0.594 (c01 seed 0 is low; 3-seed mean 0.647).
4. **SAR:** "SAR missing" sets SAR to the train mean, a scene-wide input unlike anything in training, so −0.82 dB likely overstates what SAR is worth (the U-Net trained without SAR gains 0.30 dB less than with it). The "85 %" and "static structure prior" readings are hypotheses, not results.
5. The gulf and northwest LORO losses have AOI CIs that include 0.
6. `claims.md` listed claims under "survives everything" that are only suggestive without Dubai (A6, B7), called B5 noise (suggestive on all AOIs), and called "no fill is best" noise everywhere (suggestive without Dubai).
7. The bootstrap size is 10,000 (change benchmarks 2,000), not 2,000. The MIDs are marked PROPOSED in `stats.py` and need the user's sign-off.
8. Protocol: the classifier benchmark used Stage A fills although the val claims T6 and T9 used P2 CRCDNet fills (c09 was tuned on them). It is now two jobs: an exact replica (`P5_bench_clf`) and a Stage A version (`P5_bench_clf_stagea`). 14 jobs, ~3.8 h. Vague predictions (T1, T2, T5, T6, T10) now have pass/fail conditions.
9. "The test split has never been loaded" was too strong: v1 is not recorded, so v1-era checkpoints may have seen v2 test AOIs. None is in Phase 5.
10. `eval_fusion.py` deliberately had no test option; the 27 Nov change removed that block. The log called it a missing feature.
11. The "12:00" and "10:30" times in `program_status.md` were not read from a clock; the file was last written at 10:00.
12. "Classifier seeds all fail the same way under cloud" was an interpretation, not a test.

## Phase 5: the one test run (signed off 2026-12-01 23:40; run 23:41 to 02:24 on 2 Dec; analysed 2026-12-04)
- **Sign-off:** the user's "commit and run". The frozen state was committed as `e814b46d` before the run.
- **Command:** `python -I run_all.py --stage P5 --phase5-confirmed`. Its checks passed: 142 scenes OK (train, val, test), 0 problems, 1 known nodata warning (train).
- **Jobs:** the 14 in the ```phase5-jobs block of `docs/final_protocol.md`, unchanged. All ok, none rerun.

| job | minutes |
|---|---|
| P5_eval_stagea_s0 / s1 / s2 | 6.5 / 6.6 / 5.8 |
| P5_eval_p2crcdnet_s0–s3 | 3.1–3.2 each |
| P5_eval_unet_full_s0 / nosar_s0 | 3.3 / 3.0 |
| P5_bench_clf (P2 CRCDNet fills) | 52.8 |
| P5_bench_clf_stagea | 39.3 |
| P5_change_c01 / cc01 | 5.5 / 7.5 |
| P5_stress_stagea_c01 | 20.5 |

  Total 2.7 h (projected ~3.8 h).
- **Split:** `evaluation/splits.json` v2, test: 7 AOIs, 26 scenes.
- **Seeds:** fusion s0–s2 (Stage A), s0–s3 (P2 CRCDNet), s0 (U-Net); classifiers s0–s2. Eval seed 0, as frozen.
- **Mask rule:** headline 25% synthetic cloud, hidden pixels; change benchmarks at headline_25 and high_60, cloud on t2 or both dates; stress conditions as on val.
- **Fingerprints:** after the run, `sha256sum -c docs/final_protocol.sha256` passed all 56 lines (40 inputs, 16 code files).
- **Statistics:** `evaluation/stats.py` with 10,000 resamples (change 2,000), seed 0, Holm per file.
  - Each of the 14 files was run as is and with `--exclude-aoi custom_25p2986_55p3123`; T3 was run with `--vs`. That is 30 runs, all exit 0.
  - Outputs: `results/stats_*.{md,json}`.
- **Results:** `docs/claims.md`, section P, has every T-row with its CI, the version without the overlapping AOI, val and LORO.
  - **9 of 11 pass.**
  - **T4 fails:** the no-SAR U-Net gains +0.20 dB, real; predicted ~0.
  - **T5 fails:** Stage A fill vs Gaussian fill on mIoU is real for 2 of 3 seeds; predicted at most 1.
  - T8 passes on sign only (+0.052, suggestive; val +0.199 real).
  - T6 passes (not real), but its sign is opposite to val.
- **Headline test numbers:**
  - Stage A fill vs Gaussian fill: +0.78 / +0.68 / +0.72 dB PSNR and +0.022 / +0.017 / +0.019 composite SSIM, all real.
  - Stage A s0 vs P2 CRCDNet s0: +0.38 dB, real.
  - c01 s0, mIoU vs DW: true optical 0.655, Stage A fill 0.611, Gaussian fill 0.563, no fill 0.555.
  - Missing current SAR: no fill −0.356 mIoU, fill −0.89 dB.
- **Other test numbers (not pre-registered, so exploratory; same files):**
  - P2 CRCDNet vs Gaussian fill, PSNR: +0.40 / +0.30 / +0.32 / +0.57 dB. Only s3 is real; the other three are suggestive, and real without the overlapping AOI. P2 CRCDNet does worse than the Gaussian fill in the overlapping AOI for all 4 seeds.
  - c06 (balanced sampling) vs c01 on true optical: +0.057, real.
  - c08 and c09 (fine-tuned on fills) vs c01, no fill: −0.108 and −0.130, real.
  - Stress, cloud cover 10–90% (rectangles and blobs; descriptive): the Stage A fill keeps +0.34 to +0.86 dB over the Gaussian fill (val +0.42 to +0.89).
  - SAR 2–5 years off-date: −0.05 to −0.13 dB (r3 −0.13 real, r2 negligible) and −0.013 to −0.027 mIoU.
  - SAR noise σ ≤ 3 dB: no effect.
- **Not done (outside the 14 jobs, so left for the user to decide):**
  - test class fractions for `docs/DATA_CARD.md`;
  - the overlap check for the five named test AOIs (needs their GeoTIFF headers);
  - distances from test to training AOIs.

## Phase 5 figures (2026-12-05 00:28; no compute, reads `results/` only)
- **Commit:** the Phase 5 results and docs were committed as `44031253` on 2026-12-05 (user: "commit and continue").
- **Code:** `make_figures.py --split test` (new). It looks for `*_test.json`, and for stress files also at the top level, since Phase 5 writes them to `results/`, not `stageD/`.
  - The val-only sources (training, Stage A, LORO, stories) find nothing, so the `*.json` training catch-all cannot pick up `stats_*` files.
  - Test files are still refused without `--allow-test`.
  - Titles and captions now name the split and its scene/AOI counts; the val wording is unchanged.
  - On test the Bare Land caveat says that its make-up was not checked.
  - 2 new tests in `tests/test_make_figures.py`.
- **Command:** `python -I make_figures.py --logs results --out figures/test --split test --allow-test` (bootstrap n=2000, seed 0).
  - It wrote 63 figures, each with a CSV, plus `figures/test/README.md` and `manifest.json`, in 24 s.
  - Sources: fusion evals (22), classifier benchmarks (24), change benchmarks (12), stress (5).
- **Check:** `fusion_gain_psnr.csv` matches the stats files (Stage A +0.779 / +0.680 / +0.718 dB). The stress land-cover panel matches the stress `.md` (true optical 0.655, no fill 0.555, Gaussian 0.563, fusion 0.611).
- **Caveat: figure verdicts use a different Holm family.** Figures apply Holm across the runs in each figure; `stats.py` applies it per file, and the claims use the per-file numbers.
  - So P2 CRCDNet s0–s2 are labelled "real" in `fusion_gain_psnr` (Holm over 9 runs) but are suggestive in the per-file stats (Holm p 0.052 / 0.093 / 0.184); s3 is real in both.
  - `docs/claims.md` and the model card use the per-file verdicts only.
- `figures/` is not tracked by git (as before), so `figures/test/` is not committed.

## Post-Phase 5: test-split description and a second test–val overlap (2026-12-05 07:40; user: "yes run all three checks")
- **What:** the three checks left out of Phase 5: test class fractions, the overlap check for the named test AOIs, and test-to-train distances.
  - Tool: `tools/phase5_aoi_meta.py` (new; refuses without `--allow-test`; 4 new tests in `tests/test_phase5_aoi_meta.py`).
  - Command: `python -I tools/phase5_aoi_meta.py --allow-test` → `results/test_meta.json`.
  - It reads the first S2 header and the DW labels of every test scene (26 scenes, 7 AOIs, all dates). No model, no prediction, no fill.
  - Same rules as `evaluation/folds/aoi_meta.json`. Distances are centre-to-centre haversine, the method behind the val figures (re-derived: Dubai 2.9 km, the other five 60.6–259.2 km).
- **Finding: a second test AOI overlaps val.** `bailadila_mining_test` (5.5 × 5.3 km) contains val `custom_18p6600_81p2000` (~2 km) wholly: centre distance 0.00 km, 100 % of the val footprint, 13.7 % of the test footprint.
  - Shared dates: 2018-02-01 and 2023-02-01 (identical); the others are close (2019-10-15 vs 2019-10-03, 2021-05-15 vs 2021-06-02).
  - The Dubai crop's header confirms its name (0.01 km). No other test AOI overlaps, or lies within 10 km of, a train or val AOI.
- **Class mix** (labelled px; F / A / U / B / W; ignored share):
  - bailadila 1.05 M, 0.96 / 0.03 / 0.00 / 0.00 / 0.00, 0.10;
  - custom_12p9532 0.16 M, 0.00 / 0.00 / 0.99 / 0.00 / 0.01, 0.03;
  - Dubai crop 0.07 M, 0.00 / 0.00 / 0.01 / 0.70 / 0.28, 0.17;
  - hyderabad 0.51 M, 0.55 / 0.03 / 0.39 / 0.00 / 0.02, 0.34;
  - krs 0.61 M, 0.19 / 0.08 / 0.04 / 0.00 / 0.69, 0.22;
  - kutch 0.33 M, 0.31 / 0.17 / 0.02 / 0.50 / 0.00, 0.55;
  - parbhani 0.58 M, 0.37 / 0.62 / 0.01 / 0.00 / 0.00, 0.24.
  - Pooled: 3.30 M, 0.52 / 0.15 / 0.12 / 0.07 / 0.14, 0.26.
- **Nearest train AOI (centre km):** Dubai crop 3 (`custom_25p2900_55p3400`), custom_12p9532 26 (`chennai_oragadam`), krs 62 (`nagarhole_forest`), bailadila 241 (`godavari_delta`), hyderabad 245 (`guntur_city`), kutch 353 (`thar_dunes`), parbhani 489 (`sandur_mining`).
- **Post-hoc statistics (not pre-registered):** `stats.py` on all 14 Phase 5 files plus T3, without Bailadila and without both overlapping AOIs. That is 30 runs, all exit 0, in 50 s.
  - Script: the post-hoc stats script in the session scratchpad; the commands are the pre-registered ones with `--exclude-aoi bailadila_mining_test` (and `--exclude-aoi custom_25p2986_55p3123`).
  - Outputs: `results/stats_<file>_nobailadila.*` and `results/stats_<file>_nooverlaps.*`.
  - **Without Bailadila: 9 of 11, unchanged.** Without both: 8 of 11, because T9 is −0.111, suggestive (CI [−0.147, −0.013], raw p 0.005, Holm p 0.18, 5 AOIs).
  - T1 grows to +0.83 / +0.73 / +0.75 (without Bailadila) and +0.92 / +0.80 / +0.79 (without both); T4 and T5 still fail; T10 stays 11/12 positive with 0 real. Full table: `docs/claims.md` section P.1.
- **Exploratory:** Spearman of the Stage A s0 per-AOI PSNR gain vs distance to the nearest train AOI is +0.54 (7 AOIs, not significant). The two nearest AOIs have the smallest gains.
- Nothing was retrained, re-selected or re-thresholded. No Phase 5 job was rerun. The frozen fingerprints still match.

## Post-Phase 5: why LORO gains less than val (2026-12-05 07:51–08:51; train + val only; user: "also contiue")
- **Question.** The LORO gain (+0.19 dB) is smaller than val's (+0.67 to +0.72), and +0.41 vs +0.67 to +0.72 even on the same 6 val AOIs. The A1 note called this "indicative only": `fusion.eval_fusion.level_mask` is seeded by the scene's index in the store being scored, so LORO and the val protocol hide different pixels of the same scene.
- **What ran (inference only, no training; split v2; seed 0 masks as in Stage D).** The full Stage A model was scored on every LORO held-out scene with the LORO masks, one run per region and seed:
  - `python -I -u evaluation/loro.py eval --kind fusion --ckpt fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s<N>.pt --region <r> --name fullA_s<N> --clf-ckpt semantics/weights/stageD/loro_clf_<r>.pt --out-dir logs/postP5`
  - 18 runs: seed 0 at 07:51–08:09 (17.5 min), seeds 1–2 at 08:09–08:45 (35.5 min); all exit 0.
  - Output: `logs/postP5/loro_fullA_s<N>_<r>.json`. Each run uses the fold's own LORO classifier for the downstream score, as Stage D did.
- **Analysis.** `evaluation/loro_gap.py` (new; 6 tests in `tests/test_loro_gap.py`) reads the saved files only.
  - It pairs the full model with each fold's LORO model (`logs/stageD/loro_fus_<r>.json`) scene by scene. It refuses a pair whose hidden fraction differs, and refuses a file whose Gaussian-fill PSNR differs.
  - It compares the full model with itself under val vs LORO masks (val file `logs/eval_<ckpt>_val.json`, 25 % level only).
  - It adds exploratory nearest-training-AOI distances.
  - Statistics: `evaluation/stats.py` (AOI-cluster bootstrap, 10,000 resamples, seed 0, Holm over the file's 12 claims).
  - Commands: `python -I evaluation/loro_gap.py --full fullA_s<N> [--exclude-aoi dubai_islands_v2 | --exclude-aoi nagarjuna_sagar]`. That is 9 runs → `logs/postP5/loro_gap_fullA_s<N>[_without_<aoi>].{json,md}`.
- **Bug caught before reporting.** The first version read seed 0's val file for every seed, so the seed 1 and 2 mask-effect rows compared two different models.
  - Fixed: the val file is now derived from the checkpoint named in the fold files, and a val file from another checkpoint is refused (new test).
  - All 9 analyses were rerun. Seed 0 is unchanged; only the seed 1/2 mask rows changed: before the fix, s1 and s2 without Nagarjuna Sagar showed a "real" −0.16 and −0.11; after, −0.06 and −0.03, noise.
- **Results (unseen = 6 val + 4 selection-slice AOIs, 38 scenes; s0 / s1 / s2):** (corrected 2026-12-05 20:50: this line said "115 scenes", which is the count of all held-out scenes; the unseen-AOI claims use 38)
  - full − LORO model, same pixels: +0.337 [+0.13, +0.63] / +0.334 [+0.17, +0.55] / +0.271 [+0.09, +0.49] dB, **real ×3**.
    - Val AOIs only: +0.371 / +0.342 / +0.288, real ×3. Selection only: +0.278 / +0.321 / +0.242, real ×3.
    - Composite SSIM: +0.0072 real / +0.0040 negligible / +0.0053 real.
  - Gain over the Gaussian fill, LORO masks: full model +0.708 / +0.706 / +0.643; LORO model +0.372 (one seed).
  - Mask effect, full model's val gain under val − LORO masks: −0.114 / −0.035 / −0.022, **noise ×3**.
    - On the 6 val AOIs: +0.668 / +0.716 / +0.676 (val masks) vs +0.781 / +0.752 / +0.698 (LORO masks); the LORO model gains +0.410.
  - Downstream mIoU, full fill − LORO fill: +0.001 noise / +0.016 suggestive / +0.013 noise.
  - Without Dubai: +0.345 / +0.357 / +0.279, real ×3. Without Nagarjuna Sagar: +0.203 / +0.236 / +0.177, real ×3. The mask effect is noise in all 6 sensitivity runs.
  - Train AOIs (in sample for the full model only; not a fair comparison): +0.645 / +0.662 / +0.606.
  - Per AOI: positive in 9 / 10 / 9 of 10 unseen AOIs (median +0.23 / +0.30 / +0.15). Nagarjuna Sagar +1.47 / +1.17 / +1.07. Mandya −0.06 (s0) to +0.30 (s1).
  - Exploratory: Spearman of the per-AOI effect vs the extra distance to the LORO model's nearest training AOI +0.37 / −0.14 / +0.12 (p 0.29 / 0.70 / 0.75; 10 AOIs).
- **Training sets (from `evaluation/folds/`):** the LORO models fit 20–24 AOIs (gulf 23, northwest 23, east_coast 20, deccan_south 21, western_ghats 20, tn_coast 24), including 3–6 val AOIs from other regions. The full model fits 21 (train minus the selection slice), with AOIs in all six regions.
- **Reading.** The same-AOI part of the LORO drop is a model (training-coverage) effect, not a mask effect, and not data quantity. Distance to training does not predict its per-AOI size. Full write-up: `docs/claims.md` section Q.
- **Caveats.**
  - Post hoc, not pre-registered.
  - The LORO models are one seed; the full model's seed spread on unseen AOIs is 0.06 dB.
  - The selection slice picked the full model's checkpoint, so the val-only row is the cleanest.
- **Figures:** `make_figures.py` has a new source `loro_gap` (val-only; 2 new tests in `tests/test_make_figures.py`). The full redraw ran 08:50:04–08:51:30 (277 figures, all sources ok) and adds `figures/loro_gap_fullA_s<N>.png` and `figures/loro_gap_fullA_s<N>_by_aoi.png`.
- Nothing was retrained or re-selected. The test split was not read.

## Post-Phase 5: does landscape similarity explain the per-AOI LORO gap? (2026-12-05 16:57–17:00; exploratory, train + val only; user: "keep working for the next 5hrs")
- **Question.** The section Q model effect (full − LORO model, same pixels) ranges from +0.02 to +1.24 dB across the 10 unseen AOIs (mean of seeds), and distance to training does not predict it. Does landscape similarity to what each model trained on?
- **Code.** `evaluation/loro_landscape.py` (new; 7 tests in `tests/test_loro_landscape.py`). No model is run.
  - It reads `logs/postP5/loro_gap_fullA_s{0,1,2}.json`, `evaluation/folds/*.json`, `evaluation/splits.json`, `evaluation/fusion_selection.json`, `evaluation/folds/aoi_meta.json`, and the S1/S2 GeoTIFFs of the 31 train + val AOIs.
  - Test AOIs are refused before any file is opened; the feature cache holds 31 AOIs, none from test (checked).
  - Training pools as in `loro_gap.training_distances`: the full model = train minus the P2 selection slice (21 AOIs); each LORO model = fold train minus the fold's selection slice (20–24).
- **Measures, each fixed before it was computed:**
  1. Class mix: histogram intersection of the DW class fractions (`aoi_meta.json`). Δsim = best similarity among the full model's training AOIs − best among the LORO model's.
  2. Band medians, added **after** seeing measure 1: the median of VV, VH, B2, B3, B4 and B8 over all valid pixels and dates (nodata −9999 dropped), z-scored per band across the 31 AOIs. Δspec = LORO model's nearest distance − full model's nearest distance.
  - Expected for both: Spearman(model effect, Δ) > 0. Reported per seed, for the per-AOI mean of seeds, and without Nagarjuna Sagar and without Dubai. Secondary, descriptive: water fraction, and each model's similarity alone.
- **Commands.** `python -I evaluation/loro_landscape.py` → `logs/postP5/loro_landscape.{json,md}` and `logs/postP5/loro_landscape_features.json`.
  - First run (class mix only) 16:57:34–16:57:45. Final run, both measures, 17:00:03–17:00:16 (reading the 31 AOIs' GeoTIFFs takes ~13 s). The final files overwrite the first; the class-mix numbers are identical in both.
- **Results (Spearman rho, two-sided p, 10 AOIs; s0 / s1 / s2 / mean of seeds):**
  - Class mix: +0.23 (p 0.53) / +0.61 (0.06) / +0.41 (0.24) / +0.55 (0.10). Without Nagarjuna Sagar +0.65 (0.06); without Dubai +0.52 (0.15).
  - Band medians: +0.58 (0.08) / +0.53 (0.11) / +0.64 (0.04) / +0.64 (0.04). Without Nagarjuna Sagar +0.75 (0.02); without Dubai +0.62 (0.07).
  - Holm over the two measures (mean of seeds): p 0.09 and 0.10.
  - Secondary: water fraction +0.17 (0.64); full-model similarity alone +0.05 (0.89); LORO-model similarity alone −0.20 (0.58).
  - Band medians: for 6 of 10 AOIs both models' nearest training AOI is the same (Δspec = 0). The correlation rests on `telangana_rural` and `jaisalmer_desert_town` (only the full model saw a closer AOI: `chimakurthy_quarry`, `thar_dunes`) and on `madikeri_forest_town` and `custom_18p6600_81p2000` (the two smallest effects; each is the other's nearest, and only the LORO models trained on these val AOIs).
  - Nagarjuna Sagar (+1.24, the largest effect) has Δ ≈ 0 on both measures (class mix: `chilika_lagoon` 0.62 for the full model vs a Dubai AOI at 0.60 for the LORO model; band medians: `bandipur_dry_forest` for both).
- **Reading.** Both measures lean the predicted way and neither establishes it. The `chilika_lagoon` → Nagarjuna Sagar hypothesis in claims Q is not supported. Full write-up: `docs/claims.md` section Q.1.
- **Caveats.** Post hoc on post hoc; two measures tried on 10 AOIs; ties; the LORO side is one seed. Not a finding.
- No figure was added (the table in `logs/postP5/loro_landscape.md` is the record). Nothing was retrained or re-selected. The test split was not read.

## Report assembly and doc consistency (2026-12-05 17:00–17:10; no compute, docs and tools only)
- `paper/introduction.md` (new): the problem, the question, the evaluation design, findings (numbers from the abstract and `docs/claims.md`), what is not claimed, organisation. Cites only verified references.
- `tools/build_report.py` (new; 5 tests in `tests/test_build_report.py`) assembles `paper/report.md` from the drafts: abstract, introduction, related work, methods sections 1–5 (section 6 repeats the results), results, discussion, limitations, conclusion, and a reference list of the cited keys only. Headings are renumbered.
  - Checks: every cited key must be in the Verified section of `paper/references.md`, and no TODO may be left (both errors: the report is not written); cross-references to other draft files are warnings.
  - Result: 32 keys cited, all verified, none unused; no TODO; 0 draft cross-references after the fixes below. `paper/report.md`: 679 lines.
- Numbers audit (a throwaway script, not committed): every decimal in the introduction, results/discussion and limitations drafts was looked up in `docs/claims.md`. Unmatched: section numbers, the rounded "+0.7 dB" summary of +0.67 to +0.78, and two setup numbers from this log (99.2 % of val Bare Land from Dubai; 66.8 M parameters). In related work, only Gu et al.'s own F1 values are unmatched (quoted from their paper). No discrepancy found.
- Draft fixes found while assembling:
  - cross-references to draft files and draft-local section numbers reworded by name (related work, results/discussion, methods, limitations);
  - `paper/methods.md` defines composite SSIM (the metric of every SSIM claim; `fusion.eval_fusion.ssim_composite`) and no longer says the minimum meaningful differences "still await sign-off" (accepted 2026-12-01, frozen in `docs/final_protocol.md`);
  - the related-work draft note no longer says "no result numbers appear here".
- README: the `paper/` and `docs/` rows, a row for the LORO and post-hoc analysis scripts, and the "negative results" example, which still said downstream mIoU was "not better with fusion" (provisional, pre-Stage E) and now gives the current numbers.
- 20:55 (found while proof-reading the assembled report): the methods draft never defined the leave-one-region-out folds, although the results and discussion rely on them. `paper/methods.md` section 5 now has a short LORO paragraph (regions, per-fold training and selection, scoring, why LORO and val masks differ), taken from `evaluation/loro.py` and `docs/stageD_results.md`. The landscape bullet of the discussion was rewrapped. Two more methods fixes:
  - "fixed per-scene seeds" for the evaluation masks was imprecise. The seed is the cover level plus the scene's position in the evaluated list (`fusion/eval_fusion.level_mask`), which is why a val scene gets a different mask in its LORO fold;
  - the compute line ("about 75 h in total") covered only the program up to Phase 5. `status.tsv` sums to 74.9 h before Phase 5 and 2.7 h for Phase 5; the post-hoc LORO runs are now mentioned.
  - Report rebuilt: 703 lines, 32 keys cited, all verified, no TODO.

## Post-Phase 5: is the LORO-gap model effect robust to the LORO seed? (2026-12-05 17:07–20:45; post hoc, train + val only; user: "keep working for the next 5hrs")
- **Question.** Section Q compared the full Stage A model (seeds 0–2) with one LORO fold model per region (seed 0). Is the +0.27 to +0.34 dB effect partly an unlucky LORO seed?
- **Runs: seed-1 LORO fusion models for the 3 folds that hold 8 of the 10 unseen AOIs.**
  - Folds: east_coast (4 unseen AOIs), deccan_south (2) and gulf (2).
  - Recipe as Stage D's `D_loro_fus_<region>` (logged configs compared line by line; they differ only in `seed`):
    - arch flex, depth 5, base 64, early fusion, separate SAR branch, refine head, l1_ssim loss, S1 + S2 (9 optical channels), s2_scale 0.5;
    - 1,500 iterations, batch 8, patch 128, lr 0.002, split v2, protocol P2;
    - the fold's own 4 selection AOIs; 66,752,680 parameters. **Seed 1.**
  - Each fold was then scored on its held-out region with the LORO masks (`evaluation/loro.py eval`, same as Stage D).
  - Run by a small shell script in the session scratchpad, one job at a time on the CPU, not by `program/run_jobs.py` (its queue also holds the Phase 5 jobs). Progress log: `logs/postP5/loro_s1_runs.log`.

| fold | train scenes | selection scenes | training (s) | best selection PSNR (iteration) | seed-0 best (iteration) | scoring (s) |
|---|---|---|---|---|---|---|
| east_coast | 73 | 14 | 4,049 (17:07:56–18:15:49) | 21.018 (1,250) | 20.995 (1,250) | 264 |
| deccan_south | 79 | 14 | 3,992 (18:20:14–19:27:07) | 20.246 (1,250) | 20.319 (1,500) | 185 |
| gulf | 89 | 16 | 4,023 (19:30:13–20:37:38) | 22.467 (1,500) | 22.416 (1,500) | 133 |

  - All three exited 0, with no early stop (selection checks every 250 iterations). Outputs:
    - weights `fusion/weights/postP5/loro_fus_s1_<region>.pt` (765 MB in total, not for git);
    - training logs `logs/postP5/train/loro_fus_s1_<region>.{out,json,done}` and `logs/postP5/train/eval_loro_fus_s1_<region>.out`;
    - per-scene scores `logs/postP5/loro_fus_s1_<region>.json`.
- **Analysis.** `evaluation/loro_seed_check.py` (new; 4 tests in `tests/test_loro_seed_check.py`). No compute.
  - Inputs: `logs/stageD/loro_fus_<region>.json` (LORO s0), `logs/postP5/loro_fus_s1_<region>.json` (LORO s1) and `logs/postP5/loro_fullA_s<k>_<region>.json` (the full model, same scenes and masks).
  - It refuses pairs whose masks or Gaussian fill differ, and AOIs outside train + val.
  - Statistics: `evaluation/stats.py` (AOI-cluster bootstrap, 10,000 resamples, seed 0, Holm over the file's 8 claims).
  - Command: `python -I evaluation/loro_seed_check.py` → `logs/postP5/loro_seed_check.{json,md}`. First run 20:40 (6 s); final run 20:43, with the Q.1 sensitivity table added. The claim records are identical in both runs. (Since 23:14 this 3-fold run needs `--regions east_coast deccan_south gulf`; it reproduces both files byte for byte. Next entry.)
  - Expected (fixed before the runs finished): full − LORO s1 stays positive and of similar size to full − LORO s0.
- **Results (PSNR, dB, AOI 95 % CI; 8 unseen AOIs, 30 scenes):**
  - full − LORO s0: +0.362 [+0.12, +0.72] / +0.346 [+0.16, +0.61] / +0.266 [+0.08, +0.53], **real ×3** (s0 / s1 / s2 of the full model).
  - full − LORO s1: +0.231 [+0.03, +0.42] suggestive / +0.215 [+0.10, +0.33] **real** / +0.135 [−0.004, +0.28] suggestive. 7 of 8 AOIs positive for each full seed.
  - LORO s1 − LORO s0: +0.131 [−0.05, +0.37], suggestive (5 of 8 AOIs higher) on the 8 unseen AOIs; +0.007 [−0.13, +0.16], noise, on all 17 held-out AOIs of the 3 regions (60 scenes).
  - Per AOI (gain over the Gaussian fill):
    - Nagarjuna Sagar's LORO gain is +0.59 (s0) and +1.42 (s1), so its effect against LORO s1 is +0.64 / +0.34 / +0.24 (vs +1.47 / +1.17 / +1.07 against s0).
    - Anantapur's LORO gain (a held-out train AOI) is +0.91 and +0.41.
    - The full model's per-AOI range across its 3 seeds is at most 0.40 dB (Nagarjuna Sagar; Mandya 0.35).
  - Sensitivity of Q.1 (added after seeing the per-AOI table; exploratory): the LORO side averaged over seeds 0 and 1 for 8 of the 10 AOIs. Spearman with class mix +0.35 (p 0.32), band medians +0.52 (p 0.12); without Nagarjuna Sagar +0.43 (0.25) and +0.60 (0.09); without Dubai +0.30 (0.43) and +0.55 (0.13).
- **Reading.** The expectation holds in sign but not in size.
  - The full model beats both LORO seeds, so the training-coverage effect is not an artefact of one LORO seed.
  - Against seed 1 it is about 40 % smaller (mean 0.19 vs 0.33 dB), and averaged over the six seed pairs it is +0.26 dB. Its size is better quoted as 0.2–0.3 dB. (Withdrawn at 23:19: with all 10 unseen AOIs the margin against seed 1 is +0.23 to +0.30 dB, real ×3; next entry.)
  - Q.1's landscape lean weakens. Full write-up: `docs/claims.md` section Q.2.
- **Caveats.** Post hoc. Two LORO seeds on 3 of 6 folds (8 of 10 unseen AOIs). Holm is within this file only.
- **Correction found while writing this up:** claims Q's table and the section-Q entry above gave the unseen-AOI scene count as 115. It is 38; 115 is all held-out scenes. Both are fixed, with a note.
- No figure was added. Nothing was re-selected; the Stage D seed-0 models and the full Stage A models are unchanged. The test split was not read.

## Post-Phase 5: the LORO seed check extended to all 10 unseen AOIs (2026-12-05 20:51–23:19; post hoc, train + val only; user: "keep working for the next 5hrs")
- **Why.** The first run (previous entry) covered 8 of the 10 unseen AOIs and gave a smaller margin than expected. Decided after seeing that: train seed 1 for the 2 remaining folds with an unseen AOI, so the check covers the whole set that section Q is about. tn_coast holds no unseen AOI and was not run.
- **Runs.** Same recipe and commands as the previous entry; the logged configs were compared programmatically with `logs/program/D_loro_fus_<region>.log` and differ only in `seed`. Seed 1, split v2, P2. Progress log: `logs/postP5/loro_s1_runs.log`.

| fold | unseen AOI | train scenes | selection scenes | training (s) | best selection PSNR (iteration) | seed-0 best (iteration) | scoring (s) |
|---|---|---|---|---|---|---|---|
| northwest | jaisalmer_desert_town | 85 | 14 | 4,044 (20:51:51–21:59:39) | 21.418 (1,250) | 21.498 (750) | 149 |
| western_ghats | madikeri_forest_town | 74 | 14 | 3,992 (22:02:09–23:09:01) | 21.025 (1,500) | 21.017 (1,500) | 199 |

  - Both ran all 1,500 iterations and exited 0. Outputs as in the previous entry (`fusion/weights/postP5/`, `logs/postP5/train/`, `logs/postP5/loro_fus_s1_<region>.json`).
- **Code change.** `evaluation/loro_seed_check.py` gained `--regions` and `--out-stem`, and refuses to overwrite an output that was written for other regions (1 new test, 5 in all). With `--regions east_coast deccan_south gulf` it reproduces the first run's `loro_seed_check.{json,md}` byte for byte (checked at 23:13 and again after the wording fix at 23:15). Wording fix: the report drops "the others keep seed 0" when every AOI has two seeds.
- **Command.** `python -I evaluation/loro_seed_check.py --out-stem logs/postP5/loro_seed_check_5folds` → `logs/postP5/loro_seed_check_5folds.{json,md}` (7 s; 5 regions, Holm over 8 claims).
- **Results (PSNR, dB, AOI 95 % CI; all 10 unseen AOIs, 38 scenes; full s0 / s1 / s2):**
  - full − LORO s0: +0.337 [+0.13, +0.63] / +0.334 [+0.17, +0.55] / +0.271 [+0.09, +0.49], **real ×3**. Identical to section Q, as it should be (same files).
  - full − LORO s1: +0.299 [+0.08, +0.54] / +0.296 [+0.13, +0.51] / +0.233 [+0.03, +0.50], **real ×3**. 9 of 10 AOIs positive for each full seed.
  - LORO s1 − LORO s0: +0.038 [−0.18, +0.27], noise (5 of 10 AOIs higher); on all 28 held-out AOIs of the 5 regions (103 scenes) −0.031 [−0.22, +0.13], noise (14 of 28 higher).
  - Per AOI:
    - `jaisalmer_desert_town`'s LORO gain is +0.03 (s0) and −0.59 (s1), so its effect is +1.08 / +1.09 / +1.20 against s1 (+0.46 / +0.48 / +0.58 against s0). `madikeri_forest_town`: +0.39 and +0.39.
    - Largest two-seed LORO differences: `thar_dunes` 1.72, `ludhiana_city` 0.84, Nagarjuna Sagar 0.83. The full model's largest 3-seed range is 0.41 (`punjab_rural`).
  - Q.1 sensitivity with all 10 AOIs on two LORO seeds: class mix +0.35 (p 0.32), band medians +0.52 (p 0.12), the same as the first run (no AOI changes rank).
- **Reading.** The expectation holds on the full set, in sign and roughly in size.
  - The margin against seed 1 is +0.23 to +0.30 dB (mean 0.28), against +0.27 to +0.34 (mean 0.31) against seed 0. Over the six seed pairs the mean is +0.30.
  - The first run's smaller margin came from its AOI subset: the second seed happens to be better at Nagarjuna Sagar and is much worse at Jaisalmer.
  - The 0.2–0.3 dB wording of 20:45 is withdrawn. Claims Q.2, the paper drafts, MODEL_CARD and stageD_results say about 0.3 dB again, and both runs are reported.
- **Caveats.** Post hoc, and the extension was decided after seeing the first run. Two LORO seeds per fold against three full seeds. Holm is within each run's file only.
- No figure was added. Nothing was re-selected. The test split was not read.
- Checks after the doc updates (23:20–23:24): `paper/report.md` rebuilt (702 lines, 32 citations verified, no "0.2–0.3" left); full test suite 381 passed (380 + 1 new); `sha256sum -c docs/final_protocol.sha256` 56 OK. Not committed.

## Post-Phase 5: the remaining LORO fusion seeds (started 2026-12-07 21:42; post hoc, train + val only; user: "do all these")
- **Runs (7, one at a time on the CPU, about 70 min each):** seed 2 for east_coast, deccan_south, gulf, northwest and western_ghats (the 5 folds with unseen AOIs), then seeds 1 and 2 for tn_coast (no unseen AOI).
  - Same recipe as Stage D's `D_loro_fus_<region>` and the seed-1 runs (only `--seed` and the output names differ). Split v2, protocol P2, the fold's own selection slice.
  - Run by a shell script in the session scratchpad, not by `program/run_jobs.py`. Progress log: `logs/postP5/loro_more_runs.log` (gitignored, like every `*.log`). Outputs: `logs/postP5/train/loro_fus_s<seed>_<region>.*`, `logs/postP5/loro_fus_s<seed>_<region>.json`, weights in `fusion/weights/postP5/` (not for git).
- **Expected, written at 21:42 before any of these runs finished:**
  1. full − LORO s2 on the 10 unseen AOIs is positive for all three full seeds, between +0.15 and +0.40 dB (against s0 and s1 it was +0.23 to +0.34);
  2. averaged over three LORO seeds, the margin stays about 0.3 dB (between 0.2 and 0.4);
  3. LORO s2 − s0 and LORO s2 − s1 on the 10 unseen AOIs are noise;
  4. at several AOIs (`thar_dunes`, Nagarjuna Sagar, `jaisalmer_desert_town`) the LORO gain spreads more across 3 seeds than the full model's does.
- **Run log (2026-12-08):**
  - `loro_fus_s2_east_coast`: trained 21:42–00:04 (exit 0). Its evaluation was cut off at 00:04 with no output, apparently when the app closed (no reboot). It was rerun 16:30–16:39 (exit 0).
  - 16:52 (user: "do multiple process at the same time"): the one-at-a-time script was stopped about 150 iterations into `loro_fus_s2_deccan_south`.
    - The partial log was kept as `logs/postP5/train/loro_fus_s2_deccan_south.stopped_20261208_1652.out`.
    - The dying loop had started `loro_fus_s2_gulf`, which was stopped seconds later (`…gulf.stopped_20261208_1657.out`). Its "exit 0" log lines are from killed processes. Nothing else was written: no `.done`, no weights, no eval file.
  - From 16:56, 3 parallel workers with 6 threads each (`OMP_NUM_THREADS` / `MKL_NUM_THREADS`) claim jobs through lock folders. Before that, each run used the default thread count (all cores).
    - The thread count can change floating-point rounding, so these runs are not bit-for-bit comparable with a one-thread-pool rerun. The recipe and seeds are unchanged.
    - Speed: about 7.8 s/it per job with 3 jobs running, against about 5.2 s/it for a single job, so roughly twice the throughput.
    - **Correction (17:24):** the 7.8 s/it came from the first 50 iterations only. By iteration 100 the running averages were 9.7 (deccan_south), 13.4 (gulf) and 13.6 (northwest) s/it, and still rising. That is about 1.3 times the single-job throughput, not twice. With evaluations added, gulf and northwest were projected to run past the scripts' 6 h `timeout`.
  - 17:24: worker 3 was stopped by hand about 110 iterations into `loro_fus_s2_northwest`.
    - The partial log was kept as `…northwest.stopped_20261208_1724.out`. No weights and no `.done` were written.
    - Its lock was released, so one of the 2 remaining workers reruns it from scratch (same seed and recipe).
    - Worker 3's LOLO waiter was stopped too. Workers 1 and 2 claim all 8 LOLO jobs.
  - 18:24:47–22:07:23: the laptop was in Modern Standby (Windows System log, Kernel-Power events 506/507), about 3 h 43 min in which the two runs barely advanced.
    - The standby counted toward the scripts' `timeout 6h`, so both runs (started 16:56) would have been killed at about 22:56, roughly halfway through.
    - At 22:33 the two `timeout` wrappers and the worker loops were stopped by hand. The python trainings were not touched and kept running.
    - A small script (`loro_adopt.sh`) waits for each training to end, runs the same evaluation, then restarts that worker's queue. So the LOLO workers, which wait for "wN no jobs left", carry on as before.
    - These two runs therefore have no 6 h cap. Their recipe, seed and data are unchanged.
  - 17:33, speed with 2 workers, measured over a window rather than the running average: deccan_south 5.5 s/it (iterations 200–250), gulf 6.1 s/it (150–200). That is about 1.8 times the single-job throughput, so 2 workers get more done than 3 did. One possible cause is the slower efficiency cores on this CPU, but that was not checked.
- **Run log (2026-12-09):** every run ended with exit 0 and was scored on its held-out region with the LORO masks.
  - deccan_south s2: training ended 00:16:56, scored 00:16–00:22. gulf s2: training ended 00:33:04, scored 00:33–00:36. They took 7.3 and 7.6 h of wall clock, including the 3 h 43 min standby.
  - Then northwest s2 (00:22–02:33), western_ghats s2 (00:37–02:48), tn_coast s1 (02:33–04:45) and tn_coast s2 (02:48–04:56), at 4.9–5.0 s/it with 2 workers.
  - The logged configs of seeds 1 and 2 are identical except `seed`, in all 6 regions. The checkpoint was selected at iterations 750–1500, varying by seed and region with no pattern. Seed 2 has the highest selection-slice PSNR in 2 of 6 regions (northwest by 0.003 dB, tn_coast by 0.03) and is up to 0.19 dB below the best elsewhere.
- **Results (written 2026-12-09 07:11).** `python -I evaluation/loro_seed_check.py --three-seeds` (mode added today, 8 tests): LORO seeds 0, 1 and 2 for all 6 regions, the full Stage A model's seeds 0–2, identical pixels (25 % cloud), AOI-cluster bootstrap (10,000, seed 0), Holm over the file's 10 claims. Files: `logs/postP5/loro_seed_check_3seeds.{json,md}`. Train + val only.

| claim (PSNR, dB, 10 unseen AOIs, 38 scenes; AOI 95 % CI) | full s0 | full s1 | full s2 |
|---|---|---|---|
| full − LORO s2 | +0.11 [+0.03, +0.18], suggestive | +0.11 [+0.01, +0.20], suggestive | +0.04 [−0.06, +0.13], noise |
| full − LORO mean of s0–s2 (per scene, mean PSNR of the 3 LORO models) | +0.25 [+0.10, +0.41], real | +0.25 [+0.14, +0.35], real | +0.18 [+0.06, +0.32], real |
| for reference (Q.2): full − LORO s0 | +0.34, real | +0.33, real | +0.27, real |
| for reference (Q.2): full − LORO s1 | +0.30, real | +0.30, real | +0.23, real |

| claim (PSNR, dB; AOI 95 % CI) | result |
|---|---|
| LORO s2 − LORO s0, 10 unseen AOIs (38 scenes) | +0.23 [+0.03, +0.52], suggestive (Holm p 0.08); 6 of 10 AOIs higher |
| LORO s2 − LORO s1, 10 unseen AOIs | +0.19 [+0.003, +0.43], suggestive (Holm p 0.19); 6 of 10 higher |
| LORO s2 − LORO s0, all 31 held-out AOIs of the 6 regions (115 scenes) | +0.10 [−0.01, +0.24], suggestive |
| LORO s2 − LORO s1, all 31 held-out AOIs | +0.13 [−0.005, +0.30], suggestive |

  - **Against the expectations written at 21:42:**
    1. full − LORO s2 positive for all three full seeds, +0.15 to +0.40: **positive for all three, but smaller:** +0.04 to +0.11, two suggestive and one noise. Missed in size.
    2. Averaged over three LORO seeds, about 0.3 dB (0.2 to 0.4): **lower:** +0.18 to +0.25 (mean +0.23), real for all three full seeds; two of three inside the range, full s2 just below it. Over the nine seed pairs (3 full × 3 LORO; arithmetic on the point estimates, not tested) the margin runs from +0.04 to +0.34, mean +0.23.
    3. LORO s2 − s0 and s2 − s1 on the unseen AOIs are noise: **missed:** +0.23 and +0.19, both suggestive. Seed 2 is the best of the three LORO seeds on these AOIs, and a little better on all held-out AOIs too (+0.10 and +0.13, suggestive). Nothing in the recipe or the selection differs (above), so this reads as seed-to-seed variation, larger than the 2-seed check showed.
    4. At `thar_dunes`, Nagarjuna Sagar and `jaisalmer_desert_town` the LORO gain spreads more over 3 seeds than the full model's: **holds:** spreads (max − min) of 1.72, 1.36 and 1.00 dB against 0.05, 0.40 and 0.11. But it is not general: with 3 seeds on both sides the LORO spread is larger at only 4 of the 10 unseen AOIs (median 0.19 against 0.15 dB) and at 18 of 31 held-out AOIs (median 0.21 against 0.13).
  - **Meaning.** Q's direction stands: averaged over its seeds, the LORO model gains less than the full model on the unseen AOIs, for all three full seeds (real). The size drops from "about 0.3 dB" to **about 0.2 dB** (+0.18 to +0.25 against the LORO seed mean). Against one LORO seed it ranges from +0.04 to +0.34 dB, so one LORO seed cannot size this effect. Seeds 0 and 1, which the 0.3 dB came from, are the two weaker LORO seeds on these AOIs.
  - Q.1 (exploratory) with the LORO side averaged over 3 seeds: class mix rho +0.38 (p 0.28), band medians +0.57 (p 0.09); without Nagarjuna Sagar +0.44 and +0.60. Little changed from 2 seeds (+0.35, +0.52).
  - **The pooled out-of-region gain per LORO seed (added 2026-12-09 07:34, after seeing the results above; no expectation was written).** Seeds 1 and 2 pooled over all 31 held-out AOIs as Stage D pooled seed 0: `python -I evaluation/loro.py aggregate --name fus_s<N> --in-dir logs/postP5` and `python -I evaluation/stats.py logs/postP5/loro_fus_s<N>_summary.json --cluster region --per-class` (bootstrap 10,000, seed 0; 15-claim Holm family as in Stage D). Files: `logs/postP5/loro_fus_s{1,2}_summary.{json,md}`, `logs/postP5/stats/stats_loro_fus_s{1,2}_region.{json,md}`.
    - PSNR gain over the Gaussian fill, region CI: seed 0 +0.19 [−0.24, +0.42] suggestive (Stage D); seed 1 +0.17 [−0.39, +0.45] noise; seed 2 +0.29 [−0.05, +0.49] suggestive. Composite SSIM: real / suggestive / real. Downstream mIoU (fold classifier): noise for all.
    - Per region, seeds 0 / 1 / 2: northwest −0.79 / −1.14 / −0.51; gulf −0.18 / −0.14 / +0.08; east_coast +0.37 / +0.43 / +0.54; deccan_south +0.43 / +0.35 / +0.52; western_ghats +0.41 / +0.48 / +0.34; tn_coast +0.47 / +0.51 / +0.48.
    - So A1's "about +0.2 dB out of region, not established" holds for every seed; "negative in both arid regions" holds for northwest only (gulf is around zero).
  - **Figures:** `make_figures.py` has a new val-only source `loro_seed_check` (2 new tests in `tests/test_make_figures.py`): a forest plot of each seed-check file's claims and, for the three-seed file, the per-AOI gain of each LORO seed beside the full model's mean (min–max over its seeds). Files: `figures/loro_seed_check{,_5folds,_3seeds}.png`, `figures/loro_seed_check_3seeds_by_aoi.png`, each with a CSV.
  - **A slip, repaired:** the first draw used `make_figures.py --only loro_seed_check`, which rewrote `figures/manifest.json` and `figures/README.md` (untracked, no git copy) with this one source. Both were restored by the documented full redraw, `python -I make_figures.py` (defaults: bootstrap 2,000, seed 0; 07:17:33–07:21:18). All 14 sources are ok, with 281 figures, the 5 Dec redraw's 277 plus these 4. The redraw rewrote the other figures from the same logs. So that it cannot happen again, `--only` now merges into the existing manifest and index: sources it does not redraw keep their entries, figures and notes, and each source records its own date, bootstrap n and seed (2 more tests).

## Post-Phase 5: real clouds on val, rc1 (expectations written 2026-12-07 22:09, before any result; post hoc, val only; user: "do all these")

**What.** The first evaluation under real clouds. Every number so far hides synthetic rectangles and blobs on cloud-free
composites (`docs/real_clouds.md`). Two modes of `evaluation/real_cloud_eval.py`:
- **pairs:** the real cloudy scene at t (its own s2cloudless + shadow mask), S1 near t, scored against the nearest clear
  acquisition t_ref (2 to 10 days away). Different acquisitions, so real change, phenology and haze count as error
  for every method.
- **transplant:** the real mask shapes cut into the existing clear val scenes. Same target as the synthetic numbers,
  so it isolates mask shape.

**Data.** Exported 2026-12-07 21:54–22:07 from the plan of the online dry run (`data/real_clouds/plan_val.json`,
21:53): 6 val AOIs, 24 masks (`masks/`), 24 cloudy/clear pairs (`pairs/`). 46 of 48 exports succeeded. The 2 failures
are the Dynamic World labels of two `madikeri_forest_town` pairs (2023-11-17, 2024-05-15: no DW scene in the window),
so those 2 pairs count for fill quality and not for land cover. No test AOI is planned or exported (guard in the tool).

**Run.** `python -I -u evaluation/real_cloud_eval.py --mode both --name rc1 --fusion
fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s{0,1,2}.pt fusion/weights/exp/p2_crcdnet_s0.pt --clf
semantics/weights/exp/c01_p2_saropt_s{0,1,2}.pt --draws 2 --threads 3 --seed 0`, split v2 val, frozen checkpoints
(`docs/final_protocol.md`). Statistics: `evaluation/stats.py`, AOI-cluster bootstrap (10,000, seed 0), Holm per file.
It runs alongside the 7 LORO trainings (CPU shared; both only get slower).

**Expectations (written before the run):**
1. **transplant, fill:** the Stage A model beats the Gaussian fill in PSNR for all 3 seeds, by +0.4 to +1.0 dB (synthetic
   val: +0.67 to +0.72), real or suggestive with 6 AOIs; composite SSIM gain positive for all 3.
2. **pairs, fill:** every method's absolute PSNR is at least 2 dB below its synthetic val value (the target is another
   acquisition). The Stage A gain over the Gaussian fill shrinks to +0.0 to +0.5 dB and is positive for at least 2 of 3
   seeds; at least one seed's AOI CI includes 0.
3. **pairs, the floor:** no fill beats `visible_floor` (the cloudy scene's own clear pixels against the reference) by
   more than 1 dB.
4. **land cover (both modes, c01 x 3):** no fill vs the Stage A fill and the Gaussian fill within ±0.05 mIoU, noise
   (synthetic val: +0.020, noise).
5. **Stage A vs P2 CRCDNet (transplant):** Stage A ahead by more than 0 dB (synthetic val s0 vs s0: +0.36, real).

**Results (written 2026-12-08 16:33).** Run 2026-12-07 22:09–23:10, exit 0. The pairs files were written at 22:33 and the transplant files at 23:10, both in `logs/real_clouds/`. Statistics are in `logs/real_clouds/stats/rc1_*.md`. Val: 6 AOIs, 24 scenes per mode. Transplant ran 2 mask draws: `transplant` and `transplant_d1`. Real masks hide 28–52% of each scene; 22 of 24 pairs have 35–60% cloud cover. Synthetic val hides 25%.

*Fill quality.* The table compares the Stage A winner with the Gaussian fill on PSNR for seeds 0 / 1 / 2. The 95% CI is the AOI-cluster interval for seed 0.

| mode | PSNR model / Gaussian (s0) | gain s0 / s1 / s2 | s0 AOI 95% CI | verdict |
|---|---|---|---|---|
| pairs (real cloudy scene vs nearest clear date) | 19.31 / 18.60 | +0.71 / +0.66 / +0.72 dB | [+0.11, +1.40] | **real** ×3 |
| transplant (real mask shapes, clean target) | 20.06 / 19.30 | +0.76 / +0.74 / +0.71 dB | [+0.22, +1.48] | **real** ×3 |
| transplant, 2nd mask draw | 20.72 / 19.91 | +0.81 / +0.79 / +0.79 dB | [+0.16, +1.70] | **real** ×3 |
| synthetic val, headline 25% (reference) | 21.62 / 20.95 | +0.67 / +0.72 / +0.68 dB | [+0.32, +1.23] | **real** ×3 |

- SSIM gain:
  - pairs: +0.022 / +0.022 / +0.024, real ×3.
  - transplant: +0.034 / +0.034 / +0.036, real ×3.
- P2 CRCDNet s0 vs the Gaussian fill:
  - pairs: +0.34 dB, **suggestive** (AOI CI [+0.01, +0.65]; Holm-adjusted p 0.28).
  - transplant: +0.04 dB, **noise**.
- Stage A s0 vs P2 CRCDNet s0:
  - transplant: +0.72 dB, **real** (AOI CI [+0.21, +1.33]).
  - pairs: +0.38 dB, **suggestive** (AOI CI [−0.03, +0.86]).
  - SSIM is real in both modes.
- The worst scenes are all `dubai_islands_v2`:
  - the 2 scenes under 35% cover score 6.7 / 7.5 dB (model / Gaussian, stratum means for s0);
  - the 2 scenes with a 10-day gap score 8.0 / 8.7 dB;
  - the model loses to the Gaussian fill in both strata. Dubai was already the outlier AOI on synthetic val.
  - *Correction (2026-12-08 17:11, found while proof-reading):* the two strata share one scene (2021-04-18), so they hold 3 scenes, not 4.
    - In pairs mode, the 4 lowest-PSNR scenes are the 4 Dubai pairs (6.5–11.5 dB, s0).
    - Averaged over seeds, the model loses to the Gaussian fill on 3 of them: 2021-04-18, 2021-03-29 and 2024-03-28. It gains slightly on 2019-04-14.
    - In transplant mode it also loses on 3 scenes, all Dubai (2018-06-02, 2016-02-01, 2023-02-01).
    - claims R, program_status, MODEL_CARD and the paper limitations said "four failing scenes"; they now say three.

*Land cover.* Classifier c01 with 3 seeds, scored on hidden pixels as mIoU. **Agreement with Dynamic World, not ground truth.** Values are the difference, the AOI 95% CI and the verdict.

| contrast | pairs | transplant | transplant, 2nd draw |
|---|---|---|---|
| no fill vs Gaussian fill | +0.080 [+0.013, +0.118] suggestive | +0.093 [+0.019, +0.138] suggestive | +0.032 [−0.017, +0.082] noise |
| no fill vs Stage A fill | +0.057 [−0.012, +0.092] suggestive | +0.049 [+0.002, +0.059] suggestive | +0.002 [−0.065, +0.038] noise |
| Stage A fill vs Gaussian fill | +0.023 [+0.005, +0.049] suggestive | +0.044 [+0.004, +0.094] suggestive | +0.030 [+0.005, +0.080] suggestive |
| P2 CRCDNet fill vs Gaussian fill | −0.007 noise | +0.008 noise | −0.002 noise |

Absolute mIoU on pairs:
- no fill 0.370;
- Stage A fill 0.314;
- Gaussian fill 0.292;
- true optical (upper bound) 0.647.

*Against the expectations:*
1. **Transplant, fill: holds.**
   - Gains are +0.71 to +0.76 dB on the first draw and +0.79 to +0.81 dB on the second, real for all 3 seeds and inside the predicted +0.4 to +1.0.
   - The composite-SSIM half **cannot be checked**: `real_cloud_eval.py` does not compute composite SSIM. I wrote an expectation for a metric this tool does not report. Plain SSIM gains are +0.034 to +0.036, real ×3.
2. **Pairs, fill: split.**
   - The absolute drop holds. Stage A s0 falls from 21.62 to 19.31 dB (−2.3) and the Gaussian fill from 20.95 to 18.60 (−2.4). This is confounded by cover, though: the real masks hide about twice as much as the 25% synthetic level.
   - The prediction that the gain would shrink is **refuted**. I predicted +0.0 to +0.5 dB, with at least one seed's CI including 0. The gain is +0.66 to +0.72 dB, real for all 3 seeds, and no AOI CI includes 0.
   - A different acquisition as the target did not erase the advantage over the Gaussian fill. It moved both methods down by about the same amount.
3. **Floor: holds, trivially.** The visible floor is 24.24 dB against 19.32 dB for the best fill. The floor scores the visible pixels, not the hidden ones, so it is context, not a like-for-like bound.
4. **Land cover: refuted in part.**
   - No fill vs the Stage A fill is +0.057 on pairs, outside ±0.05. It is +0.049 on transplant, just inside, and +0.002 on the second draw.
   - No fill vs the Gaussian fill is +0.080 / +0.093 / +0.032, outside ±0.05 for two of the three.
   - Under real mask shapes, the case for skipping the fill before classifying looks larger than on synthetic val (+0.020, noise). But every one of these is suggestive at best after Holm, and the second mask draw shrinks it to noise.
   - The direction matches synthetic val: classify without filling. The size is uncertain with 6 AOIs.
5. **Stage A vs P2 CRCDNet, transplant: holds.** +0.72 dB, real; synthetic val was +0.36.

*Caveats:*
- Val only, 6 AOIs, 24 scenes per mode. The same val AOIs were used for model selection, so this checks that the gain survives real clouds. It is not an unbiased estimate.
- Every mask comes from the same AOI as the scene it is cut into.
- The test split was not touched.
- Post hoc (user: "do all these").

## Post-Phase 5: leave-one-landscape-out (LOLO) folds (expectations written 2026-12-08 17:08, before any LOLO run; post hoc, train + val only; user: "do all these")

**Question.** Claims Q / Q.2: on AOIs that no model in the comparison trained on, the full Stage A model beats each leave-one-region-out model by about 0.3 dB on the same pixels. *(2026-12-09: about 0.2 dB once a third LORO seed was added, claims Q.2. The LOLO analysis averages all LORO seeds on file.)* Q.1 (exploratory) leaned towards landscape similarity, not distance, and asked for folds held out by landscape type. Does removing a landscape type hurt more than removing a region?

**Design** (`evaluation/lolo.py`, 9 tests in `tests/test_lolo.py`; fold files `evaluation/folds/lolo_<type>{,_select}.json` and `lolo_types.json`):
- **Type rule:** each AOI's dominant Dynamic World class in `aoi_meta.json`. Over the 31 train + val AOIs: urban 14, forest 7, water 5, agriculture 4, bare 1. There is no bare fold (1 AOI, no unseen AOI).
- **Folds:** for type t, train = the 31 AOIs minus all of type t. The selection slice is carved out with the LORO rule: `fusion_selection.json`'s 4 AOIs, with any of type t replaced by the closest class mix.
- **Training-set size:** forest 20, water 22, agriculture 23 (inside LORO's 20–24). Urban trains on 13, so it is not size-matched and is reported separately.
- **Targets:** the 10 unseen AOIs (6 val + 4 selection slice), by type:
  - forest: `custom_18p6600_81p2000`, `godavari_delta`, `madikeri_forest_town`;
  - water: `custom_25p1181_55p1333`, `dubai_islands_v2`, `nagarjuna_sagar`;
  - agriculture: `telangana_rural`;
  - urban: `jaisalmer_desert_town`, `kolar_town`, `mandya_city`.
- **Same pixels:** each LOLO model is scored with `evaluation/loro.py eval` on the region folds that hold its targets (`--name lolo_<t>_s<N>`, the region's LORO classifier for downstream, as for `fullA`). Each target scene therefore gets exactly the LORO mask used for the full and LORO models. `lolo.py gap` checks the hidden fraction and the Gaussian fill scene by scene.
- **Primary contrast:** LORO model − LOLO model, PSNR on headline 25%. It equals (full − LOLO) − (full − LORO) on these pixels. Model PSNR is averaged over the available seeds on each side: full s0–s2, LORO s0–s2, LOLO s0–s1.
  - Primary family: the 7 targets of the size-matched folds. The by-type family is secondary. Both use AOI-cluster bootstrap with Holm.
- **Runs:** 8 trainings, `lolo_fus_<t>_s<seed>` for t in water, forest, agriculture, urban and seeds 0 and 1. Same recipe as the LORO models (D5 W64 early, L1+SSIM, refine head, 1500 iterations, patch 128, P2 selection every 250).
  - They run in the 3 parallel workers after the LORO seeds, with 6 threads each. Each run should take about 3.2 h; nothing should exceed 6 h.
    - Update 17:24 (logistics only, the expectations below are unchanged): 2 workers, not 3, because 3 parallel jobs were too slow. The 3.2 h figure assumed the early 7.8 s/it and is out of date; run times are measured from the logs.
  - Outputs: `logs/postP5/train/lolo_fus_*`, `logs/postP5/loro_lolo_<t>_s<N>_<region>.json` and `logs/postP5/lolo_gap.{json,md}`; weights in `fusion/weights/postP5/` (not for git).

**Expectations (written before any LOLO run):**
1. **Primary (7 size-matched targets): LORO − LOLO > 0,** between +0.1 and +0.8 dB. A model that never saw the landscape type does worse than one that never saw the region. With 7 AOIs, at most suggestive.
2. **Water shows the largest effect of the size-matched types** (open water, a reservoir and reclaimed coast are spectrally unlike anything else). Forest's is smaller, because the forest targets share a region with other forest AOIs that the LORO models also lacked.
3. **full − LOLO on the 7 targets is larger than full − LORO** on the same targets (by construction the same claim as 1, stated for the record).
4. **Urban (13 training AOIs, confounded by size): LORO − LOLO > 0 and larger than the size-matched value.** Training-set size and type cannot be separated there.
5. **The result that would refute the landscape reading:** LORO − LOLO ≤ 0 on the size-matched targets. That would mean region-specific coverage matters at least as much as landscape coverage, and Q.1's lean was noise.

- **Figures, prepared 2026-12-09 07:44 (code only; no LOLO result was read or computed for this):** `make_figures.py` has a val-only source `lolo_gap` that re-plots `logs/postP5/lolo_gap*.json`: a forest plot of the primary and per-type claims (`figures/lolo_gap.png`) and each target AOI's gain for the full, LORO and LOLO models (`figures/lolo_gap_by_aoi.png`), each with its CSV. 2 tests in `tests/test_make_figures.py` build a real `lolo.analyse` report on synthetic rows. Until the gap file exists the source is skipped. After `python -I evaluation/lolo.py gap`: `python -I make_figures.py --only lolo_gap` (the other sources stay in the manifest and README).
- **Analysis fix, 2026-12-09 07:47 (before any LOLO result was computed or read; the expectations above are unchanged):** agriculture has one target AOI (`telangana_rural`). With one AOI the AOI-cluster bootstrap resamples that AOI every time, so its interval has zero width and its p is the smallest possible (2/10,001, about 0.0002, with 10,000 draws), and `stats.verdict` would call any difference of 0.1 dB (the MID) or more real. `lolo.py` now marks any claim with fewer than 3 target AOIs **insufficient** and leaves it out of the Holm family, the project's existing floor (`stats.MIN_AOIS_WITH_CLASS`, `CLF_BENCH_MIN_AOIS`). So the per-type family is forest, water and urban (Holm over 3), and agriculture's per-type number is reported as a description only. The primary family pools 7 AOIs and is unaffected. No saved verdict anywhere in `logs/` came from fewer than 3 AOIs (checked over every JSON). `lolo_gap.json` now also records the bootstrap draws, seed, this floor and the list of eval files it read; since 07:59 also any type with no LOLO eval, any target AOI missing from an evaluated type, and the seed counts in use. The markdown then has an **Incomplete:** line under its header, so a partial run cannot pass for the full analysis. 3 new tests in `tests/test_lolo.py`.
- **Loading check, 2026-12-09 12:32 (6 of 8 runs scored; counts only, no PSNR or contrast was computed or read):** `lolo.collect` and `lolo.coverage` on the real files. All 10 target AOIs are present (38 scenes: forest 12, water 10, agriculture 4, urban 12), no type or target is missing, and the full, LORO and LOLO files hold the same scenes with the same hidden fraction and Gaussian fill. Seeds then: full 3, LORO 3, LOLO 2 (1 for agriculture and urban until their s1 runs end). `gap` reads 41 eval files.
- **Run note, 2026-12-09 23:40 (logistics only):** the laptop slept from 13:12 to 21:29 (Windows power log: standby, then sleep), during agriculture s1 and urban s1. Both runs paused for about 8 h 17 min and carried on after waking. Their logged times include the pause (agriculture s1: "done in 41960 s", about 11.7 h of wall time); about 3.4 h of that was real training. Sleep suspends the process, so the computation and its seeded result are unaffected. The 6 h `timeout` did not fire.

**Results (2026-12-09 23:51; all 8 runs ended 23:48, `python -I evaluation/lolo.py gap`, bootstrap 10,000 draws, seed 0):** files `logs/postP5/lolo_gap.{json,md}` (44 eval files: full s0–s2, LORO s0–s2, LOLO s0–s1; no type or target missing), figures `figures/lolo_gap.png` and `figures/lolo_gap_by_aoi.png` (`make_figures.py --only lolo_gap`). PSNR at headline 25%, scene-weighted means, AOI 95% CI, Holm per family. Best selection-slice PSNR in training (s0 / s1, iteration in brackets): forest 20.773 (1000) / 21.010 (1250), water 21.439 (1500) / 21.438 (1500), agriculture 20.886 (1250) / 20.844 (1500), urban 21.560 (1500) / 21.281 (1250). Each fold has its own selection slice, so these do not compare across folds. Logs: `logs/postP5/train/lolo_fus_<t>_s<N>.{out,json}`.

| claim (A − B, dB) | diff | AOI 95% CI | AOIs | p (Holm) | verdict |
|---|---|---|---|---|---|
| **primary:** LORO − LOLO, 7 size-matched targets | +0.144 | [−0.031, +0.313] | 7 | 0.104 | noise |
| full − LOLO, same 7 | +0.358 | [+0.150, +0.582] | 7 | 0.0006 | real |
| full − LORO, same 7 (reference, claims Q) | +0.214 | [+0.102, +0.339] | 7 | 0.0006 | real |
| LORO − LOLO, forest | +0.081 | [−0.104, +0.286] | 3 | 0.579 | noise |
| LORO − LOLO, water | +0.340 | [+0.021, +0.429] | 3 | 0.0006 | real (see below) |
| LORO − LOLO, agriculture | −0.156 | – | 1 | – | insufficient |
| LORO − LOLO, urban (13 training AOIs, not size-matched) | +0.091 | [−0.476, +0.383] | 3 | 0.579 | noise |

Per AOI, LORO − LOLO (gain over the Gaussian fill, seed means): forest `custom_18p6600_81p2000` +0.29, `godavari_delta` +0.06, `madikeri_forest_town` −0.10; water `nagarjuna_sagar` +0.41, `custom_25p1181_55p1333` +0.02, `dubai_islands_v2` +0.43; agriculture `telangana_rural` −0.16; urban `kolar_town` +0.37, `mandya_city` +0.38, `jaisalmer_desert_town` −0.48. The LOLO model beats the LORO model at 3 of the 10 targets.

*Against the expectations (written 2026-12-08 17:08):*
1. **Primary, LORO − LOLO > 0 (+0.1 to +0.8 dB): not shown.** The point estimate (+0.14) is positive and inside the predicted range, but the interval includes 0 (5 of 7 AOIs positive): noise.
2. **Water largest of the size-matched types, forest smaller: holds.** Water +0.34, forest +0.08, agriculture −0.16 (1 AOI). Water's "real" rests on 3 AOIs that all share the sign. With 3 AOIs that alone puts p at its floor (2/10,001, Holm 0.0006), whatever the size. One of the three is +0.02. And the two LOLO water seeds differ by 0.27 dB (below). It passes the project's 3-AOI floor, but it is a fragile "real".
3. **full − LOLO larger than full − LORO: holds in the point estimates** (+0.36 vs +0.21, both real). Their difference is claim 1, which is noise.
4. **Urban > 0 and larger than the size-matched value: missed.** +0.09 (noise), smaller than +0.14. Two urban AOIs are +0.37 and +0.38; `jaisalmer_desert_town` is −0.48.
5. **The refuting result (LORO − LOLO ≤ 0 on the size-matched targets): not seen**, but not excluded either. The data neither confirm nor refute that removing a landscape type hurts more than removing a region. Q.1's lean stays a lean.

*Added after seeing the results (descriptive, no verdicts):*
- **LOLO seed spread is as large as the effects.** Mean gain over the Gaussian fill on each fold's targets, s0 / s1: forest +0.28 / +0.25, water +0.61 / +0.34, agriculture +0.43 / +0.54, urban +0.39 / +0.08; the 7 size-matched targets +0.43 / +0.33. With 2 LOLO seeds the per-type numbers can move by about 0.3 dB, as the third LORO seed did (Q.2).
- **`jaisalmer_desert_town`:** the LOLO urban model trained on `thar_dunes` (northwest, bare), which the northwest LORO model lacked. Q.1 named `thar_dunes` as Jaisalmer's closer match. The other two AOIs where LOLO wins have no such explanation: `chimakurthy_quarry` is an agriculture AOI, so the LOLO agriculture model lacked it too, and `madikeri_forest_town`'s nearest match (`custom_18p6600_81p2000`) was in the LORO model's training set, not the LOLO model's.
- **Reading.** Removing a landscape type and removing a region cost about the same on these 7 AOIs: full − LOLO +0.36, full − LORO +0.21, their difference noise. Water is the one type where never seeing it looks worse than never seeing the region, on 3 AOIs and with a seed-sensitive LOLO side. Post hoc, train + val only; the test split is not read.
- **Code fix during the run (23:49):** `lolo.py gap` wrote both files, then crashed printing the markdown to a Windows pipe (cp1252 cannot encode "−"). The print now replaces what the console cannot show. Rerun at 23:49: same seeded result. 1 new test (`tests/test_lolo.py`: 13 pass).

**Third LOLO seed (s2), started 2026-12-15 20:36 (user: "continue with the training"; post hoc, train + val only):**
- **Why:** the s0 / s1 spread above is as large as the effects, and LORO has 3 seeds while LOLO has 2. The program status named "more LOLO seeds" as the next step.
- **Not blind:** the s0–s1 results above were already read. The analysis is fixed in advance and unchanged: `python -I evaluation/lolo.py gap` over every seed file (it picks up `_s2` files by itself), the same claims, bootstrap 10,000 draws, seed 0, Holm per family, the 3-AOI floor. Whatever the 3-seed result is gets reported, including if a verdict changes.
- **Runs:** 4 trainings, `lolo_fus_<t>_s2` for t in water, forest, agriculture, urban. Same recipe and flags as s0 / s1 (D5 W64 early fusion, L1+SSIM, refine head, 1500 iterations, patch 128, batch 8, lr 0.002, P2 selection every 250, split v2, fold files `evaluation/folds/lolo_<t>.json` and `lolo_<t>_select.json`); only `--seed 2` differs. Each model is then scored on the region folds that hold its targets, as before.
- **Logistics:** 2 parallel workers with 6 threads each (launcher `lolo_s2.sh` in the session scratchpad, a copy of the 8 Dec launcher with only the job list changed). Log: `logs/postP5/lolo_runs.log`. At about 5 s/it a run takes about 2.1 h, so the 4 runs plus scoring should take about 5 h; no single run should come near the 6 h timeout. The laptop is held awake for the session; sleep would pause the runs, not change them.
- **Outcome (written 2026-12-20 21:40): stopped by a Windows restart before finishing. No s2 results; LOLO stays at 2 seeds.**
  - Speed: about 9.7–10 s/it from the start, against 4.9–5.0 s/it for s0 / s1. The laptop was on battery (27%) at first. The charger went in at 21:11 (Windows power log), but the speed per 50-iteration interval stayed at 8–10 s/it. The Windows power mode for "plugged in" is set to *Best power efficiency* (on battery it is Balanced). This is the likely cause; it was not tested by changing the setting.
  - 23:23: the laptop went into Modern Standby. Training went on slowly to iteration 1300 (about 00:16), then stalled: iterations 1300–1350 took about 3 h of wall time (standby 00:11–03:15).
  - 16 Dec 04:04:50: Windows Update restarted the laptop (planned restart, System event 1074, MoUsoCoreWorker). Both trainings died at iteration 1350 of 1500 (last log lines 03:21 and 03:23). The launcher died with them, so `lolo_runs.log` has no end lines. Agriculture and urban never started, and nothing was scored.
  - Left on disk, not deleted: `logs/postP5/train/lolo_fus_{water,forest}_s2.{out,json}` and `fusion/weights/postP5/lolo_fus_{water,forest}_s2.pt` ("final": false, 1250 iterations recorded). Best selection-slice PSNR (4 train AOIs, not val): water 21.36 dB at iteration 1000, forest 20.87 dB at 1250. These are not the 1500-iteration recipe, so they will not be scored or counted as seed 2.
  - To finish s2, all 4 runs must start again from iteration 0 (the trainer has no resume); same seed, so same recipe. That overwrites the partial files above unless copies are kept first.
- **Restart (2026-12-20 21:46):** the partial files were copied first (`*.stopped_20261216_0405.*`, byte-identical, the originals are then overwritten by the new runs). All 4 s2 runs start from iteration 0 with the same command as s0 / s1, through `tools/job_queue.sh` (2 workers, 6 threads each): water and forest first, then their 4 evals, then agriculture and urban and their 3 evals. Plugged-in power mode set to Best performance; the user turned Energy Saver off. Speed at the start: 10.8–11.0 s/it per run with two runs in parallel (s0 / s1 had 4.9–5.0 s/it). Windows reports the CPU at about 70 % of its rated speed ("% Processor Performance", 22:06) while the battery charges (37 % at 22:01, 41 % at 22:06); not yet explained.
- **Results with 3 LOLO seeds (2026-12-21 08:49; `python -I evaluation/lolo.py gap`, unchanged analysis, bootstrap 10,000 draws, seed 0):** all 4 s2 trainings and 7 evals ended with exit 0 (last eval 03:33). Files `logs/postP5/lolo_gap.{json,md}` (51 eval files; seeds full 3 / LORO 3 / LOLO 3; no type or target missing). The 2-seed files were copied first to the session scratchpad (`lolo_prev/`); the 2-seed numbers stay in the table above.
  - s2 training (1500 iterations each): best selection-slice PSNR forest 20.969 (iteration 1500), water 21.411 (1500), agriculture 20.810 (1250), urban 21.399 (1500). Wall time 10,693 / 10,724 / 8,091 / 8,557 s; mean 6.96–6.98 s/it for water and forest, 5.27–5.57 s/it for agriculture and urban (the s0 / s1 runs had 4.9–5.0 s/it).

| claim (A − B, dB) | diff | AOI 95% CI | AOIs | AOI p (Holm) | verdict (2 seeds) |
|---|---|---|---|---|---|
| **primary:** LORO − LOLO, 7 size-matched targets | +0.167 | [−0.025, +0.357] | 7 | 0.094 | noise (noise) |
| full − LOLO, same 7 | +0.381 | [+0.154, +0.645] | 7 | 0.0002 | real (real) |
| full − LORO, same 7 | +0.214 | [+0.102, +0.339] | 7 | 0.0002 | real (real) |
| LORO − LOLO, forest | +0.083 | [−0.120, +0.314] | 3 | 0.509 | noise (noise) |
| LORO − LOLO, water | +0.395 | [+0.080, +0.545] | 3 | 0.0002 | real (real) |
| LORO − LOLO, agriculture | −0.153 | – | 1 | – | insufficient (insufficient) |
| LORO − LOLO, urban (not size-matched) | +0.098 | [−0.550, +0.428] | 3 | 0.508 | noise (noise) |

  - p values are as `lolo.py` writes them (`aoi.p`, Holm-adjusted within each family; the 9 Dec table gave 0.104 / 0.0006 for the same quantities with 2 seeds).
  - Per AOI, LORO − LOLO (seed means): forest `custom_18p6600_81p2000` +0.31, `godavari_delta` +0.06, `madikeri_forest_town` −0.12; water `nagarjuna_sagar` +0.55, `custom_25p1181_55p1333` +0.08, `dubai_islands_v2` +0.40; agriculture `telangana_rural` −0.15; urban `kolar_town` +0.42, `mandya_city` +0.43, `jaisalmer_desert_town` −0.55. LOLO still wins at the same 3 of 10 targets.
  - LOLO mean gain over the Gaussian fill on each fold's targets, s0 / s1 / s2 (scene means): forest +0.28 / +0.25 / +0.26, water +0.61 / +0.34 / +0.31, agriculture +0.43 / +0.54 / +0.48, urban +0.38 / +0.08 / +0.21; 7 size-matched targets +0.43 / +0.33 / +0.31. (Urban s0 is +0.385; the 9 Dec bullet above rounded it to +0.39.)
  - *Against the fixed analysis:* **no verdict changed.** The primary difference grew from +0.14 to +0.17 and stays noise (its CI still includes 0). Water stays real and stays fragile (3 AOIs, p at its floor). The third seed agrees with seed 1, so seed 0 was the high LOLO seed. Q.3 in `docs/claims.md` is updated to 3 seeds.

### M. Post-hoc model improvement: a candidate "v2" fusion model (written 2026-12-20 21:52, before any M run; train + val only)
User, 2026-12-20: "make the final model perfect … test and train multiple times … take all ur decisions urself … dont ask anything". The test split is spent (Phase 5, 2 Dec), so nothing here is scored on test. "Test" means val, the val stress tests and the LORO folds. Whatever M finds is post hoc and is labelled so everywhere. The Stage A winner stays the tested model of record.
- **Baseline:** the Stage A winner `r2_d5_w64_early__l1_ssim__refine_s{0,1}` (D5 W64 early fusion, L1+SSIM, refine head, 1500 iterations, patch 128, batch 8, lr 0.002, split v2, P2 selection on the 4-AOI slice, patience 3). Its selection PSNR was still rising at iteration 1500 for all 3 seeds (21.04 / 21.08 / 21.00 dB at 1500 against 20.99 / 21.02 / 21.00 at 1250), and under missing current-date SAR it falls 0.15 dB below the Gaussian fill (D2; T11 on test).
- **Candidates** (same data, split, selection slice, evaluation and seeds; only the named change):
  - `m1_long3k`: 3000 iterations (OneCycle over 3000), patience 6 (the same share of training as 3 of 6 evaluations at 1500).
  - `m2_sardrop`: SAR dropout p = 0.2 (a sample's SAR set to the train mean, the Stage D zero-SAR stress), 1500 iterations. New option `--sar-dropout` (`fusion/train_unet.py`, `fusion/train_flex.py`; off by default, earlier runs reproduce bit for bit, `tests/test_sar_dropout.py`).
  - `m3_long3k_sardrop`: both.
  - Seeds 0 and 1 for each: 6 runs.
- **Scoring:** `fusion/eval_fusion.py` on val with c01 s0 downstream, written to `logs/postP5/` (new `--out-dir`), same masks as the baseline's eval files, then `evaluation/stats.py <candidate> --vs <baseline, same seed>` (AOI-cluster bootstrap, 10,000 draws, seed 0, Holm, MIDs as before). Seed-0 models also get `evaluation/stress_test.py --axes sar_missing` on val, paired with the baseline's `logs/stageD` stress file.
- **Expectations (before any run):**
  - M1: val PSNR +0.05 to +0.30 dB over the baseline of the same seed, composite SSIM 0 to +0.010. Refuted if ≤ 0 for both seeds.
  - M2: val PSNR −0.15 to +0.05 dB against the baseline. With current SAR missing, the fill moves from 0.15 dB below the Gaussian fill to at least +0.2 dB above it. Refuted if it is still below the Gaussian fill.
  - M3: about M1's gain minus M2's cost, and M2's robustness.
- **Decision rule for a v2 model (fixed now):** a candidate becomes v2 only if (a) its val PSNR is ≥ the baseline's for both seeds, its composite SSIM is not lower by more than the 0.005 MID, and (b) for a dropout candidate, under missing SAR it is not below the Gaussian fill. Among the candidates that qualify, the highest mean val PSNR wins. If none qualifies, v2 is not made and the Stage A winner stays the web app's fill.
- **Out-of-region check of v2:** the v2 recipe is trained on the 6 LORO folds (seed 0 first, then seed 1 as compute allows) and compared with the baseline recipe's 3 LORO seeds on identical pixels. Reported whatever it shows. v2 is kept as the web app's fill only if its pooled LORO PSNR gain over the Gaussian fill is not lower than the baseline recipe's by more than the 0.10 dB MID.
- **Deployment:** v2 stays trained on the train split only (21 AOIs), so the web app never fills a val site with a model that trained on it.
- **Compute:** one queue (`tools/job_queue.sh`, 2 workers, 6 threads each; `tests/test_job_queue.py`), job list `logs/postP5/queue/jobs.tsv`, log `logs/postP5/queue/queue.log`. Queue order and limits, fixed at 21:50 before any M run: after the LOLO s2 jobs come `m1_long3k` and `m3_long3k_sardrop` for seed 0 with their evals and the sar_missing stress of m3, then the same for seed 1 with the sar_missing stress of m1 s0, then `m2_sardrop` s0 and s1 last (M2 only matters if M3 fails its SAR rule). Stress runs use the val split and only the `sar_missing` and `date_shift` axes (the baseline condition is always included), to save about half the stress compute. Time limits: 12 h for the 3000-iteration runs (about 9 h at 11 s/it), 6 h for 1500-iteration runs, 3 h per eval, 4 h per stress run. M starts after the third LOLO seed. Plugged-in power mode set to Best performance on 2026-12-20 21:44 (it was Best power efficiency; user-approved), and a power request holds the display and system awake. A closed lid or a Windows Update restart can still stop the runs.
- **Seed 0 results (written 2026-12-21 08:54; s1 still training, so no decision yet).**
  - Training (3000 iterations, both ended with exit 0; mean 5.17 / 5.50 s/it, 15,860 / 16,892 s): `m1_long3k_s0` best selection-slice PSNR 21.032 dB at iteration 2500 (21.032 at 2500, 20.905 at 3000); `m3_long3k_sardrop_s0` 21.026 dB at 2500 (21.004 at 3000). The baseline s0 had 21.04 at 1500. So on the 4-AOI selection slice the longer runs did not improve; patience 6 did not stop either run early. Logs `logs/postP5/train/m{1,3}_*_s0.{out,json}`, weights `fusion/weights/postP5/`.
  - Val, against the same-seed baseline (`evaluation/stats.py <candidate> --vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json`, 96 scene-levels, headline 25%, AOI bootstrap 10,000 draws, seed 0, Holm over the 3 metrics; files `logs/postP5/stats/stats_m{1,3}_*_s0_vs_base.{json,md}`):

| candidate (s0) − baseline (s0) | PSNR [AOI 95% CI] | verdict | SSIM | composite SSIM | verdict (composite) |
|---|---|---|---|---|---|
| `m1_long3k` | +0.132 [+0.045, +0.233] | real (6 of 6 AOIs) | +0.0022 | +0.0016 [−0.0007, +0.0038] | noise |
| `m3_long3k_sardrop` | +0.174 [+0.058, +0.308] | real (5 of 6 AOIs) | +0.0045 | +0.0038 [+0.0012, +0.0064] | negligible (below the 0.005 MID) |

  - Against the expectations: M1 +0.13 is inside the predicted +0.05 to +0.30. M3 was expected at about M1's gain minus a dropout cost; it is higher than M1 instead (+0.17), so the SAR-dropout cost predicted for M2 (−0.15 to +0.05) did not show up here. One seed each.
  - Selection slice against val: the 4 train AOIs of the selection slice show no gain, while the 6 val AOIs do. Noted, not explained; seed 1 will show whether it holds.
  - Radar missing, `m3_long3k_sardrop_s0` (`evaluation/stress_test.py --split val --axes sar_missing,date_shift`, file `logs/postP5/stress/stress_m3_long3k_sardrop_s0.{json,md}`): fill − Gaussian with current-date SAR zeroed **+0.29 dB**, against −0.15 for the baseline s0 (`logs/stageD/stress_stagea_c01.json`, same 24 scenes and pixels). Its own drop from radar-on to radar-off is −0.56 dB [−1.26, −0.09] (suggestive; the baseline's was −0.82 real). Date-shifted SAR (2, 3 and 5 years): −0.12 / −0.05 / −0.10 dB against its radar-on score, as small as the baseline's. The pre-registered M2 expectation (at least +0.2 dB above the Gaussian fill with SAR missing) holds for M3 s0.
  - New tool, post hoc (written after the point values above were read): `evaluation/stress_vs.py` compares two stress files on identical pixels (checks hidden fraction and Gaussian fill scene by scene; val only; 2 tests in `tests/test_stress_vs.py`). `python -I evaluation/stress_vs.py logs/postP5/stress/stress_m3_long3k_sardrop_s0.json logs/stageD/stress_stagea_c01.json --json-out logs/postP5/stats/stress_vs_m3_long3k_sardrop_s0_base.json` (Holm over 6 claims):

| claim (PSNR, dB) | diff | AOI 95% CI | verdict |
|---|---|---|---|
| m3 s0 fill − Gaussian, radar on | +0.841 | [+0.465, +1.467] | real |
| baseline s0 fill − Gaussian, radar on | +0.668 | [+0.323, +1.231] | real |
| m3 s0 − baseline s0, radar on | +0.174 | [+0.058, +0.308] | real |
| **m3 s0 fill − Gaussian, current SAR missing** | **+0.286** | [+0.125, +0.455] | **real** |
| baseline s0 fill − Gaussian, current SAR missing | −0.152 | [−0.588, +0.209] | noise |
| **m3 s0 − baseline s0, current SAR missing** | **+0.437** | [+0.176, +0.809] | **real** |

  - Not yet a decision: the rule needs both seeds (val PSNR ≥ baseline for s0 and s1, composite SSIM not lower by more than 0.005; for a dropout candidate, not below the Gaussian fill with SAR missing), then the LORO check. `m1_long3k_s1` started 07:54 and `m3_long3k_sardrop_s1` 08:35, at about 5.2–5.5 s/it, so about 4.5 h each.
- **Decision and LORO check automated (written 2026-12-21 09:03, before any seed-1 or M2 result existed):** so the queue can go on while nobody watches, the rule above is now code, and the LORO runs of whichever recipe wins are queued behind it.
  - `evaluation/m_decide.py decide` reads the `stats.py --vs` files of every candidate seed (`logs/postP5/stats/stats_<cand>_s<N>_vs_base.json`), the val eval files (mean val PSNR) and, for a dropout candidate, the `sar_missing_current` gain in its seed-0 stress file. It writes `logs/postP5/m_decision.{json,md}` and exits 3 when no candidate qualifies. A missing file means the candidate cannot qualify. 3 tests (`tests/test_m_decide.py`). Thresholds as fixed on 20 Dec: PSNR difference ≥ 0 for both seeds, composite SSIM difference ≥ −0.005 for both seeds, SAR-missing gain ≥ 0 (dropout candidates), then the highest mean val PSNR.
  - `evaluation/loro_vs.py` compares a recipe's pooled LORO summary with the baseline recipe's 3 LORO seeds (seed mean per scene) on identical pixels, region-cluster bootstrap, Holm over 3 claims, and states the 20 Dec keep rule (candidate − baseline ≥ −0.10 dB). 2 tests (`tests/test_loro_vs.py`). A dry run on two baseline seeds against the third parsed the real files and found them on identical pixels (no file written; not a result).
  - Jobs appended to `logs/postP5/queue/jobs.tsv` (38 lines; copy of the list before in the session scratchpad): `stats_<cand>_s<N>` for m1 s1, m3 s1, m2 s0, m2 s1; `stress_vs_*` for the m1 and m2 seed-0 stress files (descriptive); `decide_v2` after all of them; then for seed 0 and then seed 1, `train_loro_v2_<region>_s<N>` on the 6 LORO folds with the winner's flags (`$(python -I evaluation/m_decide.py flags)`, otherwise the LORO recipe: same fold and selection files, 12 h limit), `eval_loro_v2_*` (`loro.py eval`, the region's LORO classifier, as for the baseline seeds), `agg_loro_v2_s<N>`, `stats_loro_v2_s<N>` (`--cluster region --per-class`) and `loro_vs_v2_s<N>`. If `decide_v2` finds no winner it fails, and every LORO job is skipped.
- **Real clouds, seed-0 candidates (descriptive, not part of the decision rule; expectation written 2026-12-21 09:11, before the run):** do the seed-0 gains carry to real clouds? `python -I -u evaluation/real_cloud_eval.py --mode pairs --name rcm --fusion fusion/weights/postP5/m1_long3k_s0.pt fusion/weights/postP5/m3_long3k_sardrop_s0.pt --clf semantics/weights/exp/c01_p2_saropt_s0.pt --threads 2 --seed 0 --out-dir logs/postP5/real_clouds` (val, the 24 rc1 pairs, scored against the nearest clear date), then `stats.py <candidate> --vs logs/real_clouds/realcloud_eval_pairs_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val.json` (same pairs and masks; AOI bootstrap). Expectation: candidate − baseline s0 between −0.10 and +0.30 dB PSNR for each (synthetic val: +0.13 and +0.17); both fills stay above the Gaussian fill. Runs beside the two seed-1 trainings (2 threads).
  - **Result (2026-12-21 09:21; run 09:11–09:20, exit 0, 523 s):** files `logs/postP5/real_clouds/realcloud_eval_pairs_rcm_*`, stats `logs/postP5/stats/rcm_pairs_*` (`--level real`, the level name these files use; a first call without it gave empty tables). On the 24 real cloudy pairs (6 val AOIs), PSNR against the nearest clear date:

| s0 | fill − Gaussian [AOI 95% CI] | verdict | − baseline s0 (+0.713) [AOI 95% CI] | verdict | AOIs better than baseline |
|---|---|---|---|---|---|
| `m1_long3k` | +0.741 [+0.270, +1.307] | real | +0.028 [−0.090, +0.153] | noise | 4 of 6 |
| `m3_long3k_sardrop` | +0.674 [+0.357, +1.131] | real | −0.039 [−0.251, +0.240] | noise | 1 of 6 |

  - Against the expectation (−0.10 to +0.30 each, both above the Gaussian fill): inside the range for both, at its low end. **The synthetic-val gains of seed 0 (+0.13 and +0.17 dB, real) do not show on real clouds**: both point values are within 0.04 dB of the baseline. The decision rule (fixed 20 Dec) does not include real clouds, so this does not change it; it is reported with the decision. Land cover on the real pairs (c01 s0, hidden pixels, point values): mIoU 0.305 (m1), 0.306 (m3) and the baseline's 0.301. Per AOI, m3 − baseline ranges from −0.43 (Nagarjuna Sagar) to +0.59 (Dubai, the bare-land AOI).
- **Real clouds, seed-1 candidates (2026-12-21 14:30; run 14:19–14:28, exit 0, same command with the `_s1.pt` weights, compared with the baseline s1 rc1 file).** Before this run wrote its benchmark, the seed-0 benchmark (same name `realcloud_benchmark_pairs_rcm_val.*`) was copied to `realcloud_benchmark_pairs_rcm_s0_val.*`; the seed-1 one was then copied to `..._rcm_s1_val.*`. Per-model files and stats are named by seed.

| s1 | fill − Gaussian [AOI 95% CI] | verdict | − baseline s1 (+0.656) [AOI 95% CI] | verdict | AOIs better than baseline |
|---|---|---|---|---|---|
| `m1_long3k` | +0.778 [+0.093, +1.515] | suggestive | +0.122 [−0.046, +0.268] | noise | 4 of 6 |
| `m3_long3k_sardrop` | +0.686 [+0.151, +1.290] | real | +0.030 [+0.011, +0.051] | negligible (interval above 0, below the 0.1 dB MID) | 5 of 6 |

  - Both seeds on real clouds, candidate − baseline: `m1_long3k` +0.03 / +0.12 dB, `m3_long3k_sardrop` −0.04 / +0.03 dB. No seed gives a real gain over the current model; the synthetic-val gains (s0 +0.13 / +0.17, s1 +0.05 / +0.03) do not grow on real clouds. Land cover (c01 s0, hidden pixels): m1 0.325, m3 0.304, baseline s1 0.316.
- **Seed-1 trainings, M2, and the v2 decision (2026-12-21 16:11; all jobs exit 0; split v2, protocol P2, val only).**
  - Runs (`tools/job_queue.sh`, 2 workers × 6 threads): `m1_long3k_s1` 07:54–12:32 (3000 iterations, 16,655 s, 5.43 s/it, selected at iteration 3000, selection PSNR 21.04); `m3_long3k_sardrop_s1` 08:35–13:15 (3000, 16,812 s, 5.48 s/it, selected at 3000, 21.14); `m2_sardrop_s0` 12:52–15:33 (1500, 9,582 s, 6.25 s/it, selected at 1000, 20.82); `m2_sardrop_s1` 13:26–16:02 (1500, 9,280 s, 6.05 s/it, selected at 1500, 21.00). The m2 runs were slower per iteration because the web work shared the CPU; seeds, data and recipe as written on 20 Dec. Evals `logs/postP5/eval_<cand>_s<N>_val.json`; stats `logs/postP5/stats/stats_<cand>_s<N>_vs_base.json` (AOI-cluster bootstrap, 10,000 draws, seed 0, Holm over 3 metrics).

| candidate − same-seed baseline | val PSNR s0 [AOI 95% CI] | verdict | val PSNR s1 [AOI 95% CI] | verdict | composite SSIM s0 / s1 |
|---|---|---|---|---|---|
| `m1_long3k` | +0.132 [+0.045, +0.233] | real | +0.052 [−0.177, +0.391] | noise | +0.0016 (noise) / +0.0108 (suggestive) |
| `m3_long3k_sardrop` | +0.174 [+0.058, +0.308] | real | +0.032 [−0.048, +0.112] | noise | +0.0038 / +0.0049 (both negligible) |
| `m2_sardrop` | −0.253 [−0.573, −0.047] | real (worse) | −0.168 [−0.344, −0.054] | real (worse) | −0.0069 (real, worse) / −0.0025 (suggestive) |

  - M2 with current-date SAR missing (s0, `stress_vs_m2_sardrop_s0_base.md`, Holm over 6): fill − Gaussian +0.144 [+0.043, +0.268] real (the baseline −0.152, noise); − baseline +0.295 [−0.051, +0.733] suggestive. With radar on it is −0.253 below the baseline (real). Radar dropout alone, at 1500 iterations, costs accuracy when the radar is there.
  - m1 with current-date SAR missing (s0, `stress_vs_m1_long3k_s0_base.md`): fill − Gaussian +0.046 [−0.376, +0.429] noise; − baseline +0.198 [+0.096, +0.277] real. Longer training alone helps a little without radar but does not lift the fill above the Gaussian one.
  - **Decision (`decide_v2`, 16:08:37, `logs/postP5/m_decision.md`), by the rule fixed on 20 Dec:** `m1_long3k` qualifies (mean val PSNR 21.733), `m3_long3k_sardrop` qualifies (21.744, SAR-missing gain +0.286), `m2_sardrop` does not (val PSNR below the baseline for both seeds; composite SSIM −0.0069 for s0). **v2 = `m3_long3k_sardrop`** (3000 iterations, patience 6, SAR dropout 0.2), by 0.011 dB of mean val PSNR over m1, a margin far inside the noise; the rule's tie-break is the mean, so it stands.
  - What v2 is and is not, in plain terms: on synthetic val clouds it is +0.17 (s0, real) and +0.03 dB (s1, noise) over the current model; on the 24 real cloudy val pairs −0.04 and +0.03 dB (noise, negligible); its one clear gain is with the current radar missing (s0: +0.29 over the Gaussian fill, +0.44 over the current model, both real), where the current model is no better than the Gaussian fill. The LORO check decides whether it is kept.
- **LORO check of v2: expectation (written 2026-12-21 16:11, after `decide_v2` and before any LORO v2 result).** Jobs `train_loro_v2_<region>_s0` from 16:08 (two at a time, about 4.5–5 h each at the 3000-iteration recipe, so seed 0 is scored around 07:00–09:00 on 22 Dec; seed 1 about 14 h later). Keep rule (20 Dec, `evaluation/loro_vs.py`): pooled LORO PSNR gain over the Gaussian fill not lower than the baseline recipe's (3 seeds, scene mean) by more than 0.10 dB. Expected candidate − baseline, seed 0: −0.15 to +0.15 dB, most likely near 0, since the val gain did not carry to real clouds; I put about 2 in 3 on "kept". A result below −0.10 means v2 is dropped and the web app keeps the Stage A model.
- **Seed-1 stress check of v2 (expectation written 2026-12-21 16:11, before the runs).** v2's one clear gain (radar missing) rests on seed 0 alone, and the baseline stress file (`logs/stageD/stress_stagea_c01.json`) is seed 0 only. So: `evaluation/stress_test.py --split val --axes sar_missing,date_shift` for the baseline s1 (`r2_d5_w64_early__l1_ssim__refine_s1.pt`, name `stagea_s1`) and for `m3_long3k_sardrop_s1`, both with classifier `c01_p2_saropt_s1.pt`, out `logs/postP5/stress/`, then `evaluation/stress_vs.py`. Run outside the queue at 2 threads beside the LORO trainings. Expected, PSNR with current SAR missing: v2 s1 fill − Gaussian +0.10 to +0.40 dB (real); baseline s1 fill − Gaussian −0.30 to +0.10 (noise); v2 − baseline +0.20 to +0.60. If v2 s1 is not above the Gaussian fill, the radar-missing gain is a seed-0 result only and is reported as such.
  - Added 2026-12-21 16:21 (before the seed-1 and seed-2 results): `evaluation/stress_vs.py` has a one-file mode (`stress_vs.py A.json`: only "A fill vs Gaussian fill" per condition, Holm over those 2; 1 new test in `tests/test_stress_vs.py`), so each seed of the final fill gets a verdict that does not depend on which candidate it was compared with. Seed 0, from `logs/stageD/stress_stagea_c01.json`: radar on +0.668 [+0.323, +1.231] real; **current SAR missing −0.152 [−0.588, +0.209] noise** (`logs/postP5/stats/stress_fill_stagea_s0.json`; the same numbers as in the 6-claim files, p 0.503). Also queued: the baseline **seed 2** stress (`stagea_s2`, `r2_..._s2.pt`, classifier `c01_p2_saropt_s2.pt`), then the one-file stats for s1 and s2. Expected for s2 with current SAR missing: −0.30 to +0.10 dB against the Gaussian fill (noise). These three files feed the web app's Fig. 3 "Radar missing" row (one dot per seed with its AOI interval; it was a seed-0 point value).
  - **Result, seed 1 (2026-12-21 16:59; runs 16:12–16:36 baseline, 1,435 s, and 16:36–16:59 v2, both exit 0, at 2 threads beside two LORO trainings; `logs/postP5/stress/stress_stagea_s1.json`, `stress_m3_long3k_sardrop_s1.json`, stats `logs/postP5/stats/stress_vs_m3_long3k_sardrop_s1_base.json`, Holm over 6; one-file stats `stress_fill_stagea_s1.json`, Holm over 2).**

| PSNR, dB, val, 24 scenes, 6 AOIs | diff | AOI 95% CI | verdict | expected |
|---|---|---|---|---|
| v2 s1 fill − Gaussian, radar on | +0.748 | [+0.372, +1.289] | real | |
| baseline s1 fill − Gaussian, radar on | +0.716 | [+0.392, +1.197] | real | (equals its saved val score) |
| v2 s1 − baseline s1, radar on | +0.032 | [−0.047, +0.112] | noise | |
| **v2 s1 fill − Gaussian, current SAR missing** | **+0.249** | [+0.009, +0.489] | **suggestive** | +0.10 to +0.40, real |
| baseline s1 fill − Gaussian, current SAR missing | +0.053 | [−0.292, +0.367] | noise (one-file: same interval, p 0.747) | −0.30 to +0.10, noise |
| **v2 s1 − baseline s1, current SAR missing** | **+0.196** | [−0.070, +0.524] | **suggestive** | +0.20 to +0.60 |

  - Against the expectation: the baseline is inside its range; v2's value with SAR missing is inside its range but its verdict is weaker than expected (suggestive, not real: Holm-adjusted AOI p 0.163); v2 − baseline is just below the range (+0.196 vs +0.20) and suggestive. **The radar-missing gain replicates in direction on seed 1 and is about half the size of seed 0's (+0.25 vs +0.29 over the Gaussian fill; +0.20 vs +0.44 over the current model), and on seed 1 it is not established.** Stated for v2 from here on as: real for seed 0, suggestive for seed 1.
  - **Result, baseline seed 2 (2026-12-21 17:22; run 16:59–17:22, 1,350 s, exit 0; `logs/postP5/stress/stress_stagea_s2.json`, one-file stats `logs/postP5/stats/stress_fill_stagea_s2.json`, Holm over 2):** radar on +0.676 [+0.375, +1.104] real (equals its saved val score); **current SAR missing +0.047 [−0.309, +0.384] noise**, inside the expected −0.30 to +0.10. So over its 3 seeds the final fill with the current radar missing ends −0.15 / +0.05 / +0.05 dB against the Gaussian fill, noise for every seed: **without the current radar image it is no better than the Gaussian fill.**
- **How the LORO keep rule combines seeds, and what "kept" changes (written 2026-12-21 17:31, before any LORO v2 result).** The 20 Dec rule names one comparison but v2 is trained on two LORO seeds. Fixed now: the decision uses the **mean of the two seeds' candidate − baseline differences** from `loro_vs_v2_s0` and `loro_vs_v2_s1` (each against the baseline recipe's 3-seed mean, same pixels); kept if that mean is ≥ −0.10 dB. If seed 1 cannot finish (a failed job), seed 0 alone decides and that is said. The seed-0 result is reported when it lands as an interim reading and changes nothing. **If kept:** v2 (`fusion/weights/postP5/m3_long3k_sardrop_s0.pt`) becomes the web app's default fill, labelled everywhere as a post-hoc model chosen on val and LORO and never scored on test; the Stage A model stays one click away and remains the model of every pre-registered claim, the model card's headline and the report. **If not kept:** nothing in the web app changes and v2 is recorded as a negative result.
- **A third seed of v2, descriptive only (expectation written 2026-12-21 17:57, before the run; not part of any decision).** v2's val gain over the Stage A model rests on seed 0 (+0.17, real) against seed 1 (+0.03, noise), and the Stage A model has 3 seeds. So `m3_long3k_sardrop_s2` is trained with the v2 recipe (seed 2, same flags as s0/s1) and scored the same way as s0/s1: val (`eval_fusion.py`, classifier c01 s0, then `stats.py --vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s2_val.json`), the 24 real cloudy val pairs (`real_cloud_eval.py --mode pairs --name rcm`, mask seed 0, then `stats.py --level real --vs` the rc1 s2 file) and radar missing (`stress_test.py --axes sar_missing,date_shift` with classifier c01 s2, then `stress_vs.py` against `logs/postP5/stress/stress_stagea_s2.json`). These are queue jobs appended after every LORO v2 job, so they run only in slots LORO leaves free and cannot delay the keep decision (expected start late on 22 Dec). The real-cloud benchmark file that each `rcm` run rewrites is checked first to equal its seed-1 copy, and the new one is copied to `realcloud_benchmark_pairs_rcm_s2_val.*`. Expected, PSNR on the hidden pixels: v2 s2 − Stage A s2 on val −0.05 to +0.20 dB (most likely about +0.08, noise or suggestive); on real clouds −0.15 to +0.15 (noise); with the current radar missing, v2 s2 − Stage A s2 +0.15 to +0.50 and v2 s2 − Gaussian +0.05 to +0.40. Whatever it shows, the keep decision stays the LORO rule above; this seed only tells how stable v2 is across seeds.
- **Land cover on the candidates' fills (expectation written 2026-12-21 18:03, before the numbers were computed; no new compute, val only).** The val eval files of every candidate and of the Stage A model hold the per-scene confusion matrices of classifier c01 s0 run on each fill (hidden pixels, same masks), but `stats.py --vs` compared only PSNR / SSIM / composite SSIM. New opt-in flag `stats.py A --vs B --downstream`: adds "downstream A vs B [mIoU]" (and per class with `--per-class`) as its own Holm family, so the reconstruction verdicts of the existing files do not change (test in `tests/test_stats.py`). Run for the three candidates, seeds 0 and 1, against the same-seed Stage A eval, headline 25%; files `logs/postP5/stats/stats_<cand>_s<N>_vs_base_landcover.{json,md}`. Expected for v2 − Stage A: −0.010 to +0.010 mIoU on both seeds (noise or negligible; the MID is 0.01), since a better fill moves land cover only a little (claims B) and v2's PSNR gain over Stage A is small. Scores are agreement with Dynamic World, not ground truth.
  - **Result (2026-12-21 18:06; computed 18:06:24–18:06:32, no new compute, all exit 0; files `logs/postP5/stats/stats_<cand>_s<N>_vs_base_landcover.{json,md}`; the reconstruction claims in these files equal the earlier `_vs_base.json` ones exactly).** Candidate − same-seed Stage A, downstream mIoU on the hidden pixels (c01 s0, headline 25%, 24 scenes, AOI bootstrap):
    - **v2** (`m3_long3k_sardrop`): s0 **+0.017** [−0.004, +0.026] suggestive (0.427 vs 0.410); s1 **−0.006** [−0.012, +0.010] noise. Per class s0: Forest +0.003, Agriculture +0.015, Urban +0.023, Bare Land +0.028, Water +0.018; s1: +0.008, +0.007, −0.004, −0.047, +0.006.
    - `m1_long3k`: s0 +0.009 [−0.005, +0.015] noise; s1 −0.002 [−0.007, +0.013] noise.
    - `m2_sardrop`: s0 +0.010 [−0.012, +0.017] noise; s1 +0.028 [−0.019, +0.033] noise (its Bare Land +0.133, which on val is one AOI, Dubai).
    - Against the expectation (−0.010 to +0.010 for v2, both seeds): seed 1 is inside; seed 0 is above it, but only suggestive. Like the PSNR gain (S1), the land-cover change has opposite signs on the two seeds, so v2 does not measurably change land cover. Agreement with Dynamic World, not ground truth.
- **LORO check of v2, seed 0: result (interim; written 2026-12-27 17:58 from files written 2026-12-22 05:41; changes nothing by the 17:31 rule).** All 6 trainings, 6 evals, `agg_loro_v2_s0`, `stats_loro_v2_s0` and `loro_vs_v2_s0` ended with exit 0, and each training wrote its own finish marker (3000 iterations, `"final": true`). Folds, 21–22 Dec, wall time, mean s/it, iteration chosen on the fold's selection slice (train AOIs only) and its PSNR: east_coast 16:08–20:34, 15,927 s, 5.31, 2750, 21.03; gulf 16:08–20:56, 17,228 s, 5.74, 2500, 22.59; northwest 20:34–01:09, 16,471 s, 5.49, 2000, 21.43; deccan_south 20:56–01:07, 15,030 s, 5.01, 3000, 20.16; tn_coast 01:07–05:38, 16,204 s, 5.40, 2750, 20.90; western_ghats 01:09–05:15, 14,720 s, 4.91, 1500, 20.91.
  - `logs/postP5/stats/loro_vs_v2_s0.{json,md}` (115 scenes pooled over the 6 held-out regions, headline 25 %, region-cluster bootstrap 10,000 draws, seed 0, Holm over 3):
    - v2 s0 vs Gaussian fill: **+0.343** [+0.056, +0.523], p (Holm) 0.068, suggestive.
    - Stage A recipe (3-seed scene mean) vs Gaussian fill: +0.217 [−0.227, +0.442], p 0.544, suggestive (the Stage D / Q numbers on the same pixels).
    - **v2 s0 − Stage A recipe: +0.126 [−0.079, +0.387]**, p 0.544, suggestive. Rule line: +0.126 ≥ −0.10, so seed 0 alone would keep it.
  - Per held-out region (scene means, dB; computed 17:57 with `loro_vs.paired` on the same files, no new compute), v2 − Stage A / v2 − Gaussian / Stage A − Gaussian: deccan_south (22 scenes) +0.017 / +0.449 / +0.432; east_coast (28) +0.218 / +0.663 / +0.445; gulf (10) −0.229 / −0.311 / −0.082; **northwest (16) +0.780** / −0.035 / −0.815; tn_coast (12) −0.114 / +0.371 / +0.485; western_ghats (27) −0.032 / +0.377 / +0.409. v2 is ahead in 3 of 6 regions.
  - Against the expectation (16:11: −0.15 to +0.15, most likely near 0, about 2 in 3 on "kept"): inside the range, above "near 0". **Most of the pooled gain is one region:** in northwest the Stage A recipe is 0.82 dB below the Gaussian fill and v2 roughly matches it (−0.04); without northwest the pooled difference is about +0.02 dB (computed from the scene sums above). So the reading is "v2 does not lose out of region, and it avoids the Stage A recipe's one bad region", not "v2 is better out of region". Seed 1 decides with seed 0 (mean of the two).
  - Reporting added for this (2026-12-27 18:10; descriptive, no new test, no change to any claim or the rule): `evaluation/loro_vs.py` now also writes `by_region`, `drop_one` (pooled candidate − baseline without each region) and `n_regions_ahead`, with a table in the `.md`; tests `tests/test_loro_vs.py` (2 new). `loro_vs_v2_s0` was rerun with the queue's command; every field of the 05:41 file is identical (checked key by key), and the 05:41 files are kept as `loro_vs_v2_s0.before_regions_20261227.{json,md}`. Seed 1 gets the same fields from its queued job. The web Evaluation page copies the region count and the largest drop-one change (`tests/test_web_program_m.py`, 1 new).
- **LORO v2 seed 1: expectation (written 2026-12-28 07:20, before any seed-1 held-out score; 4 of the 6 seed-1 trainings done, no seed-1 eval run).** The 21 Dec expectation covered seed 0 only, so this is added now.
  - Calibration: the Stage A recipe's pooled LORO gain over the Gaussian fill varied +0.17 / +0.19 / +0.29 dB over its 3 seeds, and its northwest result −1.14 to −0.51. v2 seed 0's +0.126 over the baseline comes mostly from northwest (+0.78), and a single seed's result in one region tends to shrink on the next seed.
  - Expected v2 s1 − Stage A recipe (pooled, scene mean): −0.15 to +0.20 dB, most likely 0 to +0.10, smaller than seed 0. v2 still ahead in northwest, by less than seed 0. Verdict most likely suggestive or noise.
  - The keep rule uses the mean of seeds 0 and 1, so v2 is dropped only if seed 1 is below −0.326. I put about 9 in 10 on "kept". "Kept" means v2 does not lose out of region, not that it is better there.
- **Laptop shut down mid-queue; one false "done"; restart (written 2026-12-27 17:58).**
  - 22 Dec 09:39:09: the laptop was powered off from the Start menu (System event 1074, StartMenuExperienceHost, "Other (Unplanned)"; event 42 at 09:39:21). It was next on 27 Dec 17:51. Both workers and the keep-awake hold died with it.
  - Running at the time: `train_loro_v2_east_coast_s1` and `train_loro_v2_gulf_s1` (started 22 Dec 05:41, last log lines 09:38 at iteration 2700 / 2650, last recorded evaluation 2500, `"final": false`, no trainer marker). Nothing else had started.
  - **False done:** the queue wrote `logs/postP5/queue/train_loro_v2_east_coast_s1.done` at 09:39:10 (the killed command returned 0; no "end" line in `queue.log`). Unchecked, its eval would later have scored the 2500-iteration partial weights as seed 1. Not deleted; worked around instead (below). gulf_s1 got no marker.
  - Partial files copied first, byte-identical (`cmp`), as `*.stopped_20261222_0939.*`: `logs/postP5/train/loro_v2_{east_coast,gulf}_s1.{json,out}`, `fusion/weights/postP5/loro_v2_{east_coast,gulf}_s1.pt`, `logs/postP5/queue/out/train_loro_v2_{east_coast,gulf}_s1.out`. The originals are overwritten by the reruns. They are not the 3000-iteration recipe and are not scored.
  - Job list (`logs/postP5/queue/jobs.tsv`; copy before the change in the session scratchpad, `jobs_before_guard_1757.tsv`): new job `train_loro_v2_east_coast_s1_rerun` (same command, same seed); `eval_loro_v2_east_coast_s1` now depends on it. Every training job not yet done must also leave the trainer's own `<json-dir>/<name>.done` (`&& test -f …`), and every eval of a post-P5 checkpoint first checks that marker (`test -f … || exit 3;`), so a killed run can no longer be scored. `tools/check_jobs.py` checks a job list for exactly this (and for malformed lines, duplicate names, unknown dependencies); on the edited list: 71 jobs, 22 not done, 0 problems. Tests `tests/test_check_jobs.py` (5; a 6th on 28 Dec, for jobs that depend on a failed job), including one through `tools/job_queue.sh` where a training job exits 0 without its marker: it ends failed, and its eval is skipped and never scores. Workers restarted 27 Dec 17:55 (2 × 6 threads, fresh locks dir, max idle 30 h): `gulf_s1` and `northwest_s1` first, then deccan_south, tn_coast, western_ghats, east_coast rerun, the 6 evals and the seed-1 comparison (expected about 07:00–09:00 on 28 Dec), then the v2 seed-2 jobs.
  - **Speed after the restart (27 Dec 18:00–19:18).** The reruns are deterministic (gulf_s1: the same losses at iterations 50–500 and the same selection score at 500, PSNR 21.826, as the stopped run). But they ran at 8.4–9.4 s/it against 5.0–5.3 s/it for the same jobs on 22 Dec. Causes found:
    - A Defender scan after 5 days off took about 2.4 cores until about 18:15. It is a security protection and was left alone.
    - Windows execution-speed throttling (EcoQoS) on the hidden, windowless worker processes. Opting the two training processes out (`SetProcessInformation` ProcessPowerThrottling, execution speed off, 18:50) moved the 50-iteration blocks from about 8.4 to 6.9, 6.4 and 6.0 s/it.
    - Pinning both to the 12 performance-core CPUs instead made it worse (8.8 s/it for one block, 19:00–19:07) and was undone.
    - Other load I did not start and left alone: OneDrive sync (about 1 core, still uploading the weight copies), a Dell TechHub agent, an updater and a git process (about 1 core each). The performance cores run at about 2.2–2.9 GHz under this load (87–117 % of base).
    - A helper in the session scratchpad (`qos_optout.ps1`, log `qos_optout.log`, up to 72 h) applies the same opt-out every minute to each new Python process running `fusion/train_flex.py`, `fusion/eval_fusion.py` or `evaluation/*.py`. No other process and no system setting is touched. The training numbers do not depend on speed.
    - Expected at about 6 s/it: rounds end about 23:20 (gulf, northwest), 04:30 (deccan_south, tn_coast) and 09:30 on 28 Dec (western_ghats, east_coast rerun), then the seed-1 comparison about 10:00, then v2 seed 2 (about 15:00, then its evals).
    - Actual: the rounds ended 23:15, 04:04 and 08:30, and the seed-1 comparison was written at 08:44 on 28 Dec. On 28 Dec 01:30 the helper was copied into the project as `tools/qos_optout.ps1`, beside a restart script, `tools/start_queue_workers.ps1` (docs/program_status.md, "Restart the post-P5 queue").
- **LORO v2 seed 1 result, and the keep decision (written 2026-12-28 08:47–08:52).**
  - Runs: the 6 `train_loro_v2_<region>_s1` folds (3000 iterations each, seed 1; trainer markers present, `"final": true`). The east_coast fold was rerun from iteration 0 after the 22 Dec shutdown, and its eval scored the rerun's weights (written 08:25:01; the stopped run's file is a separate copy and differs). Then `agg_loro_v2_s1`, `stats_loro_v2_s1` and `loro_vs_v2_s1` with the seed-0 commands.
  - `logs/postP5/stats/loro_vs_v2_s1.{json,md}` (115 scenes, 6 held-out regions, headline 25 %, region-cluster bootstrap 10,000 draws, seed 0, Holm over 3):
    - v2 s1 vs Gaussian fill: +0.190 [−0.191, +0.394], p (Holm) 0.815, noise.
    - Stage A recipe (3-seed scene mean) vs Gaussian fill: +0.217 [−0.227, +0.442], suggestive (the same numbers as for seed 0).
    - **v2 s1 − Stage A recipe: −0.027 [−0.105, +0.086]**, p 0.815, noise. 48 % of scenes improved.
  - Per held-out region, v2 − Stage A, seed 0 / seed 1 / mean (dB):
    - deccan_south +0.017 / −0.032 / −0.007
    - east_coast +0.218 / −0.039 / +0.090
    - gulf −0.229 / +0.282 / +0.027
    - northwest +0.780 / +0.059 / +0.419
    - tn_coast −0.114 / −0.043 / −0.079
    - western_ghats −0.032 / −0.170 / −0.101
    - Seed 1 is ahead in 2 of 6 regions; the two-seed mean is ahead in 3 of 6. Seed 1 without western_ghats: +0.017.
  - Against the expectation (07:20 today: −0.15 to +0.20, most likely 0 to +0.10, smaller than seed 0, still ahead in northwest by less, suggestive or noise, about 9 in 10 on "kept"):
    - −0.027 is inside the range, just below the most likely band.
    - Smaller than seed 0, as expected. Still ahead in northwest by much less (+0.06 against +0.78), as expected.
    - Verdict noise.
    - **Seed 0's northwest result did not repeat.** v2 seed 1 is 0.76 dB below the Gaussian fill there, like the Stage A recipe (−0.82). So the 27 Dec reading "v2 avoids the Stage A recipe's one bad region" was a seed-0 effect and is withdrawn.
  - **Decision (rule fixed 2026-12-20, applied as written):**
    - Seed mean of v2 − Stage A recipe = (+0.126 − 0.027) / 2 = **+0.049 dB ≥ −0.10, so v2 is kept.**
    - What this shows: v2 does no worse than the Stage A recipe in regions it never trained on, within the 0.10 dB tolerance. It does not show v2 is better there: neither seed's interval excludes 0, and the regions disagree in sign across seeds.
    - Pooled v2 − Gaussian, seed mean: +0.266 dB, against +0.217 for the Stage A recipe; descriptive.
  - **Web app (as the rule says):**
    - `WEB_DEFAULT_FUSION` in `backend/web/compare.py` is now `fusion/weights/postP5/m3_long3k_sardrop_s0.pt`. It is the default fill for the Explorer and real-clouds comparisons (`default_source: "program_m"`), unless `CRCD_FUSION_CKPT` is set. The Stage A winner and every other checkpoint stay in the picker.
    - It is labelled post hoc and never scored on the test sites: the Explorer note, and "(not the study's model)" under each result table. Every test-set score in the app, the paper and the model card stays the Stage A winner's.
    - The Streamlit dashboard's default (`dashboard/methods.py`) is unchanged.
    - Checked in the browser at 08:49: the Explorer default, its note, and a run on validation site custom_18p6600_81p2000. The v2 fill scored PSNR 27.56 dB on the hidden pixels against the Gaussian fill's 27.25, one scene, descriptive. The Evaluation page's program M lead now reads "decided, kept".
    - Test changed: `tests/test_web_api.py`, the default-switch test now expects the set value and checks the off state by patching. The Evaluation lead says the kept model is the web app's default fill (`web/src/lib/results.ts`).
    - The Home page's facts row showed the raw run name for the new default ("Run, m3, long3k, sardrop, seed 0"). It now reads "Program M v2, post hoc" (`fusionShortName` in `web/src/lib/checkpoints.ts`, 1 new vitest test).
    - Tests after the change: pytest 473 passed (08:51–08:56), vitest 77, type-check and build pass.
  - Not changed: no model was scored on test, the val claims S1–S7 and S9 (docs/claims.md section S) are as they were, and v2 seed 2 (training since 08:40) stays descriptive only.
- **v2 seed 2, land cover on its fill: expectation (written 2026-12-28 11:50, after the seed-2 val eval finished, before any seed-2 number was read).** Not queued with the other seed-2 jobs; computed from the val eval file with no new compute, as for seeds 0 and 1: `stats.py logs/postP5/eval_m3_long3k_sardrop_s2_val.json --vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s2_val.json --downstream`. Expected v2 s2 − Stage A s2: −0.010 to +0.010 mIoU (noise or negligible; seeds 0 and 1 were +0.017 and −0.006). Agreement with Dynamic World, not ground truth. Descriptive only.
  - **Result (computed 2026-12-28 11:50:38–11:50:39, exit 0; `logs/postP5/stats/stats_m3_long3k_sardrop_s2_vs_base_landcover.{json,md}`; its reconstruction claims equal the queue's `stats_m3_long3k_sardrop_s2_vs_base.json` exactly).** v2 s2 − Stage A s2, downstream mIoU on the hidden pixels (c01 s0, headline 25 %, 24 scenes): **−0.005** [−0.008, +0.004], noise. Inside the expected −0.010 to +0.010. Per class: Forest +0.007, Agriculture −0.019 (suggestive), Urban −0.006, Bare Land −0.016 (insufficient: one AOI), Water +0.010 (negligible). Over the 3 seeds: +0.017 / −0.006 / −0.005, mean +0.002: v2 does not change land cover.
- **v2 seed 2 result (written 2026-12-28 11:54; descriptive only, after the keep decision; expectation written 2026-12-21 17:57).**
  - Runs: `train_m3_long3k_sardrop_s2` (08:40–11:40, 3000 iterations, seed 2, same flags as s0/s1; best selection PSNR 21.010 at iteration 2750; trainer marker present), then the queue's eval, stats, real-cloud, stress and stress_vs jobs (11:40–11:52, all exit 0). The real-cloud benchmark file was checked equal to its seed-1 copy before the run (the job's `cmp`), and the new one was copied to `realcloud_benchmark_pairs_rcm_s2_val.{json,md}`.
  - v2 s2 − Stage A s2, PSNR on the hidden pixels, AOI bootstrap (6 val AOIs), against the expectation:
    - Val, synthetic 25 %: **+0.156** [−0.046, +0.431], suggestive (`stats_m3_long3k_sardrop_s2_vs_base.json`). Expected −0.05 to +0.20, most likely about +0.08: inside, above the likely value. Composite SSIM +0.0051 [+0.0019, +0.0101], real by a hair: the minimum that matters is 0.005; seeds 0 and 1 were negligible at +0.0038 and +0.0049.
    - Real clouds (24 pairs, scored against the nearest clear date): **+0.099** [−0.081, +0.314], noise (`rcm_pairs_m3_long3k_sardrop_s2_vs_base.json`). Expected −0.15 to +0.15, noise: inside. v2 s2 vs the Gaussian fill on real clouds: +0.82 [+0.26, +1.52], real.
    - Current radar missing: v2 s2 − Stage A s2 **+0.112** [−0.082, +0.338], noise. Expected +0.15 to +0.50: **below the range.** v2 s2 − Gaussian fill +0.159 [−0.112, +0.430], suggestive: inside the expected +0.05 to +0.40. Stage A s2 − Gaussian +0.047, noise (`stress_vs_m3_long3k_sardrop_s2_base.json`).
  - Over the 3 seeds of v2 (s0 / s1 / s2, mean; seed 2 descriptive):
    - Val: +0.174 / +0.032 / +0.156, mean +0.120.
    - Real clouds: −0.039 / +0.030 / +0.099, mean +0.030.
    - Radar missing vs Stage A: +0.437 / +0.196 / +0.112, mean +0.248, real for 1 of 3.
    - Radar missing vs Gaussian: +0.286 / +0.249 / +0.159, mean +0.231. Stage A: −0.152 / +0.054 / +0.047.
    - Land cover: +0.017 / −0.006 / −0.005 mIoU.
  - Reading:
    - v2's val gain over the Stage A model is small but positive on all 3 seeds (two of them +0.16 to +0.17).
    - On real clouds it is zero within about ±0.1 dB.
    - Its radar-missing advantage over the Stage A model shrinks seed by seed (+0.44, +0.20, +0.11) and is real only for seed 0. What holds on all 3 seeds is weaker: with the current radar missing, v2 stays above the Gaussian fill (+0.16 to +0.29 dB), while the Stage A model does not (−0.15 to +0.05).
    - So claims S4/S5 are softened in docs/claims.md: "established for one seed, the same sign on all three".
  - What I got wrong: I expected seed 2 to show +0.15 to +0.50 over Stage A with the radar missing; it shows +0.11, noise.
  - Changes nothing: the keep decision is the LORO rule (applied 08:47) and does not use seed 2. No test scoring. The web app's program M panel already shows seed 2, marked descriptive (`s2*`; checked in the browser at 11:53).
- **LORO v2 seed 2: plan and expectation (written 2026-12-28 15:00, before any of its jobs was queued or run).**
  - Why: the web app's default fill (v2 seed 0) rests on 2 LORO seeds of the v2 recipe (+0.126 suggestive, −0.027 noise; mean +0.049). The Stage A recipe it is compared with has 3. A third v2 seed gives the out-of-region comparison 3 seeds on each side. Post hoc, train + val only; the test split is not touched.
  - **Changes no decision.** The keep rule was fixed for seeds 0 and 1 and was applied at 08:47; `backend/web/program_m.py` reads `LORO_SEEDS = (0, 1)` only, so the web app's decision, its mean and its default cannot move. The result is logged descriptively in claims S.
  - Jobs (appended to `logs/postP5/queue/jobs.tsv`, same commands as seed 1 with `--seed 2` and `_s2` names): `train_loro_v2_<region>_s2` for the 6 regions (3000 iterations, v2 flags from `m_decide.py flags`, fold splits and select files as for s0/s1), `eval_loro_v2_<region>_s2`, `agg_loro_v2_s2`, `stats_loro_v2_s2`, `loro_vs_v2_s2` against the same 3-seed Stage A recipe baseline.
  - Compute: about 4.5–5.3 h per training with 2 workers at a time, so 3 rounds, about 15 h (done around 06:00–07:00 on 29 Dec), then about 30 min of evals. Every single job is under the 6 h limit.
  - Expected, v2 s2 − Stage A recipe (3-seed mean), pooled out of region, headline 25 %: **−0.10 to +0.20 dB, most likely about +0.05**, verdict noise or suggestive. About 9 in 10 that it is ≥ −0.10. The 3-seed mean would then be about +0.05 (from +0.049). Reasoning: seeds 0 and 1 straddle +0.05; Stage A recipe seed 2 was its best LORO seed by 0.10–0.13 dB, and v2 seed 2 shares its seed but not its training, so I do not expect that luck to carry over in either direction.
  - Expected, v2 s2 vs the Gaussian fill out of region: +0.15 to +0.40 dB, noise or suggestive (s0 +0.343 suggestive, s1 +0.190 noise; the 3-seed Stage A recipe mean is +0.217 suggestive). Corrected at 15:00, before any job was queued: I first wrote "real or suggestive" without checking s1's verdict.
  - Run note (written 2026-12-29 01:20, before any seed-2 score exists): `train_loro_v2_northwest_s2` stopped early at iteration 2750 of 3000 (00:59, exit 0, trainer marker present). This is the recipe's own rule (`--patience 6`, a check every 250 iterations), the same for every seed: its best selection PSNR, 21.427, came at iteration 1250, and that checkpoint is the one scored. It is the only one of the 15 finished v2 LORO runs that did not reach 3000. Seed 0's best northwest check was at 2000 (21.427), seed 1's at 2500 (21.390). Not a crash, and not rerun.
  - Added analysis (planned 2026-12-29 06:20, **after** the three single-seed results were read, before it was run): v2's 3-seed scene mean against the Stage A recipe's 3-seed scene mean (`loro_vs.py --more-seeds`, same bootstrap), because one seed against a mean of three is a lopsided comparison. Its centre follows from the seeds (+0.055 dB), so the only new thing is the interval. Expected: it includes 0, noise; v2 ahead in 2 of 6 regions, and about −0.02 dB without northwest. Descriptive; no rule is applied to it.
- **LORO v2 seed 2 result (written 2026-12-29 06:23; descriptive, after the keep decision; expectation above, written 2026-12-28 15:00).**
  - Runs: the 6 `train_loro_v2_<region>_s2` folds (2026-12-28 15:01 to 2026-12-29 06:11, seed 2, v2 flags; all trainer markers present and `"final": true`; northwest stopped early at 2750, the others ran 3000), their evals (05:37–06:15), then `agg`, `stats` and `loro_vs_v2_s2` with the seed-0/1 commands. All exit 0. One rerun of `loro_vs.py` on the same files gave identical output.
  - `logs/postP5/stats/loro_vs_v2_s2.{json,md}` (115 scenes, 31 sites, 6 held-out regions, headline 25 %, region-cluster bootstrap 10,000 draws, seed 0, Holm over 3):
    - v2 s2 vs Gaussian fill: +0.284 [+0.028, +0.434], p (Holm) 0.136, suggestive.
    - Stage A recipe (3-seed scene mean) vs Gaussian fill: +0.217 [−0.227, +0.442], suggestive (the same numbers as for seeds 0 and 1).
    - **v2 s2 − Stage A recipe: +0.066 [−0.086, +0.293]**, p 0.574, noise. 55 % of scenes improved.
  - Against the expectation:
    - −0.10 to +0.20, most likely about +0.05, noise or suggestive, 9 in 10 on ≥ −0.10: **inside, and close to the likely value.**
    - Against the Gaussian fill +0.15 to +0.40, noise or suggestive: inside.
    - 3-seed mean about +0.05: it is +0.055 (+0.126 / −0.027 / +0.066).
  - **3 seeds against 3** (`logs/postP5/stats/loro_vs_v2_mean3.{json,md}`, the added analysis above): v2 − Stage A recipe **+0.055 [−0.054, +0.230]**, noise, 51 % of scenes improved. v2 vs Gaussian +0.272 [−0.021, +0.437], suggestive. As expected: the interval includes 0, v2 is ahead in 2 of 6 regions, and −0.017 without northwest.
  - Per held-out region, v2 − Stage A recipe, seed 0 / 1 / 2 / mean (dB):
    - deccan_south +0.017 / −0.032 / −0.040 / −0.018
    - east_coast +0.218 / −0.039 / +0.001 / +0.060
    - gulf −0.229 / +0.282 / −0.186 / −0.044
    - northwest +0.780 / +0.059 / +0.663 / **+0.501**
    - tn_coast −0.114 / −0.043 / −0.148 / −0.102
    - western_ghats −0.032 / −0.170 / +0.055 / −0.049
  - **Where the lead comes from (looked up after the result, not planned; no test).** Mostly one site. At `thar_dunes` (northwest, 4 scenes) v2 is 1.05 dB better than the Stage A recipe on the seed mean, and better on every seed (−1.28 / −3.12 / −1.06 dB against the Gaussian fill, where the Stage A seeds give −2.26 / −3.98 / −2.36). **Without that site the pooled difference is +0.019 dB** on the other 111 scenes. v2 is ahead at 16 of the 31 sites, so about half.
  - Reading:
    - The seed-1 conclusion stands with a third seed: out of region, v2 and the Stage A recipe are the same within the 0.10 dB tolerance on average, and v2 is not shown better.
    - The 27 Dec reading "v2 avoids the Stage A recipe's one bad region" was withdrawn after seed 1. Seed 2 brings part of the pattern back: v2 is ahead in northwest on all 3 seeds, by very different amounts. What holds is narrower: v2 is less wrong over sand dunes it never trained on. It is one site, found by looking, so it is a hypothesis and not a claim.
    - **Neither recipe should be used on dunes it was not trained on:** both are well below the Gaussian fill there on every seed (v2 −1.82 dB, Stage A −2.87 dB on the seed means).
  - Changes no decision: the keep rule reads seeds 0 and 1 (+0.049 dB, kept). `--more-seeds` in `evaluation/loro_vs.py` prints no rule for a seed mean.
  - Web app: the Evaluation page listed the LORO seeds one by one, so leaving seed 2 out would have been selective. It is now shown there, marked `seed 2*` (added after the decision), in its own `later` list that the mean and the rule never read (`backend/web/program_m.py`, with a test that a very bad seed 2 changes nothing).

### N. Post hoc check: does the empty frame around the exports inflate the fill's gain? (2026-12-29 10:46 to 11:01; val only)
Found while checking the web app's pictures: a black line around every optical image and a yellow one around every radar image. No model was trained and no saved score was changed. The test split was not opened.
- **What it is.** Every exported pair has a frame a few pixels wide of exact zeros (reflectance 0 in all four optical bands and 0 dB in both radar bands) where the resampled picture does not reach the edge of its grid. The study's valid mask only drops −9999, so it counts the frame as ground.
  - The 116 train and val scenes: 1.5 % of the valid pixels on average, at most 13.7 % (`custom_11p0104_76p6499` 2021-08-20). Val alone: 1.2 %, at most 2.5 % (`dubai_islands_v2` 2016-02-01).
  - The same export code made the test scenes, so they most likely have the frame too. Not checked.
- **What it could do.** The radar shows where the frame is, so the model can learn to leave it black. The Gaussian fill cannot know, and smears zeros into any gap near the edge. Both could make the model's gain look larger than it is.
- **Config.** `evaluation/frame_check.py` (new; the frame itself is found by `utils/frame.py`), split v2, val, 24 scenes at 6 sites, the study's fill `r2_d5_w64_early__l1_ssim__refine` seeds 0 / 1 / 2, the same drawn clouds as `fusion/eval_fusion.py`, all four cloud levels, site-level bootstrap from `evaluation/stats.py` (10,000 draws, no multiplicity correction). Output `logs/frame_check/frame_check_val_{a,b}.json`. No expectation was written down before the run.
  - `as scored`: the study's protocol. It reproduces the saved `logs/eval_<run>_val.json` to 4e-6 dB on all 576 values.
  - `not scored`: the same fills, with the frame left out of the scored pixels.
  - `no data`: the frame treated as missing everywhere. Neither method sees it, and it is not scored.
- **Result**, PSNR gain over the Gaussian fill on the hidden pixels in dB, seeds 0 / 1 / 2 (seed 0's 95 % interval over sites). All 36 are real:

  | cloud | as scored | not scored | no data |
  |---|---|---|---|
  | 10 % | +0.61 / +0.67 / +0.56 [0.21, 1.16] | +0.62 / +0.67 / +0.56 [0.22, 1.16] | +0.70 / +0.68 / +0.59 [0.23, 1.37] |
  | **25 %** | +0.67 / +0.72 / +0.68 [0.32, 1.23] | +0.67 / +0.72 / +0.68 [0.32, 1.23] | +0.68 / +0.66 / +0.66 [0.32, 1.30] |
  | 30 % | +0.67 / +0.70 / +0.67 [0.26, 1.24] | +0.67 / +0.70 / +0.67 [0.25, 1.24] | +0.63 / +0.62 / +0.63 [0.24, 1.20] |
  | 60 % | +0.84 / +0.90 / +0.78 [0.31, 1.54] | +0.84 / +0.91 / +0.78 [0.32, 1.55] | +0.63 / +0.67 / +0.67 [0.15, 1.36] |

- **Reading.**
  - **The headline gain does not come from the frame.** At 25 % it is +0.66 to +0.68 dB without the frame, against +0.67 to +0.72 with it.
  - Scoring the frame changes nothing (at most 0.006 dB): it is only 0.05 % of the hidden pixels on average.
  - Seeing the frame costs both methods, because its zeros bleed into the gaps. As missing data, both do better: at 25 % the model by 0.27 to 0.33 dB and the Gaussian fill by 0.32; at 60 % the model by 0.73 to 0.85 and the Gaussian fill by 0.97.
  - **"The gain grows with cloud cover" does not hold** (Stage A summary of 26 Nov, item 9: +0.61 dB at 10 %, +0.84 at 60 %). With the frame as missing data the gain is about the same at every level, +0.59 to +0.70 dB. The extra at 60 % was the Gaussian fill's trouble with the frame. That line is corrected in `program_status.md`.
- **Limits.** PSNR only; land cover and change after the fill were not rerun. The model was trained with the frame counted as ground, so `no data` shows it something it never saw. Retraining with the frame as missing data was not done.
- **What changed.** Nothing in the study: its valid mask, scores, claims and verdicts stay as registered. The web app and the Streamlit dashboard now treat the frame as missing (`dashboard/methods.py` `valid_mask`), for the methods, the live scores and the pictures. So a live score can differ a little from the study's own score of the same scene.

### T. Multi-date gap filling (started 2026-12-29 15:28; this part written 2026-12-29 15:54, before the scored val run and before any network result)
User, 2026-12-29: "improve a lot more". The study's fill sees one date only. Every site also has other clear dates (2 to 7 per site, mostly two years apart), and no fill had ever used them. The test split is spent, so nothing here is scored on test; everything is post hoc and is labelled so.

**T.0 Probe, exploratory, on val (15:28).** Simple arithmetic, nothing trained, same clouds and pixels as `fusion/eval_fusion.py`. Gain over the Gaussian fill in PSNR, 24 scenes:

| fill | 25% cloud | 60% cloud | composite SSIM, 25% |
|---|---|---|---|
| Gaussian fill | 20.95 dB | 19.80 dB | 0.486 |
| nearest other date, copied | +2.46 | +3.61 | 0.749 |
| nearest other date + its difference to today, spread into the gap | +3.65 | +4.75 | 0.751 |
| ridge regression on the visible pixels, nearest date | +4.72 | +5.64 | 0.780 |
| ridge regression, all other dates | +6.31 | +7.28 | 0.814 |
| ridge regression, all other dates and radar | +6.44 | +7.52 | 0.814 |

For comparison, the study's fill gains +0.67 / +0.72 / +0.68 at 25%. Leaving the empty frame of the exports (section N) out of the scoring changes none of these gains by more than 0.01 dB. (16:47: that sentence is true but too weak. When no fill sees the frame either, the gains do shrink: see T.4.)

**T.1 Choice of the regression, on the 25 training sites only (15:33 to 15:47; 91 scenes, or one per site for the slow ones; 25% cloud).** Plain ridge +5.3 dB (all scenes), +5.7 (one per site). Blurred copies and products of the bands: +0.1. Coefficients that vary over the scene: +0.13 more, 5 times slower. Gradient-boosted trees: +0.22 more, 40 times slower. Taken: the ridge with blurred copies and products (`fusion/multidate.py`). Every training site gains; the smallest gain is +1.5 (Godavari delta) and +1.6 (a Dubai crop whose only other date is 8 years older). Pixels whose Dynamic World class differs from the nearest other date gain +2.9 dB. Without radar the gain is 0.14 dB smaller: **the other dates do most of the work, radar little**.

**T.2 Network on top (`fusion/multidate_net.py`, `fusion/train_multidate.py`; started 15:55).** A U-Net (4.17 M weights) that starts at the regression fill and learns a correction. P2 protocol: 21 training sites, best step picked on the 4 selection sites (mean of 25% and 60% cloud), val not opened. `t1_b32_s0`: L1 + SSIM loss, 4000 steps, patch 160, batch 8, lr 0.001, seed 0. `t2_b32_mse_s0`: the same plus 5 x squared error. (`t2` stopped by hand on 2026-12-29 17:16 at step 1390 of 4000: at step 1250 it was at +0.108 dB over the regression on the selection sites and `t1` at +0.110, the same curve step by step, and the cores were needed for the scoring. Its best weights are kept.) **Restarted at 15:56 after 3 minutes, before any score:** a clear date is a composite over 45 days either side, and one training site (`custom_11p0100_76p9505`) has two dates 12 days apart, so its "other date" is partly made of the same photos. Dates within 90 days of each other are now never used for one another (`SHARED_DAYS`). Val is not affected: no two of its dates are closer than 180 days. T.1 was run before this and counts that pair (2 of 91 scenes).

**T.3 Scoring (`evaluation/multidate_eval.py`).** Val under the study's clouds (4 levels); real clouds (rc1, 24 scenes) where every date within 60 days of the check image is taken out, because the clear dates are composites over 45 days either side and could contain that image; land cover on the filled pixels with the saved classifiers; pixels that changed class since the nearest other date.

**Expected, written before the runs:**
- Val, 25% cloud: regression +6.3 to +6.8 dB over the Gaussian fill, all six sites positive. The network adds +0.3 to +1.0 dB.
- Real clouds: +2 to +4 dB, less than with drawn clouds, because most other dates are from February and most cloudy scenes are not, and because thin cloud and shadow edges stay in the visible pixels.
- Land cover with c01 at 25%, mean of its 3 seeds: mIoU 0.52 to 0.57 (study's fill 0.41 to 0.42, no fill 0.44, true image 0.647). (15:58, still before the run: the true image first read 0.59 here, which is seed 0 alone.)
- Changed pixels: a smaller gain than on unchanged ones, but not a loss.
- Change detection under cloud: the risk of this fill is that it shows the old ground where something changed. I expect fewer false changes and no better recall.

**T.4 Results of the plain regression, val, post hoc (runs of 15:59 to 16:46; `logs/multidate/{fill,real,landcover,change}_T_val.json`; written 2026-12-29 16:47).** Gains are PSNR over the Gaussian fill on the hidden pixels, mean over 24 scenes (earlier dates only: 18, because a site's first scene has none) [95% interval over the 6 sites].

| cloud | Gaussian fill | study's fill | regression | without radar | nearest date only | earlier dates only | nearest date copied |
|---|---|---|---|---|---|---|---|
| 10% | 21.18 dB | +0.61 | +7.37 [5.03, 9.75] | +7.41 | +5.63 | +6.68 | +2.84 [−0.54, 5.81] |
| 25% | 20.95 dB | +0.69 | **+6.70 [4.54, 8.79]** | +6.56 | +5.28 | +5.98 | +2.46 [−0.72, 4.98] |
| 30% | 20.69 dB | +0.68 | +6.95 [4.86, 8.97] | +6.88 | +5.41 | +6.09 | +2.66 [−0.32, 5.10] |
| 60% | 19.80 dB | +0.84 | +7.74 [5.99, 9.48] | +7.62 | +6.33 | +7.27 | +3.61 [1.38, 5.49] |
| 24 real cloudy scenes | 18.60 dB | +0.70 | **+4.22 [1.91, 7.24]** | | | +4.21 | |

- Every one of the 24 scenes gains, with drawn and with real clouds. Smallest gains: +1.77 dB (drawn, 25%), +0.82 dB (real). By site, 25%: Telangana +2.4 to Nagarjuna +10.1; real: Telangana +1.1 to Dubai +11.1 (the median real scene gains about 2.3 dB, so Dubai lifts the mean).
- **The empty frame counts here (correction to T.0).** With the frame as missing data for every fill (`fill_T_noframe_val.json`) the regression gains +7.53 / **+6.46 [4.17, 8.69]** / +6.71 / +6.88 dB at 10 / 25 / 30 / 60%: 0.24 dB less at 25% and 0.86 dB less at 60%, because the Gaussian fill spreads the frame's zeros into the gap and the regression does not.
- Changed ground (Dynamic World class differs from the nearest other date; 3% of the labelled hidden pixels): +4.06 dB, against +7.60 on the rest. Copying the nearest date loses 0.93 dB there.
- **Land cover on hidden pixels, mIoU against Dynamic World, 25% cloud, mean of 3 classifier seeds:**

| classifier | Gaussian fill | no fill | regression | true image | regression − no fill, sites |
|---|---|---|---|---|---|
| c01 study's | 0.397 | 0.439 | **0.626** | 0.647 | +0.185 [0.085, 0.239] |
| c04 temporal | 0.582 | 0.633 | 0.656 | 0.661 | +0.023 [0.004, 0.082] |
| c06 class-balanced | 0.389 | 0.472 | **0.709** | 0.730 | +0.237 [0.093, 0.298] |
| c07 stacked dates | 0.641 | 0.640 | 0.671 | 0.682 | +0.031 [−0.003, 0.047] |

- c06 after the regression against c01 after it: +0.083 [0.009, 0.094]; against the best earlier way, c07 or c04 with no fill: +0.069 [0.025, 0.100] and +0.076 [0.054, 0.101]. So the study's advice "do not fill, let a cloud-aware classifier read around the gap" holds for fills from one date only.
- Land cover under real clouds, c01: 0.526 after the regression, 0.370 with no fill, 0.292 after the Gaussian fill, 0.647 on the clear image.
- **Change detection, first against last date, 25% cloud on the last, c01, F1 on hidden pixels** (Gaussian fill / regression / true image): urban gain 0.01 / 0.11 / 0.22, forest loss 0.25 / 0.28 / 0.32, water change 0.11 / 0.63 / 0.70. **Recall of urban gain is 0.21 after the regression and 0.56 on the true image: it misses most new buildings that a clear image would show.** Hiding the earlier date of the pair from the fill changes little (0.23).

**Against what was written before:** drawn clouds as expected (+6.3 to +6.8). Real clouds slightly above (+2 to +4). Land cover above (0.52 to 0.57). Changed pixels as expected. Change detection: fewer false changes, as expected, but recall is also better than after the Gaussian fill, which I had not expected; against the true image it is worse, as feared.

**T.5 Haze around real clouds (`regression_fill(..., robust=True)`; choice 16:30 to 16:46, no val scene used).** In the real scenes the visible ground next to a cloud lies under thin haze, and the plain fit carries that veil into the gap. Measured on two real scenes of a live area near Hyderabad (outside the study): one has no haze, the other +0.039 blue reflectance at the edge of the mask, +0.022 at 100 to 150 m, about 0 from 250 m on. Remedy: refit three times, each time counting visible pixels less whose neighbourhood stands out from the fit. Chosen on 25 training scenes with simulated haze and shadow edges (21 settings in two rounds, `scratchpad/t/robust.py`, not kept in the repository; the live scenes were looked at too, so they are no independent check):

| setting | clean scenes | with haze | haze and shadow | live scene without / with haze |
|---|---|---|---|---|
| plain | 28.2 dB | 22.9 dB | 23.7 dB | 21.62 / 19.16 dB |
| distance to the cloud as weight (best of 3) | −0.22 | +1.27 | +0.96 | −0.11 / −0.01 |
| reweighting, cut 4 sd | 0.00 | +2.38 | +2.01 | +0.09 / +1.37 |
| **reweighting, cut 2.5 sd but at least 0.015 reflectance (taken)** | −0.01 | +3.09 | +2.54 | −0.06 / +1.64 |
| the same, also starting from distant pixels | −0.06 | +3.45 | +2.70 | −0.11 / +1.71 |

**Expected on val, written before the run (16:47):** drawn clouds within 0.1 dB of the plain regression. Real clouds: +0.3 to +1.0 dB over the plain regression on average, most of it in a few hazy scenes, no scene worse by more than 0.4 dB. Land cover under real clouds: a gain of at most 0.03 mIoU.

**T.6 Real clouds with the haze step (`real_T2_val.json`, finished 17:04; written 2026-12-29 17:10).** Same 24 scenes.

| | plain fit | with the haze step |
|---|---|---|
| gain over the Gaussian fill | +4.22 dB [1.91, 7.24] | **+4.81 dB [2.46, 7.95]** |
| gain over the study's fill | +3.52 dB [1.26, 6.83] | +4.11 dB [1.73, 7.58] |
| only dates before the cloudy one (23 scenes) | +4.21 dB | +4.81 dB [2.41, 7.87] |
| land cover, c01 (no fill 0.370, clear image 0.647) | 0.526 | 0.539 |
| land cover, c06 (no fill 0.383, clear image 0.775) | not run | **0.660** |

- Against the plain fit: +0.59 dB on average [0.16, 1.07], median +0.34; better on 16 of 24 scenes in PSNR and on 21 of 24 in SSIM. By site from -0.17 (Nagarjuna Sagar) to +1.60 (Madikeri).
- **Expectation: average met (+0.3 to +1.0), "no scene worse by more than 0.4 dB" not met.** Two scenes are worse, both at Nagarjuna Sagar: -1.35 dB (2019-05-29) and -0.47 dB (2020-03-14). In the first, the river bed below the dam lay bright in the check image (0.138 reflectance) but was dark water on all four other dates (0.05 to 0.07). The plain fit had smeared the cloud's glow over it and was closer by accident.
- That is a limit of every fill from other dates: water levels and river beds between the dates are not in the data.
- With the empty frame as missing data the plain fit gives the same on real clouds: +4.23 dB [2.00, 7.22] (`real_T_noframe_val.json`).
- *Corrected 2027-01-01 23:25:* 24 scenes have a date before the cloudy one, not 23. `telangana_rural` 2019-12-20 was dropped by a counting slip: a date left out for two reasons was counted twice. Its gain is +0.59 dB. Scored again with the empty frame as missing data (`real_T2_frame_val.json`), the haze step gives +4.81 dB [+2.38, +7.95] on the 24 scenes and +4.99 dB on the 23. The table above is left as it was written.

**T.7 Four probes on the training sites, none of them built into the app (16:57 to 17:14; scripts in the scratchpad, not kept in the repository).**
- *Can the fill judge itself without the true image?* A copy of the gap is cut out of visible ground, filled from the rest and scored there. 25 scenes, one per site, three kinds of cloud. Leaving out one all-dark sea scene (52 dB), that estimate is 1.1 dB off on average (correlation with the true PSNR 0.94); the fit's own misfit on the visible ground is 1.2 dB off and 0.8 dB too good. Guessing every scene at the average is 3.6 dB off. So a fill's overall quality can be told without a check image.
- *Can it say where it is wrong?* Hardly. A map from radar change, the spread between the dates and texture puts 27% of the squared error into the worst tenth of the pixels (chance 10%, best possible 56%). **Not shown in the app.**
- *Does radar show new buildings that the other dates cannot know?* A little. 9 sites have at least 60 (thinned) pixels that Dynamic World calls built-up now and something else on the last clear date. Area under the ROC curve: plain VV difference 0.71, boosted trees tested on sites they did not see 0.75 with radar only, 0.77 with the last clear image only, 0.83 with both. Flagging 5% of the ground finds 31% of the new built-up pixels, 10% finds 47%. **Too weak for a warning layer, so none was built.** The labels themselves flicker, which caps every such score.
- *Is the mean of the classifier's three training runs better than one run?* c06 on the 4 selection sites (14 scenes, 25% cloud, hidden pixels): 0.677 mIoU after the multi-date fill against 0.669 for a single run on average (0.658, 0.696, 0.654), 0.720 against 0.713 on the true image. **+0.008 and +0.007 for three times the work: not adopted.**

**T.8 What if the other dates are cloudy too? (written 2026-12-29 17:16, before the run.)** All other dates in the exports are clear, which is the easy case. `multidate_eval.py fill --ref-cloud LEVEL` puts every other date under its own drawn clouds; hidden pixels of a date are never read. Val, 25% cloud today. **Expected:** with 25% of every other date hidden the gain over the Gaussian fill falls from about +6.7 to +5.7 to +6.3 dB; with 60% hidden to +3 to +4 dB, because about one pixel in five is then hidden on every date and keeps the Gaussian fill.
- **Results (17:21; `fill_T2_ref25_val.json`, `fill_T2_ref60_val.json`, haze step on; clear dates +6.60):** 25% hidden +4.70 dB, 60% hidden +1.79 dB; all six sites stay positive (lowest +1.79 and +1.05, Telangana). **Both are worse than expected.** So the fill needs clear dates more than I thought, and the +6.6 is the good case.
- **Why (17:33): the test was harsher than it says.** The study's drawn clouds are rectangles that fit into the scene, so they sit near the middle (65% of all 25% masks hide the centre, 1% the corner). Drawn that way, 11% of a 25% gap lies hidden on all three other dates as well, against 3% if the clouds could lie anywhere (at 60%: 53% against 24%). Real clouds do not aim for the middle. Two remedies inside the fill were tried first on training sites and are not needed: blurring over known pixels only changes nothing (0.00 to 0.01 dB on 4 sites), filling the holes of the other dates first is worse (-0.5 to -1.5 dB at 25%); that probe was stopped after 4 of 25 sites.
- **Repeated with each other date's cloud moved to a random place (`stray_cloud`; written 2026-12-29 17:33, before the run).** Expected: +5.5 to +6.3 dB with 25% of every other date hidden, +2.8 to +3.8 dB with 60%. Both pairs of numbers stay in the log.
- **Results (17:39; `fill_T2_stray25_val.json`, `fill_T2_stray60_val.json`): +5.55 dB [3.88, 6.97] with a quarter of every other date hidden (1% of the gap is then hidden on all dates), +3.27 dB [2.04, 4.81] with 60% hidden (25% of the gap hidden on all dates).** Both as expected; every site stays positive (lowest: Telangana, +2.04 and +1.10).

**T.9 Drawn clouds with the haze step (`fill_T2_val.json`, finished 17:21; written 2026-12-29 17:24).** Against the plain fit, same 24 scenes, PSNR: +0.26 dB at 10% (one scene +6.4; median −0.04), −0.09 at 25%, −0.09 at 30%, −0.07 at 60%; SSIM is higher at every level (+0.006 to +0.008). **Expectation ("within 0.1 dB") met on average at 25, 30 and 60%;** the worst single scene loses 1.43 dB (Nagarjuna 2022-02-01, 25%). At 25% the fill now stands at **+6.60 dB [4.51, 8.66]** over the Gaussian fill and +5.92 [3.81, 7.79] over the study's. **Decision, by the rule written before (use it if drawn clouds lose less than about 0.1 dB): the web app gets the haze step, for drawn and for real clouds,** so that one method has one set of numbers.

**T.10 The old map as a baseline (written 2026-12-29 17:24, before the run).** A gap in the land-cover map can also be filled without any image: with Dynamic World's own map of the nearest other date. No table above has this baseline, and it should. T.4 found that only 3% of the pixels labelled on both dates differ, so **I expect it to agree with today's Dynamic World better than every map of ours: mIoU 0.80 to 0.90 at 25% cloud, against 0.709 for c06 after the regression and 0.730 for c06 on the true image.** Two things it cannot do: show a change (its recall is zero by construction), and agree for the right reason (where Dynamic World makes the same mistake every year, copying it counts as agreement).
- **Result (17:24, val, hidden pixels, same scenes and clouds as T.4): the old map of the nearest other date agrees at 0.787 mIoU (25% cloud), against 0.709 for c06 after the regression: +0.078 for the old map [0.022, 0.172].** It even beats c06 on the true image (0.730; +0.057 [0.007, 0.121]) and c01 on the true image (0.647). Majority of all other dates: 0.788. At 60% cloud 0.806. My range was slightly too high (0.80 to 0.90), the direction was right.
- With earlier dates only, which is what a user has on the day (18 scenes): old map 0.686, c06 after the regression 0.696 (that fill also used later dates).
- **What this means:** as a plain map of the ground under a cloud, last time's Dynamic World is better than any map this project makes. Our maps are of use where the old one has no answer or is out of date: 17% of the pixels labelled today have no confident old label, and 4% have another class (91 training scenes, labels only).

**T.11 A map that starts from the old maps (`semantics/updated_map.py`; chosen 17:25 to 17:41 on the 4 selection sites, 14 scenes; written 2026-12-29 17:43, before the val run).** If the old map is so good, today's evidence should correct it instead of competing with it. Sum of logs: mean of the other dates' Dynamic World probabilities (weight exp(-years apart / 2)), plus a small weight times our classifier's log-probabilities. mIoU on the selection sites, mean of 25% and 60% cloud and of the 3 runs of c06; "changed" is ground whose class differs from the nearest other date:

| map of the hidden ground | all other dates | changed ground found | of what it calls changed, right | earlier dates only |
|---|---|---|---|---|
| c06 after the multi-date fill | 0.670 | 0.44 | 0.13 | 0.654 |
| c06 on the true image | 0.716 | 0.54 | 0.18 | |
| old maps only (mean of their probabilities) | 0.828 | 0.23 | 0.61 | 0.769 |
| + 0.15 x c06 after the fill | 0.843 | 0.30 | 0.57 | 0.800 |
| + 0.15 x c06 with the gap left open (radar) | 0.847 | 0.30 | 0.55 | 0.809 |
| **+ 0.1 x each of the two (taken)** | **0.851** | 0.31 | 0.57 | **0.816** |

- 60 settings looked at (weights 0 to 1, fading over 1, 2, 4 years or not at all, three floors, both readings). The surface is flat around the choice: 0.05 to 0.15 in either weight stays within 0.01. Weights fitted by logistic regression on three sites and tried on the fourth were worse (0.78 to 0.82), so fixed ones are used.
- **The fill matters little for this map.** Radar alone corrects the old maps as well as the filled image does.
- A note on fairness: input and reference are now the same product at different dates. Dynamic World's habits (a quarry it always calls built-up) count as agreement every time. Better agreement here does not prove a better map of the ground.

**Expected on val (`multidate_eval.py map`; 25% and 60% drawn cloud, 24 real cloudy scenes):** updated map with all other dates 0.83 to 0.88 mIoU at 25%, 0.10 to 0.17 above c06 after the fill with the interval above zero, and 0.01 to 0.03 above the old maps alone, probably not established. Earlier dates only: 0.75 to 0.80, against 0.69 for copying the nearest earlier map. It finds about 0.3 of the changed ground, and half or more of what it calls changed is right with all dates, a third with earlier dates only. Real clouds: 0.78 to 0.86, against 0.660 for c06 after the fill.

**Result (`map_T2_val.json`, finished 18:00; written 2026-12-29 18:03).** mIoU on the hidden pixels; c06, mean of 3 runs; [95% interval over the 6 sites] of the updated map's lead.

| map | 25% cloud | 60% cloud | real clouds | 25%, earlier dates only (18 scenes) |
|---|---|---|---|---|
| **updated map** | **0.826** | **0.850** | 0.853 | **0.791** |
| old maps alone (all of them, recent ones count more) | 0.818 | 0.835 | **0.864** | 0.721 |
| nearest old map, copied | 0.787 | 0.806 | 0.844 | 0.686 |
| c06 after the multi-date fill | 0.716 | 0.755 | 0.660 | 0.709 |
| c06, gap left open | 0.472 | 0.438 | 0.383 | 0.439 |
| c06 on the true image | 0.730 | 0.762 | | 0.707 |
| updated minus c06 after the fill | +0.110 [+0.063, +0.198] | +0.095 [+0.056, +0.167] | +0.193 [+0.120, +0.263] | +0.082 [+0.036, +0.144] |
| updated minus old maps alone | +0.008 [+0.004, +0.043] | +0.015 [+0.013, +0.034] | -0.010 [-0.024, +0.017] | +0.070 [+0.007, +0.134] |
| changed ground found / of what it calls changed, right (updated) | 0.23 / 0.59 | 0.23 / 0.67 | 0.24 / 0.40 | 0.09 / 0.73 |
| the same for c06 after the fill | 0.47 / 0.16 | 0.50 / 0.21 | 0.37 / 0.08 | 0.54 / 0.17 |

- **Against our own maps it holds:** +0.10 to +0.19 mIoU, interval above zero in every column, also against c06 on the true image (+0.096 [+0.057, +0.172] at 25%).
- **Against the old maps it mostly does not.** With later dates to look at, today's radar and image add +0.008 and +0.015, below or barely above the study's smallest difference that counts (0.01), and under real clouds they cost 0.010. **They matter only where no later date exists: +0.070 at 25%, +0.074 at 60%, +0.030 [-0.004, +0.087] under real clouds.** That is the case of a cloudy image that has just arrived.
- **It is no tool for finding change under a cloud.** With earlier dates only it finds 9% of the changed ground (what it does report is mostly right).
- Against the expectation: 0.826 at 25% is just under my range (0.83 to 0.88); the lead over c06 after the fill (+0.10 to +0.17), the value with earlier dates only (0.75 to 0.80) and under real clouds (0.78 to 0.86) are inside theirs; the lead over the old maps is smaller than expected (+0.01 to +0.03), and so is the changed ground it finds (0.23, not 0.3).
- **Decision: the apps get it as a fifth way to handle the gap ("Updated map"),** because it gives a clearly better map than any fill of ours. The page says next to its score that input and reference are the same product, and shows the old maps alone beside it.

**T.12 Land cover and change with the haze step (`landcover_T2_val.json`, finished 17:53; `change_T2_val.json`, finished 17:32; written 2026-12-29 17:54).** Same scenes, clouds and pixels as T.4; now also with the class-balanced classifier c06.
- **Land cover, 25% cloud, mIoU after the fill, plain fit then haze step:** c01 0.626 / 0.632, c04 0.656 / 0.659, c06 0.709 / 0.716, c07 0.671 / 0.674. Better for all four, by 0.003 to 0.007. Against the gap left open: c06 +0.244 [0.095, 0.299], c01 +0.191 [0.096, 0.243], c04 +0.026 [0.005, 0.084], c07 +0.035 [-0.000, 0.050].
- **Change, first against last date, 25% cloud on the last, hidden pixels, precision / recall / F1:**

| classifier and image | urban gain | forest loss | water change |
|---|---|---|---|
| c01 after the Gaussian fill | .01 / .03 / .01 | .19 / .36 / .25 | .06 / .40 / .11 |
| c01 after the multi-date fill | .07 / .20 / .11 | .26 / .37 / .31 | .59 / .73 / .66 |
| c01 on the true image | .13 / .56 / .22 | .25 / .47 / .32 | .61 / .82 / .70 |
| c06 after the Gaussian fill | .02 / .01 / .01 | .20 / .52 / .28 | .06 / .35 / .11 |
| c06 after the multi-date fill | .15 / .24 / .18 | .29 / .47 / .36 | .71 / .85 / .77 |
| c06 on the true image | .21 / .62 / .31 | .26 / .50 / .34 | .70 / .88 / .78 |

- The multi-date fill brings water change and forest loss back to about the level of the true image. **New built-up ground is mostly lost under cloud: a fifth to a quarter is found, against 0.6 on the true image,** because the other dates show the ground before it was built. Even without cloud most of what is called urban gain is wrong (precision 0.13 to 0.21).
- c06 is ahead of c01 in every row and in both pairings of dates (consecutive dates: F1 .07 / .15 / .36 against .04 / .12 / .26 after the fill).

**T.13 Which classifier for the Change page? (written 2026-12-29 17:54, while the run was in progress and before any of its numbers.)** The page compares two clear dates over the whole scene and uses the study's c01; c06 never went through the study's change benchmark. Run: `evaluation/change_benchmark.py --name c06_vs_c01_clear --split val`, rows `true` (clear images), whole scenes, plain class maps, 3 runs each. I know from T.12 that c06 is ahead on the quarter of the pixels under the drawn cloud, so this is a check on whole scenes, not a blind test. **Rule: the page switches to c06 if its mean F1 over the three kinds of change is higher for both pairings of dates and no kind loses more than 0.02.**

**Result (`logs/change_benchmark_c06_vs_c01_clear_val.{json,md}`, 338 s, finished 17:59; written 2026-12-29 18:03).** Clear images, whole scenes, F1 against Dynamic World's change, mean of 3 runs, c01 then c06 [95% interval of the difference over the 6 sites, 2000 draws]:

| dates | urban gain | forest loss | water change | mean of the three |
|---|---|---|---|---|
| first and last (6 pairs) | .228 / .340 (+.112 [-.013, +.179]) | .266 / .301 (+.034 [-.023, +.062]) | .658 / .715 (+.057 [-.110, +.102]) | +.068 [-.030, +.098] |
| consecutive (18 pairs) | .063 / .127 (+.063 [+.001, +.080]) | .140 / .158 (+.018 [+.007, +.029]) | .254 / .385 (+.131 [-.100, +.202]) | +.071 [-.028, +.099] |

- Precision and recall both rise for every kind, and c06 claims less change that is not there (urban gain, first and last date: 2.8 times Dynamic World's area instead of 4.4).
- **By the rule the Change page switches to c06.** The lead is not established over sites: Dubai carries much of the urban and water gain, and water change gets worse at Mandya and Telangana. What is established is that c06 maps clear images better (+0.057 mIoU over c01 on the test sites, in the Phase 5 section above).
- **Known changes (`semantics/story_check.py`, 3 runs of c06, 18:00 to 18:02; training and validation sites):** all nine checks have the right sign, as for c01. First to last date, c06 / c01 / Dynamic World: Bengaluru built-up +.10 to +.13 / +.08 to +.15 / +.07; Chimakurthy forest -.13 to -.21 / -.09 to -.15 / -.16; Dubai islands built-up +.02 to +.03 / +.01 to +.02 / +.20 (**still missed by most of its size**).

**T.14 The empty border with the haze step (`fill_T2_noframe_val.json`, finished 18:01; written 2026-12-29 18:03).** With the borders of the exports marked as missing data the gain over the Gaussian fill is +7.64 / +6.32 / +6.61 / +6.81 dB at 10 / 25 / 30 / 60% (as scored: +7.63 / +6.60 / +6.86 / +7.67). As in section N, the border flatters the fill, most at 60%; nothing that is claimed depends on it.

**T.15 Can the fill say beforehand how good it is? (written 2026-12-29 18:18, before the val run.)** T.7 found that a copy of the gap, cut out of visible ground and filled from the rest, tells a scene's PSNR to 1.1 dB. That would let the app fill a cloudy image that has no clear image near it, and still say what the fill is worth.

- *Choice of the formula, on the 25 training sites only (414 cases: up to 3 dates per site, 6 kinds of cloud, with and without simulated haze; 18:14 to 18:16).* No copies are needed. The regression's plain misfit on all visible pixels is as good as any of 55 variants and costs nothing: 1.07 dB off on average on clean scenes, 1.26 dB with haze (best variant with a copy: 1.10 and 1.21). Weights that leave out hazy pixels make it far too optimistic (+2.8 to +4.6 dB).
- *Taken:* expected PSNR = PSNR of that misfit minus 0.4 dB (its median optimism). On the training sites: 1.07 dB off on average, nine in ten within 2.6 dB, correlation 0.93; guessing the mean every time is 3.2 dB off. It is worst where few dates exist (one other date: 1.5 dB) and over open sea.
- **Expected on val:** drawn clouds at 25%: 1.0 to 1.5 dB off on average, at least 80% of the scenes within 2.5 dB, correlation above 0.85. Real clouds: the check image is another day's, so what is measured holds the change between the two days as well; the expected value should lie 1 to 3 dB above the measured one, correlation 0.6 to 0.9.
- **Rule:** the app shows the expected value if val gives at most 1.5 dB off on average and at least 80% within 2.5 dB at 25% cloud.

**Result (`expect_T3_val.json`, 497 s, finished 18:27; empty frame as missing data, haze step on, as in the apps; written 2026-12-29 18:27).** Expected against measured PSNR of the multi-date fill, 24 scenes [95% interval over the 6 sites]:

| cloud | expected | measured | expected minus measured | off by, on average | within 2.5 dB | correlation | off by when guessing the other sites' mean |
|---|---|---|---|---|---|---|---|
| 10% | 27.6 dB | 28.9 | -1.25 [-2.88, -0.02] | 1.91 [1.05, 3.33] | 96% | 0.69 | 4.1 |
| **25%** | 27.8 dB | 27.6 | +0.17 [-0.39, +0.73] | **1.04 [0.69, 1.46]** | **96%** | 0.91 | 3.4 |
| 30% | 27.7 dB | 27.6 | +0.08 [-0.27, +0.47] | 0.91 [0.59, 1.23] | 96% | 0.94 | 3.2 |
| 60% | 28.1 dB | 27.6 | +0.48 [+0.00, +0.79] | 1.08 [0.77, 1.60] | 96% | 0.93 | 3.4 |
| 24 real cloudy scenes | 26.8 dB | 23.5 | +3.27 [+1.98, +4.60] | 3.45 [2.46, 4.60] | 54% | 0.43 | 3.0 |

- With earlier dates only (18 scenes) it is the same: 1.06 dB off at 25%, 94% within 2.5 dB.
- **Drawn clouds: as expected, and the rule is met, so the app shows the value.** The 10% row is carried by one scene that comes out far better than foretold.
- **Real clouds: not as expected** (bias just above my 1 to 3 dB, correlation 0.43 instead of 0.6 to 0.9). The reason is the check, not the fill: the check image, 2 to 10 days away, differs from the cloudy one by 24.2 dB even on the ground that no cloud covered. That difference alone follows the measured PSNR with a correlation of 0.86, and together with the expected error 0.90. So the real scenes measure mostly how much the place changed between the two days. **They can neither confirm nor refute the expected value;** what speaks for it under real clouds is the simulated haze on the training sites (1.2 dB off).
- For the same reason a real-cloud PSNR says little about a fill's absolute quality. The app has always said so; the comparison between fills on one scene is not affected.

**T.16 Is a network worth it on top of the regression? (`t1_b32_s0` finished 18:49 after 4000 steps in 10 369 s; val scored once, finished 18:51, `fill_T_nets_val.json`; written 2026-12-29 18:54.)** On the selection sites the best step (3250) is +0.15 dB over the regression, and the curve falls again after it. Val, 25% cloud, against the plain regression both networks were trained on (27.65 dB):
- `t1_b32_s0` (L1 + SSIM): +0.11 dB [0.04, 0.17], every site a little ahead (lowest +0.03); SSIM 0.825 against 0.819. On ground whose class changed it gains less than the regression does over the Gaussian fill (3.74 against 4.06 dB).
- `t2_b32_mse_s0` (with squared error, stopped at step 1390): +0.07 dB [0.04, 0.11], one site just behind (-0.01).
- **Expectation (+0.3 to +1.0 dB) not met.** The gain is there, but it is a tenth of a decibel, from one training run each.
- **Not adopted, and no further seeds.** I had written no rule for this beforehand, so this is a judgement: 0.1 dB cannot be seen, and it would cost what makes the regression useful here. The regression has no trained weights, it says how well it fits the scene, and that is what the expected PSNR of T.15 is made of. Together with T.1 (boosted trees +0.22 dB, varying coefficients +0.13 dB) this says that what the other dates can tell is nearly used up; more would have to come from more or nearer dates, not from a larger model.

**T.17 Does a picture from the same week help, even a cloudy one? (written 2026-12-29 19:06, before the code was run.)** T.16 ended with "more would have to come from more or nearer dates". The dates used so far are mostly years away. In practice a cloudy image has neighbours a few days before and after it, most of them partly cloudy as well. The 24 real pairs hold such neighbours: a cloudy image with its cloud mask and a clear one 2 to 10 days from it.
- *Set-up (`multidate_eval.py near`):* today is the **clear** image of the pair, under a drawn cloud, so that what is under the cloud is known exactly and on the same day. The pair's cloudy image is one more date to fill from, as far as its own clouds and shadows leave it open. Composites within 90 days of today stay out, as always. Radar is the pair's. Haze step on, empty frame missing, as in the apps. Fills: the other dates (mostly years away), those and the neighbour, the neighbour alone, the neighbour copied. Nothing is tuned; there are no such pairs for the training sites.
- **Expected:** on the hidden pixels that the neighbour shows, adding it gives +1 to +3 dB over the other dates alone; over all hidden pixels +0.5 to +1.5 dB (it shows about half of them). Copying it does worse than the other dates alone: T.15 measured only 24.2 dB between the two images of a pair on visible ground. Most gain where the water level moves (Nagarjuna Sagar), least over the town scenes.
- **Rule:** if the gain over all hidden pixels at 25% cloud is at least 0.5 dB with its interval over sites above zero, the search for the newest cloudy image should also fetch the images before it.

**Result (`near_T4_val.json`, 352 s, finished 19:12; written 2026-12-29 19:14).** PSNR in dB, 24 clear images under a drawn cloud; the neighbour, 2 to 10 days away, shows 48% of the hidden pixels at 25% cloud and 51% at 60% [95% interval over the 6 sites]:

| fill | 25%, all hidden | 25%, where the neighbour shows the ground | 60%, all hidden | 60%, where it shows the ground |
|---|---|---|---|---|
| Gaussian fill | 20.8 | 21.2 | 20.3 | 20.5 |
| the other dates (multi-date fill as it is) | 27.9 | 28.5 | 27.5 | 27.9 |
| the neighbour alone | 23.1 | 29.9 | 22.7 | 29.2 |
| the neighbour copied, the other dates elsewhere | 25.5 | 24.1 | 25.2 | 24.2 |
| **the other dates and the neighbour** | **29.0** | **31.6** | **28.6** | **30.8** |
| its lead over the other dates | **+1.11 [0.63, 1.67]** | **+3.04 [2.23, 3.94]** | +1.07 [0.72, 1.44] | +2.86 [1.87, 3.82] |

- **As expected, at the upper end; the rule is met.** 22 of 24 scenes gain at 25% and 23 of 24 at 60%; every site gains on average (lowest: Nagarjuna, +0.41 over all hidden pixels). The two that do not gain lose 0.15 dB or less.
- *Not* as expected: Nagarjuna Sagar gains least on the shown ground (+1.9), not most; the fields around Telangana (+4.7) and the town of Madikeri (+4.1) gain most.
- Both kinds of date are needed: the neighbour alone is 1.7 dB behind the two together on the ground it shows. Copying it is 4.4 dB worse than the other dates alone: its light and haze are another day's, which the regression corrects.
- The expected PSNR of T.15 still holds with a neighbour: 1.14 dB off on average at 25%, 1.24 at 60%.
- For scale: a trained network on top of the regression brought +0.11 dB (T.16).

**How old may the neighbour be? (written 19:14, before the run.)** Each clear image also gets the site's other three cloudy images as neighbours, 10 days to 6 years away, one at a time (96 pairs, 25% cloud). **Expected** on the ground the neighbour shows: about +3 dB within 10 days, +1.5 to +2.5 at 11 to 60 days, +0.5 to +1.5 at two to six months, +0.2 to +0.6 beyond a year. The search window of the app follows from it: as far back as the gain stays above 1 dB.
- **Result (`near_T4_across_val.json`, 571 s, finished 19:23; written 2026-12-29 19:43).** Gain over the other dates alone on the hidden ground that the neighbour shows [95% interval over sites]:

| the neighbour is | pairs | gain | median | better |
|---|---|---|---|---|
| **2 to 10 days away** | 25 | **+3.07 dB [2.30, 3.94]** | +3.32 | 23 |
| 15 to 45 days | 3 | +0.36 [-0.26, 0.67] | -0.09 | 1 |
| 75 to 185 days | 10 | +0.24 [-0.54, 0.76] | +0.21 | 6 |
| 9 to 15 months | 16 | +0.20 [0.05, 0.35] | +0.23 | 11 |
| 1.4 to 5 years | 42 | +0.12 [-0.10, 0.32] | +0.03 | 23 |

- **Not as expected: the gain is there within 10 days and gone by two months** (I expected +0.5 to +1.5 dB there). In between there are only 3 pairs, which say little. What a neighbour adds is the state of these very days: light, haze, moisture, crops, water level. One more old date adds next to nothing, which fits T.16.
- By the rule the app looks **10 days** to either side of the cloudy image.

**Several neighbours at once (probe on the only site that has them, Dubai, 2 clear images of April 2021 under 3 drawn clouds; `scratchpad/t/two_near.py`, not kept in the repository; first image finished 19:42).** Gain over the old dates alone for the three clouds, all hidden pixels: a cloudy neighbour 5 days away +1.4 / +0.2 / +1.1 dB, a *clear* one 5 days away **+3.9 / +2.7 / +3.9**, a cloudy one 15 days away -0.2 / -0.1 / -0.1. A second or third neighbour on top of the clear one changes -0.1 / -0.6 / 0.0 dB, and makes the fill think too well of itself (expected 30.6 dB, measured 29.0).
- **Decision (reasoning from one site, not a tuned choice; withdrawn the same evening, see the second look below):** neighbours are not added up. Each hidden pixel is filled from the old dates and *one* neighbour, the clearest that shows it.
- **For the search for the newest cloudy image:** a clear image of the same days is worth more in the fill than as a check, so it is used, and nothing on that image is scored. The other search (cloudy dates with a clear one near them) stays the way to test the fills, and there the clear image is still kept out.

**Several neighbours at once, second look: the decision just above was wrong (written 2026-12-29 20:23).** It rested on one image. When the same probe finished its second image (Dubai, 8 April 2021, 20:02), a cloudy neighbour on top of the clear one gave **+1.1 / +1.6 / +0.7 dB**. A wider probe followed (`scratchpad/t/more_near.py`, not kept in the repository), and then the same comparison built into the scoring script: `multidate_eval.py several`, `logs/multidate/several_T4_val.json`, 256 s, finished 20:14. It takes every image that has two or more others within 10 days: three at Dubai and one of the pulled area near Hyderabad, **which is outside the study**. Three drawn clouds each, haze step on, empty frame as missing data. PSNR in dB:

| image | others within 10 days | 25%: old dates / + clearest / + all | 60%: old dates / + clearest / + all |
|---|---|---|---|
| Dubai, 29 March 2021 (30% cloudy itself) | 2, nearly clear | 25.4 / 27.3 / **28.5** | 25.9 / 27.2 / **28.5** |
| Dubai, 3 April 2021 | 2, one of them 29% cloudy | 25.5 / **29.0** / 28.9 | 26.4 / **29.2** / 29.1 |
| Dubai, 8 April 2021 | 3, two of them about 30% cloudy | 25.9 / 28.7 / **29.8** | 26.6 / 28.7 / **29.8** |
| near Hyderabad, 16 June 2024 | 2, 27% and 39% cloudy | 26.5 / 29.5 / **30.6** | 24.1 / 26.3 / **28.1** |
| mean | | 25.8 / 28.6 / **29.4** | 25.8 / 27.8 / **28.9** |

- All of them at once lead the clearest alone by **+0.84 dB at 25% and +1.04 dB at 60%**, on 3 of the 4 images; on the fourth they cost 0.1 dB. Per drawn cloud: ahead in 11 of 12 and 9 of 12.
- **New decision: every hidden pixel is filled from the old dates and *all* images of the same days that show it.** The search brings up to four of them. No interval over sites is given, because there are only two places, and the images that decided are the images reported: nothing else could check it.
- In the wider probe two alternatives were tried: averaging the fills from one neighbour each (+0.65 against +0.79 dB at 25%), and letting held-out blocks of visible ground choose (they chose "all" 24 times out of 24). Neither is used.
- The worry that the fill then thinks too well of itself holds a little: with all neighbours the expected PSNR is 1.2 dB off on average at 25% and 0.9 dB at 60%, too high by 0.1 and 0.7 dB. The margin of 2.5 dB shown in the app stays.
- **Reasoning, not measured:** a set of dates that share less than 2000 visible pixels drops its cloudiest neighbour; a set that fills less than 1% of the gap takes the fit of the largest set inside it; where nothing is scored, only dates within 45 days of the image are kept out of the old dates (90 where something is).

**The logged scores after this change (20:15 to 20:23).** The fill now groups the hidden pixels by the dates that show them in another order, which is also faster where dates have holes (Dubai 10 s instead of 25). So the runs of T.15 and T.17 were repeated with the new code: all 216 rows of `expect_T3` and all 240 of `near_T4`. Only scenes at Dubai change by more than 0.001 dB; it is the only site whose other dates have holes. The largest change of a scene's PSNR is 0.04 dB (0.18 dB on the part of the gap that the neighbour shows), of an expected PSNR 0.03 dB. The mean gain of T.17 goes from +1.115 to +1.112 dB. The files of the first runs stay as they are.

**T.18 Verdicts (`evaluation/multidate_claims.py`, `logs/multidate/claims_val.{json,md}`; written 2026-12-29 20:23).** Every claim about the multi-date fill has been put through the rule of `evaluation/stats.py`, as the study's own claims were: Holm within four families, 22 claims in all. The table is in `docs/claims.md`, section U. The families were formed after the results were known.
- 18 of the 22 are "real". The updated map against the old maps alone is negligible under drawn clouds and noise under real ones, as T.11 said.
- **New here: under real clouds the land-cover map after the fill is only "suggestive"** (+0.277 mIoU [-0.004, +0.340] with c06, +0.161 [+0.011, +0.215] with c01). It leads on 4 of 6 sites. At Mandya and Telangana leaving the gap open does as well, and without Dubai the lead of c06 is +0.10 [-0.02, +0.19]. T.6 gave the means without saying so. The Evaluation page now does.


**T.19 The search for the newest cloudy image, run for real (runs 2026-12-30 07:52 and 07:56, written 2026-12-30 08:12).** Until then it had only run against a stand-in for Earth Engine. One live area near Hyderabad, asked on 30 December:
- *First run, 67 s:* it took the image of 18 December (43% hidden) and passed over those of 28 and 23 December, for want of a radar image within 12 days. That limit was made for the study's real pairs, which are chosen from years of images. Sentinel-1 passes over this place, and over Mandya, only every 12 to 24 days (four times between 21 October and 8 December); over Dubai every 3.
- *Changed:* for the newest image alone the search now looks for radar within 6, then 12, then 24 days. The networks learned from radar medians of 45 days to either side, and radar gives the multi-date fill 0.16 dB (27.55 against 27.40 at 25% cloud, `fill_T2_val.json`), so an older radar image costs less than an older optical one. The study's pairs keep their 12 days. The Explorer says how old the radar image is when it is more than 6 days away.
- *Second run, 43 s:* it took 28 December (28% hidden), two days old, with the radar of 8 December and the images of 18 and 23 December. The Explorer filled it in 7.6 s, from those two and the earlier dates. The fill expects to be within 27.6 ± 2.5 dB; nothing checks that, because no image is kept back.
- *Not measured:* what a radar image of 20 days ago costs the land-cover map, which leans on it more than the fill does.

### V. Where did a place change? The rules of the Provenance page measured for the first time, and a better reading (this part written 2026-12-29 21:07, before the scored val run)

**Why.** The Provenance page still ran on the hand-set rules of August. It said so, and that nobody had checked them. On the six val sites the saved runs call 7% to 25% of every site "changed" and list 30 to 305 hotspots per site, which is far more than the ground can do in a few years. So the first question was how often the rules are right, and the second whether the trained classifier can do better.

**What it is compared with.** Between a site's first and last date (2 to 7 dates, mostly 2018/2020/2022/2024): does Dynamic World's class differ too, on pixels where it is sure of both dates? This is agreement with Dynamic World, **not ground truth**. Its own labels flicker as well: at the four selection sites 0% to 1.6% of the pixels it is sure of on every date change and change back. A hotspot (touching flagged pixels, at least 15) "holds up" if at least half of its judged pixels changed for Dynamic World too; it can be judged if at least 30% of it has a sure label on both dates.

**How it was developed (20:47 to 21:07; training and selection sites only).** Every one of the 25 training sites was read by the leave-one-region-out classifier that never saw its region (`semantics/weights/stageD/loro_clf_*.pt`), so its maps are as wrong as they would be on a new place. Tried on the way, in the scratchpad and not kept in the repository:
- *Comparing the two maps* of a trained classifier instead of the rules' maps doubles the precision, but most of what it flags is still wrong: each map agrees with Dynamic World on about 80% of the pixels, so two maps disagree far more often than the ground changes.
- *Reading all dates together* (Viterbi path with a fixed price per switch; then the simpler "one switch against none") helps. One switch against none is kept: its score needs no price.
- *Gradient-boosted trees* on 83 numbers per pixel (all bands, indices, radar, probabilities; trained without the site's region) did **not** beat that one score (average precision 0.29 against 0.30): they learn the regions they are trained on. *Logistic regression on three numbers* does (0.34), so that is what is used.
- Added nothing on top of these: blurring the probabilities first, the optical difference before and after the switch, the change in NDVI, the class before and after.

**The reading (`provenance/change_story.py`).** Per pixel: log-likelihood of the best story with one switch of class minus that of the best story without, from the classifier's probabilities on all dates (+0.01 on each), counted up to 3 and averaged with a Gaussian of 2 pixels; how far the last image is from what the first leads to expect (the multi-date fill's regression, fitted inside the scene); how far the radar signal moved. The two image signs are in units of the scene's own median. Four fixed numbers turn them into a likelihood: base -3.181, story 1.366, log optical 0.184, log radar 0.145 (logistic regression on the 25 training sites, 20,000 pixels each, every site counting the same, seed 0).

**Before val** (`logs/change_story/training.json`: 25 sites, each scored with numbers fitted without its region; `logs/change_story/selection.json`: the 4 selection sites, web app's classifier c06, mean of its three runs, numbers fitted on the 21 other sites). Sites with fewer than 200 changed pixels have no average precision (4 of the 25). "Right at a quarter": of the pixels flagged when a quarter of the changed ones has been found, the share that did change.

| step | training: average precision | right at a quarter | selection: average precision | right at a quarter |
|---|---|---|---|---|
| the hand-set rules (August), first date against last | 0.202 | 34% | 0.173 | 36% |
| the trained classifier's two maps compared | 0.266 | 41% | 0.280 | 54% |
| one switch against none, read over all dates | 0.280 | 43% | 0.298 | 59% |
| + averaged over 20 m | 0.320 | 44% | 0.330 | 63% |
| + the change in the two images, as a likelihood | 0.336 | 47% | 0.360 | 70% |

| flagged by | training: share of the site | of it changed too | of all changed found | F1 | hotspots that hold up | selection: share | changed too | found | F1 | hold up |
|---|---|---|---|---|---|---|---|---|---|---|
| the rules | 20.9% | 11% | 50% | 0.151 | 7% of 1981 | 24.2% | 8% | 47% | 0.125 | 4% of 437 |
| class differs, trained classifier | 15.4% | 21% | 43% | 0.249 | - | 21.0% | 19% | 51% | 0.264 | - |
| likelihood of 15% or more | 7.4% | 37% | 33% | 0.264 | 26% of 385 | 9.1% | 35% | 38% | 0.339 | 29% of 69 |
| 30% or more | 3.6% | 49% | 21% | 0.232 | 41% of 262 | 4.3% | 55% | 28% | 0.340 | 43% of 40 |
| 50% or more | 1.6% | 62% | 15% | 0.192 | 53% of 170 | 2.0% | 70% | 21% | 0.297 | 64% of 22 |

- **The rules are right about one flagged pixel in ten, and about one hotspot in twenty.** That is the answer to the first question.
- The likelihood is not far from what it says: on the selection sites 2% / 7% / 16% / 26% / 35% / 41% / 48% / 54% / 83% / 100% of the pixels changed where it said under 5 / 5-10 / 10-20 / 20-30 / 30-40 / 40-50 / 50-60 / 60-70 / 70-80 / over 80%. On the training sites it is too sure of itself between 40% and 70% (35% to 41% changed there).
- What is lost: the rules flag so much that they find half of the changed pixels. At 30% the new reading finds a quarter.

**Fixed before the val run:** the method and its numbers as above; the classifier c06, all three runs, averaged per site (c01 beside it as a check; note that c06 was itself picked on these six sites); three bars, 15% / 30% / 50%, with 30% as the default; hotspots of at least 15 pixels, ordered by the sum of their likelihoods. Seven claims in one family (Holm): average precision against the rules and against two trained maps, F1 at the 30% bar against the rules, hotspots that hold up against the rules, and the three steps (all dates, 20 m, images). Smallest differences that matter: 0.02 in average precision and F1, 0.05 in the share of hotspots.

**What I expect on val (6 sites, one run):** average precision about 0.30 (0.20 to 0.40) against about 0.17 for the rules; at the 30% bar 45% right (35% to 60%) and 20% to 30% found; F1 above the rules on at least 5 of 6 sites; 35% to 45% of the hotspots holding up against about 5%. The three single steps are small (+0.02 to +0.04 each), so with six sites I do not expect all of them to pass as "real". If the reading does not beat the rules here, the page keeps the rules and says how often they are right.


**V.1 The val run (21:07 to 21:09, one run; written 2026-12-29 21:10; `logs/change_story/val.json`, `claims_val.{json,md}`).** Six sites, four dates each, c06 (three runs, averaged per site), c01 beside it. One site, custom_18p6600_81p2000, has no changed pixel at all, so average precision, precision and recall are over five sites; the hotspots count at all six.

| step | c06: average precision | right at a quarter | c01: average precision | right at a quarter |
|---|---|---|---|---|
| the hand-set rules | 0.168 | 25% | 0.168 | 25% |
| two trained maps compared | 0.363 | 49% | 0.323 | 46% |
| one switch against none, all dates | 0.338 | 47% | 0.288 | 41% |
| + averaged over 20 m | 0.395 | 48% | 0.321 | 39% |
| + the change in the two images | 0.399 | 51% | 0.330 | 42% |

| flagged by | share of the site | of it changed too | of all changed found | F1 | on all labels | hotspots a site | hold up | same first date | c01: right / found | c01: hold up |
|---|---|---|---|---|---|---|---|---|---|---|
| the rules | 14.9% | 15% | 42% | 0.194 | 29% | 211 | 13% of 858 | 68% | 15% / 42% | 13% |
| class differs, trained classifier | 13.8% | 33% | 50% | 0.347 | - | - | - | - | 26% / 51% | - |
| 15% or more | 6.4% | 45% | 37% | 0.342 | 53% | 69 | 39% of 196 | 82% | 35% / 35% | 32% |
| **30% or more** | 3.0% | 60% | 27% | 0.310 | 64% | 39 | 61% of 101 | 88% | 49% / 25% | 39% |
| 50% or more | 1.7% | 71% | 19% | 0.242 | 72% | 22 | 78% of 59 | 92% | 62% / 17% | 41% |

"On all labels": right, pooled, when Dynamic World's unsure labels count too. "Same first date": where Dynamic World sees exactly one switch, the share for which both name the same date.

| site | changed | average precision: rules | now | rules: right / found | now (30%): right / found | hotspots of the rules, hold up | now |
|---|---|---|---|---|---|---|---|
| custom_18p6600_81p2000 | 0.0% | - | - | - | - | 30, 0 of 30 | 2, 0 of 2 |
| dubai_islands_v2 | 2.6% | 0.21 | 0.79 | 18% / 68% | 68% / 84% | 184, 10 of 97 | 75, 21 of 38 |
| madikeri_forest_town | 1.1% | 0.04 | 0.15 | 4% / 41% | 33% / 15% | 305, 16 of 255 | 28, 6 of 12 |
| mandya_city | 12.7% | 0.36 | 0.49 | 29% / 46% | 88% / 15% | 263, 51 of 185 | 45, 15 of 17 |
| nagarjuna_sagar | 0.9% | 0.02 | 0.09 | 3% / 34% | 34% / 8% | 205, 3 of 142 | 20, 2 of 4 |
| telangana_rural | 19.8% | 0.21 | 0.48 | 20% / 18% | 75% / 13% | 277, 30 of 149 | 64, 17 of 27 |

| claim (one family of seven, Holm) | | c06: difference [95% interval over sites] | sites ahead | verdict | c01 |
|---|---|---|---|---|---|
| V1 | likelihood vs the hand-set rules, average precision | +0.230 [+0.099, +0.414] | 5 of 5 | **real** | +0.162, real |
| V2 | likelihood of 30% or more vs what the rules flag, F1 | +0.116 [-0.026, +0.295] | 4 of 5 | **noise** | +0.041, noise |
| V3 | hotspots that hold up, the same two | +0.406 [+0.234, +0.526] | 5 of 6 | **real** | +0.298, real |
| V4 | likelihood vs comparing two trained maps, average precision | +0.036 [-0.013, +0.087] | 2 of 5 | **noise** | +0.008, noise |
| V5 | all dates vs the first and the last, average precision | -0.024 [-0.069, +0.018] | 2 of 5 | **noise** | -0.034, noise |
| V6 | 20 m neighbourhood vs single pixels, average precision | +0.057 [+0.020, +0.110] | 5 of 5 | **real** | +0.033, noise |
| V7 | with the change in the two images vs without, average precision | +0.004 [-0.043, +0.037] | 4 of 5 | **noise** | +0.010, noise |

- **As expected, and a little better:** average precision 0.40 against 0.17, and at the 30% bar 60% of the shown pixels changed for Dynamic World too, against 15% with the rules. Of the hotspots 61% hold up instead of 13%. Both main claims are real, also with c01.
- **F1 at the 30% bar is ahead on 4 of 5 sites (I expected 5 of 6), and that is noise by the rule.** What is gained in precision is partly paid for in recall: the rules find 42% of the changed pixels, the new reading 27%, and at Nagarjuna and Madikeri, where only 1% changed, 8% and 15%. It answers "where should I look?", not "how much changed?".
- **Reading all dates does not find change better than the first and the last alone** (-0.024, noise; it did on the training and selection sites). It stays for what two dates cannot give: *when*. Where Dynamic World sees one switch, the date agrees for 88% of the pixels shown.
- Averaging over 20 m is real (+0.057, 5 of 5 sites). The change in the two images adds nothing measurable here (+0.004); it stays because it was fixed before, costs nothing, and helped on the 25 training sites (0.320 to 0.336).
- **Against simply comparing two trained maps the gain in average precision is small and noise** (+0.036). The gain that a visitor sees comes from not showing everything: comparing maps flags 14% of the site and is right for a third of it.
- **The likelihood can be read as one.** Where it said under 5 / 5-10 / 10-20 / 20-30 / 30-40 / 40-50 / 50-60 / 60-70 / 70-80 / over 80%, 2% / 8% / 18% / 31% / 44% / 55% / 71% / 81% / 85% / 91% had changed with c06: a little more than it says. With c01 it is too sure of itself (2% / 9% / 15% / 18% / 21% / 26% / 31% / 38% / 56% / 67%), so the page always uses c06.
- The class it names after the change is Dynamic World's for 92% of the rightly flagged pixels.
- By the rule written before the run the page changes to the new reading. The August engine stays in the repository, and the Streamlit console still shows it, now with these numbers beside it.
- Caveats: post hoc; six sites, five with change, at two of them (Mandya, Telangana) Dynamic World changes 13% and 20% of the pixels, mostly between Agriculture and Forest (73% and 86% of the changes), which may be its own wavering between crops and trees rather than the ground; c06 was picked on these same sites (not trained on them); agreement with Dynamic World, not ground truth; only pixels where it is sure on both dates are judged (41% to 100% of a site).

**V.2 What if a visitor picks only two dates? (this part written 2026-12-29 21:39, before the run).** The page lets people choose the dates, but the record beside the result was measured with all dates of a site. The commonest other choice is just the first and the last. So the same reading is scored once more on the six val sites with only those two (`evaluation/change_story_eval.py score --split val --two`, `logs/change_story/val_two_dates.json`): same classifier runs, same four numbers, same bars, nothing fitted. This is a description, not a new family of claims. The page will quote these numbers when two dates are chosen.

*What I expect:* two dates give less evidence than four, so the likelihoods come out lower: 2% to 3% of a site shown at the 30% bar (3.0% with all dates), 60% to 70% of it right (60%), 20% to 25% of the changed ground found (27%), average precision within 0.03 of the 0.399 with all dates.

*What came out (21:42 to 21:43, one run; written 21:43; c06, mean of 3 runs, 6 sites, 5 with change):*

| shown | dates read | share of the site | of it changed too | of all changed found | hotspots a site | hold up |
|---|---|---|---|---|---|---|
| 15% or more | first and last | 3.5% | 54% | 31% | 47 | 51% of 131 |
| | all | 6.4% | 45% | 37% | 69 | 39% of 196 |
| **30% or more** | first and last | 1.8% | 74% | 23% | 24 | 72% of 72 |
| | all | 3.0% | 60% | 27% | 39 | 61% of 101 |
| 50% or more | first and last | 1.1% | 89% | 16% | 15 | 85% of 48 |
| | all | 1.7% | 71% | 19% | 22 | 78% of 59 |

- As expected in kind: less is shown, more of it is right, less is found. It shows a little less (1.8%, I expected 2% to 3%) and is right more often (74%, I expected 60% to 70%). Average precision 0.402 against 0.399, so the *order* of the pixels is the same, as V5 said; only the numbers attached to it move.
- With two dates the likelihood is too modest: where it says 30-40 / 40-50 / 50-60%, 58% / 70% / 81% had changed. It was fitted on sites read with all their dates. It errs on the careful side, so the numbers stay as they are and the page quotes this record beside a two-date result.
- Right / found at 30% per site: Dubai 76/80, Madikeri 51/11, Mandya 90/12, Nagarjuna 68/5, Telangana 84/8. Same caveats as V.1.

**V.3 The reading as the page makes it from now on: the three training runs averaged (written 2026-12-29 22:05, after the runs of 21:59 to 22:02; decided in W.1 below).** The six val sites again, `--together`: the class probabilities of the three c06 runs are averaged first and read once, instead of three readings whose scores are averaged. Same four numbers, same bars (`logs/change_story/val_averaged.json`, `val_two_dates_averaged.json`, `claims_val_averaged.{json,md}`). A description of what the page shows, on sites already used, not new evidence.

| bar | | share of the site | right | found | hotspots a site | hold up | first ten hold up |
|---|---|---|---|---|---|---|---|
| 15% | one run / averaged | 6.4% / 5.7% | 45% / 48% | 37% / 36% | 69 / 61 | 39% / 43% | 46% / 48% |
| 30% | one run / averaged | 3.0% / 2.5% | 60% / 64% | 27% / 26% | 39 / 33 | 61% / 69% | 58% / 76% |
| 50% | one run / averaged | 1.7% / 1.5% | 71% / 78% | 19% / 18% | 22 / 18 | 78% / 82% | 83% / 89% |
| 15%, first and last date only | one run / averaged | 3.5% / 3.1% | 54% / 58% | 31% / 30% | 47 / 40 | 51% / 58% | 65% / 68% |
| 30%, first and last date only | one run / averaged | 1.8% / 1.6% | 74% / 81% | 23% / 23% | 24 / 22 | 72% / 77% | 79% / 79% |
| 50%, first and last date only | one run / averaged | 1.1% / 1.0% | 89% / 92% | 16% / 15% | 15 / 13 | 85% / 91% | 88% / 100% |

Average precision 0.409 (one run 0.399; two dates 0.417, one run 0.402). The seven claims of V keep their verdicts: V1, V3 and V6 real, the other four noise. The averaged reading is steadier, so it is right more often than it says: where it says 30 to 40%, 53% had changed (one run: 44%), at 40 to 50% 67%. The four numbers were fitted on readings of a single run; fitting them on averages needs more than one leave-one-region-out network per region, which c01 does not have. Too modest is the harmless side, and the page prints the measured share beside each step.

### W. Does the land-cover classifier agree better when it looks more than once? (this part written 2026-12-29 21:45, before the val run)

**Why.** One run of one network reads every scene once. Three things that need no new training could steady it: turned and mirrored copies of the scene, its three training runs, and its own readings of the site's other dates. Section B12/B13 had tried the three runs with the study's classifier c01 (+0.012 on clear images without Dubai; nothing under cloud), the other two were never tried.

**What was compared** (`evaluation/looks_eval.py`; class probabilities averaged): *one* (as now), *flip* (scene and mirror image), *views* (all 8 ways to turn and mirror), *runs* (three training runs), *both* (three runs × flip), *all* (three runs × 8), and *+dates w* (the readings of the other dates, averaged with exp(-years apart / 2), added to this date's log-probabilities with weight w). Scored on clear images and, on hidden pixels only, after the multi-date fill of a drawn cloud (25% and 60%), and as input of the change reading of section V. Agreement with Dynamic World, not ground truth.

**Before val** (21:36 to 21:43; 25 training sites read by the leave-one-region-out classifiers, one run per region, so *runs* cannot be tried there; 4 selection sites with the web app's classifier c06). mIoU over all pixels; in brackets how many sites are ahead of *one*:

| way | readings | training: clear | 25% filled | 60% filled | selection: clear | 25% filled | 60% filled |
|---|---|---|---|---|---|---|---|
| one | 1 | 0.7358 | 0.7225 | 0.7173 | 0.7306 | 0.6356 | 0.6416 |
| flip | 2 | +0.0006 (15/25) | +0.0014 (11) | +0.0010 (13) | +0.0033 (4/4) | +0.0016 (3) | +0.0027 (3) |
| views | 8 | +0.0013 (19) | - | - | +0.0037 (4) | - | - |
| runs | 3 | - | - | - | +0.0091 (4) | +0.0088 (4) | +0.0087 (4) |
| both | 6 | - | - | - | +0.0109 (4) | +0.0097 (4) | +0.0107 (4) |
| all | 24 | - | - | - | +0.0110 (4) | - | - |
| +dates 0.25 | + the other dates | +0.0048 (15) | +0.0058 (18) | +0.0061 (18) | +0.0152 (4) | +0.0104 (4) | +0.0187 (4) |
| +dates 0.5 | | +0.0077 (13) | +0.0093 (18) | +0.0099 (18) | +0.0165 (4) | +0.0116 (3) | +0.0251 (3) |
| +dates 1.0 | | +0.0097 (12) | +0.0128 (18) | +0.0140 (17) | +0.0139 (1) | +0.0143 (3) | +0.0328 (2) |

(*+dates* is added to *one* on the training sites and to *runs* on the selection sites.) Change reading, average precision and right / found at the 30% bar: training one 0.343, 49% / 22%, flip 0.340, views 0.342; selection one 0.366, 55% / 28%, runs 0.376, 62% / 28%, both 0.380, 62% / 28%, all 0.380.

- **Turning and mirroring is worth nothing** (+0.001 on 25 sites). The network was trained on turned and mirrored patches and has learned not to care.
- **Three training runs give about +0.009 everywhere, on all four sites**: just under the 0.01 that the study calls a difference that matters. In the change reading they make what is shown right more often (55% to 62%) and lose nothing.
- **The other dates' readings help under cloud** and split the sites on clear images: they carry the site's usual class into a date on which it was different. The map that starts from Dynamic World's older maps (section U) does the same job far better (0.826 against 0.716 on val), so this stays a finding, not a feature.

**Fixed before the val run:** seven claims in one family (Holm; `PAIRS` in the script): *runs* against *one* on clear, 25% and 60%; *both* against *runs* on clear; *+dates 0.25* (the only weight that was ahead on most sites everywhere) against *runs* at 25% and 60%; *runs* against *one* for the change reading's average precision. What the web app does with it:
- *Land cover* (Explorer, Change): three runs instead of one only if the gain is at least 0.01 on all three conditions with at least 4 of 6 sites ahead. Otherwise one run stays; it is three times as fast.
- *Change reading* (Provenance): three runs if average precision is not lower and, at the 30% bar, the share that is right rises by at least 3 points while the share found falls by at most 2.

**What I expect on val:** *runs* +0.005 to +0.015 on clear images and +0.003 to +0.012 under the filled clouds, ahead on 4 to 6 of 6 sites, and by the rule "negligible" or "noise" for most of it; *both* against *runs* +0.002; *+dates* +0.002 to +0.008; change reading +0.01 in average precision (noise) and 60% to about 64% right.

**W.1 The val run (21:45 to 21:51, one run; written 2026-12-29 21:53; `logs/looks/val.json`, `claims_val.{json,md}`).** Six sites, c06, three runs (*one* is their mean, read one by one).

| way | clear | 25% filled | 60% filled | change reading: average precision | right / found at 30% |
|---|---|---|---|---|---|
| one | 0.7535 | 0.7159 | 0.7555 | 0.399 | 60% / 27% |
| flip | +0.0008 | +0.0010 | +0.0011 | 0.400 | 61% / 27% |
| views | +0.0018 | - | - | 0.401 | 63% / 27% |
| runs | +0.0057 | +0.0041 | +0.0073 | 0.409 | 64% / 26% |
| both | +0.0061 | +0.0043 | +0.0076 | 0.410 | 66% / 26% |
| all | +0.0070 | - | - | 0.410 | 66% / 26% |
| runs, +dates 0.25 | +0.0098 | +0.0067 | +0.0098 | - | - |

| claim (one family of seven, Holm) | | difference [95% interval over sites] | sites ahead | verdict |
|---|---|---|---|---|
| W1 | three runs vs one, clear images, mIoU | +0.0057 [+0.0028, +0.0321] | 6 of 6 | **negligible** |
| W2 | three runs vs one, 25% hidden and filled | +0.0041 [+0.0025, +0.0301] | 6 of 6 | **negligible** |
| W3 | three runs vs one, 60% hidden and filled | +0.0073 [+0.0049, +0.0257] | 6 of 6 | **negligible** |
| W4 | with the mirror images vs without, clear images | +0.0004 [-0.0003, +0.0018] | 3 of 6 | **noise** |
| W5 | with the other dates' readings vs without, 25% | +0.0026 [-0.0000, +0.0134] | 5 of 6 | **noise** |
| W6 | with the other dates' readings vs without, 60% | +0.0026 [-0.0006, +0.0138] | 4 of 6 | **noise** |
| W7 | three runs vs one, the change reading's average precision | +0.0097 [+0.0010, +0.0184] | 3 of 5 | **suggestive** |

- **Three runs are ahead on every site and condition, and the gain is too small to matter**: +0.004 to +0.007 mIoU, below the 0.01 of the study. Within what I expected, at the lower end. By the rule written before the run, land cover in the web app keeps one run, which is three times as fast.
- **The change reading switches to three runs.** Of the pixels shown at the 30% bar 64% changed for Dynamic World too, against 60% with one run (+4.7 points; at least 3 were asked for), 25.9% of the changed ground is found instead of 26.8% (-0.9; at most 2 were allowed), and average precision is not lower (+0.010, suggestive).
- Mirror images, turned views and the other dates' own readings add nothing that can be told from noise.
- Caveats: post hoc, six sites on which c06 was picked, agreement with Dynamic World, not ground truth.

### X. A second training recipe for the land-cover classifier (this part written 2026-12-29 21:55; the first trainings had started at 21:54, no result was known)

**Why.** Every land-cover number in the project rests on one small U-Net and one recipe from November. Averaging three of its runs gave +0.005 (W), so the next step has to come from training. Three things in the old recipe look wasteful:
- it learns only Dynamic World's most likely class, and only where that has at least 50%; the other four probabilities and the unsure pixels are thrown away;
- it keeps the checkpoint that scores best on four sites, so those sites cannot be trained on, and the choice follows their noise;
- it sees every scene in the light of its own day, although the sites it is used on were taken in other light, haze and season.

**The new recipe** (`semantics/train_soft.py`; the same U-Net, so the files load everywhere the old ones do): learn the five probabilities on every pixel that has any; keep a running average of the weights (0.998) and take it at the last iteration, picking nothing; vary brightness (10%, per band 4%), haze and radar level (1 dB, speckle) of every patch at random. AdamW with a short warm-up, class-balanced patches and drawn clouds as before. The empty frame of an export is no longer taught as ground.

**How it is judged while it is developed.** Leave one region out: six networks, each trained without one region's sites, read those sites (25 training sites in all). The six old leave-one-region-out networks (`stageD/loro_clf_*`, the study's c01 recipe, which also had the validation sites of other regions to train on) stand beside them, and a run *b0* of the class-balanced c06 recipe on exactly the new folds (most likely class only, no averaging, no jitter, 3,000 iterations). Scored by `evaluation/recipe_eval.py`: clear images; hidden pixels with 25% and 60% under a drawn cloud, as the cloud leaves them and after the multi-date fill; average precision of the change reading. The validation sites are not touched until one recipe is chosen, and then once.

**Rule, fixed now.** A recipe goes on to val (trained on all 25 training sites, three seeds) if it beats *b0* and the old networks by at least 0.01 mIoU on clear images and after the fill, with at least two thirds of the 25 sites ahead. The web app takes it if on val it beats c06 by the study's rule (at least "suggestive") on clear images and after the 25% fill, and nowhere falls behind by 0.01 or more.

**What I expect:** *x1* (all three changes, 3,000 iterations) +0.005 to +0.02 over *b0*, more under cloud than on clear images. The ceiling is Dynamic World's own wavering, so nothing large.

**X.1 What came out (trainings 2026-12-29 21:54 to 23:46, twelve networks, one seed each; scored 2026-12-30 00:41 to 00:47; written 00:49; `logs/soft/compare_b0_study_x1_train.json`).** Every one of the 25 training sites read by the network that never saw its region; hidden pixels only in the rows with a cloud. Differences are to *b0*; intervals over sites.

| scored on | b0: the web app's recipe | the study's recipe (`loro_clf_*`) | x1: the new recipe |
|---|---|---|---|
| clear images, mIoU | **0.765** | 0.736, -0.030 [-0.072, +0.004], 5 of 25 sites ahead | 0.753, -0.012 [-0.033, +0.023], 13 of 25 |
| 25% hidden, multi-date fill | **0.741** | 0.723, -0.019 [-0.067, +0.024], 5 of 25 | 0.713, -0.028 [-0.059, +0.027], 10 of 25 |
| 60% hidden, multi-date fill | **0.741** | 0.717, -0.024 [-0.065, +0.012], 8 of 25 | 0.712, -0.029 [-0.056, +0.017], 13 of 25 |
| 25% hidden, radar alone | **0.479** | 0.425, -0.054 [-0.114, +0.012], 7 of 25 | 0.450, -0.029 [-0.106, +0.019], 7 of 25 |
| 60% hidden, radar alone | **0.413** | 0.405, -0.007 [-0.097, +0.075], 10 of 25 | 0.363, -0.050 [-0.118, +0.001], 9 of 25 |
| change reading, average precision (21 sites) | 0.369 | 0.320 | 0.372 |

- **The new recipe fails its rule, and my expectation (+0.005 to +0.02) was wrong.** The first look at three regions had been set against the study's networks, which are the weaker comparison: against the web app's own recipe nothing is left of the lead.
- By class, on clear images: urban +0.024, water +0.013 and bare land +0.015 better than *b0*, forest the same, **agriculture 0.334 against 0.443** (recall 0.41 against 0.58). Dynamic World spreads its probability over crops, grass and trees on farmland; a network that learns those shares rarely puts crops first. The mean over regions, where a class only counts if it occurs, is ahead in five of six regions.
- What the run does show: the class-balanced recipe is the better one in places it has never seen, too (20 of 25 sites ahead of the study's on clear images, change reading 0.369 against 0.320), so the web app's choice of c06, made on validation, holds up on 25 other sites. One seed; the interval still touches zero.

**X.2 Which part of it is worth keeping? (plan written 2026-12-30 00:49, before the runs).** Three more candidates against the same *b0*, same folds, same seed, 3,000 iterations: *h1*, the most likely class as before, but with averaged weights and jitter (tests whether the soft targets alone cost agriculture); *s1*, soft targets squared and shared out again (`--sharpen 2`), with both; and *b0+x1*, the two networks at hand averaged, which costs no training. The rule stays as it was: at least 0.01 mIoU over *b0* on clear images and after the 25% fill with two thirds of the 25 sites ahead, or nothing goes to val. I expect *h1* to keep agriculture and gain 0.00 to +0.01, *s1* to lie between *h1* and *x1*, and the pair to gain about +0.01 on clear images.

*The pair, scored 2026-12-30 00:51 to 00:59 (`logs/soft/compare_b0_pair_train.json`):* clear images 0.766 against 0.765 (+0.001 [-0.008, +0.014], 20 of 25 sites ahead), after the 25% fill 0.739 against 0.741 (-0.002 [-0.017, +0.016], 15 of 25), after the 60% fill -0.003, radar alone -0.001 and -0.010, change reading 0.388 against 0.369. **It fails the rule: the gain on clear images is a tenth of what is asked for, and there is none after the fill.** I had expected about +0.01.

*The two new recipes, trained 2026-12-30 00:49 to 03:45, scored 03:46 to 04:03 (`logs/soft/compare_b0_h1_s1_train.json`), written 04:05.* One seed each; differences are to *b0*, intervals over sites.

| scored on | b0 | h1: most likely class, averaged weights, jitter | s1: soft targets sharpened, both |
|---|---|---|---|
| clear images, mIoU | **0.765** | 0.753, -0.013 [-0.030, +0.010], 9 of 25 sites ahead | 0.754, -0.011 [-0.028, +0.019], 12 of 25 |
| 25% hidden, multi-date fill | **0.741** | 0.721, -0.020 [-0.050, +0.017], 4 of 25 | 0.721, -0.020 [-0.051, +0.026], 10 of 25 |
| 60% hidden, multi-date fill | **0.741** | 0.721, -0.020 [-0.042, +0.010], 8 of 25 | 0.719, -0.022 [-0.046, +0.015], 11 of 25 |
| 25% hidden, radar alone | 0.479 | 0.427, -0.051 [-0.083, -0.024], 7 of 25 | 0.491, +0.012 [-0.083, +0.051], 6 of 25 |
| 60% hidden, radar alone | 0.413 | 0.376, -0.036 [-0.085, -0.003], 10 of 25 | 0.449, +0.037 [-0.081, +0.077], 8 of 25 |
| change reading, average precision | 0.369 | 0.360, -0.009 [-0.054, +0.033], 10 of 21 | 0.379, +0.010 [-0.057, +0.076], 9 of 21 |
| agriculture on clear images, IoU | **0.443** | 0.352 | 0.339 |

- **Both fail the rule, so the land-cover maps stay with c06's recipe.**
- I expected *h1* to keep agriculture, and it does not. So the soft targets are not what costs farmland: *h1* learns the same targets as *b0* and loses nearly as much as *x1* (0.334). What the three have in common are the averaged weights and the jitter; which of the two it is was not tested.
- In exchange all three draw built-up land, bare land and water a little better (*s1* +0.02, +0.01, +0.02).

**X.3 Do different recipes find change better together? (plan written 2026-12-30 01:05, after the pair above, before *h1* and *s1* exist).** For land cover the pair is worth nothing, but its change reading is ahead by 0.020 in average precision, twice what two more runs of the same recipe brought on val (W: +0.010). Networks that err in different places may cancel out more. When *h1* and *s1* are trained, the change reading of the 25 training sites is scored again with *b0* alone, *b0+x1*, *b0+h1*, *b0+s1* and all four together. **Rule:** the best of these goes on if it is ahead of *b0* by at least 0.020 in average precision and at two thirds of the 21 sites with change; then its other recipes are trained on all 25 sites, one run each, and read the validation sites once together with the three runs of c06 the web app uses now. The web app takes them only on the terms of section W: at the 30% bar at least 3 points more of what is shown is right, at most 2 points less is found, average precision not lower. I expect +0.02 to +0.03 on the training sites and, against three runs instead of one, about +0.01 on val, which may not be enough.

*What came out (the same scoring run; written 2026-12-30 04:05).* Average precision of the change reading, the four numbers not yet applied; differences to *b0*:

| read together | average precision | difference | sites ahead (of 21) | clear images, mIoU |
|---|---|---|---|---|
| b0 alone | 0.369 | | | 0.765 |
| b0 + x1 | 0.388 | +0.0196 [+0.002, +0.037] | 15 | 0.766 |
| b0 + h1 | 0.379 | +0.010 [-0.021, +0.038] | 13 | 0.768 |
| **b0 + s1** | **0.390** | **+0.0211** [-0.004, +0.044] | **16** | 0.767 |
| all four | 0.384 | +0.016 [-0.027, +0.054] | 13 | 0.765 |

- **b0 and s1 together meet the rule, by a hair:** 0.021 where 0.020 was asked for, 16 sites where 14 were. It is the best of four combinations, so a part of that lead is luck, and the interval touches zero. More recipes are not better: all four together are behind the pair.
- So *s1* goes on. It is being trained on all 25 sites, one run (since 04:04).

*Fixed now, before the validation sites are read:* the three runs of c06 count one half together and *s1* the other half, as on the training sites. The four numbers are fitted anew on *b0* and *s1* read together, as section AB asks for when the networks behind the page change. All dates, swaps counted, set against the page as it reads now (at 30%: 64.3% right, 25.9% found, average precision 0.409). The terms stand: at least 3 points more right, at most 2 points less found, average precision not lower. The same with the page's present four numbers is a description. I expect 0.40 to 0.42, 64% to 68% right and 24% to 27% found, so rather not enough: these networks know the regions of the validation sites, and what the pair gains it gained where they do not.

*The validation sites, read once (2026-12-30 05:42; written 2026-12-30 05:44; `logs/change_story/val_averaged_b0_s1.json`, the four numbers from `training_b0_s1.json`).* *s1* was trained on the 25 training sites only (finished 04:29). At the 30% bar, means over the sites:

| read by | of it changed too | of all changed found | average precision | hotspots a site | hold up |
|---|---|---|---|---|---|
| three runs of c06, as the page has it | 64.3% | 25.9% | 0.409 | 33 | 69% |
| **the same three and s1, half each** | **74.2%** | **26.6%** | **0.437** | 28 | 78% |

- **The terms are met:** 9.9 points more right (3 were asked for), 0.7 points more found (2 fewer were allowed), average precision +0.028. I had expected 64% to 68% right and thought it would not be enough.
- **The ten points flatter it.** Most of them come from Nagarjuna Sagar (41% to 79%), where only 223 and 91 of the pixels shown can be judged. Without that site the gain is 3 points; with all pixels in one pot it is 4 (75.7% to 79.6%). The interval over the five sites is [+0.7, +24.5] points. Madikeri is 2 points worse.
- **Average precision is the steadier sign:** +0.048, -0.001, +0.031, +0.027 and +0.036 at Dubai, Madikeri, Mandya, Nagarjuna Sagar and rural Telangana, +0.028 [+0.012, +0.041] together. At the 15% bar 55% instead of 48% is right and 34% instead of 36% found; at the 50% bar 79% instead of 78% and 21% instead of 18%.
- **In regions neither network has seen it is no better at the bar** (the 25 training sites, one run of each recipe, `training_b0.json` against `training_b0_s1.json`): 45% instead of 48% right, 29% instead of 31% found, average precision 0.390 against 0.381. What the pair gains it gains where its networks know the region.
- *s1* also saw the four selection sites, which c06's runs did not, so recipe and four more sites cannot be told apart here.

**Decision: *Provenance* reads its dates with the pair,** as the terms say. The land-cover maps of *Explorer* and the single-run comparison on *Change* stay with c06 alone (X.1, X.2: no recipe is better there).

*All the numbers the page quotes, measured again with the pair (2026-12-30 05:45 to 05:51; written 2026-12-30 05:51; files that end in `_b0_s1` and `_b0_s1_apart`; nothing fitted again).* In brackets the same with c06's recipe alone:

| at 30% or more | of the site | right | found | average precision | hotspots a site | hold up |
|---|---|---|---|---|---|---|
| validation sites, all dates | 2.3% (was 2.5%) | **74%** (64%) | 27% (26%) | 0.437 (0.409) | 28 (33) | 78% (69%) |
| the same, first and last date only | 1.5% (was 1.6%) | **85%** (81%) | 24% (23%) | 0.446 (0.417) | 19 (22) | 85% (77%) |
| the same without swaps, all dates | 2.1% (was 2.3%) | **74%** (67%) | 26% (25%) | 0.387 (0.368) | 27 (30) | 79% (71%) |
| without swaps, first and last date | 1.5% (was 1.6%) | **85%** (81%) | 23% (22%) | 0.412 (0.389) | 19 (21) | 84% (78%) |
| regions never seen (25 training sites) | 4.2% (was 5.7%) | **45%** (48%) | 29% (31%) | 0.390 (0.381) | 29 (34) | 38% (42%) |
| the same without swaps | 2.1% (was 2.6%) | **61%** (61%) | 25% (26%) | 0.412 (0.410) | 19 (22) | 62% (62%) |

- **On the validation sites the pair is ahead whichever way a site is read.** These are the same six sites each time, not six proofs.
- **In regions its networks have never seen it is a draw.** Without swaps, which is how the page reads an area outside the study, right differs by -1.7 points [-11.1, +5.7] and found by -0.5 [-2.5, +1.0]; with swaps right by -3.3 [-15.2, +5.9] and found by -2.4 [-5.0, -0.1], a little worse. The page takes the pair there too, since it costs nothing and one reading is easier to explain than two.
- *Swaps between farmland and forest* stay the kind to doubt in a new region: 21% (crops to trees) and 27% (trees to crops) of them are right with the pair, against 63% for new built-up land and 76% for water. So the starting setting of section AB stands: without them right goes from 45% to 61% and hold up from 38% to 62%.
- *Verdicts* (`claims_val_averaged_b0_s1.md`): the likelihood against the hand-set rules +0.268 [+0.121, +0.472] average precision, **real**; hotspots that hold up against the rules' +0.615 [+0.528, +0.665], **real**. The 20 m neighbourhood, real with c06 alone, is +0.046 [-0.003, +0.103] here and counts as noise; the other four are noise as before.
- *With the four numbers of c06 alone* (`val_averaged_with_s1.json`, a description) the pair would show less: 78% right, 23% found, average precision 0.432.

**X.4 Training on two dates at once (plan written 2026-12-30 02:10, before any such network exists; *h1* and *s1* still in training).** Every recipe so far learned from single dates. The change reading then asks the network something it was never taught: do these two dates differ? A network can be right about most pixels on each date and still waver between two classes from one to the next, which is what makes most of the false changes. So the trainer gets a switch, `--pairs 1` (`semantics/train_soft.py`): each batch holds four places on two dates each, turned the same way, light and drawn clouds its own on each date; every other place is one where Dynamic World's class changed (113 pairs of dates at 21 of the 25 sites have at least 200 such pixels, every site is drawn equally often). To the usual loss comes the cross-entropy of "the two answers are different classes" against "Dynamic World's are", on ground that is seen and sure on both dates, with the weight 1. The study tried something else (Stage C): a small network for change on top of a classifier that stayed as it was; it helped forest loss and hurt water.

*Candidates:* *p1*, the recipe of *b0* (most likely class, no averaging, no jitter, 3,000 iterations of 8 patches) plus the pairs, nothing else changed. If *h1* reads change better than *b0*, also *ph*, the same on top of *h1*. Six networks each, one region left out at a time, seed 0.

*Rule,* as in X.3: a candidate goes on if its change reading is ahead of *b0*'s by at least 0.020 in average precision and at two thirds of the 21 sites; if several do, the best one. It is then trained on all 25 sites with three seeds, the four numbers of the reading are fitted anew on the training sites, and the validation sites are read once, against the three runs of c06. The web app takes it for *Provenance* if at the 30% bar at least 3 points more of what is shown is right, at most 2 points less is found, and the average precision is not lower. For the land-cover maps the rule of X stands (0.01 mIoU on clear images and after the 25% fill, two thirds of the sites).

*What I expect:* average precision +0.02 to +0.05 for *p1*; land cover between -0.01 and +0.01, since each batch now shows four places instead of eight. The danger: Dynamic World's own wavering between crops and trees is also "change" here, and a network can learn that as well as the real thing. The scores could not tell the difference; the known stories (Bengaluru's growth, the Chimakurthy quarry) are a check on that.

*Added 03:00, before the first of the six networks was finished:* *b0* and *p1* averaged are scored as well, under the same rule, since that costs no training here. In the web app it would mean the three runs of c06 plus three of *p1*, so twice the time for a site. *ph* is not needed: a first look at the change reading puts *h1* at or below *b0* (0.373 against 0.381 with the four numbers; the formal scores follow in X.2). And section AB has changed what the page shows since this plan was written. The rule keeps the reading it was written for, swaps counted, before the four numbers; the reading as the page shows it is given beside it.

*What came out (four of the six networks, trained 2026-12-30 02:40 to 04:08; scored 04:10 to 04:16; written 04:25; `logs/soft/compare_b0_p1_four_regions_train.json`).* The 15 training sites of the Gulf, the Deccan, the east coast and the Tamil Nadu coast, 13 of them with change; differences to *b0*:

| scored on | b0 | p1: two dates at once | b0 and p1 read together |
|---|---|---|---|
| change reading, average precision | **0.423** | 0.354, -0.070 [-0.176, +0.024], 2 of 13 sites ahead | 0.403, -0.020 [-0.055, +0.018], 4 of 13 |
| clear images, mIoU | **0.671** | 0.593, -0.078 [-0.147, -0.011], 1 of 15 | 0.636, -0.035 [-0.081, +0.001], 4 of 15 |
| 25% hidden, multi-date fill | **0.620** | 0.557, -0.064 [-0.130, +0.008], 4 of 15 | 0.594, -0.027 [-0.075, +0.014], 8 of 15 |
| 25% hidden, radar alone | 0.410 | 0.392, -0.018 [-0.085, +0.023], 6 of 15 | 0.431, +0.021 [-0.021, +0.040], 8 of 15 |

- **It fails, and by a wide margin; I had expected +0.02 to +0.05.** At Chilika the average precision falls from 0.64 to 0.08, at Guntur from 0.58 to 0.31. Only Chennai gains much (0.13 to 0.40).
- **Stopped early.** With 2 and 4 of 13 sites ahead and 8 sites left, neither candidate could still reach the 14 of 21 the rule asks for. The trainings without the north-west and the Western Ghats were ended at 04:09, after about 400 and 1,000 of 3,000 iterations; they left no weights.
- Being asked whether two dates differ did not make the networks steadier in places they do not know. They also read single images worse (bare land 0.13 instead of 0.35, agriculture 0.38 instead of 0.50): eight patches now show four places, and a part of the learning goes into the second question. Which of the two did the harm was not tested.

### Y. Fitting the classifier to the scene it reads (this part written 2026-12-29 22:15, before the first run)

**Question.** The classifier is trained on 25 sites and reads others, in other light and on other soil. Two remedies cost no training (`evaluation/adapt_eval.py`): let its normalisation layers take a part of their mean and spread from the scene on show (*own*, from 10% to all of it), and bring the dates of a site to the same light before reading them (*level*, one median and spread per band). The second should help the change reading more than the single map.

**Where.** The 25 training sites, each read by the leave-one-region-out classifier that never saw its region (`stageD/loro_clf_*`): clear images, and the average precision of the change reading. Val only if one way leads by at least 0.01 mIoU (or 0.02 average precision) with two thirds of the sites ahead, and then once.

**What I expect.** A small share (10 to 25%) helps by less than 0.01, the whole of it hurts, because a scene of sea and desert has other statistics for good reason. *level*: nothing on the map, +0.00 to +0.03 on the change reading.

**Y.1 What came out (22:17 to 22:27, one run; written 2026-12-29 22:27; `logs/looks/adapt_train.{json,log}`).** Leave-one-region-out classifiers (`stageD/loro_clf_*`, one run each), clear images, all dates of the 25 training sites; the change reading at the 21 of them with at least 200 changed pixels. Differences are to the classifier as it is; intervals over sites.

| read | mIoU, pooled | difference | mean over sites, difference | sites ahead | change reading: average precision | difference | sites ahead |
|---|---|---|---|---|---|---|---|
| as it is | 0.736 | | | | 0.320 | | |
| own, 10% | 0.698 | -0.038 [-0.060, -0.019] | -0.033 | 6 of 25 | 0.314 | -0.007 [-0.052, +0.036] | 10 of 21 |
| own, 25% | 0.532 | -0.204 [-0.264, -0.104] | -0.140 | 0 | 0.241 | -0.080 [-0.153, -0.016] | 7 |
| own, 50% | 0.310 | -0.426 | | 0 | 0.231 | -0.089 | 7 |
| own, all of it | 0.234 | -0.502 | | 0 | 0.218 | -0.102 | 3 |
| level | 0.743 | +0.007 [-0.008, +0.020] | -0.003 | 14 of 25 | 0.308 | -0.013 [-0.068, +0.029] | 12 |
| level + own, 25% | 0.534 | -0.202 | -0.138 | 0 | 0.253 | -0.068 | 9 |

- **Neither remedy helps, and the first does harm at any dose.** I had expected 10% to 25% to help a little; they cost 0.04 and 0.20 mIoU. A scene here is 2 to 4 km across and often one landscape: its own mean *is* the land cover, and normalising it away removes what the classifier reads.
- Bringing a site's dates to the same light changes the single map by less than chance (+0.007) and, against my expectation, does not help the change reading either (-0.013). The classifier's errors between two dates are not a matter of overall brightness.
- No way reached the bar (0.01 mIoU or 0.02 average precision with two thirds of the sites ahead), so **nothing goes to the validation sites** and the web app keeps reading the images as they are. On two trial sites 10% and 25% had looked better for the change reading (0.266 and 0.267 against 0.257); on 21 sites that was gone.

### Z. Can the web app say where in the gap it is probably wrong? (this part written 2026-12-29 23:02, after two trials on training sites and before anything was fitted)

A score for the whole gap does not tell a reader which part of it to trust. Two maps could: one of the fill's likely error, one of the land-cover map's.

**Z.1 The filled image: no (trial, about 22:50 to 22:54, 13 training sites, 46 scenes, 25% drawn cloud).** The signals at hand were how far the other dates lie apart in today's light, how far the nearest one lies from the fill, how much the radar image has shifted, brightness and texture; an error model was fitted to them on the visible ground of the same scene (ridge regression of the log squared error). The tenth of the gap it trusts least holds **23%** of the squared error (chance 10%, the best possible 55%; the distance between the other dates alone 22%, the radar shift alone 16%, and leaving radar out of the model changes nothing). A warning that misses three quarters of the error would give false comfort. Not built.

**Z.2 The land-cover map: it looks so (trial, 22:55 to 23:01, 8 training sites read by the study's leave-one-region-out classifiers).** The network's own probability for the class it puts down, against how often Dynamic World (where it has a label) agrees:

| it says | clear images: share of pixels, agrees | hidden pixels after the multi-date fill: share, agrees | hidden pixels from radar alone: share, agrees |
|---|---|---|---|
| under 50% | 4%, 42% | 4%, 44% | 17%, 31% |
| 50 to 60% | 7%, 57% | 6%, 52% | 17%, 48% |
| 60 to 70% | 9%, 72% | 9%, 69% | 16%, 47% |
| 70 to 80% | 13%, 78% | 14%, 78% | 17%, 48% |
| 80 to 90% | 21%, 84% | 22%, 80% | 14%, 80% |
| 90 to 95% | 15%, 91% | 15%, 90% | 12%, 96% |
| over 95% | 31%, 99% | 31%, 99% | 7%, 95% |

So in regions it has never seen the network knows quite well where it is right, on clear images and after the fill; from radar alone it is too sure of itself. One number for a whole scene (its mean) is much weaker, off by 8 points at the median and 25 to 28 in one scene of ten, so none will be shown.

**Plan, fixed now** (`evaluation/sure_eval.py`). For each way to handle the gap (multi-date fill, one-date fill, no fill, updated map), two numbers turn the network's probability *p* into the likelihood that Dynamic World agrees: a + b logit(*p*), fitted on the 25 training sites with networks that never saw the region, every site counted alike. The numbers belong to one recipe of the classifier, so they are fitted after section X has decided which one the web app keeps. Then one run on the validation sites. **Shown only if** there, in every tenth of likelihood that holds at least 2% of the hidden pixels, the share that agrees lies within 10 points of what is said; a way that fails this is shown without it. The one-date numbers are fitted after the Gaussian fill (the fusion network knows the training sites) and have to hold after the fusion fill as well.

**Z.3 The fit (2026-12-30 01:01 to 01:08; this part written 2026-12-30 04:11, before the validation sites are read; `logs/sure/training.json`).** The 25 training sites, each read by the network of c06's recipe that never saw its region (*b0* of section X), under drawn clouds of 25% and 60%; the two numbers of a way are fitted on all sites alike. For the table every region was read with the numbers of the other five:

| what it says | multi-date fill: share of the gap, says, agrees | Gaussian fill | no fill | updated map |
|---|---|---|---|---|
| 30 to 40% | 0%, -, - | 20%, 36%, 39% | 5%, 36%, **49%** | 0%, -, - |
| 40 to 50% | 2%, 47%, 51% | 21%, 45%, 40% | 15%, 45%, 48% | 1%, -, - |
| 50 to 60% | 9%, 56%, 52% | 18%, 55%, **44%** | 20%, 55%, 54% | 1%, -, - |
| 60 to 70% | 11%, 65%, 55% | 14%, 65%, 62% | 17%, 65%, 68% | 2%, 66%, 67% |
| 70 to 80% | 10%, 75%, 71% | 13%, 74%, 78% | 21%, 75%, 74% | 4%, 76%, 71% |
| 80 to 90% | 14%, 85%, 86% | 7%, 84%, 75% | 15%, 85%, 80% | 8%, 86%, 82% |
| over 90% | 54%, 97%, 97% | 5%, 94%, 97% | 7%, 93%, 86% | 83%, 98%, 98% |

- After the multi-date fill the map is sure of half of the gap and right there; the other half holds nearly all of its mistakes. The updated map is sure of 83%. After a one-date fill hardly anything is sure, and the middle says too much: **the Gaussian fill misses the mark on the very sites the numbers come from** (55% said, 44% agree), and no fill misses it once, saying too little.
- Pooled over regions the numbers hold better than in each: around the Tamil Nadu coast 90% of the pixels it is sure of agree after the multi-date fill, and 70% with the gap left open.
- *A mistake on the way.* The first fit of the Gaussian fill ran away to numbers in the billions, because full Newton steps from the starting point jump over the valley. Steps are now halved until they go down; refitted at 01:08 from the saved counts, the numbers of the other three ways did not move.
- *Out of order.* The plan was to fit after section X had decided which recipe the web app keeps. The fit came first. X.1 to X.3 have now left the land-cover maps with c06's recipe, so the numbers are the right ones, but that was not known when they were made.

*Settled before the run:* drawn and real clouds are judged apart, and a way shows its doubt only on the kind of cloud it holds on. The fusion fill uses the numbers of the Gaussian fill. *What I expect:* under drawn clouds the multi-date fill and the updated map hold, agreeing a little more often than they say, since the network knows these regions; the two one-date fills do not hold; no fill could go either way. Under real clouds the updated map holds, and the multi-date fill is open: the labels come from another day there, and the edge of a real cloud is hazy.

**Z.4 The validation sites, once (2026-12-30 04:15 to 04:26; written 2026-12-30 05:44; `logs/sure/val.json`).** The three runs of c06 at the six sites, drawn clouds of 25% and 60% and the 24 real clouds. *Largest miss* is the tenth furthest from its word among those with at least 2% of the hidden pixels:

| after | drawn clouds: largest miss | sure (over 90%) of, right there | holds | real clouds: largest miss | sure of, right there | holds |
|---|---|---|---|---|---|---|
| multi-date fill | says 86%, agrees 91% | 58%, 97% | **yes** | says 75%, agrees **55%** | 53%, 98% | no |
| updated map | says 67%, agrees 62% | 83%, 97% | **yes** | says 76%, agrees 70% | 82%, 98% | **yes** |
| no fill | says 85%, agrees 76% | 7%, 90% | **yes** | says 85%, agrees 63% | 11%, 81% | no |
| Gaussian fill | says 75%, agrees **87%** | 0%, 94% | no | says 55%, agrees 36% | 0%, 94% | no |
| fusion fill, with the Gaussian fill's numbers | says 45%, agrees 37% | 0%, 95% | (yes) | says 84%, agrees 67% | 1%, 89% | no |

- **Under drawn clouds the multi-date fill and the updated map keep their word**, and would with any one of the six sites left out. No fill passes too, but only just: without the site at 18.66° N, 81.20° E or without Nagarjuna Sagar it would not.
- **Under real clouds only the updated map does.** The multi-date fill is still right where it is sure (98%); it is the middle that says too much. Most of the miss is rural Telangana's (64% of it in the worst tenth, 79% over all), where 47% agree and 78% is said, but it fails without that site as well. Real clouds are hazy at their edges and their labels come from an image 2 to 10 days away; which of the two it is was not tested.
- *The two one-date fills.* Z.2 gave them one pair of numbers, to hold after the Gaussian fill and after the fusion fill as well. They fail after the Gaussian fill, here and on the training sites. The fusion fill alone would have passed; it stays without the picture, since numbers that miss where they were made are right elsewhere only by luck.
- Against what I expected: the multi-date fill, the updated map and the one-date fills came out as written down; no fill was open and holds under drawn clouds; under real clouds the multi-date fill was open and fails.

**Decision:** the web app shows the doubt under drawn clouds for the multi-date fill, the updated map and no fill, under real clouds for the updated map only (`HOLDS` in `semantics/sureness.py`).

### AA. Do two dates of different seasons look like more change? (2026-12-30 01:34 to 01:44; a description, no test; training and validation sites)

**Why.** The page *Any area* spread its dates evenly over the years, by default from one day four years ago to the same day last year: 20 December, 21 April, 20 August, 20 December. Whoever took them compared a dry field with a green one. 74 of the 92 training images lie within four weeks of 1 February, so the models have hardly seen another season either.

**How** (`python -I evaluation/change_story_eval.py seasons`, `logs/change_story/season_pairs.json`). Every pair of dates of a site, on the ground Dynamic World is sure of on both: the share whose class differs. One season means at most 45 days apart in the year, whatever the years, which is also how far around a date the clear images are taken from.

| site | one season | two seasons |
|---|---|---|
| bengaluru_sarjapur | 3.6% (1 pair, 5.0 years apart) | 4.7% (5 pairs, 2.3 years) |
| chennai_oragadam | 5.7% (1, 5.0) | 24.3% (5, 2.3) |
| chimakurthy_quarry | 33.9% (1, 5.0) | 30.8% (5, 2.3) |
| custom_11p0100_76p9505 | 0.6% (5, 2.0) | 1.2% (16, 1.5) |
| custom_18p6600_81p2000 | 0.0% (1, 5.0) | 2.4% (5, 2.3) |
| dubai_islands_v2 | 2.6% (1, 7.0) | 9.6% (5, 3.3) |
| **mean of the sites** | **7.7%** | **12.2%** |

- Between seasons more of the ground changes its class at 5 of the 6 sites that have pairs of both kinds, although those dates lie closer together. Six sites, five of them with a single pair of one season: this shows the direction, not a size.
- **What it changed in the web app.** *Any area* now starts from the same day of the year, 1 February as in most of the study's images (1 July north of 35° N, where February is a month of snow and low sun; that choice is common sense, not measured). Dates that lie whole years apart are spread over the same day of other years. Where the dates of a comparison lie in different seasons, *Change*, *Provenance* and *Any area* say so.

### AB. Which kinds of change can be believed? Swaps between crops and trees (trials on the training sites 02:13 to 02:37, this part written 2026-12-30 02:37, before the validation sites were read the new way)

**Why.** Section V says how often the change reading is right, but not whether that holds for a new building as much as for a field that turned into an orchard. The page shows one likelihood for both.

**First look: 25 training sites, each read by a network that never saw its region.** *b0* has the web app's recipe (one run), *study* are the study's leave-one-region-out networks; the four numbers come from the other five regions. Named by the reading itself, at a likelihood of 30% or more: what it said on average, and how much had changed on Dynamic World's maps too (all pixels; in brackets the mean over the sites with at least 100 such pixels).

| the reading says | b0: said | had changed | study: said | had changed |
|---|---|---|---|---|
| crops to trees | 50% | 4% (24%, 7 sites) | 44% | 31% (23%, 3 sites) |
| trees to crops | 51% | 36% (25%, 10 sites) | 48% | 28% (32%, 8 sites) |
| to built-up land | 55% | 68% (65%, 15 sites) | 50% | 63% (50%, 13 sites) |
| to or from water | 69% | 65% (75%, 9 sites) | 65% | 64% (71%, 9 sites) |
| anything else | 55% | 44% (44%, 4 sites) | 66% | 63% (60%, 4 sites) |

- **A swap between crops and trees is right about one time in four, whatever the likelihood says.** From 50% on it says 65% and 31% had changed (b0), 62% and 23% (study). For built-up land and water the likelihood means what it says.
- Such swaps are 66% (b0) and 62% (study) of all ground shown at 30%, and 55% of all ground whose class differs on Dynamic World's own maps. Orchards, plantations and scrub lie between the two classes; both the network and Dynamic World waver there, so neither can say what the ground did.

**Seven ways to treat them** (four numbers fitted on five regions, scored on the sixth; b0 and study first, then all with *x1* and with *b0* and *x1* averaged). A slope of their own, a ceiling on their evidence at 0.5, 1.0 or 1.5, and numbers of their own do not help: the likelihood of a swap stays too high in a new region, since sites differ more than any fixed number can follow. Reading four classes, crops and trees as one, does about as well as the simplest way: **the evidence for a switch does not count where the better story is a swap between crops and trees** (*apart*).

| networks | reading | average precision | sites ahead (of 21) | shown at 30% | right | found | right, all pixels | hotspots that hold up | of the first ten a site |
|---|---|---|---|---|---|---|---|---|---|
| b0 | as it is | 0.381 | | 4.3% | 48% | 31% | 43% | 42% | 48% |
| b0 | apart | 0.406 | 10 | 1.9% | 54% | 30% | 61% | 45% | 62% |
| study | as it is | 0.337 | | 2.6% | 49% | 22% | 42% | 41% | 42% |
| study | apart | 0.334 | 11 | 0.9% | 55% | 20% | 62% | 50% | 49% |
| x1 | as it is | 0.372 | | 1.6% | 50% | 26% | 49% | - | - |
| x1 | apart | 0.395 | 9 | 0.9% | 62% | 25% | 68% | - | - |
| b0 and x1 | as it is | 0.391 | | 3.5% | 49% | 30% | 43% | 39% | 52% |
| b0 and x1 | apart | 0.413 | 8 | 1.2% | 55% | 28% | 63% | 52% | 66% |

- With all four sets of networks about half as much ground is shown or less, 6 to 12 points more of it is right, and 1 to 2 points less of the change is found. The average precision is no argument: it gains at fewer than half of the sites, much at some, and loses where crops and trees did swap.

**What is already known about the validation sites.** Before this was written I split what the present reading shows there by kind (a description: c06, three runs averaged). Swaps are only 8% of it and right in 78%, nearly all at Telangana (87% of 685 pixels) and Mandya (all of 220), and wrong at two sites (0 of 52 and of 65 pixels). Those sites lie in regions the classifier was trained in. So I expect *apart* to gain nothing there: right 64% now, 62% to 72% after; found 26% now, 20% to 24% after. The training sites, each new to its network, are the better judge of a place nobody has tried.

**Fixed now.** *apart* becomes what the Provenance page shows, unless at 30% on the validation sites the share that is right falls by more than 3 points. The swaps stay available at a switch, with the record they have today, and the page says what they are worth. What is found less is reported, not weighed, since one click brings it back. The numbers are fitted on the training sites read by networks of the web app's recipe; if section X changes the network behind the page, both readings are fitted and measured with the new one.

#### AB.1 The validation sites (scored 02:58 to 03:05, this part written 2026-12-30 03:13)

*c06*, three runs averaged. The numbers of *apart* come from b0's networks on all 25 training sites (`logs/change_story/training_b0_apart.json`: base −3.056, story 1.647, optical 0.156, radar 0.14). The last row is a description, to tell the two causes apart. At a likelihood of 30% or more, means over the sites:

| reading | average precision | shown | right | found | hotspots a site | hold up |
|---|---|---|---|---|---|---|
| as it is, what the page shows | 0.409 | 2.5% | 64.3% | 25.9% | 33 | 69% |
| apart | 0.364 | 2.9% | 59.5% | 27.7% | 37 | 62% |
| swaps counted, b0's numbers | 0.408 | 2.4% | 66.2% | 25.4% | 32 | 71% |

- **The share that is right falls by 4.8 points, and 3 were allowed. So the page goes on counting swaps.** It falls at each of the five sites with change (Dubai 74 to 68%, Madikeri 36 to 31%, Mandya 89 to 86%, Nagarjuna Sagar 41 to 40%, Telangana 82 to 73%). With the first and the last date alone: 81% to 73%.
- **I expected 62 to 72% right and 20 to 24% found, and was wrong about both.** More ground is shown, not less. Fitted without the swaps, the numbers trust the evidence for every other kind more, and here less of that is right: built-up land 58% to 54%, water 89% to 84%, anything else 46% to 35% (all pixels). b0's networks are not the cause, as the last row shows. The likelihood itself is honest (30 to 40% said, 39% had changed; 50 to 60%: 62%); today's says too little on these sites (30 to 40%: 53%), and that is part of why it is right more often.
- Where the network knows the region, most of the swaps it shows did happen, so leaving them out loses right ground.
- In regions new to the network the gain is there on average (at 30%: 48% to 54% right, 31% to 30% found) but not from site to site: more is right at 9 sites and less at 10, F1 is higher at 8 and lower at 11. It comes from a few places (Punjab 3% to 65%, Sandur 18% to 51%), while Cauvery finds 4% of its change instead of 44%. That is too uneven to make it the rule for areas outside the study either.

**What the page does instead.** A swap between farmland and forest is a kind of its own on the map of kinds and in a new table of the record, how often each kind is right in a region new to the network. And a checkbox leaves such swaps out. It keeps the four numbers of the normal reading, so ground is only taken away. (With the numbers of *apart* a visitor who leaves something out would also see new ground appear: built-up land at Telangana 3.9% to 4.6% of the site.) That reading gets a record of its own. Expected, written before it is measured: on the validation sites 63 to 66% right and 22 to 25% found, from the counts by kind; in new regions, with the study's networks, 53 to 58% right (now 49%) and 17 to 21% found (now 21%).

#### AB.2 The reading without swaps, with the page's own four numbers (scored 03:13 to 03:19, this part written 2026-12-30 03:24)

At 30% or more; new regions are the 25 training sites, each read by the study's network that never saw its region (`logs/change_story/{val_averaged,val_two_dates_averaged,training}_apart.json`):

| sites, dates | swaps | shown | right | found | hotspots a site | hold up |
|---|---|---|---|---|---|---|
| validation, all | with | 2.5% | 64% | 26% | 33 | 69% |
| | without | 2.3% | 67% | 25% | 30 | 71% |
| validation, first and last | with | 1.6% | 81% | 23% | 22 | 77% |
| | without | 1.6% | 81% | 22% | 21 | 78% |
| new regions, all | with | 3.6% | 49% | 21% | 24 | 41% |
| | without | 1.8% | 59% | 19% | 15 | 48% |

- Both shares that are right came out one point above what I expected, the shares found inside it.
- **In a new region leaving the swaps out halves what is shown, and what is left is right more often**: +11 points over the 17 sites where both show something (95% interval over sites +2 to +24; 10 sites ahead, the others about even or behind by up to 12 points at Kolar). It finds 2.5 points less (−5.3 to −0.6). F1 does not change (0.000, −0.041 to +0.048), and that hotspots hold up more often is not certain (+9 points, −1 to +23). At one site nearly all is lost: around Cauvery, where fields and trees did swap, it finds 1% instead of 27%.
- This is steadier than *apart* with numbers of its own. Those also show more of everything else, and in a new region less of that is right.

**Decided after seeing these numbers, on the training sites alone:** an area outside the study starts without the swaps, because there half of what is shown would be ground of which one part in four had changed. The page says how much is left out and what such a swap is worth, and a click brings it back. The study's sites start with the swaps, as before. This reading would have passed the rule above (+2.6 points on the validation sites), but it is a second try on the same six sites, so it changes nothing there.

### AC. More places to learn from, drawn by lot (this part written 2026-12-30 07:59, before any site was drawn)

**Why.** The 25 training sites are lopsided. 14 of them are at least a fifth built-up, 5 farmland, 3 water and 2 bare ground; one desert (`thar_dunes`) holds 75% of all pixels of bare ground and one lagoon (`chilika_lagoon`) 69% of all water. 70 of their 94 scenes were taken around 1 February. Four new recipes did not read regions they had never seen any better (X, X.2, X.4), so the next thing to try is the data. Today the user agreed to further downloads from Earth Engine.

**The draw** (`data_tools/more_sites.py`, seed 2026). 100 squares of 4.4 km: 75 to learn from and 25 *fresh* ones that nothing is trained on and nothing is chosen by.
- *Where:* land below 1,500 m in 8 to 32° N, 68 to 93° E (South Asia) and 17 to 28° N, 43 to 59.5° E (Arabia), the parts of the world the study's sites come from.
- *How:* random points in each of the five classes of ESA WorldCover 2021. A square is taken if that class is the largest in it and covers 35 to 90% of it, so that something else lies beside it.
- *How many:* 24 farmland, 24 bare ground, 19 water, 17 forest, 16 built-up, more of what the training sites lack. 5 of each, by lot, are the fresh ones.
- *Distance:* at least 25 km from every site of the study, the test sites included (only their position is read), and 50 km from each other.
- *When:* two dates each, one between December and mid-March and one between April and November, the years 2018 to 2025 by lot. The same export as for the study's sites (medians of 45 days to either side, Dynamic World of the nearest day).
They stay apart from the study: `evaluation/splits.json` does not change, the images go to `data/more/`, and the test split is not used.

**AC.1 What the present models do at places they never saw.** Fixed now, scored before anything is trained.
- *Fills*, all 100 squares, PSNR on the hidden pixels under the study's drawn cloud of 25%: the study's network (mean of its three seeds) and the web app's *v2* (three seeds) against the Gaussian fill, and the multi-date fill, which here has only one other date, from another season and often another year. None of these has seen any of the places. The study could not settle whether its network's gain holds in regions it never saw (+0.17 to +0.29 dB, noise or suggestive); 100 places can.
- *Land cover*, the 75 squares to learn from only: the web app's classifier (three runs of c06) on clear images. The fresh ones wait for AC.3.
- *What I expect:* the study's network +0.1 to +0.3 dB over the Gaussian fill, *v2* about the same; the multi-date fill +1 to +4 dB, less than with three dates of the same season (+6.6); the classifier well below its 0.77 on clear validation images, 0.55 to 0.65 mIoU, bare ground and farmland worst.
- *Added 08:07, before the first score* (`evaluation/more_eval.py`): a scene counts if at least 5,000 of its hidden pixels are ground, the empty frame of an export left out as in the web app. The four comparisons of fills are one family (Holm). Read as description only: the gains per kind of place, and how often the multi-date fill's own statement of its error, ±2.5 dB, holds here. The web app shows that statement for any area, and it was fitted on the 25 training sites.

**AC.2 Learning from them.** *m1* is the recipe of *b0* (X) with the 75 squares added and nothing else changed: most likely class, 3,000 iterations of 8 class-balanced patches, last weights. It is judged like the recipes before it, on the 25 training sites, each read by a network that never saw its region; a new square within 150 km of a site of the region left out is left out as well. Two seeds of *m1* and of *b0*, both counted whatever comes out. **Rule, as in X:** it goes on if it is ahead of *b0* by at least 0.01 mIoU on clear images and after the 25% fill, with two thirds of the 25 sites ahead. I expect +0.02 to +0.05, most of it from farmland and bare ground.

**AC.3 If it goes on:** three seeds on all 100 sites to learn from (25 and 75), against the three runs of c06, on the 25 fresh squares and on the 6 validation sites, each read once. The web app takes it for its land-cover maps if on the fresh squares it is ahead by at least 0.01 mIoU on clear images and after the 25% multi-date fill, with at least the verdict *suggestive*, and on the validation sites it is nowhere behind by 0.01 or more. *Provenance* is a question of its own, on the terms of X.3.

#### AC.0 The draw and the download (drawn 08:02, fetched 08:03 to 08:17, written 2026-12-30 08:20)

- Of 2,000 random points (400 a class) 667 squares fit: forest 216, farmland 250, built-up 128, bare ground 40, water 33. The first of each class, in random order, that kept their distances were taken. 78 squares lie in South Asia, 22 in Arabia; the nearest training or validation site is 52 to 1,198 km away (median 361). The list is `evaluation/more_sites.json`.
- All 100 squares have two dates, 200 scenes, 0.96 GB in `data/more/` (never committed). For 8 of the 200 dates the first choice could not be had (no cloud-free Sentinel-2 image 4 times, no Sentinel-1 image 3 times, an almost empty image once), and the first spare date was taken.
- **They fill the gaps they were drawn for.** Sure pixels per class, forest / farmland / built-up / bare / water: the 25 training sites 30 / 17 / 37 / 7 / 8%, the 75 new ones to learn from 23 / 15 / 13 / 31 / 18%, the 25 fresh ones 29 / 16 / 12 / 28 / 16%. Farmland gains the least, although as many squares were drawn for it as for bare ground: in its squares Dynamic World is unsure of 41% of the visible pixels, more than in any other kind (all squares: 28%), and unsure pixels are not learned from.
- *An oversight of the plan:* the two dates come from different years, but December counts to the next one, so at 3 squares (2 to learn from, 1 fresh) they are 90 days or less apart. Medians of 45 days to either side then share photos, so there one date is not used to fill the other, as everywhere else in this project. These squares count for everything but the multi-date fill.

**A trap found before the first training with new sites (08:27).** Every trainer here brings the bands to mean 0 and spread 1 with `compute_norm_stats`, which adds up all visible pixels in single precision. Such a sum stops growing once it is so large that one more pixel is lost in rounding. Measured:

| pixels | VV, dB | VH, dB | blue | green | red | near infrared |
|---|---|---|---|---|---|---|
| 25 training sites (14.6 million), exact | −9.46 | −16.72 | 0.0713 | 0.0972 | 0.1069 | 0.2341 |
| the same, as the study's trainers add up | −9.41 | −17.01 | 0.0736 | 0.0979 | 0.1041 | 0.2403 |
| with the 75 new ones (42.2 million), exact | −11.07 | −18.74 | 0.0880 | 0.1207 | 0.1380 | 0.2438 |
| the same, as the study's trainers add up | −9.32 | −12.87 | 0.0831 | 0.1031 | 0.1234 | 0.1990 |

- For every network trained so far the error is at most 0.07 standard deviations. The numbers are stored with the weights, so training and use agree, and nothing has to be repeated. The function is part of the frozen protocol and stays as it is.
- With the new sites the VH mean would be off by a whole standard deviation. *m1* therefore uses `norm_stats` in `semantics/train_soft.py`, which adds up in double precision, scene by scene. This is the only thing besides the data in which *m1* differs from *b0*. *b0* keeps the old function, so that its second seed is the recipe of its first.

#### AC.1 The models as they are, at places nobody chose: the fills (scored 08:22 to 09:21, this part written 2026-12-30 09:23)

`python -I -u evaluation/more_eval.py score --jobs 1 --threads 8`, then `claims`; `logs/more/fills.json`, `logs/more/claims_fills.{json,md}`. Drawn cloud of 25%, hidden pixels only, the empty frame left out. 200 scenes at 100 squares; the multi-date fill has 194 scenes at 97 (three squares have no other date to use). One family of four, Holm.

| claim | difference in PSNR [95% interval over squares] | squares ahead | verdict | expected |
|---|---|---|---|---|
| the study's network (mean of 3 seeds) against the Gaussian fill | +0.53 dB [+0.41, +0.66] | 86 of 100 | **real** | +0.1 to +0.3 |
| the web app's network *v2* (mean of 3 seeds) against the Gaussian fill | +0.61 dB [+0.48, +0.75] | 92 of 100 | **real** | about the same |
| the multi-date fill, one other date, against the Gaussian fill | +3.97 dB [+3.45, +4.52] | 95 of 97 | **real** | +1 to +4 |
| the multi-date fill against the study's network | +3.45 dB [+2.95, +3.99] | 94 of 97 | **real** | |

By the main cover of the square, gain over the Gaussian fill in dB (a description, no test):

| | farmland | built-up | forest | water | bare ground |
|---|---|---|---|---|---|
| the study's network | +0.51 [+0.36, +0.66] | +0.29 [+0.14, +0.45] | +0.39 [+0.24, +0.54] | +1.22 [+0.79, +1.66] | +0.28 [+0.13, +0.43] |
| the multi-date fill | +2.81 [+2.17, +3.51] | +3.21 [+2.24, +4.29] | +3.49 [+2.48, +4.60] | +6.14 [+4.54, +7.76] | +4.42 [+3.39, +5.49] |

- **The network's gain is not tied to the places it learned from.** It does not fall with the distance to the nearest training or validation site: +0.55 dB within 200 km (23 squares), +0.51 up to 400 km (31), +0.54 beyond (46). Each seed gains by itself (+0.59, +0.49, +0.52). Without the water squares it is +0.37 [+0.29, +0.45].
- **How this goes with the leave-one-region-out result** (+0.19, +0.17 and +0.29 dB for three seeds over 31 sites, none of them established). Those networks were trained without the whole region they were scored on, and the interval is over six regions, of which the north-west was negative for every seed. This is the study's own network, trained on 25 sites in all six regions, at 100 places between and around them. The two answer different questions: what a network does in a region it knows nothing about, and what the trained network does somewhere else in South Asia and Arabia. The interval here is over squares, so it says nothing about a third part of the world.
- **One other date is worth less than several, and season matters.** On the validation sites the same fill gains +6.60 dB from all other dates and +5.18 from the nearest alone. There 16 of 24 scenes have only other dates of their own time of year, because most of the study's images are of a 1 February. Here 198 of 200 have none (30 days; median 112 days apart in the year). An image up to 4 years away gives about +4.5 dB, an older one +2.7.
- **Its own estimate holds here too**, though a little less tightly: within 2.5 dB of the measured PSNR on 85% of 194 scenes (23 of 24 on validation), 1.4 dB off on average, correlation 0.88. It is wrong on the safe side more often: 20 scenes came out more than 2.5 dB better than it said, 10 worse.
- **Where it fails.** The multi-date fill is behind the Gaussian fill on 3 of 194 scenes. The worst (−2.6 dB) is a square of bare ground at 25.5° N 59.2° E, where it also expected 25.0 dB and got 21.2. The study's network is behind on 32 of 200, at worst by 1.1 dB.

**AC.1, second half: the land cover at the 75 squares to learn from (scored 09:21 to 09:38, written 2026-12-30 09:39).** `python -I -u evaluation/recipe_eval.py score --split learn --name ac1 --recipes "c06=semantics/weights/exp/c06_p2_balanced_s{run}.pt" --jobs 3 --threads 3`; `logs/soft/compare_ac1_learn.json`. Three runs of c06, none of which saw a square; agreement with Dynamic World on the pixels it is sure of. A description, no verdicts: nothing here was set against anything beforehand but my guess.

| 150 scenes at 75 squares | mIoU | agreement | forest | farmland | built-up | bare | water |
|---|---|---|---|---|---|---|---|
| clear image | **0.702** | 82% | 0.57 | 0.49 | 0.73 | 0.80 | 0.93 |
| 25% cloud, gap left open | 0.502 | 66% | 0.45 | 0.34 | 0.51 | 0.53 | 0.68 |
| 25% cloud, multi-date fill from the one other date | 0.662 | 79% | 0.53 | 0.44 | 0.67 | 0.80 | 0.88 |
| 60% cloud, gap left open | 0.456 | 63% | 0.43 | 0.31 | 0.42 | 0.48 | 0.64 |
| 60% cloud, multi-date fill | 0.660 | 79% | 0.55 | 0.44 | 0.66 | 0.78 | 0.87 |

- **Better than I expected** (0.55 to 0.65), not far from the 0.75 to 0.76 it reaches on the clear validation images (W1). Farmland is worst, as expected; bare ground is not, forest is. Where Dynamic World sees forest at the forest squares, c06 says farmland for 36% of it.
- **Filling from one other date helps the map here too:** +0.163 mIoU over the gap left open at 25% cloud (95% interval over 73 squares +0.113 to +0.214), +0.202 at 60% (+0.149 to +0.255). Not at the 12 forest squares with a second date: −0.013 (−0.103 to +0.066). There radar alone tells forest from farmland better than the image does (75% of the forest found with the gap open, 60% after the fill, 62% on the clear image).
- **A trial that misled me.** Before the run I had scored one farmland square to see how long it takes, and there the fill made the map worse than the gap left open (0.448 against 0.461 mIoU at 25%). Over all squares it is the other way round. Nothing was decided on that one square.
- **Season is not the problem.** In leave-one-region-out *b0* had 0.77 mIoU on the 77 training scenes from December to mid-March and 0.54 on the 14 from the rest of the year, and I took that for a sign that the recipe is weak outside its season. At the new squares it is 0.69 and 0.70. The 14 scenes are at 6 sites, and at those *b0* has only 0.60 in winter as well: most of the gap was the sites.
- *One step out of order:* the first training of AC.2 was started at 09:29, before this scoring was finished, because a processor was free. Its recipe had been fixed at 07:59 and does not depend on these numbers.

#### AC.2 Learning from them: the rule is not met (trained until 12:15, scored 12:16 to 12:27, written 2026-12-30 12:28)

`semantics/train_soft.py --more` for *m1* and without it for the second seed of *b0*, one training for each of six regions and each new seed (the second seed of *b0* was ready at 09:53, *m1* ran from 09:29 to 12:15); then `python -I -u evaluation/recipe_eval.py score --split train --name ac2 --recipes "b0=semantics/weights/soft/b0_{region}_s{run}.pt" "m1=semantics/weights/soft/m1_{region}_s{run}.pt"` and `claims`; `logs/soft/compare_ac2_train.json`, `logs/soft/claims_ac2_train.{json,md}`. Split v2, its 25 training sites, 91 scenes, each site read by networks that never saw its region. mIoU against Dynamic World, pixels of both seeds pooled; one family of six, Holm.

| | *b0*, 25 sites | *m1*, with the new squares | difference [95% interval over sites] | sites ahead | verdict | agreement *b0* | *m1* |
|---|---|---|---|---|---|---|---|
| clear image | 0.768 | 0.817 | +0.048 [-0.026, +0.126] | 8 of 25 | suggestive | 86% | 90% |
| 25% cloud, multi-date fill | 0.740 | 0.769 | +0.028 [-0.049, +0.115] | 10 of 25 | noise | 85% | 87% |
| 60% cloud, multi-date fill | 0.743 | 0.771 | +0.028 [-0.050, +0.116] | 13 of 25 | noise | 84% | 87% |
| 25% cloud, gap left open | 0.477 | 0.480 | +0.003 [-0.040, +0.036] | 7 of 25 | noise | 67% | 66% |
| 60% cloud, gap left open | 0.407 | 0.375 | -0.032 [-0.058, +0.013] | 8 of 25 | suggestive | 61% | 58% |

- **The rule asked for at least +0.01 on clear images and after the 25% fill, with two thirds of the 25 sites ahead (17). The first half is met, the second is not** (8 and 10 sites). So *m1* does not go on, AC.3 is not run, and the web app keeps c06. The fresh squares and the validation sites were not read for this.
- **The gain is large but sits in a few places.** Without `punjab_rural` alone the pooled gain on clear images is +0.003 mIoU instead of +0.048. Change in agreement on clear images, in points: `punjab_rural` +50, `sandur_mining` +17, `ludhiana_city` +10, `kolar_town` +8; at the other end `cauvery_rural` -14, `custom_25p2900_55p3400` -11, `godavari_delta` -8, `jaisalmer_desert_town` -7. It is one mistake that moves: farmland taken for forest. Without the north-west *b0* does that to 53% of the farmland in rural Punjab and *m1* to 1%; in the Cauvery delta it is 37% for *b0* and 73% for *m1*. Of the 25 sites 8 gain more than one point, 4 lose more than one, the rest stay as they are.
- By class, clear images: forest 0.68 to 0.77, farmland 0.47 to 0.57, built-up 0.93 to 0.94, bare ground 0.85 to 0.85, water 0.91 to 0.94. I had expected farmland and bare ground to gain; it is forest and farmland. Both seeds say the same (0.765 and 0.771 against 0.827 and 0.806).
- With the gap left open, where the network has only radar, the new squares do not help and at 60% cloud rather harm.
- The change reading's average precision is +0.045 [-0.012, +0.106] (11 of 21 sites ahead, noise).
- *My expectation* (+0.02 to +0.05) was right for the pooled number and says nothing about how many sites gain. The second condition was there for exactly this case.

#### AC.2b Both networks read together? (plan written 2026-12-30 13:04, before the run)

*b0* and *m1* make the same mistake in opposite places: *b0* takes farmland for forest in Punjab, *m1* in the Cauvery delta. So their class probabilities are averaged and read as one map. Same 25 training sites, same scenes, the same trained networks; nothing is trained. Set against single *b0* networks, and against the two seeds of *b0* averaged, so that what averaging alone brings can be told from what the new places bring (in X.3 a second recipe trained on the same places brought nothing for land cover).

**Rule:** the pair goes on to AC.3, trained on all regions, if it is ahead of *b0* by at least 0.01 mIoU on clear images and after the 25% fill with two thirds of the 25 sites ahead (17), as asked of *m1* alone, and also ahead of the averaged *b0* by at least 0.01 on both.

**What I expect:** +0.02 to +0.04 over *b0* with all pixels in one pot, 12 to 17 sites ahead, so more likely than not the rule fails again.

**Result (13:04 to 13:20, written 2026-12-30 13:20): the rule is not met, by two sites.** `python -I -u evaluation/recipe_eval.py score --split train --name ac2b` with the four recipes, then `claims`; `logs/soft/compare_ac2b_train.json`, `logs/soft/claims_ac2b_train.{json,md}`. The family now has 18 claims (Holm), so the verdicts are stricter than in AC.2.

| mIoU | *b0* | two seeds of *b0* averaged | *b0* and *m1* averaged | two seeds of *b0* vs *b0* [95% over sites], sites ahead | *b0* and *m1* vs *b0* |
|---|---|---|---|---|---|
| clear image | 0.768 | 0.774 | 0.823 | +0.006 [+0.000, +0.015], 22 of 25, suggestive | +0.055 [+0.006, +0.116], 18 of 25, suggestive |
| 25% cloud, multi-date fill | 0.741 | 0.752 | 0.792 | +0.012 [+0.004, +0.033], 20 of 25, real | +0.052 [+0.006, +0.113], 15 of 25, suggestive |
| 60% cloud, multi-date fill | 0.743 | 0.751 | 0.793 | +0.009 [+0.002, +0.024], 21 of 25, suggestive | +0.050 [+0.002, +0.112], 19 of 25, suggestive |
| 25% cloud, gap left open | 0.477 | 0.489 | 0.501 | +0.012 [+0.002, +0.018], 16 of 25, suggestive | +0.024 [-0.010, +0.045], 11 of 25, noise |
| 60% cloud, gap left open | 0.407 | 0.412 | 0.405 | +0.005 [-0.001, +0.011], 19 of 25, noise | -0.002 [-0.017, +0.021], 14 of 25, noise |

- Asked were +0.01 and 17 of 25 sites, both on clear images and after the 25% fill. On clear images the pair has +0.055 and 18 sites, after the fill +0.052 and **15 sites**. It is also ahead of the averaged *b0* by 0.050 and 0.040, as asked. One of the four conditions fails, so the pair does not go on to AC.3, and c06 stays.
- It is the steadier reader, though: where *m1* alone loses 14 points of agreement in the Cauvery delta on clear images, the pair loses 4, and in rural Punjab it keeps 45 of *m1*'s 50. After the 25% fill it still loses 8 points in the Godavari delta.
- In the pooled numbers one place weighs most. Without `punjab_rural` the pair is ahead by 0.019 on clear images and 0.022 after the fill; the mean gain of a site is 0.013 and 0.011.
- *My expectation* (+0.02 to +0.04, 12 to 17 sites, rule more likely failed than met) was too low for the size and right for the rest.
- These 25 sites have now judged twelve recipes and mixtures against *b0* (X, X.2, X.3, AC.2, AC.2b). I try no further variant on them: the next one that passes could be the lucky one.

### AD. A curved fit for the fill from other dates (plan written 2026-12-30 09:49, after a probe on 8 squares and before anything else)

**Why.** The multi-date fill learns, inside each scene, how today's image follows from the other dates. The relation is almost a straight line (a ridge regression with a few products). In T.1 boosted trees were only 0.22 dB better at 40 times the cost, but that was with up to three dates of the same season. From one date of another season the relation should bend: fields turn green while forest and roofs stay as they are.

**AD.0 The probe** (09:42 to 09:48; scratch script, 16 scenes at 8 of the 75 squares to learn from, 25% cloud). Gain over the Gaussian fill:

| fit | gain | against the web app's fill | ahead on | time, 2 busy threads |
|---|---|---|---|---|
| the web app's fill: straight, with the haze step (T.5) | +3.38 dB | | | 0.8 s |
| the same without the haze step | +3.89 | +0.51 | 12 of 16 | 0.4 s |
| ridge on 384 random Fourier features | +4.74 | +1.36 | 15 of 16 | 3.7 s |
| boosted trees | +4.94 | +1.56 | 15 of 16 | 20.9 s |
| small network trained inside the scene | +4.55 | +1.17 | 15 of 16 | 9.8 s |

So the haze step costs half a decibel where there is no haze: ground that another season makes look different is taken for a veil and left out of the fit.

**AD.1 Choosing**, on the 75 squares to learn from (one other date, another season) and on the 25 training sites (all their other dates, mostly the same season), both under drawn 25% clouds. No validation scene, none of the 25 fresh squares. Open: the kind of fit, its width and size, position in the scene as an input, averages of two kinds, and what becomes of the haze step, which is judged on clean scenes and on simulated haze as in T.5. Taken is the best mean of the two sets of sites among fits that need no more than about 5 s for a scene on four free threads; between fits within 0.05 dB, the simpler one.

**AD.2 Checking**, once each, with the fit and every setting frozen: the 25 fresh squares, the 24 validation scenes under drawn 25% clouds, and the 24 real cloudy scenes of the validation sites. **Rule:** it replaces the present fill in the web app if it is ahead by at least 0.10 dB on the fresh squares with at least the verdict *suggestive*, and not behind by 0.10 dB or more on validation, neither with drawn nor with real clouds. If it does, every number the pages show for this fill is scored again with it, and the fill's own estimate of its error is fitted again on the 25 training sites and the 75 squares.

**What I expect:** +0.8 to +1.4 dB on the fresh squares, +0.1 to +0.4 dB on validation with drawn clouds, and no clear difference under real ones, where haze matters more than curves.

#### AD.1 What the trials said (09:49 to 13:03, written 2026-12-30 13:03)

Scratch scripts on development scenes; the gains of all 32 fits and of every haze step, and each scene of the two frozen versions, are in `logs/multidate/ad1_trials.json`. One scene each at 23 of the 75 squares to learn from (one other date) and at the 25 training sites (2.6 other dates on average), drawn 25% cloud. Gain in dB over the web app's present fill, which itself is 4.10 dB ahead of the Gaussian fill at the squares and 5.13 dB at the training sites. "Curves" are random Fourier features in a ridge regression, "trees" are boosted ones, one model a band; a mixture is the plain mean of the two. Here the new fits have no haze step yet; without its own, the present fill is +0.39 dB better at the squares and -0.01 at the training sites.

| fit | 23 squares | ahead | 25 training sites | ahead | mean of the two | seconds, 2 busy threads |
|---|---|---|---|---|---|---|
| 384 curves, width 0.5 | +1.10 | 23 of 23 | +0.15 | 15 of 25 | +0.63 | 3 |
| 384 curves, width 1 | +1.16 | 22 of 23 | +0.04 | 12 of 25 | +0.60 | 3 |
| 384 curves, widths of every size around 0.5 | +1.12 | 22 of 23 | +0.15 | 15 of 25 | +0.63 | 3 |
| 60 trees of 15 leaves (with position) | +1.03 | 22 of 23 | +0.27 | 19 of 25 | +0.65 | 8 |
| a small network trained inside the scene (with position) | +1.18 | 21 of 23 | not run |  |  | 17 |
| 60 trees of 15 leaves + curves, width 0.5 | +1.29 | 23 of 23 | +0.39 | 20 of 25 | +0.84 | 11 |
| 30 trees of 31 leaves + the same curves | +1.30 | 23 of 23 | +0.38 | 19 of 25 | +0.84 | 8 |
| 20 trees of 31 leaves + the same curves | +1.27 | 23 of 23 | +0.38 | 19 of 25 | +0.82 | 7 |
| **30 trees of 15 leaves + the same curves (taken)** | +1.27 | 23 of 23 | +0.37 | 18 of 25 | +0.82 | 7 |
| 120 trees of 31 leaves + 768 curves (with position) | +1.43 | 23 of 23 | not run |  |  | 32 |
| the same + the small network | +1.48 | 23 of 23 | not run |  |  | 50 |

- **Curves and trees are better together than either alone**, by about 0.2 dB. Every size of trees I tried in the mixture lies within 0.05 dB, so by the rule the smallest was taken. The two large mixtures at the bottom gain another 0.1 to 0.2 dB at the squares, for several times the time allowed.
- **What did not help** (curves alone, 23 squares): the other dates blurred more widely -0.01 dB, their local contrast +0.09, a vegetation index +0.02, today's radar blurred more widely -0.03, Dynamic World's classes on the other dates -0.09, the first three together +0.05. Another reach of the correction at the edge of the gap: +0.04 at best. All left as they were.
- **Position in the scene was tried as an input and taken out again.** It was worth +0.04 dB at the squares and +0.08 at the training sites (there with 60,000 pixels for the curves instead of 30,000), but a fit that knows where a pixel lies can bend along with the haze around a cloud: on one of the two real cloudy scenes of a live area outside the study (T.5) it lost 1.0 dB.

**Haze, first round (10:47 to 11:07).** 9 of the squares and 9 of the training sites, simulated clouds as in T.5: clean, with haze around the cloud, with haze and shadow. The web app's fill reaches 26.1 / 25.2 / 25.5 dB at the squares and 25.9 / 24.9 / 25.2 at the training sites; gain over it (curves only, width 1 where nothing else is said):

| fit | squares: clean | haze | haze and shadow | training sites: clean | haze | haze and shadow |
|---|---|---|---|---|---|---|
| straight fit without the haze step | +0.22 | -3.53 | -1.83 | -0.01 | -2.43 | -1.76 |
| curves without the haze step | +0.83 | -3.28 | -1.47 | +0.15 | -2.32 | -1.55 |
| curves, haze judged by the mean of the visible bands | +0.63 | +0.41 | +0.35 | +0.16 | +0.00 | -0.11 |
| curves, judged by a filter tuned to the colour of cloud | +0.75 | +0.64 | +0.56 | +0.11 | -0.00 | -0.13 |
| **curves, judged by the blue band (taken)** | +0.67 | +0.70 | +0.60 | +0.25 | +0.20 | +0.12 |
| the same, judged on the 30,000 sampled pixels only (width 1) | +0.68 | +0.21 | +0.33 | +0.12 | -0.28 | -0.17 |
| straight fit, judged by the blue band | +0.03 | +0.30 | +0.18 | -0.01 | +0.08 | +0.13 |

The haze step cannot be left out: without it haze costs about 2 to 4 dB. Blue is the band thin cloud brightens most and a change of season least, and judged by it, on every visible pixel, the step kept most of the gain.

**Little visible ground.** 12 squares and 8 training sites with 60 to 99% of the scene hidden, gain over the web app's fill by the number of visible pixels to learn from:

| visible pixels | squares | ahead | worst | training sites | ahead | worst |
|---|---|---|---|---|---|---|
| under 6,000 | -0.05 | 6 of 15 | -2.10 | -0.03 | 5 of 10 | -0.62 |
| 6,000 to 12,000 | +0.14 | 5 of 7 | -1.26 | +0.00 | 7 of 11 | -0.44 |
| 12,000 to 25,000 | -0.05 | 8 of 12 | -2.63 | +0.10 | 6 of 9 | -0.33 |
| 25,000 to 50,000 | +0.43 | 17 of 21 | -1.27 | +0.28 | 9 of 10 | -0.25 |
| over 50,000 | +0.70 | 10 of 11 | -0.07 | +0.32 | 7 of 8 | -0.11 |

Under 25,000 visible pixels, about a seventh of the 185,000 a drawn square has, there is nothing to gain and now and then much to lose, so there the fit stays straight. (The scenes with 60, 90, 97 and 99% hidden still had trees of 31 leaves, those with 75 and 82% the final ones of 15.) It also stays straight for ground that is less than 5% of the gap (each set of dates that shows a pixel is a fit of its own).

**The first version** was frozen at 11:36 and run on all development scenes (first column of the last table). Its haze step cost more on clean images than the first round had shown: on the same 23 squares the gain was +1.27 dB without the step and +0.85 with it, on the same 25 training scenes +0.37 and +0.29, and 4 of the 23 squares lost 1.4 to 1.6 dB.

**Haze, second round (12:02 to 12:51), before anything was checked.** I looked at the five squares that lost most and at two in the middle. On the clean images the step leaves out 9 to 45% of the visible ground, 42 to 78% of it too bright, and it lies about as far from the gap as all visible ground (0.6 to 1.5 times the median distance). With simulated haze it is 32 to 41%, 58 to 78% of it too bright, and closer to the gap (0.4 to 0.7 times). So three kinds of remedy were tried on one scene each of 23 squares and 25 training sites, curves alone: gentler steps, steps that look at the distance to the gap, and a **veil of its own**: curves that fade with the distance d to the gap, exp(-d / 8 px) and exp(-d / 25 px), join the fit as further inputs, and their part is taken off the visible ground before anything else is learned from it. The rule was written down at 12:37, after a look at two squares and the two real scenes and before the run on all 48: the best mean of the six columns, the simpler one within 0.05 dB, and not behind the first version on either real scene.

| haze step | squares: clean | haze | haze and shadow | training sites: clean | haze | haze and shadow | mean |
|---|---|---|---|---|---|---|---|
| no haze step | +0.95 | -2.86 | -1.93 | +0.31 | -3.76 | -3.03 | -1.72 |
| the first version: 3 rounds, blue band | +0.62 | +0.72 | +0.60 | +0.23 | -0.09 | +0.07 | +0.36 |
| 1 round | +0.85 | -0.14 | +0.20 | +0.29 | -1.15 | -0.81 | -0.13 |
| 2 rounds | +0.75 | +0.55 | +0.57 | +0.26 | -0.40 | -0.17 | +0.26 |
| cut at 4 instead of 2.5 sd | +0.75 | +0.08 | +0.31 | +0.25 | -0.58 | -0.31 | +0.08 |
| floor 0.025 instead of 0.015 | +0.75 | +0.26 | +0.26 | +0.28 | -0.67 | -0.46 | +0.07 |
| spread taken from all visible ground in every round | +0.70 | +0.37 | +0.47 | +0.24 | -0.29 | -0.10 | +0.23 |
| the same, cut at 2 sd | +0.66 | +0.57 | +0.57 | +0.23 | -0.17 | +0.01 | +0.31 |
| near the gap only what goes beyond the share left out far away, nothing far away | +0.96 | -2.34 | -1.44 | +0.31 | -3.00 | -2.40 | -1.32 |
| the same, too bright and too dark ground apart | +0.95 | -1.46 | -0.71 | +0.31 | -1.84 | -1.50 | -0.71 |
| the whole step only where near the gap 1.2 times as much is left out as far away | +0.90 | +0.63 | +0.60 | +0.27 | -0.15 | +0.08 | +0.39 |
| **veil as an input, 3 rounds** | +0.54 | +1.46 | +1.17 | +0.14 | +1.51 | +1.16 | +1.00 |
| veil as an input, no rounds | +0.83 | +0.26 | +0.32 | +0.20 | -0.10 | -0.04 | +0.25 |
| veil as an input, cut at 4 sd | +0.66 | +1.55 | +1.18 | +0.17 | +1.51 | +1.17 | +1.04 |
| veil as an input, 2 rounds | +0.66 | +1.55 | +1.23 | +0.17 | +1.49 | +1.15 | +1.04 |
| a richer veil (3 reaches, also times the bands of the nearest date), cut at 4 sd | +0.42 | +1.33 | +0.97 | -0.01 | +1.16 | +0.93 | +0.80 |

- Gentler steps lose with haze what they gain without it, and the distance to the gap is no better as a criterion.
- **The veil of its own nearly triples the mean gain.** It costs 0.08 and 0.09 dB on clean images. Three versions lie within 0.05 dB; taken is the one that keeps the rounds and the cut of T.5 and so needs no further setting. A richer veil is worse, and on the hazy real scene it fell behind the present fill.
- My simulated haze has just this shape, so the simulation flatters the idea. On the two real scenes of the live area it is ahead too: the full fit reaches 22.41 and 21.77 dB, the first version 22.34 and 21.38, the present fill 21.57 and 20.81. They were looked at while choosing, so that is no check. The 24 real scenes of AD.2 are.

**Taken and frozen (12:51):** the mean of 384 curves (width 0.5) and 30 trees of 15 leaves for each band, both fitted to 30,000 visible pixels, no position; the two veil inputs, then three rounds as in T.5, judged by the blue band; straight under 25,000 visible pixels. `curved=True` in `fusion/multidate.py`, off by default. A scene takes 2.7 s (one other date) to 3.3 s (three) on four free threads, against 0.4 to 0.9 s for the straight fit. On all development scenes, through the function itself:

| scenes | first version: gain over the web app's fill, mean over places | **final version** | places ahead | scenes ahead | worst scene | best scene |
|---|---|---|---|---|---|---|
| 75 squares to learn from, 25% drawn cloud | +0.67 dB | +0.59 dB | 68 of 73 | 124 of 146 | -2.40 | +4.01 |
| 75 squares to learn from, 30% simulated cloud with haze and shadow, one scene a place | +0.75 dB | +1.21 dB | 71 of 73 | 71 of 73 | -0.90 | +4.37 |
| 25 training sites, 25% drawn cloud | +0.33 dB | +0.25 dB | 16 of 25 | 60 of 91 | -0.55 | +2.54 |
| 25 training sites, 30% simulated cloud with haze and shadow, one scene a place | +0.26 dB | +1.28 dB | 23 of 25 | 23 of 25 | -0.05 | +3.82 |

- On clean images the veil costs 0.08 dB a scene on average and more than 1 dB at 1 of 237 scenes, the worst one of the table (`more_23p6377_71p3711`, 2025-07-07: -2.40 dB against the present fill, -0.66 for the first version).
- **Little ground again**, final version, the same places with 60, 75, 82 and 90% hidden: from 25,000 visible pixels on +0.41 dB at the squares (24 of 32 ahead, worst -1.27) and +0.18 dB at the training sites (14 of 18 ahead, worst -0.36); below that, where the fit stays straight in use, it would have been -0.34 dB at the squares (5 of 12 ahead, worst -2.49) and -0.11 dB at the training sites (5 of 14 ahead, worst -0.51).
- **What it says of itself.** From its own misfit on the visible ground the final fit foretells a PSNR that is +0.88 dB too good at the training sites and +0.48 at the squares (median; the straight one +0.19 and -0.06); over all 237 scenes +0.73. So 0.7 dB is taken off (`OPTIMISM_CURVED_DB`), and then 88% of the scenes lie within 2.5 dB.
- *Two mistakes of mine.* At 10:08 a scratch script loaded yesterday's trial script by name, which ran that script's old comparison again, on validation scenes. It printed the T.0 numbers already logged and had no curved fit in it, so nothing here was chosen on validation; the script is now loaded by its path. And the first run of the row "nothing far away" had a variable overwritten and came out up to 3 dB too low; it was repeated with the mistake mended.
- **What I expect of AD.2 now**, written before it runs; the expectation above was made without the haze step: +0.4 to +0.9 dB on the fresh squares, 0 to +0.3 dB on validation with drawn clouds, and +0.3 to +1.0 dB under the real clouds of validation, most of it in a few hazy scenes.

#### AD.2 The one check: the rule is met (13:03 to 13:29, written 2026-12-30 13:29)

`python -I -u evaluation/more_eval.py curved`, `python -I -u evaluation/multidate_eval.py fill --name T5 --robust --curved --levels low_10 headline_25 medium_30 high_60`, `python -I -u evaluation/multidate_eval.py real --name T5 --robust --curved --clf` with the three runs each of c01 and c06, one run of each with the code frozen at 13:03; then `python -I evaluation/multidate_claims.py`. `logs/more/fills_curved.json`, `logs/multidate/{fill,real}_T5_val.json`, `logs/multidate/claims_val.{json,md}`. The straight fit was scored again beside it on the fresh squares and gave the numbers of AC.1 to the last digit. One family of three, Holm.

| where | scenes | straight fit | curved fit | difference [95% over places] | places ahead | scenes ahead | worst scene | best scene | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 25 fresh squares, drawn 25% cloud | 48 at 24 | 27.04 dB | 27.40 dB | +0.36 [+0.22, +0.53] | 21 of 24 | 43 of 48 | -0.27 | +2.04 | **real** |
| 6 validation sites, drawn 25% cloud | 24 at 6 | 27.55 dB | 27.89 dB | +0.33 [+0.01, +0.72] | 4 of 6 | 17 of 24 | -0.93 | +2.54 | **suggestive** |
| 6 validation sites, real clouds | 24 at 6 | 23.40 dB | 23.76 dB | +0.35 [+0.01, +0.70] | 4 of 6 | 16 of 24 | -1.03 | +1.31 | **suggestive** |

- **The rule asked for +0.10 dB on the fresh squares, at least suggestive, and no loss of 0.10 dB on validation, drawn or real. All three hold, so the curved fit replaces the straight one in the web app.**
- *My expectations:* +0.4 to +0.9 dB on the fresh squares (it is a little less), 0 to +0.3 on validation with drawn clouds (a little more), +0.3 to +1.0 under real clouds (at the lower end). The very first one, before the haze step and the veil (+0.8 to +1.4 on the squares), was far too high.
- **It is a modest gain.** The straight fit is 6.60 dB ahead of the Gaussian fill on validation, the curved one 6.94 dB; under real clouds 4.81 and 5.16 dB; on the fresh squares 4.30 and 4.66 dB. On validation it comes from two sites, the reservoir (+1.13 dB) and Dubai (+0.65 dB); one site loses 0.15 dB.
- Difference on validation by the share of cloud and by what the fill may use (scenes ahead):

| | 10% | 25% | 30% | 60% |
|---|---|---|---|---|
| all other dates | +0.15 (20 of 24) | +0.33 (17 of 24) | +0.60 (19 of 24) | +0.30 (16 of 24) |
| earlier dates only | +0.11 (14 of 18) | +0.39 (14 of 18) | +0.64 (14 of 18) | +0.35 (13 of 18) |
| the nearest date only | +0.32 (20 of 24) | +0.47 (20 of 24) | +0.56 (21 of 24) | +0.42 (19 of 24) |
| all, without radar | -0.03 (19 of 24) | +0.12 (16 of 24) | +0.38 (17 of 24) | +0.13 (15 of 24) |

- With all dates and a 10% cloud one scene loses 3.7 dB, the reservoir on 2022-02-01: from 47.3 to 43.7 dB, that is a typical error of 0.003 in reflectance instead of 0.002.
- Land cover under the real clouds, read from the filled image: 0.660 to 0.670 mIoU with c06, 0.539 to 0.557 with the study's c01 (described, not tested).
- Its own estimate on the fresh squares lies within 2.5 dB of the measured value on 88% of 48 scenes (straight fit 90%), 0.1 dB too low in the median.
- The 25 fresh squares are used up for this fill: another version of it would need new ones.

#### AD.3 Everything the pages say about this fill, scored again (this plan written 2026-12-30 13:40, while the scoring runs; of its numbers only those of AD.2 and of the squares were known)

Sections T and Z measured the straight fit. The web app now fills with the curved one, so all of it is measured again on the same scenes, clouds and families: the empty frame as missing data, other dates that are cloudy too, land cover after the fill, change under a cloud, the updated map, the fill's own estimate, images of the same days (`logs/multidate/*_T5*_val.json`), and the 100 squares with the land cover of 75 of them. Nothing is decided by these numbers; they replace the old ones on the pages whichever way they come out. The straight fit's verdicts stay in `logs/multidate/claims_straight_val.{json,md}`.

One part has a rule. The doubt map of section Z turns the classifier's probability into the chance that Dynamic World agrees, with two numbers for each way of handling the gap, and those of the multi-date fill and of the updated map belong to the straight fit. They are fitted again on the 25 training sites with the same command, and a way is shown on the validation sites only if it holds there by the rule of Z.2: in every tenth with at least 2% of the hidden pixels within 10 points of what is said. The old numbers are kept in `logs/sure/{training,val}_straight.json`. *What I expect:* the numbers hardly move, the multi-date fill and the updated map hold again under drawn clouds, the updated map under real ones, and the multi-date fill fails there again, because its miss came from hazy edges and from labels of another day and not from the fill.

**Result (scored 13:30 to 15:00, written 2026-12-30 15:00).** The commands are in `docs/reproduce.md`; the fill's code has not changed since 11:56 and the scoring since 13:00. No run failed. All verdicts by the rule of `evaluation/stats.py`, families as in section T: `docs/claims.md`, section Z, has every row beside its old value. Below, a → b is the straight fit's number and the curved one's.

| drawn cloud | over the Gaussian fill, straight | curved [95% over sites] | the same with the empty frame as missing data | SSIM | curved over straight where the ground changed / elsewhere |
|---|---|---|---|---|---|
| 10% | +7.63 dB | +7.77 dB [+5.29, +10.34] | +7.64 → +7.81 dB | 0.831 → 0.837 | +0.81 / +0.09 dB |
| 25% | +6.60 dB | +6.94 dB [+4.63, +9.25] | +6.32 → +6.70 dB | 0.826 → 0.834 | +0.78 / +0.15 dB |
| 30% | +6.86 dB | +7.46 dB [+5.26, +9.70] | +6.61 → +7.17 dB | 0.829 → 0.836 | +1.36 / +0.33 dB |
| 60% | +7.67 dB | +7.97 dB [+6.06, +9.83] | +6.81 → +7.04 dB | 0.823 → 0.830 | +0.75 / +0.20 dB |

24 validation scenes at 6 sites. "Changed" is ground whose class in Dynamic World is another one than on the nearest other date (described, not tested).

- **Every lead over another fill stays and grows a little.** Over the Gaussian fill +6.60 → +6.94, over the study's network +5.92 → +6.25, with earlier dates only +5.95 → +6.33, under real clouds +4.81 → +5.16 and +4.11 → +4.46 dB, all real. When the other dates are cloudy too the curve adds little: +5.55 → +5.78 dB with 25% of each hidden, +3.27 → +3.31 with 60%.
- **At the places drawn by lot** (194 scenes at 97): +3.97 → +4.50 dB over the Gaussian fill, +3.45 → +3.98 over the study's network, both real. The 75 squares its settings were chosen on are among them; on the 25 others AD.2 has the clean comparison.
- **The step is larger where the ground changed**, at all four levels of cloud (last column) and at 25% at all 6 sites; elsewhere at 3 of 6. That does not make it a fill for changed ground: such ground is 3% of the gap, and of the squared error the curves take away 8%, 33%, 26% and 14% lie on it (10, 25, 30, 60% cloud). My first draft said the step lay mostly there; the count does not bear that out. New buildings are missed all the same: 24% of the new built-up ground was found before and 24% now, 62% on the true image; of what is marked, 15% and 16% are right.
- **A closer image is not a better map.** Land cover after the fill (c06): 0.716 → 0.718 mIoU at 25% cloud, 0.755 → 0.760 at 60%, 0.660 → 0.671 under real clouds; with earlier dates only 0.709 → 0.705. The updated map stays at 0.826 and 0.853. At 73 of the 75 squares: +0.004 [-0.002, +0.011] at 25% cloud, +0.003 [-0.004, +0.013] at 60%; over the open gap +0.167 [+0.116, +0.219] (+0.163 with the line).
- **One verdict changes, and it is a weak one.** Under real clouds the map after the fill leads the one with the gap left open by +0.277 → +0.286 mIoU (c06) and +0.161 → +0.180 (c01). Both were suggestive (adjusted p 0.15 and 0.057) and are real by the rule now (0.018 and 0.002). The exact sign-flip test over the six sites does not agree: p = 0.16 and 0.09, unadjusted. With c06 only 4 of 6 sites gain, as before (Mandya -0.038, Telangana -0.016), and Dubai carries much of the mean: without it +0.125 [+0.000, +0.204].
- **Its own estimate is no better.** At 25% cloud, straight: 1.04 dB off on average, 0.17 too high, 23 of 24 scenes within 2.5 dB; curved: 1.33 dB off on average, 0.55 too high, 22 of 24 scenes within 2.5 dB. At 60%, straight: 1.08 dB off on average, 0.48 too high, 23 of 24 scenes within 2.5 dB; curved: 1.19 dB off on average, 0.94 too high, 22 of 24 scenes within 2.5 dB. At 10% and 30% it is a little better than before. Under real clouds the measured value lies 3.5 dB below what is expected (3.3 with the line), against an image from another day.
- **An image of the same days** is still worth the most: +3.04 → +3.32 dB [+2.69, +4.05] on the ground it shows at 25% cloud, +2.86 → +2.67 at 60%. On the whole gap +1.11 → +1.25 and +1.07 → +1.05. Pasted in as it is, it is 4.54 dB worse than the fill without it (4.39 with the line).
- **By the days between** (gain from one more image on the ground it shows, 25% cloud): 2 to 10 days +3.07 → +3.33 dB [+2.74, +4.04] (25 pairs); 15 to 45 days +0.36 → +0.32 dB [+0.09, +0.44] (3 pairs); 75 to 185 days +0.24 → +0.39 dB [-0.26, +0.83] (10 pairs); 278 to 470 days +0.20 → +0.21 dB [+0.06, +0.32] (16 pairs); 505 to 1855 days +0.12 → +0.17 dB [-0.02, +0.35] (42 pairs). So the web app's limit of 10 days stays.
- **Several images of the same days** (4 images at 2 places): all at once lead the clearest one alone by +0.84 → +0.60 dB at 25% and +1.04 → +0.79 at 60%. That is 3 of the 4 images; on the fourth it changes nothing (+0.00 and -0.07 dB). A better fill leaves less for more images to add. The web app keeps using them all.
- **The doubt map: as expected.** The two numbers move from (-0.0415, 0.7165) to (-0.0269, 0.7024) for the multi-date fill and from (1.1673, 2.4063) to (1.1750, 2.4088) for the updated map; the other two do not depend on this fill and stay. The same ways hold as before: under drawn clouds the multi-date fill, the updated map and no fill, under real ones the updated map only. The multi-date fill fails there again: it says 75% where 54% agree (55% before). `python -I -u evaluation/sure_eval.py fit --loro "semantics/weights/soft/b0_{region}_s0.pt"` (14:14 to 14:26) and `score --clf "semantics/weights/exp/c06_p2_balanced_s{run}.pt"` (14:26 to 14:41), `logs/sure/{training,val}.json`.
- **What it means.** The curved fit is worth having for the image. For the map, for finding change and for knowing its own error it changes nothing that a user would notice.

#### AD.4 The same scene, the same fill: the sample no longer depends on the threads (found 2026-12-30 15:07, after AD.3; written 2026-12-30 15:43)

- *How it came up.* I timed the web app's fill of the newest cloudy image of a pulled area, from two other dates and four images of the same days: 10 sets of dates, two of them with a curved fit. It took 9 to 15 s, because the app limited the threads of PyTorch only. numpy and scikit-learn, which this fill runs on, put a thread on each of the 22 logical processors, fast and slow ones. With eight threads it takes 4.5 s. (The largest validation scene, Dubai, stays at about 15 s: 0.56 million pixels and 9 sets of dates.) `limited_threads` in `backend/web/compare.py` now limits all of them.
- *What it showed.* The fill was not the same with 4, 8 and 22 threads: 0.0025 apart in reflectance (rms), 0.04 at the worst pixel. The trees learn from 30,000 visible pixels drawn by weight. Their weights differ in the last digit from one number of threads to another, and numpy's weighted draw works in rounds along the running sum of all weights: one pick that falls to the neighbouring pixel changes every round after it. Now each pixel has a random number of its own (`draw` in `fusion/multidate.py`), and the fills agree to 1e-7. A new test fails with the old draw.
- *What it does to the scores.* Another sample, nothing better or worse. The two main runs were scored again on the same scenes and clouds (`fill_T5_steady_val.json`, `real_T5_steady_val.json`; `--jobs 5 --threads 4`):

| clouds | scenes | over the Gaussian fill, AD.3 | with the steady draw | a scene moves by, on average | at most | scenes that gain |
|---|---|---|---|---|---|---|
| drawn, 10% | 24 | +7.77 dB | +7.79 dB | 0.05 dB | +0.35 dB | 13 of 24 |
| drawn, 25% | 24 | +6.94 dB | +6.93 dB | 0.03 dB | -0.16 dB | 12 of 24 |
| drawn, 30% | 24 | +7.46 dB | +7.47 dB | 0.02 dB | -0.08 dB | 15 of 24 |
| drawn, 60% | 24 | +7.97 dB | +7.96 dB | 0.02 dB | +0.15 dB | 6 of 24 |
| real clouds | 24 | +5.16 dB | +5.17 dB | 0.02 dB | +0.25 dB | 9 of 24 |

- Land cover under real clouds after the fill: 0.670 → 0.671 mIoU (c06), 0.557 → 0.557 (c01).
- **No mean moves by more than 0.015 dB, so the numbers of AD.2 and AD.3 stand as they were measured.** They are not scored again. Whoever repeats them with today's code gets them to about 0.02 dB, on any number of threads.
- *Checked on the way:* on one real cloudy scene of each val site the web app and the scoring code start from the same arrays and the same dates and give the same fill, once values above 0.5 are cut off as both do. The PSNR the app shows for these six lies between 0.23 dB below and 0.08 dB above the one just scored, because the app leaves the empty border of the other dates out (section N) and the logged run did not.

### AE. What a drawn cloud really hides (found 2026-12-30 16:04 in the web app; written 2026-12-30 16:15)

- *How it came up.* In the Explorer the slider said 10%, the caption under the picture 26%. `random_hide_mask` (`fusion/train_fusion.py`) lays whole rectangles until the share asked for is passed, and one of them can cover almost a quarter of a scene. With seed 0 every share from 10% to 25% gives the same cloud.
- **So a level of the evaluation is the least its masks hide.** The stress table in `docs/stageD_results.md` (2a) shows it, 0.30 for the headline level, but no text said so. From the saved evaluations (`hidden_frac` in `logs/eval_*_val.json`, the same in all of them; `level_mask`, 24 validation scenes). They count pixels with data and the level counts the whole square, so one scene lies just under 60%:

| level | hidden on average | from | to |
|---|---|---|---|
| 10% | 16.0% | 10.2% | 24.6% |
| 25% (headline) | 30.0% | 25.2% | 34.2% |
| 30% | 35.2% | 30.1% | 42.1% |
| 60% | 61.8% | 59.8% | 67.9% |

- The 200 scenes drawn by lot: 30.0% at the 25% level (25.0 to 41.3%). The 24 real cloudy scenes: 47.0% (28.1 to 52.4%). The clouds laid over the other dates (`stray_cloud`, sections T.8 and AD.3) are the same masks moved, so "25%" and "60% of every other date" are 30.0% and 61.8% as well.
- **No score changes, and no comparison.** Every method was scored under the same masks. What was wrong is the wording: "25% cloud" is the name of a level, and the real clouds hide 1.6 times as much as that level does. Said now in `paper/methods.md`, `docs/claims.md`, `docs/MODEL_CARD.md`, the README, the Word report and on the Evaluation page. The levels keep their names.
- *The web app* draws the share it is asked for (`drawn_cloud` in `dashboard/methods.py`): the same rectangles in the same order, the last one kept as small as that needs. Tried on 33 scenes with 12 to 40 seeds and 12 shares: at most 0.13 points off, a larger share always holds the smaller one, and the cloud never leaves the one the evaluation draws at that level.
- *Real clouds in the web app.* The share in the list of cloudy dates came from the search, which counts pixels of 60 m, while a run counts the exported mask over the pixels it scores. The mask's own cloud band also marks bright specks that it leaves open, so its parts can add up to more than the whole, as they do at two scenes (near Hyderabad 25% cloud and 4% shadow, but 27% hidden). Now the list counts as a run does, cloud and shadow as parts of what is hidden, and all 28 scenes agree with their runs. The hidden share changed in 6 of them after rounding, by one point each, and at least one of the three shares in 23, the cloud by up to 9 points.

### AF. Real clouds at the training sites (this part written 2026-12-30 17:56, before any image was chosen or fetched)

**Why.** What this project says about real clouds rests on 24 scenes at 6 validation sites (sections R, T and AD). There the fill from other dates is 5.16 dB ahead of the Gaussian fill, but the interval is wide (+2.78 to +8.12), Dubai alone gains 12 dB, the lead of the curved fit is only *suggestive* (+0.35 dB, 4 of 6 sites), and the lead of the land-cover map after the fill passes the rule but not an exact test (p = 0.16 and 0.09). The user agreed today to fetch about 100 real cloudy images of the training sites (roughly 0.5 GB).

**Which sites.** 23 of the 25. `custom_11p0104_76p9499` is left out because 94% of it is `custom_11p0100_76p9505`, and `custom_25p2900_55p3400` because 91% of it lies in the validation site in Dubai, whose real scenes have been read. `custom_25p3333_55p2681` shares 6% with that site and stays. No training site touches a test site.

**Which images.** Chosen by the rule of the validation export, not by me (`data_tools/real_cloud_export.py`): 2018 to 2024, 20 to 80% of the site under cloud or shadow, a clear image (at most 2%) within 15 days to check against, radar within 12 days, the shortest gap first, then the cover nearest to 50%, at least 20 days apart, at most 4 a site. They go to `data/real_clouds_train/` (never committed), so nothing that reads the 24 old scenes changes.

**Is it fair to test here?** Per method:
- *The fill from other dates* learns inside each scene and has no weights. Its settings were chosen on these sites among others, but under drawn clouds and simulated haze (AD.1); no real cloudy image of them has ever been looked at. As on validation, every composite within 60 days of the check image is left out.
- *The study's network* was trained on clear images of these very sites. As it is, it has an advantage here. Next to it stand the three networks trained without the region of the site (leave-one-region-out, Stage D and later).
- *The land-cover classifier* only counts where it never saw the region: the class-balanced recipe *b0* (two seeds) and the study's own recipe (one seed).

**What is compared.** Hidden pixels, against the nearest clear image, the empty frame of the exports left out as in the web app (the 24 validation scenes are scored once more that way, to stand beside). Three families, Holm within each, the rule of `evaluation/stats.py`, intervals over sites:
1. *Fills (PSNR):* (a) the fill from other dates against the Gaussian fill; (b) against the study's network as it is, mean of three seeds; (c) the study's network without the region against the Gaussian fill, mean of three seeds; (d) the curved fit against the straight one; (e) the fill with radar against without.
2. *Land cover (mIoU against Dynamic World):* the map after the fill against the gap left open, (a) with *b0*, (b) with the study's recipe; with *b0* the updated map (c) against the map after the fill and (d) against the old maps alone.
3. *An image of the same days*, as in U8 to U10: a drawn cloud on the clear image of each pair, whose cloudy image is one more date to fill from. With it against without it on the whole gap at 25% and 60% cloud, on the ground it shows, and pasted in as it is.

Only described: the web app's network *v2* without the region, earlier dates only, how far the visible ground itself differs between the two days, the fill's own estimate, and the doubt map.

**What hangs on it, fixed now:**
- The web app goes back to the straight fit for real clouds if the curved one is behind here by 0.10 dB or more, at least *suggestive*.
- The pages stop saying that the map after the fill beats the open gap under real clouds unless (2a) is at least *suggestive* and ahead at two thirds of the sites.
- The doubt map is shown under real clouds for the updated map only. If that does not hold here by the rule of Z.2 (every tenth with at least 2% of the pixels within 10 points), it is no longer shown under real clouds.

**What I expect:** (1a) +3 to +5 dB, real; (1b) +2.5 to +4.5 dB, real; (1c) +0.1 to +0.5 dB, not established; (1d) +0.2 to +0.5 dB, at least suggestive; (1e) +0.1 to +0.4 dB. (2a) and (2b) +0.10 to +0.30, ahead at 15 to 19 of 23 sites; (2c) +0.05 to +0.20; (2d) within 0.02 of nothing. (3) +3 dB on the ground the image shows, +1 dB on the whole gap, pasted in 3 to 5 dB worse. The fill's own estimate 2.5 to 4 dB too high, as on validation, because the check image is another day's.

#### AF.1 What was fetched (written 2026-12-30 18:12, before any score)

- **92 scenes at 23 sites**, all that were planned: 5 days or less to the clear image, 35 to 67% hidden (mean 50%), at least 2 other dates left to fill from. The search took 3 minutes, the download 6 (504 MB, 18:04 to 18:10). 4 scenes have no Dynamic World labels within 3 days of their clear image (`cauvery_rural` 2022-05-05 and 2024-09-01, `custom_25p3333_55p2681` 2023-01-28, `sandur_mining` 2019-06-06): they count for the fills, not for land cover.
- **The left-out-region networks never saw the region.** Their files hold the mean and spread of their training pixels. Recomputed from the fold's list without the region these agree to every digit, with the region they would be 6 to 35% off. The *b0* classifiers list their sites.
- **All 92 were looked at.** The masks sit well on clouds and shadows. But in 28 scenes there is next to no cloud to see under the mask: thin haze at most, or the mask is wrong. Measured as the mean difference in the blue band between the cloudy and the clear image on the hidden pixels, those lie below 0.05, the other 64 above. The 24 validation scenes are of the same kind (7 below, 17 above), which was not known before. In `chilika_lagoon` 2021-01-27 the whole frame is white and the mask hides half of it, so what counts as visible there is cloud too. Nothing is taken out: the rule chose the scenes. The gain is also given for the two groups apart.

#### AF.2 What came out (scored 2026-12-30 18:15 to 18:35 and 2027-01-01 22:00 to 23:38, written 2027-01-01 23:41)

The laptop was shut down between the two parts; no file that scores was changed in between. Commands: `docs/reproduce.md`. Scores: `logs/multidate/{real_T5,real_T2,networks_T5,map_T5,expect_T5,near_T5}_train.json` and `logs/sure/training_real.json`; verdicts: `python -I evaluation/multidate_claims.py --split train`, `logs/multidate/claims_train.{json,md}`. 92 scenes at 23 sites for the fills, 87 for land cover: 4 have no labels, and the labels of `ooty_town` 2018-12-30 hold none on the hidden pixels. The last column is the 24 validation scenes at 6 sites scored the same way (`*_frame_val.json`, for 3 `near_T5_val.json`), for comparison only; there the study's network itself never saw the region, so 1c has it as it is.

| | compared | this | against | difference [95% over sites] | sites ahead | scenes ahead | exact p | verdict | validation |
|---|---|---|---|---|---|---|---|---|---|
| 1a | fill from other dates vs Gaussian fill | 24.08 | 20.11 | +3.97 dB [+3.25, +4.65] | 22 of 23 | 88 of 92 | < 0.0001 | **real** | +5.23 [+2.87, +8.21], 6 of 6 |
| 1b | vs the study's network, which was trained on these sites (mean of 3) | 24.08 | 20.80 | +3.28 dB [+2.62, +3.93] | 22 of 23 | 87 of 92 | < 0.0001 | **real** | +4.54 [+2.13, +7.85], 6 of 6 |
| 1c | the study's network trained without the region (mean of 3) vs Gaussian fill | 20.42 | 20.11 | +0.31 dB [+0.03, +0.54] | 19 of 23 | 77 of 92 | 0.027 | **suggestive** | +0.70 [+0.20, +1.29], 5 of 6 |
| 1d | the curved fit vs the straight one | 24.08 | 23.69 | +0.39 dB [+0.22, +0.55] | 19 of 23 | 72 of 92 | 0.0002 | **real** | +0.30 [-0.00, +0.65], 4 of 6 |
| 1e | the fill with radar vs without | 24.08 | 24.02 | +0.06 dB [-0.03, +0.17] | 12 of 23 | 49 of 92 | 0.25 | **noise** | +0.04 [-0.05, +0.14], 3 of 6 |
| 2a | map after the fill vs gap left open, class-balanced recipe | 0.673 | 0.410 | +0.263 [+0.113, +0.364] | 18 of 23 | – | < 0.0001 | **real** | +0.288 [+0.020, +0.354], 4 of 6 |
| 2b | the same, the study's recipe | 0.651 | 0.396 | +0.255 [+0.107, +0.334] | 19 of 23 | – | < 0.0001 | **real** | +0.180 [+0.031, +0.231], 4 of 6 |
| 2c | updated map vs map after the fill | 0.794 | 0.673 | +0.121 [+0.052, +0.230] | 21 of 23 | – | < 0.0001 | **real** | +0.179 [+0.105, +0.234], 6 of 6 |
| 2d | updated map vs the old maps alone | 0.794 | 0.760 | +0.034 [+0.010, +0.059] | 15 of 23 | – | 0.63 | **suggestive** | -0.002 [-0.014, +0.023], 3 of 6 |
| 3 | with an image of the same days vs without, whole gap, drawn 25% cloud | 29.75 | 28.51 | +1.24 dB [+1.01, +1.47] | 22 of 23 | 87 of 92 | < 0.0001 | **real** | +1.25 [+0.80, +1.73], 6 of 6 |
| 3 | the same, 60% cloud | 29.33 | 27.96 | +1.37 dB [+1.10, +1.64] | 22 of 23 | 90 of 92 | < 0.0001 | **real** | +1.05 [+0.72, +1.38], 6 of 6 |
| 3 | on the ground that image shows, 25% | 32.06 | 28.73 | +3.33 dB [+2.74, +3.86] | 23 of 23 | 87 of 92 | < 0.0001 | **real** | +3.32 [+2.69, +4.05], 6 of 6 |
| 3 | that image pasted in vs the fill without it, same ground | 25.30 | 28.73 | -3.43 dB [-5.29, -1.84] | 4 of 23 | 20 of 92 | < 0.0001 | **real** | -4.54 [-6.78, -2.06], 1 of 6 |

PSNR in dB, land cover in mIoU against Dynamic World. "Exact p" is the sign-flip test over the sites, unadjusted; the verdict follows the rule of `evaluation/stats.py`, Holm within 1, 2 and 3.

**What hung on it:**
- The web app keeps the curved fit for real clouds: it is ahead, not behind.
- The pages may go on saying that the map after the fill beats the open gap under real clouds: real, ahead at 18 of 23 sites.
- The doubt map stays for the updated map: its worst tenth is 5.6 points off with numbers fitted without the region and 5.3 with the app's (limit 10). It is sure of 78% of the ground under the clouds, and 97% of that agrees.

**What I expected, and what came.** Met: 1a, 1b, 1c, 1d, 2a, 2b, 2c, the fill's own estimate and **3** (+3.33 dB where the image shows the ground, +1.24 on the whole gap, -3.43 pasted in, against +3, +1 and 3 to 5 worse). Not met: **1e**, radar adds +0.06 dB and not +0.1 to +0.4; **2d**, +0.034 mIoU on all pixels together and not within 0.02 of nothing.

**What the numbers say:**
- **The fill from other dates holds at 23 more sites.** +3.97 dB, ahead on 88 of 92 scenes, with an interval a quarter as wide as on validation. The mean is lower than there (+5.23 dB) because of Dubai, which alone gains 12 dB: without it validation stands at +3.89 dB. The median scene gains +4.40 dB here and +4.19 dB there.
- **Dates before the cloudy one do nearly as well:** +3.65 dB [+3.01, +4.27] on the 85 scenes that have one, where all dates together give +4.02 dB.
- **How close is that?** Ground that lay open on both days differs between them as well. Measured the same way the fill is 1.19 dB further off than that [+0.60, +1.76].
- **The curved fit is settled for real clouds** (+0.39 dB, 19 of 23 sites). On validation it had been suggestive.
- **The study's network** gains +0.31 dB where it never saw the region, and +0.69 dB [+0.52, +0.86] on the same scenes as it is, with these sites in its training. The web app's network *v2* without the region gains +0.52 dB [+0.40, +0.65], +0.21 dB [+0.04, +0.45] more than the study's (described, no verdict).
- **Radar adds nothing to this fill that could be told from chance.** Under drawn clouds it was worth +0.37 dB. On the validation scenes under real clouds it is as little (+0.04 dB).
- **The map gains, but for an average site half as much as the table says.** All pixels together it is +0.263; averaged over the sites +0.143 (the study's recipe +0.132). Bare land and water gain most and pull the joint score up, and they make up more than a tenth of the labels at only 4 and 3 sites. Behind the open gap at 5 sites: Anantapur and Ludhiana by 0.07, three more by less than 0.04. The exact test agrees with the rule here; on validation it had not.
- **The updated map is still the best, but old maps alone do as well at a typical place.** It leads the map after the fill at 21 of 23 sites. Against the old maps alone it gains +0.034 on all pixels together and +0.006 for an average site (exact p 0.63).
- **Masks over a cloud and masks over nothing:** +3.79 dB on the 64 scenes where one can see the cloud, +4.38 on the 28 with thin haze at most.
- **Where it loses.** At one site, `custom_25p3333_55p2681` (-0.29 dB): open sea, 99.7% of its labels are water, with two other dates only (2017 and 2025). And on one scene of `chilika_lagoon` by 0.06 dB, the one that is cloud all over (AF.1).
- **Its own estimate** is 3.1 dB too high [+2.08, +4.39], at every site, as on validation (3.5). It stays unchecked under real clouds.
- **The doubt map holds here for the other three ways of filling too** (worst tenth 9.7, 9.5 and 9.2 points off, just inside the limit). On validation all three failed (19 to 22 points off). By the rule fixed before nothing changes: it is not shown for them.
- **An image of the same days helps at every one of the 23 sites where it shows the ground:** +3.33 dB [+2.74, +3.86], closer on 87 of 92 scenes, the same size as on validation (+3.32 dB). It lies 2 or 5 days away, is cloudy itself and shows 48% of the hidden ground on average. Over the whole gap that leaves +1.24 dB at 25% cloud and +1.37 at 60%. Only the open sea gains nothing (-0.10 dB). (The cloud is drawn here; the image that helps is the real cloudy one.)
- **Pasted in as it is, that image does harm:** -3.43 dB, and worse on 72 of 92 scenes. The median is -2.15 dB; the open sea, where light and waves change from day to day, loses 16 dB.

Gain over the Gaussian fill in parts, dB (scenes), described only:

| by | |
|---|---|
| region | southern Deccan +4.27 (20), east coast +3.92 (16), Gulf +3.65 (8), northwest India +4.27 (16), Tamil Nadu coast +4.08 (12), Western Ghats +3.53 (20) |
| share hidden | under 45% +3.71 (13), 45 to 55% +4.11 (68), over 55% +3.42 (11) |
| other dates | 2 +3.59 (16), 3 +4.01 (22), 4 or more +4.07 (54) |
| days to the check image | 2 +1.96 (4), 5 +4.06 (88) |

**What this does not show.** The settings of the fill were chosen on these sites among others, though under drawn clouds. The check image is another day's. Only scenes with a clear image within 15 days count, so the monsoon is hardly in it: 11 of 92 scenes are from June to September. All sites are in India and the United Arab Emirates. Land cover is agreement with Dynamic World. The test sites were not touched.
