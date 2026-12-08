import { describe, expect, it } from 'vitest'
import type { Aoi, CompareResult, MethodResult } from './api'
import { pickChangeAoi } from './data'
import { prettyAoi, registerAoiNames } from './format'
import { keyOutPixels } from './keyout'
import { layerChoices, methodLayer, parseMethodLayer } from './layers'
import { runName } from './results'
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
    expect(parseMethodLayer('s2_rgb')).toBeNull()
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
    expect(runName('p2_crcdnet_s0')).toBe('CRCDNet, seed 0')
    expect(runName('E_p2_unet_nosar_s0')).toBe('UNet, no SAR, seed 0 (rescored)')
    expect(runName('p2_unet_full_s0')).toBe('UNet, seed 0')
    expect(runName('e02_unet_d4')).toBe('UNet, depth 4 (P1)')
    expect(runName('e06_unet_d4_plain')).toBe('UNet, depth 4, plain head (P1)')
    expect(runName('e01_crcdnet_v2')).toBe('CRCDNet v2 (P1)')
  })

  it('names Stage A search runs compactly, so runs that differ only in loss, head or seed stay distinct', () => {
    const r2 = ['s0', 's1', 's2'].flatMap((s) => [`r2_d5_w64_early__l1_ssim_${s}`, `r2_d5_w64_early__l1_ssim__refine_${s}`])
    const names = r2.map(runName)
    expect(new Set(names).size).toBe(6)
    expect(runName('r2_d5_w64_early__l1_ssim__refine_s1')).toBe('D5 W64 early, L1+SSIM, refine, seed 1')
    expect(runName('r2_d5_w64_early__l1_ssim_s0')).toBe('D5 W64 early, L1+SSIM, seed 0')
    expect(runName('rl_d4_w48_mid_shared__l1_ssim_sam_nomask')).toBe('D4 W48 mid shared, L1+SSIM+SAM no mask')
    expect(runName('r1_d3_w32_xattn_separate')).toBe('D3 W32 x-attn')
    expect(runName('r0_d3_w48_early')).toBe('D3 W48 early')
    expect(Math.max(...names.map((n) => n.length))).toBeLessThanOrEqual(42)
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
    expect(prettyAoi('custom_18p6600_81p2000')).toBe('Site 18.66° N 81.20° E')
    expect(prettyAoi('telangana_rural')).toBe('Telangana Rural')
    registerAoiNames([])
    expect(prettyAoi('custom_11p0100_76p9505')).toBe('Site 11.01° N 76.95° E')
  })
})
