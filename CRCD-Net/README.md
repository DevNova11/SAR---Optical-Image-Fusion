# CRCD-Net: SAR–optical fusion for cloud gap-filling and land-cover change

Clouds hide the ground from a satellite's camera, but not from its radar. CRCD-Net fills the gaps in a Sentinel-2
image from a Sentinel-1 radar image and whatever is still visible around the cloud. It then maps land cover in five
classes (Forest, Agriculture, Urban, Bare Land, Water) and compares the maps across dates.

The research question is whether this fill helps the land-cover map more than two simpler options:

- a strong spatial **Gaussian fill**, which uses no radar;
- a **cloud-aware classifier** that skips filling and is simply told where the cloud is.

![The Explorer. Left of the divider a cloudy scene of Madikeri, right of it the same scene with its gaps filled from other dates and radar](docs/ui_design.png)

## How it works

![A scene with a gap, handled in four ways, a land-cover map from each, and the check against the clear image and Dynamic World](docs/workflow.png)

Radar and the cloudy image go in, and the same classifier maps the result of every way of handling the gap. The study
compared three of them: its fill network, a U-Net that corrects the Gaussian fill ([its diagram](docs/architecture.png)),
the Gaussian fill, and no fill. The fourth, a fill from other dates of the same place, was added after the test run.

## What came out

Scores on hidden pixels under 25% cloud. The test sites were scored once, on 2 December 2026, against predictions
written down before.

| Question | Validation, 6 sites | Test, 7 sites |
|---|---|---|
| Is the fill closer to the true image than the Gaussian fill? | yes: +0.67 to +0.72 dB PSNR, real on 3 of 3 seeds | yes: +0.68 to +0.78 dB, real on 3 of 3 |
| Does it give a better land-cover map than the Gaussian fill? | +0.05 to +0.06 mIoU, real on 1 of 3 | +0.05 mIoU, real on 2 of 3 |
| Is filling better than skipping the fill? (earlier fusion network) | not shown: −0.02 mIoU, noise | not shown: +0.05 mIoU, suggestive |
| What does a missing radar image cost the fill? | 0.82 dB, real | 0.89 dB, real |

Nine of the eleven predictions held (eight without the two test sites that overlap a validation site). Three checks came
later, none of them on the test sites. Under real clouds the gain stays (+0.66 to +0.72 dB, real on 3 of 3 seeds). At
100 places in South Asia and Arabia, drawn by lot and never trained on, it is +0.53 dB (real). Trained without a whole
region, the model gains +0.17 to +0.29 dB there, and +0.31 dB under real clouds; neither is established.

"Real" is a fixed rule about the interval, the size and the agreement between sites. Every claim, with its verdict, is
in [`docs/claims.md`](docs/claims.md).

### Added after the test run: a fill from other dates

The study's network sees the cloudy day only. The multi-date fill also sees the same place on other dates, and fits
them to the ground still visible today (`fusion/multidate.py`; no trained weights). Scored on the 6 validation sites, at
97 places drawn by lot and, under real clouds, at 23 training sites (92 scenes; its settings were chosen there, under
drawn clouds). Never on the test sites:

| Question | Drawn 25% cloud | Real clouds: validation / training sites | Places drawn by lot, one other date, drawn 25% cloud |
|---|---|---|---|
| Is it closer to the true image than the Gaussian fill? | yes: +6.9 dB, real | yes: +5.2 / +4.0 dB, both real | yes: +4.5 dB, real |
| Is it closer than the study's network? | yes: +6.3 dB, real | yes: +4.5 / +3.3 dB, both real | yes: +4.0 dB, real |
| Is the land-cover map better than with the gap left open? | yes: +0.25 mIoU, real | yes: +0.29 / +0.26 mIoU, both real; 18 of 23 training sites gain, +0.14 on average | +0.17 mIoU at 73 places, not in forest (described, not tested) |

- A second image from the same ten days brings it another 3.3 dB closer where it shows the ground, even if it is partly
  cloudy itself: on validation, and again at all 23 training sites (both real).
- The best land-cover map under a cloud does not come from any fill. It starts from Dynamic World's maps of other dates
  and corrects them with today's radar and the filled image: 0.83 mIoU against 0.72. Part of that lead is the product
  agreeing with itself.
- It needs other images of the place, and it shows the ground as they know it: most new buildings under a cloud are
  missed.

> **What the numbers mean.** Land-cover and change scores measure **agreement with Google Dynamic World**, a
> pretrained model used as weak labels, **not accuracy against ground truth**. Reconstruction is scored on clouds drawn
> over clear scenes. A cloud level is the least they hide: at 25% it is 30% of a validation scene on average. With 6 and 7
> sites the intervals are wide. See [`paper/limitations.md`](paper/limitations.md).

## Quick start

Python 3.12 or newer (developed on 3.14, CPU only) and, for the web app, Node.js.

```bash
pip install -r requirements.txt     # pinned; without torch
pip install torch                   # needed to run the trained models; the CPU build is enough

cd web && npm install && npm run build && cd ..
python app.py                       # http://127.0.0.1:5000/app/
```

`python -I -m pytest -q tests/` runs the tests. `requirements-lock.txt` has the exact versions of the study.

Git holds the code, the scores, three demo sites and two early networks. With these every page of the app works, but its
fills and maps are not the study's. The other scenes and weights are too large: pull and train them again with
[`docs/reproduce.md`](docs/reproduce.md). Only Earth Engine needs an account, your own.

## Web app

Six pages. The guide, the API and the safeguards are in [`docs/webapp.md`](docs/webapp.md).

