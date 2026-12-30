// Pure helpers for the Provenance page (unit-tested in provenance.test.ts).
import type { Hotspot, LegendEntry, ProvBarId, ProvMeasured, ProvenanceResult, Split } from './api'
import { fmtDate, fmtNum, fmtPct, isNum } from './format'

export const MIN_DATES = 2
export const MAX_DATES = 8

/** How likely a change must be before it is shown. */
export const BARS: { id: ProvBarId; label: string; from: number }[] = [
  { id: 'more', label: 'Find more', from: 0.15 },
  { id: 'balanced', label: 'Balanced', from: 0.3 },
  { id: 'surer', label: 'Be surer', from: 0.5 },
]
/** The measured record that fits what was read: with two dates there is less evidence, so less is shown and more of it is
 *  right; and swaps between farmland and forest count or are left out. */
export function recordFor(m: ProvMeasured, dates: number, swaps = true): ProvMeasured | null {
  const read = swaps ? m : m.apart && { ...m, ...m.apart }
  return read && dates === 2 && read.two_dates ? { ...read, ...read.two_dates } : read
}

/** The measured numbers hold for the networks they were measured with. */
export const sameNetworks = (r: Pick<ProvenanceResult, 'classifier' | 'second'>, m: ProvMeasured) =>
  r.classifier.startsWith(m.classifier) && (r.second ?? null) === (m.second ?? null)

/** The share of the site that counts as a swap between farmland and forest at one setting, shown or left out. */
const swapShare = (r: ProvenanceResult, bar: ProvBarId) =>
  r.settings.swaps ? (r.bars[bar].map_shares.kind.find((k) => k.id === 'swap')?.fraction ?? 0) : (r.bars[bar].aside_fraction ?? 0)

/** They count on the study's sites and are left out at first anywhere else, where most of them are none; the address keeps
 *  a visitor's other choice. The server has the same rule (backend/web/provenance.py). */
export const countsSwaps = (split: Split, chosen?: string) => (chosen ? chosen !== '0' : split !== 'live')

/** The choice is worth offering where any setting has some, and has to stay once it was made. */
export const offersSwaps = (r: ProvenanceResult | null, chosen?: string) => !!r && (!!chosen || BARS.some((b) => swapShare(r, b.id) >= 0.0005))

/** What the texts call the ground on show. */
export const placeOf = (r: ProvenanceResult) => (r.settings.split === 'live' ? 'this area' : 'this site')

/** How much ground that is here, and, in a region the network does not know, how often such a swap is right. */
export function aboutSwaps(r: ProvenanceResult, bar: ProvBarId, m: ProvMeasured | null | undefined): string {
  const share = swapShare(r, bar)
  if (!share) return 'There are none here at this setting.'
  const trace = share < 0.0005 // would read as 0.0%
  const right = m?.kinds?.rows.find((k) => k.id === 'swap')?.bars[bar].right.share
  const ground = `${trace ? 'less than 0.1%' : fmtPct(share, 1)} of ${placeOf(r)}`
  const worth = r.settings.split === 'live' && isNum(right) ? ` In regions new to the network ${fmtPct(right, 0)} of such ground had changed on Dynamic World’s maps.` : ''
  return (r.settings.swaps ? `They are ${ground}.` : `${trace ? ground.replace('less', 'Less') : ground}, left out.`) + worth
}

export const pickBar = (raw: string | undefined): ProvBarId => BARS.find((b) => b.id === raw)?.id ?? 'balanced'

/** Which dates the page asks for: the ones in the URL that the site has (sorted, unique), else the last 8. Fewer
 *  than two valid ones falls back to the default too. */
export function pickDates(raw: string | undefined, available: string[]): string[] {
  const fallback = available.slice(-MAX_DATES)
  if (!raw) return fallback
  const want = [...new Set(raw.split(',').map((d) => d.trim()))].filter((d) => available.includes(d)).sort()
  return want.length >= MIN_DATES ? want.slice(0, MAX_DATES) : fallback
}

/** Toggle one date in a selection, keeping it sorted and between 2 and 8 dates (a toggle that would break that is
 *  refused: the same selection comes back). */
export function toggleDate(sel: string[], d: string): string[] {
  const next = sel.includes(d) ? sel.filter((x) => x !== d) : [...sel, d].sort()
  return next.length < MIN_DATES || next.length > MAX_DATES ? sel : next
}

