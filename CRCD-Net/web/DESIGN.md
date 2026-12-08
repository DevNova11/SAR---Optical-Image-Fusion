---
name: CRCD-Net web app
description: The research presented the way a keynote product page presents a device, for a narrated demo of SAR-optical cloud gap-filling.
colors:
  paper: "#f5f5f7"
  panel: "#ffffff"
  ink: "#1d1d1f"
  ink-2: "#424245"
  ink-3: "#6e6e73"
  rule: "#d2d2d7"
  rule-soft: "#e8e8ed"
  hover: "#f2f2f5"
  action: "#0071e3"
  action-hover: "#0062c4"
  action-soft: "#e8f1fc"
  link: "#0066cc"
  on-action: "#ffffff"
  focus: "rgba(0, 113, 227, 0.55)"
  selection: "#b3d7ff"
  segment-track: "rgba(118, 118, 128, 0.12)"
  segment-thumb: "#ffffff"
  chip-fill: "#e8e8ed"
  chip-fill-hover: "#dcdce1"
  takeaway-fill: "#e8f1fc"
  caveat-fill: "#e8e8ed"
  ok: "#248a3d"
  warn: "#b25000"
  warn-fill: "#fff4e5"
  bad: "#d70015"
  bad-fill: "#fff0f1"
  chart-surface: "#ffffff"
  chart-grid: "#ececf0"
  chart-axis: "#aeaeb2"
  checker-a: "#ececf0"
  checker-b: "#f7f7f9"
  glass: "rgba(251, 251, 253, 0.8)"
  glass-line: "rgba(0, 0, 0, 0.08)"
  stage-black: "#000000"
  stage-ink: "#f5f5f7"
  stage-ink-2: "#a1a1a6"
  stage-link: "#2997ff"
  stage-glass: "rgba(29, 29, 31, 0.72)"
  atmosphere-blue: "#3a6fd8"
  series-fusion: "#2a78d6"
  series-gaussian: "#eb6834"
  series-no-fill: "#1baf7a"
  series-mean-fill: "#eda100"
  series-reference: "#898781"
typography:
  stage-display:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "clamp(40px, 4.5vw, 68px)"
    fontWeight: 700
    lineHeight: 1.04
    letterSpacing: "-0.032em"
  display:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "56px"
    fontWeight: 700
    lineHeight: 1.05
    letterSpacing: "-0.028em"
  section-headline:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "clamp(30px, 3.6vw, 48px)"
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: "-0.028em"
  headline:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "40px"
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: "-0.026em"
  title:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "26px"
    fontWeight: 600
    lineHeight: 1.12
    letterSpacing: "-0.02em"
  title-small:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "19px"
    fontWeight: 600
    lineHeight: 1.12
    letterSpacing: "-0.014em"
  claim:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "21px"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.016em"
  lede:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "21px"
    fontWeight: 400
    lineHeight: 1.42
    letterSpacing: "-0.012em"
  body:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.47
    letterSpacing: "-0.011em"
  body-small:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
    letterSpacing: "-0.008em"
  label:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0em"
  figure-number:
    fontFamily: "Inter Variable, Inter, -apple-system, BlinkMacSystemFont, Segoe UI, system-ui, sans-serif"
    fontSize: "clamp(48px, 5vw, 72px)"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.035em"
    fontFeature: "tnum"
  mono:
    fontFamily: "ui-monospace, SFMono-Regular, SF Mono, Menlo, Cascadia Mono, Consolas, monospace"
    fontSize: "0.9em"
    letterSpacing: "0em"
rounded:
  sm: "8px"
  md: "12px"
  lg: "18px"
  xl: "28px"
  segment-track: "9px"
  segment-thumb: "7px"
  field: "10px"
  note: "14px"
  pill: "980px"
