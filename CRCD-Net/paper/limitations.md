# Limitations (draft)

> Val and LORO numbers filled on 2026-11-27 (`docs/claims.md`); test numbers from the one Phase 5 run added 2026-12-04 (`docs/claims.md` section P). Each limitation says what it affects and what we
> did about it. Keep this section in the final report even if the results look good.

## 1. Weak labels: agreement with Dynamic World, not accuracy
Every land-cover and change score is computed against **Dynamic World** [Brown2022], a pretrained model, merged
to five classes. It is not human-interpreted reference data. Dynamic World has class-specific biases of its own
[Venter2022]. So:
- our scores measure **agreement with Dynamic World**, and we never call them accuracy;
- a classifier trained on these labels can at best reproduce Dynamic World, plus whatever SAR adds under cloud
  [Schmitt2020];
- a method that is *more right than Dynamic World* somewhere is scored as wrong there.

Low-confidence labels (merged top probability < 0.5) are ignored, so classes that Dynamic World finds hard
(often Agriculture vs Forest, and Bare Land vs Urban in arid towns) are under-represented in the scores. A
small, human-labelled reference sample per AOI, designed as [Olofsson2014] recommend, would be needed for
accuracy claims. That is out of scope here.

## 2. A small leak from val into model development
The exploratory P1 runs **e01–e06** picked checkpoints on val, and their val results were looked at before
protocol P2 existed. The P2 design (selection slice, ablation set, budgets) was fixed before any P2 result
existed, and every P2 and Stage A choice is made on the selection slice. But the people who designed P2 had
already seen P1's val numbers. So val is not perfectly clean. The leak is small (it fed only the design
choices, not checkpoint selection for any P2 run), but it is real. The test split, used once in Phase 5,
is the clean estimate: there the gain is +0.68 to +0.78 dB, as on val. Leave-one-region-out CV, which never selects on its held-out region, gives a
smaller reconstruction gain than val: +0.19 dB against +0.69 dB (+0.41 dB on the same 6 AOIs; part of the gap is
the different AOI mix). It is negative in the two arid regions, with confidence intervals that include 0. Post hoc,
with three LORO seeds, the pooled gain is +0.17 to +0.29 dB (none real), northwest is negative for every seed, and
gulf is around zero (−0.18 to +0.08).
A post-hoc check on identical pixels (`docs/claims.md` section Q) shows that the same-AOI part is a model effect, not a
cloud-mask artefact. On the 10 AOIs that neither model trained on, the full model (trained on AOIs from all six regions)
beats each LORO fold model by +0.27 to +0.34 dB (real, 3 seeds), and a second LORO seed by +0.23 to +0.30 dB (real,
3 seeds; section Q.2). A third LORO seed came out about 0.2 dB better than the first two, so averaged over the three
LORO seeds the margin is +0.18 to +0.25 dB (real, 3 seeds): about 0.2 dB, and one LORO seed cannot size it.
The LORO models fit as many AOIs (20–24 vs 21).
So LORO and val measure different things: transfer to a region with no training data, and transfer to new AOIs in
regions the training set covers. A user mapping a new region should expect the LORO figure.

## 3. Synthetic clouds on cloud-free scenes
Clouds are **synthetic masks** (rectangles, plus smooth blobs during training) over **cloud-free** composites.
This gives an exact reference for every hidden pixel, but:
- there are **no real cloud edges, haze, thin cirrus or cloud shadows**. Real clouds also darken neighbouring
  pixels (shadows) and contaminate the "visible" optical, which our setup never does;
- the visible optical around a synthetic cloud is perfectly clean, which flatters every fill (the Gaussian
  fill most of all);
- the S2 inputs are ±45-day median composites, smoother than a single real acquisition;
- the cloud-aware classifier is told the exact cloud mask, whereas real cloud masks have errors.

