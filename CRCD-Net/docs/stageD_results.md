# Stage D results (robustness: leave-one-region-out CV, stress tests, seed-ensemble uncertainty)
Protocol P2 throughout (selection on train-only slices; val and held-out regions scored once). The test split was not touched.
Scores are agreement with Dynamic World weak labels, or reconstruction of synthetic-cloud pixels: not ground truth.
Raw outputs: `logs/stageD/` (one `.json` + `.md` per job), statistics: `logs/stageD/stats/` (AOI-cluster bootstrap, Holm per file).
Jobs: 34/34 succeeded, 2026-11-26 22:18 to 2026-11-27 09:33 (11.25 h; projected ~14 h).

Models:
- fusion = the Stage A winner (`fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s*.pt`, 66.8 M params), with P2 CRCDNet (`fusion/weights/exp/p2_crcdnet_s*.pt`) kept as the comparison.
- classifier = `c01_p2_saropt` (SAR + optical, single date; its no-fill pipeline is the cloud-aware classifier fed the mask) and `c04_p2_temporal` (multi-date context).

## 1. Leave-one-region-out (LORO) cross-validation
- 6 hand-made regions over the 31 train+val AOIs (`evaluation/folds/regions.json`, `docs/notes/stageD_notes.md`):
  - gulf (4 AOIs, Dubai area);
  - northwest (4: Jaisalmer, Thar, Ludhiana, Punjab);
  - east_coast (7);
  - deccan_south (6);
  - western_ghats (7);
  - tn_coast (3).
