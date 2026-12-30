---
name: CRCD-Net web app
description: A photo-interpreter's table. Satellite images are prints on neutral grey card, everything around them is ink.
colors:
  card: "#e7e8e4"
  shade: "#dadcd5"
  mount: "#cdcfc8"
  sheet: "#fbfbf9"
  ink: "#171815"
  ink-2: "#454740"
  ink-3: "#55574f"
  act: "#171815"
  act-hover: "#41443b"
  on-act: "#fbfbf9"
  line: "#b1b3ab"
  field-line: "#6f7168"
  grid: "#d0d2cb"
  model: "#1d5cae"
  focus: "#1d5cae"
  warn-ink: "#714500"
  warn-ground: "#f0dfb0"
  warn-line: "#b98a2c"
  bad: "#a3221c"
  void: "#0e0f0d"
  series-fusion: "#1f62b8"
  series-gaussian: "#cf5a14"
  series-no-fill: "#12896a"
  series-mean: "#a87400"
  series-5: "#b43f78"
  series-6: "#0080a4"
  series-7: "#6250d6"
  series-8: "#c2373a"
  series-reference: "#6f7168"
  series-old-maps: "#2f302b"
  agrees: "#33bf59"
  disagrees: "#d93333"
  dark-card: "#1d1e1b"
  dark-shade: "#2a2b27"
  dark-mount: "#2b2c28"
  dark-sheet: "#363732"
  dark-ink: "#eeefe9"
  dark-ink-2: "#c3c5bc"
  dark-ink-3: "#a9aba1"
  dark-act-hover: "#cfd1c8"
  dark-line: "#4a4c45"
  dark-field-line: "#8b8d83"
  dark-grid: "#34352f"
  dark-model: "#8ab6f5"
  dark-warn-ink: "#edbd62"
  dark-warn-ground: "#3b301a"
  dark-warn-line: "#8a6a2a"
  dark-bad: "#f49a92"
  dark-series-fusion: "#4a8fe8"
  dark-series-gaussian: "#dd6a35"
  dark-series-no-fill: "#25a37a"
  dark-series-mean: "#c08c1e"
  dark-series-5: "#d8628f"
  dark-series-6: "#2aa3b8"
  dark-series-7: "#9085e9"
  dark-series-8: "#e06060"
  dark-series-reference: "#b4b6ac"
  dark-series-old-maps: "#f4f4ef"
typography:
  display:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "clamp(36px, 3.95vw, 62px)"
    fontWeight: 720
    lineHeight: 1.05
    letterSpacing: "-0.014em"
    fontVariation: "'FLAR' 100"
  headline:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "clamp(30px, 2.9vw, 42px)"
    fontWeight: 720
    lineHeight: 1.08
    letterSpacing: "-0.014em"
    fontVariation: "'FLAR' 100"
  title:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "27px"
    fontWeight: 700
    lineHeight: 1.16
    letterSpacing: "-0.014em"
    fontVariation: "'FLAR' 100"
  claim:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "22px"
    fontWeight: 600
    lineHeight: 1.32
  title-s:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "19px"
    fontWeight: 640
    lineHeight: 1.28
    letterSpacing: "-0.005em"
  lede:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.5
  body:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.5
  control:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: 1.2
  label:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1.3
  fine:
    fontFamily: "Commissioner Variable, Commissioner, Segoe UI, system-ui, sans-serif"
    fontSize: "13.5px"
    fontWeight: 400
    lineHeight: 1.45
rounded:
  tick: "1px"
  tag: "2px"
  control: "3px"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "18px"
  s5: "28px"
  s6: "44px"
  s7: "72px"
  s8: "108px"
components:
  button:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "0 18px"
    height: "42px"
  button-hover:
    backgroundColor: "{colors.shade}"
  button-primary:
    backgroundColor: "{colors.act}"
    textColor: "{colors.on-act}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "0 18px"
    height: "42px"
  button-primary-hover:
    backgroundColor: "{colors.act-hover}"
  button-primary-disabled:
    backgroundColor: "{colors.shade}"
    textColor: "{colors.ink-3}"
  field:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "42px"
  segment:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 15px"
    height: "40px"
  segment-selected:
    backgroundColor: "{colors.act}"
    textColor: "{colors.on-act}"
  chip:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 13px 0 10px"
    height: "38px"
  print:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink-2}"
    padding: "14px 32px 0"
  tag:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.tag}"
    padding: "4px 10px 5px"
  callout-warn:
    backgroundColor: "{colors.warn-ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
