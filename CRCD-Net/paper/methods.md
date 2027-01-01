# Methods (draft, written from the code)

> Val and out-of-region (LORO) numbers filled on 2026-11-27 from `docs/claims.md` (every claim, with its no-Dubai version).
> Test numbers come from the one signed-off Phase 5 run (2026-12-02): section 6 and `docs/claims.md` section P.
> Numbers that describe the **setup** (band lists, window sizes, loss weights) are taken from the code, and
> the file is named so they can be re-checked. Citation keys refer to `paper/references.md` (Verified only).

## 1. Data

**Areas and dates.** 38 areas of interest (AOIs) in India and the UAE, chosen to cover all five classes
(urban growth, mining, forest, cropland, desert, coast, reservoirs). Each AOI has several dates (usually 4,
spanning 2016–2024). Pulled by `gee_data_collection.py` and `pull_training_aois.py`, and validated by
`validate_export.py` before anything reads them (`local_preprocessing.build_date_stack`).

**Sentinel-2** [Drusch2012] (`gee_data_collection.build_s2_composite`). `COPERNICUS/S2_SR_HARMONIZED`, bands
B2, B3, B4, B8, scenes with `CLOUDY_PIXEL_PERCENTAGE < 40`. Clouds are masked where the S2 cloud probability
is ≥ 40, and shadows (SCL 3) and cirrus (SCL 10) are masked too. Reflectance is scaled by 1/10000, and the
image is a median composite over ±45 days around the target date.

**Sentinel-1** [Torres2012] (`build_s1_composite`). `COPERNICUS/S1_GRD`, IW mode, VV + VH, a single orbit
pass, median composite over the same window, then a 7×7 focal-mean speckle filter in linear units, converted
back to dB.

**Grid.** S1 and S2 are both reprojected onto one AOI-specific UTM grid at 10 m and exported as GeoTIFFs
(`DATA_CONTRACT.md`): S1 `(H, W, 2)` dB, S2 `(H, W, 4)` reflectance, `NODATA = -9999`. The export gate
rejects CRS or grid mismatches, more than 60 % nodata, NaNs inside valid pixels, and constant bands.

**Labels: Dynamic World** [Brown2022] (`semantics/dw_labels.py`, `land_cover.build_dw_snapshot`). For each
scene, the Dynamic World image nearest the target date is used (no compositing), skipping candidates with less
than half the AOI covered. Its 9 class probabilities are stored as `uint8 = round(200·p)` and resampled with
nearest neighbour onto the exact S2 grid. They are merged into 5 classes by **summing** probabilities:

| CRCD-Net class | Dynamic World classes |
|---|---|
| Forest | trees, shrub_and_scrub |
| Agriculture | grass, crops, flooded_vegetation |
| Urban | built |
| Bare Land | bare, snow_and_ice |
| Water | water |

The label is the merged argmax. A pixel is ignored (255) where Dynamic World has no data, the S1/S2 pair is
invalid, or the top merged probability is below 0.5. These are **weak labels from a pretrained model**, not
ground truth [Schmitt2020, Venter2022].

**Splits** (`evaluation/splits.json`, v2, frozen). Split by whole AOI, never by patch. 25 train, 6 val and
7 test AOIs. Every split contains all five classes. The test split was used once, in the signed-off
Phase 5 run (2026-12-02). Scene counts (by file name): train 92, val 24, test 26. The P2 training set is 21 train AOIs (77 scenes
loaded) after removing the 4-AOI selection slice (14 scenes).

**Normalisation.** Per-band mean and standard deviation over the valid **train** pixels, frozen into every
checkpoint (`fusion/train_fusion.compute_norm_stats`). Never per-image statistics: those would make the same
ground look different on two dates and create fake change downstream.

## 2. Task: mask-and-reconstruct gap filling

There is no ground-truth "fused image". Instead, a synthetic cloud mask `hide` is drawn over a cloud-free
scene, and a model must reconstruct the true optical pixels under it from SAR plus the visible optical
(`fusion/train_fusion.py`). The reference is real data, and the only information in the hidden region is the
SAR and the surrounding context.

