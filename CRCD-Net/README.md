# CRCD-Net: SAR–optical fusion for cloud gap-filling and land-cover change

CRCD-Net fills cloud gaps in Sentinel-2 optical imagery using Sentinel-1 SAR, maps land cover in five
classes (Forest, Agriculture, Urban, Bare Land, Water), and tracks land-cover change across dates. The
research question is whether SAR-based gap-filling helps the downstream land-cover map more than two simpler
options:

- a strong spatial **Gaussian fill**, which uses no SAR;
- a **cloud-aware classifier** that skips filling and is simply told where the cloud is.

> **What the numbers mean.** Land-cover and change scores measure **agreement with Google Dynamic World**
> (a pretrained model, used as weak labels), **not accuracy against ground truth**. Reconstruction scores
> come from **synthetic clouds on cloud-free scenes**. One post hoc check on real clouds covers only the 6 val AOIs (`docs/claims.md` section R). Validation has 6 AOIs, so
> confidence intervals are wide. See [`paper/limitations.md`](paper/limitations.md).

Status: the experiment program is finished (`docs/program_status.md`). The test split was used once, in the
signed-off Phase 5 run (2026-12-02): 9 of 11 pre-registered predictions pass (`docs/claims.md`, section P).
A second test AOI overlapping val was found afterwards; without both overlapping AOIs, 8 of 11 pass (post hoc, section P.1).
Post hoc, on train + val only, a search for a better fill (program M, `docs/claims.md` section S) chose a candidate
"v2" (3000 iterations, radar dropout) on val. Its clearest gain is with the current radar image missing: it stays above the Gaussian fill there on all 3 seeds, which the Stage A model does not. Its
out-of-region check (LORO, 2 seeds, mean +0.05 dB against the Stage A recipe) kept it, and a third seed added later
agrees (+0.05 dB [−0.05, +0.23] over three, noise: no worse, not shown better). Since 2026-12-28 it is
the web app's default fill, labelled post hoc and never scored on test. The study's results stay the Stage A model's,
which is still the Streamlit dashboard's default.

## Quick start

```bash
pip install -r requirements.txt        # pinned; torch is NOT included (install it to use the trained models)
pip install torch                       # CPU build is enough
streamlit run dashboard/Home.py         # the app (see "Dashboard" below)
python -I -m pytest -q tests/           # tests (some read the result files in logs/)
```

Python 3.11+ (developed on 3.14, CPU only). Live Earth Engine pulls need an authenticated `earthengine-api`
session or a service account in Streamlit secrets (`.streamlit/secrets.toml.example`). The cached GeoTIFFs in
`data/` need neither.

## Repository map

