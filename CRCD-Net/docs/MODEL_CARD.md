# Model card: CRCD-Net models (SAR–optical fusion gap-fillers and land-cover classifiers)

> Built from `docs/proposals/model_card_template.md`. One card covers the whole model family because no single checkpoint is "shipped" yet.
> **Val and out-of-region (LORO) numbers filled on 2026-11-27**, from `logs/` via `evaluation/stats.py` (AOI-cluster 95 % CI and verdict), for the checkpoints frozen in `docs/final_protocol.md`. All claims with their no-Dubai versions are in `docs/claims.md`. **Test numbers filled on 2026-12-04 from the one Phase 5 run** (`results/`, `docs/claims.md` section P).
> When a checkpoint ships, copy the relevant sections into `docs/model_cards/<kind>_<id>.md`.

The study's fill network as a picture: [architecture.png](architecture.png).

The web app also uses two parts that came after the study and have no trained weights of their own: the **multi-date fill** and the **updated map**. They are described in section 10; sections 1 to 8 are about the study's models.

## 1. Identity
| field | fusion gap-fillers | land-cover classifiers |
|---|---|---|
| model type | **CRCDNet** (`fusion/deep_model.py`: two-branch SAR/optical encoders with spatial–channel gating; residual over a Gaussian-fill context prior)<br>**DualEncoderUNet** (`fusion/unet_model.py`: separate SAR and optical U-Net encoders, per-level merge, dilated bottleneck, zero-initialised residual head over the Gaussian prior)<br>**FlexFusionNet** (`fusion/flex_model.py`: depth {3,4,5} × width {32,48,64} × fusion {early, mid, late, xattn} × SAR branch {separate, shared} = 63 configs, optional residual-refinement head) | **SmallUNet** (`semantics/train_classifier.build_model`: 3-level U-Net, base width 24)<br>Variants: c01 SAR+optical, c02 optical-only, c03 focal loss, c04 temporal context (+4 ch), c05 story hold-out, c06 class-balanced sampling, c07 stacked dates (+7 ch per date), c08/c09 fine-tuned on Gaussian / fusion fills<br>Change heads `cc01`/`cc05` (`semantics/train_change.py`: frozen base classifier + bi-temporal head) |
| inputs | S1 VV/VH (dB) + S2 B2/B3/B4/B8 with hidden pixels, cloud mask, Gaussian context prior (9 optical-side channels) | S2 B2/B3/B4/B8 + S1 VV/VH + optical-validity mask (7 ch) [+ temporal / stacked channels] |
| output | the 4 S2 bands, reconstructed under the mask | 5 classes: Forest, Agriculture, Urban, Bare Land, Water |
| checkpoints | `fusion/weights/exp/p2_crcdnet_s{0..3}.pt`, `p2_unet_*_s0.pt`, `fusion/weights/stageA/r2_*.pt` | `semantics/weights/exp/c0*_p2_*_s{0,1,2}.pt`; P1 reference `semantics/weights/classifier_dw.pt` |
| sha256 / parameters | Stage A winner 66.8 M params; sha256 of every frozen checkpoint in `docs/final_protocol.sha256` | c01 1.10 M params; sha256 in `docs/final_protocol.sha256` |
| code version | frozen state committed as `e814b46d` (branch `helper/dashboard-docs`, 2026-12-01 23:40) before the Phase 5 run; Phase 5 results committed as `44031253` (2026-12-05) | same |
| training command | exact argv in `program/jobs.jsonl` (job id = run name) | same |
| config | `ck["config"]` inside each checkpoint | same |
| seeds | CRCDNet 0–3; Stage A rung 2: 3 seeds per (arch, loss) | 3 seeds (0–2) per arm |
| protocol | P2 (section 5) | P2 |
| training time / hardware | Stage A winner: 1.21–1.22 h per seed (rung 2, 1500 it), from `logs/program/status.tsv`, on an Intel Core Ultra 9 185H, CPU only (`docs/environment.md`) | c01: 0.17–0.23 h per seed |
| date | 2026-11-26 (Stage A rung 2) | 2026-11-25 (Stage B seeds) |

## 2. Intended use
- **Fusion:** fill cloud gaps in Sentinel-2 B2/B3/B4/B8 (10 m) using co-registered Sentinel-1 VV/VH, before land-cover classification.
  - Intended for AOIs like the training AOIs: India and the UAE, dry-season ±45-day composites.
  - It also gains at places nobody picked: +0.53 dB [+0.41, +0.66] over the Gaussian fill at 100 squares drawn by lot in South Asia and Arabia, half of the 200 images from April to November (real; post hoc 2026-12-30, `docs/claims.md` Y1). Every region of the study is in training there; what is left when a whole region is missing from it is the out-of-region column in section 5.
  - It is a research baseline for "does SAR help gap filling, and does better filling help land cover".
- **Classifier:** 5-class land cover from S1 + S2 and an optical-validity mask.
  - It is designed to degrade gracefully when optical pixels are missing, by falling back on SAR.
  - The same c01 checkpoint fed the cloud mask is the "no-fill, cloud-aware" pipeline.
