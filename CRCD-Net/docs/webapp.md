# CRCD-Net web app

## Web app

A Vite + React + TypeScript front end (`web/`) on a Flask JSON/PNG API (`backend/api/web_routes.py`, logic in
`backend/web/`). It replaces the Streamlit dashboard for day-to-day use; the Streamlit dashboard (`dashboard/`)
is untouched and still runs (`streamlit run dashboard/Home.py`).

### Pages

| Page | What it shows |
|---|---|
| **Overview** | A globe (NASA night lights in the dark theme, Esri imagery in the light theme) with the 31 train/val sites. Click a site: the globe flies to it and the orbit "lens" shows its coordinates, split, dates and footprint. Headline findings are read live from `logs/`: median PSNR gain of SAR + optical fills over the Gaussian fill, the no-SAR ablations, and the land-cover contrasts (no fill vs fills). The honest framing is shown up front: scores are agreement with Dynamic World weak labels, not ground truth. |
| **Explorer** | Site list (validation first), date picker, a satellite map with a server-rendered overlay (S2 true colour, S2 NIR false colour, S1 false colour, Dynamic World labels) and an opacity control, plus the same four layers as tiles. Below that is the **method comparison**: a synthetic-cloud slider (5 to 60 %), mask seed, method toggles and checkpoint pickers; it runs the Gaussian fill, the trained fusion fill and the cloud-aware no-fill classifier side by side, each with its filled optical, land-cover map and agreement map, a scores table, per-class IoU bars and the class mix under the cloud. Method land-cover maps can also be shown on the map. |
| **Any area** | Draw a box anywhere on the globe (or give a centre point and a size), pick a date range and 2 to 6 dates, and the server pulls Sentinel-2, Sentinel-1 and Dynamic World from Earth Engine with the study's recipe (`gee_data_collection.collect_date`, Dynamic World ±45 d on the S2 grid). One pull at a time, in the background, with progress. Areas are saved to `data/live/` (untracked, own `.gitignore`), named `live_<s>_<w>_<n>_<e>`, marked "Live area" everywhere, and open in Explorer, Change and Provenance. Limits: each side 1 to 10 km, at most 25 km², dates from 2017-04-01 to 10 days ago; a box within 1 km of a test site is refused (fails closed). |
| **Change** | Two dates of one site. The source is Dynamic World labels (runs straight away) or the trained classifier (runs on a click). It shows a before/after swipe (land cover or optical), a typed change map (urban gain, forest loss, water change, other), class-mix bars, net change per class, a row-normalised transition matrix, the largest transitions, the classifier's P/R/F1 against Dynamic World change, and the change story from `logs/story_*.json` when there is one. Below it, on a click, the August dashboard's **2-date pixel-difference baseline**: each date's radar and optical blended 50/50, differenced, Otsu threshold, with changed share and area, patch count, the rule-of-thumb direction label and a change map on imagery. It finds any brightness change, not land-cover change, and was never checked against a reference; the page says so. |
| **Provenance** | Rule-based screening over 2 to 8 real dates (the August console's engine): temporal viewer, provenance maps, hotspot register with exports, hotspot detail, and an **Ablation** tab with the August 7-stage suite on the same dates (optical only, radar only, 50/50 blend, reliability-weighted blend, plus classes, plus persistence, full system), each row with the share of the site it flags. Stages 1 and 2 use Otsu like stage 3 (August's top-15% threshold made both read 15% by construction); August's prose verdicts are left out. Nothing here was evaluated. |
| **Results** | Everything in `logs/` for the validation split, per cloud level: fill gain vs Gaussian per run with 95 % CIs (PSNR or SSIM; SAR-only outliers are drawn as labelled edge markers), the fill-quality table, land-cover benchmark rows and contrasts, downstream mIoU per fusion run, the classifier benchmark, Stage A runs and decisions, training-run summaries and change stories. A missing source shows a placeholder, and an unreadable file is listed instead of breaking the page. New files (`logs/stageA/*.json`, `classifier_benchmark_*`, new `eval_*`) appear without a code change. |

