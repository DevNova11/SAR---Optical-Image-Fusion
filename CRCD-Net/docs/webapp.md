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
running server for everything the pages open with (2 to 40 seconds for each new result, nothing for a saved one).

A clone of the repository has three demo sites, two early networks and every saved score. Evaluation then shows the same
numbers as the full copy. The maps offer the three sites, what needs a missing file is switched off with a sentence that
says why, and Provenance says that its likelihoods were checked with other networks.

## Pages

| Page | What it is for |
|---|---|
| **Home** `#/` | What the project does, on two real examples. First a filled gap: a cloudy day over Madikeri under a divider, with the radar image, the network's fill, the fill from other dates or a clear day beside it. The example was picked by rule, not by eye: of the 24 real cloudy scenes, one of the two in the middle by gain (`tools/make_home_example.py`). Then one chart of what each of the two fills gains and under which conditions, with four findings beside it. Then a change: the first hotspot of the same site's list, cut out of every date, outlined from the first date that shows it, with what is wrong about it. Last a map to choose a site from. |
| **Explorer** `#/explorer` | Hide part of a scene under a drawn cloud (5 to 60% of it; the cloud shows at once and grows with the slider), or take a real cloudy date, and handle the gap in five ways: the multi-date fill (other dates of the place, fitted to this image), the fusion fill (the network), the Gaussian fill, no fill (the classifier reads radar under the cloud), and the updated map, which has no image: Dynamic World's maps of other dates, corrected by today's radar and the filled image. The large print compares any two pictures with a divider; the tag on its left side is a list, so a fill can stand against the true image. After a run come the scores, all methods side by side, a map of where each land-cover map is likely wrong (*Doubt*, only for the ways whose estimate held up on the validation sites), the images the multi-date fill was made from, the scores per class and a ZIP. On a cloudy image that nothing is kept back for, the scores give way to the multi-date fill's own estimate of how close it comes. The fold "Model weights" changes the models. |
| **Change** `#/change` | What changed at one site between two dates, from Dynamic World's maps (at once) or from our classifier (a few seconds). Two maps also differ where neither is sure, so a link leads to the likelihood of each change, on Provenance. The map lies on the later date's image, greyed. The share and area of each kind of change, "other" (none of the three tracked kinds) among them, a table of what became what, a ZIP with GeoTIFFs. Where the study expected a certain change, it says whether the classifier found it. Below, on request, the plain pixel difference. |
| **Provenance** `#/provenance` | What changed over 2 to 8 dates, since when, and how likely that is (`provenance/change_story.py`). It reads as soon as a site or a date is picked, with two trained classifiers averaged: the three runs of the default one and one run of a second recipe. One setting says how sure it has to be: 15, 30 or 50% likely. Swaps between farmland and forest are a kind of their own, because in a region new to the classifiers they are right about one time in four. Where there are some, the page says how much ground that is, and a checkbox leaves them out. In an area outside the study it is ticked at first (`swaps=0` or `1` in the address says otherwise). Three maps (likelihood, kind of change, since when), a strip of dates, and a list of hotspots, each with a crop of every date, the class the classifier sees there, what Dynamic World says, and a link to Esri's archive of sharper images of the spot. Beside the answer stands how often it is right: at this site, and on the validation sites when they are read with as many dates. Two folds show the whole measurement, also by kind of change. The list saves as CSV, the outlines as GeoJSON, the numbers behind the maps as GeoTIFF. |
| **Evaluation** `#/results` or `#/evaluation` | The saved scores on the validation sites, in six parts: filling the gap; the fill from other clear dates, with what it gains under real clouds, also at the training sites, and at 100 places drawn by lot, what an image of the same days adds and how far its own estimate can be trusted; the land-cover map; the map that starts from maps of other dates; finding change, how often it is right against how much it finds, also in regions the classifier never saw; and harder checks of the study's fill (real clouds, a region never trained on, radar switched off). Each part opens with its answer in one sentence and a chart with 95% intervals; the full tables are folded at the end. Except in the parts on other dates and on change, the page is about the study's final fill, not about the later one the Explorer starts with. |
| **Any area** `#/live` | Says first what to expect of a place outside the study, from the 100 places drawn by lot. Draw a box anywhere on Earth, or type its centre, choose dates and get Sentinel-1, Sentinel-2 and Dynamic World from Earth Engine by the study's recipe. The dates start on one day of the year, 1 February as in most of the study's images (1 July north of 35° N), and those in between stay on it, because crops and leaves of another season pass for change. The area then opens in the other pages, marked as outside the study. For an area already here there are two searches. One fetches the newest image with a cloud to fill, together with up to four images of the ten days to either side; all of them go into the multi-date fill, so nothing is scored. Its radar image may be up to 24 days away, because Sentinel-1 passes over some places no more often; the Explorer says so when it is more than 6. The other finds cloudy dates to test the fills on: a clear image near each is kept back, and the fills are scored against it. |

