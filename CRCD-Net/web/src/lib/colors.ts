// Series colours. Same validated slots and rules as dashboard/charts.py (dataviz palette checker, light and dark):
// a method keeps one colour everywhere: fusion = blue, Gaussian fill = orange, cloud-aware / no fill = aqua,
// mean fill = yellow; references (true optical, Dynamic World) are neutral grey; further fusion runs take
// magenta, violet, red, green in that order. Canonical order keeps magenta away from aqua (a deutan collision).
import type { Theme } from './theme'

export const SLOTS: Record<Theme, string[]> = {
  light: ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948'],
  dark: ['#3987e5', '#d95926', '#199e70', '#c98500', '#d55181', '#0ca30c', '#9085e9', '#e66767'],
}
export const REFERENCE: Record<Theme, string> = { light: '#898781', dark: '#c3c2b7' }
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

// Splits: validation sites (the ones the numbers are about) take the accent blue; training sites a light neutral,
// like the ordinary city lights around them. Hue and lightness both differ, and a split is always named next to
// its swatch.
// Live areas (pulled on request, outside the study) take the warning amber: they are the one kind of site whose
// numbers are never evidence.
export const SPLIT_COLORS: Record<Theme, Record<'train' | 'val' | 'unassigned' | 'live', string>> = {
  dark: { train: '#c9c9d1', val: '#5b93ff', unassigned: '#7c7c86', live: '#e0a447' },
  light: { train: '#8a8a94', val: '#2563eb', unassigned: '#b4b4bc', live: '#b26b00' },
}