- **Change:** class-transition maps (urban gain, forest loss, water change) between two dates. They are compared with Dynamic World change.
- Inputs must follow `DATA_CONTRACT.md` and be normalised with the statistics **stored in the checkpoint**.

## 3. Out of scope / do not use for
- **Accuracy claims against ground truth.** Labels and targets are Dynamic World, a pretrained model (section 6).
- **Real-cloud products, only lightly checked.** The main evaluation uses synthetic masks on cloud-free scenes. Two post hoc checks used real clouds. On 24 scenes of the 6 val AOIs (claims R) the gain over the Gaussian fill held, at +0.66 to +0.72 dB, but absolute PSNR dropped by about 2.3 dB. On 92 scenes of 23 train AOIs (claims AA) networks trained without the region gain +0.31 dB [+0.03, +0.54], suggestive; the study's own networks, which were trained on those AOIs, +0.69 dB [+0.52, +0.86] (described). Test was not checked.
- **Filling without a current radar image.** With the current Sentinel-1 image missing (zeroed), the final fill ends −0.15 / +0.05 / +0.05 dB against the Gaussian fill for seeds 0 / 1 / 2 (noise for every seed; 24 val scenes, 6 AOIs, post hoc 2026-12-21, `logs/postP5/stats/stress_fill_stagea_s<N>.json`). Its whole gain needs the radar: where there is none near the date, the Gaussian fill is as good. A post-hoc candidate trained with radar dropout (v2: 3000 iterations, current radar zeroed for 20 % of training patches; `docs/claims.md` section S) stays above the Gaussian fill there on val, +0.29 / +0.25 / +0.16 dB for seeds 0 / 1 / 2 (real / suggestive / suggestive; seed 2 trained after the decision, descriptive), and above the Stage A model by +0.44 / +0.20 / +0.11 dB (real for seed 0 only). It was never scored on test, and with the radar present it is no clearer an improvement (+0.17 real / +0.03 noise / +0.16 suggestive on val; −0.04 noise / +0.03 negligible / +0.10 noise on real clouds, dB against the Stage A model). Out of region (LORO): +0.13 dB [−0.08, +0.39] (suggestive) and −0.03 dB [−0.11, +0.09] (noise) against the Stage A recipe for seeds 0 / 1, mean +0.05 dB; a third seed after the decision gives +0.07 dB [−0.09, +0.29] (noise), and three seeds against three +0.05 dB [−0.05, +0.23] (noise). Most of that comes from one desert site (`thar_dunes`; +0.02 dB without it). Held out, both recipes are far below the Gaussian fill on those dunes (v2 −1.8 dB, Stage A −2.9 dB), so neither should be used on dunes it was not trained on. By the rule fixed beforehand (mean of seeds 0 and 1 ≥ −0.10 dB) it was kept, and since 2026-12-28 it is the web app's default fill (`fusion/weights/postP5/m3_long3k_sardrop_s0.pt`). That is a post-hoc model with no test score: every number in this card is the Stage A winner's, which stays the Streamlit dashboard's default and is in the web app's picker.
- Other sensors, resolutions or band sets. Regions or seasons far from training: monsoon scenes, snow, high latitudes, other continents.
- Any decision with legal, enforcement, land-rights or financial consequences.

## 4. Training data
| field | value |
|---|---|
| source | Google Earth Engine: Sentinel-2 L2A (`COPERNICUS/S2_SR_HARMONIZED` with `S2_CLOUD_PROBABILITY`), Sentinel-1 GRD IW, Dynamic World V1. Details in `docs/DATA_CARD.md`. |
| AOIs | split v2 (`evaluation/splits.json`): 25 train / 6 val / 7 test AOIs, 38 in total |
| P2 training set | 21 train AOIs (77 scenes): train minus the selection slice `evaluation/fusion_selection.json` (godavari_delta, kolar_town, jaisalmer_desert_town, custom_25p1181_55p1333; 14 scenes) |
| inputs | S2: ±45-day median composite, `CLOUDY_PIXEL_PERCENTAGE` < 40, s2cloudless probability + SCL shadow/cirrus masked. S1: IW median, 7×7 focal-mean speckle filter. Both on one UTM 10 m grid. |
| labels (classifier) | Dynamic World, nearest scene with coverage; 9 → 5 classes by **summed** probability; ignore if the merged top probability < 0.5 (`semantics/dw_labels.py`) |
| targets (fusion) | the real cloud-free optical under synthetic masks (rectangles, plus blobs for mixed clouds) |
| budget | CRCDNet 2000 it (batch 8, patch 96); U-Net 1500 it (patch 128); classifier 3000 it (patch 96); Stage A rungs 150 / 600 / 1500 it |
| class balance | P2 training set (21 AOIs, 9.73 M labelled px), DW fractions F / A / U / B / W = 0.30 / 0.17 / 0.37 / 0.07 / 0.09 (`evaluation/folds/aoi_meta.json`) |

