import { describe, expect, it } from 'vitest'
import type { Benchmark, FusionEval, ResultsPayload, Robustness } from './api'
import {
  benchmarkSummary,
  borderNote,
  contrastReading,
  fillAnswer,
  fillGains,
  isP1Run,
  landcoverAnswer,
  landcoverClaim,
  levelNote,
  type MapRun,
  mapRuns,
  pColumn,
  pipelineLabel,
  primaryBenchmark,
  radarAblation,
  radarAnswer,
  type RunGain,
  runLabel,
  searchStory,
  storyGrid,
} from './results'

const ev = (run: string, mean: number): FusionEval => ({
  file: `eval_${run}_val.json`,
  run,
  ckpt: run,
  split: 'val',
  n_scenes: 24,
  config: {},
  levels: {
    headline_25: {
      overall: {},
      gain: { psnr: { mean, ci95: [mean - 0.2, mean + 0.2], aoi_ci95: null, p_scene: 0, p_aoi: 0, n_scenes: 24, n_aois: 6, scenes_with_gain: 20 } },
      downstream: {},
      downstream_iou: {},
      downstream_gain: null,
      by_class: {},
      by_aoi: {},
    },
  },
})

const evals = [
  ev('E_p2_crcdnet_s0', 0.3),
  ev('E_p2_unet_full_s0', 0.38),
  ev('E_p2_unet_nosar_s0', 0.08),
  ev('E_p2_unet_saronly_s0', -3.29),
  ev('E_p2_unet_d2_s0', 0.44),
  ev('e02_unet_d4', 0.48),
  ev('e03_unet_d4_nosar', 0.15),
  ev('e04_unet_d3', 0.54),
  ev('r2_d5_w64_early__l1_ssim__refine_s0', 0.67),
  ev('r2_d5_w64_early__l1_ssim__refine_s1', 0.72),
  ev('r2_d5_w64_early__l1_ssim_sam_s0', 0.73),
]

const bench = (name: string, fusion: string[], classifiers: string[]): Benchmark => ({
  file: `landcover_benchmark_${name}_val.json`,
  name,
  kind: 'landcover',
  split: 'val',
  fusion,
  classifiers,
  n_scenes: 96,
  levels: {
    headline_25: {
      ref: null,
      rows: [
        { key: 'true | rule', pipeline: 'true', classifier: 'rule', hidden: 0.57, hidden_std: null, hidden_ci95: null, whole: 0.57, n: 1, iou: null },
        { key: `fusion:x | trained:c`, pipeline: 'fusion:p2_crcdnet', classifier: 'trained:c', hidden: 0.41, hidden_std: null, hidden_ci95: null, whole: 0.53, n: 4, iou: null },
      ],
      contrasts: [
        { name: 'nofill vs gaussian | trained:c', diff: 0.084, ci95: [0.018, 0.152], aoi_ci95: null, p: null, p_le_0: 0.0045, p_adj: null, verdict: null },
        { name: 'nofill vs fusion:p2_crcdnet | trained:c', diff: 0.035, ci95: [-0.019, 0.084], aoi_ci95: null, p: null, p_le_0: 0.1, p_adj: null, verdict: null },
        { name: 'fusion:p2_crcdnet vs gaussian | rule', diff: 0.008, ci95: [0.0, 0.017], aoi_ci95: null, p: null, p_le_0: 0.02, p_adj: null, verdict: null },
        { name: 'fusion:p2_crcdnet vs gaussian | trained:c', diff: 0.049, ci95: [0.026, 0.08], aoi_ci95: null, p: null, p_le_0: 0, p_adj: null, verdict: null },
      ],
    },
  },
})

