# Results and discussion (draft)

> Written 2026-12-05, after the one Phase 5 test run. Every number is copied from `docs/claims.md`: sections A–D (val
> and LORO), P (test, pre-registered), P.1 (test, post hoc), Q (LORO vs val, post hoc), Q.1 (exploratory), Q.2 (LORO seed, post hoc), Q.3 (landscape-type folds, post hoc), S (a post-hoc search for a better fill), U (a fill from other dates, post hoc), V and X (where a place changed, post hoc), Y (100 places drawn by lot, post hoc), Z (the fill from other dates with a curved relation, post hoc), AA (that fill under real clouds at training AOIs, post hoc). Verdict words (real, suggestive, noise, negligible) follow
> the rule in `docs/claims.md`. Land-cover and change scores are agreement with Dynamic World (DW), not accuracy.
> Reconstruction is scored on synthetic clouds over cloud-free scenes. Setting unless stated: 25 % cloud, hidden pixels.

## Abstract (draft)
We study whether SAR–optical fusion can fill cloud gaps in Sentinel-2 well enough to help land-cover mapping and
change detection, using 38 AOIs in India and the UAE and CPU-sized models. A fusion network chosen by a
63-architecture search on training AOIs beats a Gaussian gap fill by +0.67 to +0.72 dB PSNR on validation and, in a
single pre-registered test run, by +0.68 to +0.78 dB, real for all three seeds. A post-hoc check with real clouds on
the validation AOIs keeps the gain (+0.66 to +0.72 dB). Out of region (leave-one-region-out)
the gain shrinks to +0.19 dB and is only suggestive (+0.17 to +0.29 over three LORO seeds, none real). A post-hoc check on identical pixels traces this to training
coverage: a model trained without the AOI's region gains about 0.2 dB less, while the evaluation masks make no
difference. At 100 further places in South Asia and Arabia, drawn by lot after the test run, the trained network gains
+0.53 dB [+0.41, +0.66] (real). A better fill transfers only partly to land cover: about +0.05 mIoU on validation and test, but noise out
of region. Change-detection F1 rises by 0.01 to 0.03, but no change claim is real over all AOIs of either split. SAR is what keeps
cloudy land cover usable (removing it costs a classifier 0.25 to 0.28 mIoU), and losing the current SAR image is the
worst failure we found. Nine of eleven pre-registered predictions held on test. The two that failed predicted that the
fill gain would vanish without SAR and that the land-cover gain would be real for at most one seed. After the test run
we also tried what a single-date network cannot do: a regression on other dates of the same place, with no trained
weights, comes 5.9 dB closer than the network on validation (4.1 dB under real clouds) and, with a single date of
another season, 3.5 dB closer at 97 of the places drawn by lot. Letting its relation bend adds +0.36 dB at 24 places
kept aside for that check (real). On 92 further real cloudy scenes, at 23 training AOIs, it then gains +3.97 dB over
the Gaussian fill (real), where networks trained without the region gain +0.31 dB (suggestive). Neither version was
scored on test.

## 1. Results

### 1.1 Reconstruction: the fusion fill beats a Gaussian fill on every split, by less out of region
- **Validation (6 AOIs).** The Stage A winner (depth 5, width 64, early fusion, L1 + SSIM loss, refinement head) gains
  +0.67 / +0.72 / +0.68 dB PSNR over the Gaussian fill (seeds 0 / 1 / 2), real for all three, and +0.017 to +0.020
  composite SSIM, real ×3 (A1, A2). It beats the P2 CRCDNet baseline by +0.36 dB, real (A3). Without Dubai the gains
  rise to +0.74 to +0.80 dB. Figures: `figures/fusion_gain_psnr.png`, `figures/stageA_leaderboard.png`.
