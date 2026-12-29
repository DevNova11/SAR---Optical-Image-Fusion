---
name: CRCD-Net web app
description: A quiet graphite console for 31 patches of Earth, where radar fills the cloud gaps in optical imagery.
colors:
  ground: "#0c0c0e"
  ground-2: "#111114"
  panel: "#151518"
  panel-2: "#1b1b1f"
  line: "#25252b"
  line-2: "#34343b"
  field-line: "#6a6a74"
  ink: "#ececef"
  ink-2: "#a9a9b3"
  ink-3: "#96969f"
  accent: "#2f6ae0"
  accent-hover: "#2a63d6"
  accent-ink: "#85adff"
  on-accent: "#ffffff"
  accent-soft: "rgba(61, 123, 245, 0.13)"
  accent-line: "rgba(133, 173, 255, 0.5)"
  link: "#85adff"
  focus: "#85adff"
  ok: "#46b884"
  bad: "#f07470"
  warn: "#e0a447"
  warn-ink: "#e8b25e"
  warn-line: "rgba(224, 164, 71, 0.45)"
  warn-soft: "rgba(224, 164, 71, 0.08)"
  screen: "#08080a"
  screen-line: "#232328"
  tick: "rgba(236, 236, 240, 0.45)"
  light-ground: "#f6f6f7"
  light-panel: "#ffffff"
  light-line: "#e3e3e7"
  light-ink: "#17171a"
  light-ink-2: "#4d4d57"
  light-ink-3: "#686872"
  light-accent: "#2563eb"
  light-accent-hover: "#1d4ed8"
  light-warn-ink: "#8a5a10"
typography:
  display:
    fontFamily: "IBM Plex Sans Variable, IBM Plex Sans, system-ui, sans-serif"
    fontSize: "clamp(34px, 3.5vw, 52px)"
    fontWeight: 660
    lineHeight: 1.02
    letterSpacing: "-0.028em"
  headline:
    fontFamily: "IBM Plex Sans Variable, IBM Plex Sans, system-ui, sans-serif"
    fontSize: "30px"
    fontWeight: 650
    lineHeight: 1.06
    letterSpacing: "-0.024em"
  title:
    fontFamily: "IBM Plex Sans Variable, IBM Plex Sans, system-ui, sans-serif"
    fontSize: "22px"
    fontWeight: 620
    lineHeight: 1.18
    letterSpacing: "-0.016em"
  title-s:
    fontFamily: "IBM Plex Sans Variable, IBM Plex Sans, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 620
    lineHeight: 1.12
    letterSpacing: "-0.01em"
  body:
    fontFamily: "IBM Plex Sans Variable, IBM Plex Sans, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "tnum"
  label:
    fontFamily: "IBM Plex Sans Variable, IBM Plex Sans, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 580
    lineHeight: 1.35
  caption:
    fontFamily: "IBM Plex Sans Variable, IBM Plex Sans, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 560
    lineHeight: 1.35
  readout:
    fontFamily: "IBM Plex Mono, ui-monospace, Cascadia Mono, Menlo, Consolas, monospace"
    fontSize: "22.5px"
    fontWeight: 500
    lineHeight: 1.15
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  mono:
    fontFamily: "IBM Plex Mono, ui-monospace, Cascadia Mono, Menlo, Consolas, monospace"
    fontSize: "12.5px"
    fontWeight: 400
    letterSpacing: "0em"
    fontFeature: "tnum"
rounded:
  xs: "4px"
  sm: "6px"
  md: "8px"
  lg: "10px"
  xl: "14px"
  pill: "999px"
