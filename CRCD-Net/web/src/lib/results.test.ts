import { describe, expect, it } from 'vitest'
import type { Benchmark, FusionEval } from './api'
import {
  benchmarkSummary,
  contrastReading,
  fillGainOf,
  fillGains,
  finalFillSeeds,
  isP1Run,
  keyRuns,
  landcoverAnswer,
  pColumn,
  pipelineLabel,
  primaryBenchmark,
  radarAblation,
  runLabel,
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

  it('picks the key runs: the final fill (every seed), the benchmark fills, and each ablation with its twin', () => {
    const key = keyRuns(evals, {
      fill: 'fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt',
      benchFusion: ['p2_crcdnet_s0', 'p2_unet_full_s0', null],
    })
    expect([...key].sort()).toEqual(
      [
        'E_p2_crcdnet_s0',
        'E_p2_unet_full_s0',
        'E_p2_unet_nosar_s0',
        'E_p2_unet_saronly_s0',
        'e02_unet_d4',
        'e03_unet_d4_nosar',
        'r2_d5_w64_early__l1_ssim__refine_s0',
        'r2_d5_w64_early__l1_ssim__refine_s1',
      ].sort(),
    )
    expect(key.has('r2_d5_w64_early__l1_ssim_sam_s0')).toBe(false)
    expect(key.has('E_p2_unet_d2_s0')).toBe(false)
  })

  it('finds the final fill and the radar ablation pair, rescored runs first', () => {
    const gains = fillGains(evals)
    expect(fillGainOf(gains, 'fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt')?.mean).toBe(0.67)
    expect(fillGainOf(gains, null)).toBeNull()
    const pair = radarAblation(gains, evals)
    expect(pair?.withSar.run).toBe('E_p2_unet_full_s0')
    expect(pair?.noSar.run).toBe('E_p2_unet_nosar_s0')
    expect(isP1Run('e03_unet_d4_nosar')).toBe(true)
    expect(isP1Run('E_p2_unet_full_s0')).toBe(false)
  })

  it('leads with the benchmark scored by the app classifier and labels the dev run as superseded', () => {
    const dev = bench('dev_p1', ['e01_crcdnet_v2', 'e02_unet_d4'], ['classifier_dw'])
    const p2 = bench('p2', ['p2_crcdnet_s0', 'p2_unet_full_s0'], ['c01_p2_saropt_s0'])
    expect(primaryBenchmark([dev, p2], 'semantics/weights/exp/c01_p2_saropt_s0.pt')?.name).toBe('p2')
    expect(primaryBenchmark([dev, p2])?.name).toBe('p2')
    expect(benchmarkSummary(dev, p2)).toBe('Dev run (dev_p1): P1 checkpoints and a classifier chosen on validation; superseded by p2')
    const lc = landcoverAnswer(p2, 'headline_25')
    expect(lc?.fusion).toBe('p2_crcdnet')
    expect(lc?.vsGaussian?.diff).toBe(0.049)
    expect(lc?.noFill?.diff).toBe(0.035)
    expect(landcoverAnswer(p2, 'high_60')).toBeNull()
  })
})

describe('names on the evaluation page', () => {
  const final = 'fusion/weights/stageA/r2_d5_w64_early__l1_ssim__refine_s0.pt'

  it("calls the study's model the final fill and drops the rescore note from the others", () => {
    expect(runLabel('r2_d5_w64_early__l1_ssim__refine_s1', final)).toBe('Final fill, seed 1')
    expect(runLabel('r2_d5_w64_early__l1_ssim_s1', final)).toBe('D5 W64 early, L1+SSIM, seed 1')
    expect(runLabel('E_p2_unet_nosar_s0', final)).toBe('UNet, no SAR, seed 0')
    expect(runLabel('e02_unet_d4', final)).toBe('UNet, depth 4 (P1)')
    expect(runLabel('r2_d5_w64_early__l1_ssim__refine_s1', null)).toBe('D5 W64 early, L1+SSIM, refine, seed 1')
    expect(finalFillSeeds(evals.map((e) => e.run), final)).toBe(2)
    expect(finalFillSeeds(evals.map((e) => e.run), null)).toBe(0)
  })

  it('names the benchmark fills in words', () => {
    expect(pipelineLabel('fusion:p2_crcdnet')).toBe('Fusion fill (CRCDNet)')
    expect(pipelineLabel('fusion:e01_crcdnet_v2')).toBe('Fusion fill (CRCDNet v2, P1)')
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
