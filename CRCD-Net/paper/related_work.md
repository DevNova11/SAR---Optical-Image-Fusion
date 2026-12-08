# Related work (draft)

> Draft for the CRCD-Net report. Citation keys refer to `paper/references.md`; only its **Verified**
> section may be cited. Our own result numbers appear only in section 4 (copied from `docs/claims.md`); prior-work
> numbers are quoted from the cited paper. Where this draft compares CRCD-Net with prior work,
> the comparison is qualitative, because our data, clouds and labels differ from every benchmark below.

## 1. Cloud removal and missing-data reconstruction

Optical time series lose data to cloud, cloud shadow and sensor faults. [Shen2015] review the classical
reconstruction families: spatial methods (interpolation, inpainting, propagation from the surrounding clear
pixels), spectral methods (using bands that are less affected), temporal methods (borrowing a clear
acquisition from a nearby date), and hybrids. Our **Gaussian fill** baseline is a purely spatial method:
normalised convolution of the visible optical pixels. It is cheap and uses no SAR. We keep it as the
reference every learned method must beat, because a learned model can look good against a weak baseline
while doing little more than spatial smoothing.

Deep generative and regression models made SAR a practical source of information under cloud, since
C-band backscatter is largely insensitive to cloud cover. [Grohnfeldt2018] proposed a conditional GAN that
fuses Sentinel-1 SAR and multispectral Sentinel-2 to produce cloud-free optical imagery, and found that the
SAR-conditioned model reconstructed better than the same architecture without SAR. [Bermudez2018]
synthesised optical imagery from SAR with conditional GANs and evaluated it through downstream
classification, a design choice we share: reconstruction quality is a means, land-cover agreement is the end.
[Meraner2020] (DSen2-CR) used a deep residual network on SAR plus cloudy optical with a cloud-adaptive loss.
[Ebel2021] released SEN12MS-CR, a global, all-season set of paired cloudy / cloud-free Sentinel-2 and
Sentinel-1 triplets. [Ebel2022] extended this to multitemporal sequences (SEN12MS-CR-TS), and
[Sarukkai2020] used spatiotemporal generators over several cloudy acquisitions.

**How CRCD-Net differs.** (i) We train and evaluate by *mask-and-reconstruct* on cloud-free scenes: synthetic
rectangle or blob "clouds" hide real pixels whose true values we know. This gives an exact reference
everywhere, but it does not reproduce real cloud edges, haze, or shadows (see the Limitations section).
SEN12MS-CR-style benchmarks use real clouds with a temporally offset reference instead, which brings real
cloud physics but also land-surface change between the two dates. (ii) Our models are small and CPU-trained.
(iii) Our headline question is not "how good is the reconstruction" but "does reconstruction help the
downstream land-cover map, compared with a classifier that is simply told where the cloud is". Versions of
this comparison exist. [Russwurm2020] classified raw Sentinel-2 time series, clouds included, and found that
self-attention and recurrent models cope with them, although preprocessing (cloud filtering among other
steps) still raised accuracy for every model. [Gu2022] compared a patch-level land-cover classifier trained
directly on cloudy Sentinel-2 plus Sentinel-1, left to learn to ignore cloudy pixels implicitly, with
pipelines that add an explicit cloud-removal task, on real clouds (SEN12MS-CR). The pipelines with cloud
removal scored a slightly higher F1 (0.683–0.685 vs 0.670), most clearly under heavy cloud; no confidence
intervals were reported. A classifier trained only on clear imagery is not a fair no-fill baseline, because
clouds degrade such classifiers in several distinct ways [Gawlikowski2022]. Our no-fill baseline is trained
with clouds, like that of [Gu2022], but it also receives the cloud mask as an input, is scored per pixel on
the hidden pixels only, and is compared with each fill on identical pixels with AOI-level confidence
intervals. We found no study that makes exactly this comparison, but our search (2026-12-05) was not
exhaustive, so we say "few" rather than "none".

## 2. SAR–optical fusion for land cover

