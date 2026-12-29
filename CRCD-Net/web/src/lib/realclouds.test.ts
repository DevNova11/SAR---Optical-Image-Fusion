// The Explorer's real-cloud mode: layer choices, the date-gap wording and the PSNR takeaway (added 2026-12-20).
import { describe, expect, it } from 'vitest'
import type { Aoi, CompareResult, MethodResult } from './api'
import { realLayerUrl } from './api'
import { fmtGap } from './format'
import { layerChoices, methodLayer, realLayerChoices } from './layers'
import { fillClaim, rankByPsnr } from './takeaway'

const aoi: Aoi = {
  aoi: 'site',
  split: 'val',
  dates: ['2018-02-01', '2024-02-01'],
  dw_dates: ['2024-02-01'],
  bounds: [17, 78, 17.1, 78.1],
  center: [17.05, 78.05],
}

const method = (m: MethodResult['method'], psnr: number | null, miou: number | null = null): MethodResult => ({
  method: m,
  label: m,
  status: 'ok',
  message: '',
  classifier: 'trained',
  ckpt: null,
  seconds: 1,
  images: { landcover: `lc-${m}.png`, ...(psnr === null ? {} : { filled: `fill-${m}.png` }) },
  scores: { psnr_hidden: psnr, rmse_hidden: null, miou_hidden: miou, agree_hidden: null, miou_whole: null, iou_hidden: null, fractions_hidden: null },
})

const realResult = (t: string, methods: MethodResult[], labels = true): CompareResult =>
  ({
    key: 'k',
    mode: 'real',
    settings: { aoi: 'site', date: t, split: 'val', mode: 'real', t_ref: '2019-05-24', methods: methods.map((m) => m.method), fusion_ckpt: null, classifier_ckpt: null },
    scene: { height: 1, width: 1, bounds: null, hidden_fraction: 0.47, valid_fraction: 1, has_labels: labels },
    reference: { true_optical: 'true.png', input_cloudy: 'cloudy.png', cloud_mask: 'mask.png', ...(labels ? { labels: 'labels.png' } : {}) },
    methods,
    label_fractions_hidden: null,
    real: { t, t_ref: '2019-05-24', gap_days: -5, cloud_share_hidden: 0.5, shadow_share_hidden: 0.3, margin_share_hidden: 0.2, visible_floor_psnr: 21.4 },
    elapsed: 1,
    disclaimer: '',
    cached: false,
  }) as CompareResult

describe('real-cloud layers', () => {
  it('offers the five layers of the pair before a run', () => {
    const c = realLayerChoices(aoi, '2019-05-29', null)
    expect(c.map((x) => x.id)).toEqual(['real:cloudy', 'real:clear', 'real:radar', 'real:mask', 'real:labels'])
    expect(c[0].url).toBe(realLayerUrl('site', '2019-05-29', 'cloudy'))
    expect(c[0].url).toBe('/api/web/realclouds/site/2019-05-29/cloudy.png')
  })

  it('has no labels layer for a pair whose clear date has no Dynamic World export', () => {
    const c = realLayerChoices(aoi, '2023-11-17', null, false)
    expect(c.find((x) => x.id === 'real:labels')?.url).toBeNull()
    expect(c.find((x) => x.id === 'real:cloudy')?.url).not.toBeNull()
  })

  it('adds the comparison only for a real result of the same cloudy date', () => {
    const r = realResult('2019-05-29', [method('baseline', 17.1), method('fusion', 18.9), method('cloud_aware', null, 0.24)], false)
    const here = realLayerChoices(aoi, '2019-05-29', r, false)
    expect(here.find((x) => x.id === 'cmp:true')?.label).toBe('Clear reference')
    expect(here.find((x) => x.id === 'cmp:cloud')?.label).toBe('Input, real cloud')
    expect(here.find((x) => x.id === 'real:labels')?.url).toBeNull()
    expect(methodLayer(here, 'fusion', 'fill')).toBe('cmp:fill:fusion')
    expect(realLayerChoices(aoi, '2020-03-14', r).some((x) => x.group === 'comparison')).toBe(false)
  })

  it('never puts a real result on the synthetic map, even when the dates match', () => {
    const r = realResult('2024-02-01', [method('fusion', 18.9)])
    expect(layerChoices(aoi, '2024-02-01', r).some((x) => x.group === 'comparison')).toBe(false)
  })
})

describe('date gap wording', () => {
  it('says which way and how far, with a non-breaking space', () => {
    expect(fmtGap(-5)).toBe('5 days earlier')
    expect(fmtGap(1)).toBe('1 day later')
    expect(fmtGap(0)).toBe('same day')
    expect(fmtGap(null)).toBe('date gap unknown')
  })
})

describe('real-cloud takeaway', () => {
  it('ranks the fills by PSNR and leaves the no-fill classifier out', () => {
    const r = rankByPsnr([method('baseline', 17.13), method('fusion', 18.9), method('cloud_aware', null, 0.3)])
    expect(r.map((x) => x.method)).toEqual(['fusion', 'baseline'])
    expect(fillClaim(r, true)).toBe('Fusion fill comes closer to the clear image than Gaussian fill, by 1.77 dB.')
    expect(fillClaim(r, false)).toBe('Fusion fill comes closer to the true image than Gaussian fill, by 1.77 dB.')
  })

  it('calls a tie at the shown precision and handles one or no fill', () => {
    expect(fillClaim(rankByPsnr([method('baseline', 18.904), method('fusion', 18.896)]), true)).toBe(
      'Gaussian fill and Fusion fill come equally close to the clear image.',
    )
    expect(fillClaim(rankByPsnr([method('fusion', 18.9)]), true)).toBe('Fusion fill scores 18.90 dB against the clear image.')
    expect(fillClaim([], true)).toBeNull()
  })
})