## 5. Evaluation protocol
- **P1 (exploratory, e01–e06; superseded):** checkpoints were selected on val, then reported on val, so val is optimistic. These numbers are shown only as history.
- **P2 (all reported numbers):** checkpoints and configurations are selected on the 4-AOI **selection slice** carved from train. Val (6 AOIs, 24 scenes) is scored **once**, post hoc, per checkpoint. Val is never used for selection.
- **Synthetic clouds:** cloud-free scenes are masked at hidden fractions of 10 / 25 (headline) / 30 / 60 %, with fixed seeds per scene. Reconstruction is scored on hidden pixels only (`data_range` 0.5 reflectance).
- **Baselines in every table:** `gaussian_fill_no_sar` (a strong spatial baseline), `mean_fill`, and the classifier's own cloud handling.
- **Statistics:** scene- and AOI-level paired bootstrap, Holm/BH correction across claim families, and a "real vs noise" rule (`evaluation/stats.py`).
  - With 6 val AOIs, the exact sign-flip p-value is at least 2/64.
- **Robustness (Stage D):**
  - leave-one-region-out CV (6 regions);
  - stress tests: cloud 10–90 %, SAR noise 0.5–3 dB, missing SAR, date mismatch;
  - seed-ensemble uncertainty vs error.
- **Test (7 AOIs):** used once, in Phase 5 (2026-12-02), with the checkpoints and seeds fixed in `docs/final_protocol.md`. Results in section 5.

**Fusion** (hidden pixels, val, headline 25 %, the least a mask hides: 30 % on average; Stage A winner, 3 seeds, mean ± std; diff = mean per-scene difference for seeds 0 / 1 / 2):

| metric | Stage A winner | Gaussian fill | diff (s0 AOI 95 % CI) | verdict | out of region (LORO) |
|---|---|---|---|---|---|
| PSNR (dB) | 21.64 ± 0.03 | 20.95 | +0.67 / +0.72 / +0.68 ([+0.32, +1.23]) | real ×3 (without Dubai: real ×3) | +0.19 pooled, suggestive; +0.12 ± 0.51 over folds |
| composite SSIM | 0.504 ± 0.002 | 0.486 | +0.020 / +0.017 / +0.018 ([+0.015, +0.025]) | real ×3 | +0.013, real |
| RMSE / SAM (deg) | 0.049 / 8.08 ± 0.19 | 0.052 / 8.43 | secondary (not in the claim family) | – | 0.042 / 7.09 |
| downstream mIoU vs DW (c01 s0) | 0.417 ± 0.006 | 0.358 | +0.052 / +0.064 / +0.061 (s1 [+0.024, +0.086]) | suggestive / real / suggestive | −0.007, noise |
| same, at 10 / 30 / 60 % | PSNR 21.79 / 21.38 / 20.64; mIoU 0.422 / 0.417 / 0.384 | 21.18 / 20.69 / 19.80; 0.350 / 0.373 / 0.338 | PSNR +0.61 / +0.68 / +0.84 | (strata, descriptive; the extra at 60 % comes from the empty frame around the exports, `experiments.md` section N) | |

At 25%, the no-fill cloud-aware classifier scores 0.441 and true optical 0.594 on the same pixels. Against P2 CRCDNet (s0 vs s0), the Stage A winner gains +0.36 dB (real).

**Classifier** (agreement with Dynamic World, val):
| setting | mIoU (mean ± std over seeds) | per-class IoU (F / A / U / B / W) | notes |
|---|---|---|---|
| clean optical (the hidden pixels, uncovered) | 0.647 ± 0.047 | 0.69 / 0.43 / 0.71 / 0.44 / 0.96 | c01, 3 seeds, 25 % mask |
| cloudy, no fill (cloud-aware) | 0.439 ± 0.003 | 0.42 / 0.29 / 0.57 / 0.25 / 0.68 | LORO: 0.381 ± 0.119 over folds (true optical 0.598 ± 0.160) |
| Gaussian-filled | 0.397 ± 0.034 | 0.51 / 0.21 / 0.32 / 0.27 / 0.67 | |
| fusion-filled (P2 CRCDNet, 4 fill seeds × 3) | 0.420 ± 0.013 | 0.52 / 0.20 / 0.34 / 0.32 / 0.71 | fusion vs Gaussian +0.023 (suggestive); no fill vs fusion +0.020 (noise) |
| calibration (ECE raw → per-pipeline temperature) | true 0.068 → 0.033; no fill 0.106 → 0.021; Gaussian 0.194 → 0.063; fusion 0.184 → 0.076 | | temperatures fitted on the selection slice |

The levers (Stage B, hidden mIoU at 25 %, no fill):
- SAR: optical-only c02 −0.253 (real);
- multi-date input: stacked dates c07 +0.199 (real; +0.109 suggestive without Dubai), temporal context c04 +0.192 (suggestive);
- classifiers fine-tuned on fills (c08/c09) lose 0.13 without the fill (real).