export interface Crop {
  /** The square window shown: first row, first column, side, in pixels of the site grid. */
  window: [number, number, number]
  /** CSS background-size and background-position that show that window in a square element. */
  bgSize: string
  bgPosition: string
  /** The hotspot's box inside the window, in percent of the element. */
  box: { left: string; top: string; width: string; height: string }
}

/** A square crop around a hotspot's bounding box (inclusive min/max rows and columns), padded and at least
 *  ``minSide`` pixels, kept inside an image of ``shape`` [height, width]. */
export function cropAround(bbox: [number, number, number, number], shape: [number, number], pad = 12, minSide = 48): Crop {
  const [H, W] = shape
  const [r0, c0, r1, c1] = bbox
  const side = Math.min(H, W, Math.max(minSide, r1 - r0 + 1 + 2 * pad, c1 - c0 + 1 + 2 * pad))
  const clamp = (v: number, hi: number) => Math.max(0, Math.min(hi, v))
  const top = clamp(Math.round((r0 + r1 + 1) / 2 - side / 2), H - side)
  const left = clamp(Math.round((c0 + c1 + 1) / 2 - side / 2), W - side)
  const pct = (x: number) => `${+(x * 100).toFixed(4)}%`
  // background-position % = offset / (image - element): with the image scaled so `side` px fill the element
  const posX = W > side ? left / (W - side) : 0
  const posY = H > side ? top / (H - side) : 0
  return {
    window: [top, left, side],
    bgSize: `${pct(W / side)} ${pct(H / side)}`,
    bgPosition: `${pct(posX)} ${pct(posY)}`,
    box: {
      left: pct((c0 - left) / side),
      top: pct((r0 - top) / side),
      width: pct((c1 - c0 + 1) / side),
      height: pct((r1 - r0 + 1) / side),
    },
  }
}

/** The hotspot at a pixel of the site grid: the smallest box that holds it (boxes of neighbours overlap). */
export function hotspotAt(hs: Hotspot[], row: number, col: number): Hotspot | undefined {
  const inside = hs.filter(({ bounding_box: [r0, c0, r1, c1] }) => row >= r0 && row <= r1 && col >= c0 && col <= c1)
  return inside.sort((a, b) => boxArea(a) - boxArea(b))[0]
}
const boxArea = ({ bounding_box: [r0, c0, r1, c1] }: Hotspot) => (r1 - r0 + 1) * (c1 - c0 + 1)

/** The picked hotspot in the list on show: itself, or after another choice of dates or likelihood the one that now lies
 *  where it was. */
export function stillThere(hs: Hotspot[], picked: Hotspot | null): Hotspot | undefined {
  if (!picked) return undefined
  return hs.includes(picked) ? picked : hotspotAt(hs, picked.centre[0], picked.centre[1])
}

