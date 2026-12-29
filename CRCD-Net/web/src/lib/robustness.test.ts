import { describe, expect, it } from 'vitest'
import type { ProgramM, RobustRow, Robustness } from './api'
import { carriesSummary, claimText, loroSeedText, mCellText, programMLead, robustnessReadings, spanText, verdictText } from './results'

const row = (group: RobustRow['group'], seed: number, value: number | null, verdict: string | null, extra: Partial<RobustRow> = {}): RobustRow => ({
  group,
  seed,
  value,
  ci: verdict ? [value! - 0.3, value! + 0.3] : null,
  verdict,
  n_scenes: group === 'loro' ? 115 : 24,
  n_clusters: group === 'loro' ? 6 : 6,
  cluster: group === 'loro' ? 'region' : verdict ? 'aoi' : null,
  source: 'logs/x.json',
  ...extra,
})

const rb = (over: Partial<Robustness> = {}): Robustness => ({
  rows: [
    row('val', 1, 0.716, 'real'),
    row('val', 0, 0.668, 'real'),
    row('val', 2, 0.676, 'real'),
    row('real', 0, 0.713, 'real'),
    row('real', 1, 0.656, 'real'),
    row('real', 2, 0.723, 'real'),
    row('loro', 0, 0.19, 'suggestive'),
    row('loro', 1, 0.166, 'noise'),
    row('loro', 2, 0.295, 'suggestive'),
    row('sar_missing', 0, -0.152, null, {
      drop: { value: -0.82, ci: [-1.77, -0.25], verdict: 'real', n_scenes: 24, n_clusters: 6 },
    }),
  ],
  groups: { val: 'v', real: 'r', loro: 'l', sar_missing: 's' },
  lolo: {
    source: 'logs/postP5/lolo_gap.json',
    seed_counts: { full: 3, loro: 3, lolo: 3 },
    n_scenes: 38,
    loro_minus_lolo: { value: 0.167, ci: [-0.025, 0.357], verdict: 'noise', n_scenes: 26, n_clusters: 7 },
    full_minus_lolo: { value: 0.381, ci: [0.154, 0.645], verdict: 'real', n_scenes: 26, n_clusters: 7 },
    full_minus_loro: { value: 0.214, ci: [0.102, 0.339], verdict: 'real', n_scenes: 26, n_clusters: 7 },
  },
  errors: [],
  missing: [],
  metric: 'PSNR',
  note: '',
  ...over,
})

describe('Fig. 3 readings come from the saved numbers', () => {
  it('spans, verdicts and claims', () => {
    expect(spanText([{ value: 0.716 }, { value: 0.668 }, { value: null }])).toBe('+0.67 to +0.72 dB')
    expect(spanText([{ value: -0.152 }])).toBe('−0.15 dB')
    expect(spanText([])).toBeNull()
    expect(verdictText(rb().rows.filter((r) => r.group === 'real'))).toBe('real for all 3 seeds')
    expect(verdictText(rb().rows.filter((r) => r.group === 'loro'))).toBe('suggestive / noise / suggestive for seeds 0 / 1 / 2')
    expect(verdictText([row('sar_missing', 0, -0.15, null)])).toBeNull()
    expect(claimText(rb().lolo!.full_minus_lolo)).toBe('+0.38 dB [+0.15, +0.65] (real)')
    expect(claimText({ value: null, ci: null, verdict: null, n_scenes: null, n_clusters: null })).toBeNull()
  })

  it('one sentence per check, in order, with the numbers as saved', () => {
    const r = robustnessReadings(rb())
    expect(r.map((x) => x.id)).toEqual(['real', 'loro', 'lolo', 'sar_missing'])
    expect(r[0].text).toContain('+0.66 to +0.72 dB (real for all 3 seeds)')
    expect(r[0].text).toContain('+0.67 to +0.72 dB')
    expect(r[1].text).toContain('smaller than on validation, and not established for any seed')
    expect(r[2].text).toMatch(/^Leaving out the landscape type cannot be told apart/)
    expect(r[2].text).toContain('Seeds: full 3, LORO 3, LOLO 3.')
    expect(r[3].text).toContain('moves −0.82 dB [−1.77, −0.25] (real)')
    expect(r[3].text).toContain('0.15 dB below the Gaussian fill')
    expect(r[3].text).toContain('The gain needs the radar.')
  })

  it('follows the verdicts instead of fixed wording', () => {
    const d = rb()
    d.rows = d.rows.map((x) => (x.group === 'loro' && x.seed === 2 ? { ...x, value: 0.9, verdict: 'real' } : x))
    d.lolo = { ...d.lolo!, loro_minus_lolo: { ...d.lolo!.loro_minus_lolo!, value: 0.3, verdict: 'real' } }
    d.rows = d.rows.map((x) => (x.group === 'sar_missing' ? { ...x, value: 0.29, drop: undefined } : x))
    const r = robustnessReadings(d)
    expect(r[1].text).not.toContain('not established')
    expect(r[1].text).not.toContain('smaller than on validation')
    expect(r[2].text).toMatch(/^Leaving out the landscape type costs more/)
    expect(r[3].text).toContain('0.29 dB above')
    expect(r[3].text).not.toContain('needs the radar')
  })

  it('radar missing over several seeds reads their intervals and verdicts', () => {
    const d = rb()
    d.rows = d.rows.filter((x) => x.group !== 'sar_missing')
    d.rows.push(
      row('sar_missing', 0, -0.152, 'noise', { ci: [-0.59, 0.21], drop: { value: -0.82, ci: [-1.77, -0.25], verdict: 'real', n_scenes: 24, n_clusters: 6 } }),
      row('sar_missing', 1, 0.05, 'noise', { ci: [-0.3, 0.4] }),
    )
    const t = robustnessReadings(d).find((x) => x.id === 'sar_missing')!.text
    expect(t).toContain('ends −0.15 to +0.05 dB against the Gaussian fill (noise for both seeds)')
    expect(t).toContain('with radar (seed 0) and')
    expect(t).toContain('The gain needs the radar.')
    d.rows = d.rows.map((x) => (x.group === 'sar_missing' && x.seed === 1 ? { ...x, value: 0.3, verdict: 'real' } : x))
    expect(robustnessReadings(d).find((x) => x.id === 'sar_missing')!.text).not.toContain('needs the radar')
  })

  it("Home's line on how far the gain carries", () => {
    expect(carriesSummary(rb())).toBe(
      'On 24 real cloudy scenes, checked against a clear date nearby, the gain holds: +0.66 to +0.72 dB (real for all 3 seeds). ' +
        'In a region the model never trained on it is +0.17 to +0.29 dB (suggestive / noise / suggestive for seeds 0 / 1 / 2), smaller and not established.',
    )
    expect(carriesSummary(rb({ rows: [] }))).toBeNull()
    expect(carriesSummary(null)).toBeNull()
  })

  it('a check with no data has no sentence', () => {
    const r = robustnessReadings(rb({ rows: rb().rows.filter((x) => x.group === 'val'), lolo: null }))
    expect(r).toEqual([])
  })
})