**Change** (hidden-pixel F1 vs DW change, val, 25 % cloud on the later date, c01 s0–s2 argmax), as true optical / no fill / Stage A fusion fill:
- urban gain 0.129 / 0.043 / 0.016;
- forest loss 0.203 / 0.133 / 0.184;
- water change 0.520 / 0.060 / 0.087.

The fusion fill beats the Gaussian fill by +0.01 to +0.03 F1 in 54 of 60 claims (none real; 10 real without Dubai). Predicted change area is ×1.1 to ×19 DW's under cloud, even with calibrated thresholds.

**Robustness** (`docs/stageD_results.md`):
- **LORO** (6 held-out regions):
  - fusion PSNR gain over the Gaussian fill +0.12 ± 0.51 dB over folds, negative in the two arid regions (seed 0; with three LORO seeds, post hoc, northwest is negative for every seed and gulf is −0.18 to +0.08, claims Q.2);
  - classifier no-fill gap to true optical 0.217 ± 0.103 mIoU.
- **Stress:**
  - missing current-date SAR: no-fill mIoU 0.441 → 0.116 and fill −0.82 dB (both real);
  - SAR noise σ ≤ 3 dB: harmless;
  - SAR 2–5 years off-date: −0.06 to −0.12 dB;
  - cloud 10–90 %: the fill keeps +0.42 to +0.89 dB.
- **Uncertainty:**
  - the fusion seed std flags the top-10 % errors with AUROC 0.86 (Spearman 0.52 with |error|);
  - classifier ensemble entropy AUROC 0.78 on clean pixels and 0.73 under cloud (no better than one model).

**Test (Phase 5: 7 AOIs, 26 scenes; run once on 2026-12-02 after sign-off; every row with CIs and without the AOI inside val Dubai in `docs/claims.md`, section P).** 9 of 11 pre-registered predictions pass; T4 and T5 fail.
- **Stage A fusion vs Gaussian fill:**
  - +0.78 / +0.68 / +0.72 dB PSNR (s0 AOI CI [+0.33, +1.40]) and +0.022 / +0.017 / +0.019 composite SSIM;
  - real for all 3 seeds, with and without the overlapping AOI.
  - vs P2 CRCDNet (s0 vs s0): +0.38 dB, real.
- **SAR ablation:** U-Net with SAR +0.48 dB, without SAR +0.20 dB (both real). T4 predicted ~0 without SAR, so it fails.
- **Land cover (c01, mIoU vs DW):**
  - Stage A fill vs Gaussian fill +0.046 to +0.049, real for 2 of 3 fusion seeds (T5 predicted at most 1, so it fails);
  - no fill vs P2 CRCDNet fill −0.050 (suggestive);
  - optical-only c02 vs c01 −0.281 (real);
  - stacked dates c07 vs c01 +0.052 (suggestive; val +0.199);
  - c09 without its fill −0.165 (real).
- **Change F1:** the Stage A fill beats the Gaussian fill in 11 of 12 claims; none is real.
- **Missing current SAR:** no-fill mIoU −0.356 and fill −0.89 dB (both real); the fill ends 0.11 dB below the Gaussian fill.
- **Post hoc (2026-12-29 and 30), val only, never on test:** a fill from other dates of the same place is +6.3 dB closer than the Stage A winner under drawn clouds and +4.5 dB under real ones (section 10, claims Z; +5.9 and +4.1 dB in its first version, claims U). It uses more information, so this is no comparison of models on equal terms.
- **Post hoc (2026-12-05), not pre-registered:** a second test AOI overlaps val (Bailadila, section 6). Without it the result is the same 9 of 11. Without both overlapping AOIs it is 8 of 11: T9 (c09 without its fill, −0.111) is suggestive with 5 AOIs (CI [−0.147, −0.013], Holm p 0.18). The T1 gains grow to +0.79 to +0.92 dB.

## 6. Limitations and caveats
- **Weak labels.** Every land-cover and change score is **agreement with Dynamic World**, a pretrained model, not accuracy against ground truth. A classifier can at best match DW plus add SAR robustness.
- **P1 val leak (small).** The exploratory runs e01–e06 were inspected on val before protocol P2 existed. The P2 ablation set and budget were fixed before any P2 result, but the choice of model families was made with val seen.
- **Synthetic clouds in every headline number.**
  - Masks are rectangles and blobs on cloud-free composites. There are no real cloud shadows, haze, thin cirrus or cloud-mask errors.
  - One post hoc real-cloud check on val (6 AOIs; claims R) keeps the fill gain (+0.66 to +0.72 dB). It loses to the Gaussian fill on three scenes, all in Dubai.
  - A shadow module was deliberately not built, because it could not be evaluated fairly.
- **6 val AOIs.**
  - AOI-cluster CIs are wide, and a family of two or more claims cannot pass Holm on exact sign-flip tests.
  - Bare Land on val is effectively one AOI (`dubai_islands_v2` holds ~99 % of val bare pixels).