**Synthetic clouds.** `random_hide_mask` is a union of random rectangles (sides between 1/8 and 1/2 of the
patch) until a target fraction is covered (10–40 % in training). The U-Net and Stage A trainers also use
smooth "blob" clouds, mixed 50/50 with rectangles (`fusion/train_unet.blob_hide_mask`, `--clouds mix`).
Evaluation uses rectangles at four cover levels: 10, 25 (headline), 30 and 60 % (`fusion/eval_fusion.LEVELS`,
`level_mask`), with the seed fixed by the cover level and the scene's position in the evaluated list. Every method
scored on the same list sees identical masks, so comparisons are paired. **A level is the least a mask hides**, since whole
rectangles are laid until it is passed: on the 24 validation scenes the four levels hide 16.0, 30.0, 35.2 and 61.8 % on
average (the 25 % level between 25 and 34 %). The 24 real cloudy scenes of a later check (`docs/claims.md` section R) hide
47.0 % (28–52 %), the 92 at training AOIs (section AA) 49.8 %.

**Network input** (`build_example`). SAR (2 channels, z-scored) and a 9-channel optical tensor: 4 z-scored
bands with hidden or nodata pixels set to 0, a validity channel, and a **context prior**. The prior is the
Gaussian fill below, z-scored. It is needed because a small network's receptive field (about 13 px for
CRCDNet) is far smaller than a cloud. **Output:** 4 bands in [0, 1] via a sigmoid, multiplied by 0.5 to give
reflectance.

## 3. Methods compared

### 3.1 Gaussian fill (baseline, no SAR)
`fusion.train_fusion._gaussian_fill`: normalised convolution of the visible optical with a Gaussian of σ = 12
px, `fill_c = G*(vis·x_c) / G*vis`. Where the weight falls below 1e-3, the scene's visible mean is used. It is
a strong, purely spatial reconstruction [Shen2015]. A **mean fill** (the visible scene mean) is reported as a
floor.

### 3.2 Trained SAR–optical fusion fill
Three families share the input/output contract above and are loaded by `fusion.eval_fusion.load_fusion_model`:

- **CRCDNet** (`fusion/deep_model.py`, trainer `fusion/train_fusion.py`): two-branch CNN with spatial and
  channel gating (squeeze-and-excitation style [Hu2018]), feature width 64. Loss: L1 on hidden pixels +
  0.2 × L1 on visible pixels + 0.1 × gradient L1 on hidden pixels. Adam, lr 1e-3 with cosine decay, batch 8,
  patch 96, 2000 iterations, rot90/flip augmentation, early stopping on selection PSNR.
- **Dual-encoder U-Net** (`fusion/unet_model.py`, `fusion/train_unet.py`) [Ronneberger2015]: separate SAR and
  optical encoders (depth 2–4, base width 24) fused per level by concatenation and a 1×1 conv, plus a dilated
  bottleneck (dilations 2 and 4; receptive field about 150 px at depth 4). Its output is **residual on the
  context prior** in logit space, with a zero-initialised head, so training starts exactly at the Gaussian
  fill. The loss adds 0.2 × (1 − SSIM) [Wang2004] on hidden pixels to the CRCDNet loss, with a
  "cloud-mask-aware" option (losses over hidden or visible pixels instead of uniform). lr 2e-3, patch 128,
  1500 iterations. `use_sar=False` builds the same network without a SAR encoder: the fair optical-only
  ablation, trained without SAR rather than with SAR zeroed at test time.
- **FlexFusionNet** (Stage A, `fusion/flex_model.py`, `fusion/train_flex.py`, `program/stage_a.py`): depth
  {3, 4, 5} × base width {32, 48, 64} × fusion point {early; mid, late, cross-attention × separate or shared
  SAR branch} = 63 architectures, all residual on the prior. Loss presets: L1, + SSIM, + SAM, each with and
  without mask awareness. An optional **residual-refinement head** (our new component) iterates a small,
  SAR-conditioned, full-resolution CNN that adds logit corrections to the first prediction, aimed at
  over-smoothing. Search: successive halving ranked on the selection slice only (see Protocol and statistics). Rung 0 runs 63
  configs × 150 iterations, rung 1 the top 25 % × 600, a loss sweep on the top 3 architectures, and rung 2 the
  top 3 × 3 seeds × 1500, plus the refinement head on the winner.
  - **Winner:** depth 5, width 64, early fusion, L1 + SSIM loss, refinement head (66.8 M parameters), chosen by
    mean selection-slice PSNR over 3 seeds.
  - The 4 rung-2 configurations span 0.087 dB on the selection slice, under the 0.10 dB minimum meaningful
    difference, so the choice is a tie. The refinement head adds +0.035 dB (noise).