---

# Design System: CRCD-Net web app

## Overview

**Creative North Star: "The Photo-Interpreter's Table"**

Before a satellite image was a layer on a screen it was a print: white border, thin neatline, fiducial ticks, and a margin that said where it was, when it was taken and at what scale. Interpreters mounted such prints in pairs on neutral grey card and wrote their reading beside them. The app is that table. Every satellite image is a print, the page is the card, and the interface is black ink.

The card is neutral grey for a reason: colours are judged against what surrounds them. Strong colour therefore appears only in the evidence, which is the imagery, the class maps and one fixed colour for each method. Buttons, selection, titles and rules are ink. A dark variant of the same table is one click away; light is the default because the app is shown on a projector in a lit room.

Nothing here performs. A picture changes by cross-fading in place, a page fades in where the old one stood, and nothing slides in on scroll or floats. One thing moves by itself, once a visit: the divider of Home's print, because that shows what the print is for and that the line can be dragged.

**Key Characteristics:**
- Prints on neutral grey card: white border, neatline, ticks, place, date and a true scale in the margin
- Ink for words, actions and selection; colour only for evidence
- One humanist sans family; its flared cut for titles, its plain cut for everything else
- Hairlines and space group the content; there are no cards
- Corners of 1 to 3px, never a pill
- Working pages put the print on the left and one column of controls and answers on the right

## Colors

Neutral greys with a trace of green and one black; every other colour is data.

### Primary
- **Ink** (`act`, `ink`): the primary button, the selected segment, the ticked box, the bar under the current page, slider thumbs, headings and body text.

### Secondary
- **Model blue** (`model`, `series-fusion`): the trained model's fill, in words and in charts, and nothing else. Keyboard focus shares the hue, because no other colour is free to be noticed.
- **Method and series colours** (`series-*`): the fill from other dates is magenta, Gaussian fill is orange, no fill is green, mean fill is ochre-brown, and further runs take the next slots in order. The updated map is made of older maps, not of an image, so its dot is ink (`series-old-maps`). A colour belongs to a method on every page and never moves with a filter or a rank. References (the true image, earlier networks) are grey.