- **Spatial overlap between splits (found 2026-11-24, verified from GeoTIFF header bounds):**
  - Train `custom_25p2900_55p3400`: 91 % of its footprint lies inside val `dubai_islands_v2`.
  - Train `custom_25p3333_55p2681`: 6 % lies inside it.
  - Test `custom_25p2986_55p3123` has the same centre as `dubai_islands_v2` (within 0.0001°) and lies entirely inside it. Its dates differ (2017 and 2022 vs 2016, 2018, 2020 and 2023), so it is the same ground but not the same pixels. Its footprint was decoded from its name and confirmed from its header after Phase 5.
  - Test `bailadila_mining_test` contains val `custom_18p6600_81p2000` wholly (the same centre; 14 % of the test footprint), and 2 of their 4 dates are identical. Found from the test headers on 2026-12-05, after Phase 5 (`results/test_meta.json`).
  - So the Dubai val and test results are **not geographically independent** of training or of each other. Report results with and without the Dubai AOIs. LORO keeps all four in one `gulf` fold.
  - Also: train `custom_11p0100_76p9505` and `custom_11p0104_76p9499` are 94 % the same footprint, i.e. one scene counted twice.
- **An empty frame around every scene:** the exports hold zeros a few pixels wide at their edges, which the study counts as ground (about 1.2 % of the val pixels). It does not make the headline gain, but it did make the gain look larger at 60 % cloud than at 25 % (`docs/DATA_CARD.md`, known issue 6).
- **One train scene with 89 % nodata:** `custom_11p0104_76p6499`, 2021-08-20. It fails `validate_export.py`'s 60 % gate but was used as exported.
- **The fill from other dates has limits of its own** (section 10): it needs other images of the place, and it can miss what changed.
- **Small CPU models.** The models are small and the budgets short. Stage A's short rungs favour fast learners, and the loss presets were swept on the top-3 architectures only.
- **Better reconstruction is not better land cover.** With an untuned classifier, the Stage A fill's +0.69 dB gives +0.05–0.06 mIoU on val (1 of 3 seeds real). That gain is noise out of region (−0.007) and, once the classifier is fine-tuned on fills, suggestive on all AOIs and noise without Dubai. No fill cannot be told apart from either fill on all AOIs (suggestive advantage without Dubai). **On test** the fill helps again (+0.046 to +0.049 mIoU, real for 2 of 3 seeds) and no fill trails both fills (suggestive), so the land-cover effect holds on val and test but not in held-out regions.
- **The LORO gain is smaller than val's.** On the **same 6 val AOIs**, LORO still gives +0.41 dB (val protocol +0.67 to +0.72); on the 25 train AOIs it gives +0.13. So of the ~0.50 dB drop, about 0.28 is same-AOI and 0.22 is the different AOI mix. One AOI, Nagarjuna Sagar (+1.86 → +0.59), makes up most of the same-AOI part; the other five average +0.45 (val) vs +0.37 (LORO). Dubai hardly changes (+0.30 → +0.27). **A post-hoc check on identical pixels (2026-12-05, `docs/claims.md` section Q) shows the same-AOI part is a model effect, not a mask effect:** on the 10 AOIs neither model trained on, this model beats the LORO fold models by +0.27 to +0.34 dB (real for seeds 0–2), while the masks change its gain by −0.11 to −0.02 dB (noise). Against a second LORO seed, trained later for the 5 folds that hold these AOIs, the margin is +0.23 to +0.30 dB, real for all 3 seeds (section Q.2). A third LORO seed for every fold (2026-12-09) came out about 0.2 dB better than the first two: averaged over the three LORO seeds the margin is +0.18 to +0.25 dB, real for all 3 seeds, so the model effect is about 0.2 dB. The LORO models fit as many AOIs (20–24 vs 21) but none from the held-out region. Expect val-sized gains in regions covered by training and LORO-sized gains (about +0.2 dB) in a new region. Models trained without a landscape type (forest, water or agriculture; post hoc, section Q.3) trail this model by about as much on 7 unseen AOIs (+0.38 dB, against +0.21 for the LORO models; their difference is noise; 3 seeds each since 2026-12-21), so a new landscape type likely costs as much as a new region; water may cost more (+0.39 dB beyond the LORO model, 3 AOIs, fragile). Only Dubai is near training data (3 km); the other five val AOIs are 61–259 km from the nearest train AOI. The earlier explanation "val AOIs neighbour training AOIs" was wrong.
- **Zeroed SAR breaks the no-fill pipeline** (0.441 → 0.116 mIoU). "SAR missing" sets SAR to the train mean, a scene-wide input unlike anything in training, so −0.82 dB likely overstates what SAR is worth (the U-Net trained without SAR gains 0.30 dB less than with it; on test 0.28 dB less, and without SAR it still gains +0.20 dB, real). The "85 %" and "static structure prior" readings are hypotheses, not results.

## 7. Ethical and environmental notes
- Land-cover maps can feed enforcement or land-rights decisions. Errors are not uniform across classes and regions, so do not use these models for such decisions without local validation.
- Data: Copernicus Sentinel data and Dynamic World, accessed via Google Earth Engine. Check their terms before redistributing derived products.
- Compute: about 75 h of job wall time on one laptop CPU (`logs/program/status.tsv`, 23–27 Nov; a few runs are inflated by laptop sleep). `python -I run_all.py --status` sums them. No GPU was used.

