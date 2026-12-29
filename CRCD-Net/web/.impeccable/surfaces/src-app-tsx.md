---
version: 1
slug: "src-app-tsx"
primary_target: "src/App.tsx"
related_targets: ["src/pages/Overview.tsx","src/pages/Explorer.tsx","src/pages/Change.tsx","src/pages/Provenance.tsx","src/pages/Results.tsx","src/pages/LiveArea.tsx","src/components/TopBar.tsx","src/components/SiteHeader.tsx","src/components/ui.tsx"]
---

# Surface brief: CRCD-Net web app (all views)

## Scope and mode
- **Scope:** the React app in `web/`: Home, Explorer, Change, Provenance, Evaluation, Any area, and the shared shell. Model, training, evaluation, data and API code stay untouched.
- **Request (2026-12-29):** redesign it so it reads as made by a designer who knows the subject, keep only useful information, and make it smooth. The user asked for decisions to be taken without questions, so no decision page was served; the direction below was taken on the roll and stated in the report.
- **Modes:** Home explains and hands over (Persuade-lite). Explorer, Change, Provenance, Any area: Operate. Evaluation: Read.

## Audience, job and constraints
- **Audience:** the project's examiners in a live, narrated walkthrough, usually on a projector in a lit room; later, anyone who opens the repository's app alone.
- **First job:** see a cloud gap in a real satellite image, then fill one on a real site (Explorer). Second job: check how good the fill is (Evaluation).
- **Content constraints:** the 7 test sites are never shown; land-cover scores are "agreement with Dynamic World, not ground truth"; no invented numbers; the provenance engine is rule-based and was never evaluated, and says so where its output appears; live areas are outside the study; null and negative results are as plain as positive ones. Every existing function, route, API call and deep link stays.

## Direction contract
- **THESIS:** The app is a photo-interpreter's table: satellite images are prints mounted on neutral grey card, and everything around them stays out of their way. It refuses the dark console with one neon accent, the statistics strip, and the wall of rounded cards.
- **OWN-WORLD:** Neutral grey card (#e7e8e4), a darker mount behind images (#cdcfc8), white print borders and form fields (#fbfbf9), black ink (#171815) for words and actions. Colour belongs to the evidence: imagery, class maps, and one fixed colour per method (blue = the model's fill). Ochre only for "outside the study" and "not evaluated". Commissioner throughout, its flared cut for titles; tabular figures only in columns. Square-ish corners (2 to 3px), hairlines, no glass, no gradients. A dark variant (#1d1e1b) is one click away.
- **STORY:** The visitor sees a real cloudy image of Madikeri, steps through radar, fill and clear day, understands what is filled from what, and opens a real site to do it. Then: how far the gain holds, including where it stops.
- **FIRST VIEWPORT:** Home at 1440x900: a 62px top bar; left, on card, a 56px flared headline that says what the project does, two short paragraphs, the black button "Fill a cloud on a real site" and an underlined link to the scores; right, a 760px mount running to the window edge with one large print (white border, fiducial ticks, place, date and scale in its margin) and four small prints in a column down its right side that switch it; on a phone they are a row under it.
- **FORM:** grounded candidate 6 of 7, the photo-interpretation key (prints mounted in pairs beside their reading). seed:fdeaee1c4fbae581. Signature: every satellite image in the app is a print whose margin carries its real place, date and scale; on maps the scale follows the zoom. Motion: prints cross-fade in place, pages fade in under 200 ms, nothing slides in on scroll.
- **FINISH:** unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Finish record
- 2026-12-29 15:02: reviewed in the same session, not by a second reader. Four findings, all fixed. Recaptured at 1440 and 390 px, light: matches the contract above. Contrast at least 4.8:1 for all text in both themes.

## The grounded list (for the record)
1. Printed satellite-image map sheet (Survey of India open series). 2. Journal figure plates. 3. School atlas with tinted relief. 4. The daily weather chart. 5. Engineering drawing sheet with a title block. 6. Photo-interpretation key: prints on grey card beside their reading. 7. The monsoon almanac.

## Replaced directions
- "Quiet graphite console" (near-black, one blue, IBM Plex): replaced 2026-12-29 at the user's request.
- "Night ground station", "Keynote stage" and "Research poster": replaced earlier.