- **Out of region (LORO, 6 regions).** +0.19 dB, suggestive (region CI [−0.24, +0.42]); composite SSIM +0.013, real.
  Post hoc, the LORO models of seeds 1 and 2 give +0.17 (noise) and +0.29 dB (suggestive), so the gain is about
  +0.2 dB and not established for any seed; their composite SSIM gains are suggestive (+0.012) and real (+0.013)
  (section Q.2).
  On the same 6 val AOIs LORO still gives +0.41 dB, so roughly half the drop comes from the AOIs themselves and half from
  the different AOI mix. Post hoc, on identical pixels (section Q):
  - On the 10 AOIs neither model trained on, the full model beats the LORO fold models by +0.27 to +0.34 dB, real for all
    3 seeds; on the 6 val AOIs alone the margin is +0.29 to +0.37.
  - Against a second LORO seed, trained later for the 5 folds that hold these AOIs, the margin is +0.23 to +0.30 dB
    (real for all 3 full seeds, positive on 9 of 10 AOIs).
  - A third LORO seed for every fold came out about 0.2 dB better than the first two (suggestive). Averaged over the
    three LORO seeds the margin is +0.18 to +0.25 dB, real for all 3 full seeds; against the third seed alone it is
    +0.04 to +0.11. So the effect is real and about 0.2 dB, and one LORO seed cannot size it (section Q.2).
  - The cloud masks change the full model's val gain by only −0.11 to −0.02 dB (noise).
  - So the same-AOI part of the drop is a model effect.
  Figures: `figures/loro_fus_regions.png`, `figures/loro_gap_fullA_s0.png`, `figures/loro_seed_check_3seeds.png`,
  `figures/loro_seed_check_3seeds_by_aoi.png`.
- **Test (7 AOIs, one run).** +0.78 / +0.68 / +0.72 dB, real ×3 (s0 CI [+0.33, +1.40]); composite SSIM +0.017 to
  +0.022, real ×3; +0.38 dB over P2 CRCDNet, real (T1–T3). The gain is val-sized, not LORO-sized. Per AOI the median
  gain is about +0.55 dB; KRS reservoir gains +1.9 to +2.4 dB, as the reservoir Nagarjuna Sagar does on val (+1.86).
  Figure: `figures/test/fusion_gain_psnr.png`.
- **100 places drawn by lot (post hoc; `docs/claims.md` section Y).** The AOIs of the study were picked by hand, so after
  the test run 100 squares of 4.4 km were drawn at random in South Asia and Arabia, 200 scenes, half of them from April to
  November. The same three checkpoints gain +0.53 dB [+0.41, +0.66] over the Gaussian fill, real, at 86 of 100 places;
  +0.28 dB where the ground is bare, +1.22 dB at water, +0.37 dB without the water squares. The gain does not fall with
  the distance to the training sites (+0.55 dB within 200 km, +0.54 dB beyond 400 km). This does not settle the LORO
  question: here every region of the study is in training, and only the places are new.
- **Real clouds (post hoc, val only; `docs/claims.md` section R).** On real cloudy scenes with their own cloud and shadow
  mask, scored against the nearest clear acquisition 2–10 days away, the gain is +0.71 / +0.66 / +0.72 dB, real ×3.
  With real mask shapes cut into clear val scenes it is +0.71 to +0.81 dB.
  - Absolute PSNR is about 2.3 dB lower than on synthetic masks, partly because real masks hide 28–52 % of a scene, 47 % on
    average, against 30 % at the synthetic 25 % level.
  - The model loses to the Gaussian fill on three scenes, all in Dubai.
  - These are the 6 val AOIs that were also used for model selection, so this shows that the gain survives real
    clouds, not an unbiased size.
  - On 92 more real cloudy scenes, at 23 training AOIs (AA3), networks trained without the region gain +0.31 dB
    [+0.03, +0.54], ahead at 19 AOIs (suggestive). That is the out-of-region size again. The networks trained on these
    AOIs gain +0.69 dB there (described).
- **Search findings (train selection slice).** Early fusion led at every rung. The mask-aware loss was the one loss
  factor that mattered (−0.3 dB without it, 9 of 9 pairs). The four finalists tied within the 0.10 dB MID, and the
  refinement head added nothing measurable.

