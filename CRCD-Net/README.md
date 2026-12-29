# CRCD-Net: SAR–optical fusion for cloud gap-filling and land-cover change

Clouds hide the ground from a satellite's camera, but not from its radar. CRCD-Net fills the gaps in a Sentinel-2
image from a Sentinel-1 radar image and whatever is still visible around the cloud. It then maps land cover in five
classes (Forest, Agriculture, Urban, Bare Land, Water) and compares the maps across dates.

The research question is whether this fill helps the land-cover map more than two simpler options:

- a strong spatial **Gaussian fill**, which uses no radar;
- a **cloud-aware classifier** that skips filling and is simply told where the cloud is.

![The Explorer. Left of the divider a cloudy scene of Madikeri, right of it the same scene with its gaps filled by the model](docs/ui_design.png)

## How it works

![A scene with a gap, filled in three ways, a land-cover map from each, and the check against the clear image and Dynamic World](docs/workflow.png)

Radar and the cloudy image go in. Three ways of handling the gap are compared, with the same classifier after each. The
fill network is a U-Net that corrects the Gaussian fill: [its diagram](docs/architecture.png).

## What came out

Scores on hidden pixels under 25% cloud. The test sites were scored once, on 2 December 2026, against predictions
written down before.

| Question | Validation, 6 sites | Test, 7 sites |
|---|---|---|
| Is the fill closer to the true image than the Gaussian fill? | yes: +0.67 to +0.72 dB PSNR, real on 3 of 3 seeds | yes: +0.68 to +0.78 dB, real on 3 of 3 |
| Does it give a better land-cover map than the Gaussian fill? | +0.05 to +0.06 mIoU, real on 1 of 3 | +0.05 mIoU, real on 2 of 3 |
| Is filling better than skipping the fill? (earlier fusion network) | not shown: −0.02 mIoU, noise | not shown: +0.05 mIoU, suggestive |
| What does a missing radar image cost the fill? | 0.82 dB, real | 0.89 dB, real |

Nine of the eleven predictions held (eight without the two test sites that overlap a validation site). Two checks came
later, on training and validation sites only. Under real clouds the gain stays (+0.66 to +0.72 dB, real on 3 of 3
seeds). In regions the model never saw it shrinks to +0.17 to +0.29 dB, which is not established.

"Real" is a fixed rule about the interval, the size and the agreement between sites. Every claim, with its verdict, is
in [`docs/claims.md`](docs/claims.md).

> **What the numbers mean.** Land-cover and change scores measure **agreement with Google Dynamic World**, a
> pretrained model used as weak labels, **not accuracy against ground truth**. Reconstruction is scored on clouds drawn
> over clear scenes. With 6 and 7 sites the intervals are wide. See [`paper/limitations.md`](paper/limitations.md).

## Quick start

Python 3.12 or newer (developed on 3.14, CPU only) and, for the web app, Node.js.

```bash
pip install -r requirements.txt     # pinned; without torch
pip install torch                   # needed to run the trained models; the CPU build is enough

cd web && npm install && npm run build && cd ..
python app.py                       # http://127.0.0.1:5000/app/
```

`python -I -m pytest -q tests/` runs the tests. `requirements-lock.txt` has the exact versions of the study.

Git holds the code, the scores and three demo sites. The other scenes and the weights are too large: pull and train
them again with [`docs/reproduce.md`](docs/reproduce.md). Only Earth Engine needs an account, your own.

## Web app

Six pages. The guide, the API and the safeguards are in [`docs/webapp.md`](docs/webapp.md).

- **Home**: one real cloudy scene, as cloud, radar, fill and clear day; what the scores show; the sites.
- **Explorer**: hide part of a site under a drawn cloud, or take a real cloudy scene, and compare the Gaussian fill,
  the fusion fill and no fill. The result downloads as images, scores and GeoTIFFs.
- **Change**: the land-cover maps of two dates, and what changed, in km².
- **Provenance**: rule-based screening over many dates. It was never evaluated, and the page says so.
- **Evaluation**: every saved score with its 95% interval, the unfavourable ones included.
- **Any area**: pull a box anywhere on Earth from Earth Engine and fill its clouds. Outside the study: an illustration,
  never evidence.

The app's default fill is a later model, "v2". It was chosen after the test run, on validation, and was never scored on
test. Its one clear gain is with the radar image missing. The study's results are the earlier model's, which the app
also offers. The 7 test sites are never shown or served.

An older Streamlit dashboard is still there: `streamlit run dashboard/Home.py`.

## Repository map

### Data

| Path | What it is |
|---|---|
| `gee_data_collection.py`, `pull_training_aois.py`, `land_cover.py` | Earth Engine export: Sentinel-2 (B2, B3, B4, B8; cloud-masked median, ±45 days), Sentinel-1 (VV, VH) and Dynamic World, on one 10 m grid |
| `data_tools/real_cloud_export.py` | export of real cloudy scenes ([guide](docs/real_clouds.md)) |
| `validate_export.py`, `local_preprocessing.py`, `handoff.py`, `DATA_CONTRACT.md` | the check every export must pass, the loaders, and the shape of the arrays |
| `data/` | the scenes, `<site>_<date>_{S1,S2,DW}.tif` |
| `evaluation/splits.json`, `evaluation/fusion_selection.json` | the frozen split by site (25 train, 6 validation, 7 test), and the 4 training sites used to choose models |

### Models

| Path | What it is |
|---|---|
| `fusion/` | gap filling: the networks, their trainers (`train_flex.py` made the study's model), the Gaussian fill, and the scoring in `eval_fusion.py` |
| `semantics/` | the land-cover classifier, trained on Dynamic World with parts of the image hidden, and the rule-based fallback |
| `change_detection/`, `run_pipeline.py` | change between two dates |
| `provenance/`, `run_provenance_pipeline.py` | the rule-based screening over many dates |

### Evaluation

| Path | What it is |
|---|---|
| `evaluation/*_benchmark.py`, `stress_test.py`, `real_cloud_eval.py` | the benchmarks: land cover, classifiers, change, missing inputs, real clouds |
| `evaluation/loro*.py`, `lolo.py`, `folds/` | held-out regions and landscape types |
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
