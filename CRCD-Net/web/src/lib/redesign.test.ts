import { describe, expect, it } from 'vitest'
import type { Aoi, CompareResult, MethodResult, ResultsPayload } from './api'
import { changeSource, pickAoi, pickChangeAoi } from './data'
import { prettyAoi, registerAoiNames } from './format'
import { keyOutPixels } from './keyout'
import { besideOf, isLabelMap, layerChoices, leftGroups, methodLayer, parseMethodLayer, realLayerChoices, smallPrints } from './layers'
import { runName } from './results'
import { storyOf } from './stories'
import { rankMethods, takeawayClaim } from './takeaway'

const method = (m: MethodResult['method'], miou: number | null, opts: Partial<MethodResult> = {}): MethodResult => ({
  method: m,
  label: m,
  status: 'ok',
  message: '',
  classifier: 'trained',
  ckpt: null,
  seconds: 1,
  images: { landcover: `lc-${m}.png`, agreement: `ag-${m}.png`, ...(m === 'cloud_aware' ? {} : { filled: `fill-${m}.png` }) },
  scores: { psnr_hidden: m === 'cloud_aware' ? null : 23.4, rmse_hidden: null, miou_hidden: miou, agree_hidden: null, miou_whole: null, iou_hidden: null, fractions_hidden: null },
  ...opts,
})

describe('takeaway', () => {
  it('ranks scored methods by hidden-pixel mIoU and names the best one', () => {
    const r = rankMethods([method('baseline', 0.343), method('fusion', 0.375), method('cloud_aware', 0.42)])
    expect(r.map((x) => x.method)).toEqual(['cloud_aware', 'fusion', 'baseline'])
    expect(r[0].psnr).toBeNull()
    expect(takeawayClaim(r)).toBe('No fill agrees best with Dynamic World on the hidden pixels of this scene.')
  })

  it('skips failed and unscored methods, and says when there is nothing to compare', () => {
    const r = rankMethods([method('baseline', 0.3, { status: 'error' }), method('fusion', null), method('cloud_aware', 0.4)])
    expect(r.map((x) => x.method)).toEqual(['cloud_aware'])
    expect(takeawayClaim(r)).toMatch(/^Only No fill produced/)
    expect(takeawayClaim([])).toBeNull()
  })

  it('calls a tie at the precision the numbers are shown with', () => {
    const r = rankMethods([method('baseline', 0.4204), method('fusion', 0.4196)])
    expect(takeawayClaim(r)).toBe('Gaussian fill and Fusion fill tie on the hidden pixels of this scene.')
  })
})

const aoi = (name: string, split: Aoi['split'] = 'val', dw = ['2024-02-01']): Aoi => ({
  aoi: name,
  split,
  dates: ['2018-02-01', '2024-02-01'],
  dw_dates: dw,
  bounds: [17, 78, 17.1, 78.1],
  center: [17.05, 78.05],
})

const result = (a: string, date: string, methods: MethodResult[]): CompareResult =>
  ({
    key: 'k',
    settings: { aoi: a, date, split: 'val', cloud: 0.25, seed: 0, methods: methods.map((m) => m.method), fusion_ckpt: null, classifier_ckpt: null },
    scene: { height: 1, width: 1, bounds: null, hidden_fraction: 0.26, valid_fraction: 1, has_labels: true },
    reference: { true_optical: 'true.png', input_cloudy: 'cloudy.png', cloud_mask: 'mask.png' },
    methods,
    label_fractions_hidden: null,
    elapsed: 1,
    disclaimer: '',
    cached: true,
  }) as CompareResult