### 1.2 What SAR contributes
- A U-Net with SAR gains +0.38 dB on val and +0.48 dB on test. Without SAR it gains +0.08 (noise) on val but +0.20 dB,
  real, on test (7/7 AOIs up), so the pre-registered claim that the gain vanishes without SAR **failed** (T4). What holds on
  both splits is that SAR adds about 0.3 dB (an unpaired difference, not tested). SAR alone cannot fill (−3.29 dB, A7).
- For classification SAR is essential: an optical-only classifier with no fill loses −0.253 mIoU on val and −0.281 on
  test, both real (B7, T7).

### 1.3 Land cover under cloud: a better fill helps a little, and not everywhere
- **Untuned classifier (c01).** The fusion fill beats the Gaussian fill by +0.052 / +0.064 / +0.061 mIoU on val (1 of 3
  real) and +0.048 / +0.046 / +0.049 on test (2 of 3 real), but by −0.007 (noise) in LORO (B1, T5). The pre-registered
  prediction "real for at most 1 of 3" therefore **failed in the fill's favour**.
- **Fine-tuned classifiers.** Once a classifier is fine-tuned on fills, the fill type matters less (+0.011 on val,
  suggestive; +0.025 to +0.027 on test), but the classifier then depends on getting a fill: without one, c09 loses
  −0.139 (val) and −0.165 (test), both real (B5, B6, T9).
- **No fill.** A cloud-aware classifier with no fill could not be told apart from a fill on val (+0.020, noise), and on
  test it trails both fills (−0.050 vs the P2 CRCDNet fill, −0.059 vs the Stage A fill, suggestive; T6). The earlier
  reading "no fill is best" does not survive.
- **Multi-date input** is the largest classifier lever on val (+0.199, real, c07 vs c01 with no fill) but shrinks to
  +0.052 (suggestive) on test (B8, T8). The val estimate assumes the other dates are clear.

### 1.4 Change detection: cloud removes most of the signal; a better fill recovers little
- On hidden pixels cloud drops urban-gain F1 from 0.09–0.19 to 0.004–0.07 and water-change F1 from 0.2–0.75 to
  0.015–0.18 (C5). Forest loss keeps most of its F1.
- The Stage A fill beats the Gaussian fill by +0.01 to +0.03 F1: positive in 54 of 60 val claims, none real (C1); on
  test positive in 11 of 12, none real (T10). Calibrated thresholds help slightly but do not stop cloudy pipelines
  over-predicting change area (×1.1 to ×12; C4, C6).

### 1.5 Robustness
- **Missing current-date SAR is the worst failure tested.** The no-fill classifier loses −0.326 mIoU (val) and −0.356
  (test); the fusion fill loses −0.82 dB (val) and −0.89 dB (test), ending no better than the Gaussian fill. All are
  real (D1, D2, T11). On val, seed 0 ends −0.15 dB against the Gaussian fill; rerun post hoc for seeds 1 and 2 it ends
  +0.05 and +0.05 dB, noise for all three seeds (claims, note under D2). Under the outage the Gaussian fill is the best pipeline on test (mIoU 0.319 vs 0.230 with the fusion fill).
  Caveat: "missing" sets SAR to the train mean, an input unlike anything in training, so this likely overstates what
  SAR is worth. Figure: `figures/test/stress_P5_stagea_c01_test_landcover.png`.
- SAR noise up to σ = 3 dB has no meaningful effect (D5). SAR from about 2 years away costs −0.12 dB (real, just over
  the MID); 3–5 years away is noise on all AOIs for PSNR and for mIoU (D6–D8), though 5 years costs −0.021 mIoU (real)
  without Dubai.
- Seed ensembles do not improve the fill or cloudy land cover (A11, B13). Seed spread does flag the worst errors
  (AUROC 0.82–0.91, above distance-to-visible at 0.73–0.76; D9), as a descriptive result.

### 1.6 The test run as a check on the validation story
- **9 of 11 pre-registered predictions held** (T1–T3, T6–T11). T4 (no-SAR gain ~0) and T5 (land-cover gain not real)
  failed; T8 held on sign only. Nothing was retrained, re-selected or re-thresholded after seeing test.