Data fusion in remote sensing is surveyed by [Schmitt2016]. For land use and land cover, [Joshi2016] reviewed
over a hundred studies that fuse optical and radar data and report that most found fusion improved results
over a single source. They also note small study areas and few comparisons across sites, which also applies
to our 38 AOIs. The Sentinel-1 C-band SAR [Torres2012] and Sentinel-2 multispectral [Drusch2012] missions
provide co-located, freely available inputs at 10 m. Google Earth Engine [Gorelick2017] makes it practical to
build aligned composites for many AOIs, and we use it for acquisition. SEN12MS [Schmitt2019] is the standard
curated Sentinel-1/2 deep-learning dataset, with MODIS-derived land-cover labels. [Ienco2019] (TWINNS)
combined Sentinel-1 and Sentinel-2 time series in a multi-source deep architecture for land-cover mapping.

Our fusion networks follow these designs at a small scale. They have separate or shared SAR and optical
encoders merged at one of several depths (early, mid, late, or cross-attention), a U-Net decoder
[Ronneberger2015], and in the legacy CRCDNet, squeeze-and-excitation-style channel gating [Hu2018] plus spatial
gating. One deliberate design choice: every fusion model predicts a correction on top of the Gaussian-fill
prior, so it starts from the strong spatial baseline rather than from scratch. Reconstruction is scored with
PSNR, SSIM [Wang2004], RMSE and the spectral angle.

## 3. Dynamic World and learning from weak labels

Dynamic World [Brown2022] is a near-real-time, 10 m, nine-class land-use / land-cover product predicted by a
deep model from each Sentinel-2 scene, distributed with per-class probabilities through Earth Engine. We merge
its probabilities into five classes (Forest, Agriculture, Urban, Bare Land, Water) and use the merged argmax,
where it is confident, as **weak labels** for both training and evaluation. Two facts from the literature
bound what our scores can mean. First, Dynamic World is itself a model with class-specific biases: [Venter2022]
compared it with ESA WorldCover and Esri Land Cover and found distinct biases per product, with Dynamic World
below WorldCover against LUCAS ground truth in Europe. Second, training on noisy, coarse or model-generated
labels is a weak-supervision problem with its own challenges [Schmitt2020]. A classifier trained on
Dynamic World can at best reproduce Dynamic World (plus whatever SAR adds under cloud). So **every land-cover
number in this project measures agreement with Dynamic World, not accuracy against ground truth**. We never
call it "accuracy".

## 4. Land-cover change detection

Classical change detection compares co-registered images by differencing, ratioing, transformation or
post-classification comparison [Singh1989]. Dense-time-series methods such as CCDC [Zhu2014] model each
pixel's trajectory and flag breaks, then classify the segments. Deep change detectors such as the
fully-convolutional siamese networks of [Daudt2018] learn change directly from annotated image pairs. CRCD-Net
uses post-classification comparison across dates (semantic transitions between per-date land-cover maps) and
adds a persistence check over multiple dates. Stage C evaluates change maps per pipeline against Dynamic
World's own change (precision, recall and F1 per change type, on hidden pixels).
- Cloud removes most of the change signal on the pixels it hides: urban-gain F1 falls from 0.09–0.19 to
  0.004–0.07.
- A better fill buys only +0.01 to +0.03 F1 over a Gaussian fill (`docs/stageC_results.md`).

For accuracy assessment, [Olofsson2014] set out good practice for land-change maps: a probability sampling
design, reporting the error matrix, area estimates with confidence intervals, and an account of reference-data
error. We cannot follow it fully: our reference is Dynamic World (a model), not a probability sample of
human-interpreted reference data. We follow its spirit where we can: confusion matrices are reported, every
headline comparison carries a confidence interval, and the reference error is stated as a limitation.

## 5. Statistical comparison of methods on few regions

Our evaluation unit is the AOI. Scenes from the same AOI are correlated, so we resample whole AOIs (a cluster
bootstrap [Efron1993]) as well as scenes. With only 6 validation AOIs, cluster-robust inference is fragile:
[Cameron2008] show that standard cluster-robust tests over-reject with few (5–30) clusters. We therefore add an
exact AOI-level sign-flip permutation test as the conservative companion. We control the family-wise error
over the claims in each table with Holm's procedure [Holm1979], with Benjamini–Hochberg [Benjamini1995] as an
optional, less strict FDR view. We report paired effect sizes (mean difference with CI and d_z, following
[Lakens2013]) next to every p-value.