## 8. How to load
```python
from fusion.eval_fusion import load_fusion_model                     # fusion
model, ck = load_fusion_model("<path>.pt")
from semantics.trained_classifier import TrainedLandCoverClassifier  # classifier (7-channel recipes)
clf = TrainedLandCoverClassifier("<path>.pt")
from semantics.change_models import ClassifierModel, ChangeHeadModel  # any classifier / change head
```
The dashboard picks a model up via `CRCD_FUSION_CKPT` / `CRCD_CLASSIFIER_CKPT`, or the checkpoint selector on the Method Comparison page.

## 9. Changelog
| date | change |
|---|---|
| 2026-11-24 | first card (family level, numbers TODO); split-overlap and nodata findings added |
| 2026-12-05 | post hoc, train + val only: the LORO vs val gap is a model (training-coverage) effect, not a mask effect (`docs/claims.md` section Q) |
| 2026-11-27 | val and LORO numbers filled from Stages A–E (`docs/claims.md`); checkpoints frozen in `docs/final_protocol.md`; test still TODO |
| 2026-12-04 | test numbers filled from the one Phase 5 run (2026-12-02): 9 of 11 pre-registered predictions pass, T4 and T5 fail |
| 2026-12-05 | test split described after Phase 5 (class mix, overlaps, distances); a second test–val overlap (Bailadila) found; post-hoc results without it |
| 2026-12-21 | post hoc, val only: the final fill with the current radar missing, now for all 3 seeds (no better than the Gaussian fill); added to section 3 |
| 2026-12-21 | post hoc, val and LORO only: program M's v2 candidate (radar dropout) noted in section 3; its out-of-region check, which decides whether the web app uses it, was still running (`docs/claims.md` section S) |
| 2026-12-27 | post hoc, LORO only: v2's first out-of-region seed added to section 3 (interim, no decision; seed 1 rerunning after the laptop was shut down mid-run on 22 Dec) |
| 2026-12-28 | post hoc, LORO only: v2's second out-of-region seed (−0.03 dB, noise); seed mean +0.05 dB, kept by the rule, so the web app's default fill is now v2 seed 0 (never scored on test; section 3). No number in this card changed |
| 2026-12-28 | post hoc, val only: v2 seed 2 (descriptive, after the decision) added to section 3; its radar-missing lead over the Stage A model is smaller (+0.11 dB, noise), so that lead is established for one seed of three. No number for the Stage A model changed |
| 2026-12-29 | post hoc, LORO only: v2's third out-of-region seed (+0.07 dB, noise; descriptive, after the decision) and the 3-against-3 comparison (+0.05 dB [−0.05, +0.23], noise) added to section 3, with a warning about untrained dunes. The decision and every Stage A number are unchanged |
| 2026-12-29 | post hoc, val only: section 11 added for the change reading behind the web app's Provenance page (`docs/claims.md` section V), which replaces hand-set rules that had never been measured. No number for the study's models changed |
| 2026-12-30 | post hoc, val only: the change reading uses two classifier recipes together (section 11), and section 12 describes the doubt maps (`docs/claims.md` section X). No number for the study's models changed |
| 2026-12-30 | post hoc, on no split: the study's network, the web app's v2 and the multi-date fill scored at 100 places drawn by lot that none of them had seen (sections 2 and 10; `docs/experiments.md` AC.1, `docs/claims.md` section Y). The study's network is ahead of the Gaussian fill there by +0.53 dB [+0.41, +0.66], real. No earlier number changed |
| 2026-12-30 | post hoc, on training sites only: the web app's classifier recipe trained again with 75 of those places added, each region left out in turn. More agreement in total, but ahead at 8 of 25 sites where the rule asked for 17: not adopted (`docs/experiments.md` AC.2, `docs/claims.md` section Y). No model and no number changed |
| 2026-12-30 | post hoc: the web app's multi-date fill uses a curved fit (section 10; `docs/experiments.md` AD, `docs/claims.md` section Z). +0.36 dB over the straight line at 24 places kept aside for the check, real; +0.33 and +0.35 dB on val under drawn and real clouds, suggestive. All scores of that fill, and the doubt map's numbers (section 12), were computed again on val, the training sites and the drawn places. No number for the study's models changed |
| 2027-01-01 | post hoc, train AOIs only: 92 real cloudy scenes at 23 of them (sections 3, 10 and 12; `docs/experiments.md` AF, `docs/claims.md` section AA). The study's recipe trained without the region gains +0.31 dB [+0.03, +0.54] over the Gaussian fill there, suggestive. No earlier number changed |
| 2026-12-29 | post hoc, val only: section 10 added for the multi-date fill and the updated map (`docs/claims.md` section U). The web app's default classifier is now `c06_p2_balanced`, picked on val (`docs/experiments.md` T.4, T.13); the study's c01 stays in its picker. No number for the study's models changed |