| path | what it is | main entry points |
|---|---|---|
| `gee_data_collection.py`, `pull_training_aois.py` | Earth Engine acquisition: S2 B2/B3/B4/B8 (cloud-masked median, ±45 days) and S1 VV/VH (IW, speckle-filtered), on one UTM grid at 10 m | `python -u pull_training_aois.py` |
| `validate_export.py`, `local_preprocessing.py`, `handoff.py`, `DATA_CONTRACT.md` | export validation gate, loaders, the `(H, W, C)` data contract | `get_training_pair(...)` |
| `land_cover.py`, `semantics/dw_labels.py` | Dynamic World snapshots, exported as 9-band probability GeoTIFFs and merged to 5 classes | `python -m semantics.dw_labels` |
| `data/` | cached `<aoi>_<date>_{S1,S2,DW}.tif` scenes, `temporal_dataset.py` | |
| `evaluation/splits.json` | **frozen** AOI split v2: 25 train / 6 val / 7 test | |
| `evaluation/fusion_selection.json`, `fusion/protocol.py` | protocol P2: a 4-AOI selection slice of train for all model selection | |
| `fusion/` | gap-filling models and trainers: CRCDNet (`train_fusion.py`), dual-encoder U-Net (`train_unet.py`), Stage A `FlexFusionNet` (`train_flex.py`), Gaussian-fill baseline (`train_fusion._gaussian_fill`) | `python -I -u fusion/train_unet.py --name ... --select-file evaluation/fusion_selection.json` |
| `fusion/eval_fusion.py`, `fusion/summarize_fusion.py` | post-hoc evaluation on val (cloud levels, class / AOI strata, paired bootstrap, downstream land cover) | `python -I -u fusion/eval_fusion.py --ckpt <pt> --name <id>` |
| `semantics/` | 5-class land-cover classifier trained on DW weak labels, with random optical masking (so it also works with no fill), plus the rule-based fallback and the known-story check | `python -m semantics.train_classifier --name <id> --select-file ...` |
| `evaluation/landcover_benchmark.py` | the pipeline benchmark: Gaussian fill vs fusion fill vs no-fill cloud-aware classifier (and true optical as an upper bound), scored vs DW | `python -I -u evaluation/landcover_benchmark.py --name <id> --fusion <pt...> --clf <pt...>` |
| `evaluation/diagnose_bare_land.py` | why Bare Land drops under fusion (Dubai) | |
| `evaluation/loro.py`, `evaluation/loro_gap.py`, `evaluation/loro_landscape.py`, `evaluation/loro_seed_check.py`, `evaluation/lolo.py` | leave-one-region-out folds and evaluation (Stage D), the post-hoc LORO vs val analyses on train + val (`docs/claims.md` sections Q, Q.1 and Q.2), and leave-one-landscape-out folds (post hoc; `docs/experiments.md`) | `python -I evaluation/loro_gap.py --full fullA_s0` |
| `evaluation/stats.py` | paired scene / AOI-cluster bootstrap, Holm/BH, effect sizes, the "real vs noise" rule; reads saved results only | `python -I evaluation/stats.py logs/eval_<id>_val.json` (two checkpoints: `A --vs B`, with `--downstream` for land cover) |
| `evaluation/m_decide.py`, `evaluation/stress_vs.py`, `evaluation/loro_vs.py`, `tools/job_queue.sh`, `tools/check_jobs.py`, `tools/start_queue_workers.ps1` | program M (post hoc): the v2 decision rule, two stress files compared on identical pixels, a recipe's LORO folds against the Stage A recipe's, the job queue that ran them, and a check that no unfinished training can be scored | `python -I evaluation/m_decide.py decide`; queue list `logs/postP5/queue/jobs.tsv`, checked with `python -I tools/check_jobs.py`; restart after a shutdown: `docs/program_status.md` |
| `make_figures.py` | every report figure plus a CSV table per figure, from the result files in `logs/` (no compute) | `python -I make_figures.py` → `figures/` |
| `change_detection/`, `provenance/`, `run_pipeline.py`, `run_provenance_pipeline.py` | 2-date change maps, and the multi-date provenance pipeline (transitions, persistence, sensor evidence, hotspot priority) behind the dashboard | `run_provenance_pipeline(aoi, dates=...)` |
| `evaluation/benchmark_suite.py` | the dashboard's 7-stage ablation of the provenance pipeline (not the land-cover benchmark above) | |
| `program/` | the job runner for the long CPU program (one job at a time, resumable) | `python -I -u program/run_jobs.py` |
| `dashboard/` | Streamlit app (below) | `streamlit run dashboard/Home.py` |
| `web/`, `backend/web/`, `backend/api/web_routes.py` | the web app (React + MapLibre front end, Flask API); see [Web app](#web-app) and `docs/webapp.md` | `python -m flask --app app run --port 5000`, then `cd web && npm run dev` |
| `app.py`, `backend/`, `config.py` | small Flask API with analysis history (`/api/...`); not needed by the dashboard | `python app.py` |
| `logs/` | experiment outputs: `eval_*_val.json`, `landcover_benchmark_*_val.json`, `bare_land_*`, `story_*`, training summaries, `stageA/` | |
| `docs/` | `claims.md` (every claim with its verdict), `final_protocol.md` (frozen before the test run), `experiments.md` (run log), `program_status.md`, `MODEL_CARD.md`, `DATA_CARD.md`, `ML_TRAINING_GUIDE.md`, `proposals/`, `helper_notes.md` | |
| `paper/` | report drafts: introduction, related work, methods, results and discussion (with an abstract), limitations, references (val, LORO and test numbers filled); `paper/report.md` is assembled from them | `python -I tools/build_report.py` (checks that every citation is verified and no TODO is left) |
| `tests/` | pytest suite | `python -I -m pytest -q tests/test_<name>.py` |

## Web app

The main interface (`docs/webapp.md` has every page, endpoint, guard and test). Run the API with
`python -m flask --app app run --host 127.0.0.1 --port 5000`, then `cd web && npm install && npm run dev`; or
`cd web && npm run build` and open http://127.0.0.1:5000/app/.

- **Explorer**: one train or val site and date; hide a synthetic cloud, or pick one of the real cloudy scenes, and
  compare the Gaussian fill, the fusion fill and the no-fill classifier. The ZIP download has the images, the scores
  and GeoTIFFs on the input's grid (fills, land-cover maps, the hidden mask).
- **Change**: two dates' land-cover maps, the change by type with areas in km², and a ZIP with the maps as
  GeoTIFFs and the transitions as CSV.
- **Provenance**: the rule-based multi-date screening (never evaluated; the page says so).
- **Evaluation**: every saved score with its 95% interval, including how far the gain carries (real clouds, unseen
  regions, unseen landscape types, missing radar).
- **Any area**: pull Sentinel-1, Sentinel-2 and Dynamic World for a box anywhere from Earth Engine, then search it
  for real cloudy dates and fill them. Live areas are outside the study: an illustration, never evidence.

The 7 test sites are never shown or served. Every score is agreement with Dynamic World (or with a clear image), not
ground truth.

## Dashboard

`streamlit run dashboard/Home.py` opens a dark-themed multi-page app:

- **Home**: pick a demo AOI (or a custom location, with live GEE if enabled) and run the multi-date provenance
  pipeline.
- **Results**: fused images, semantic and persistence maps, sensor evidence, and prioritised hotspots.
- **Baseline 2-Date Analysis** and **Research Ablation Suite**: the 2-date pixel-difference baseline, and the
  provenance ablation.
- **Method Comparison** (`dashboard/pages/4_Method_Comparison.py`): puts a synthetic cloud on a train or val
  scene and shows three pipelines side by side, each with its land-cover map, agreement with DW on the hidden
  pixels, charts, a map view, and a ZIP download:
  1. **baseline**: Gaussian fill, then the trained classifier;
  2. **trained fusion**: a fusion checkpoint fills the gap, then the same classifier;
  3. **cloud-aware classifier**: no fill; the classifier gets the cloudy optical, the SAR and the cloud mask.

  Checkpoints are configurable on the page or with `CRCD_FUSION_CKPT` / `CRCD_CLASSIFIER_CKPT`. The defaults
  are the first file that exists, in this order:
  - fusion: Stage A finals `fusion/weights/stageA/r2_*.pt` (the winner first), then program M's post-hoc v2
    candidate `fusion/weights/postP5/m3_long3k_sardrop_s*.pt`, then `fusion/weights/exp/p2_crcdnet_s*.pt`, then
    the other P2 runs, then `e01_crcdnet_v2.pt`;
  - classifier: `semantics/weights/exp/c01_p2_saropt_s*.pt`, then `semantics/weights/classifier_dw.pt`.

  A missing checkpoint disables only its own method. Without a trained classifier, the fill methods fall back
  to the rule-based classifier, and the page says so. Test-split AOIs are not offered.

`dashboard/requirements.txt` pins the deployable app (no torch; the Method Comparison page then runs the
baseline with the rule-based classifier only).

## Reproducing results (no test split)

1. Fusion checkpoints (protocol P2): train on train minus the selection slice, select on the slice, and score
   val once with `fusion/eval_fusion.py`. The queued commands are in `docs/experiments.md`, and
   `program/run_jobs.py` runs the whole queue.
2. Land-cover benchmark: `evaluation/landcover_benchmark.py` with the final fusion and classifier checkpoints.
3. Statistics: `python -I evaluation/stats.py logs/landcover_benchmark_<id>_val.json --per-class`.
4. Figures: `python -I make_figures.py` writes `figures/*.png` and `*.csv`, plus `figures/README.md` and a
   manifest.

## Honesty rules this repo follows

- Splits are by whole AOI; the test split is touched once, at the end, after sign-off.
- All model and configuration choices in final runs are made on the train-side selection slice (P2), not on
  val. The exploratory P1 runs (e01–e06) did look at val; this is a stated limitation.
- Every headline comparison is paired (same scenes, same masks), with an AOI-cluster CI and a documented
  verdict rule.
- Negative results stay in. Examples: the better fill buys only about +0.05 mIoU on val and test and nothing
  measurable out of region, and two of the eleven pre-registered test predictions failed (`docs/claims.md`).

## License

See `LICENSE`.