- **Overlap with val.** One test AOI (`custom_25p2986_55p3123`) is a crop of val Dubai; this was known and pre-registered
  for exclusion, and dropping it changes no verdict. A second overlap was found only after the run: `bailadila_mining_test`
  contains the val AOI `custom_18p6600_81p2000`, and 2 of their 4 dates are identical. Post hoc, without Bailadila the
  result is still 9 of 11; without both overlapping AOIs it is 8 of 11, because T9 (−0.111) is suggestive with 5 AOIs
  (its CI still excludes 0). Dropping the overlaps raises every reconstruction gain (T1 up to +0.92 dB), so the overlaps
  did not inflate the headline result.

### 1.7 Post hoc: a search for a better fill (program M; val and LORO only)
- After the test run, three changes to the Stage A recipe were tried on val for seeds 0 and 1, under a decision rule
  written before any run: twice the iterations (3000), radar dropout (the current SAR zeroed for 20 % of training
  patches) and both together. The rule chose both together, called v2 here (S). No candidate was scored on test, and
  every result above is the Stage A model's.
- **v2 is barely better where the Stage A model is already good.** Against the Stage A model of the same seed it gains
  +0.17 dB (real) and +0.03 dB (noise) on val (S1). On the 24 real cloudy val pairs the difference is −0.04 and
  +0.03 dB (noise, negligible; S3). Land cover on its fill moves by +0.017 (suggestive) and −0.006 mIoU (noise; S9).
  The seeds disagree in sign on two of these three, so we read none of them as an improvement. A third seed, trained
  after the decision and descriptive only, gives +0.16 dB on val (suggestive), +0.10 dB on real clouds (noise) and
  −0.005 mIoU (noise): over three seeds, +0.12 dB on val and +0.03 dB on real clouds.
- **Its clearest gain is in the worst failure of 1.5.** With the current SAR missing, v2 stays above the Gaussian fill
  (+0.29 dB real and +0.25 dB suggestive; S4), where the Stage A model ends no better than it (−0.15 to +0.05 dB, noise
  for all three seeds). That is +0.44 (real) and +0.20 dB (suggestive) over the Stage A model (S5). The third seed
  shrinks it: +0.16 dB over the Gaussian fill (suggestive) and +0.11 dB over the Stage A model (noise), below the
  +0.15 to +0.50 we expected. So the gain over the Stage A model is established for one seed only; what holds on all
  three is that v2 stays above the Gaussian fill without the current radar and the Stage A model does not.
- Dropout alone, at 1500 iterations, costs −0.25 and −0.17 dB on val (real for both seeds; S7). With twice the
  iterations it costs nothing measurable (S1), so the recipe needs both changes.
- **Out of region (S8):** the v2 recipe was trained on the six LORO folds for two seeds and compared with the Stage A
  recipe's three LORO seeds on identical pixels (115 held-out scenes, region interval). Under the rule fixed
  beforehand, v2 replaces the Stage A model as the web app's default fill only if the mean over its two LORO seeds is
  no more than 0.10 dB below the Stage A recipe. Seed 0: +0.13 dB [−0.08, +0.39] (suggestive); seed 1: −0.03 dB
  [−0.11, +0.09] (noise); mean +0.05 dB, so v2 was kept and is the web app's default fill (2026-12-28). Seed 0's
  apparent advantage came mostly from northwest, where the Stage A recipe falls 0.82 dB below the Gaussian fill; seed
  1 falls about as far there (−0.76 dB). A third seed, trained after the decision and descriptive only, gives +0.07 dB
  [−0.09, +0.29] (noise). Three seeds against three: +0.05 dB [−0.05, +0.23] (noise). v2 does no worse than the Stage A
  model in regions it never trained on; it is not shown to do better there.
- Most of that small lead comes from one desert site, `thar_dunes` (4 of the 115 scenes), where v2 is 1.05 dB better on
  the seed mean; without it the difference is +0.02 dB. We found this by looking after the result, so it is a hypothesis
  only. Both recipes are well below the Gaussian fill on those dunes when the region is held out (−1.8 dB for v2,
  −2.9 dB for Stage A): neither should be used on dunes it was not trained on.