- Per fold: a classifier (default recipe) and a fusion model (Stage A winner's config, rung-2 budget of 1500 iterations, seed 0) are trained on the other regions. Each fold has its own 4-AOI selection slice. Both are then scored once on the held-out region.
- The AOIs that leak into val Dubai all sit in `gulf`, so LORO has no leak; it is the clean out-of-region estimate. The no-Dubai sensitivity analysis is therefore not needed here.

### 1a. Fusion: reconstruction out of region (25% cloud, hidden pixels)

| held-out region | AOIs / scenes | model PSNR | Gaussian PSNR | gain | composite-SSIM gain | mIoU fusion fill / Gauss fill / no fill / true |
|---|---|---|---|---|---|---|
| gulf | 4 / 10 | 19.47 | 19.65 | **−0.18** | +0.037 (plain) | 0.548 / 0.554 / 0.480 / 0.814 |
| northwest | 4 / 16 | 21.82 | 22.61 | **−0.79** | +0.005 (plain) | 0.242 / 0.251 / 0.201 / 0.424 |
| east_coast | 7 / 28 | 23.47 | 23.11 | +0.37 | +0.019 (plain) | 0.484 / 0.471 / 0.480 / 0.519 |
| deccan_south | 6 / 22 | 22.31 | 21.88 | +0.43 | +0.036 (plain) | 0.364 / 0.338 / 0.413 / 0.625 |
| western_ghats | 7 / 27 | 24.25 | 23.84 | +0.41 | +0.038 (plain) | 0.385 / 0.321 / 0.449 / 0.751 |
| tn_coast | 3 / 12 | 21.92 | 21.46 | +0.47 | +0.030 (plain) | 0.155 / 0.119 / 0.265 / 0.455 |
| mean ± std over folds | | 22.21 ± 1.64 | 22.09 ± 1.47 | +0.12 ± 0.51 | | 0.363 / 0.342 / 0.381 / 0.598 |
| pooled (31 AOIs, 115 scenes) | | 22.69 | 22.50 | +0.19 | +0.013 (composite) | 0.486 / 0.493 / 0.446 / 0.715 |

(The per-region SSIM column is the plain hidden-pixel SSIM gain; the composite gain exists only pooled.)

- The gain over the Gaussian fill has the same sign at every cloud level within a region. For example, northwest is −0.67 to −1.00 dB at 10/25/30/60%, and western_ghats is +0.24 to +0.71 dB (`loro_fus_summary.md`).
- Statistics (`stats_loro_fus_{region,aoi}.md`; 6 region clusters / 31 AOI clusters):

| claim | diff | region-cluster 95% CI | verdict (region) | verdict (AOI) |
|---|---|---|---|---|
| model vs Gaussian fill, PSNR | +0.190 dB | [−0.245, +0.417] | suggestive (4/6 regions up) | suggestive (81% of AOIs up) |
| model vs Gaussian fill, plain SSIM | +0.027 | [+0.017, +0.036] | **real** (6/6) | real |
| model vs Gaussian fill, composite SSIM | +0.013 | [+0.006, +0.018] | **real** (5/6) | real |
| downstream mIoU, fusion fill vs Gaussian fill | −0.007 | [−0.014, +0.012] | noise | noise |
| downstream mIoU, no fill vs Gaussian fill | −0.047 | [−0.133, +0.069] | noise | noise |
| downstream IoU Bare Land, fusion fill vs Gaussian fill | −0.044 | [−0.072, +0.011] | suggestive | suggestive |
| downstream IoU Urban, no fill vs Gaussian fill | +0.153 | [+0.002, +0.313] | suggestive | suggestive (Holm p 0.057) |
| downstream IoU Bare Land, no fill vs Gaussian fill | −0.353 | [−0.630, +0.013] | suggestive | suggestive |

- **Reading:**
  - On val the Stage A winner beat the Gaussian fill by **+0.69 dB** (real, 6/6 AOIs). Out of region the gain is **+0.19 dB pooled, +0.12 ± 0.51 over folds**, no longer "real".
  - It is **worse than the Gaussian fill in the two arid regions** (northwest −0.79, gulf −0.18). Four of the six folds keep +0.37 to +0.47 dB.
  - *Added 2026-12-09 (post hoc): LORO seeds 1 and 2 pool to +0.17 (noise) and +0.29 dB (suggestive), region clusters. Northwest is negative for all three seeds (−0.51 to −1.14); gulf is −0.18, −0.14 and +0.08, so around zero. See `docs/claims.md` Q.2.*
  - On the **same 6 val AOIs**, LORO still gives +0.41 dB (val protocol +0.67 to +0.72); on the 25 train AOIs it gives +0.13. So of the ~0.50 dB drop, about 0.28 is same-AOI and 0.22 is the different AOI mix. One AOI, Nagarjuna Sagar (+1.86 → +0.59), makes up most of the same-AOI part; the other five average +0.45 (val) vs +0.37 (LORO). Dubai hardly changes (+0.30 → +0.27). The two runs also use different cloud masks, so this is indicative only.
  - *Added 2026-12-05 (post hoc, train + val only): on identical pixels the same-AOI part is a model effect, not a mask effect. The full Stage A model beats the LORO fold models by +0.27 to +0.34 dB on AOIs neither trained on (real, 3 seeds); the masks change its gain by −0.11 to −0.02 dB (noise). Against a second LORO seed (the 5 folds with unseen AOIs) it is +0.23 to +0.30 dB, real for all 3 seeds. See `docs/claims.md` sections Q and Q.2.*
  - *Added 2026-12-09: with a third LORO seed for every fold, the margin against the mean of the three LORO seeds is +0.18 to +0.25 dB (real, 3 seeds). The third seed alone is about 0.2 dB better than the first two (suggestive), so the effect is about 0.2 dB, not 0.3 (`docs/claims.md` Q.2).*
  - Only Dubai is near training data (3 km); the other five val AOIs are 61–259 km from the nearest train AOI. The earlier explanation "val AOIs neighbour training AOIs" was wrong. The northwest and gulf AOI CIs include 0 (`figures/loro_fus_regions.png`).
  - The SSIM gain does transfer: composite +0.013 is real under both clusterings.
- **Land cover out of region:**
  - The fusion fill and the Gaussian fill are indistinguishable (−0.007 mIoU, noise).
  - The val-side gain of the fusion fill with the P2 classifier (+0.035 to +0.063) does not reappear here.
  - No fill vs a fill depends on the weighting. Over folds, no fill has the best mean (0.381 vs 0.363 / 0.342) and wins in 3 regions (deccan_south, western_ghats, tn_coast). Pooled, it is worst (0.446 vs 0.486 / 0.493). Neither difference is distinguishable from noise.
  - No fill trades classes: Urban +0.15 and Agriculture +0.13 against Bare Land −0.35, Water −0.11 and Forest −0.05 vs the Gaussian fill. None of these is real under Holm.

### 1b. Classifier: what the cloud costs out of region (25% cloud, hidden pixels)

| held-out region | no-fill mIoU | true-optical mIoU | gap | clean true-optical mIoU (all px) | clean SAR-only mIoU |
|---|---|---|---|---|---|
| gulf | 0.480 | 0.814 | 0.334 | 0.701 | 0.216 |
| northwest | 0.201 | 0.424 | 0.223 | 0.400 | 0.139 |
| east_coast | 0.480 | 0.519 | 0.040 | 0.529 | 0.393 |
| deccan_south | 0.413 | 0.625 | 0.212 | 0.584 | 0.340 |
| western_ghats | 0.449 | 0.751 | 0.302 | 0.614 | 0.250 |
| tn_coast | 0.265 | 0.455 | 0.190 | 0.486 | 0.167 |
| mean ± std over folds | 0.381 ± 0.119 | 0.598 ± 0.160 | 0.217 ± 0.103 | 0.552 ± 0.105 | 0.251 ± 0.099 |
| pooled | 0.446 | 0.715 | 0.269 | | |

- No fill vs true optical: **−0.269 mIoU, real** under both clusterings (0/6 regions better).
- By class (region clusters): Forest −0.19, Urban −0.27, Bare Land −0.55 and Water −0.36 are real; Agriculture +0.03 is noise. Agriculture is poor even with true optical.
- **Reading:**
  - On val, the same recipe (c01 s0) loses 0.153 under cloud (0.441 vs 0.594). Out of region it loses 0.217 on average over folds.
  - True-optical skill transfers (fold mean 0.598, about val's 0.594); the no-fill (SAR-under-cloud) skill transfers worse (0.381 vs 0.441).
  - East coast is the exception (gap 0.04). Northwest and tn_coast are hard for every pipeline, even with true optical (0.42–0.46).

## 2. Stress tests (val, 6 AOIs, 24 scenes; `logs/stageD/stress_*.md`)
- Four runs: {Stage A winner s0, P2 CRCDNet s0} × {c01, c04 temporal}.
- Cloud-cover conditions hide different pixels from the baseline, so they are compared descriptively.
- SAR conditions reuse the headline mask, so they are paired with the baseline by scene: `stats_stress_*.md`, with and without Dubai.

### 2a. Cloud cover 10–90% (rectangles and blobs; Stage A winner, c01)

| condition | hidden | model PSNR | gain vs Gauss | P2 CRCDNet gain | mIoU no fill / Gauss fill / fusion fill / true |
|---|---|---|---|---|---|
| baseline (headline 25%) | 0.30 | 21.62 | +0.67 | +0.30 | 0.441 / 0.358 / 0.410 / 0.594 |
| rect 10% | 0.16 | 21.61 | +0.59 | +0.23 | 0.457 / 0.368 / 0.420 / 0.610 |
| rect 50% | 0.53 | 21.10 | +0.79 | +0.28 | 0.410 / 0.353 / 0.374 / 0.599 |
| rect 90% | 0.91 | 19.40 | +0.73 | +0.49 | 0.382 / 0.275 / 0.323 / 0.609 |
| blob 10% | 0.10 | 21.59 | +0.60 | **−0.08** | 0.469 / 0.447 / 0.499 / 0.605 |
| blob 50% | 0.50 | 21.04 | +0.56 | +0.06 | 0.430 / 0.408 / 0.445 / 0.621 |
| blob 90% | 0.90 | 20.31 | +0.42 | +0.07 | 0.397 / 0.348 / 0.391 / 0.598 |

- The Stage A winner keeps **+0.42 to +0.89 dB** over the Gaussian fill at every coverage and shape. Its PSNR falls 2.2 dB from the baseline at 90% rectangular cover.
- **P2 CRCDNet does not transfer to blob-shaped clouds** (−0.08 to +0.14 dB, against +0.23 to +0.49 on rectangles). The Stage A winner is robust to cloud shape.
- Land cover (c01, single seed, unpaired):
  - no fill leads on rectangular clouds at every coverage;
  - on blobs, the fusion fill and no fill alternate (fusion ahead at 10% and 50%, no fill ahead at 30%, 70% and 90%).
  - With the temporal c04, no fill (0.61–0.65) leads in every condition but one: at blob 50% the Gaussian fill ties it (0.639 vs 0.637).

### 2b. SAR noise, missing SAR, SAR date mismatch (paired with the baseline)

| stress | Stage A fill PSNR Δ | P2 CRCDNet PSNR Δ | c01 no fill mIoU Δ | c01 + Stage A fill mIoU Δ | c04 no fill mIoU Δ |
|---|---|---|---|---|---|
| SAR noise σ = 0.5 / 1 / 2 dB | +0.00 / +0.00 / −0.00 (noise) | −0.01 / −0.02 / −0.05 | +0.001 to +0.005 | +0.001 to +0.005 | −0.000 to −0.002 |
| SAR noise σ = 3 dB | −0.03 (noise) | −0.08 (suggestive) | +0.009 (negligible) | **+0.012 (real)** | −0.006 (suggestive) |
| **current-date SAR missing** | **−0.82 (real)**, now −0.15 below Gauss | −0.25 (real), still +0.05 over Gauss | **−0.326 (real)**: 0.441 → 0.116 | −0.223 (real) | −0.128 (real) |
| other dates' SAR missing (c04 only) | – | – | – | – | −0.052 (suggestive) |
| all SAR missing (c04 only) | −0.82 | −0.25 | – | – | −0.130 (real); with Stage A fill −0.253 |
| SAR from nearest other date (2 yr) | **−0.12 (real)** | −0.02 (suggestive) | −0.002 (noise) | −0.012 (real) | −0.010 (noise) |
| SAR 3 yr / 5 yr away | −0.06 / −0.11 (noise) | −0.03 / −0.03 | −0.001 / −0.008 (noise) | −0.007 / −0.010 | −0.022 / −0.012 (suggestive) |

- Without Dubai (`*_nodubai.md`), the only sign change is one noise row at 0.000 (P2 CRCDNet fill, SAR 5 yr away). SAR 5 yr away becomes real for c01 no fill (−0.021), and SAR noise 3 dB becomes real for c01 no fill (+0.010).
- **Reading:**
  1. **Missing SAR is the one stress that breaks the system.**
     - The cloud-aware no-fill classifier collapses to 0.116, worse than the Gaussian fill under the same outage (0.223).
     - The Stage A fill drops below the Gaussian fill (−0.15 dB). It leans harder on SAR than P2 CRCDNet, which keeps +0.05.
     - A deployed system needs an explicit SAR-outage fallback (Gaussian fill, or the temporal classifier, which loses only 0.13).
  2. **SAR noise up to σ = 3 dB is harmless.** The tiny mIoU *increase* (+0.01) is at the MID and has no practical meaning.
  3. **SAR from 2–5 years away costs little:** 0.06–0.12 dB and ≤ 0.02 mIoU. "SAR missing" sets SAR to the train mean, a scene-wide input unlike anything in training, so −0.82 dB likely overstates what SAR is worth (the U-Net trained without SAR gains 0.30 dB less than with it). The "85 %" and "static structure prior" readings are hypotheses, not results.

## 3. Seed-ensemble uncertainty (val; `logs/stageD/uncertainty_*.md`)

**Fusion** (hidden pixels; large error = top 10% |ensemble mean − truth|):

| ensemble | level | Spearman(std, |err|) | AUROC std | AUROC dist-to-visible | AUROC Gauss-disagreement | ensemble vs mean member PSNR |
|---|---|---|---|---|---|---|
| Stage A winner, 3 seeds | 25% | 0.52 | **0.86** | 0.74 | 0.81 | +0.045 dB (negligible) |
| Stage A winner, 3 seeds | 60% | 0.43 | 0.82 | 0.73 | 0.81 | +0.056 dB (negligible) |
| P2 CRCDNet, 4 seeds | 25% | 0.36 | **0.91** | 0.75 | 0.84 | +0.040 dB (negligible) |
| P2 CRCDNet, 4 seeds | 60% | 0.43 | 0.91 | 0.76 | 0.83 | +0.023 dB (negligible) |

- The seed spread is a useful per-pixel error flag (AUROC 0.82–0.91). It beats both cheap controls: distance to the nearest visible pixel (0.73–0.76), and disagreement with the Gaussian fill (0.81–0.84), which is the closer one.
- Averaging seeds does not buy accuracy: +0.02 to +0.06 dB, below the 0.10 dB MID, and the same without Dubai.

**Classifier** (c01, 3 seeds; error = disagreement with DW):

| condition | error rate | AUROC entropy (ens.) | AUROC MI | AUROC entropy (single) | E-AURC ens. / single | mIoU ens. vs single |
|---|---|---|---|---|---|---|
| clean | 0.16 | 0.78 | 0.76 | 0.75 | **0.057 / 0.089** | +0.072 **real** (without Dubai +0.012 real) |
| 25% cloud | 0.33 | 0.73 | 0.57 | 0.73 | 0.118 / 0.115 | +0.009 noise (without Dubai −0.017 suggestive) |
| 60% cloud | 0.34 | 0.71 | 0.56 | 0.71 | 0.126 / 0.121 | +0.004 noise (without Dubai **−0.025 real**) |

- **Clear sky:** the ensemble helps both accuracy and selective prediction (E-AURC −36%). Most of the mIoU gain is Dubai, where seed 0 is weak.
- **Under cloud the ensemble is no better than one model:** same AUROC, slightly worse E-AURC, and slightly worse mIoU without Dubai. Mutual information is a poor error signal under cloud (AUROC 0.56). The mIoU comparison is against seed 0 only.

## Summary of Stage D
1. In LORO the Stage A fusion model's PSNR edge is +0.19 dB (suggestive) vs +0.69 on val; +0.41 on the same 6 AOIs. The SSIM edge is real in both (composite +0.013).
2. Land cover out of region: fills are indistinguishable from each other, and no fill vs fill depends on the weighting (noise).
3. The cloud costs a classifier mIoU in LORO (−0.269 pooled, real). That this is worse than on val is not supported (see `docs/claims.md`, B11).
4. The Stage A winner keeps its gain at every cloud cover and shape; P2 CRCDNet's gain is near 0 on blobs (one seed each, not tested statistically).
5. Zeroed SAR is the worst stress: no fill 0.44 → 0.12, and the fill drops below Gaussian. SAR noise is harmless; SAR from 2–5 years away costs little.
6. Fusion seed spread flags large errors (AUROC 0.86–0.91); classifier ensembles help on clear sky only.