### Run it

Development, with two terminals from `CRCD-Net/`:

    python -m flask --app app run --host 127.0.0.1 --port 5000      # API (no debug, no reloader)
    cd web && npm install && npm run dev                              # http://127.0.0.1:5173 (proxies /api)

Production: `cd web && npm run build`. Flask then serves the built app at **http://127.0.0.1:5000/app/**.

Claude Code's `.claude/launch.json` (in `IDP/`) has two entries: `crcd-web-api` (the Flask API) and `crcd-web`
(the Vite dev server). `python app.py` still works, but it starts Flask in debug mode on 0.0.0.0.

### API (`/api/web`, blueprint `web_api`)

| Endpoint | Returns |
|---|---|
| `GET /meta` | classes and colours, methods, layers, change types, split counts (test: count only), checkpoint options, cloud limits |
| `GET /aois`, `GET /aois/<aoi>` | train and val sites with dates, Dynamic World dates and WGS84 bounds |
| `GET /layer/<aoi>/<date>/<layer>.png` | `s2_rgb`, `s2_nir`, `s1_false` or `dw_labels`, RGBA (transparent = no data / no label), cached on disk |
| `POST /compare` | `{aoi, date, cloud, seed, methods, fusion_ckpt?, classifier_ckpt?}` → manifest (settings, scores, image URLs) |
| `GET /compare/<key>/<file>.png` | one image of a cached comparison |
| `GET /change?aoi=&d1=&d2=&source=dw\|classifier` | manifest (fractions, transitions, change by type, agreement, image URLs) |
| `GET /compare/<key>/download.zip` | the comparison as a ZIP: README, scores.csv, manifest.json and every image |
| `GET /baseline?aoi=&d1=&d2=` | the 2-date blend-and-difference baseline (stats, direction label, image URLs), cached |
| `GET /ablation?aoi=&dates=` | the 7-stage ablation, built on a cached provenance run (404 until the screening has run) |
| `POST /live` | `{bbox, start, end, n_dates}` → 202 with a pull job (409 while another pull runs) |
| `GET /live/jobs`, `GET /live/jobs/<id>` | pull jobs with per-date progress, failures and the area name |
| `GET /results` | normalised `logs/` results, plus `missing` and `errors` lists |

The comparison reuses `dashboard/methods.py` unchanged: the same checkpoint discovery and preference order, the
same env vars (`CRCD_FUSION_CKPT`, `CRCD_CLASSIFIER_CKPT`), `run_methods` / `score` (fills pasted into hidden
pixels only) and `make_cloud_mask`. Change types and transition counts come from
`change_detection/semantic_change.py`. Colours and stretches come from `utils/visualization.py`, with one stretch
from the true optical for every optical panel, so a dark fill looks dark.

### Safety and limits

- **Test split.** The 7 test AOIs (`evaluation/splits.json["test"]`) are never listed, and every endpoint refuses
  them with 403 before any file is opened. Names are matched case-insensitively, because Windows file names are.
  If `splits.json` cannot be read, the API fails closed (503). `results` drops `*_test.json` files and scrubs any
  test AOI name, and it never reads `results/`.
- **Checkpoints.** A client can only pick a checkpoint that discovery found. A request never names a file path,
  because loading a checkpoint unpickles it.
- **CPU.** Inference runs on demand for one scene, one request at a time (a global lock), with torch capped at
  `CRCD_WEB_THREADS` threads (default 2). Results are cached under `web_cache/` (created with its own
  `.gitignore`). The cache key includes the settings and the checkpoint's path, mtime and size, so a retrained
  checkpoint is recomputed. The first comparison imports `fusion.train_fusion` and loads the models, which takes
  about 20 to 30 s while training runs. A later one takes a few seconds, and a cached one is instant. Dynamic
  World change needs no model.