### Tertiary
- **Ochre** (`warn-*`): one meaning only, "outside the study" (areas pulled on request), where no score exists.
- **Amber ramp** (Provenance): how likely a change is, from brown (15%) to pale yellow (over 70%), on a grey image. More light means more likely, so the order holds on a washed-out projector and without colour vision. "Since when" runs from violet to pale yellow in the same way, the last date lightest.
- **Ink ramp** (the Explorer's doubt maps): the chance that a class is wrong, from paper (under 10%) to ink (over 50%). It has no hue, so it is not taken for a class, a method or a change.
- **Error red** (`bad`): a request that failed or a value that cannot be used.
- **Agreement green and red** (`agrees`, `disagrees`): the agreement maps in the Explorer, always with their key.
- Land-cover classes and change types take their colours from the API, so the app, the exported maps and the paper match. Kinds of change lie on the site's own image, greyed, so none of them is a grey. On Provenance a swap between farmland and forest is a kind of its own, a pale straw: lighter than every other kind, so it stands apart without colour vision too.

### Neutral
- **Card** (`card`): the page. **Shade** (`shade`): hover and quiet fills. **Mount** (`mount`): behind the large print on Home, and a picture that has not arrived.
- **Sheet** (`sheet`): print borders, form fields, tags on a picture. White means paper you can write on or a print, nothing else.
- **Line** (`line`) separates; **field line** (`field-line`) outlines something you can operate.
- **Ink 2** (`ink-2`) is supporting text, **ink 3** (`ink-3`) the quietest words; both stay above 5:1 on the card.

### Named Rules
**The Evidence Owns the Colour Rule.** If a coloured element is not an image, a class, a method or one of the two ochre warnings, it should be ink.

**The Paper Rule.** The off-white sheet is for prints, fields and tags. A white panel that merely holds content does not belong.

## Typography

**Display Font:** Commissioner Variable, flared cut (with Segoe UI, system-ui)
**Body Font:** Commissioner Variable, plain cut (with Segoe UI, system-ui)

**Character:** One humanist sans with an axis from plain to flared. The flare gives titles the cut of lettering on a map sheet without bringing in a second family.

### Hierarchy
- **Display** (720, clamp(36px, 3.95vw, 62px), 1.05): Home's headline only.
- **Headline** (720, clamp(30px, 2.9vw, 42px), 1.08): the page title, which is the site's name on working pages.
- **Title** (700, 27px, 1.16): a section.
- **Claim** (600, 22px, 1.32; 20px on a phone and above a print): the one sentence that states a result, next to the figure that shows it. The titles of the working panels share its size.
- **Title S** (640, 19px, 1.28): a panel or a finding.
- **Lede** (400, 18px, 1.5) and **Body** (400, 17px, 1.5): running text, 62 to 72 characters a line.
- **Control** (600, 16px, 1.2): buttons, segments, fields.
- **Label** (600, 15px, 1.3): field labels, notes, table heads.
- **Fine** (400, 13.5px): the floor for anything that must be read. Only the basemap credit in a print's margin is smaller.

### Named Rules
**The Say It First Rule.** A figure is introduced by a sentence with its result in it, never by its topic alone.

**The Column Figures Rule.** Tabular figures belong in columns and scales; numbers inside sentences use the font's own.

## Layout

A single measured column (at most 1560px, side margins clamp(18px, 3.9vw, 56px)) under a 62px bar. Sections are set apart by a hairline and 72px of space, not by boxes.

- **Working pages** (Explorer, Change, Provenance, Any area): a bench of two columns, the print on the left and a 412px column on the right with the site, the settings, the action and the answer (356px up to 1180px). Beside the large print a 108px column holds the small prints that switch it.
- **Evaluation** reads top to bottom as a report: claim, chart, note, folded tables.
- **Home** opens with a headline on card and one large print on a mount that runs to the window's edge: the cloudy day under a divider, and beside it one of four pictures that the small prints choose.
- **Below 980px** the bench becomes one column, the print first, the small prints in a row under it. **Below 760px** that row scrolls sideways, controls take the full width and the run button stays in reach at the foot of the screen.
- Long tables scroll in their own window under a sticky heading row and give up their less important columns before they scroll sideways. The Tab key reaches such a window, which then drops its fades and shows the focus ring. The page itself never scrolls sideways, down to 320px.
- **On paper** a page keeps what was found and drops the controls that found it: white ground, light colours in both themes, the scene alone in its frame at 104mm with its key beside it and the scale of the whole scene, a choice as the words that were chosen, tables whole, charts scaled down as one. What is folded away stays away (`src/styles/paper.css`).

## Elevation & Depth

Flat. Only two things lie on top of the card: a print, with a small contact shadow, and something that floats over a picture (the tooltip, map buttons, the tag that names a side).

### Shadow Vocabulary
- **Print** (`box-shadow: 0 1px 2px rgba(23, 24, 21, 0.2), 0 12px 28px -16px rgba(23, 24, 21, 0.5)`): under a print.
- **Float** (`box-shadow: 0 2px 4px rgba(23, 24, 21, 0.16), 0 14px 32px -12px rgba(23, 24, 21, 0.4)`): under the tooltip.
- **On a picture** (`box-shadow: 0 1px 4px rgba(0, 0, 0, 0.4)`): map buttons, keys and tags, so they hold over any image.

### Named Rules
**The Only Prints Lift Rule.** Panels, tables and sections have no shadow and no fill. If it is not a print or over a picture, it is flat.

## Shapes

Square-cut paper: 3px on controls, 2px on tags and ticks, none on prints. The recurring marks are the fiducial tick at the middle of each side of a print, the bracket-shaped scale bar, and the site dot, which is filled for scored sites, hollow for training sites and ochre for areas outside the study.

## Components

### Buttons
Plain and heavy, like a rubber stamp.
- **Shape:** nearly square (3px), 42px tall; 54px for the one main action of a page, 36px beside a table.
- **Primary:** ink with sheet-white text. One per view.
- **Secondary:** a field-line outline on the card.
- **Hover / Focus / Active:** the fill darkens or lightens one step in 120ms; focus is a 3px blue outline, 2px away; a pressed primary button sinks by 1px.
- **Busy:** keeps its colour and shows a spinner beside the word for what is happening.
- **Text action:** ink, semibold, underlined; the underline thickens on hover.

### Choices
- **One of a few:** joined segments with hairlines between them; the chosen one is ink. Arrow keys move the choice.
- **Any of a few:** outlined chips with a tick box. The box carries the state, not the colour.
- **How much:** a 4px track filled with ink and a tall 14 × 26px thumb, with its value printed at the label.

### Inputs / Fields
- **Style:** sheet-white, field-line outline, 3px corners, 42px tall, label above.
- **Focus:** the same blue outline as everything else. **Error:** a red edge and one sentence under the field.

### Prints
The signature. A white border of 14 to 32px, a neatline, four ticks, and a margin strip with the place in bold, the date and sensor, and on the right a scale bar drawn to scale. On maps the scale follows the zoom. The basemap's credit runs up the right margin, as a picture credit does. What the colours mean stands in the lower left corner of the picture, in short names; below 760px, where it would hide half of the scene, it stands under the picture. A pair of pictures shares one print with a divider; each side is named by a paper tag. In the Explorer the print answers at once: moving the cover or the shape of a drawn cloud redraws it on the picture before anything is computed.

### Small prints
A radio group of thumbnails with a 3px white border. The one on show has an ink border and a bold name. Side by side, the same prints make a sheet with one column for each way of handling the gap; the images that went into a fill are small prints too, each with its date.

### Reading a print
An interpreter's three tools lie on every map of a site.
- **The other picture:** the paper tag on the left carries a chevron and opens a list, so any picture can stand against any other. Until someone chooses, like stands against like.
- **Blink:** a paper button beside the zoom, ink while it is on. It shows the two pictures whole and in turn, 0.7s each (1.6s with reduced motion), and the tag of the one that is covered goes with it. What differs jumps, as in a blink comparator.
- **The slip:** a piece of paper at the pointer, or where one tapped, with what the maps hold there: the source in ink 2, the class in ink beside its swatch, the coordinates in fine type. It waits 0.2s, so that crossing a map does not flash it, keeps inside the frame, and never lies on the place it is about. On a touch screen a ring marks that place.

### Tables
No box: a rule under the heading row, hairlines between rows, numbers right-aligned in tabular figures, the best value of a column in bold.

### Folds
Detail that supports a claim sits behind a named row with a chevron and a few quiet words on what is inside. It opens in 200ms and stays loaded.

### Navigation
Six words in one bar, the current one with a 3px ink bar under it. On a phone the row scrolls sideways and fades at the edge that has more.

### Charts
Dots with intervals on hairline grids, values printed in a column at the right, a zero line that says what zero is. Two values of the same case are two dots joined by a line. Colours are the method colours; text is always ink.

## Do's and Don'ts

### Do:
- **Do** show every satellite image as a print with its real place, date and scale.
- **Do** put "agreement with Dynamic World, not ground truth" where a land-cover score appears.
- **Do** give a null or negative result the same size and tone as a positive one.
- **Do** keep a method's colour the same on every page and in both themes.
- **Do** keep text at 4.5:1 or better on its own ground, in both themes; the audience reads it off a projector.
- **Do** use the ochre callout for "outside the study" only.
- **Do** put how often a result was right next to the result itself, at the same size.
- **Do** cross-fade a picture in place (about 220ms) and honour reduced motion.

### Don't:
- **Don't** wrap content in cards, panels or tinted boxes; use space and a hairline.
- **Don't** use blue for a button, a link or decoration. Blue is the model's fill.
- **Don't** round anything beyond 3px, and don't add gradients, glass or glow.
- **Don't** introduce a figure without the sentence that says what it shows.
- **Don't** animate on scroll, autoplay, or move anything that was not asked to move. The opening of Home's divider is the only exception.
- **Don't** set text that must be read below 13.5px.
- **Don't** show or name a test site.
