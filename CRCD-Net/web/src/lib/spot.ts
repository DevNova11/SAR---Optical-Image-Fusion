// What the pictures of a map say at one place. They are drawn in a few fixed colours, so a pixel's colour is its value.
import type { ChangeResult, ProvBarId, ProvenanceResult } from './api'
import { fmtDate } from './format'
import { parseMethodLayer, type LayerChoice } from './layers'
import { BARS } from './provenance'
import { shortMethod } from './takeaway'

export interface KeyEntry {
  label: string
  color: string
}
/** A picture to read and what its colours stand for. */
export interface Plate {
  url: string
  key: KeyEntry[]
}
export interface SpotRow {
  name: string
  value: string
  color?: string
}
/** What to read at a place, and how to say it: `rows` gets one entry per plate, null where that picture is clear. */
export interface Spot {
  plates: Plate[]
  rows: (at: (KeyEntry | null)[]) => SpotRow[]
}

const rgb = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16))
const NEAR = 6 // a half-clear pixel comes back from a canvas a step or two off

/** The entry whose colour lies at (x, y), given as shares of the picture's width and height from its top left corner. */
export function entryAt(d: Pick<ImageData, 'data' | 'width' | 'height'>, x: number, y: number, key: KeyEntry[]): KeyEntry | null {
  const col = Math.min(d.width - 1, Math.floor(x * d.width))
  const row = Math.min(d.height - 1, Math.floor(y * d.height))
  const i = 4 * (row * d.width + col)
  if (!(d.data[i + 3] >= 128)) return null
  return key.find((e) => rgb(e.color).every((c, k) => Math.abs(c - d.data[i + k]) <= NEAR)) ?? null
}

const classKey = (classes: { name: string; color: string }[]): KeyEntry[] => classes.map((c) => ({ label: c.name, color: c.color }))
const row = (name: string, e: KeyEntry | null, blank: string): SpotRow => ({ name, value: e?.label ?? blank, color: e?.color })

/** Explorer: Dynamic World's class, the class on the land-cover map of the method on show, and how doubtful that is. */
export function explorerSpot(choices: LayerChoice[], shown: string, classes: { name: string; color: string }[], doubt: KeyEntry[] = []): Spot | undefined {
  const url = (id: string) => choices.find((c) => c.id === id)?.url
  const m = parseMethodLayer(shown)
  const parts = [
    { name: 'Dynamic World', url: url('dw_labels') ?? url('real:labels'), key: classKey(classes) },
    { name: m ? shortMethod(m.method) : '', url: m && url(`cmp:lc:${m.method}`), key: classKey(classes) },
    { name: 'Chance it is wrong', url: m && url(`cmp:doubt:${m.method}`), key: doubt },
  ].filter((p): p is typeof p & { url: string } => !!p.url)
  if (!parts.length || !classes.length) return undefined
  return {
    plates: parts,
    // doubt is only known under the cloud; elsewhere the line is left out
    rows: (at) => parts.flatMap((p, i) => (at[i] || p.name === 'Dynamic World' ? [row(p.name, at[i], 'not labelled')] : [])),
  }
}

/** Change: the class on either date. */
export function changeSpot(r: ChangeResult, classes: { name: string; color: string }[]): Spot {
  const key = classKey(classes)
  const { d1, d2, source } = r.settings
  const blank = source === 'dw' ? 'not labelled' : 'no data'
  return {
    plates: [
      { url: r.images.t1, key },
      { url: r.images.t2, key },
    ],
    rows: ([a, b]) => (a || b ? [row(fmtDate(d1), a, blank), row(fmtDate(d2), b, blank)] : []),
  }
}

/** Dates in a row with the same class, as one line: "2018 to 2020: Agriculture". */
export function runsOf(dates: string[], at: (KeyEntry | null)[]): SpotRow[] {
  const years = dates.map((d) => d.slice(0, 4))
  const name = new Set(years).size === dates.length ? (i: number) => years[i] : (i: number) => fmtDate(dates[i])
  const out: SpotRow[] = []
  for (let i = 0, from = 0; i < dates.length; i++) {
    if (i + 1 < dates.length && at[i + 1]?.label === at[i]?.label) continue
    out.push(row(from === i ? name(i) : `${name(from)} to ${name(i)}`, at[i], 'no data'))
    from = i + 1
  }
  return out
}

/** Provenance: how likely a change is, and the class on every date. */
export function provenanceSpot(r: ProvenanceResult, bar: ProvBarId, classes: { name: string; color: string }[]): Spot | undefined {
  const maps = r.frames.map((f) => f.images.landcover)
  if (!maps.every((u): u is string => !!u)) return undefined
  const key = classKey(classes)
  const from = Math.round(100 * BARS.find((b) => b.id === bar)!.from)
  return {
    plates: [{ url: r.bars[bar].maps.likelihood, key: r.legends.likelihood }, ...maps.map((url) => ({ url, key }))],
    rows: ([p, ...on]) =>
      on.some(Boolean)
        ? [{ name: 'Change', value: `${p?.label ?? `Under ${from}%`} likely`, color: p?.color }, ...runsOf(r.frames.map((f) => f.date), on)]
        : [],
  }
}