describe('evaluation page selectors', () => {
  it('reads a contrast by the interval it used, and keeps a saved site-level verdict', () => {
    expect(contrastReading({ verdict: null, ci95: [0.018, 0.152] })).toBe('A higher (scene interval)')
    expect(contrastReading({ verdict: null, ci95: [-0.3, -0.1] })).toBe('B higher (scene interval)')
    expect(contrastReading({ verdict: null, ci95: [-0.019, 0.084] })).toBe('interval includes 0')
    expect(contrastReading({ verdict: 'suggestive', ci95: [0.018, 0.152] })).toBe('suggestive')
    expect(contrastReading({ verdict: null, ci95: null })).toBe('—')
  })

  it('finds the radar ablation pair, rescored runs first', () => {
    const gains = fillGains(evals)
    const pair = radarAblation(gains, evals)
    expect(pair?.withSar.run).toBe('E_p2_unet_full_s0')
    expect(pair?.noSar.run).toBe('E_p2_unet_nosar_s0')
    expect(isP1Run('e03_unet_d4_nosar')).toBe(true)
    expect(isP1Run('E_p2_unet_full_s0')).toBe(false)
  })

  it("leads with the benchmark scored by the study's classifier, any training run of it, and labels the dev run as superseded", () => {
    const dev = bench('dev_p1', ['e01_crcdnet_v2', 'e02_unet_d4'], ['classifier_dw'])
    const p2 = bench('p2', ['p2_crcdnet_s0', 'p2_unet_full_s0'], ['c01_p2_saropt_s0'])
    expect(primaryBenchmark([p2, dev], 'c01_p2_saropt')?.name).toBe('p2')
    expect(primaryBenchmark([p2, dev], 'classifier_dw')?.name).toBe('dev_p1')
    expect(primaryBenchmark([dev, p2])?.name).toBe('p2')
    expect(benchmarkSummary(dev, p2)).toBe('early runs, with a classifier chosen on validation; replaced by the test above')
    expect(benchmarkSummary(p2, p2)).toBe('file p2')
    const lc = landcoverAnswer(p2, 'headline_25')
    expect(lc?.fusion).toBe('p2_crcdnet')
    expect(lc?.vsGaussian?.diff).toBe(0.049)
    expect(lc?.noFill?.diff).toBe(0.035)
    expect(landcoverAnswer(p2, 'high_60')).toBeNull()
  })
})

describe('names on the evaluation page', () => {
  const final = 'fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt'

  it("calls the study's model the study's fill and drops the rescore note from the others", () => {
    expect(runLabel('r2_d5_w64_early__l1_ssim__refine_s1', final)).toBe('The study’s fill, seed 1')
    expect(runLabel('r2_d5_w64_early__l1_ssim_s1', final)).toBe('Depth 5, width 64, early fusion, L1 + SSIM, seed 1')
    expect(runLabel('E_p2_unet_nosar_s0', final)).toBe('U‑Net, no radar, seed 0')
    expect(runLabel('e02_unet_d4', final)).toBe('U‑Net, depth 4 (P1)')
    expect(runLabel('r2_d5_w64_early__l1_ssim__refine_s1', null)).toBe('Depth 5, width 64, early fusion, L1 + SSIM, refine head, seed 1')
  })

  it('names the benchmark fills in words', () => {
    expect(pipelineLabel('fusion:p2_crcdnet')).toBe('Fill by CRCD‑Net')
    expect(pipelineLabel('fusion:e01_crcdnet_v2')).toBe('Fill by CRCD‑Net v2, P1')
    expect(pipelineLabel('gaussian')).toBe('Gaussian fill')
  })

  it('heads the p column with the one quantity it holds, or lets each row name its own', () => {
    const one = { p: null, p_adj: null, p_le_0: 0.02 }
    const two = { p: 0.04, p_adj: null, p_le_0: null }
    expect(pColumn([one, one])).toEqual({ head: 'P(A − B ≤ 0)', mixed: false })
    expect(pColumn([two])).toEqual({ head: 'p', mixed: false })
    expect(pColumn([one, two])).toEqual({ head: 'p', mixed: true })
    expect(pColumn([])).toEqual({ head: 'p', mixed: false })
  })
})