## 10. Added after the study: the multi-date fill and the updated map
Both came after the one test run (2026-12-29). They were scored on the 6 val AOIs, under real clouds also at 23 train AOIs, the multi-date fill also at 97 places drawn by lot, and **never on the test split**. Since 2026-12-30 the multi-date fill uses a curved fit. The numbers below are of that version; those of the straight line before it are in section U of `docs/claims.md`. Details: `docs/experiments.md` sections T, AD and AF; verdicts: `docs/claims.md` sections U, Y, Z and AA.

| field | multi-date fill | updated map |
|---|---|---|
| what it is | a regression, fitted anew inside every scene, from the other dates and today's radar to today's image. Since 2026-12-30 a curved one, the mean of 384 smooth curves and of small decision trees; a straight line before that, and still where fewer than 25,000 pixels are visible | Dynamic World's maps of the other dates, corrected by today's evidence |
| code | `fusion/multidate.py` | `semantics/updated_map.py` |
| trained weights | none | none of its own; it reads classifier `c06_p2_balanced` twice, at a weight of 0.1 each: on the multi-date filled image and with the gap left open |
| inputs | the visible pixels of the day, Sentinel-1 of the day, Sentinel-2 of the place on other dates, and any images of the ten days around it | the same, and Dynamic World's maps of the other dates; a map counts less the older it is |
| output | the 4 bands under the mask, and the PSNR it expects to reach | probabilities of the 5 classes; no image |
| chosen on | the 25 train AOIs, for the curved fit also 75 places drawn by lot (kind of regression; haze step, with simulated haze and after a look at two real scenes outside the study; formula of the expected PSNR). How images of the same days are used: 4 images at 2 places, one of them the val site Dubai | the 4 selection AOIs (60 settings) |
| scored on | 24 val scenes, drawn and real clouds; 92 real cloudy scenes at 23 train AOIs; 194 scenes at 97 places drawn by lot, drawn clouds | the 24 val scenes; 87 real cloudy scenes at the 23 train AOIs |

**Results on val** (hidden pixels; AOI 95 % CI):
- **Reconstruction:** +6.94 dB [+4.63, +9.25] over the Gaussian fill under a drawn 25 % cloud and +5.16 dB [+2.78, +8.12] on 24 real cloudy scenes; both real.
- **Under real clouds at 23 train AOIs** (92 scenes; its settings were chosen on these AOIs, under drawn clouds): +3.97 dB [+3.25, +4.65] over the Gaussian fill, closer on 88 scenes, and +3.28 dB [+2.62, +3.93] over the study's networks, which were trained there; both real. It loses at one AOI, open sea with two other dates only. Radar adds nothing there (+0.06 dB, noise).
- **What the curve adds:** +0.36 dB [+0.22, +0.53] over the straight line at 24 places drawn by lot that nothing was chosen on (real), +0.33 dB [+0.01, +0.72] on val under drawn and +0.35 dB [+0.01, +0.70] under real clouds (both suggestive), +0.39 dB [+0.22, +0.55] under real clouds at the 23 train AOIs (real).
- **At 97 places drawn by lot, with one other date from another part of the year:** +4.50 dB [+3.95, +5.06] over the Gaussian fill, real; +3.1 dB at farmland, +7.2 dB at water. Its settings were chosen on 73 of them; at the 24 others it is +4.66 dB [+3.69, +5.80]. On val it has up to three dates, most of them of the same time of year. The PSNR it expects was within 2.5 dB of the measured one on 167 of 194 scenes.
- **When the other dates are cloudy too:** +5.78 dB with at least 25 % of each hidden, +3.31 dB with at least 60 %.
- **An image 2 to 10 days away** adds +3.32 dB [+2.69, +4.05] where it shows the ground. At the 23 train AOIs, 2 or 5 days away, it is +3.33 dB [+2.74, +3.86], and +1.24 dB over the whole gap (all real). It has to be fitted: pasted in as it is, it is 3.4 dB worse than the fill without it. From two weeks on, one more image adds 0.2 to 0.4 dB on average. All images of these days are used at once; that rests on 4 images at 2 places.
- **Expected PSNR:** 1.33 dB off on average at 25 % cloud, 0.55 dB too high, within 2.5 dB on 22 of 24 scenes. That is no better than with the straight line (1.04 dB, 23 of 24). Under real clouds it cannot be checked: against an image of another day it is 3.5 dB too high on val and 3.1 dB at the train AOIs.
- **Land cover after the fill** (c06, mIoU against Dynamic World): 0.718 against 0.472 with the gap left open, real. Under real clouds 0.671 against 0.383, real by the rule, but only 4 of 6 AOIs gain, an exact sign-flip test over them gives p = 0.16, and Dubai carries much of it. At the 23 train AOIs, with classifiers that never saw the region, it is settled: 0.673 against 0.410, real, at 18 of 23 AOIs (exact p < 0.0001); the average AOI gains +0.143. At 73 places drawn by lot, with one other date, 0.67 against 0.50 (+0.167 [+0.116, +0.219]; described, not tested), with no clear gain where forest is the main cover. The curve does next to nothing for the map: +0.002 mIoU over the straight line under drawn clouds, +0.011 under real ones.
- **Updated map:** 0.826 at 25 % cloud and 0.853 under real clouds, +0.11 and +0.18 over the map after the fill, both real. Over the old maps alone it gains only where no later date exists (+0.067 [+0.009, +0.130]). Under real clouds at the 23 train AOIs 0.794, +0.121 over the map after the fill (real), and +0.034 over the old maps alone (suggestive; +0.006 for the average AOI).