spacing:
  s-1: "4px"
  s-2: "8px"
  s-3: "12px"
  s-4: "16px"
  s-5: "24px"
  s-6: "32px"
  s-7: "56px"
  s-8: "80px"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "{colors.on-action}"
    typography: "{typography.body}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.action-hover}"
  button-outline:
    backgroundColor: "transparent"
    textColor: "{colors.link}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "44px"
  button-outline-hover:
    backgroundColor: "{colors.action-soft}"
  button-small:
    rounded: "{rounded.pill}"
    padding: "0 16px"
    height: "34px"
  button-link:
    textColor: "{colors.link}"
    padding: "0"
  segmented-track:
    backgroundColor: "{colors.segment-track}"
    rounded: "{rounded.segment-track}"
    padding: "2px"
  segmented-option:
    textColor: "{colors.ink}"
    rounded: "{rounded.segment-thumb}"
    padding: "0 14px"
    height: "32px"
  segmented-option-selected:
    backgroundColor: "{colors.segment-thumb}"
  chip:
    backgroundColor: "{colors.chip-fill}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0 14px 0 10px"
    height: "36px"
  chip-hover:
    backgroundColor: "{colors.chip-fill-hover}"
  chip-pressed:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  badge:
    backgroundColor: "{colors.chip-fill}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "0 10px"
    height: "26px"
  tile:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.lg}"
    padding: "{spacing.s-5}"
  bento-cell:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.xl}"
    padding: "{spacing.s-6}"
  takeaway:
    backgroundColor: "{colors.takeaway-fill}"
    textColor: "{colors.ink}"
    typography: "{typography.claim}"
    rounded: "{rounded.lg}"
    padding: "18px 20px"
  caveat:
    backgroundColor: "{colors.caveat-fill}"
    textColor: "{colors.ink-2}"
    typography: "{typography.body-small}"
    rounded: "{rounded.note}"
    padding: "14px 16px"
  select:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    typography: "{typography.body-small}"
    rounded: "{rounded.field}"
    padding: "0 36px 0 12px"
    height: "40px"
  stage-card:
    backgroundColor: "{colors.stage-glass}"
    textColor: "{colors.stage-ink}"
    rounded: "{rounded.lg}"
    padding: "16px 18px"
  topbar:
    backgroundColor: "{colors.glass}"
    textColor: "{colors.ink}"
    height: "52px"
---

# Design System: CRCD-Net web app

## Overview

**Creative North Star: "The Keynote Stage"**

The research is presented the way a keynote product page presents a device. The Earth is the product shot: Overview opens on a pure black stage where the VIIRS night-lights globe turns inside a thin blue atmosphere, the study sites glowing on it as soft lights rather than map pins. Everything after that stage is a calm sheet of rounded white tiles on a light grey ground, where one sentence and one figure lead each tile and the controls are the quiet, familiar ones of a phone: segmented switches, toggle pills, sliders with a white knob, inset grouped lists.

Density is low and deliberate. A view carries one claim at the size a room can read, one figure behind it, and the caveat beside it on its own grey tile, never hidden. Colour is almost entirely neutral; a single action blue carries every filled pill, every link and every slider fill, and the chart series carry the only other hues. Depth is tonal (white on grey, grey on white) with shadow reserved for the few things that physically sit on top: the segmented thumb, the slider knob, the swipe handle, and frosted glass over moving content.

The system refuses the neon space console (glow on everything, telemetry mono, dark dashboards) and the flat admin template (bordered boxes, grey headers, dense toolbars). The globe's glow is the one place light is allowed to bloom, and it belongs to the black stage only.

**Key Characteristics:**
- A black stage for the Earth on Overview, in both themes; light grey ground and white tiles everywhere else.
- One action blue for filled pills, links and slider fills; no second accent.
- Inter Variable with optical sizes as the only UI face, tight negative tracking on large titles, tabular figures for every number.
- Large soft radii: 18 px tiles, 28 px bento cells, full pills for buttons and chips.
- Frosted glass only where content passes underneath.
- Light is the default theme for the projector; dark is chosen, not flipped.

## Colors

A neutral grey-and-white palette with one action blue, a black stage for the Earth, and a separately validated set of chart series colours.

### Primary
- **Action Blue** (action): every filled pill button, the slider fill, the pressed check inside a toggle pill, and the selected-tile ring. Hover deepens to **Pressed Blue** (action-hover).
- **Link Blue** (link): text links, the outlined pill's text and border, and link-styled buttons with a trailing chevron. On the black stage links switch to **Stage Link Blue** (stage-link), the brighter blue that holds contrast on black.
- **Pale Action Wash** (action-soft): the hover fill behind an outlined pill.