We did **not** build a cloud-shadow module, because it could not be evaluated fairly without inventing a shadow
simulator. Results transfer to real clouds only to the extent that real cloud masks are accurate and real
clouds behave like opaque holes. A first post hoc check on real clouds, on val only (claims R), keeps the main fill result:
- **Real cloudy scenes:** with the cloudy scene's own cloud and shadow mask, scored against the nearest clear acquisition 2–10 days away, the Stage A gain over the Gaussian fill is +0.66 to +0.72 dB (real for all 3 seeds).
- **Real mask shapes:** cut into clear val scenes, the gain is +0.71 to +0.81 dB.

It covers only 6 val AOIs that were also used for model selection. Absolute PSNR drops by about 2.3 dB, and the model loses to the Gaussian fill on three scenes, all in Dubai. The land-cover advice (do not fill before classifying) holds in direction but is only suggestive.

A second check (2027-01-01, claims AA) took 92 real cloudy scenes at 23 training AOIs. Networks trained without the
region gain +0.31 dB [+0.03, +0.54] over the Gaussian fill there (suggestive). Both checks share three limits:
- the reference is a clear image of another day, so what changed in between counts as an error of every fill;
- only scenes with a clear image within 15 days count, so the monsoon is hardly in them (11 of the 92 are from June to
  September);
- the cloud masks are a product's. On 28 of the 92 scenes, and on 7 of the 24, there is thin haze at most under the
  mask.

A wider test on real clouds (for example the SEN12MS-CR family [Ebel2021, Ebel2022]) is future work.

## 4. Six validation AOIs: wide confidence intervals
Val has **6 AOIs** (24 scenes, final; test has 7 AOIs and 26 scenes). Scenes from one AOI are correlated, so the
honest unit is the AOI:
- AOI-cluster bootstrap CIs are wide, and with ~6 clusters the bootstrap itself is anti-conservative
  [Cameron2008];
- the exact AOI sign-flip test cannot give p below 2/64 ≈ 0.031. So a family of two or more claims can
  **never** pass Holm on that test alone, even if every AOI agrees;
- "no significant difference" mostly means "not enough AOIs to tell". It is not evidence of equivalence.

We report effect sizes and per-AOI directions next to every p-value, and label results with the documented
real / negligible / suggestive / noise / insufficient rule (`evaluation/stats.py`).

## 5. Val Bare Land is effectively one AOI (Dubai)
Almost all val Bare Land pixels come from `dubai_islands_v2`: 99.2 % of the labelled val Bare Land pixels
(`evaluation/folds/aoi_meta.json`), and about 99 % of the hidden ones (`logs/bare_land_*_val.json`). Any Bare Land result on val is
therefore a single-scene-family result:
- the Bare Land drop under fusion (fills are too dark on bright sand and drift towards Water and Urban) is a
  real finding **for Dubai**, and we cannot say how general it is;
