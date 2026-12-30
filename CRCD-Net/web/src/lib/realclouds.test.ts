// The Explorer's real-cloud mode: layer choices, the date-gap wording and the PSNR takeaway (added 2026-12-20).
import { describe, expect, it } from 'vitest'
import type { Aoi, CompareResult, MethodResult } from './api'
import { realLayerUrl } from './api'
import { daysBetween, fmtFar, fmtGap, uncapital } from './format'
import { besideOf, firstLayer, layerChoices, madeFrom, methodLayer, realLayerChoices, smallPrints } from './layers'
import { expectedClaim, fillClaim, rankByPsnr, unscored } from './takeaway'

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
    const c = realLayerChoices(aoi, { t: '2019-05-29', t_ref: '2019-05-24' }, null)
    expect(c.map((x) => x.id)).toEqual(['real:cloudy', 'real:clear', 'real:radar', 'real:mask', 'real:labels'])
    expect(c[0].url).toBe(realLayerUrl('site', '2019-05-29', 'cloudy'))
    expect(c[0].url).toBe('/api/web/realclouds/site/2019-05-29/cloudy.png')
  })

  it('has no labels layer for a pair whose clear date has no Dynamic World export', () => {
    const c = realLayerChoices(aoi, { t: '2023-11-17', t_ref: '2023-11-12', labels: false }, null)
    expect(c.find((x) => x.id === 'real:labels')?.url).toBeNull()
    expect(c.find((x) => x.id === 'real:cloudy')?.url).not.toBeNull()
  })

  it('adds the comparison only for a real result of the same cloudy date', () => {
    const r = realResult('2019-05-29', [method('baseline', 17.1), method('fusion', 18.9), method('cloud_aware', null, 0.24)], false)
    const here = realLayerChoices(aoi, { t: '2019-05-29', t_ref: '2019-05-24', labels: false }, r)
    expect(here.find((x) => x.id === 'cmp:true')?.label).toBe('Clear reference')
    expect(here.find((x) => x.id === 'cmp:cloud')?.label).toBe('Input, real cloud')
    expect(here.find((x) => x.id === 'real:labels')?.url).toBeNull()
    expect(methodLayer(here, 'fusion', 'fill')).toBe('cmp:fill:fusion')
    expect(realLayerChoices(aoi, { t: '2020-03-14', t_ref: '2020-03-09' }, r).some((x) => x.group === 'comparison')).toBe(false)
  })

  it('never puts a real result on the synthetic map, even when the dates match', () => {
    const r = realResult('2024-02-01', [method('fusion', 18.9)])
    expect(layerChoices(aoi, '2024-02-01', r).some((x) => x.group === 'comparison')).toBe(false)
  })
})