### Neutral
- **Light Grey Ground** (paper): the page background in light theme; tiles sit on it.
- **Tile White** (panel): every tile, bento cell, select field and chart surface.
- **Ink** (ink): primary text, and the fill of a pressed toggle pill.
- **Secondary Ink** (ink-2): body copy under a claim, caveat text, figure captions, key labels.
- **Tertiary Grey** (ink-3): metadata, figure numbers ("Fig. 2"), table headers, the quiet second line of a section headline.
- **Hairline** (rule) and **Soft Hairline** (rule-soft): table header rules and the dividers between inset grouped rows; the empty slider track.
- **Row Hover** (hover): table row hover.
- **Segment Track** (segment-track) with **Segment Thumb** (segment-thumb): the translucent grey well of every segmented control and stepper, and the white raised thumb inside it.
- **Pill Grey** (chip-fill, chip-fill-hover): toggle pills and badges at rest.
- **Checker** (checker-a, checker-b): the 16 px checkerboard behind image tiles and maps while they load or where pixels are transparent.

### Tertiary (state)
- **Takeaway Wash** (takeaway-fill): the takeaway tile and the best row in a results table. It is the action blue's wash, so the conclusion reads as part of the one accent family.
- **Caveat Grey** (caveat-fill): the caveat tile and the bento note cell.
- **Pass Green** (ok), **Warning Amber** (warn, warn-fill) and **Error Red** (bad, bad-fill): verdicts, warning callouts and error notices only.

### Stage
- **Stage Black** (stage-black): the Overview stage and the space around the globe, black in light and dark themes alike.
- **Stage Ink** (stage-ink) and **Stage Secondary** (stage-ink-2): headline and subhead on the stage.
- **Stage Glass** (stage-glass): the frosted card that floats over the globe.
- **Atmosphere Blue** (atmosphere-blue): the globe's horizon glow.

### Chart series
- **Fusion Blue** (series-fusion), **Gaussian Orange** (series-gaussian), **No-fill Green** (series-no-fill), **Mean-fill Yellow** (series-mean-fill) and **Reference Grey** (series-reference, for true optical and Dynamic World). Further fusion runs take magenta, violet, red, then green from the same validated slot list. These were validated with the dataviz palette checker against both chart surfaces (light and dark) and match the Python dashboard's charts; dark theme uses its own validated slot values.

### Named Rules
**The One Blue Rule.** The action blue is the only accent in the chrome. It marks what can be pressed or followed and nothing else; status, emphasis and decoration never borrow it.

**The Method Keeps Its Colour Rule.** A method has one colour everywhere it appears: chart mark, toggle-pill check, legend swatch, score row. Series colours never decorate chrome, and chrome colours never stand in for a series.

**The Black Stage Rule.** Overview's stage is pure black in both themes. The theme toggle changes the sheet below it, never the stage.