- the statistics rule marks per-class Bare Land claims on val as **insufficient** by design;
- on test (counted after Phase 5), Bare Land is 7 % of labelled pixels, 74 % of it from `kutch_flats` and 22 % from the Dubai
  crop, so test Bare Land is mostly not Dubai. `kutch_flats` also has the least confident labels (55 % of its pixels fall
  below DW's 0.5 top probability).

## 6. CPU-only training, small models
Everything was trained on one laptop CPU:
- the models are small (classifier 1.1 M parameters; fusion models up to 66.8 M for the Stage A winner) and
  trained for 1500–3000 iterations, far below what
  cloud-removal networks in the literature use [Meraner2020, Ebel2021];
- the Stage A architecture search uses successive halving with short early rungs, which favours fast learners;
- loss presets were swept only on the top-3 architectures (we assume no strong architecture × loss
  interaction outside them);
- only rung-2 configurations have 3 seeds; earlier rungs are single-seed;
- the LORO fold models have one seed in Stage D. Two more seeds were trained post hoc for every fold. Seed 1 agrees
  with seed 0 on average (−0.03 dB over 28 held-out AOIs, noise), but seed 2 is better than both by 0.10 to 0.13 dB on
  all held-out AOIs and about 0.2 dB on the unseen ones (suggestive), and single AOIs' gains move by up to 1.7 dB
  between seeds (`docs/claims.md` section Q.2). So a pooled LORO number from one seed can be off by 0.1–0.2 dB, and a
  per-AOI one by much more;
- the leave-one-landscape-out models (post hoc, section Q.3) have three seeds and 1–3 target AOIs per landscape type.
  Their mean gain on a type's targets differs between seeds by up to 0.31 dB, so the per-type comparisons
  with the LORO models are fragile, and agriculture (1 AOI) cannot be tested;
- there is no perceptual loss (it would need a large pretrained download, and covers RGB only).

A GPU would let the same code train larger models for longer. The conclusions are about **small models on
this data**, not about SAR–optical fusion in general.

## 7. Other limitations
- **Region and season:** 38 AOIs in India and the UAE, mostly dry-season dates. No monsoon-cloud scenes, which
  is exactly where SAR should help most.
- **More training places did not settle the land cover.** With 75 places drawn by lot added, one classifier recipe agrees
  better with Dynamic World in regions left out of training, 0.817 against 0.768 mIoU on clear images, but at 8 of 25
  sites only, and almost all of the gain comes from one of them (post hoc, `docs/claims.md` section Y). It was not adopted,
  and how much training data this task needs stays open.
- **Dynamic World single-scene labels vs composite inputs:** labels come from one Dynamic World scene near
  the target date, while the inputs are ±45-day composites. Some label noise comes from this date mismatch.
- **Change detection** is evaluated against Dynamic World's own change, so label noise is doubled (both
  dates).
  - Dates of different seasons differ more: at six sites with pairs of both kinds, 12% of the ground changes its class
    between seasons and 8% within one (`logs/change_story/season_pairs.json`). Part of that is crops and leaves.
  - Even the clear-sky upper bound agrees weakly with it: urban-gain F1 0.09–0.19.
  - Each change type sits mostly in one val AOI: urban 51 % and water 84 % Dubai, forest loss 73 % Telangana.
  - So change CIs rest on 3–6 AOIs. The known-story checks (`semantics/story_check.py`) are few, and two of the three
  stories are training AOIs for the shipped classifier.
- **Multiple comparisons across tables:** Holm is applied per reported table (family), not across the whole
  report.
- **The empty border of the exports.** Every exported scene has a frame a few pixels wide of exact zeros, and the
  study's valid mask counts it as ground (1.2 % of the val pixels). A post hoc check on val (`docs/experiments.md`
  section N) shows that the headline gain does not come from it: at 25 % cloud it is +0.66 to +0.68 dB with the frame
  treated as missing data, +0.67 to +0.72 dB as scored. The apparent growth of the gain with cloud cover does come from
  it: at 60 % cloud +0.63 to +0.67 dB instead of +0.78 to +0.90. The test scenes most likely have the frame too; that was
  not checked, because the test split is spent.
- **Dashboard illustrations** run on one scene and one mask. They show behaviour, not evidence.
- **The post-hoc search for a better fill (program M; `docs/claims.md` section S)** came after the test split was
  spent. Three recipe changes were compared on the same 6 val AOIs that chose the Stage A model, with 2 seeds each, and
  a v2 was picked by a rule written before any run. v2 has no test score, and its val numbers include selection on
  val. Its only check on held-out ground is LORO on train + val. Every claim in this report is the Stage A model's.
  That LORO check kept it as the web app's default fill (2026-12-28: seed mean +0.05 dB against the Stage A recipe,
  within the 0.10 dB tolerance), which is a check that it does no worse out of region, not evidence that it does
  better. A third LORO seed, added after the decision, says the same: +0.05 dB [−0.05, +0.23] over three seeds (noise),
  most of it from one desert site. A user of the web app therefore sees, by default, a fill model with no test score. A third seed, trained after
  the decision, shrinks v2's one apparent advantage (the current radar missing) to noise against the Stage A model
  (+0.11 dB); what holds on all three seeds is only that v2 stays above the Gaussian fill there.
