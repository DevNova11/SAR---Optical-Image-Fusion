// What each side of the Explorer's map swipe can show. Pure, so it is unit-tested.
import { cloudyUrl, layerUrl, realLayerUrl, type Aoi, type CompareResult, type LayerId, type MethodId, type RealLayerId, type RealPair } from './api'
import { fmtDate } from './format'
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

export type Product = 'fill' | 'lc' | 'agree' | 'doubt'
export const PRODUCT_LABEL: Record<Product, string> = { fill: 'filled optical', lc: 'land cover', agree: 'agreement with Dynamic World', doubt: 'where its land cover may be wrong' }

/** Every layer either side of the swipe can show for this scene; comparison layers only for a result of this scene.
 *  Before a run, `drawn` puts the cloud that is set on the page over the scene. */
export function layerChoices(aoi: Aoi, date: string, result: CompareResult | null, drawn?: { cloud: number; seed: number }): LayerChoice[] {
  const out: LayerChoice[] = BASE_LAYERS.map((l) => ({
    id: l.id,
    label: l.label,
    group: 'date',
    url: l.id === 'dw_labels' && !aoi.dw_dates.includes(date) ? null : layerUrl(aoi.aoi, date, l.id),
  }))
  if (!result || result.mode === 'real' || result.settings.aoi !== aoi.aoi || result.settings.date !== date)
    return drawn ? [{ id: 'drawn', label: 'Input, cloud hidden', group: 'date', url: cloudyUrl(aoi.aoi, date, drawn.cloud, drawn.seed) }, ...out] : out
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

/** Not every pair has labels, and a newest image is not checked against a clear one: those layers have no picture. The
 *  images of its days, which went into the fill, stand next to it. */
export function realLayerChoices(aoi: Aoi, pair: Pick<RealPair, 't' | 't_ref' | 'labels' | 'near'>, result: CompareResult | null): LayerChoice[] {
  const has = (l: RealLayerId) => (l === 'clear' ? pair.t_ref !== null : l === 'labels' ? pair.t_ref !== null && pair.labels !== false : true)
  const layer = (id: RealLayerId, label: string): LayerChoice => ({ id: `real:${id}`, label, group: 'date', url: has(id) ? realLayerUrl(aoi.aoi, pair.t, id) : null })
  const [cloudy, ...rest] = REAL_LAYERS.map((l) => layer(l.id, l.label))
  const out = [cloudy, ...(pair.near ?? []).map((n) => layer(`near-${n.t}`, fmtDate(n.t))), ...rest]
  if (!result || result.mode !== 'real' || result.settings.aoi !== aoi.aoi || result.settings.date !== pair.t) return out
  return [...out, ...comparisonChoices(result)]
}

function comparisonChoices(result: CompareResult): LayerChoice[] {
  const real = result.mode === 'real'
  const out: LayerChoice[] = [
    { id: 'cmp:cloud', label: real ? 'Input, real cloud' : 'Input, cloud hidden', group: 'comparison', url: result.reference.input_cloudy },
  ]
  if (result.reference.true_optical)
    out.push({ id: 'cmp:true', label: real ? 'Clear reference' : 'True cloud‑free optical', group: 'comparison', url: result.reference.true_optical })
  for (const m of result.methods) {
    if (m.status !== 'ok') continue
    const name = shortMethod(m.method)
    if (m.images.filled) out.push({ id: `cmp:fill:${m.method}`, label: `${name}: ${PRODUCT_LABEL.fill}`, group: 'comparison', url: m.images.filled })
    if (m.images.landcover) out.push({ id: `cmp:lc:${m.method}`, label: `${name}: ${PRODUCT_LABEL.lc}`, group: 'comparison', url: m.images.landcover })
    if (m.images.agreement) out.push({ id: `cmp:agree:${m.method}`, label: `${name}: ${PRODUCT_LABEL.agree}`, group: 'comparison', url: m.images.agreement })
    if (m.images.doubt) out.push({ id: `cmp:doubt:${m.method}`, label: `${name}: ${PRODUCT_LABEL.doubt}`, group: 'comparison', url: m.images.doubt })
  }
  for (const d of madeFrom(result).far) out.push({ id: `date:${d}`, label: `True colour, ${fmtDate(d)}`, group: 'comparison', url: layerUrl(result.settings.aoi, d, 's2_rgb') })
  return out
}

/** The dates the multi-date fill of this run was made from: the images of the same days, and the site's other dates. */
export function madeFrom(result: CompareResult): { near: string[]; far: string[] } {
  const fill = result.methods.find((m) => m.method === 'multidate' && m.status === 'ok' && m.images.filled)
  return { near: result.mode === 'real' ? (fill?.near ?? []) : [], far: fill?.refs ?? [] }
}

/** 'cmp:lc:fusion' -> { product: 'lc', method: 'fusion' }; anything else -> null. */
export function parseMethodLayer(id: string): { product: Product; method: MethodId } | null {
  const m = /^cmp:(fill|lc|agree|doubt):(multidate|baseline|fusion|cloud_aware|updated)$/.exec(id)
  return m ? { product: m[1] as Product, method: m[2] as MethodId } : null
}

/** The layer for a method and product, falling back to the method's land cover when that product does not exist
 *  (the no-fill classifier and the updated map have no filled optical). */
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
  drawn: 'Cloudy input',
}

/** True for pictures of classes or masks, which are drawn as true pixels. */
export const isLabelMap = (id: string) => /labels$|mask$|^cmp:(lc|agree|doubt):/.test(id)

