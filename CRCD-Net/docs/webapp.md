# CRCD-Net web app

## Web app

A Vite + React + TypeScript front end (`web/`) on a Flask JSON/PNG API (`backend/api/web_routes.py`, logic in
`backend/web/`). It replaces the Streamlit dashboard for day-to-day use; the Streamlit dashboard (`dashboard/`)
is untouched and still runs (`streamlit run dashboard/Home.py`).

### Pages

Six pages, in a left rail grouped as Home, **Study sites** (Explorer, Change, Provenance), **Evidence**
(Evaluation) and **Outside the study** (Any area). Each page leads with its answer, has one caveat, then its
figures (numbered "Fig. N"); longer detail sits in collapsed sections. Every control and data view from before
the December cleanup is still there. The three study-site pages share one header (`components/SiteHeader.tsx`):
the site's name and split, a line under it, a labelled Site picker on the right (the same options everywhere,
ending in a disabled "7 test sites not shown"), then the page's labelled controls in one row.

| Page | What it shows |
|---|---|
| **Home** (`#/`) | A globe (NASA night lights in the dark theme, Esri imagery in the light theme) with the 31 train/val sites and a site list. Click a site on the globe or in the list: the globe flies to it and the site panel shows its split, dates and coordinates, with buttons that open it in Explorer, Change or Provenance. The strip under the stage gives the split counts and the default fill model by name. Below: **What we found**, three findings. The first (fill vs Gaussian fill, per seed, with seed 0's site-level interval) is read live from `logs/`; the radar ablation (A6/T4) and the no-fill contrast (B4/T6) are fixed values from `docs/claims.md`. Then **What you can do here**, one step per page. |
| **Explorer** | The site header, with the coordinates and footprint as its line and a labelled Date row. **Fig. 1** is a satellite map with a server-rendered overlay and a swipe divider (S2 true colour, S2 NIR false colour, S1 false colour, Dynamic World labels) with an opacity control; the same four layers sit in a strip under it. Beside it, one control column runs the **method comparison**: a synthetic-cloud slider (5 to 60 %), mask seed, method toggles and checkpoint pickers. It runs the Gaussian fill, the trained fusion fill and the cloud-aware no-fill classifier. After a run: a takeaway and a scores table in the control column, the ZIP download, **Fig. 2** with each method side by side (filled optical, land-cover map, agreement map), **Table 1** with scores, and **Figs. 3 and 4** (per-class IoU, class mix under the cloud), collapsed. |
| **Any area** | Draw a box anywhere on the globe (or give a centre point and a size), pick a date range and 2 to 6 dates, and the server pulls Sentinel-2, Sentinel-1 and Dynamic World from Earth Engine with the study's recipe (`gee_data_collection.collect_date`, Dynamic World ±45 d on the S2 grid). One pull at a time, in the background, with progress. Areas are saved to `data/live/` (untracked, own `.gitignore`), named `live_<s>_<w>_<n>_<e>`, marked "Live area" everywhere, and open in Explorer, Change and Provenance. Limits: each side 1 to 10 km, at most 25 km², dates from 2017-04-01 to 10 days ago; a box within 1 km of a test site is refused (fails closed). The globe does not spin on this page. |
| **Change** | Two dates of one site; From, To and the land-cover source (Dynamic World labels, which run straight away, or the trained classifier, which runs on a click) are the header's control row. The verdict comes first: the change story from `logs/story_*.json` when there is one (how the check works is behind a toggle), otherwise how much changed and the largest move. Then **Fig. 1**, a before/after swipe (land cover or optical), beside **Fig. 2**, a typed change map on imagery (urban gain, forest loss, water change, other); a readout row; **Figs. 3 and 4** (class mix and net change, transitions); and **Table 1**, the classifier's P/R/F1 against Dynamic World change (classifier source only). Below a hairline, on a click, the August dashboard's **2-date pixel-difference baseline**: each date's radar and optical blended 50/50, differenced, Otsu threshold, with changed share and area, patch count, the rule-of-thumb direction label and a change map on imagery. It finds any brightness change, not land-cover change, and was never checked against a reference; the page says so. |
| **Provenance** | Rule-based screening over 2 to 8 real dates (the August console's engine). The site header carries a one-line caveat (detail behind "What exactly is rule-based") above its control row (date chips, Run, status), so a phone reads it before the Run button; then the **timeline** (a T1…TN scrubber that stays at the top while its panels scroll; mean weights; land cover per date, collapsed) and **What the rules flagged**: four stats and tabs for the hotspot register (default; 20 rows, then 200 more per click; CSV and JSON export), hotspot detail, provenance maps, and **Ablation**, the August 7-stage suite on the same dates (optical only, radar only, 50/50 blend, reliability-weighted blend, plus classes, plus persistence, full system), each row with the share of the site it flags. Stages 1 and 2 use Otsu like stage 3 (August's top-15% threshold made both read 15% by construction). August's prose verdicts, including the per-hotspot explanation text, are not served. Nothing here was evaluated. The views live in `web/src/pages/provenance/`. |
| **Evaluation** (`#/results`) | Everything in `logs/` for the validation split, per cloud level. Header with the level selector, one two-part caveat (validation only, the test sites were scored once in Phase 5 and are not shown; synthetic clouds, agreement with Dynamic World). A summary row: the demo fill vs the Gaussian fill, the radar ablation pair, and two land-cover contrasts (fusion − Gaussian, no fill − fusion), each one saved run with a scene-level interval (a note says the claims pool seeds and use site-level intervals). **Fig. 1**: fill gain vs Gaussian per run with 95 % CIs (PSNR, SSIM or composite SSIM; 12 key runs by default, all 28 on a toggle; SAR-only outliers are drawn as labelled edge markers). **Fig. 2**: the land-cover benchmark scored with the app's default classifier (p2); the superseded dev_p1 run is behind a disclosure. Per-run tables, the classifier benchmark, Stage A runs and decisions, training runs, change stories and data sources are collapsed. A missing source shows a placeholder, and an unreadable file is listed instead of breaking the page. New files (`logs/stageA/*.json`, `classifier_benchmark_*`, new `eval_*`) appear without a code change. |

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
| `GET /provenance?aoi=&dates=&peek=` | the rule-based screening run (timeline frames, maps, hotspots); `peek=1` only returns a cached run |
| `GET /ablation?aoi=&dates=` | the 7-stage ablation, built on a cached provenance run (404 until the screening has run) |
| `POST /live` | `{bbox, start, end, n_dates}` → 202 with a pull job (409 while another pull runs) |
| `GET /live/jobs`, `GET /live/jobs/<id>` | pull jobs with per-date progress, failures and the area name |
| `GET /results` | normalised `logs/` results, plus `missing` and `errors` lists |

JSON responses of 2 kB or more are gzipped when the client sends `Accept-Encoding: gzip`.

The built app at `/app/` is cached by name: files under `assets/` carry a content hash in their name, so they are
served with `max-age` of one year and `immutable`. `index.html`, the page routes and the other root files
(favicon) are sent with `no-cache` and `max-age=0`, so a new build shows on the next load.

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

- **Look.** Graphite and quiet: a near-black ground (`#0c0c0e`) with flat panels (`#151518`), hairlines instead of
  nested boxes, and one blue for actions and selection (`--accent`, `#2f6ae0`). Amber (`--warn`) only marks results
  that were never evaluated and data from outside the study.
  A light theme mirrors it. The stored choice wins, else the system setting.
- **Typography.** IBM Plex Sans (self-hosted, variable, upright only: no page uses italics) for words and IBM Plex Mono for measurements (readouts,
  table numbers, dates, coordinates), identifiers and figure numbers. No text is below 12 px, and prose is capped
  at about 65 characters per line. The full design record is `web/DESIGN.md`.
- **Caveats.** A grey `Caveat` is a standing note on how to read the numbers (one per page). An amber warn
  `Callout` is kept for results that were never evaluated (Provenance), data from outside the study (Any area,
  live areas) and empty or failed states.
- **Styles.** `web/src/styles/global.css` only imports, in order: shared files (tokens, base, shell, page,
  controls, imagery, tables, charts, maps), one file per page (explorer, home, change, provenance, results, live;
  each scoped under its page class with its own breakpoints), then `responsive.css` for the shell and shared grids.
- **Motion.** framer-motion for segmented thumbs, disclosures and the orbit lens; `prefers-reduced-motion` turns it
  off, and the globe spins only until the first interaction.
- **Chart colours.** The palette is the validated one already in `dashboard/charts.py`: fusion blue, Gaussian
  orange, no-fill aqua, mean yellow, references grey, and further runs magenta, violet, red. The dataviz validator
  passes in both themes for the orders used. Light-mode aqua and yellow sit below 3:1, which is relieved by row
  labels and tables.
- **Accessibility.** Text colours are solid (≥ 4.5:1 on the panels; muted text on imagery and map credits is
  lifted for the same). Every chart has a hover tooltip and a table with the same numbers. Segmented controls,
  the Provenance tabs and the date scrubber are keyboard groups whose focus follows the arrow keys; the
  before/after swipe is a keyboard slider. Collapsed content is `inert`. Each page sets the document title and
  moves focus to the page on navigation. No text is below 12 px, the MapLibre scale bar included (it ships at
  10 px), and placeholder text uses the muted ink (6.2:1 dark, 5.5:1 light) instead of the browser's grey. The
  impeccable detector finds nothing on any of the six pages, Provenance with a run shown included.
- **Responsive.** At 900 px and below the rail becomes a bar across the top with the pages in a scrolling row
  (the current one scrolled into view); grids stack at 720 px. Checked at 390, 768 and 1440 px with no sideways
  scrolling.
- **Performance.** Each page is its own lazily loaded chunk, fetched ahead of the click when its menu link is
  hovered or focused (`web/src/pages/load.ts`), and MapLibre loads with the first page that draws a
  map (`web/src/map/setup.ts` is imported by the map components, not `main.tsx`). The main bundle is 388 kB
  (126 kB gzipped), down from 1.45 MB (419 kB gzipped); the Evaluation and Provenance pages never load MapLibre. Scene maps use
  cooperative gestures, so the page scrolls past them.
- **Maps.** MapLibre GL 6. Its module worker is set explicitly (`web/src/map/setup.ts`), because Vite's
  pre-bundling breaks the default lookup.
- **Tiles.** Esri World Imagery and NASA GIBS VIIRS Black Marble, both key-free, credited in the map attribution
  and on the page.

### Tests

    python -I -m pytest -q tests/test_web_api.py     # 41 tests, synthetic GeoTIFFs + fake models + synthetic logs
    cd web && npm test                                # 57 vitest tests in 9 files (formatting, router, colours, results
                                                      # selectors, live-area parsing, provenance wording, Segmented,
                                                      # the shared site header and picker, page preloading)
    cd web && npm run build                           # tsc type-check + production build

### Known limitations

- An overlay is placed on the scene's WGS84 bounding box, not reprojected from UTM. For a ~4 km scene the skew is
  below a pixel.
- Basemaps and the globe need internet access. Everything else (scenes, PNGs, results) is local.
- `web/node_modules` (~150 MB) sits inside OneDrive. Pause syncing during `npm install` if it is slow.
- Comparisons are synchronous HTTP requests. A slow first run shows an elapsed timer, and there is no job queue.

## Summary

1. `web/` is a Vite + React + TypeScript app. `backend/web/` and `backend/api/web_routes.py` are a new Flask blueprint registered in `app.py`.
2. There are six pages: a Home globe of the 31 train/val sites with three findings, an Explorer (layers plus a three-method comparison), two-date Change, rule-based Provenance, Evaluation, and Any area (Earth Engine pulls outside the study).
3. The look is graphite flat panels with one blue, IBM Plex Sans and Mono, in dark and light themes. It is responsive to phone width, each page loads as its own chunk, and the maps have key-free, credited tiles.
4. The comparison reuses `dashboard/methods.py` (checkpoint discovery, env vars, `run_methods` / `score`) and caches every result under `web_cache/`.
5. The 7 test AOIs are never listed and get 403 on every endpoint, matched case-insensitively. A missing `splits.json` fails closed.
6. A client can choose only checkpoints that discovery found, never arbitrary paths.
7. Inference runs one scene at a time with 2 torch threads (`CRCD_WEB_THREADS`); nothing trains or evaluates dataset-wide.
8. Results read `logs/` (eval, landcover/classifier benchmarks, p2/e0 runs, stageA, stories) and degrade per file when one is missing or broken.
9. Verified (2026-12-09): 41 pytest API tests and 57 vitest tests pass, the type-check and build pass, and all six pages were captured at 1440 and 390 px on real data.
10. To run: `python -m flask --app app run --port 5000`, then `cd web && npm run dev`; or `npm run build` and open http://127.0.0.1:5000/app/.
