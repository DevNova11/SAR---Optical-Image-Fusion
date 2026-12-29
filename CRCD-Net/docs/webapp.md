# CRCD-Net web app

`web/` is a Vite, React and TypeScript front end. It talks to a Flask API (`backend/api/web_routes.py`, with the logic
in `backend/web/`) that reads the scenes in `data/`, runs the trained models on request and reads the saved scores in
`logs/`. Nothing in the app trains a model or scores one over the whole data set.

## Run it

Build once, then start the server from `CRCD-Net/`:

```
cd web && npm install && npm run build
```
```
python app.py
```

The app is at **http://127.0.0.1:5000/app/**. The server answers this computer only and runs without Flask's debugger.
`PORT` and `HOST` change where it listens, `FLASK_DEBUG=1` turns the debugger on.

For work on the front end, run the API and Vite side by side; Vite (http://127.0.0.1:5173) passes `/api` on to port 5000,
or to the address in `CRCD_API`:

```
python app.py
```
```
cd web && npm run dev
```

Before a demo, let the slow runs happen in advance: `python -I tools/warm_web.py --api http://127.0.0.1:5000` asks the
running server for everything the pages open with (5 to 40 seconds for each new result, nothing for a saved one).

A clone of the repository has three demo sites, the first model weights and every saved score. Evaluation then shows the
same numbers as the full copy. The maps offer the three sites, and what needs a missing file is switched off with a
sentence that says why.

## Pages

| Page | What it is for |
|---|---|
| **Home** `#/` | What the project does, on one real example: a cloudy scene over Madikeri, its radar image, the model's fill and a clear day. The example was picked by rule, not by eye: of the 24 real cloudy scenes, one of the two in the middle by gain (`tools/make_home_example.py`). Then one chart of the fill's gain under four conditions with four findings beside it, and a map to choose a site from. |
| **Explorer** `#/explorer` | Hide part of a scene under a drawn cloud (5 to 60% of it), or take a real cloudy date, and fill the gap in three ways: the fusion fill, the Gaussian fill, or no fill (the classifier reads radar under the cloud). The large print compares any two pictures with a divider. After a run come the scores, all methods side by side, the scores per class and a ZIP. The fold "Cloud shape and model weights" changes the mask and the models. |
| **Change** `#/change` | What changed at one site between two dates, from Dynamic World's maps (at once) or from our classifier (on a click). The share and area of each kind of change, a table of what became what, a ZIP with GeoTIFFs. Where the study expected a certain change, it says whether the classifier found it. Below, on request, the plain pixel difference. |
| **Provenance** `#/provenance` | Hand-set rules over 2 to 8 dates: where something changed, when it was first seen, whether it stayed and which sensor shows it. Five maps, a strip of dates and a list of hotspots with CSV and JSON. The rules were never evaluated, and the page says so before anything else. |
| **Evaluation** `#/results` | The saved scores on the validation sites, in three parts: filling the gap, the land-cover map, and harder checks (real clouds, a region never trained on, radar switched off). Each part opens with its answer in one sentence and a chart with 95% intervals; the full tables are folded under it. The page is about the study's final fill, not about the later one the Explorer starts with. |
| **Any area** `#/live` | Draw a box anywhere on Earth, or type its centre, choose dates and get Sentinel-1, Sentinel-2 and Dynamic World from Earth Engine by the study's recipe. The area then opens in the other pages, marked as outside the study. For an area already here, a search finds dates with real clouds. |

Explorer, Change and Provenance keep the site, the dates and the source in the address, so a link opens the same view
(`#/change?aoi=mandya_city&d1=2018-02-01&d2=2024-02-01&source=dw`).

## API

All under `/api/web`. A request for a test site is refused with 403 on every route.

| Endpoint | Returns |
|---|---|
| `GET /meta` | classes and colours, methods, layers, kinds of change, the number of sites with scenes here, the weights to choose from (label, group, which is the default and why), limits |
| `GET /aois`, `GET /aois/<aoi>` | sites with their dates, the dates that have Dynamic World labels, and bounds. A date whose files cannot be opened is left out |
| `GET /layer/<aoi>/<date>/<layer>.png` | `s2_rgb`, `s2_nir`, `s1_false` or `dw_labels`; transparent where there is no data |
| `POST /compare` | `{aoi, date, cloud, seed, methods, fusion_ckpt?, classifier_ckpt?}` gives a manifest with settings, scores and image addresses |
| `GET /compare/<key>/<file>` | an image of that result, or `download.zip`: scores, images and GeoTIFFs of each fill, each map and the mask |
| `GET /realclouds` | the real cloudy scenes of each site: dates, days between the cloudy and the clear image, shares under cloud and shadow, whether labels exist |
| `GET /realclouds/<aoi>/<t>/<layer>.png` | `cloudy`, `clear`, `radar`, `mask` or `labels` of one real scene. Both optical images share one stretch, so they can be compared by eye |
| `POST /realcompare` | `{aoi, t, methods, …}`: the same three methods on the real cloud and its shadow, scored against the clear image. Its images and ZIP come from `/compare/<key>/` |
| `GET /change?aoi=&d1=&d2=&source=dw\|classifier` | shares, areas, what became what, agreement with Dynamic World, image addresses |
| `GET /change/<key>/<file>` | an image of that result, or `download.zip`: tables as CSV, images, GeoTIFFs of both maps, the kind of change and the transition |
| `GET /baseline?aoi=&d1=&d2=` | the pixel difference between two dates (Otsu threshold) |
| `GET /provenance?aoi=&dates=&peek=` | the rule-based screening; `peek=1` only returns a saved run |
| `GET /provenance/runs` | saved screenings that open at once, newest first |
| `GET /ablation?aoi=&dates=` | what each of the seven steps of the rules flags; needs a saved screening |
| `GET /results` | the saved scores (below) |
| `POST /live` | `{bbox, start, end, n_dates}` starts an Earth Engine pull (202; 409 while another job runs) |
| `POST /live/realclouds` | `{aoi, start, end, max_pairs?}` searches a pulled area for real clouds |
| `GET /live/jobs`, `GET /live/jobs/<id>` | the jobs with their progress, failures and results |

`GET /results` reads `logs/` and passes on what the files say:

- `study`: the study's final fill and classifier by run name, the sizes of its split, and the classifiers in plain words.
  It comes from the code and `evaluation/splits.json`, so it holds without the weights or the scenes.
- `fusion_eval`, `landcover`, `classifier_benchmark`, `training_runs`, `stage_a`, `stories`: the saved evaluations. Where a
  run was scored again with the final classifier, the newer file replaces the older one (`superseded` lists both).
- `robustness`: the fill's gain on drawn clouds, real clouds, unseen regions and without radar, with the saved verdicts;
  `landcover` in it is the same for the land-cover map, and `frame` is the gain with and without the empty border of the
  exported scenes (the 60% note on Evaluation).
- `program_m`: the search made after the study that led to the Explorer's default fill.
- `missing` and `errors`: files that do not exist yet or could not be read. One bad file never hides the others.

JSON of 2 kB or more is gzipped. Built files have a hash in their name and may be cached for a year; `index.html` is
checked on every load, so a new build shows at once.

## What it guarantees

- **Test sites.** The 7 sites in `evaluation/splits.json["test"]` are never listed, drawn or scored. Names are compared
  without regard to case, because Windows file names are. If the split file cannot be read, the API answers nothing (503).
  Files ending in `_test.json` and the folder `results/` are never read, and a box near a test site is refused.
- **Weights.** A visitor can only pick a file that the server itself found (`dashboard/methods.py`), since opening a
  weights file runs code. A file still being trained is not offered.
- **Default fill.** `WEB_DEFAULT_FUSION` in `backend/web/compare.py` names it: a fill trained after the study, kept by a
  rule written beforehand and never scored on the test sites. On validation it is about 0.1 dB ahead of the study's fill,
  established in one of three training runs (`docs/claims.md`, section S). The page says beside the picker that it is not
  the study's model. `CRCD_FUSION_CKPT` and `CRCD_CLASSIFIER_CKPT` override the defaults.
- **Scores.** Land-cover scores are agreement with Dynamic World, never "accuracy". A real cloud is scored against another
  day's image, so those numbers compare methods and nothing else. Areas from outside the study only illustrate.
- **The empty border.** Exported scenes have a few pixels of zeros along the edge. The app leaves them out
  (`utils/frame.py`); the study's scoring kept them (`docs/experiments.md`, section N).

## Speed and storage

One scene is computed at a time, with `CRCD_WEB_THREADS` threads (default 2). The first fill loads the models and can take
30 seconds; later ones take a few. Results are kept in `web_cache/` under a key made from the settings, the source files
and the weights, so a retrained model is never served from an old result. Each kind of result carries a version number
(`VERSION` in its module) that goes up when the code behind it changes. Which scenes can be opened is remembered in
`web_cache/opens.json`. The folder can be deleted at any time; it fills again.

`CRCD_DASHBOARD_DATA_DIR`, `CRCD_WEB_CACHE`, `CRCD_WEB_LIVE_DIR` and `CRCD_WEB_REAL_DIR` move the folders
(`backend/web/config.py`).

## Design

The look is recorded in [`web/DESIGN.md`](../web/DESIGN.md), what each page is for in
[`web/PRODUCT.md`](../web/PRODUCT.md). In short: the images are prints on neutral grey card, and everything around them is
ink. Colour is kept for evidence: blue for the model's fill, ochre for what lies outside the study or was never evaluated.
Light is the default; the switch in the header changes to dark.

- **Styles.** `web/src/styles/global.css` imports the shared files first, then one file per page. The values are in
  `tokens.css`.
- **Loading.** Each page is its own chunk, fetched when the browser is idle or when its link is hovered. The map library is
  loaded only by pages with a map. The Latin part of the typeface (Commissioner, served by the app) is preloaded.
- **Access.** Text has a contrast of at least 5:1 in both themes. Every control works with the keyboard and has a name,
  every chart has its numbers beside it or in a table, and motion stops when the system asks for less. A box on the globe
  can be drawn with a mouse, a finger, or by typing its centre.
- **Small screens.** Nothing scrolls sideways from 320 px up except wide tables, inside their own frame.
- **Map.** MapLibre GL with Esri World Imagery, credited beside the map. The basemap needs the internet; without it the
  scenes still show on plain ground.

## Tests

```
python -I -m pytest -q tests/test_web_api.py tests/test_web_cache.py tests/test_web_realclouds.py tests/test_web_robustness.py tests/test_web_program_m.py tests/test_warm_web.py
```
```
cd web && npm test && npm run build
```

The Python tests use small made-up scenes, fake models and made-up logs, so they need no data. `npm run build` checks the
types first. What was checked by hand before 29 December 2026 is in
[`docs/notes/webapp_history.md`](notes/webapp_history.md).

## Known limits

- A picture is placed on the map by its bounding box, not reprojected from UTM. Over 4 km the error is below one pixel.
- A long request shows its elapsed time; there is no queue and no way to stop it.
- Some clear dates have no usable Dynamic World labels (two at Madikeri, one at Nagarjuna Sagar). Those scenes are filled and
  compared on PSNR, without a land-cover score.
- The mask of a real cloud comes from Sentinel-2's cloud probability and misses some haze at the edges, which the Gaussian
  fill then spreads into the gap.
- `web/node_modules` (about 220 MB) lies inside OneDrive. If `npm install` is slow, pause syncing.