- **Configuration.** `CRCD_DASHBOARD_DATA_DIR` sets the scenes folder (same variable as Streamlit),
  `CRCD_WEB_CACHE` the cache folder and `CRCD_WEB_THREADS` the thread count. In tests, `app.config["CRCD_WEB"]`,
  `["CRCD_WEB_BACKENDS"]` and `["CRCD_WEB_MASK_FN"]` inject the paths, fake models and the mask generator.

### Design

- **Typography.** IBM Plex Sans (self-hosted, variable) for words and IBM Plex Mono for measurements (readouts,
  table numbers, dates, coordinates) and identifiers. Labels, badges and prose are never mono. See `web/DESIGN.md`.
- **Surfaces and motion.** Translucent glass panels (`backdrop-filter`) and spring motion (framer-motion: tab pill,
  segmented thumbs, page and card transitions; `prefers-reduced-motion` is respected).
- **Themes.** A deep-space dark theme and a light theme, using the stored choice or else the system setting. The
  Dribbble references were used as mood only: no assets or layouts were copied.
- **Chart colours.** The palette is the validated one already in `dashboard/charts.py`: fusion blue, Gaussian
  orange, no-fill aqua, mean yellow, references grey, and further runs magenta, violet, red. The dataviz validator
  passes in both themes for the orders used. Light-mode aqua and yellow sit below 3:1, which is relieved by row
  labels and tables.
- **Accessibility.** Text colours are solid (≥ 4.5:1 on the panels). Every chart has a hover tooltip and a table
  with the same numbers. Segmented controls are keyboard radio groups, and the before/after swipe is a keyboard
  slider.
- **Responsive.** At phone width the tab bar moves to the bottom and grids stack.
- **Maps.** MapLibre GL 6. Its module worker is set explicitly (`web/src/map/setup.ts`), because Vite's
  pre-bundling breaks the default lookup.
- **Tiles.** Esri World Imagery and NASA GIBS VIIRS Black Marble, both key-free, credited in the map attribution
  and on the page.

### Tests

    python -I -m pytest -q tests/test_web_api.py     # 24 tests, ~15 s, synthetic GeoTIFFs + fake models + synthetic logs
    cd web && npm test                                # 12 vitest tests (formatting, router, colours, results selectors, Segmented)
    cd web && npm run build                           # tsc type-check + production build

### Known limitations

- An overlay is placed on the scene's WGS84 bounding box, not reprojected from UTM. For a ~4 km scene the skew is
  below a pixel.
- Basemaps and the globe need internet access. Everything else (scenes, PNGs, results) is local.
- `web/node_modules` (~150 MB) sits inside OneDrive. Pause syncing during `npm install` if it is slow.
- Comparisons are synchronous HTTP requests. A slow first run shows an elapsed timer, and there is no job queue.

## Summary

1. `web/` is a Vite + React + TypeScript app. `backend/web/` and `backend/api/web_routes.py` are a new Flask blueprint registered in `app.py`.
2. There are four pages: an Overview globe of the 31 train/val sites, an Explorer (layers plus a three-method comparison), two-date Change, and Results.
3. The look is glass panels, system typography and spring motion in dark and light themes. It is responsive to phone width, and a MapLibre map has key-free, credited tiles.
4. The comparison reuses `dashboard/methods.py` (checkpoint discovery, env vars, `run_methods` / `score`) and caches every result under `web_cache/`.
5. The 7 test AOIs are never listed and get 403 on every endpoint, matched case-insensitively. A missing `splits.json` fails closed.
6. A client can choose only checkpoints that discovery found, never arbitrary paths.
7. Inference runs one scene at a time with 2 torch threads (`CRCD_WEB_THREADS`); nothing trains or evaluates dataset-wide.
8. Results read `logs/` (eval, landcover/classifier benchmarks, p2/e0 runs, stageA, stories) and degrade per file when one is missing or broken.
9. Verified: 24 pytest API tests and 12 vitest tests pass, `npm run build` passes, and all four pages were checked in the browser on real data, both themes and phone width.
10. To run: `python -m flask --app app run --port 5000`, then `cd web && npm run dev`; or `npm run build` and open http://127.0.0.1:5000/app/.