describe('swipe layers', () => {
  it('offers the four date layers, and no labels layer on a date without Dynamic World', () => {
    const c = layerChoices(aoi('site', 'val', []), '2024-02-01', null)
    expect(c.map((x) => x.id)).toEqual(['s2_rgb', 's2_nir', 's1_false', 'dw_labels'])
    expect(c.find((x) => x.id === 'dw_labels')?.url).toBeNull()
    expect(c.find((x) => x.id === 's2_rgb')?.url).toMatch(/site/)
  })

  it('puts the cloud set on the page over the scene until there is a result', () => {
    const drawn = { cloud: 0.4, seed: 3 }
    const c = layerChoices(aoi('site'), '2024-02-01', null, drawn)
    expect(c[0]).toMatchObject({ id: 'drawn', url: '/api/web/cloudy/site/2024-02-01.png?cloud=0.4&seed=3' })
    expect(smallPrints(c, null, 's1_false').map((x) => x.label)).toEqual(['Cloudy input', 'True colour', 'False colour', 'Radar', 'Labels'])
    expect(besideOf(c, 's1_false')?.id).toBe('drawn') // any picture stands against the cloudy one
    expect(besideOf(c, 'drawn')).toBeNull()
    const after = layerChoices(aoi('site'), '2024-02-01', result('site', '2024-02-01', [method('fusion', 0.3)]), drawn)
    expect(after.some((x) => x.id === 'drawn')).toBe(false) // the run brings its own
  })

  it('adds comparison layers only for a result of this scene', () => {
    const r = result('site', '2024-02-01', [method('fusion', 0.3), method('cloud_aware', 0.4)])
    const here = layerChoices(aoi('site'), '2024-02-01', r).map((x) => x.id)
    expect(here).toContain('cmp:cloud')
    expect(here).toContain('cmp:fill:fusion')
    expect(here).not.toContain('cmp:fill:cloud_aware') // the no-fill classifier makes no filled image
    expect(layerChoices(aoi('other'), '2024-02-01', r).some((x) => x.group === 'comparison')).toBe(false)
    expect(layerChoices(aoi('site'), '2018-02-01', r).some((x) => x.group === 'comparison')).toBe(false)
  })

  it('maps a method and product to a layer, falling back to land cover', () => {
    const c = layerChoices(aoi('site'), '2024-02-01', result('site', '2024-02-01', [method('fusion', 0.3), method('cloud_aware', 0.4)]))
    expect(methodLayer(c, 'fusion', 'fill')).toBe('cmp:fill:fusion')
    expect(methodLayer(c, 'cloud_aware', 'fill')).toBe('cmp:lc:cloud_aware')
    expect(methodLayer(c, 'baseline', 'lc')).toBeNull()
    expect(parseMethodLayer('cmp:agree:baseline')).toEqual({ product: 'agree', method: 'baseline' })
    expect(parseMethodLayer('cmp:fill:multidate')).toEqual({ product: 'fill', method: 'multidate' })
    expect(parseMethodLayer('s2_rgb')).toBeNull()
  })
})