Two tools work on the maps of all three. *Blink* shows the two pictures of a divider whole and in turn, so that what differs
jumps. Pointing at a place, or tapping it, says what the maps hold there: on Explorer Dynamic World's class and the one on the
map of the method on show, on Change the class on either date, on Provenance the likelihood of a change and the class on every
date (`web/src/lib/spot.ts`; it reads the colours of the pictures, so it can say nothing they do not show).

Explorer, Change and Provenance keep the site, the dates and the source in the address, so a link opens the same view
(`#/change?aoi=mandya_city&d1=2018-02-01&d2=2024-02-01&source=dw`). Back, forward and reload return to the place on the page
where the reader was (`web/src/lib/place.ts`).

## API

All under `/api/web`. A request for a test site is refused with 403 on every route.

| Endpoint | Returns |
|---|---|
| `GET /meta` | classes and colours, methods, layers, kinds of change, the number of sites with scenes here, the weights to choose from (label, group, which is the default and why), limits |
| `GET /aois`, `GET /aois/<aoi>` | sites with their dates, the dates that have Dynamic World labels, and bounds. A date whose files cannot be opened is left out |
| `GET /layer/<aoi>/<date>/<layer>.png` | `s2_rgb`, `s2_nir`, `s1_false` or `dw_labels`; transparent where there is no data |
| `GET /cloudy/<aoi>/<date>.png?cloud=&seed=` | the scene under a drawn cloud, before anything is filled. It hides the share it is asked for to a quarter of a percent: the evaluation's rectangles, the last one kept smaller. The evaluation lays whole ones until its level is passed, so its 25% hides 30% of a validation scene on average |
| `POST /compare` | `{aoi, date, cloud, seed, methods, fusion_ckpt?, classifier_ckpt?}` gives a manifest with settings, scores and image addresses |
| `GET /compare/<key>/<file>` | an image of that result, or `download.zip`: scores, images and GeoTIFFs of each fill, each map and the mask |
| `GET /realclouds` | the real cloudy scenes of each site: dates, days between the cloudy and the clear image, the share that is hidden and what of it is cloud and shadow (counted on the exported mask, as a run counts), whether labels exist. `t_ref` is null where no image is kept back as a check; `near` lists the images of the same days that came along, `radar` the days its radar image was taken |
| `GET /realclouds/<aoi>/<t>/<layer>.png` | `cloudy`, `clear`, `radar`, `mask` or `labels` of one real scene, or `near-<date>` for an image of the same days. All optical images share one stretch, so they can be compared by eye |
| `POST /realcompare` | `{aoi, t, methods, …}`: the same methods on the real cloud and its shadow, scored against the clear image. Without one there are no scores, only the multi-date fill's own estimate. Its images and ZIP come from `/compare/<key>/` |
| `GET /change?aoi=&d1=&d2=&source=dw\|classifier` | shares, areas, what became what, agreement with Dynamic World, image addresses |
| `GET /change/<key>/<file>` | an image of that result, or `download.zip`: tables as CSV, images, GeoTIFFs of both maps, the kind of change and the transition |
| `GET /baseline?aoi=&d1=&d2=` | the pixel difference between two dates (Otsu threshold) |
| `GET /provenance?aoi=&dates=d1,d2,…&swaps=` | where a site changed over its dates (default: all, at most the last eight), how likely, since when: images per date, and for each of the three bars its maps, shares, hotspots and agreement with Dynamic World; `swaps=0` leaves out swaps between farmland and forest and says how much ground that is, `swaps=1` counts them; without either they count on the study's sites and are left out anywhere else |
| `GET /provenance/<key>/<file>` | an image of that result, `hotspots_<bar>.geojson` (`more`, `balanced`, `surer`) or `change.tif` (likelihood in percent, class before, class after, number of the first date with the new class; swaps that were left out are not named in it either) |
| `GET /ablation` | how often that reading is right, by kind of change and without such swaps too, and what each of its steps adds, from `logs/change_story/`; 404 before it has been scored |
| `GET /results` | the saved scores (below) |
| `POST /live` | `{bbox, start, end, n_dates}` starts an Earth Engine pull (202; 409 while another job runs) |
| `POST /live/realclouds` | `{aoi, start, end, max_pairs?}` searches a pulled area for real clouds |
| `POST /live/newest` | `{aoi}` fetches the newest image of a pulled area with 5 to 80% of the box under cloud or shadow, from the last 90 days, with the images of its days and a radar image of at most 24 days before or after |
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
- `multidate`: the fill from other dates (`logs/multidate/`, `docs/experiments.md` section T), all made after the study
  and scored on the validation sites only: `fill`, `real`, `landcover` and `change`; `map` (the updated map against its
  parts); `cloudy` (when the other dates are cloudy too); `expect` (the fill's own estimate against the measured value);
  `near`, `near_across` and `several` (images of the same days); and `claims`, the verdicts of the study's rule on all
  of these (`evaluation/multidate_claims.py`, `docs/claims.md` section Z). Two parts are not from the validation sites.
  `real_more` holds the 92 real cloudy scenes at 23 training sites (`logs/multidate/claims_train.json`, `docs/claims.md`
  section AA); once it is there, the page has a part of its own on real clouds. `elsewhere` holds the gains at the 100
  places drawn by lot (`logs/more/claims_fills_curved.json`), in all and by the main cover of the place, and under
  `aside` at the 25 of them that no setting of the fill was chosen on.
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
- **Default classifier.** `WEB_DEFAULT_CLASSIFIER` in the same file names it: the class-balanced one, which agrees best with
  Dynamic World after the multi-date fill and leads on every kind of change between two clear dates. That was picked on
  validation, and the page says so. It is not the study's classifier, which the Explorer also offers.
- **Multi-date fill.** It has no trained weights: `fusion/multidate.py` fits smooth curves and small decision trees inside
  each scene, or a straight line where little ground is visible (`curved=True`, since 2026-12-30; the straight line alone
  before that). The other dates of a scored scene are at least 90 days away, and for a real cloud at least 60 days from
  the check image, because each date is a composite that could contain that very image. Where nothing is scored, only
  dates within 45 days of the cloudy image stay out. All images used are named under the method and in the ZIP.
- **Its own estimate.** The expected PSNR comes from how well the fill matches the visible ground. On validation scenes
  under a drawn 25% cloud it was 1.3 dB off on average, more often too high than too low, and within the margin of 2.5 dB
  on 22 of 24. Under real clouds it cannot be checked, because the image to check against is from another day. It is shown only where other dates cover at least 90% of the gap.
- **Updated map.** `semantics/updated_map.py`. It agrees with Dynamic World better than any map made from a fill, but it
  starts from the same product on other dates, and the page says that part of the lead is the product agreeing with itself.
- **Likelihood of a change.** It says how often Dynamic World's class changed too on pixels like that one, not how likely a
  change on the ground is. It was fitted on the training sites and measured on the validation sites
  (`docs/experiments.md`, sections V, X.3 and AB), for the default classifier read together with a second one
  (`semantics/weights/soft/s1_s0.pt`). Where that file is missing, the default classifier reads alone, with numbers and a
  record of its own; for any other classifier the page quotes no record. The record on show is the one of the reading on
  show: with the swaps between farmland and forest or without them, with two dates or with more.
- **Doubt.** `semantics/sureness.py` turns the classifier's own probability into the chance that its class is wrong, fitted
  on the training sites. On the validation sites it had to be right to 10 points in every tenth. It was for the multi-date
  fill, the updated map and no fill under a drawn cloud, and for the updated map under real clouds. Everywhere else the
  sheet says "no estimate" (`docs/experiments.md`, sections Z and AD.3).
- **Scores.** Land-cover scores are agreement with Dynamic World, never "accuracy". A real cloud is scored against another
  day's image, so those numbers compare methods and nothing else. Areas from outside the study only illustrate.
- **The empty border.** Exported scenes have a few pixels of zeros along the edge. The app leaves them out
  (`utils/frame.py`); the study's scoring kept them (`docs/experiments.md`, section N).

## Speed and storage

One scene is computed at a time, with half of the computer's processor threads and at most 8, for PyTorch, numpy and
scikit-learn alike (`CRCD_WEB_THREADS` sets another number; the maps and fills do not depend on it). `app.py` loads the
default models and scikit-learn in the background when the app is first opened, because that takes longer than a run does
(`CRCD_WEB_WARM` in its configuration).
The classifier's probabilities of the last 16 clear scenes stay in memory, so another choice of dates on Change or
Provenance costs little. Results are kept in `web_cache/` under a key made from the settings, the source files
and the weights, so a retrained model is never served from an old result. Each kind of result carries a version number
(`VERSION` in its module) that goes up when the code behind it changes. Which scenes can be opened is remembered in
`web_cache/opens.json`. The folder can be deleted at any time; it fills again.

`CRCD_DASHBOARD_DATA_DIR`, `CRCD_WEB_CACHE`, `CRCD_WEB_LIVE_DIR` and `CRCD_WEB_REAL_DIR` move the folders
(`backend/web/config.py`).

## Design

The look is recorded in [`web/DESIGN.md`](../web/DESIGN.md), what each page is for in
[`web/PRODUCT.md`](../web/PRODUCT.md). In short: the images are prints on neutral grey card, and everything around them is
ink. Colour is kept for evidence: blue for the network's fill, magenta for the multi-date fill, ochre for what lies outside
the study, amber for how likely a change is. The updated map has a dot in ink, because it is made of maps, not of an image.
Light is the default; the switch in the header changes to dark.

- **Styles.** `web/src/styles/global.css` imports the shared files first, then one file per page. The values are in
  `tokens.css`.
- **Loading.** Each page is its own chunk, fetched when the browser is idle or when its link is hovered. The map library is
  loaded only by pages with a map. The Latin part of the typeface (Commissioner, served by the app) is preloaded.
- **Errors.** An error inside a page stays there and is shown in its words; the menu and the other pages still work
  (`web/src/components/PageGuard.tsx`). A tab that was open while the app was built again takes the new build by itself
  when it needs code that is gone.
- **Access.** Text has a contrast of at least 4.8:1 in both themes, labels inside the bars of a chart included. Every
  control works with the keyboard and has a name, a table that is larger than its window can be reached with Tab and
  scrolled with the arrows, every chart has its numbers beside it or in a table, and motion stops when the system asks for
  less. A box on the globe can be drawn with a mouse, a finger, or by typing its centre. The rules of axe-core for WCAG 2.2
  A and AA find nothing broken on any page; such rules see only a part of what a person would notice.
- **Small screens.** Nothing scrolls sideways from 320 px up except wide tables, inside their own frame.
- **On paper.** Printing a page, or saving it as a PDF, gives its result without the controls: white, in the light colours,
  with whole tables. The colours of maps, keys and shaded tables are printed also where the browser is set to leave out
  backgrounds. Folds that are open are printed, closed ones are not. The link at the foot of every page first fetches
  the pictures further down; Ctrl + P prints at once.
- **Map.** MapLibre GL with Esri World Imagery, credited beside the map. The basemap needs the internet; without it the
  scenes still show on plain ground.

## Tests

```
python -I -m pytest -q tests/test_web_api.py tests/test_web_cache.py tests/test_web_realclouds.py tests/test_web_robustness.py tests/test_web_program_m.py tests/test_web_multidate.py tests/test_warm_web.py tests/test_change_story.py tests/test_make_home_example.py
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