- **The fill from other dates (`docs/claims.md` sections U, Z and AA)** also came after the test split was spent, and has no test
  score. Its details were chosen on training AOIs, but the classifier and the use of several images of the same days
  were chosen on the scenes that are reported.
  - The six val AOIs have four clear dates each, mostly of the same season and two years apart. With one other date from another part of the year, at 97 places drawn by lot, the gain over the Gaussian fill is +3.97 dB instead of +6.60 (post hoc, `docs/claims.md` Y3; +4.50 instead of +6.94 with the curved relation of section Z). In a monsoon series,
    where every date is cloudy, the fill may do worse.
  - The step from a straight to a curved relation was chosen on the training AOIs and on 75 of those places. It is
    established at the 24 others (+0.36 dB) and only suggestive on val, drawn and real clouds alike. Under real clouds at
    23 training AOIs it is established (+0.39 dB, claims AA), but those AOIs had a part in that choice.
  - It shows the ground as the other dates know it, so it misses what changed under the cloud.
  - The gain from images of the same days rests on neighbours 2 to 10 days away, with 3 pairs between 11 and 74 days.
    That several of them are better than one rests on 4 images at 2 places.
  - The study was designed around a single date. A comparison with methods that use other dates belonged in the
    pre-registered protocol, and was not there.
- **The change reading of the web app (`docs/claims.md` sections V and X)** was made after the test run as well and
  measured on val, several times by now: after each change in how the classifier's runs are read together, and once
  more without the swaps between farmland and forest. It is right about five times as often as the hand-set rules it
  replaces (74% against 15% of the pixels shown), and shows a quarter of what changed for Dynamic World.
  - Five AOIs have any change to find, and one of them, with few pixels to judge, makes up most of the last step from
    64% to 74%. At two of them most change is Dynamic World moving between Agriculture and Forest.
  - In a region its networks never saw, 45% of what it shows is right. Swaps between farmland and forest are the weak
    kind (28%); without them it is 61%.
  - Its first classifier was picked on the same AOIs.
- **The map of likely mistakes in a land-cover map** (`docs/claims.md` section X) keeps its word on val for three of five
  ways to handle a drawn cloud and for one of five under real clouds. It is drawn only there.

## Phase 5: what the one test run changed (2026-12-02; `docs/claims.md` section P)
- The reconstruction gain is val-sized on test (+0.68 to +0.78 dB, real for all 3 seeds), not LORO-sized (+0.19;
  +0.17 to +0.29 over three LORO seeds).
  Why test agrees with val and not with held-out regions cannot be tested on test (spent). It is not proximity: test AOIs
  are as far from the training AOIs as val's or farther (centre to centre, 3 km for the Dubai crop and 26–489 km for the
  rest; val 3 and 61–259 km). The post-hoc check above (`docs/claims.md` section Q) points to training coverage: on identical train + val pixels
  a model trained without the AOI's region gains about 0.2 dB less, and val and test are both scored by a model trained
  on all six regions.
- **Land cover depends on the split.** The Stage A fill beats the Gaussian fill on test mIoU (+0.046 to +0.049, real
  for 2 of 3 seeds) as on val, but not in LORO. No fill trails both fills on test, the opposite of val's lean without Dubai.
- **"SAR is what makes the fill work" is too strong.** On test the U-Net without SAR still gains +0.20 dB (real).
  SAR adds about 0.3 dB on both val and test; that difference is unpaired and not tested.
- **The multi-date classifier's gain shrinks** to +0.052 mIoU on test (suggestive), a quarter of val's.
- **A second test AOI overlaps val** (found 2026-12-05): `bailadila_mining_test` contains val `custom_18p6600_81p2000`, and
  2 of their 4 dates are identical. Only the Dubai crop was pre-registered for exclusion. Post hoc, without both, 8 of 11
  predictions pass: T9 (−0.111 mIoU) is no longer real with 5 AOIs, though its CI excludes 0.
- The test split is now spent. Any model or threshold changed after 2026-12-02 has no clean test estimate.
