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
| **Explorer** | The site header, with the coordinates and footprint as its line and a labelled Date row. **Fig. 1** is a satellite map with a server-rendered overlay and a swipe divider (S2 true colour, S2 NIR false colour, S1 false colour, Dynamic World labels) with an opacity control; the same four layers sit in a strip under it. Beside it, one control column runs the **method comparison**: a synthetic-cloud slider (5 to 60 %), mask seed, method toggles and checkpoint pickers. It runs the Gaussian fill, the trained fusion fill and the cloud-aware no-fill classifier. A **Cloud: Synthetic | Real** switch (added 2026-12-20) fills a *real* cloud instead, at the 6 validation sites that have real cloudy scenes in `data/real_clouds/` (4 per site, 24 in all): the header's dates become the cloudy dates, Fig. 1 and its strip show the cloudy image, the nearest clear date (2 to 10 days apart), the radar, the cloud/shadow mask and the labels, and the panel lists the hidden share and the clear date the fills are scored against. Two Madikeri clear dates have no Dynamic World export: those pairs are still filled and scored on PSNR, and land cover is not scored. On a real cloud the takeaway ranks the fills by PSNR against that clear date, Table 1 adds the visible-pixel PSNR between the two dates for scale, and the disclaimer says the reference is another image (compare methods, not absolute numbers). The URL carries `cloud=real&t=<date>`. Other sites keep Real disabled and link to one that has it. Before a run the control column says what each picked method does; on a wide window it stays in view beside the map (both since 2026-12-28). After a run: a takeaway and a scores table in the control column, the ZIP download, **Fig. 2** with each method side by side (filled optical, land-cover map, agreement map), **Table 1** with scores, and **Figs. 3 and 4** (per-class IoU, class mix under the cloud), collapsed. |
| **Any area** | Draw a box anywhere on the globe (or give a centre point and a size), pick a date range and 2 to 6 dates, and the server pulls Sentinel-2, Sentinel-1 and Dynamic World from Earth Engine with the study's recipe (`gee_data_collection.collect_date`, Dynamic World ±45 d on the S2 grid). One pull at a time, in the background, with progress. Areas are saved to `data/live/` (untracked, own `.gitignore`), named `live_<s>_<w>_<n>_<e>`, marked "Live area" everywhere, and open in Explorer, Change and Provenance. Limits: each side 1 to 10 km, at most 25 km², dates from 2017-04-01 to 10 days ago; a box within 1 km of a test site is refused (fails closed). The globe does not spin on this page. **Fill a real cloud here** (added 2026-12-21): for an area already pulled, pick a window (30 days to 3 years, default the last year) and up to 1 to 4 dates; the server scans Sentinel-2 over the box for real cloudy acquisitions and exports cloudy/clear pairs with `data_tools/real_cloud_export.py`, the tool and rules of the study's 24 real pairs (20–80% cloud + shadow, a clear date within 15 days as the reference, Sentinel-1 within 6–12 days). Pairs go to `data/live/real_clouds/` (covered by the live `.gitignore`) and open in the Explorer's real-cloud mode with the live disclaimer; pulled areas with pairs get a Real cloud button. Same guards: live areas only, the box re-checked against the test sites, one Earth Engine job at a time. First run 2026-12-21: an area near Hyderabad (17.42° N 78.48° E), June–October 2024, found 2 pairs in 62 s (17 acquisitions, 9 cloudy enough, 1 clear). |
| **Change** | Two dates of one site; From, To and the land-cover source (Dynamic World labels, which run straight away, or the trained classifier, which runs on a click) are the header's control row. The verdict comes first: the change story from `logs/story_*.json` when there is one (how the check works is behind a toggle; when the story's Dynamic World change and Fig. 3's differ by more than 5 pp, as at Dubai Islands with +20.5 against +0.1 pp, a line in view says so and why; a site the classifier trained on is named as such), otherwise how much changed and the largest move. Then **Fig. 1**, a before/after swipe (land cover or optical), beside **Fig. 2**, a typed change map on imagery (urban gain, forest loss, water change, other); a readout row; **Figs. 3 and 4** (class mix and net change, transitions); and **Table 1**, the classifier's P/R/F1 against Dynamic World change (classifier source only). The readout row gives areas as well as shares (km² from the source GeoTIFF's pixel size; since 2026-12-21), and under it a ZIP download: maps, tables, GeoTIFFs. Below a hairline, on a click, the August dashboard's **2-date pixel-difference baseline**: each date's radar and optical blended 50/50, differenced, Otsu threshold, with changed share and area, patch count, the rule-of-thumb direction label and a change map on imagery. It finds any brightness change, not land-cover change, and was never checked against a reference; the page says so. |
| **Provenance** | Rule-based screening over 2 to 8 real dates (the August console's engine). The site header carries a one-line caveat (detail behind "What exactly is rule-based") above its control row (date chips, Run, status), so a phone reads it before the Run button. With no site asked for, the page opens on the newest cached run of a validation site; for dates not run yet it shows the images a run will compare and links to the cached runs (both since 2026-12-28). Then the **timeline** (a T1…TN scrubber that stays at the top while its panels scroll; mean weights; land cover per date, collapsed) and **What the rules flagged**: four stats and tabs for the hotspot register (default; 20 rows, then 200 more per click; CSV and JSON export), hotspot detail, provenance maps, and **Ablation**, the August 7-stage suite on the same dates (optical only, radar only, 50/50 blend, reliability-weighted blend, plus classes, plus persistence, full system), each row with the share of the site it flags. Stages 1 and 2 use Otsu like stage 3 (August's top-15% threshold made both read 15% by construction). August's prose verdicts, including the per-hotspot explanation text, are not served. Nothing here was evaluated. The views live in `web/src/pages/provenance/`. |
| **Evaluation** (`#/results`) | Everything in `logs/` for the validation split, per cloud level. Header with the level selector, one two-part caveat (validation only, the test sites were scored once in Phase 5 and are not shown; synthetic clouds, agreement with Dynamic World). An "On this page" row jumps to each figure. A summary row: the study's final fill (seed 0) vs the Gaussian fill, the radar ablation pair, and two land-cover contrasts of the CRCDNet fill (CRCDNet − Gaussian, no fill − CRCDNet), each one saved run with a scene-level interval (a note says the claims pool seeds and use site-level intervals). **Fig. 1**: fill gain vs Gaussian per run with 95 % CIs (PSNR, SSIM or composite SSIM; 12 key runs by default, all 28 on a toggle; SAR-only outliers are drawn as edge markers). The key runs are the final fill's 3 seeds, the land-cover benchmark's fills and each radar ablation beside its twin; until 2026-12-28 the page looked for the app's *default* fill here, so after v2 became the default the final fill was missing and the summary row led with the best run instead. Every row of Figs. 1 to 3 prints its value at the right, and its interval where the panel is wide enough (always in the tooltip and the table). **Fig. 2**: the land-cover benchmark scored with the app's default classifier (p2), with a line saying that its fusion fills are earlier models and the final fill is not in it; the superseded dev_p1 run is behind a disclosure. **Fig. 3** ("How far the gain carries", added 2026-12-21): the final fill's PSNR gain over the Gaussian fill per seed on synthetic val clouds, real clouds (R1), unseen regions (LORO, region-clustered CIs) and with the current radar image missing (a point value; its drop against radar-on is in the text), with the verdicts as saved, plus one sentence per check written from those numbers and the LOLO comparison (`logs/postP5/lolo_gap.json`, so a new seed shows up by itself). It reads the stats files only (`backend/web/robustness.py`, 10 files, all train/val) and recomputes nothing; a missing or broken file drops only its rows and is listed. Per-run tables, the classifier benchmark, Stage A runs and decisions, training runs, change stories and data sources are collapsed. A missing source shows a placeholder, and an unreadable file is listed instead of breaking the page. New files (`logs/stageA/*.json`, `classifier_benchmark_*`, new `eval_*`) appear without a code change. |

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
| `GET /realclouds` | real cloudy scenes per site (`t`, `t_ref`, `gap_days`, hidden / cloud / shadow shares, `labels`: a usable Dynamic World export); train/val sites from `data/real_clouds/` and, since 2026-12-21, live areas from `data/live/real_clouds/` (each folder lists only its own kind), test sites dropped |
| `GET /realclouds/<aoi>/<t>/<layer>.png` | `cloudy`, `clear`, `radar`, `mask` or `labels` of one real pair, rendered once and cached (`web_cache/real_layers/`) |
| `POST /realcompare` | `{aoi, t, methods, fusion_ckpt?, classifier_ckpt?}`: the same three methods on the real cloud + shadow mask (with the export's ~100 m margin), scored against the nearest clear date; manifest has `mode: "real"` and `real` (dates, gap, cloud / shadow / margin shares, visible-pixel PSNR). Cached like `/compare`, so its images and ZIP use the `/compare/<key>/…` routes |
| `GET /change?aoi=&d1=&d2=&source=dw\|classifier` | manifest (fractions, transitions, change by type, agreement, image URLs; since 2026-12-21 also `pixel_area_m2`, `area_km2` and `geotiffs`) |
| `GET /change/<key>/download.zip` | the change result as a ZIP (added 2026-12-21): README, `transitions.csv` (share, pixels and km² for all 25 from-to pairs), `class_shares.csv`, `agreement_vs_dw.csv` (classifier source), manifest.json, the PNGs, and GeoTIFFs on the input's grid and CRS: `t1_landcover.tif` and `t2_landcover.tif` (uint8 class index, 255 no data), `change_type.tif` (0 no change, 1 urban gain, 2 forest loss, 3 water change, 4 other class change; the map's precedence) and `transition.tif` (10 × from + to, e.g. 12 = Agriculture → Urban). Checked on Madikeri 2018→2024: both maps equal the Dynamic World labels on all 157,381 pixels |
| `GET /compare/<key>/download.zip` | the comparison as a ZIP: README, scores.csv, manifest.json, every image, and (since 2026-12-21) GeoTIFFs on the input's grid and CRS: each method's filled image (float32, input bands and units, only hidden pixels filled), its land-cover map (uint8 class index) and the hidden-pixel mask (`backend/web/geotiff.py`) |
| `GET /baseline?aoi=&d1=&d2=` | the 2-date blend-and-difference baseline (stats, direction label, image URLs), cached |
| `GET /provenance?aoi=&dates=&peek=` | the rule-based screening run (timeline frames, maps, hotspots); `peek=1` only returns a cached run |
| `GET /provenance/runs` | the cached screening runs that open at once (site, split, dates), newest first; test sites and runs whose source files changed are left out |
| `GET /ablation?aoi=&dates=` | the 7-stage ablation, built on a cached provenance run (404 until the screening has run) |
| `POST /live` | `{bbox, start, end, n_dates}` → 202 with a pull job (409 while another pull runs) |
| `POST /live/realclouds` | `{aoi, start, end, max_pairs?}` for a pulled live area → 202 with a search job (`kind: "realclouds"`; 409 while any Earth Engine job runs; 403 near a test site) |
| `GET /live/jobs`, `GET /live/jobs/<id>` | pull jobs with per-date progress, failures and the area name; a real-cloud search has `kind: "realclouds"` and `result: {pairs: [t, ...]}` |
| `GET /results` | normalised `logs/` results, plus `missing` and `errors` lists, `robustness` (Fig. 3: saved claims for real clouds, LORO, LOLO and missing radar) and `program_m` (the post-hoc v2 search: each candidate − Stage A on val, real clouds and missing radar, the rule's choice, and the LORO keep check; `backend/web/program_m.py`) |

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

    python -I -m pytest -q tests/test_web_api.py     # 47 tests, synthetic GeoTIFFs + fake models + synthetic logs
    python -I -m pytest -q tests/test_web_cache.py   # 7 tests: result folders and files published once, twin requests, stale files, errors
    python -I -m pytest -q tests/test_web_realclouds.py  # 12 tests: real-cloud listing, layers, run, guards, ZIP + GeoTIFFs, live-area search
    python -I -m pytest -q tests/test_web_robustness.py  # 5 tests: Fig. 3 rows copied as saved, broken/missing files, no test file, radar missing per seed
    python -I -m pytest -q tests/test_web_program_m.py   # 7 tests: program M cells copied as saved, LORO pending/interim/decided, seed-mean keep rule, post-decision seeds marked and never deciding, the LORO region fields copied only when present
    cd web && npm test                                # 91 vitest tests in 13 files (map overlay loading, formatting, router, colours, results
                                                      # selectors, live-area parsing, provenance wording, Segmented,
                                                      # the shared site header and picker, page preloading,
                                                      # real-cloud layers and takeaway, Fig. 3 readings)
    cd web && npm run build                           # tsc type-check + production build

### Known limitations

- An overlay is placed on the scene's WGS84 bounding box, not reprojected from UTM. For a ~4 km scene the skew is
  below a pixel.
- Basemaps and the globe need internet access. Everything else (scenes, PNGs, results) is local.
- `web/node_modules` (~150 MB) sits inside OneDrive. Pause syncing during `npm install` if it is slow.
- Comparisons are synchronous HTTP requests. A slow first run shows an elapsed timer, and there is no job queue.
- A real cloud is scored against a different acquisition 2 to 10 days away, so change, haze and illumination between the
  two dates count as error for every method. One scene is an illustration; the 24 pairs are scored together by
  `evaluation/real_cloud_eval.py` (claims R1, R5). Three clear dates have no usable Dynamic World export (two at
  Madikeri, one at Nagarjuna Sagar); land cover is then not scored. The real-cloud mask comes from Sentinel-2 cloud probability and misses some haze at cloud edges, which
  the Gaussian fill then spreads into the gap.

## Summary

1. `web/` is a Vite + React + TypeScript app. `backend/web/` and `backend/api/web_routes.py` are a new Flask blueprint registered in `app.py`.
2. There are six pages: a Home globe of the 31 train/val sites with three findings, an Explorer (layers plus a three-method comparison), two-date Change, rule-based Provenance, Evaluation, and Any area (Earth Engine pulls outside the study).
3. The look is graphite flat panels with one blue, IBM Plex Sans and Mono, in dark and light themes. It is responsive to phone width, each page loads as its own chunk, and the maps have key-free, credited tiles.
4. The comparison reuses `dashboard/methods.py` (checkpoint discovery, env vars, `run_methods` / `score`) and caches every result under `web_cache/`.
5. The 7 test AOIs are never listed and get 403 on every endpoint, matched case-insensitively. A missing `splits.json` fails closed.
6. A client can choose only checkpoints that discovery found, never arbitrary paths.
7. Inference runs one scene at a time with 2 torch threads (`CRCD_WEB_THREADS`); nothing trains or evaluates dataset-wide.
8. Results read `logs/` (eval, landcover/classifier benchmarks, p2/e0 runs, stageA, stories) and degrade per file when one is missing or broken.
9. Verified (2026-12-09): 41 pytest API tests and 57 vitest tests pass, the type-check and build pass, and all six pages were captured at 1440 and 390 px on real data. Real-cloud mode (2026-12-20): 8 more pytest (written as 9 until 21 Dec, a miscount) and 7 more vitest tests pass, the type-check passes, and it was run on real pairs at Nagarjuna Sagar and Mandya. Fig. 3 (2026-12-21): 4 more pytest and 4 more vitest tests pass, the type-check passes, and it was checked in the browser at desktop width and 375 px. Change download (2026-12-21 14:18): 2 more pytest API tests (ZIP contents, GeoTIFFs equal the maps the numbers came from); a real download at Madikeri checked against the Dynamic World labels; 1 more vitest test (`fmtKm2`, the km² readout). Cache fix (same day): two identical requests at once could both try to publish the same result folder, and on Windows the second failed with "Access is denied" (HTTP 500, seen on the Change page). The loser now keeps the first folder, which is identical; 4 new tests in `tests/test_web_cache.py`. Live real clouds (2026-12-21 14:33): 4 more pytest (search, listing, run, guards incl. a live box at a test site, the none-found message) and 1 more vitest test (the search window); run once against Earth Engine (Hyderabad, above) and through the Explorer; the live notes now say what the scores are on each page (synthetic clouds, a real cloud against a clear date, or two dates' maps), where before every page said synthetic clouds. Checkpoint picker (2026-12-21 16:15): each option has a plain label and group from the run log (`compare.describe_checkpoint`, e.g. "Stage A winner, seed 0" under "The study's model"; the post-hoc v2 candidate would appear under its own group if it is ever added to discovery), the default shows its label, and the chosen file's path is printed under the menu; discovery order and the default are unchanged. 1 more pytest (labels) and the meta test checks every option has one. Accuracy pass (2026-12-21 16:22): Home, the Evaluation caveat and its notes said every cloud is synthetic, which stopped being true when the real-cloud check joined Fig. 3 and the Explorer; they now say where a real cloud is scored against a clear image of a nearby date. Home has one line under the findings on how far the gain carries (`carriesSummary` in `lib/results.ts`: real clouds, then unseen regions, built from the same saved rows as Fig. 3, with a link to it). Fig. 3's "Radar missing" row now has one dot per seed of the final fill with its site-level interval and verdict, read from `logs/postP5/stats/stress_fill_stagea_s<N>.json` (`evaluation/stress_vs.py` on that seed's stress file alone); the reader checks that the stress file is that seed's checkpoint, and seed 0 falls back to the old point value if its file is missing. 1 more pytest, 2 more vitest. Program M's v2 candidate (2026-12-21 17:34): `fusion/weights/postP5/m3_long3k_sardrop_s*.pt` added to `FUSION_PATTERNS` after the Stage A finals, so the Explorer offers it (group "Post-hoc v2 candidate", label "Longer training + radar dropout (program M v2)") but never as the default while a Stage A final exists (asserted in `tests/test_dashboard.py`); the early run e01 is now labelled "CRCD-Net, revised (run e01)" so two models are not both called v2. Checked on Mandya City 2020-02-01, 25 % cloud, mask seed 0: Gaussian 22.63 dB, Stage A 22.61, v2 22.91 on the hidden pixels (one scene, an illustration). Whether v2 becomes the default is decided by the LORO keep rule (experiments.md section M). Evaluation, More detail (2026-12-21 17:40): a new fold "Post-hoc search for a better fill (program M)" lists each candidate recipe against the same-seed Stage A model (validation, real clouds, current radar missing; one line per seed with the site-level interval and the saved verdict), which one the rule chose, and a lead line that follows the LORO check (pending, an interim first seed, or kept / not kept by the seed-mean rule). Every cell is copied from `logs/postP5/m_decision.json` and `logs/postP5/stats/`; the fold is absent until the decision file exists. A seed run after the decision (v2 seed 2, trained 2026-12-28 08:40–11:40 and scored by 11:52) shows with an asterisk as descriptive only. Under the table, one line gives land cover on v2's fill against the Stage A fill (classifier mIoU on the hidden pixels, from `stats_<cand>_s<N>_vs_base_landcover.json`, written by the new `stats.py --vs --downstream`). The keep decision has a switch: `backend/web/compare.py` `WEB_DEFAULT_FUSION` (None = the Stage A winner). The LORO rule kept v2 (2026-12-28: seed mean +0.049 dB), so it is now set to `fusion/weights/postP5/m3_long3k_sardrop_s0.pt` and v2 is the Explorer's and the real-clouds comparison's default fill; it applies only to a finished, offered file and never over `CRCD_FUSION_CKPT`, and it does not change the Streamlit dashboard. `/meta` reports `default_source` (`discovered`, `program_m` or `env`), and the Explorer's note under the checkpoint picker follows it (`web/src/lib/checkpoints.ts`), so v2 is called kept only when the switch made it the default. Under Table 1 each comparison now names the fill model and classifier it ran with (labels from `/meta`; a fill model other than the study's is marked "not the study's model"), since the method name alone ("Trained SAR-optical fusion fill") does not say which checkpoint was picked. Checked on Mandya City 2020-02-01 with the default and with v2 seed 0. The ZIP's README gives the same plain names next to the checkpoint paths (the study's model / classifier, or post hoc v2, never scored on the test sites). The Explorer lists a program M weights file only after its training wrote `logs/postP5/train/<name>.done` (`dashboard/methods.py` `FINISHED_MARKERS`), because training rewrites the file at every improvement; a half-trained seed is never offered. It fits a 1024 px window without sideways scroll; on a phone the table scrolls in its frame like the page's other tables. From 27 Dec the LORO line also says, per seed, how many held-out regions v2 leads and the pooled difference without the region that moves it most (copied from `loro_vs.py`'s descriptive `by_region` / `drop_one`; omitted for a file without them). Seed 0 reads "ahead in 3 of 6 held‑out regions; +0.02 without northwest", so the pooled +0.13 is not read as a broad gain.
10. To run: `python -m flask --app app run --port 5000`, then `cd web && npm run dev`; or `npm run build` and open http://127.0.0.1:5000/app/.
