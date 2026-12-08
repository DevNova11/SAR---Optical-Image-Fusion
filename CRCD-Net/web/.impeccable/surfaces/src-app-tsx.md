---
version: 1
slug: "src-app-tsx"
primary_target: "src/App.tsx"
related_targets: ["src/pages/Overview.tsx","src/pages/Explorer.tsx","src/pages/Provenance.tsx","src/pages/Change.tsx","src/pages/Results.tsx"]
---

# Surface brief: CRCD-Net web app (all views)

## Scope and mode
- **Scope:** the React app in `web/`: Home, Explorer, Provenance (new), Change and Evaluation, plus the shared shell. A new read-only API route (`GET /api/web/provenance`) serves the Provenance workspace; model, training, evaluation and data code stay untouched.
- **Mode:** Operate (Home's first viewport borrows Persuade's stage).

## Audience, job and constraints
- **Audience:** examiners in a live, narrated demo, on a laptop and on a projector; the presenter drives.
- **Job:** the August Streamlit console's functions, in one place:
  - Home: the night Earth, the sites, the pipeline from radar and optical to provenance, the findings;
  - Explorer: a real site's layers and the three ways of handling cloud side by side;
  - Provenance & early warning (multi-date T1…TN): temporal viewer with reliability maps, provenance maps, hotspot register with CSV and JSON export, hotspot drill-down;
  - Change (two dates): the land-cover change view;
  - Evaluation: the evaluated numbers with verdicts, PSNR, SSIM and composite SSIM.
- **Constraints:**
  - keep every existing function, route, API call and test;
  - the test split is never shown;
  - no invented numbers;
  - the provenance engine is rule-based and was never evaluated: say so wherever its output appears.

## Direction contract
- **THESIS:** A night-side ground station for 31 patches of Earth: the VIIRS night-lights globe on navy-black, and each workspace a station on a left rail, its instruments in hairline-framed panels with registration ticks. It refuses the light keynote sheet it replaces and the stock Streamlit sidebar-and-expanders it inherits its functions from.
- **OWN-WORLD:**
  - **Colour:** navy-black ground #070B14, panels #0D1422 on #1C2740 hairlines, ink #E6ECF5, secondary #A7B4C8, faint #8291A8. The one action colour is sodium-vapour amber #F2B34A (the city lights on the night Earth), on filled buttons with ink-dark text, the active station and the focus ring; atmosphere blue #6FB7FF only for links and the globe limb. Frosted glass only where the globe or a map passes under a panel. Daylight theme: #EEF2F7 ground, white panels, amber deepened to #8A5200 for text. Series colours stay the validated fusion blue, Gaussian orange, no-fill aqua. Provenance levels use one ordinal ember ramp with their names printed beside every swatch.
  - **Type:** Atkinson Hyperlegible Next for display (700, tight tracking) and text (400 and 500), chosen for legibility across a projected room; Atkinson Hyperlegible Mono only for measurement: coordinates, dates, readouts, table numbers, run IDs.
  - **Components:** a 240 px station rail (mark, five stations with a one-line readout each, the API lamp, the theme switch); panels with 10 px corners and 1 px hairlines; imagery in frames with four corner ticks; hardware segmented switches (inset track, raised amber-edged thumb); underline tabs; telemetry rows of label and mono value.
- **STORY:** the examiner meets the Earth turning at night with the 31 sites glowing and the sentence "See the ground through the clouds."; below, the pipeline is drawn as a signal chain whose stages open their workspaces and say which are evaluated and which are rule-based; Explorer shows the fills on a real site; Provenance steps a site through four real dates and ranks its hotspots, with the not-evaluated banner in view; Evaluation gives the numbers and verdicts.
- **FIRST VIEWPORT** (Home, 1440x900): rail at the left; the stage fills the rest, navy-black: the headline at about 64 px and one subhead at top left, the amber "Open the explorer" button and an "Evaluation" link under it; the globe about 600 px across, right of centre, turning, sites as amber and blue dots; a frosted site panel docked at the stage's right edge (validation first), a picked site opening Explorer, Provenance and Change; a mono telemetry strip along the stage's foot (sites, splits, test withheld, bands).
- **FORM:** seed: none (pinned) — "use the functionality to the one similar to august streamlit but with the new necessary features and the dark earth console / use type faces wisely", theme "Dark first, light option". Signature interaction: Provenance's T1…TN scrubber that steps every panel in sync; the globe whose dots open a site; Explorer's before/after swipe.
- **FINISH:** unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Signature interaction
- **Timeline scrubber (Provenance):** T1…TN as stops on a rail; arrow keys or a click move every panel (optical, SAR, fused, reliability) to that date.
- **The Earth (Home):** the globe turns until touched; a site dot or a site in the panel opens a card with Explore, Provenance and Change.
- **Before/after swipe (Explorer):** between the cloudy input and the chosen method's output.

## Replaced directions
- "The Keynote Stage" (light, Apple-like) was replaced on 2026-12-07 at the user's request.
- The "research poster you can drive" world (seed:91bf174078803809) was replaced on 2026-11-26.

## Unresolved
- The land-cover benchmark behind Home's third finding and Evaluation's land-cover section is the old P1 benchmark (an API data question).