spacing:
  s-1: "4px"
  s-2: "8px"
  s-3: "12px"
  s-4: "16px"
  s-5: "24px"
  s-6: "32px"
  s-7: "52px"
  s-8: "80px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    height: "42px"
    padding: "0 18px"
  button-primary-hover:
    backgroundColor: "{colors.accent-hover}"
  button-secondary:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    height: "42px"
    padding: "0 18px"
  button-secondary-hover:
    backgroundColor: "{colors.panel-2}"
  button-small:
    rounded: "{rounded.sm}"
    height: "34px"
    padding: "0 13px"
  segmented-track:
    backgroundColor: "{colors.ground-2}"
    rounded: "{rounded.md}"
    padding: "3px"
  segmented-option:
    textColor: "{colors.ink-2}"
    rounded: "{rounded.sm}"
    height: "32px"
    padding: "0 13px"
  segmented-thumb:
    backgroundColor: "{colors.panel-2}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
  chip-toggle:
    textColor: "{colors.ink-2}"
    rounded: "{rounded.sm}"
    height: "36px"
    padding: "0 13px 0 10px"
  chip-toggle-on:
    backgroundColor: "{colors.accent-soft}"
    textColor: "{colors.ink}"
  select:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    height: "42px"
    padding: "0 36px 0 12px"
  panel:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.lg}"
    padding: "24px"
  caveat:
    backgroundColor: "{colors.ground-2}"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.lg}"
    padding: "13px 16px"
  callout-warn:
    backgroundColor: "{colors.warn-soft}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
    padding: "13px 16px"
  takeaway:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
    padding: "16px 18px"
  badge:
    backgroundColor: "{colors.ground-2}"
    textColor: "{colors.ink-2}"
    typography: "{typography.caption}"
    rounded: "{rounded.xs}"
    height: "24px"
    padding: "0 9px"
  station:
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "8px 10px"
  station-current:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
  image-screen:
    backgroundColor: "{colors.screen}"
    rounded: "{rounded.md}"
---

# Design System: CRCD-Net web app

## Overview

**Creative North Star: "The Quiet Graphite Console"**

A research instrument for a narrated demo: graphite neutrals, flat panels drawn with hairlines, and one blue that means "you can act here" or "this is selected". Nothing else on the screen is coloured except data (series, land-cover classes, change types, priority levels) and status (ok, warning, error), and a colour always rides with a label. Imagery sits in near-black screens with four registration ticks, dark in both themes, like a monitor in a lit room. Dark is the default; a light theme is one click away in the rail and serves as the projector fallback.

The pages are calm and evidence-first. Every page leads with its answer, then carries exactly one standing caveat, then numbered figures ("Fig. 1" in mono), and puts method detail in collapsed disclosures. Density is moderate: a 208px rail, a 1380px content cap, prose held to about 65ch, numbers in IBM Plex Mono so they line up and read as instrument values.

Home is the one place the console raises its voice: a dark night stage with the NASA Black Marble globe, a 52px headline and the site list in a frosted panel. Every other page is an operating surface (Explorer, Change, Provenance, Any area) or a reading surface (Evaluation). The system replaces two discarded looks, a light keynote sheet with system fonts and a navy-and-amber night ground station; neither returns.

**Key Characteristics:**
- Near-black graphite ground (dark default) and a neutral light theme behind `[data-theme='light']`.
- One blue accent for action, selection and focus; the amber is reserved for "not evaluated" and "outside the study".
- Hairline structure (1px lines) instead of nested boxes; shadows only on floating things.
- IBM Plex Sans for words, IBM Plex Mono for measurement; 12px floor.
- Imagery always in dark screens with corner registration ticks.
- Motion is small and physical (spring-driven thumbs and disclosures) and turns off under reduced motion.

## Colors

Graphite neutrals carry the whole interface; one cobalt blue does the acting and one amber does the warning, and each has a single job.

### Primary
- **Console Blue** (accent; light theme Light Console Blue): filled primary buttons with white text, the current station's outline, the segmented thumb's edge, the slider track, the active underline tab, selected tiles and table rows (as Accent Wash), toggle-chip checks. Hover darkens (accent-hover) so white text stays above 4.5:1.
- **Signal Blue Ink** (accent-ink, link, focus): blue used as text or line on the dark ground: links, "Fig. N" numbers, the readout value beside a field label, focus rings, the current station's icon.
- **Accent Wash / Accent Line** (accent-soft, accent-line): the selected-but-not-filled state: pressed chips, picked and best table rows, the takeaway's border, the segmented thumb's border.