describe('program M on the Evaluation page reads the saved decision', () => {
  const cell = (seed: number, value: number, verdict: string) => ({ seed, value, ci: [value - 0.1, value + 0.1] as [number, number], verdict, source: 'f' })
  const pm = (loro: ProgramM['loro']): ProgramM => ({
    candidates: [
      { id: 'm1_long3k', recipe: '3000 iterations', flags: null, qualifies: true, reasons: [], winner: false, val: [cell(0, 0.13, 'real')], real: [], radar: [] },
      { id: 'm3_long3k_sardrop', recipe: '3000 iterations, radar dropout 0.2', flags: null, qualifies: true, reasons: [], winner: true, val: [], real: [], radar: [] },
    ],
    winner: 'm3_long3k_sardrop',
    loro,
    source: 'logs/postP5/m_decision.json',
    errors: [],
    missing: [],
  })
  const lo = (seeds: number[], status: 'pending' | 'interim' | 'decided', kept: boolean | null) => ({
    seeds: seeds.map((v, i) => ({ ...cell(i, v, 'noise'), gain_vs_gaussian: null, n_scenes: 115 })),
    mean: seeds.length ? seeds.reduce((a, b) => a + b, 0) / seeds.length : null,
    status,
    mid: 0.1,
    kept,
    rule: 'r',
  })

  it('cells and the lead line follow the LORO status', () => {
    expect(mCellText(cell(0, 0.174, 'real'))).toBe('+0.17 [+0.07, +0.27] real')
    expect(mCellText(undefined)).toBe('—')
    expect(mCellText({ seed: 0, value: 0.0175, ci: [-0.0043, 0.0262], verdict: 'suggestive', source: 'f' }, 3)).toBe('+0.018 [−0.004, +0.026] suggestive')
    expect(programMLead(pm(lo([], 'pending', null)))).toContain('is still running; until it is decided, the Stage A model stays the default')
    expect(programMLead(pm(lo([-0.02], 'interim', null)))).toContain('First LORO reading, candidate − Stage A recipe: seed 0 −0.02')
    expect(programMLead(pm(lo([-0.02, 0.04], 'decided', true)))).toContain('mean +0.01 dB, within the 0.10 dB tolerance, so it meets the keep rule')
    expect(programMLead(pm(lo([-0.2, -0.1], 'decided', false)))).toContain('below −0.10 dB: not kept')
    expect(programMLead({ ...pm(null), winner: null, candidates: pm(null).candidates.map((c) => ({ ...c, winner: false })) })).toContain('No candidate met the rule')
    expect(programMLead(null)).toBeNull()
  })
})

describe('loroSeedText', () => {
  const x = { seed: 0, value: 0.1255, ci: [-0.0787, 0.387] as [number, number], verdict: 'suggestive', source: 'f',
    gain_vs_gaussian: 0.343, n_scenes: 115, n_baseline_seeds: 3 }
  it('adds the region fields only when the file has them', () => {
    expect(loroSeedText(x)).toBe('seed 0 +0.13 [−0.08, +0.39] suggestive dB')
    expect(loroSeedText({ ...x, seed: 2, after: true })).toBe('seed 2* +0.13 [−0.08, +0.39] suggestive dB') // trained after the decision
    expect(loroSeedText({ ...x, n_regions: 6, regions_ahead: 3, without_top: { region: 'northwest', value: 0.0201 } }))
      .toBe('seed 0 +0.13 [−0.08, +0.39] suggestive dB (ahead in 3 of 6 held‑out regions; +0.02 without northwest)')
    expect(loroSeedText({ ...x, n_regions: 6, regions_ahead: 2, without_top: { region: 'tn_coast', value: -0.2 } }))
      .toBe('seed 0 +0.13 [−0.08, +0.39] suggestive dB (ahead in 2 of 6 held‑out regions; −0.20 without tn coast)')
    expect(loroSeedText({ ...x, n_regions: 6, regions_ahead: 3, without_top: null })).toContain('(ahead in 3 of 6 held‑out regions)')
  })
})
