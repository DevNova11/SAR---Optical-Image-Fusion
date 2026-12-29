// Series colours. The same roles as dashboard/charts.py, stepped for this app's two grounds (#e7e8e4 and #1d1e1b)
// and checked there with the dataviz palette checker (lightness, chroma, colour-blind separation, 3:1 contrast).
// A method keeps one colour everywhere: fusion = blue, Gaussian fill = orange, cloud-aware / no fill = aqua,
// mean fill = yellow; references (true optical, Dynamic World) are neutral grey; further fusion runs take
// magenta, violet, red, teal in that order. Canonical order keeps magenta away from aqua (a deutan collision).
import type { Theme } from './theme'

export const SLOTS: Record<Theme, string[]> = {
  light: ['#1f62b8', '#cf5a14', '#12896a', '#a87400', '#b43f78', '#0080a4', '#6250d6', '#c2373a'],
  dark: ['#4a8fe8', '#dd6a35', '#25a37a', '#c08c1e', '#d8628f', '#2aa3b8', '#9085e9', '#e06060'],
}
export const REFERENCE: Record<Theme, string> = { light: '#6f7168', dark: '#b4b6ac' }
const RUN_SLOTS = [0, 4, 6, 7, 5]

export type Kind = 'reference' | 'cloud_aware' | 'baseline' | 'fusion' | 'mean_fill' | 'other'

/** Classify a series name from the logs or the API into a method kind. */
export function kindOf(name: string): Kind {
  const n = name.toLowerCase().split('|')[0].trim()
  if (n === 'true' || n === 'true_optical' || n.startsWith('dynamic world') || n === 'dw') return 'reference'
  if (n === 'nofill' || n === 'cloud_aware' || n === 'cloud_masked_sar_fallback' || n.startsWith('cloud-aware'))
    return 'cloud_aware'
  if (n === 'gaussian' || n === 'baseline' || n === 'gaussian_fill' || n === 'gaussian_fill_no_sar' || n.startsWith('baseline'))
    return 'baseline'
  if (n === 'mean_fill' || n === 'mean') return 'mean_fill'
  if (n === 'fusion' || n === 'model' || n.startsWith('fusion:') || n === 'trained_crcdnet' || n.startsWith('trained'))
    return 'fusion'
  return 'other'
}

const ORDER: Kind[] = ['reference', 'cloud_aware', 'baseline', 'fusion', 'other', 'mean_fill']

/** Canonical display order (stable within a kind). */
export function orderSeries<T>(items: T[], name: (t: T) => string): T[] {
  return items
    .map((t, i) => ({ t, i, k: ORDER.indexOf(kindOf(name(t))) }))
    .sort((a, b) => a.k - b.k || a.i - b.i)
    .map((x) => x.t)
}

/** Entity -> colour. The first fusion run is blue; later fusion runs and unknown series take the run slots in order.
 *  More than five runs in one chart is a design error (facet instead), so it throws. */
export function seriesColors(names: string[], theme: Theme): Record<string, string> {
  const s = SLOTS[theme]
  const out: Record<string, string> = {}
  const used = new Set<number>()
  const fixed: Partial<Record<Kind, number>> = { baseline: 1, cloud_aware: 2, mean_fill: 3 }
  for (const n of names) {
    const k = kindOf(n)
    if (k === 'reference') out[n] = REFERENCE[theme]
    else if (fixed[k] !== undefined && !used.has(fixed[k]!)) {
      out[n] = s[fixed[k]!]
      used.add(fixed[k]!)
    }
  }
  const free = RUN_SLOTS.filter((i) => !used.has(i))
  for (const n of names) {
    if (out[n]) continue
    const i = free.shift()
    if (i === undefined) throw new Error('more than 5 runs in one chart: facet or fold into "Other"')
    out[n] = s[i]
  }
  return out
}