### 1.8 Post hoc: a fill from other dates (val and places drawn by lot; never scored on test)
Everything above fills a gap from one date. Reviews of the field list methods that borrow from other dates as a class of
their own [Shen2015], and multitemporal cloud removal has its own benchmark [Ebel2022]; we had left them out. After the
test run we added a simple one. Inside each scene, a ridge regression learns on the visible ground how the image follows
from the other dates of the place and from the current radar image, and is then applied under the cloud. It has no
trained weights and nothing carries over between sites. It uses more information than the network, so this is not a
comparison of models on equal terms. Rows U are 24 val scenes at 6 AOIs, families formed after the results were known;
rows Y are 100 places drawn by lot, their family fixed before the first score; rows AA are 92 real cloudy scenes at 23
training AOIs, their families and our expectations written down before any image was chosen. Every number is of this
straight-line version, unless it says otherwise; rows AA are of the curved one.
- **It is far ahead.** Against the Gaussian fill it gains +6.60 dB [+4.51, +8.66], and against the Stage A model
  +5.92 dB [+3.81, +7.79] (both real; U1, U2). With earlier dates only, as on the day itself, the gain over the Gaussian
  fill is +5.95 dB (real, 18 scenes; U3).
- **It holds at places nobody chose, by less.** With one other date from another part of the year it gains +3.97 dB
  [+3.45, +4.52] over the Gaussian fill and +3.45 dB over the Stage A model at 97 places (both real; Y3, Y4). On
  validation it had up to three dates, and on 16 of 24 scenes all of them were of the same time of year; from the nearest
  one alone the gain there was +5.18 dB.
- **It holds under real clouds:** +4.81 dB over the Gaussian fill and +4.11 dB over the Stage A model on the 24 real
  cloudy scenes of val (both real; U7). At 23 training AOIs (its settings had been chosen there, under drawn clouds)
  the curved version gains +3.97 dB [+3.25, +4.65] over the Gaussian fill, closer on 88 of 92 scenes, and +3.28 dB
  over the Stage A model, which was trained there (both real; AA1, AA2). The val mean is higher because of Dubai,
  which gains 12 dB; the median scenes gain +4.19 and +4.40 dB. It loses at one AOI, open sea with two other dates
  only (−0.29 dB).
- **A relation that may bend does a little better.** From one season to another it is no straight line: fields turn
  green while forest and roofs stay as they are. Smooth curves and small decision trees, fitted to the same visible
  pixels, add +0.36 dB [+0.22, +0.53] at 24 places drawn by lot that nothing had been chosen on (real; Z1), and +0.33
  and +0.35 dB on val under drawn and real clouds (both suggestive; Z2, Z3). Under the real clouds of the training
  AOIs it is +0.39 dB [+0.22, +0.55] (real; AA4). On val it gains most where the ground changed: +0.78 dB where
  Dynamic World's class differs from that of the nearest other date, +0.15 dB elsewhere (described, not tested). That
  ground is only 3 % of the gap, though, and holds a third of the squared error taken away. The web app has filled
  this way since 30 December. Its lead over the Gaussian fill is then +6.94 dB on val, +5.16 dB under real clouds and
  +4.50 dB at the places drawn by lot (all real). It is a closer image, not a better map: land cover gains +0.002 mIoU
  under drawn and +0.011 under real clouds, the same share of new buildings is found, and the fill's own estimate is
  1.3 dB off instead of 1.0.
- **It lives on the other dates.** If they are cloudy too, +5.55 dB remain with at least 25 % of each hidden and +3.27
  dB with at least 60 % (real; U4). Current radar adds only +0.16 dB, and +0.37 dB to the curved fit (both real; U5).
  Under real clouds at the training AOIs it adds nothing that could be told from chance (+0.06 dB; AA5). So with other
  dates at hand the radar image matters less than it does to the network.
- **An image of the same days is worth most.** One taken 2 to 10 days away brings the fill +3.04 dB closer where it
  shows the ground, though it is partly cloudy itself (real; U9). At the 23 training AOIs, with the curved fit, it is
  +3.33 dB, at every one of them (real; AA10). Pasted in as it is, it is 4.39 dB worse than the fill without it (U10;
  3.43 dB at the training AOIs, AA11): light, haze and water change within days. From 75 days on, one more image adds
  0.1 to 0.2 dB.
