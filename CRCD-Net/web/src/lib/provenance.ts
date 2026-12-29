// Pure helpers for the Provenance page (unit-tested in provenance.test.ts). The engine behind it is rule-based and
// was never evaluated, so nothing here turns its scores into claims: descriptions repeat what the rules found.
import type { Hotspot, LegendEntry, ProvenanceResult, SavedProvRun } from './api'
import { fmtDate } from './format'

export const MIN_DATES = 2
export const MAX_DATES = 8
export const PRIORITY_ORDER = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'] as const

/** Which dates the page asks for: the ones in the URL that the site has (sorted, unique), else the last 8. Fewer
 *  than two valid ones falls back to the default too. */
export function pickDates(raw: string | undefined, available: string[]): string[] {
  const fallback = available.slice(-MAX_DATES)
  if (!raw) return fallback
  const want = [...new Set(raw.split(',').map((d) => d.trim()))].filter((d) => available.includes(d)).sort()
  return want.length >= MIN_DATES ? want.slice(0, MAX_DATES) : fallback
}

/** The saved run the page opens on when no site is asked for: the newest on a validation site, else the newest on any
 *  site of the study. A live area is never the opener: it is outside the study. */
export function openerRun(runs: SavedProvRun[]): SavedProvRun | undefined {
  return runs.find((r) => r.split === 'val') ?? runs.find((r) => r.split !== 'live')
}

export function isSavedRun(runs: SavedProvRun[], aoi: string, dates: string[]): boolean {
  return runs.some((r) => r.aoi === aoi && r.dates.join() === dates.join())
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

/** A hotspot's box as a picture of the whole site, so that it can lie over the map and move with it. */
export function boxPicture([r0, c0, r1, c1]: Hotspot['bounding_box'], [H, W]: [number, number], pad = 3): string {
  const rect = `x="${c0 - pad}" y="${r0 - pad}" width="${c1 - c0 + 1 + 2 * pad}" height="${r1 - r0 + 1 + 2 * pad}" fill="none" vector-effect="non-scaling-stroke"`
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><rect ${rect} stroke="#171815" stroke-width="5"/><rect ${rect} stroke="#fff" stroke-width="2.5"/></svg>`
  return `data:image/svg+xml,${encodeURIComponent(svg)}`
}

/** Of the pixels that changed at any date, the share whose change held to the last one. */
export function heldShare(r: Pick<ProvenanceResult, 'map_shares' | 'moved_fraction'>): number | null {
  const held = r.map_shares.persistence.filter((x) => x.id === 'Persistent' || x.id === 'Confirmed').reduce((s, x) => s + x.fraction, 0)
  return r.moved_fraction > 0 ? held / r.moved_fraction : null
}

const level = (s: string) => s.toLowerCase()

/** A plain description of one hotspot, from its fields only. The engine's own text calls a transition "verified"
 *  and a confidence a percentage; neither was checked against a reference, so neither is repeated. */
export function describeHotspot(h: Hotspot): string {
  const sensors =
    h.sensor_attribution === 'Both-sensor supported'
      ? 'both the radar and the optical signal moved'
      : h.sensor_attribution === 'SAR-supported'
        ? 'the radar signal moved more than the optical one'
        : h.sensor_attribution === 'Optical-supported'
          ? 'the optical signal moved more than the radar one'
          : 'neither signal moved much'
  return (
    `${h.previous_class} to ${level(h.current_class)} over ${fmtHa(h.area_hectares)}, first seen on ${fmtDate(h.first_detected)}` +
    `${h.first_detected !== h.last_confirmed ? ` and still there on ${fmtDate(h.last_confirmed)}` : ''}. ` +
    `The rules call its persistence “${level(h.persistence_level)}”; ${sensors}.`
  )
}

export function fmtHa(ha: number): string {
  return ha >= 10 ? `${ha.toFixed(0)} ha` : ha >= 1 ? `${ha.toFixed(1)} ha` : `${ha.toFixed(2)} ha`
}

/** Hotspots at the given priority levels (all when the set is empty), in the engine's rank order. */
export function filterHotspots(hs: Hotspot[], levels: ReadonlySet<string>): Hotspot[] {
  return (levels.size ? hs.filter((h) => levels.has(h.priority_level)) : hs).slice().sort((a, b) => a.rank - b.rank)
}

export const CSV_COLUMNS: (keyof Hotspot)[] = [
  'rank',
  'hotspot_id',
  'priority_level',
  'priority_score',
  'previous_class',
  'current_class',
  'transition_category',
  'area_hectares',
  'first_detected',
  'last_confirmed',
  'observations',
  'persistence_level',
  'persistence_score',
  'sensor_attribution',
  'sar_evidence',
  'optical_evidence',
  'sensor_agreement',
  'change_magnitude',
  'confidence',
  'confidence_level',
  'centroid_rc',
  'bounding_box',
  'trajectory',
]

function csvCell(v: unknown): string {
  const s = Array.isArray(v) ? v.join(' ') : v === null || v === undefined ? '' : String(v)
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s
}

/** The register as CSV, with a first comment line saying what it is (rule-based, not evaluated). */
export function hotspotsCsv(hs: Hotspot[], meta: { aoi: string; dates: string[] }): string {
  const head = `# CRCD-Net provenance register, ${meta.aoi}, dates ${meta.dates.join(' ')}. Rule-based screening, not an evaluated result.`
  const rows = hs.map((h) => CSV_COLUMNS.map((c) => csvCell(h[c])).join(','))
  return [head, CSV_COLUMNS.join(','), ...rows].join('\n') + '\n'
}

/** Legend rows with their share of the site, in legend order, from the per-map shares the API counts over the
 *  pixels each map draws. */
export function legendShares(legend: LegendEntry[], shares: { id: string; fraction: number }[] | undefined) {
  const by = new Map((shares ?? []).map((s) => [s.id, s.fraction]))
  return legend.map((e) => ({ ...e, fraction: by.get(e.id) ?? null }))
}