In every fill pipeline the fill is pasted into the hidden pixels only: `s2' = where(hidden, fill, s2)`.

### 3.3 Land-cover classifier (shared by every pipeline)
`semantics/train_classifier.py`: a 3-level U-Net (base 24) on 7 input channels: S1 z-scores (2), S2 z-scores
× optical validity (4), and the validity channel (1). The model is trained on Dynamic World weak labels with
class-weighted cross-entropy (inverse square-root frequency by default; focal loss optional), patch 96,
batch 8, lr 2e-3, 3000 iterations. On half of the patches, a random 20–70 % of the optical is hidden
(validity 0, values 0), so **the same checkpoint** learns to classify with missing optical, falling back on
SAR. Stage B options (class-balanced sampling, stacked-date and temporal-feature models, fine-tuning on fills,
selection metric) are opt-in.
  - **The reference classifier stays c01**, the default recipe above (3 seeds).
  - No Stage B variant dominates. Multi-date input helps under cloud, but it assumes clear other dates, and
    its no-Dubai gain is only suggestive. Fine-tuning on fills makes the classifier depend on the fill.
  - The variants are reported as ablations (see Results).

### 3.4 The pipelines (`evaluation/landcover_benchmark.py`)
| pipeline | optical seen by the classifier |
|---|---|
| Gaussian fill + classifier | hidden pixels replaced by the Gaussian fill, marked valid |
| fusion fill + classifier | hidden pixels replaced by the fusion fill, marked valid |
| **cloud-aware classifier (no fill)** | cloudy optical, hidden pixels marked **invalid** (`vis_opt = ~cloud`), plus SAR |
| true optical + classifier | the real cloud-free optical: an upper bound, not a pipeline |

The classifier weights are identical in every row, so the rows differ only in whether, and how, a
reconstruction step runs first. A rule-based spectral classifier (`semantics/land_cover_classifier.py`) is
also scored on the fills, as a check that does not depend on the trained classifier. Seed replicates of a
fusion or classifier config are grouped (mean ± sd over seeds). The dashboard's **Method Comparison** page
runs the same three pipelines on one train or val scene (`dashboard/methods.py`).

### 3.5 Change detection
`evaluation/change_benchmark.py` (Stage C). Per-date land-cover maps from each pipeline are compared across
dates (post-classification comparison [Singh1989]), with multi-date persistence filtering (`provenance/`).
- Inputs: 24 val date pairs (first→last and consecutive), with synthetic cloud on the later date or on both.
- Each pipeline is scored with argmax maps and with change thresholds calibrated on the selection slice.
- Two bi-temporal change heads (`semantics/train_change.py`) are trained on top of frozen classifiers.
Evaluation is against Dynamic World's own change per change type (precision, recall, F1), plus the
held-out "known stories" (`semantics/story_check.py`).

## 4. Metrics

All metrics are computed on **hidden pixels** (the synthetic cloud ∩ valid) unless stated otherwise.

- **Reconstruction:** PSNR with data range 0.5 reflectance (fills clipped to [0, 0.5]), SSIM [Wang2004]
  (scikit-image, channel axis, data range 0.5), RMSE, and spectral angle (SAM, degrees). **Composite SSIM**, used in every SSIM claim, is the same
  SSIM after the fill is pasted into the true scene, so the windows at the cloud edge judge only the prediction
  and not what a method outputs on visible pixels (`fusion.eval_fusion.ssim_composite`). The per-scene values
  are averaged. They are also stratified by the Dynamic World class of the hidden pixel and by AOI
  (`fusion/eval_fusion.py`).
- **Land cover:** confusion matrix against Dynamic World labels (rows = label), pooled over scenes. The
  per-class IoU is TP/(TP+FP+FN), and mIoU is the mean over the classes **present in the labels**
  (`fusion.eval_fusion.miou`). Hidden pixels give the headline; the whole scene is also reported.
- **Change:** per change type (urban gain, forest loss, water change), precision, recall and F1 against
  Dynamic World change, from pooled per-pair confusion counts, on hidden pixels and the whole scene. Also
  reported: the predicted / DW change-area ratio, and average precision from score histograms. Minimum
  meaningful F1 difference 0.02, fixed before any Stage C result.

## 5. Protocol and statistics

**Protocols** (`fusion/protocol.py`). P1 (exploratory runs e01–e06): train on the train split, pick
checkpoints on val, report val. **P2** (all final runs): a fixed selection slice of 4 train AOIs
(`evaluation/fusion_selection.json`) is held out from training and used for every checkpoint, configuration
and architecture choice. Val is scored **once, post hoc**, per checkpoint. Test is used once, in Phase 5,
after sign-off.

