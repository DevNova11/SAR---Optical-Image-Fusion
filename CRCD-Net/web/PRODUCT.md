# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary: examiners and reviewers watching a live walkthrough of the CRCD-Net research project (a project review or viva). The student presenter drives the app and narrates. The examiners need to grasp, in minutes, what the system does and whether the evidence supports its claims.

## Product Purpose

CRCD-Net fills cloud gaps in Sentinel-2 optical imagery using Sentinel-1 SAR radar and, since December 2026, other images of the same place. It then maps five land-cover classes (Forest, Agriculture, Urban, Bare Land, Water) and how they change between dates, across 31 train/validation sites in India and the Gulf.

The web app lets the presenter:
- put a site on a map and show its imagery layers;
- compare five ways of handling cloud, side by side, on one scene with a synthetic cloud or, at the 6 validation sites with exported pairs, a real cloud and its shadow: the multi-date fill, the trained SAR-optical fusion fill, the Gaussian fill, the cloud-aware classifier with no fill, and the updated map (older maps, corrected);
- show two-date land-cover change;
- show where a site changed over many dates, since when and how likely that is, with the measured record beside it (Provenance);
- show the evaluated validation results;
- pull Sentinel-1, Sentinel-2 and Dynamic World for any box on Earth, and fill the clouds of its newest image (Any area: outside the study, an illustration only).

Success: an examiner leaves understanding the mechanism and what the evidence does and does not show.

## Positioning

An honest evaluation of SAR-optical gap filling against a no-fill, cloud-aware baseline. The test split is frozen, the statistics are per site, and every result is reported, including the negative ones (for example, the network's better fill does not give clearly closer agreement with Dynamic World than the no-fill classifier). What came after the test run (the multi-date fill, the updated map, the likelihood of a change) is shown as such: validation sites only, no test score.

## Operating Context

- Shown live, on a laptop screen and on a projector: washed out, viewed from across a room, narrated by the presenter.
- Data comes from a local Flask API that reads `logs/` and cached GeoTIFFs.
- Method comparisons run on a CPU and can take several seconds.

## Capabilities and Constraints

- **Views:** Home (one real cloudy scene under a divider, beside its radar, both fills and a clear day; what the evidence shows, with intervals; a map of the sites), Explorer (imagery layers, then the ways of handling a gap side by side), Change (two dates), Provenance (many dates, the likelihood of each change), Evaluation (validation split, per cloud level, PSNR, SSIM and composite SSIM; the fill from other dates; the harder checks), Any area (Earth Engine pulls outside the study, the newest cloudy image included).
- **Clouds are synthetic, or real at 6 validation sites.** A real cloud is scored against the nearest clear date (2 to 10 days away), so compare methods, not absolute numbers. Where no clear image is kept back, nothing is scored and only the fill's own estimate is shown. Land-cover scores are agreement with Dynamic World weak labels from a pretrained model, not ground truth.
- **The 7 test-split sites never appear.** Phase 5 scored them once (2 Dec 2026); Home quotes only their pooled scores, cited from `docs/claims.md`.
- **Scope of design work:** `web/` (Vite, React 19, TypeScript, MapLibre) and, where a page needs it, the web API routes (`backend/api/web_routes.py`, `backend/web/`). The Streamlit dashboard (`dashboard/`) and all model, training, evaluation and data code are out of scope.
- **Terminology:** multi-date fill, fusion fill, Gaussian fill, no fill (cloud-aware classifier), updated map, Dynamic World (DW), hidden pixels, validation and training split, cloud level (10/25/30/60 %).

## Evidence on Hand

- **Real:** evaluation results in `logs/`, served by the API; Sentinel-1/2 scenes and Dynamic World labels for 31 sites; the basemap from Esri World Imagery. Home's example scene is picked by rule (the middle of 24 real cloudy scenes by gain; `tools/make_home_example.py`).
- **Absent:** no testimonials, users or deployment claims exist, and none may be invented. Every number shown comes from the API, or is a claim of record quoted from `docs/claims.md` with its ID.

## Product Principles

1. **Honesty is visible.** "Agreement with Dynamic World, not ground truth" sits wherever a land-cover score appears. Negative and null results are shown as plainly as positive ones.
2. **The imagery is the evidence.** The scene and the map carry the argument; charts and tables support it.
3. **Legible from across the room.** A demo is narrated to a room, often on a projector.
4. **Never expose the test split.**

## Accessibility & Inclusion

- **Projector use:** high contrast and large text.
- **Colour is never the only carrier:** colour-blind-safe series colours with text labels.
- **Keep what already exists:** keyboard focus styles and reduced-motion support.
