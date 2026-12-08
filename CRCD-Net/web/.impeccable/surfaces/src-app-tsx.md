---
version: 2
slug: "src-app-tsx"
primary_target: "src/App.tsx"
related_targets: ["src/pages/Overview.tsx","src/pages/Explorer.tsx","src/pages/Change.tsx","src/pages/Provenance.tsx","src/pages/Results.tsx","src/pages/LiveArea.tsx","src/components/TopBar.tsx","src/components/SiteHeader.tsx","src/components/ui.tsx"]
---

# Surface brief: CRCD-Net web app (all views)

## Scope and mode
- **Scope:** the React app in `web/`: Home, the three study-site workspaces (Explorer, Change, Provenance), Evaluation, and Any area, plus the shared shell (grouped rail, study-site header). Model, training, evaluation and data code stay untouched.
- **Modes, per page:**
  - **Home** (`Overview.tsx`): a research front door, Persuade-lite. A dark night stage with the globe, then findings and the pipeline.
  - **Explorer, Change, Provenance, Any area:** Operate. Shared site header, one caveat, a figure with its controls.
  - **Evaluation** (`Results.tsx`): Read. The answer, then numbered figures each beside a table of the same numbers.
- **Every page:** leads with its answer, then one caveat, then numbered figures ("Fig. N"), then detail collapsed in disclosures.

## Audience, job and constraints
- **Audience:** examiners in a live, narrated demo, on a laptop and on a projector; the presenter drives.
- **Job:**
  - Home: the study, its sites on the night Earth, the findings, the pipeline from radar and optical to provenance.
  - Explorer: one real site's layers, a synthetic cloud, and the fills side by side (before/after swipe).
  - Change: land-cover change between two dates.
  - Provenance: many dates, rule-based screening, hotspot register with CSV and JSON export.
  - Evaluation: every evaluated score with its 95% interval and verdict.
  - Any area: draw a box anywhere and pull it live from Earth Engine, outside the study.
- **Content constraints (the design must keep them):**
  - The 7 test-split sites are never shown.
  - Land-cover scores are "agreement with Dynamic World, not ground truth".
  - No invented numbers.
  - The provenance engine is rule-based and was never evaluated: say so, in a warn Callout, wherever its output appears.
  - Clouds are synthetic.
  - Keep every existing function, route, API call and test.

## Direction contract (as shipped)
- **THESIS:** A quiet graphite console for 31 patches of Earth: near-black ground, flat hairline panels, one blue for action and selection, and imagery in dark screens with registration ticks. It refuses the light keynote sheet and the navy-and-amber ground station it replaces, and the stock Streamlit sidebar-and-expanders it inherits its functions from.
- **OWN-WORLD:**
  - **Colour:** dark default: ground #0c0c0e, rail #111114, panels #151518 on #25252b hairlines, ink #ececef / #a9a9b3 / #96969f. One accent for action, selection and focus: #2f6ae0 (hover #2a63d6, as text #85adff). Light theme behind `[data-theme='light']`: #f6f6f7 ground, white panels, accent #2563eb. Amber (`--warn*`, #e0a447) only for "not evaluated" and "outside the study" notes, warn tags and live areas. Series colours: fusion blue, Gaussian orange, no-fill aqua, references grey (`src/lib/colors.ts`). Imagery screens stay dark (#08080a) in both themes.
  - **Type:** IBM Plex Sans Variable for every word (titles 620 to 660, labels 560 to 580); IBM Plex Mono for numbers, dates in readouts, coordinates, identifiers and "Fig. N". 12px floor; prose capped at about 65ch.
  - **Components:** a 208px grouped rail (Home / Study sites / Evidence / Outside the study; API lamp, theme switch, credit), a top bar with a scrolling station row at 900px and below; the shared study-site header with the site picker; flat 10px panels on 1px hairlines; segmented switches with a sliding thumb; toggle chips; Caveat (grey, one per page) vs Callout tone="warn" (amber); Takeaway; FigTitle; stat rows with mono readouts; ledger tables; hand-rolled SVG charts each beside a table.
- **STORY:** the examiner meets the night Earth turning with the study sites lit and "See the ground through the clouds."; below, three findings and the pipeline whose steps open their workspaces; Explorer hides a synthetic cloud and compares the fills on a real site; Change shows two dates; Provenance steps a site through its dates with the not-evaluated callout in view; Evaluation gives the numbers with their intervals.
- **FIRST VIEWPORT** (Home, 1440x900): rail at left; the dark stage fills the rest: the 52px headline and one subhead at top left, "Open the explorer" (blue), "Pull any area" and "See the evaluation" under it, a split legend; the Black Marble globe centred; a frosted site list docked at the right (validation first, then training); a mono-number strip along the foot (training, validation, test withheld, scenes, classes, fill model).
- **FORM:** dark first, light option; Plex Sans and Plex Mono. Signature interactions: the globe whose dots and list open a site; Explorer's before/after swipe; Provenance's date stops that step every panel in sync.
- **FINISH:** reviewed (`.impeccable/review/finish/`, `finish-fixes/`) and documented in `web/DESIGN.md` and `.impeccable/design.json`.

## Signature interaction
- **The Earth (Home):** the globe turns until touched (never under reduced motion); a site dot or a row in the list opens a card with Explorer, Change and Provenance.
- **Before/after swipe (Explorer):** a draggable blue divider between two layers.
- **Date stops (Provenance):** picking dates moves every panel to that date.

## Replaced directions
- The "night ground station" world (navy-black, sodium amber, Atkinson Hyperlegible) was replaced in the build by the shipped graphite console; this brief records the change.
- "The Keynote Stage" (light, Apple-like, system fonts, #0071e3) was replaced on 2026-12-07 at the user's request.
- The "research poster you can drive" world (seed:91bf174078803809) was replaced on 2026-11-26.

## Unresolved
- The land-cover benchmark behind Home's third finding and Evaluation's land-cover section is the old P1 benchmark (an API data question).