- **It can say how good it is.** From its misfit on the visible ground it tells its own PSNR to 1.0 dB on average under
  a drawn 25 % cloud on validation, and within 2.5 dB in 85 % of the 194 scenes drawn by lot. Under real clouds this
  cannot be checked.
- **Land cover gains with it.** The map after this fill beats the map with the gap left open by +0.244 mIoU with a
  class-balanced classifier and by +0.191 with the classifier used above (both real; U12). Under real clouds the leads
  are +0.277 and +0.161, but on 4 of 6 AOIs only (suggestive; U13). With the curved fit they are +0.286 and +0.180 and
  count as real by our rule, on 4 and 5 of 6 AOIs; the exact sign-flip test over the 6 AOIs does not confirm it (p =
  0.16 and 0.09), and Dubai carries much of the first. At the 23 training AOIs, with classifiers that never saw the
  region, both leads are settled: +0.263 and +0.255 mIoU, ahead at 18 and 19 AOIs (real, exact p < 0.0001; AA6). For
  an average AOI the gain is half as large (+0.143 and +0.132), because bare land and water gain most and few AOIs
  have much of them.
- **For a map, old maps are the better start.** Dynamic World's maps of the other dates, corrected by today's radar
  and the filled image, agree better with Dynamic World's map of the day than the map after the fill does: +0.110
  mIoU, and +0.193 under real clouds (both real; U14). Against the old maps alone the correction helps only where no
  later date exists (+0.070, real; U16); otherwise it is negligible (U15). At the training AOIs under real clouds the
  lead over the map after the fill is +0.121 (real; AA7), over the old maps alone +0.034 on all pixels together and
  +0.006 for an average AOI (suggestive; AA8). Input and reference are the same product here, so part of this lead is
  Dynamic World agreeing with itself.
- **It is no tool for finding change.** Only 24 % of the new built-up pixels under a cloud are found, against 62 % on the
  true image; the other dates show the ground as it was.

### 1.9 Post hoc: where a place changed, and since when (val and held-out regions; never scored on test)
Section 1.4 compares two dates under cloud. For cloud-free series the web app also names the places that changed, until
December by hand-set thresholds on NDVI and radar that nobody had checked. We measured those, and put a statistical
reading in their place. For every pixel it weighs "one class on all dates" against "another class from some date on",
using the classifier's probabilities on every date, averages that over 20 m, adds how far the optical and the radar image
moved, and turns the sum into a likelihood with four numbers fitted on the 25 training AOIs. It is compared with Dynamic
World: did its class change too between the first and the last date, on pixels where it is sure of both? Numbers are
those of the reading in use since 30 December (claims V and X); 6 val AOIs, 5 of them with change.
- **The hand-set rules were mostly wrong.** Of the ground they marked, 15 % had changed, and 13 % of their hotspots
  hold up.
- **The new reading is right far more often, and shows less.** At a likelihood of 30 % or more, 74 % of the pixels shown
  had changed and 78 % of the hotspots hold up. Average precision rises by +0.268 [+0.121, +0.472] over the rules (real).
  It finds 27 % of all change; the rules found 42 %, by marking 15 % of every AOI. Against simply comparing two trained
  class maps the gain is noise (+0.029).
- **More dates tell when, not where.** Reading all dates does not rank change better than the first and the last alone
  (−0.010, noise). They give the date: 90 % of the pixels shown agree with Dynamic World on the first date with the new
  class.
- **In a new region it is right less often:** 45 % on the training AOIs, each read by networks trained without its region.
  New built-up ground is right in 63 % of the pixels, swaps between farmland and forest in 28 %; without the swaps it is
  61 %.
- **Two training recipes averaged read change better than one** on val (74 % right against 64 %; average precision +0.028
  [+0.012, +0.041]), by terms written down before. Most of the ten points come from one AOI with few pixels to judge, and
  in held-out regions it is a draw.

## 2. Discussion

