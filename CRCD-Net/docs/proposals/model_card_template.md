# Model card: <MODEL NAME>  (template)

> Copy this file once per shipped checkpoint (for example `docs/model_cards/fusion_<id>.md` and
> `docs/model_cards/classifier_<id>.md`). Fill every field. Write "n/a" rather than deleting a field. Numbers
> come from `logs/` via `evaluation/stats.py`, each with its AOI-cluster 95 % CI and verdict.

## 1. Identity
| field | value |
|---|---|
| model type | fusion gap-filler (CRCDNet / DualEncoderUNet / FlexFusionNet <config>) **or** land-cover classifier (SmallUNet, <variant>) |
| checkpoint | `<path>.pt` |
| sha256 | `<sha256 of the .pt>` |
| parameters | <n> |
| code version | git commit `<sha>` on branch `<branch>` |
| training command | `python -I -u ... --name <id> --seed <k> ...` (exact) |
| config | from `ck["config"]` (paste the JSON) |
| seed(s) | <k> (and the other seeds of this config: <list>) |
| protocol | P2: trained on train minus `evaluation/fusion_selection.json`, selected on the selection slice, val scored once |
| training time / hardware | <h> on <CPU model>, no GPU |
| date | <YYYY-MM-DD> |

## 2. Intended use
- **Fusion:** fill synthetic or real cloud gaps in Sentinel-2 B2/B3/B4/B8 (10 m) using co-registered Sentinel-1
  VV/VH, before land-cover classification, for AOIs like those in training (India / UAE, dry-season composites).
- **Classifier:** 5-class land cover (Forest, Agriculture, Urban, Bare Land, Water) from S1 + S2 and an
  optical-validity mask; works with missing optical (falls back on SAR).
- Inputs must follow `DATA_CONTRACT.md` and be normalised with the statistics **stored in the checkpoint**.

## 3. Out of scope / do not use for
- Accuracy claims against ground truth (labels are Dynamic World; see section 5).
- Real-cloud products without validation: the model was evaluated on synthetic clouds only. Cloud shadows, haze
  and cloud-mask errors were never seen.
- Other sensors, resolutions, band sets, or regions and seasons far from training (for example monsoon scenes,
  snow, high latitudes).
- Any decision with legal or financial consequences.

## 4. Training data
| field | value |
|---|---|
| AOIs | <n> train AOIs (`splits.json` v2 train minus selection slice); list or link |
| scenes / patches | <n scenes>, patch <p>, <iters> iterations, batch <b> |
| inputs | S2 ±45-day median composite (cloud prob < 40, SCL shadow/cirrus masked), S1 IW median + 7×7 speckle filter |
| labels (classifier) | Dynamic World nearest-date scene, 9 → 5 classes by summed probability, ignore if merged top p < 0.5 |
| targets (fusion) | the real cloud-free optical under synthetic masks (rectangles, plus blobs if `clouds=mix`) |
| augmentation | rot90/flip (+ SAR noise / optical gain jitter if enabled) |
| class balance | per-class pixel fractions: <table> |

## 5. Evaluation
Val: 6 AOIs, <n> scenes, scored once, post hoc. Test: <not used | Phase 5 result after sign-off>.

**Fusion** (hidden pixels; synthetic cloud at 10 / 25 / 30 / 60 %):
| metric | this model | Gaussian fill | diff (AOI 95 % CI) | verdict |
|---|---|---|---|---|
| PSNR (dB) | TODO | TODO | TODO | TODO |
| SSIM | TODO | TODO | TODO | TODO |
| RMSE / SAM | TODO | TODO | TODO | TODO |
| downstream mIoU vs DW | TODO | TODO | TODO | TODO |

**Classifier** (vs Dynamic World weak labels):
| setting | mIoU | per-class IoU (F / A / U / B / W) | notes |
|---|---|---|---|
| clean optical | TODO | TODO | |
| cloudy, no fill (cloud-aware) | TODO | TODO | |
| Gaussian-filled | TODO | TODO | |
| calibration (ECE, temperature) | TODO | | |

Per-AOI results: <table or figure link>. Strata where it fails: <for example val Bare Land = Dubai only>.

## 6. Limitations and caveats
Copy the relevant items from `paper/limitations.md`:
- weak labels (agreement with DW, not accuracy);
- the P1 val leak (if relevant to this model's lineage);
- synthetic clouds;
- 6 val AOIs and wide CIs;
- Bare Land is effectively one val AOI;
- CPU-only, small model.

## 7. Ethical and environmental notes
- Land-cover maps can feed enforcement or land-rights decisions. Errors are not uniform across classes and
  regions, so do not use this model for such decisions without local validation.
- Data: Copernicus Sentinel data and Dynamic World, via Google Earth Engine. Check their terms before
  redistributing derived products.
- Compute: <CPU-hours> on one laptop.

## 8. How to load
```python
from fusion.eval_fusion import load_fusion_model            # fusion
model, ck = load_fusion_model("<path>.pt")
from semantics.trained_classifier import TrainedLandCoverClassifier   # classifier
clf = TrainedLandCoverClassifier("<path>.pt")
```
The dashboard picks it up via `CRCD_FUSION_CKPT` / `CRCD_CLASSIFIER_CKPT`, or the checkpoint selector on the
Method Comparison page.

## 9. Changelog
| date | change |
|---|---|
| <YYYY-MM-DD> | first card |