### Secondary
- **Sodium Amber** (warn, warn-ink, warn-line, warn-soft): only on the warn Callout, warn tags and the notice box, and on live-area dots. It means one of two things: a result that was never evaluated (Provenance's rule-based screening) or data from outside the study (Any area, live areas), plus empty or failed states.

### Neutral
- **Graphite Ground** (ground): the page.
- **Rail Graphite** (ground-2): the rail, the inset tracks of segmented controls and steppers, the caveat box, badges.
- **Panel Graphite / Raised Graphite** (panel, panel-2): flat panels; panel-2 for hover and the segmented thumb.
- **Hairline / Strong Hairline** (line, line-2): all structure; line-2 for button and chip borders and table heads.
- **Field Edge** (field-line): select and search borders, kept above 3:1.
- **Ink / Ink 2 / Ink 3** (ink, ink-2, ink-3): text, secondary text, quiet labels; ink-3 was lifted to 6.1:1 on the panel for the projector.
- **Screen Black / Screen Line / Tick** (screen, screen-line, tick): imagery screens, identical in both themes.
- **Status** (ok, bad): the API lamp, ok tags, error notices.

Light theme values (light-*) follow the same roles: #f6f6f7 ground, white panels, #e3e3e7 hairlines, #17171a ink, #2563eb accent, and the amber deepened to #8a5a10 for text.

### Data colours (from `src/lib/colors.ts`, not CSS tokens)
A method keeps one colour everywhere: fusion blue, Gaussian-fill orange, no-fill / cloud-aware aqua, mean-fill yellow, references (true optical, Dynamic World) neutral grey; further fusion runs take magenta, violet, red, green. Two validated slot sets exist, one per theme (dark: #3987e5, #d95926, #199e70, #c98500, ...; light: #2a78d6, #eb6834, #1baf7a, #eda100, ...). Site splits: validation in accent blue (#5b93ff dark / #2563eb light), training in light neutral, live areas in amber.

### Named Rules
**The One Blue Rule.** Blue means action, selection or focus, nothing else. It is never decoration, never a heading colour, never a background wash outside a selected state.

**The Amber Means Not-Evidence Rule.** Amber marks only what is not evaluated or outside the study. A standing note about how to read a number is grey (Caveat), never amber.

**The Labelled Colour Rule.** A colour never carries meaning alone: every swatch, dot, series and status tag has its name beside it.

## Typography

**Body Font:** IBM Plex Sans Variable (self-hosted via @fontsource-variable, with IBM Plex Sans, system-ui fallbacks)
**Label/Mono Font:** IBM Plex Mono 400 and 500 (with ui-monospace, Cascadia Mono, Menlo, Consolas)

**Character:** One humanist-grotesque family at fractional variable weights (520 to 660) for every word, and its mono sibling for every measurement, so the page reads as prose plus instrument readouts. Headings run tight (-0.01 to -0.028em) and balanced; body sets tabular figures globally.

### Hierarchy
- **Display** (660, clamp(34px, 3.5vw, 52px), 1.02): Home's stage headline only.
- **Headline** (650, 30px, 1.06): page titles and the study-site name in the site header.
- **Title** (620, 22px, 1.18): figure titles, led by a mono "Fig. N" in accent-ink at max(13px, 0.66em). Home's section heads run 650 at clamp(22px, 2vw, 28px).
- **Title S** (620, 17px): small figure titles, finding claims, the takeaway claim (600, 17.5px).
- **Body** (400, 16px, 1.5): page subs and prose, capped at 65ch; ledes at 17px.
- **Label** (580, 14px): buttons, field labels, station names, selects, captions and caveats (14px, 1.5).
- **Caption** (560, 12 to 13.5px): segmented options and chips (12.5px), table heads (12.5px), badges, stat labels, rail group labels and credits (12px). 12px is the floor.
- **Readout** (Plex Mono 500, 22.5px): stat values. Table numbers, coordinates, dates in readouts, run IDs and cache keys use Plex Mono at 12.5 to 13px (.num at 0.94em, code strings at 0.88em).

### Named Rules
**The Numbers Are Mono Rule.** Numbers that are read as values (table cells, stat readouts, coordinates, slider values, run IDs, "Fig. N") are IBM Plex Mono with tabular figures. The one exception is Home's display finding figures, which stay in Plex Sans with tabular figures so "+0.67" does not open up.

**The 12px Floor Rule.** No text below 12px, anywhere, at any breakpoint.

**The 65ch Rule.** Prose, caveats, callouts and takeaways are capped at about 65ch.

## Layout

A two-column shell: a sticky 208px rail on Rail Graphite with a hairline right edge, then the workspace. Pages cap at 1380px with 32px top and 40px side padding and 80px bottom. Spacing runs on an 8-step scale (4, 8, 12, 16, 24, 32, 52, 80); sections are separated by 52px, page heads by 24px.

Each study page (Explorer, Change, Provenance) opens with the shared study-site header: the site name and split badge with one line under it, the labelled site picker at right, an optional full-width note, then the page's own labelled controls in one row, closed by a hairline. Content follows in 2- and 3-column grids with 16px gaps.

Page modes: Home is a research front door (a full-height night stage, then findings and the pipeline as hairline-topped columns on a subgrid, no boxes). Explorer, Change, Provenance and Any area operate: header, one caveat, a figure with its controls panel. Evaluation reads: answer first, then numbered figures each beside a table of the same numbers, detail collapsed.

Responsive: below 1500px the Home stage stacks copy above the globe with the site list in a 300px right column. At 1020px 3-column grids become 2. At 900px and below the rail becomes a sticky top bar (92% ground-2 with a 14px backdrop blur): brand, API lamp and theme switch on one line, the stations in a horizontally scrolling row beneath, group labels and readouts hidden. At 720px titles step down (title-m 21px), pages pad 24/16px, grids go to one column, the site picker and segmented controls go full width.

## Elevation & Depth

Flat by default. Panels, the takeaway, the caveat and stat rows sit on the ground with a 1px hairline and no shadow; depth comes from the three-step graphite ramp (ground, ground-2, panel) and from hairlines, never from stacking boxes inside boxes.

### Shadow Vocabulary
- **Inset track** (`box-shadow: inset 0 1px 2px rgba(0,0,0,0.45)`, light 0.07): the recessed track of segmented controls and steppers.
- **Raised thumb** (`box-shadow: 0 2px 6px rgba(0,0,0,0.28)`): the segmented thumb and slider knobs (0.4).
- **Primary lift** (`box-shadow: 0 1px 0 rgba(255,255,255,0.22) inset, 0 6px 16px -8px rgba(133,173,255,0.6)`): primary buttons only.
- **Float** (`box-shadow: 0 12px 32px rgba(0,0,0,0.5)`, light 0 12px 30px rgba(23,23,26,0.12)): chart tooltips and map popups, on Glass (rgba(17,17,20,0.8) with a 14px blur).
- **Status halo** (`box-shadow: 0 0 0 3px` status colour at 22%): the API lamp dot.

### Named Rules
**The Float-Only Shadow Rule.** Only things that float over content (tooltips, map popups, the Home site panel, the narrow top bar) get a drop shadow or a blur. Anything in the flow is flat.

## Shapes

Small, consistent corners: 4px for badges and tags, 6px for buttons, inputs, chips and segment options, 8px for stations, segmented tracks, image screens and tooltips, 10px for panels, caveats, callouts and takeaways; pill only for the rail's theme switch. Lines are 1px everywhere; the active underline tab is a 2px accent bar with rounded ends. Image screens carry four 12px corner ticks (1.5px stroke, inset 7px) in a translucent white, in both themes. Dots are round (map sites, the API lamp, badge swatches); legend swatches are 12px with 3px corners.

## Components

### Buttons
Quiet, rectangular, decisive only when primary.
- **Shape:** gently squared (6px), 42px tall, 18px side padding; small 34px.
- **Primary:** Console Blue fill, white text at 580, primary lift shadow; hover darkens.
- **Secondary:** Panel Graphite fill, Strong Hairline border, Ink text; hover to Raised Graphite with an Ink 3 border.
- **Link:** bare Signal Blue Ink text, underline on hover.
- **Disabled:** transparent, hairline border, Ink 3 text.

### Segmented control (signature)
The hardware switch: an inset Rail Graphite track (8px, 3px padding) holding 32px options; the selected option sits on a raised Panel thumb with an Accent Line edge that slides between choices on a spring (framer-motion layoutId). Options wrap rather than scroll. Arrow keys move like a radio group. In the light theme the thumb edge is full accent.

### Chips
- **Style:** 36px toggles with a 16px square check, Strong Hairline border, Ink 2 text.
- **State:** pressed fills with Accent Wash and Accent Line; the check fills with the series or accent colour.

### Cards / Containers
- **Corner Style:** 10px.
- **Background:** Panel Graphite.
- **Shadow Strategy:** none (see Elevation).
- **Border:** 1px Hairline.
- **Internal Padding:** 24px (16px at 720px and below); tight 16/18px.

### Inputs / Fields
- **Style:** 42px selects and search on Panel Graphite with a Field Edge border, 6px corners, a 12px chevron.
- **Focus:** a 2px Signal Blue outline at 2px offset (drawn inside, -3px, for tabs, stations and clickable rows).
- **Slider:** a 4px track lit in the accent up to a 20px Ink knob with a 3px accent ring.

### Navigation
The grouped rail: brand, then Home, then "Study sites" (Explorer, Change, Provenance), "Evidence" (Evaluation), "Outside the study" (Any area), each group under a 12px Ink 3 label; at the foot the API lamp, the theme switch pill and the credit line. Stations are 18px lucide icons plus a 14px name; hover lifts to Panel Graphite, the current station gets Panel Graphite with an Accent Line border and an accent icon. At 900px and below it becomes the top bar with a scrolling station row.

### Notes: Caveat, Callout, Takeaway
- **Caveat:** the one standing note per page about how to read the numbers (synthetic clouds, agreement with Dynamic World, validation split): Rail Graphite, hairline, grey info glyph, 14px Ink 2.
- **Callout tone="warn":** Sodium Amber wash and line, amber warning glyph, Ink text. Only for never-evaluated results and data from outside the study, plus empty or failed states.
- **Takeaway:** the one sentence a viewer should leave with, 17.5px at 600, in a panel with an Accent Line border, with score rows under it.

### Figures, stat rows and tables
- **FigTitle:** "Fig. N" in Plex Mono accent-ink, then the claim at 22px.
- **Stat row:** one hairline panel divided into cells by hairlines; 12px Ink 3 label, 22.5px mono readout, 12px sub.
- **Tables:** a ledger, 14px, 12.5px Ink 2 heads over a Strong Hairline, Hairline row rules, mono right-aligned numbers, Raised Graphite hover, Accent Wash on best and picked rows. Every chart has a table with the same numbers.
- **Charts:** hand-rolled SVG: bars at most 24px with a 4px rounded data end, 1px recessive grid, dots at least 8px with a 2px surface ring, text in text tokens (never the series colour; text on a coloured fill picks dark or light by contrast), a legend for two or more series, a Glass tooltip on every mark. Axis ticks carry as many decimals as their step needs, never fewer. A dot plot prints each row's value (Ink, mono 13.5px) and interval (Ink 2) in columns at the right, under their own heads; on a phone both sit at the right of the row's name. An off-scale mark says "off scale" and leaves the number to that column.
- **Jump row ("On this page"):** on a page longer than about four screens, one line of quiet blue text buttons under the caveat, one per figure; a jump moves focus to the figure's title.

### Image screens and maps
Tiles, swipes and map frames are Screen Black with a Screen Line border, 8px corners and the four registration ticks; images fade in over 0.3s and render pixelated at native resolution. Maps are MapLibre on Esri World Imagery; Home's globe is NASA GIBS VIIRS Black Marble with a blue atmosphere, dark whatever the page theme, and spins only until the first interaction (never under reduced motion).

### Badges and tags
SplitBadge and badges: 24px, 4px corners, Rail Graphite with a Strong Hairline, 12px Ink 2 with a round swatch. Status tags: 24px, a 1px currentColor border in ok, warn-ink or Ink 3, always with a label.

## Do's and Don'ts

### Do:
- **Do** lead every page with its answer, then exactly one caveat, then numbered figures, then detail collapsed in a Disclosure.
- **Do** keep the blue to action, selection and focus (#2f6ae0 dark, #2563eb light), and darken it on hover.
- **Do** set every read-as-value number in IBM Plex Mono with tabular figures, and keep all text at 12px or above.
- **Do** put imagery in Screen Black frames with the four corner ticks, in both themes.
- **Do** print a name beside every colour: series, classes, splits, priority levels, statuses.
- **Do** say "agreement with Dynamic World, not ground truth" wherever a land-cover score appears, and say clouds are synthetic where fills are scored.
- **Do** mark Provenance output as rule-based and never evaluated, with the warn Callout, wherever it appears.
- **Do** honour reduced motion: framer-motion runs under MotionConfig reducedMotion="user", CSS transitions collapse, the globe does not spin.

### Don't:
- **Don't** show the 7 test-split sites anywhere: not on the globe, in a picker, a chart or a table.
- **Don't** show a number the API did not return; no invented, rounded-up or placeholder figures.
- **Don't** use amber for anything except not-evaluated and outside-the-study notes, warn tags and live areas.
- **Don't** nest boxes inside boxes; separate with hairlines and spacing.
- **Don't** add drop shadows to in-flow panels; shadows and blur are for floating things.
- **Don't** colour text with a series colour; chart text uses the text tokens.
- **Don't** bring back the navy-and-amber ground station, Atkinson Hyperlegible, the light keynote sheet or system fonts.