**Leave-one-region-out (LORO) folds** (`evaluation/loro.py`, Stage D). The 31 train + val AOIs are grouped into 6
regions of 3–7 AOIs by physiography: gulf (Dubai), northwest (Thar and Punjab), east_coast, deccan_south,
western_ghats and tn_coast. Any two AOIs within 10 km of each other share a region, which also removes the train/val
overlap around Dubai. The test AOIs are in no fold. For each fold, a fusion model (the Stage A winner's
configuration, 1500 iterations, seed 0) and a land-cover classifier (default recipe, seed 0) are trained on the
other five regions. Checkpoints are chosen on the fold's own 4-AOI selection slice (P2 per fold), so each model fits
20–24 AOIs. Each model is scored once on the held-out region at the same cloud levels as val, with masks from the
same generator. Because the seed follows a scene's position in the evaluated list, a val scene gets a different mask
in its fold, so LORO and val are compared on identical pixels only post hoc (`docs/claims.md` section Q). Post hoc,
fusion seeds 1 and 2 were trained for every fold with the same recipe (section Q.2).

**Paired comparisons** (`evaluation/stats.py`). For methods A and B on the same scenes and masks, we bootstrap
the mean per-scene difference (scalar metrics). For confusion-matrix metrics, we bootstrap the difference of
the metric recomputed on the resampled, pooled matrices. Resampling is done (a) over scenes and (b) over
whole AOIs (cluster bootstrap) [Efron1993]. It uses 10,000 resamples, fixed seed 0, percentile 95 % CIs, and
two-sided percentile-inversion p-values. Over the claims reported together in one table, p-values are
Holm-adjusted [Holm1979], with Benjamini–Hochberg [Benjamini1995] optional. Effect sizes are the mean
difference with CI, paired d_z = mean/sd of the differences [Lakens2013], and the fraction of scenes and of
AOIs that improve. An exact AOI-level sign-flip permutation test is reported next to each claim, because the
cluster bootstrap is anti-conservative with this few clusters [Cameron2008].

**"Real vs noise" rule** (fixed before Stage E; the minimum meaningful differences were accepted on 2026-12-01, before Phase 5, and
frozen in `docs/final_protocol.md`). A
difference is **real** if (1) the Holm-adjusted AOI-cluster p < 0.05, (2) |difference| ≥ a minimum meaningful
difference (PSNR 0.10 dB, SSIM and composite SSIM 0.005, RMSE 0.001, SAM 0.25°, mIoU or IoU 0.01), and (3) the sign agrees in
≥ 2/3 of AOIs. If (1) and (3) hold but (2) fails, the difference is **negligible**. A per-class claim needs the
class in ≥ 3 AOIs with ≥ 500 labelled pixels each; otherwise it is **insufficient**, which is the case for
val Bare Land. Otherwise the difference is **suggestive** if any unadjusted p < 0.05, and **noise** if not.

**Compute.** One laptop CPU (no GPU), so all models are small.
- About 75 h of job wall time up to Phase 5 and 2.7 h for the Phase 5 test run (`logs/program/status.tsv`);
  the post-hoc LORO checks (`docs/claims.md` sections Q and Q.2) add about 1 h of inference and about 6 h for 5
  extra LORO fusion models, then 7 more (seed 2 for all six folds, seed 1 for tn_coast) at about 2.1 h each when
  two ran at a time.
- One Stage A rung-2 run (66.8 M parameters, 1500 iterations) takes about 1.2 h; one classifier (1.1 M
  parameters, 3000 iterations) takes 0.17–0.23 h.
- Fusion evals take 4–6 min each on 24 val scenes.

## 6. Results (25 % cloud, hidden pixels; val and LORO first, then test)

