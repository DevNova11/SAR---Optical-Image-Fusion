# Introduction (draft)

> Written 2026-12-05, after the one Phase 5 test run. Result numbers are copied from `docs/claims.md` (the same ones
> as the abstract in `results_discussion.md`). Citation keys refer to the **Verified** section of `paper/references.md`.

## 1. The problem
Optical satellite imagery is the usual input for land-cover maps, but clouds and cloud shadows hide the ground in
many acquisitions. Missing data of this kind has a long history of reconstruction methods: spatial, spectral,
temporal and hybrid [Shen2015]. Synthetic aperture radar (SAR) offers a way around it. C-band backscatter from
Sentinel-1 [Torres2012] is largely insensitive to cloud, and it can be placed on the same 10 m grid as the
Sentinel-2 optical bands [Drusch2012]. Several deep models therefore fill cloud gaps in Sentinel-2 by fusing it with
Sentinel-1 [Grohnfeldt2018, Meraner2020, Ebel2021].

A gap fill is rarely the end product, though. It is usually a step towards a land-cover map or a change map, and
there are two simpler ways to get one under cloud:
- a **spatial fill without SAR**, such as interpolating the visible pixels around the gap;
- a **cloud-aware classifier** that does not fill at all, but is trained with clouds and told where they are.

A better reconstruction score does not by itself show that the downstream map improves. One prior comparison of
filling against classifying cloudy data directly found a small difference in favour of cloud removal, reported
without confidence intervals [Gu2022]. A classifier trained only on clear images is not a fair baseline either,
because clouds degrade it in several ways [Gawlikowski2022].

## 2. The question
**Does SAR-based gap filling help the downstream land-cover map more than a strong spatial fill, or than a
classifier that is simply told where the cloud is, and does any benefit hold outside the regions the model was
trained on?**

We ask this with the evaluation designed first and the models second:
- **Known answers.** Models are trained and scored by *mask-and-reconstruct*: synthetic clouds hide pixels of
  cloud-free scenes, so the true values under every gap are known. This gives an exact reference, at the cost of
  realism (no real cloud edges, haze or shadows).
- **Weak but consistent labels.** Land cover is scored against Dynamic World [Brown2022], merged into five classes
  (Forest, Agriculture, Urban, Bare Land, Water). Every land-cover number is therefore *agreement with Dynamic
  World*, not accuracy.
- **The AOI as the unit of evidence.** Scenes from one area of interest (AOI) are correlated, so every comparison
  is paired and resampled by AOI (a cluster bootstrap), corrected for multiple comparisons, and judged against a
  minimum important difference fixed in advance.
- **Three kinds of held-out data.** A validation split of 6 AOIs; leave-one-region-out (LORO) folds over 6 regions;
  and a test split of 7 AOIs, scored once, in a single run whose protocol, checkpoints and predictions were frozen
  and fingerprinted beforehand.
- **A modest compute budget.** All models are small enough to train on one laptop CPU.

## 3. What we find
On 38 AOIs in India and the UAE:
- **The fusion fill reconstructs better.** A fusion network chosen by a 63-architecture search beats the Gaussian
  fill by +0.67 to +0.72 dB PSNR on validation and by +0.68 to +0.78 dB on test, real for all three seeds. Out of
  region the gain shrinks to +0.19 dB and is only suggestive (+0.17 to +0.29 over three seeds of the
  out-of-region model, none real).
- **The out-of-region gap is training coverage (post hoc).** On identical pixels of AOIs that neither model trained
  on, a model that saw no AOI from the target region gains about 0.2 dB less (three seeds of each model); the
  evaluation masks make no difference.
- **It survives real clouds (post hoc).** On real cloudy scenes of the validation AOIs, scored against the nearest
  clear date, the gain over the Gaussian fill is +0.66 to +0.72 dB, real for all three seeds. On 92 scenes at training
  AOIs, with the region left out of training, it is +0.31 dB, as small as out of region before (suggestive).
- **Little of it reaches the map.** With an untuned classifier, the better fill buys about +0.05 mIoU on validation
  and test, and nothing measurable out of region. A cloud-aware classifier with no fill cannot be told apart from a
  fill on validation, and trails both fills on test (suggestive). Change-detection F1 rises by only 0.01 to 0.03.
- **SAR decides how usable a cloudy scene is.** Removing SAR costs a classifier 0.25 to 0.28 mIoU, and losing the
  current-date SAR image is the worst failure we tested.
- **The test run largely confirmed validation.** Nine of eleven pre-registered predictions held. The two that failed
  predicted that the fill gain would vanish without SAR and that the land-cover gain would be real for at most one
  seed.

## 4. What we do not claim
The labels are a model's output, the clouds are synthetic (apart from one post-hoc real-cloud check on the 6
validation AOIs), and each split has only 6–7 AOIs, so confidence
intervals are wide. Two test AOIs overlap validation ground. These limits, and what we did about each, are set out
in the Limitations section and are part of the result, not an appendix to it.

## 5. Organisation
Section 2 reviews related work. Section 3 describes the data, the task, the methods compared, the metrics and the
statistical protocol. Section 4 gives the results on validation, out of region and on test; Section 5 discusses
what they support and what they do not; Section 6 lists the limitations; Section 7 concludes.
