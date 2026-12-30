import { describe, expect, it } from 'vitest'
import type { FusionEval } from './api'
import { kindOf, orderSeries, seriesColors, SLOTS } from './colors'
import { bboxKm, fmtCI, fmtKm2, fmtLat, fmtLon, fmtMost, fmtPct, fmtPp, fmtSigned, keepUnits, levelLabel, prettyAoi } from './format'
import { ciVerdict, contrastLabel, fillGains, runInputs } from './results'
import { buildHash, parseHash } from './router'

describe('format', () => {
  it('formats areas with digits by size', () => {
    expect(fmtKm2(0.0834)).toBe('0.083 km²')
    expect(fmtKm2(0.17)).toBe('0.17 km²')
    expect(fmtKm2(15.7381)).toBe('15.7 km²')
    expect(fmtKm2(0)).toBe('0.000 km²')
    expect(fmtKm2(null)).toBe('—')
  })
  it('formats coordinates like a telemetry readout', () => {
    expect(fmtLat(17.9412)).toBe('17.94°\u00a0N')
    expect(fmtLat(-3.5)).toBe('3.50°\u00a0S')
    expect(fmtLon(-0.1278, 3)).toBe('0.128°\u00a0W')
    expect(fmtLat(null)).toBe('—')
  })
  it('signs numbers with a real minus and no sign on zero', () => {
    expect(fmtSigned(0.408, 2, 'dB')).toBe('+0.41 dB')
    expect(fmtSigned(-0.018, 3)).toBe('−0.018')
    expect(fmtSigned(-0.0001, 2)).toBe('0.00')
    expect(fmtPp(0.031)).toBe('+3.1 pp')
    expect(fmtPct(0.253)).toBe('25%')
    expect(fmtCI([-0.075, 0.026], 3)).toBe('[−0.075, +0.026]')
  })
  it('prettifies AOI names, including custom coordinate sites', () => {
    expect(prettyAoi('telangana_rural')).toBe('Telangana Rural')
    expect(prettyAoi('dubai_islands_v2')).toBe('Dubai Islands')
    expect(prettyAoi('custom_18p6600_81p2000')).toBe('Site 18.66°\u00a0N 81.20°\u00a0E')
    expect(levelLabel('headline_25')).toBe('25% cloud')
  })
  it('measures a bounding box in km', () => {
    const [ew, ns] = bboxKm([17.0, 79.0, 17.04, 79.04])!
    expect(ew).toBeGreaterThan(4.1)
    expect(ew).toBeLessThan(4.35)
    expect(ns).toBeCloseTo(4.42, 1)
  })
})

describe('a share that is nearly all or nearly nothing', () => {
  it('is not rounded to all or nothing', () => {
    expect([1, 0.997, 0.994, 0.5, 0.005, 0.003, 0, null].map(fmtMost)).toEqual(['100%', 'over 99%', '99%', '50%', '1%', 'under 1%', '0%', '—'])
  })
})

describe('a number and its unit', () => {
  it('stay on one line, and nothing else is bound', () => {
    expect(keepUnits('It comes 3.07 dB closer on 22 of 24 scenes, 0.66 mIoU, 3.4 × 2.5 km, in 12 s.')).toBe(
      'It comes 3.07\u00a0dB closer on 22 of 24 scenes, 0.66\u00a0mIoU, 3.4 × 2.5\u00a0km, in 12\u00a0s.',
    )
    expect(keepUnits('24 sites, 3 scenes')).toBe('24 sites, 3 scenes')
    expect(keepUnits('by −0.82 dB [−1.77, −0.25] (real), then 0.38 [0.15, 0.64].')).toBe('by −0.82\u00a0dB [−1.77,\u00a0−0.25] (real), then 0.38 [0.15,\u00a00.64].')
  })
})

describe('router', () => {
  it('round-trips pages and params', () => {
    const h = buildHash('explorer', { aoi: 'telangana_rural', date: '2020-02-01', empty: '' })
    expect(h).toBe('#/explorer?aoi=telangana_rural&date=2020-02-01')
    expect(parseHash(h)).toEqual({ page: 'explorer', params: { aoi: 'telangana_rural', date: '2020-02-01' } })
    expect(parseHash('#/nonsense')).toEqual({ page: 'overview', params: {} })
    expect(parseHash('#/evaluation')).toEqual({ page: 'results', params: {} }) // its name in the menu
    expect(buildHash('overview')).toBe('#/')
  })
})

describe('colors', () => {
  it('keeps one colour per method and never paints a second fusion run in the Gaussian colour', () => {
    const c = seriesColors(['gaussian', 'fusion:e01', 'fusion:e02', 'nofill', 'true'], 'dark')
    expect(c.gaussian).toBe(SLOTS.dark[1])
    expect(c['fusion:e01']).toBe(SLOTS.dark[0])
    expect(c['fusion:e02']).toBe(SLOTS.dark[4])
    expect(c.nofill).toBe(SLOTS.dark[2])
    expect(new Set(Object.values(c)).size).toBe(5)
  })
  it('orders series reference, no fill, Gaussian, fusion, mean', () => {
    const names = ['mean', 'fusion:a', 'gaussian', 'true', 'nofill']
    expect(orderSeries(names, (x) => x)).toEqual(['true', 'nofill', 'gaussian', 'fusion:a', 'mean'])
    expect(kindOf('cloud_masked_sar_fallback')).toBe('cloud_aware')
  })
  it('refuses more than five runs in one chart', () => {
    expect(() => seriesColors(['a', 'b', 'c', 'd', 'e', 'f'], 'light')).toThrow()
  })
})

const ev = (run: string, mean: number, lo: number, config: Record<string, unknown> = {}): FusionEval => ({
  file: `eval_${run}_val.json`,
  run,
  ckpt: run,
  split: 'val',
  n_scenes: 24,
  config,
  levels: {
    headline_25: {
      overall: {},
      gain: { psnr: { mean, ci95: [lo, mean + 0.2], aoi_ci95: null, p_scene: 0, p_aoi: 0, n_scenes: 24, n_aois: 6, scenes_with_gain: 20 } },
      downstream: {},
      downstream_iou: {},
      downstream_gain: null,
      by_class: {},
      by_aoi: {},
    },
  },
})

describe('results selectors', () => {
  const evals = [
    ev('e01_crcdnet_v2', 0.41, 0.21),
    ev('e04_unet_d3', 0.54, 0.31),
    ev('p2_unet_nosar_s0', 0.08, -0.06, { use_sar: false, use_optical: true }),
    ev('e03_unet_d4_nosar', 0.15, 0.08),
    ev('p2_unet_saronly_s0', -3.3, -4.9, { use_sar: true, use_optical: false }),
  ]
  it('sorts gains and splits runs by their inputs', () => {
    expect(fillGains(evals).map((g) => g.run)[0]).toBe('e04_unet_d3')
    expect(runInputs(evals[3])).toBe('optical only')
    expect(runInputs(evals[4])).toBe('sar only')
  })
  it('reads a CI as better / worse / no difference', () => {
    expect(ciVerdict([0.1, 0.3])).toBe('better')
    expect(ciVerdict([-0.3, -0.1])).toBe('worse')
    expect(ciVerdict([-0.07, 0.03])).toBe('no difference')
    expect(contrastLabel('nofill vs fusion:e01_crcdnet_v2 | trained:classifier_dw')).toBe('No fill − Fill by CRCD‑Net v2, P1')
  })
})