| claim | metric | value | AOI 95 % CI | verdict | out of region (LORO) |
|---|---|---|---|---|---|
| Stage A fusion vs Gaussian fill (seeds 0 / 1 / 2) | PSNR (dB) | +0.67 / +0.72 / +0.68 | s0 [+0.32, +1.23] | real ×3 | +0.19, suggestive (negative in 2/6 regions); post hoc, LORO seeds 1 / 2: +0.17 noise / +0.29 suggestive |
| Stage A fusion vs Gaussian fill | composite SSIM | +0.020 / +0.017 / +0.018 | s0 [+0.015, +0.025] | real ×3 | +0.013, real (post hoc, LORO seeds 1 / 2: suggestive / real) |
| Stage A fusion vs P2 CRCDNet (s0 vs s0) | PSNR (dB) | +0.36 | [+0.08, +0.72] | real | – |
| fusion + clf vs Gaussian + clf (Stage A fill, c01 s0) | mIoU vs DW | +0.052 / +0.064 / +0.061 | s1 [+0.024, +0.086] | suggestive / real / suggestive | −0.007, noise |
| no-fill clf vs Gaussian + clf (c01 × 3; P2 CRCDNet fill) | mIoU vs DW | +0.044 | [−0.037, +0.123] | noise | −0.047, noise |
| no-fill clf vs fusion + clf (same) | mIoU vs DW | +0.020 | [−0.052, +0.115] | noise | – |
| SAR ablation: U-Net with SAR vs Gaussian / without SAR vs Gaussian | PSNR (dB) | +0.38 / +0.08 | [+0.15, +0.74] / [−0.17, +0.28] | real / noise | – |
| refinement head vs plain head (s0) | PSNR (dB) | +0.035 | [−0.048, +0.120] | noise | – |
| SAR missing at inference, no-fill clf | mIoU vs DW | −0.326 | [−0.347, −0.183] | real | – |
| cloud cost: no-fill vs true optical (val: c01 s0, a weak seed on true optical) | mIoU vs DW | −0.153 (val) | – | – | −0.269, real |

Every row, its no-Dubai version and the change-detection claims are in `docs/claims.md`.

**Test (Phase 5: 7 AOIs, 26 scenes, run once after sign-off on 2026-12-02; `docs/claims.md` section P).**
9 of 11 pre-registered predictions pass. "Without overlap" drops `custom_25p2986_55p3123`, the test AOI inside val Dubai.
A second overlap was found after Phase 5: `bailadila_mining_test` contains val `custom_18p6600_81p2000` (2 shared dates).
Without both, post hoc, 8 of 11 pass (T9 becomes suggestive); see `docs/claims.md` section P.1.

| claim | metric | test | AOI 95 % CI | verdict | without overlap | prediction |
|---|---|---|---|---|---|---|
| Stage A fusion vs Gaussian fill (s0 / s1 / s2) | PSNR (dB) | +0.78 / +0.68 / +0.72 | s0 [+0.33, +1.40] | real ×3 | +0.85 / +0.74 / +0.75, real ×3 | pass |
| same | composite SSIM | +0.022 / +0.017 / +0.019 | s0 [+0.016, +0.029] | real ×3 | real ×3 | pass |
| Stage A vs P2 CRCDNet (s0 vs s0) | PSNR (dB) | +0.38 | [+0.13, +0.69] | real | +0.39, real | pass |
| U-Net with SAR / without SAR vs Gaussian fill | PSNR (dB) | +0.48 / +0.20 | [+0.22, +0.86] / [+0.14, +0.26] | real / real | real / real | **fail** (without SAR predicted ~0) |
| fusion + clf vs Gaussian + clf (Stage A fill s0 / s1 / s2, c01 s0) | mIoU vs DW | +0.048 / +0.046 / +0.049 | s0 [+0.012, +0.120] | real / suggestive / real | real / suggestive / real | **fail** (predicted at most 1 real) |
| no-fill clf vs fusion + clf (c01 × 3; P2 CRCDNet fill) | mIoU vs DW | −0.050 | [−0.108, +0.033] | suggestive | −0.056, suggestive | pass (not real) |
| optical-only c02 vs c01, no fill | mIoU vs DW | −0.281 | [−0.309, −0.081] | real | suggestive | pass |
| stacked dates c07 vs c01, no fill | mIoU vs DW | +0.052 | [−0.006, +0.150] | suggestive | suggestive | pass (sign only) |
| c09 (tuned on fills): no fill vs its fill | mIoU vs DW | −0.165 | [−0.238, −0.059] | real | real | pass |
| change F1, Stage A fill vs Gaussian fill (12 claims) | F1 vs DW change | 11/12 positive, −0.010 to +0.037 | – | 0 real | 0 real | pass |
| SAR missing at inference: no-fill clf / fill | mIoU / PSNR | −0.356 / −0.89 dB | [−0.421, −0.149] / [−1.93, −0.19] | real / real | suggestive / real | pass |
