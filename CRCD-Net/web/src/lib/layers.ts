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
export const PRODUCT_LABEL: Record<Product, string> = { fill: 'filled optical', lc: 'land cover', agree: 'agreement with Dynamic World' }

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

/** Names short enough to sit under a small print. */
const SHORT: Record<string, string> = {
  s2_rgb: 'True colour',
  s2_nir: 'False colour',
  s1_false: 'Radar',
  dw_labels: 'Labels',
  'real:cloudy': 'Cloudy image',
  'real:clear': 'Clear date',
  'real:radar': 'Radar',
  'real:mask': 'Cloud mask',
  'real:labels': 'Labels',
  'cmp:cloud': 'Cloudy input',
}

/** True for pictures of classes or masks, which are drawn as true pixels. */
export const isLabelMap = (id: string) => /labels$|mask$|^cmp:(lc|agree):/.test(id)

export interface SmallPrint {
  id: string
  label: string
  src: string | null
  pixels: boolean
  title: string
}

/** The small prints beside the Explorer's large one. Before a run: the pictures of this date. After it: the cloudy
 *  input, each fill, the image they are checked against and the radar; `shown` joins them when it is something else
 *  (a land-cover or agreement map opened from the side-by-side sheet). A date without labels has no print for them. */
export function smallPrints(choices: LayerChoice[], result: CompareResult | null, shown: string): SmallPrint[] {
  const real = result?.mode === 'real'
  const name = (c: LayerChoice) => {
    if (c.id === 'cmp:true') return real ? 'Clear date' : 'True image'
    const m = parseMethodLayer(c.id)
    if (m) return m.product === 'fill' ? shortMethod(m.method) : `${shortMethod(m.method)}: ${m.product === 'lc' ? 'land cover' : 'agreement'}`
    return SHORT[c.id] ?? c.label
  }
  const print = (c: LayerChoice): SmallPrint => ({ id: c.id, label: name(c), src: c.url, pixels: isLabelMap(c.id), title: c.label })
  if (!choices.some((c) => c.group === 'comparison')) return choices.filter((c) => c.url).map(print)
  const ids = ['cmp:cloud', 'cmp:fill:baseline', 'cmp:fill:fusion', 'cmp:true', real ? 'real:radar' : 's1_false']
  if (!ids.includes(shown)) ids.push(shown)
  return ids.flatMap((id) => choices.filter((c) => c.id === id).map(print))
}

/** What the large print shows on the left of its divider: like is compared with like, so a land-cover map stands
 *  against the labels, and anything else against the image the cloud was in. Null: the picture stands alone. */
export function besideOf(choices: LayerChoice[], shown: string): LayerChoice | null {
  const has = (id: string) => choices.find((c) => c.id === id && c.url) ?? null
  const real = choices.some((c) => c.id.startsWith('real:'))
  const compared = choices.some((c) => c.group === 'comparison')
  const labels = has(real ? 'real:labels' : 'dw_labels')
  const input = has(compared ? 'cmp:cloud' : real ? 'real:cloudy' : 's2_rgb')
  const left = parseMethodLayer(shown)?.product === 'lc' ? (labels ?? input) : input
  return left && left.id !== shown ? left : null
}