describe('the sentence over the gain chart', () => {
  const g = (mean: number, lo: number, hi: number): RunGain => ({ run: 'r', file: 'f', mean, ci95: [lo, hi], aoi_ci95: [lo, hi], p_scene: 0, p_aoi: 0, n_scenes: 24, n_aois: 6, scenes_with_gain: 20 })

  it('claims a win only when every training run’s interval is clear of zero', () => {
    expect(fillAnswer([g(0.668, 0.32, 1.23), g(0.716, 0.39, 1.21)], '25% cloud', 'dB', 2)).toBe('At 25% cloud the study’s fill beats the Gaussian fill by 0.67 to 0.72 dB, in all 2 training runs.')
    expect(fillAnswer([g(0.4, 0.1, 0.7), g(0.2, -0.1, 0.5)], '60% cloud', 'dB', 2)).toBe(
      'At 60% cloud the study’s fill gains +0.20 to +0.40 dB on the Gaussian fill, but the interval of 1 of 2 training runs reaches zero.',
    )
    expect(fillAnswer([g(-0.3, -0.5, -0.1)], '10% cloud', 'dB', 2)).toBe('At 10% cloud the study’s fill does not beat the Gaussian fill: −0.30 dB.')
    expect(fillAnswer([], '25% cloud', 'dB', 2)).toBeNull()
  })

  it('says what the empty borders are worth, only where every run loses at least 0.1 dB to them', () => {
    const at = (pairs: [number, number][]) =>
      ({ frame: { high_60: pairs.map(([a, b], seed) => ({ seed, as_scored: { value: a, ci: null, verdict: 'real' }, no_data: { value: b, ci: null, verdict: 'real' }, source: 'x' })) } }) as unknown as Robustness
    expect(borderNote(at([[0.84, 0.63], [0.9, 0.67], [0.78, 0.67]]), 'high_60')).toBe(
      'Part of this comes from the empty borders of the exported scenes: with the borders marked as missing data the gain is 0.63 to 0.67 dB.',
    )
    expect(borderNote(at([[0.67, 0.68], [0.72, 0.66], [0.68, 0.66]]), 'high_60')).toBeNull()
    expect(borderNote(at([[0.84, 0.63]]), 'low_10')).toBeNull()
    expect(borderNote(null, 'high_60')).toBeNull()
  })

  it('says what a cloud level really hides', () => {
    const run = (hidden?: number | null) => ({ ...ev('a', 0.5), levels: { headline_25: { ...ev('a', 0.5).levels.headline_25, hidden } } })
    expect(levelNote([run(), run(0.3004)], 'headline_25')).toBe('The cloud cover is a minimum: at 25% the drawn clouds hide 30% of a scene on average.')
    expect(levelNote([run(null), run()], 'headline_25')).toBeNull()
    expect(levelNote([run(0.3)], 'low_10')).toBeNull()
  })

  it('reads the site-level interval, not the narrower one over scenes', () => {
    expect(fillAnswer([{ ...g(0.3, 0.1, 0.5), aoi_ci95: [-0.1, 0.7] }], '25% cloud', 'dB', 2)).toContain('its interval reaches zero')
  })

  it('says what radar is worth, and when the run without it shows no clear gain', () => {
    expect(radarAnswer({ withSar: g(0.38, 0.15, 0.74), noSar: g(0.08, -0.06, 0.3) }, 'dB', 2)).toBe('A plain U‑Net gains +0.38 dB with radar and +0.08 dB without it, which is no clear gain.')
    expect(radarAnswer({ withSar: g(0.38, 0.15, 0.74), noSar: g(0.2, 0.1, 0.3) }, 'dB', 2)).toBe('A plain U‑Net gains +0.38 dB with radar and +0.20 dB without it.')
    expect(radarAnswer(null, 'dB', 2)).toBeNull()
  })
})