**What the evidence supports.** A small SAR–optical fusion network gives a consistent reconstruction gain over a
Gaussian fill (+0.7 dB) on validation and on a held-out test split, for every seed. It survives dropping the AOIs that
overlap other splits. The gain is driven by SAR and by the mask-aware loss more than by architecture: early fusion led
the search, and the four finalists tied within the 0.10 dB MID.

**What it does not support.**
- *"Better reconstruction means better land cover."* The +0.7 dB buys +0.05 mIoU with an untuned classifier on val and
  test, and nothing in held-out regions. Once a classifier is fine-tuned on fills, the fill type matters less than
  whether there is a fill at all. Reconstruction quality is not the main bottleneck for cloudy land cover; SAR input
  and multi-date context move mIoU far more (−0.25 without SAR, +0.20 with stacked dates on val).
- *"Fusion makes change detection under cloud work."* It recovers +0.01 to +0.03 F1 of a signal that cloud largely
  destroys. No change claim is real on all val AOIs or on test (10 of 60 are real on val without Dubai).
- *"SAR is what makes the fill work."* SAR adds about 0.3 dB, but on test a no-SAR U-Net still beats the Gaussian fill.

**Why test agrees with val and not with LORO.** It is not nearness to training data: the test AOIs are as far from the
training AOIs as the val AOIs are, or farther (centre to centre: 3 km for the Dubai crop, 26–489 km for the rest; val 3
and 61–259 km). The two test AOIs nearest training have the smallest gains (exploratory, 7 AOIs).

A post-hoc check on train and val pixels (`docs/claims.md` section Q) separates the two other differences between the
protocols, the cloud masks and the model:
- *The masks do not matter.* The full model's gain on the 6 val AOIs changes by −0.11 to −0.02 dB between val and LORO
  masks (noise).
- *The model does.* On identical pixels of the 10 AOIs that neither model trained on, the full model beats the LORO fold
  models by +0.27 to +0.34 dB (real for all 3 seeds; +0.18 to +0.24 without Nagarjuna Sagar). The full model fits 21
  training AOIs from all six regions (4 more are held out to choose checkpoints); each LORO model fits 20–24 AOIs from
  the other five regions. Against a second LORO seed for the same folds the margin is +0.23 to +0.30 dB, still real
  for all 3 full seeds. Averaged over three LORO seeds it is +0.18 to +0.25 dB, real for all 3 full seeds; the third
  LORO seed alone trails the full model by only +0.04 to +0.11 (section Q.2).
- *Distance does not explain it.* The per-AOI effect does not grow with the extra distance to training (Spearman −0.14
  to +0.37, 10 AOIs).
- *Landscape similarity may (exploratory; section Q.1).* The effect tends to be larger where only the full model
  trained on a closer landscape: Spearman +0.55 by class mix and +0.64 by band medians (mean of seeds, 10 AOIs; Holm p
  0.09 and 0.10 over the two measures, the second chosen after the first). With the LORO side averaged over two seeds
  both weaken (+0.35 and +0.52), and over three seeds they stay there (+0.38 and +0.57; section Q.2). The largest single effect, Nagarjuna Sagar, is explained by neither, and
  much of it was the seed-0 LORO model.
- *Folds held out by landscape type do not separate type from region (post hoc; section Q.3).* Models trained without
  one landscape type (forest, water or agriculture; 20–23 training AOIs, three seeds) were scored on the same pixels.
  On the 7 unseen AOIs of those types, never seeing the type costs 0.17 dB more than never seeing the region
  (−0.03 to +0.36, noise); both trail the full model (by 0.38 and 0.21 dB, real). The expected positive difference is
  not shown, and the refuting one (≤ 0) is not seen. Water is the exception (+0.39 dB, 3 AOIs, real), but all three
  AOIs sharing the sign is what makes it real, one of them is +0.08, and the three LOLO water seeds range from +0.31
  to +0.61 dB in mean gain. A third LOLO seed (2026-12-21) changed no verdict; with two seeds the primary difference
  was +0.14 dB.

