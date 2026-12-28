// What each side of the Explorer's map swipe can show. Pure, so it is unit-tested.
import { layerUrl, realLayerUrl, type Aoi, type CompareResult, type LayerId, type MethodId, type RealLayerId } from './api'
import { shortMethod } from './takeaway'

export interface LayerChoice {
  id: string
  label: string
  group: 'date' | 'comparison'
  url: string | null
}

export const BASE_LAYERS: { id: LayerId; label: string; caption: string }[] = [
  { id: 's2_rgb', label: 'Sentinel‑2 optical', caption: 'Sentinel‑2 true colour (B4, B3, B2)' },
  { id: 's2_nir', label: 'Sentinel‑2 false colour', caption: 'Sentinel‑2 NIR false colour (B8, B4, B3): vegetation is red' },
  { id: 's1_false', label: 'Sentinel‑1 radar', caption: 'Sentinel‑1 radar (VV, VH, VV−VH): sees through cloud' },
  { id: 'dw_labels', label: 'Dynamic World labels', caption: 'Dynamic World labels merged to 5 classes (weak labels)' },
]

export type Product = 'fill' | 'lc' | 'agree'
export const PRODUCT_LABEL: Record<Product, string> = { fill: 'filled optical', lc: 'land cover', agree: 'agreement with DW' }

/** Every layer either side of the swipe can show for this scene; comparison layers only for a result of this scene. */
export function layerChoices(aoi: Aoi, date: string, result: CompareResult | null): LayerChoice[] {
  const out: LayerChoice[] = BASE_LAYERS.map((l) => ({
    id: l.id,
    label: l.label,
    group: 'date',
    url: l.id === 'dw_labels' && !aoi.dw_dates.includes(date) ? null : layerUrl(aoi.aoi, date, l.id),
  }))
  if (!result || result.mode === 'real' || result.settings.aoi !== aoi.aoi || result.settings.date !== date) return out
  return [...out, ...comparisonChoices(result)]
}

/** A real cloud: the layers of one exported cloudy/clear pair (before a run), then those of its comparison. */
export const REAL_LAYERS: { id: RealLayerId; label: string; caption: string }[] = [
  { id: 'cloudy', label: 'Cloudy', caption: 'Sentinel‑2 true colour on the cloudy date: the input' },
  { id: 'clear', label: 'Clear reference', caption: 'Sentinel‑2 true colour of the nearest clear date: what the fills are scored against' },
  { id: 'radar', label: 'Radar', caption: 'Sentinel‑1 radar near the cloudy date (VV, VH, VV−VH): sees through cloud' },
  { id: 'mask', label: 'Cloud mask', caption: 'The real cloud (white), its shadow (grey) and a ~100 m margin (dark grey): all of it is hidden' },
  { id: 'labels', label: 'Labels', caption: 'Dynamic World labels of the clear date, merged to 5 classes (weak labels)' },
]

/** `labels`: whether the clear date has a usable Dynamic World export (the listing says; not every pair has one). */
export function realLayerChoices(aoi: Aoi, t: string, result: CompareResult | null, labels = true): LayerChoice[] {
  const out: LayerChoice[] = REAL_LAYERS.map((l) => ({
    id: `real:${l.id}`,
    label: l.label,
    group: 'date',
    url: l.id === 'labels' && !labels ? null : realLayerUrl(aoi.aoi, t, l.id),
  }))
  if (!result || result.mode !== 'real' || result.settings.aoi !== aoi.aoi || result.settings.date !== t) return out
  return [...out, ...comparisonChoices(result)]
}

function comparisonChoices(result: CompareResult): LayerChoice[] {
  const real = result.mode === 'real'
  const out: LayerChoice[] = [
    { id: 'cmp:cloud', label: real ? 'Input, real cloud' : 'Input, cloud hidden', group: 'comparison', url: result.reference.input_cloudy },
    { id: 'cmp:true', label: real ? 'Clear reference' : 'True cloud‑free optical', group: 'comparison', url: result.reference.true_optical },
  ]
  for (const m of result.methods) {
    if (m.status !== 'ok') continue
    const name = shortMethod(m.method)
    if (m.images.filled) out.push({ id: `cmp:fill:${m.method}`, label: `${name}: ${PRODUCT_LABEL.fill}`, group: 'comparison', url: m.images.filled })
    if (m.images.landcover) out.push({ id: `cmp:lc:${m.method}`, label: `${name}: ${PRODUCT_LABEL.lc}`, group: 'comparison', url: m.images.landcover })
    if (m.images.agreement) out.push({ id: `cmp:agree:${m.method}`, label: `${name}: ${PRODUCT_LABEL.agree}`, group: 'comparison', url: m.images.agreement })
  }
  return out
}

/** 'cmp:lc:fusion' -> { product: 'lc', method: 'fusion' }; anything else -> null. */
export function parseMethodLayer(id: string): { product: Product; method: MethodId } | null {
  const m = /^cmp:(fill|lc|agree):(baseline|fusion|cloud_aware)$/.exec(id)
  return m ? { product: m[1] as Product, method: m[2] as MethodId } : null
}

/** The layer for a method and product, falling back to the method's land cover when that product does not exist
 *  (the no-fill classifier has no filled optical). */
export function methodLayer(choices: LayerChoice[], method: MethodId, product: Product): string | null {
  const want = `cmp:${product}:${method}`
  if (choices.some((c) => c.id === want)) return want
  const lc = `cmp:lc:${method}`
  return choices.some((c) => c.id === lc) ? lc : null
}