describe('the sentence over the land-cover chart', () => {
  const m = (seed: number, gain: number, ci95: [number, number], fill: number, noFill: number): MapRun => ({ run: `r_s${seed}`, seed, fill, gaussian: fill - gain, noFill, gain, ci95 })

  it('holds the gain over the Gaussian fill next to leaving the gap open', () => {
    expect(landcoverClaim([m(0, 0.052, [0.02, 0.09], 0.41, 0.441), m(1, 0.064, [0.03, 0.11], 0.422, 0.441)])).toBe(
      'The study’s fill gives a better land‑cover map than a Gaussian fill, by 0.05 to 0.06 mIoU, but no better than leaving the gap open.',
    )
    expect(landcoverClaim([m(0, 0.052, [0.02, 0.09], 0.46, 0.441)])).toBe('The study’s fill gives a better land‑cover map than a Gaussian fill, by 0.05 mIoU, and a better one than leaving the gap open.')
    expect(landcoverClaim([m(0, 0.052, [0.02, 0.09], 0.46, 0.441), m(1, 0.05, [0.01, 0.09], 0.43, 0.441)])).toContain('Against leaving the gap open, the training runs disagree.')
  })

  it('does not call a lead clear when an interval reaches zero', () => {
    expect(landcoverClaim([m(0, 0.05, [-0.01, 0.09], 0.41, 0.441), m(1, 0.06, [0.02, 0.1], 0.42, 0.441)])).toMatch(/leads a Gaussian fill .* though not clearly in every training run/)
    expect(landcoverClaim([m(0, -0.01, [-0.05, 0.03], 0.41, 0.441)])).toContain('does not clearly give a better land‑cover map')
    expect(landcoverClaim([])).toBeNull()
  })

  it('reads the study’s own runs, in seed order', () => {
    const e = ev('r2_x_s1', 0.7)
    e.levels.headline_25.downstream = { model: 0.422, gaussian_fill: 0.358, cloud_masked_sar_fallback: 0.441 }
    e.levels.headline_25.downstream_gain = { mean: 0.064, ci95: [0.03, 0.11], p_le_0: 0 }
    const first = { ...e, run: 'r2_x_s0' }
    const other = { ...e, run: 'p2_unet_full_s0' }
    const runs = mapRuns([e, first, other], 'headline_25', (r) => r.startsWith('r2_x'))
    expect(runs.map((r) => r.seed)).toEqual([0, 1])
    expect(runs[0]).toMatchObject({ fill: 0.422, gaussian: 0.358, noFill: 0.441, gain: 0.064 })
    expect(mapRuns([e], 'high_60', () => true)).toEqual([])
  })
})

describe('the folds of the Evaluation page', () => {
  it('tells how the search narrowed down from its own decision files', () => {
    expect(
      searchStory({
        promote1: { n_rung0: 24, promoted: ['a', 'b', 'c'] },
        promote_loss: { top_archs: ['a', 'b'] },
        promote2: { runs: ['r2_a_s0', 'r2_a_s1', 'r2_b_s0', 'r2_b_s1'] },
      }),
    ).toBe('24 networks were tried briefly, the best 3 trained longer, 2 of those were tried with other losses, and 2 finalists were trained in full with 2 seeds each.')
    // a run whose summary came in after the decision still counts as tried
    const runs = [{ name: 'r0_a' }, { name: 'r0_b' }, { name: 'r0_c' }, { name: 'r1_a' }]
    expect(searchStory({ promote1: { n_rung0: 2, promoted: ['r0_a'] } }, runs)).toBe('3 networks were tried briefly, the best 1 trained longer.')
    expect(searchStory({})).toBeNull()
    expect(searchStory(null)).toBeNull()
  })

  it('lays the known changes out as classifier runs against sites', () => {
    const files = [
      { file: 'a.json', name: 'a', ckpt: 'c01_s0', stories: [{ aoi: 'dubai', pass: true }, { aoi: 'mandya', pass: false }] },
      { file: 'b.json', name: 'b', ckpt: null, stories: [{ aoi: 'mandya', pass: true }] },
    ] as unknown as ResultsPayload['stories']
    const g = storyGrid(files)
    expect(g.sites.map((s) => s.aoi)).toEqual(['dubai', 'mandya'])
    expect(g.rows.map((r) => r.run)).toEqual(['c01_s0', 'b'])
    expect(g.rows[1].cells.map((c) => c?.pass ?? null)).toEqual([null, true])
  })
})