/** What a picture is called on a tag or under a small print. */
export function shortName(c: LayerChoice, real = false): string {
  if (c.id === 'cmp:true') return real ? 'Clear date' : 'True image'
  if (c.id.startsWith('date:')) return fmtDate(c.id.slice(5))
  const m = parseMethodLayer(c.id)
  if (m) return m.product === 'fill' ? shortMethod(m.method) : `${shortMethod(m.method)}: ${{ lc: 'land cover', agree: 'agreement', doubt: 'doubt' }[m.product]}`
  return SHORT[c.id] ?? c.label
}

const METHODS: MethodId[] = ['multidate', 'fusion', 'baseline', 'cloud_aware', 'updated']
/** What is compared most comes first: this run's own pictures, and among maps the labels they are held against. */
const rank = (c: LayerChoice) => {
  const m = parseMethodLayer(c.id)
  return m ? 10 + METHODS.indexOf(m.method) : c.id.startsWith('cmp:') || /labels$/.test(c.id) ? 0 : 20
}

const TWINS: Record<string, string> = { s2_rgb: 'cmp:true', 'real:cloudy': 'cmp:cloud', 'real:clear': 'cmp:true' }

/** The pictures that can stand on the left, in groups. After a run some pictures are there twice, as part of the date and
 *  as part of the run: the run's one stays. The picture on the right is left out. */
export function leftGroups(choices: LayerChoice[], right: string, real = false): { label: string; items: { id: string; label: string }[] }[] {
  const here = new Set(choices.filter((c) => c.url).map((c) => c.id))
  const kind = (id: string) => {
    const m = parseMethodLayer(id)
    return id.startsWith('date:') ? 'Other dates' : m ? { fill: 'Images', lc: 'Land cover', agree: 'Agreement', doubt: 'Doubt' }[m.product] : isLabelMap(id) ? 'Land cover' : 'Images'
  }
  const groups = new Map<string, { id: string; label: string }[]>()
  for (const name of ['Images', 'Other dates', 'Land cover', 'Agreement', 'Doubt']) groups.set(name, [])
  const sorted = [...choices].sort((a, b) => rank(a) - rank(b) || (a.id.startsWith('date:') ? a.id.localeCompare(b.id) : 0))
  for (const c of sorted) if (c.url && c.id !== right && !/mask$/.test(c.id) && !here.has(TWINS[c.id])) groups.get(kind(c.id))!.push({ id: c.id, label: shortName(c, real) })
  return [...groups].filter(([, items]) => items.length).map(([label, items]) => ({ label, items }))
}

export interface SmallPrint {
  id: string
  label: string
  src: string | null
  pixels: boolean
  title: string
}

/** The small prints beside the Explorer's large one. Before a run: the pictures of this date. After it: the cloudy
 *  input, each fill, the image they are checked against or, without one, those of the same days, and the radar; `shown`
 *  joins them when it is something else (a land-cover, agreement or doubt map, or another date, opened from the
 *  side-by-side sheet). A date without labels has no print for them. */
export function smallPrints(choices: LayerChoice[], result: CompareResult | null, shown: string): SmallPrint[] {
  const real = result?.mode === 'real'
  const print = (c: LayerChoice): SmallPrint => ({ id: c.id, label: shortName(c, real), src: c.url, pixels: isLabelMap(c.id), title: c.label })
  if (!choices.some((c) => c.group === 'comparison')) return choices.filter((c) => c.url).map(print)
  const near = choices.filter((c) => c.id.startsWith('real:near-')).map((c) => c.id)
  const ids = ['cmp:cloud', 'cmp:fill:multidate', 'cmp:fill:fusion', 'cmp:fill:baseline', 'cmp:true', ...near, real ? 'real:radar' : 's1_false']
  if (!ids.includes(shown)) ids.push(shown)
  return ids.flatMap((id) => choices.filter((c) => c.id === id).map(print))
}

/** What stands on the right of the divider before a run: radar, or for a real cloud the ground under it, as its clear date
 *  shows it, or the clearest image of the same days. */
export const firstLayer = (pair: Pick<RealPair, 't_ref' | 'near'> | null): string =>
  !pair ? 's1_false' : pair.t_ref ? 'real:clear' : pair.near?.length ? `real:near-${pair.near[0].t}` : 'real:radar'

/** What the large print shows on the left of its divider: the picture `chosen` for that side, where it exists. Without a
 *  choice like is compared with like, so a land-cover map stands against the labels, doubt against the land-cover map it is
 *  about, another date against the fill made from it, and anything else against the image the cloud was in. Null: the
 *  picture stands alone. */
export function besideOf(choices: LayerChoice[], shown: string, chosen?: string): LayerChoice | null {
  const has = (id: string) => choices.find((c) => c.id === id && c.url) ?? null
  const own = [TWINS[chosen ?? ''], chosen].map((id) => (id && id !== shown ? has(id) : null)).find(Boolean)
  if (own) return own
  const real = choices.some((c) => c.id.startsWith('real:'))
  const compared = choices.some((c) => c.group === 'comparison')
  const labels = has(real ? 'real:labels' : 'dw_labels')
  const input = compared ? has('cmp:cloud') : real ? has('real:cloudy') : (has('drawn') ?? has('s2_rgb'))
  const m = parseMethodLayer(shown)
  const left =
    m?.product === 'lc' ? (labels ?? input) : m?.product === 'doubt' ? has(`cmp:lc:${m.method}`) : shown.startsWith('date:') ? has('cmp:fill:multidate') : input
  return left && left.id !== shown ? left : null
}