/** A hotspot's box as a picture of the whole site, so that it can lie over the map and move with it. */
export function boxPicture([r0, c0, r1, c1]: Hotspot['bounding_box'], [H, W]: [number, number], pad = 3): string {
  const rect = `x="${c0 - pad}" y="${r0 - pad}" width="${c1 - c0 + 1 + 2 * pad}" height="${r1 - r0 + 1 + 2 * pad}" fill="none" vector-effect="non-scaling-stroke"`
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><rect ${rect} stroke="#171815" stroke-width="5"/><rect ${rect} stroke="#fff" stroke-width="2.5"/></svg>`
  return `data:image/svg+xml,${encodeURIComponent(svg)}`
}

export const nameOf = (h: Pick<Hotspot, 'previous_class' | 'current_class'>) => `${h.previous_class} to ${h.current_class.toLowerCase()}`

/** What is known about one hotspot, in plain sentences, from its fields only. */
export function describeHotspot(h: Hotspot): string[] {
  const times = (x: number) => fmtNum(x, x < 10 ? 1 : 0)
  const out = [`${fmtHa(h.area_hectares)}. The change came between ${fmtDate(h.last_before)} and ${fmtDate(h.first_seen)}.`]
  if (h.same_kind < 0.75) out.push(`Its pixels do not all agree: ${fmtPct(h.same_kind, 0)} of those that switched went from ${h.previous_class.toLowerCase()} to ${h.current_class.toLowerCase()}.`)
  out.push(`From the first date to the last, the optical image changed ${times(h.optical)} times as much here as is usual on this site, and the radar image ${times(h.radar)} times.`)
  return out
}

/** Dynamic World's word on a hotspot. The limits are the evaluation's: it must be sure of 30% of the pixels, and half of
 *  those must have changed. */
export function secondOpinion(h: Hotspot): { word: 'changed too' | 'no change' | 'not sure'; text: string } | null {
  if (!h.dw) return null
  const { sure, changed } = h.dw
  if (sure < 0.3 || changed === null) return { word: 'not sure', text: `Dynamic World is not sure of this place: it labels ${fmtPct(sure, 0)} of these pixels on both dates.` }
  const share = `${fmtPct(changed, 0)} of the pixels it is sure of`
  return changed >= 0.5
    ? { word: 'changed too', text: `Dynamic World’s maps changed here too, on ${share}.` }
    : { word: 'no change', text: `Dynamic World’s maps do not agree: they changed on ${share}.` }
}

/** Esri's archive of sharp satellite and aerial images since 2014 (World Imagery Wayback), opened at a hotspot: a look at the
 *  ground that owes nothing to Dynamic World. Close enough to see houses, far enough to hold the whole box. */
export function sharperImages(h: Pick<Hotspot, 'lonlat' | 'bounding_box'>): string | null {
  if (!h.lonlat) return null
  const [r0, c0, r1, c1] = h.bounding_box
  const side = 10 * Math.max(r1 - r0 + 1, c1 - c0 + 1) // metres
  const zoom = side <= 400 ? 17 : side <= 800 ? 16 : 15
  return `https://livingatlas.arcgis.com/wayback/#mapCenter=${h.lonlat[0].toFixed(5)}%2C${h.lonlat[1].toFixed(5)}%2C${zoom}&mode=explore`
}

export function fmtHa(ha: number): string {
  return `${ha.toFixed(ha >= 10 ? 0 : ha >= 1 ? 1 : 2)}\u00a0ha` // never apart at the end of a line
}

/** Hotspots of the given kinds of change (all when the set is empty), in rank order. */
export function filterHotspots(hs: Hotspot[], kinds: ReadonlySet<string>): Hotspot[] {
  return kinds.size ? hs.filter((h) => kinds.has(h.kind)) : hs
}

const COLUMNS: [string, (h: Hotspot) => string | number | null][] = [
  ['rank', (h) => h.rank],
  ['from', (h) => h.previous_class],
  ['to', (h) => h.current_class],
  ['likelihood', (h) => h.likelihood],
  ['area_ha', (h) => h.area_hectares],
  ['changed_after', (h) => h.last_before],
  ['changed_by', (h) => h.first_seen],
  ['longitude', (h) => h.lonlat?.[0] ?? null],
  ['latitude', (h) => h.lonlat?.[1] ?? null],
  ['optical_change', (h) => h.optical],
  ['radar_change', (h) => h.radar],
  ['dynamic_world', (h) => secondOpinion(h)?.word ?? null],
  ['pixels', (h) => h.area_pixels],
  ['box', (h) => h.bounding_box.join(' ')],
  ['class_on_each_date', (h) => h.trajectory.map((t) => t.class).join(' > ')],
  ['sharper_images', sharperImages],
]

function csvCell(v: string | number | null): string {
  const s = v === null ? '' : String(v)
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s
}

/** The hotspots as CSV, with a first comment line saying what they are. */
export function hotspotsCsv(hs: Hotspot[], meta: { aoi: string; dates: string[]; from: number }): string {
  const head = `# CRCD-Net, ${meta.aoi}, dates ${meta.dates.join(' ')}: places with a likelihood of change of ${fmtPct(meta.from, 0)} or more. Agreement with Dynamic World, not ground truth.`
  return [head, COLUMNS.map(([name]) => name).join(','), ...hs.map((h) => COLUMNS.map(([, of]) => csvCell(of(h))).join(','))].join('\n') + '\n'
}

/** Legend rows with their share of the site, in legend order, from the per-map shares the API counts over the
 *  pixels each map draws. */
export function legendShares(legend: LegendEntry[], shares: { id: string; fraction: number }[] | undefined) {
  const by = new Map((shares ?? []).map((s) => [s.id, s.fraction]))
  return legend.map((e) => ({ ...e, fraction: by.get(e.id) ?? null }))
}