describe('the small prints beside the large one', () => {
  const site = aoi('site')
  const before = layerChoices(site, '2024-02-01', null)
  const after = layerChoices(
    site,
    '2024-02-01',
    result('site', '2024-02-01', [method('baseline', 0.3), method('fusion', 0.3), method('cloud_aware', 0.4), method('multidate', 0.6)]),
  )

  it('are the pictures of the date before a run, and the input, the fills, the truth and the radar after it', () => {
    expect(smallPrints(before, null, 's2_rgb').map((x) => x.label)).toEqual(['True colour', 'False colour', 'Radar', 'Labels'])
    expect(smallPrints(after, null, 'cmp:fill:fusion').map((x) => x.label)).toEqual(['Cloudy input', 'Multi‑date fill', 'Fusion fill', 'Gaussian fill', 'True image', 'Radar'])
    // a date without labels has no empty print for them
    expect(smallPrints(layerChoices(aoi('site', 'val', []), '2024-02-01', null), null, 's2_rgb').map((x) => x.label)).toEqual(['True colour', 'False colour', 'Radar'])
  })

  it('are joined by a map opened from the side-by-side sheet', () => {
    const p = smallPrints(after, null, 'cmp:agree:fusion')
    expect(p[p.length - 1]).toMatchObject({ id: 'cmp:agree:fusion', label: 'Fusion fill: agreement', pixels: true })
  })

  it('can stand against any other picture, each named once', () => {
    expect(besideOf(after, 'cmp:fill:fusion', 'cmp:true')?.id).toBe('cmp:true')
    expect(besideOf(after, 'cmp:true', 'cmp:true')?.id).toBe('cmp:cloud') // not against itself
    expect(besideOf(before, 'cmp:fill:fusion', 'cmp:true')?.id).not.toBe('cmp:true') // chosen in a run that is gone
    expect(besideOf(after, 'cmp:fill:fusion', 's2_rgb')?.id).toBe('cmp:true') // the same picture, under the name it has after a run
    const groups = leftGroups(after, 'cmp:fill:fusion')
    expect(groups.map((g) => g.label)).toEqual(['Images', 'Land cover', 'Agreement'])
    const images = groups[0].items.map((x) => x.label)
    expect(images).toEqual(['Cloudy input', 'True image', 'Multi‑date fill', 'Gaussian fill', 'False colour', 'Radar'])
    expect(groups[1].items[0]).toEqual({ id: 'dw_labels', label: 'Labels' })
    expect(leftGroups(before, 's1_false')[0].items.map((x) => x.id)).toEqual(['s2_rgb', 's2_nir'])
  })

  it('stand like against like: a land-cover map against the labels, a fill against the cloudy input', () => {
    expect(besideOf(after, 'cmp:lc:fusion')?.id).toBe('dw_labels')
    expect(besideOf(after, 'cmp:fill:fusion')?.id).toBe('cmp:cloud')
    expect(besideOf(after, 'cmp:cloud')).toBeNull() // the input stands alone
    expect(besideOf(before, 's1_false')?.id).toBe('s2_rgb')
    expect(besideOf(realLayerChoices(site, { t: '2023-11-17', t_ref: '2023-11-12' }, null), 'real:clear')?.id).toBe('real:cloudy')
  })

  it('a map of doubt stands against the land-cover map it is about', () => {
    const m = method('fusion', 0.3)
    const c = layerChoices(site, '2024-02-01', result('site', '2024-02-01', [{ ...m, images: { ...m.images, landcover: '/lc.png', doubt: '/doubt.png' } }]))
    expect(c.find((x) => x.id === 'cmp:doubt:fusion')).toMatchObject({ url: '/doubt.png', label: 'Fusion fill: where its land cover may be wrong' })
    expect(parseMethodLayer('cmp:doubt:fusion')).toEqual({ product: 'doubt', method: 'fusion' })
    expect(besideOf(c, 'cmp:doubt:fusion')?.id).toBe('cmp:lc:fusion')
    expect(smallPrints(c, null, 'cmp:doubt:fusion').at(-1)).toMatchObject({ label: 'Fusion fill: doubt', pixels: true })
    expect(after.some((x) => x.id.startsWith('cmp:doubt'))).toBe(false) // a classifier it was not measured for has none
  })

  it('draw classes and masks as true pixels, photographs smoothly', () => {
    expect(['dw_labels', 'real:labels', 'real:mask', 'cmp:lc:fusion', 'cmp:agree:baseline', 'cmp:doubt:updated'].every(isLabelMap)).toBe(true)
    expect(['s2_rgb', 's1_false', 'real:cloudy', 'cmp:fill:fusion', 'cmp:true'].some(isLabelMap)).toBe(false)
  })
})

describe('the story of a site', () => {
  const files = [
    { file: 'a.json', name: 'a', ckpt: 'c01_s0', stories: [{ aoi: 'dubai', pass: false }] },
    { file: 'b.json', name: 'b', ckpt: 'c01_s1', stories: [{ aoi: 'dubai', pass: true }] },
  ] as unknown as ResultsPayload['stories']
  it('is the one of the page’s own classifier, with the count over every saved run beside it', () => {
    expect(storyOf(files, 'dubai', 'semantics/weights/exp/c01_s1.pt')).toMatchObject({ pass: true, file: 'b.json', runs: 2, right: 1 })
    expect(storyOf(files, 'dubai', null)).toMatchObject({ pass: false, file: 'a.json' })
    expect(storyOf(files, 'elsewhere')).toBeNull()
  })
})

describe('the site a page opens on', () => {
  it('is the one asked for, else the one in Home’s example, else a validation site', () => {
    const list = [aoi('bengaluru', 'train'), aoi('dubai', 'val'), aoi('madikeri_forest_town', 'val')]
    expect(pickAoi(list, 'bengaluru')?.aoi).toBe('bengaluru')
    expect(pickAoi(list, 'no_such_site')?.aoi).toBe('madikeri_forest_town')
    expect(pickAoi(list.slice(0, 2))?.aoi).toBe('dubai')
    expect(pickAoi([])).toBeUndefined()
  })
})