Val and test are both scored by the full model, so they measure transfer to new AOIs in regions the training set
covers; LORO measures transfer to a new region. This is the most likely reason test agrees with val, but it cannot be
checked on test. Reservoir AOIs (Nagarjuna Sagar on val, KRS on test) carry a large share of the gain on both splits, so
the AOI mix matters too.

**Fill or no fill, compared with prior work.** [Gu2022] found a small F1 gain from adding explicit cloud removal over a
classifier that learns to ignore clouds by itself (real clouds, patch-level labels, no confidence intervals; see
the Related work section). Our cloud-aware classifier is also given the cloud mask, and it leans the same way on test
only:
- on val, no fill vs the fusion fill is +0.020 mIoU (noise; +0.054, suggestive, without Dubai; B4);
- on test, no fill trails both fills (−0.050 vs the P2 CRCDNet fill, −0.059 vs the Stage A fill, both suggestive) and
  the Gaussian fill (−0.023, noise; T6);
- in LORO, no fill vs the Gaussian fill is −0.047 (noise; B4).

None of these differences is real under our AOI-level rule, and the sign changes between val and test. With 6–7 AOIs
per split, a few hundredths of mIoU is below what we can resolve. So our results neither confirm nor contradict
[Gu2022]. Both point to the choice between filling and not filling being a small effect next to SAR input (−0.253 on
val and −0.281 on test without it, real; B7, T7). One practical difference is real: a classifier fine-tuned on fills
comes to depend on them (−0.139 on val and −0.165 on test without a fill; B6, T9), so a no-fill fallback needs a
classifier trained for it.

**Practical reading.** For mapping under cloud with these models:
- where other clear images of the place exist, use them first: on val that is worth 6.9 dB over the Gaussian fill, where
  the fusion fill is worth 0.7 dB, and it is the only fill after which land cover was clearly better than with the gap
  left open (section 1.8; post hoc, val only);
- without them, use a fusion fill rather than a Gaussian fill when the current SAR image is available;
- prefer SAR-aware classifiers and multi-date context, which move land cover more than the choice of fill;
- to find change in clear images, weigh the class probabilities of all dates rather than thresholds on an index, and take
  the result as places to look at, not as an amount of change (section 1.9; post hoc);
- fall back to a Gaussian fill when the current SAR image is missing. A model trained with radar dropout (v2, section
  1.7) stays above the Gaussian fill there on val (+0.29 and +0.25 dB), but that is post hoc, two seeds, val only.

**Threats to validity** are listed in the Limitations section:
- weak DW labels (especially bare vs built in desert cities, and `kutch_flats`, where 55 % of test pixels fall below DW's
  confidence threshold);
- synthetic clouds (post-hoc checks with real clouds keep the fill gain on val, and +0.31 dB out of region, suggestive;
  sections R and AA of `docs/claims.md`);
- 6–7 AOIs per split, so AOI-level CIs are wide;
- the split overlaps above;
- CPU-sized models.

## 3. Conclusion
On 38 AOIs, a CPU-sized SAR–optical fusion model fills cloud gaps measurably better than a Gaussian fill (+0.7 dB
PSNR, confirmed on a pre-registered test split and, post hoc, on real clouds over the validation AOIs), but most of
that gain does not reach land-cover maps or change
detection. SAR availability, not reconstruction quality, decides how usable cloudy scenes are. The out-of-region gap
(+0.19 dB in LORO vs +0.7 dB on val and test) is a training-coverage effect: on identical pixels, a model that saw no
AOI from the target region gains about 0.2 dB less (post hoc; averaged over three LORO seeds). The larger lesson came
after the test run: a plain regression on other dates of the same place, which needs no training, fills the same gaps
5.9 dB better than the network on validation, and 3.5 dB better at 97 places drawn by lot with a single date of another
season. So a single-date network is mainly of use where such dates are missing. At those places the network itself
keeps +0.5 dB over the Gaussian fill, whatever the distance to its training sites. Which regions or
landscape types close that gap is the main question for follow-up work. A first exploratory check leaned towards
landscape similarity, and folds held out by landscape type do not settle it: on 7 unseen AOIs, losing the landscape
type and losing the region cost about the same (difference +0.17 dB, noise; water alone +0.39 dB on 3 AOIs).