- **Home**: one real cloudy scene under a divider, beside its radar, both fills and a clear day; what the scores show;
  the sites.
- **Explorer**: hide part of a site under a drawn cloud, or take a real cloudy scene, and compare five ways of handling
  the gap. The result downloads as images, scores and GeoTIFFs.
- **Change**: the land-cover maps of two dates, and what changed, in km².
- **Provenance**: where a site changed over up to eight dates, since when, and how likely that is, with the measured record
  beside it. The hotspots download as CSV, GeoJSON and GeoTIFF.
- **Evaluation**: every saved score with its 95% interval, the unfavourable ones included.
- **Any area**: pull a box anywhere on Earth from Earth Engine and fill its clouds, those of the newest image included.
  Outside the study: an illustration, never evidence.

The app shows more than the study tested. Besides the multi-date fill and the updated map, its default network is a
later one, "v2", chosen on validation after the test run and never scored on test. Its one clear gain is with the radar
image missing. The study's results are the earlier network's, which the app also offers. The 7 test sites are never
shown or served.

An older Streamlit dashboard is still there: `streamlit run dashboard/Home.py`.

## Repository map

### Data

| Path | What it is |
|---|---|
| `gee_data_collection.py`, `pull_training_aois.py`, `land_cover.py` | Earth Engine export: Sentinel-2 (B2, B3, B4, B8; cloud-masked median, ±45 days), Sentinel-1 (VV, VH) and Dynamic World, on one 10 m grid |
| `data_tools/real_cloud_export.py` | export of real cloudy scenes ([guide](docs/real_clouds.md)) |
| `data_tools/more_sites.py`, `evaluation/more_sites.json` | 100 more places, drawn by lot after the study: 75 to learn from, 25 for a last check |
| `validate_export.py`, `local_preprocessing.py`, `handoff.py`, `DATA_CONTRACT.md` | the check every export must pass, the loaders, and the shape of the arrays |
| `data/` | the scenes, `<site>_<date>_{S1,S2,DW}.tif` |
| `evaluation/splits.json`, `evaluation/fusion_selection.json` | the frozen split by site (25 train, 6 validation, 7 test), and the 4 training sites used to choose models |

### Models

| Path | What it is |
|---|---|
| `fusion/` | gap filling: the networks, their trainers (`train_flex.py` made the study's model), the Gaussian fill, and the scoring in `eval_fusion.py`; `multidate.py` is the fill from other dates |
| `semantics/` | the land-cover classifier, trained on Dynamic World with parts of the image hidden, and the rule-based fallback; `train_soft.py` trains other recipes, of which the web app's change reading uses one beside the default; `updated_map.py` corrects old maps; `sureness.py` says how likely a class is right |
| `change_detection/`, `run_pipeline.py` | change between two dates |
| `provenance/` | change over many dates: `change_story.py`, the measured reading of the web app, and the hand-set rules of August, which `run_provenance_pipeline.py` and the Streamlit dashboard run |

### Evaluation

| Path | What it is |
|---|---|
| `evaluation/*_benchmark.py`, `stress_test.py`, `real_cloud_eval.py` | the benchmarks: land cover, classifiers, change, missing inputs, real clouds |
| `evaluation/loro*.py`, `lolo.py`, `folds/` | held-out regions and landscape types |
| `evaluation/multidate_eval.py`, `multidate_claims.py` | the fill from other dates and the updated map: scores, then verdicts |
| `evaluation/change_story_eval.py` | change over many dates: the fit, the scores and the verdicts |
| `evaluation/looks_eval.py`, `recipe_eval.py`, `adapt_eval.py` | the classifier read more than once, its training recipes side by side, and fitted to the scene it reads |
| `evaluation/sure_eval.py` | whether the land-cover map knows where it is wrong |
| `evaluation/more_eval.py` | the fills at the 100 places drawn by lot |
| `evaluation/stats.py` | intervals and verdicts from saved scores: `python -I evaluation/stats.py logs/eval_<run>_val.json` |
| `run_all.py`, `program/`, `tools/job_queue.sh` | the job runners: one job at a time, and they resume |
| `make_figures.py` | every report figure, with a CSV of its numbers, into `figures/` |
| [`logs/`](logs/), [`results/`](results/) | the saved scores: training and validation; the one test run |

### Apps and writing

| Path | What it is |
|---|---|
| `web/`, `backend/web/`, `backend/api/web_routes.py`, `app.py` | the web app and its API |
| `dashboard/`, `.streamlit/` | the Streamlit dashboard |
| `backend/{api/routes.py,controllers,database,services}` | an earlier API that keeps a history of analyses |
| [`docs/`](docs/) | the documents, with an index |
| [`paper/`](paper/) | the report drafts; `python -I tools/build_report.py` joins them into `paper/report.md` |
| `tools/` | helpers: the report, the diagrams, Home's example pictures, checks of the job queue, filling the app's cache before a talk (`warm_web.py`) |
| `tests/` | the tests |

## Rules this repository follows

- The split is by whole site, and the test split is used once, at the end.
- Final models are chosen on four training sites, never on validation. The first runs (e01–e06) did look at validation;
  that is a stated limitation.
- Every headline comparison is paired: same scenes, same clouds. Its interval is over sites, its verdict from a fixed
  rule.
- Unfavourable results stay in.

## Licence

MIT, see [`LICENSE`](LICENSE). The images contain modified Copernicus Sentinel data. The land-cover labels are Dynamic
World by Google and the World Resources Institute, CC BY 4.0.