describe('a real cloud with no image kept back to check it', () => {
  const pair = { t: '2026-12-19', t_ref: null, labels: false }
  const base = realResult('2026-12-19', [{ ...method('multidate', null), images: { filled: 'fill.png' }, expected: { psnr: 27.76, margin: 2.5 } }, method('fusion', null)], false)
  const r = { ...base, settings: { ...base.settings, t_ref: null }, reference: { input_cloudy: 'cloudy.png', cloud_mask: 'mask.png' } } as CompareResult

  it('has no clear picture and no labels, before a run and after it', () => {
    expect(realLayerChoices(aoi, pair, null).filter((c) => c.url).map((c) => c.id)).toEqual(['real:cloudy', 'real:radar', 'real:mask'])
    const after = realLayerChoices(aoi, pair, r)
    expect(after.some((c) => c.id === 'cmp:true')).toBe(false)
    expect(methodLayer(after, 'multidate', 'fill')).toBe('cmp:fill:multidate')
    expect(smallPrints(after, r, 'cmp:fill:multidate').map((p) => p.label)).toEqual(['Cloudy input', 'Multi‑date fill', 'Radar'])
    expect(firstLayer(pair)).toBe('real:radar')
  })

  it('puts the images of the same days beside it, the clearest first', () => {
    const helped = { ...pair, near: [{ t: '2026-12-24', hide: 0.01 }, { t: '2026-12-14', hide: 0.4 }] }
    const before = realLayerChoices(aoi, helped, null).filter((c) => c.url)
    expect(before.map((c) => c.id)).toEqual(['real:cloudy', 'real:near-2026-12-24', 'real:near-2026-12-14', 'real:radar', 'real:mask'])
    expect(before[1].url).toMatch(/\/2026-12-19\/near-2026-12-24\.png$/)
    expect(firstLayer(helped)).toBe('real:near-2026-12-24')
    expect(besideOf(before, 'real:near-2026-12-24')?.id).toBe('real:cloudy')
    const after = realLayerChoices(aoi, helped, r)
    expect(smallPrints(after, r, 'cmp:fill:multidate').map((p) => p.label.replace(/\s/g, ' '))).toEqual(['Cloudy input', 'Multi‑date fill', '24 Dec 2026', '14 Dec 2026', 'Radar'])
    expect(firstLayer({ t_ref: '2026-12-24' })).toBe('real:clear')
    expect(firstLayer(null)).toBe('s1_false')
  })

  it('knows which images the multi-date fill was given, those of the same days apart from the older ones', () => {
    const given = { ...r, methods: [{ ...r.methods[0], refs: ['2024-02-01', '2018-02-01'], near: ['2026-12-24'] }, r.methods[1]] } as CompareResult
    expect(madeFrom(given)).toEqual({ near: ['2026-12-24'], far: ['2024-02-01', '2018-02-01'] })
    expect(madeFrom(r)).toEqual({ near: [], far: [] })
    const after = realLayerChoices(aoi, { ...pair, near: [{ t: '2026-12-24', hide: 0.01 }] }, given)
    expect(after.find((c) => c.id === 'date:2018-02-01')?.url).toBe('/api/web/layer/site/2018-02-01/s2_rgb.png')
    expect(besideOf(after, 'date:2018-02-01')?.id).toBe('cmp:fill:multidate') // what the fill took from it
    const prints = smallPrints(after, given, 'date:2018-02-01').map((p) => p.label.replace(/\s/g, ' '))
    expect(prints[prints.length - 1]).toBe('1 Feb 2018') // it joins the strip only while it is shown
    expect(smallPrints(after, given, 'cmp:cloud').some((p) => p.id.startsWith('date:'))).toBe(false)
  })

  it('claims no score, only what the fill expects', () => {
    expect(unscored(r)).toBe(true)
    expect(unscored(base)).toBe(false)
    expect(expectedClaim(r.methods)).toBe('The multi‑date fill expects to score about 27.8 dB here, give or take 2.5.')
    expect(expectedClaim(r.methods.slice(1))).toBe('These fills are not scored: no image is kept back to check them against.')
  })
})

describe('date gap wording', () => {
  it('says which way and how far, with a non-breaking space', () => {
    expect(fmtGap(-5)).toBe('5 days earlier')
    expect(fmtGap(1)).toBe('1 day later')
    expect(fmtGap(0)).toBe('same day')
    expect(fmtGap(null)).toBe('date gap unknown')
    expect(fmtGap(daysBetween('2024-06-26', '2024-06-16'))).toBe('10\u00a0days earlier')
    expect(daysBetween('2024-02-28', '2024-03-01')).toBe(2)
  })

  it('counts in months and years where days say little', () => {
    const far = (a: string, b: string) => fmtFar(daysBetween(a, b)).replace(/\u00a0/g, ' ')
    expect(far('2024-02-01', '2018-02-01')).toBe('6 years earlier')
    expect(far('2018-02-01', '2020-08-01')).toBe('2.5 years later')
    expect(far('2024-06-26', '2023-10-26')).toBe('8 months earlier')
    expect(far('2024-06-26', '2024-05-01')).toBe('56 days earlier')
    expect(fmtFar(0)).toBe('same day')
  })

  it('keeps the month of a date inside a sentence', () => {
    expect(uncapital('Cloudy image')).toBe('cloudy image')
    expect(uncapital('16\u00a0Jun\u00a02024')).toBe('16\u00a0Jun\u00a02024')
    expect(uncapital('')).toBe('')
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
    // three fills: the closest one, and how far the next is behind
    expect(fillClaim(rankByPsnr([method('baseline', 18.9), method('fusion', 19.4), method('multidate', 24.65)]), true)).toBe(
      'Multi‑date fill comes closest to the clear image, 5.25 dB ahead of Fusion fill.',
    )
  })
})