**Do not use them for:**
- **finding change under a cloud.** The other dates show the ground as it was: 24 % of the new built-up pixels are found, against 62 % on the true image. The updated map finds 9 % of the changed ground when only earlier dates exist.
- **places without other images.** With no other date the multi-date fill has nothing to fit.
- **a claim of accuracy.** The updated map is scored against the product it starts from, so part of its lead is Dynamic World agreeing with itself.

**Not known:** places outside South Asia and Arabia, a monsoon series in which every date is cloudy, images 11 to 74 days away (3 pairs), and the test sites.

## 11. Added after the study: the change reading
It says where a place changed over its dates, since when, and how likely that is (web app, Provenance; 2026-12-29). Scored once on the 6 val AOIs, **never on the test split**. Details: `docs/experiments.md` section V; verdicts: `docs/claims.md` section V.

- **What it is:** `provenance/change_story.py`. For each pixel, how much better "another class from some date on" explains the classifier's probabilities than "one class throughout", averaged over 20 m, plus how far the optical and the radar image moved in units of the scene's usual difference. A logistic function with four fixed numbers turns this into a likelihood.
- **Fitted on:** the 25 train AOIs, each read by the leave-one-region-out classifier that never saw its region, to the question "does Dynamic World's class differ too between the first and the last date?".
- **Read by** two recipes of the classifier since 2026-12-30: the three runs of `c06_p2_balanced` averaged as one half, `semantics/weights/soft/s1_s0.pt` as the other (the same small network, trained on all 25 train AOIs to give Dynamic World's sharpened probabilities; `semantics/train_soft.py`). Where that second file is missing, c06 reads alone, with four numbers and a record of its own.
- **Holds for** these classifiers only. With `c01` the likelihood is too high (67% changed where it says over 80%).
- **Results on val** (as the web app reads): average precision 0.437 against 0.168 for the hand-set rules it replaces (+0.268 [+0.121, +0.472], real). Of the pixels shown at 30% or more, 74% changed for Dynamic World too (rules: 15%); of the hotspots 78% hold up (13%). It shows 27% of what changed (42%). With the three runs of c06 alone: 0.409, 64%, 69%, 26%. Most of the ten points between 64% and 74% come from one AOI with few judged pixels (`docs/claims.md` section X).
- **Use it for:** choosing places to look at, with the images of every date beside the claim.
- **Do not use it for** measuring how much changed, for proving that nothing changed, or as evidence in a dispute about land. The likelihood is agreement with a pretrained model whose own labels flicker, **not ground truth**.
- **In regions the classifiers never saw** (25 train AOIs, one run of each recipe): 45% right, 38% of the hotspots hold up, 29% found; without swaps between farmland and forest 61%, 62% and 25%. The pair is no better there than c06 alone.
- **Not known:** other choices of dates than all of a site's or its first and last, countries other than India and the United Arab Emirates, the test sites.

## 12. Added after the study: where a land-cover map is likely wrong
The Explorer can shade the ground under the cloud by the chance that its class is wrong (2026-12-30). Read on the 6 val AOIs, once for each version of the multi-date fill, **never on the test split**. The numbers below belong to the present, curved one. Details: `docs/experiments.md` sections Z and AD.3; summary: `docs/claims.md` section X.

- **What it is:** `semantics/sureness.py`. The classifier's own probability for the class it puts down, turned by two numbers a way of filling into the likelihood that Dynamic World agrees. Fitted on the 25 train AOIs, each read by a network that never saw its region, for classifier `c06_p2_balanced` only.
- **When it counts as holding** (fixed before val was read): in every tenth of likelihood with at least 2% of the hidden pixels, the share that agrees lies within 10 points of what is said.
- **Holds** under drawn clouds after the multi-date fill (sure of 56% of the gap, 97% of that agrees), for the updated map (83%, 97%) and, just, for no fill (7%, 90%). Under real clouds for the updated map only (82%, 98%).
- **Fails** after the Gaussian fill under any cloud, and under real clouds after the multi-date fill: there it says 75% where 54% agree. The web app shows the map only where it holds. The fusion fill shares the Gaussian fill's numbers and has none either. Under real clouds at the 23 train AOIs every way held, just (up to 9.7 points off; `docs/experiments.md` AF.2). What is shown still follows val.
- **It does not say** how good the filled image is. A map of that was tried and not built: the tenth of the gap it trusted least held 23% of the squared error.