describe('whose land-cover maps Change compares', () => {
  it("is Dynamic World's, unless asked otherwise or a date has no labels here", () => {
    const both = aoi('a', 'val', ['2018-02-01', '2024-02-01'])
    const dates = ['2018-02-01', '2024-02-01']
    expect(changeSource(both, dates)).toEqual({ labelled: true, source: 'dw' })
    expect(changeSource(both, dates, 'classifier')).toEqual({ labelled: true, source: 'classifier' })
    expect(changeSource(aoi('b'), dates, 'dw')).toEqual({ labelled: false, source: 'classifier' })
    expect(changeSource(undefined, [undefined, undefined]).labelled).toBe(false)
  })
})

describe('change page default site', () => {
  const list = [aoi('quiet_forest', 'val'), aoi('bengaluru', 'train'), aoi('dubai', 'val')]
  it('keeps an explicit site, else prefers a validation site with a change story', () => {
    expect(pickChangeAoi(list, ['bengaluru', 'dubai'], 'quiet_forest')?.aoi).toBe('quiet_forest')
    expect(pickChangeAoi(list, ['bengaluru', 'dubai'])?.aoi).toBe('dubai')
    expect(pickChangeAoi(list, ['bengaluru'])?.aoi).toBe('bengaluru')
    expect(pickChangeAoi(list, [])?.aoi).toBe('quiet_forest')
  })
})

describe('run names', () => {
  it('says a run id the way a person would, keeping protocol and rescoring visible', () => {
    expect(runName('p2_crcdnet_s0')).toBe('CRCD‑Net, seed 0')
    expect(runName('E_p2_unet_nosar_s0')).toBe('U‑Net, no radar, seed 0 (rescored)')
    expect(runName('p2_unet_full_s0')).toBe('U‑Net, seed 0')
    expect(runName('e02_unet_d4')).toBe('U‑Net, depth 4 (P1)')
    expect(runName('e06_unet_d4_plain')).toBe('U‑Net, depth 4, plain head (P1)')
    expect(runName('e01_crcdnet_v2')).toBe('CRCD‑Net v2 (P1)')
  })

  it('spells Stage A search runs out, so runs that differ only in loss, head or seed stay distinct', () => {
    const r2 = ['s0', 's1', 's2'].flatMap((s) => [`r2_d5_w64_early__l1_ssim_${s}`, `r2_d5_w64_early__l1_ssim__refine_${s}`])
    const names = r2.map(runName)
    expect(new Set(names).size).toBe(6)
    expect(runName('r2_d5_w64_early__l1_ssim__refine_s1')).toBe('Depth 5, width 64, early fusion, L1 + SSIM, refine head, seed 1')
    expect(runName('r2_d5_w64_early__l1_ssim_s0')).toBe('Depth 5, width 64, early fusion, L1 + SSIM, seed 0')
    expect(runName('rl_d4_w48_mid_shared__l1_ssim_sam_nomask')).toBe('Depth 4, width 48, mid fusion, shared radar branch, L1 + SSIM + SAM, no mask')
    expect(runName('r1_d3_w32_xattn_separate')).toBe('Depth 3, width 32, cross-attention')
    expect(runName('r0_d3_w48_early')).toBe('Depth 3, width 48, early fusion')
  })
})

describe('agreement maps', () => {
  it('keys the not-scored colour out to transparent and leaves the scored pixels alone', () => {
    const px = new Uint8ClampedArray([31, 31, 31, 255, 51, 191, 89, 255, 33, 30, 32, 255, 217, 51, 51, 255])
    expect(keyOutPixels(px)).toBe(2)
    expect([px[3], px[7], px[11], px[15]]).toEqual([0, 255, 0, 255])
  })
})

describe('site labels', () => {
  it('adds decimals only where two sites would share a label', () => {
    registerAoiNames(['custom_11p0100_76p9505', 'custom_11p0104_76p9499', 'custom_18p6600_81p2000', 'telangana_rural'])
    const a = prettyAoi('custom_11p0100_76p9505')
    const b = prettyAoi('custom_11p0104_76p9499')
    expect(a).not.toBe(b)
    expect(prettyAoi('custom_18p6600_81p2000')).toBe('Site 18.66°\u00a0N 81.20°\u00a0E')
    expect(prettyAoi('telangana_rural')).toBe('Telangana Rural')
    registerAoiNames([])
    expect(prettyAoi('custom_11p0100_76p9505')).toBe('Site 11.01°\u00a0N 76.95°\u00a0E')
  })
})