**The Chosen Dark Rule.** Light is the default, because the app is shown on a projector. Dark is a theme the viewer selects and is remembered; it is designed as its own palette (black ground, #1c1c1e tiles, brighter link blue, its own series values), not an inversion of light.

## Typography

**Display Font:** Inter Variable with optical sizes (falling back to Inter, then the platform UI face)
**Body Font:** the same face
**Label/Mono Font:** the system monospace stack, for identifiers only

**Character:** One face at every size, letting optical sizing do what a display and text pairing would. Inter is used because the brief pins an Apple-inspired UI and the platform face that look comes from cannot be licensed for the web; Inter's optical sizes are the nearest open face. Large titles are bold with tight negative tracking; text sizes carry a slight negative tracking that tightens as size grows.

### Hierarchy
- **Stage display** (700, clamp 40 to 68 px, 1.04): the one sentence on Overview's black stage.
- **Display** (700, 56 px, 1.05; 36 px on phones): page titles.
- **Section headline** (700, clamp 30 to 48 px, 1.08, max 24ch): Overview section heads, with an optional second line in tertiary grey.
- **Headline** (700, 40 px, 1.08; 30 px on phones): the site name in Explorer's context row.
- **Title** (600, 26 px, 1.12; 22 px on phones): figure titles, led by "Fig. n" in tertiary grey so a presenter can point the room at it.
- **Title small** (600, 19 px): tile and card headings, empty-state titles.
- **Claim** (600, 21 px, 1.25): the takeaway sentence and score values; bento claims run at 24 px.
- **Lede** (400, 21 px, 1.42, max 62ch): the paragraph under a page title.
- **Body** (400, 17 px, 1.47, max 70 to 76ch): running text.
- **Body small** (400, 15 px): captions, caveats, detail lines, table cells, chart labels.
- **Label** (600, 13 px, no tracking): badges, table headers, legends on the stage.
- **Figure number** (700, clamp 48 to 72 px, line-height 1, tabular): the one large number in a bento cell, its unit at 0.42 em in tertiary grey.

### Named Rules
**The Tabular Figures Rule.** Every number (scores, dB, percentages, counts, dates, coordinates) is set in Inter with tabular figures so columns align and values do not jitter when they update. Numbers are never set in mono.

**The Identifier Mono Rule.** The system monospace appears only for run IDs, checkpoints, file names and shell commands, at 0.9 em inline. Labels that mix words and run IDs split them: the words stay in Inter, only the ID is mono.

## Layout

One content column capped at 1376 px, centred, with 32 px side padding (24 px under 1180 px, 16 px under 720 px). Spacing follows a 4 px rhythm (4, 8, 12, 16, 24, 32, 56, 80); sections are separated by 56 px, a page ends with 80 px of air, and grids gap at 16 px (bento and sites at 20 px).

Overview is a full-bleed black stage (centred headline, one subhead, one filled pill and one link, the globe about 1180 px wide and 540 px tall below), then the sheet: a three-column bento with cells spanning two columns for the main finding, a two-to-one sites layout, and a centred closer. Explorer is a workbench: the map figure on the left and a 400 px inspector column on the right (340 px under 1180 px), sized so the takeaway and caveat stay above the fold at 1440 x 900.

Responsive steps are 1180, 980, 900 and 720 px. At 980 px workbench, sites and change layouts collapse to one column and four-up grids go to two. At 900 px the top bar wraps into two rows, the page switch taking the full width below brand and actions. At 720 px every grid is one column, title sizes step down, segmented date pickers become a two-by-two block, and the stage card leaves the globe to sit beneath it.

## Elevation & Depth

Depth is tonal first: white tiles on a light grey ground, grey wells and notes on white, with no borders around tiles. Shadow appears only on objects that physically sit on top of something else: the raised segmented thumb, the slider knob, the swipe handle, map labels and controls over imagery, and tooltips. Frosted glass (translucent fill with saturate 180% and 20 px blur) is used where content scrolls or moves underneath: the sticky top bar, map labels and credits, map controls, tooltips, and the card over the globe.

### Shadow Vocabulary
- **Raised thumb** (`0 3px 8px rgba(0,0,0,0.12), 0 3px 1px rgba(0,0,0,0.04)`): the selected segment and the selected page tab.
- **Knob** (`0 0.5px 4px rgba(0,0,0,0.12), 0 6px 13px rgba(0,0,0,0.12)`): the slider knob.
- **Overlay** (`0 10px 30px rgba(0,0,0,0.12)`; 0.6 alpha in dark): tooltips.
- **Over imagery** (`0 2px 10px rgba(0,0,0,0.15)`): map labels and map control groups.
- **Swipe handle** (`0 4px 14px rgba(0,0,0,0.3)` on the knob, `0 0 6px rgba(0,0,0,0.45)` on the line): the before/after divider.
- **Selection ring** (`0 0 0 2px panel, 0 0 0 4px action`): a selected image tile.

### Named Rules
**The Glass Over Content Rule.** Frosted glass is allowed only where content passes underneath it. A static tile on a static ground is opaque white, never glass.

**The Flat Tile Rule.** Tiles carry no shadow and no border; they separate from the ground by tone alone.

## Shapes

Soft, generous continuous corners. Image tiles and tooltips round at 12 px, content tiles, maps and the takeaway at 18 px, bento cells and the globe's frame at 28 px (22 px on phones). Every button, toggle pill and badge is a full pill. Segmented controls and steppers are 9 px wells with 7 px thumbs; select fields are 10 px; caveats and callouts are 14 px. Focus is a 3 px translucent blue outline offset 2 px. Swatches are 12 px squares rounded at 3 px, or circles for site splits. Lines are 1 px hairlines used only inside lists and tables, never around a tile.

## Components

### Buttons
Rounded, light and decisive; one filled button per view leads.
- **Shape:** full pill (980 px radius), 44 px tall, 34 px in the small size.
- **Primary:** action blue fill, white text, 17 px medium, 0 22 px padding; hover deepens to pressed blue.
- **Outlined:** transparent with a 1 px link-blue border and link-blue text; hover fills with the pale action wash.
- **Link:** link-blue text with no fill, underlined on hover, usually followed by a right chevron.
- **Disabled:** hairline border and tertiary-grey text; a disabled primary turns soft grey.
- **Motion:** 0.2 s colour transitions on the shared ease-out curve.

### Chips (toggle pills)
- **Style:** 36 px pill in pill grey, ink text, a leading 18 px circular check ringed in tertiary grey.
- **State:** pressed turns the pill ink with paper-coloured text, and the check fills with the method's series colour (action blue if none) and shows a white tick. Disabled drops to half opacity.

### Segmented control
The iOS segmented control is the app's main switch: page navigation, method choice, dates. A translucent grey 9 px well with 2 px padding holds 32 px options (28 px small); the selected option sits on a white raised thumb that slides between options on a spring (stiffness 420, damping 36). Arrow keys move the choice like a radio group. The page switch in the top bar is the same control at 30 px.

### Cards / Containers
- **Corner Style:** 18 px for tiles, 28 px for bento cells.
- **Background:** tile white on the light grey ground; the bento note cell and caveat take caveat grey.
- **Shadow Strategy:** none (see The Flat Tile Rule).
- **Border:** none; empty states alone use a 1 px dashed hairline.
- **Internal Padding:** 24 px (16 px on phones); bento cells 32 px (24 px on phones).

### Inputs / Fields
- **Select:** 40 px tall, tile white, 1 px hairline, 10 px radius, 15 px medium text, a grey chevron drawn at the right.
- **Slider:** 4 px track, action blue fill up to the value and hairline beyond, a 28 px white knob with the knob shadow. The label row shows the name left and the current value right in tabular figures.
- **Stepper:** a 36 px segment-track well with minus and plus buttons around a tabular value.
- **Focus:** a 3 px translucent action-blue outline, offset 2 px.

### Navigation
A sticky 52 px frosted top bar: app icon and name (19 px semibold) with a one-line description in tertiary grey on the left, the segmented page switch centred, API status (a coloured dot and 13 px label) and a round theme button on the right. Under 1180 px the description and status label hide; under 900 px the switch drops to a full-width second row.

### Takeaway
The one sentence a viewer should leave with: a claim at 21 px semibold on the pale blue takeaway wash, 18 px radius, optionally followed by score rows (method swatch and name, the value at 21 px tabular, its unit at 13 px). It announces politely when it changes.

### Caveat
The standing caveat sits next to the takeaway it qualifies: a caveat-grey note at 14 px radius with an info glyph in tertiary grey, the lead phrase in semibold ink and the rest in secondary ink at 15 px. Warning callouts share the shape on the amber wash with an amber glyph.

### Overview stage and globe
A full-bleed black stage with the night-lights Earth on a globe projection and a blue horizon. Sites are 5 px dots in their split colour with a 1 px white ring over a 15 px soft glow, so they read as lights; the selected site gains a 12 px white ring. A frosted stage card (stage glass, 1 px white-12% hairline, 18 px radius, max 460 px) floats near the globe's foot with the hint, a legend divided by a hairline, and Explore and Change pills; on phones it moves beneath the globe.

### Before/after swipe
A 2 px white divider with a soft shadow and a 44 px white round knob carrying a left-right glyph. Dragging or the arrow keys on the focused knob move it. Frosted pill labels name each side at the top corners.

## Do's and Don'ts

### Do:
- **Do** keep one filled action-blue pill per view as the lead action; secondary actions are outlined pills or chevron links.
- **Do** put the caveat on its own caveat-grey tile beside the takeaway it qualifies, never in a footnote.
- **Do** set every number in Inter with tabular figures.
- **Do** reserve the system mono for run IDs, checkpoints, file names and commands.
- **Do** use the segmented control for any choice among two to five options, and toggle pills for multi-select.
- **Do** take series colours only from the validated slot list, by method kind, so a method keeps its colour across every view.
- **Do** keep the Overview stage black in both themes and design dark theme values deliberately when adding a token.
- **Do** honour reduced motion: transitions and animations collapse to near-zero duration.

### Don't:
- **Don't** add a second accent colour to the chrome or tint status with the action blue.
- **Don't** put frosted glass on a surface that nothing passes under.
- **Don't** add shadows or borders to tiles; separate them by tone.
- **Don't** set numbers, coordinates or labels in monospace.
- **Don't** let the globe's glow spread into the sheet: no glowing tiles, neon accents or dark-console styling on Explorer, Change or Results.
- **Don't** add uppercase eyebrow labels above titles; a figure title leads with its "Fig. n" number and the claim.
- **Don't** introduce a second typeface for display.
