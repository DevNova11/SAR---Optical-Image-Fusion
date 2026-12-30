import { describe, expect, it } from 'vitest'
import type { DrawnGain, FusionEval, Multidate, ProgramM, RobustRow, Robustness } from './api'
import { claimText, homeFindings, homeRows, laterFillStory, mCellText, regionSpread, robustnessClaim, robustnessReadings, spanText, verdictText, whyTurnedDown, withVerdictIntervals } from './results'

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

describe('the harder checks read the saved numbers', () => {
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

  it('says beside the chart only what the chart cannot show', () => {
    const r = robustnessReadings(rb())
    expect(r.map((x) => x.id)).toEqual(['real', 'lolo', 'sar_missing'])
    expect(r[0].text).toContain('compared with the nearest clear date')
    expect(r[1].text).toBe('Leaving a landscape type out of training costs 0.38 dB [0.15, 0.65] (real), leaving out the region 0.21 dB [0.10, 0.34] (real). The two cannot be told apart.')
    expect(r[2].text).toBe('Against its own score with radar, the fill moves by −0.82 dB [−1.77, −0.25] (real).')
  })

  it('keeps the signs of a cost that may be a gain', () => {
    const d = rb()
    d.lolo = { ...d.lolo!, full_minus_loro: { ...d.lolo!.full_minus_loro!, value: 0.1, ci: [-0.05, 0.3], verdict: 'noise' } }
    expect(robustnessReadings(d)[1].text).toContain('leaving out the region +0.10 dB [−0.05, +0.30] (noise).')
  })

  it('tells the two costs apart only when the test between them does', () => {
    const d = rb()
    d.lolo = { ...d.lolo!, loro_minus_lolo: { ...d.lolo!.loro_minus_lolo!, value: 0.3, verdict: 'real' } }
    const text = robustnessReadings(d).find((x) => x.id === 'lolo')!.text
    expect(text).toContain('Between the two: +0.30 dB')
    expect(text).not.toContain('cannot be told apart')
  })

  it('sums the chart up by the saved verdicts, never by the size of a gain', () => {
    expect(robustnessClaim(rb())).toBe('The gain holds under real clouds. In regions the model never trained on it is not established, and without radar it is gone.')
    const d = rb()
    d.rows = d.rows.map((x) => (x.group === 'loro' && x.seed === 2 ? { ...x, verdict: 'real' } : x.group === 'real' && x.seed === 0 ? { ...x, verdict: 'suggestive' } : x))
    expect(robustnessClaim(d)).toBe('Under real clouds the gain is not settled. In regions the model never trained on it is not settled, and without radar it is gone.')
    d.rows = d.rows.map((x) => (x.group === 'loro' || x.group === 'sar_missing' ? { ...x, value: 0.3, verdict: 'real' } : x))
    expect(robustnessClaim(d)).toContain('It holds in regions the model never trained on, and some of it is left without radar.')
    expect(robustnessClaim(rb({ rows: [] }))).toBeNull()
    expect(robustnessClaim(null)).toBeNull()
  })

  it("Home's chart: one row per check, the first training run with its interval, the range underneath", () => {
    const rows = homeRows(rb())
    expect(rows.map((r) => r.id)).toEqual(['val', 'real', 'loro', 'sar_missing'])
    expect(rows[0]).toMatchObject({ value: 0.668, sub: '24 scenes, +0.67 to +0.72 dB' }) // seed 0, although seed 1 comes first in the file
    expect(rows[2].sub).toBe('115 scenes, +0.17 to +0.29 dB')
    expect(rows[3]).toMatchObject({ value: -0.152, ci: null, sub: '24 scenes' })
    expect(homeRows(null)).toEqual([])
  })

  it("Home's findings follow the verdicts, and the two claims of record stay with their test scores", () => {
    const f = homeFindings(rb())
    expect(f.map((x) => x.title)).toEqual(['The gain holds under real clouds', 'The network is not established in new regions', 'Radar adds about 0.3 dB', 'The land-cover map does not clearly improve'])
    expect(f[1].text).toContain('+0.17 to +0.29 dB')
    expect(f[1].text).toContain('No run shows that this is more than chance.')
    expect(f[2].text).toContain('+0.48 and +0.20. So radar is not all that helps.')
    expect(f[3].text).toContain('−0.050 [−0.108, +0.033] on the test sites')
    const d = rb()
    d.rows = d.rows.map((x) => (x.group === 'loro' ? { ...x, verdict: 'real' } : x))
    expect(homeFindings(d)[1].title).toBe('The network carries over to new regions')
    expect(homeFindings(null).map((x) => x.id)).toEqual(['radar', 'landcover'])
  })

  it('the places drawn by lot stand before the harder two, and share a finding with the region never trained on', () => {
    const g = (value: number, ci: [number, number], n: number, n_sites: number): DrawnGain => ({ value, ci, n, n_sites, sites_ahead: n_sites, scenes_ahead: n })
    const at = (study: DrawnGain) => ({ elsewhere: { level: 'headline_25', places: [{ name: 'all', study, v2: study, multidate: g(3.97, [3.4, 4.5], 194, 97) }], n: 194, n_within: 160, margin: 2.5, verdicts: {} } }) as unknown as Multidate
    const lot = at(g(0.53, [0.41, 0.66], 200, 100))
    expect(homeRows(rb(), lot).map((r) => r.id)).toEqual(['val', 'real', 'lot', 'loro', 'sar_missing'])
    expect(homeRows(rb(), lot)[2]).toEqual({ id: 'lot', label: 'Fusion fill, places drawn by lot', sub: '200 scenes, mean of three runs', value: 0.53, ci: [0.41, 0.66] })
    expect(homeRows(null, lot).map((r) => r.id)).toEqual(['lot'])
    const f = homeFindings(rb(), lot).find((x) => x.id === 'region')!
    expect(f.title).toBe('Both hold up at places nobody chose')
    expect(f.text).toBe('At 100 places drawn by lot in South Asia and Arabia the fusion fill gains 0.53 dB. At the 97 of them with a second date the multi‑date fill gains 3.97 dB. Trained without a site’s region, the fusion fill gains +0.17 to +0.29 dB there. No run shows that this is more than chance.')
    expect(homeFindings(rb(), at(g(0.1, [-0.1, 0.3], 200, 100))).find((x) => x.id === 'region')!.title).toBe('The network is not established in new regions')
  })

  it('a check with no data has no reading', () => {
    const r = robustnessReadings(rb({ rows: rb().rows.filter((x) => x.group === 'val'), lolo: null }))
    expect(r).toEqual([])
  })
})

describe('the later search reads the saved decision', () => {
  const cell = (seed: number, value: number, verdict: string) => ({ seed, value, ci: [value - 0.1, value + 0.1] as [number, number], verdict, source: 'f' })
  const pm = (loro: ProgramM['loro']): ProgramM => ({
    candidates: [
      { id: 'm1_long3k', recipe: 'Trained twice as long', detail: '3000 iterations', flags: null, qualifies: true, reasons: [], winner: false, val: [cell(0, 0.13, 'real')], real: [], radar: [] },
      { id: 'm3_long3k_sardrop', recipe: 'Trained twice as long, radar sometimes hidden', detail: '3000 iterations, radar dropout 0.2', flags: null, qualifies: true, reasons: [], winner: true, val: [], real: [], radar: [] },
    ],
    winner: 'm3_long3k_sardrop',
    loro,
    source: 'logs/postP5/m_decision.json',
    errors: [],
    missing: [],
  })
  const lo = (seeds: number[], status: 'pending' | 'interim' | 'decided', kept: boolean | null): NonNullable<ProgramM['loro']> => ({
    seeds: seeds.map((v, i) => ({ ...cell(i, v, 'noise'), gain_vs_gaussian: null, n_scenes: 115 })),
    mean: seeds.length ? seeds.reduce((a, b) => a + b, 0) / seeds.length : null,
    status,
    mid: 0.1,
    kept,
    rule: 'r',
  })

  it('one difference as text', () => {
    expect(mCellText(cell(0, 0.174, 'real'))).toBe('+0.17 [+0.07, +0.27] real')
    expect(mCellText(undefined)).toBe('—')
    expect(mCellText({ seed: 0, value: 0.0175, ci: [-0.0043, 0.0262], verdict: 'suggestive', source: 'f' }, 3)).toBe('+0.018 [−0.004, +0.026] suggestive')
  })

  it('the story says what was tried, what the rule chose and how far its check has come', () => {
    const start = 'After the study, two other ways of training the same network were tried on the validation sites. The rule written down beforehand chose one: trained twice as long, radar sometimes hidden.'
    expect(laterFillStory(pm(lo([], 'pending', null)))).toBe(`${start} Its check in regions it never trained on is still running, and until then the study’s fill stays the default.`)
    expect(laterFillStory(pm(null))).toContain('is still running')
    expect(laterFillStory(pm(lo([-0.02], 'interim', null)))).toBe(
      `${start} In regions it never trained on it scores −0.02 dB against the study’s way of training in its first run. The second run decides, and until then the study’s fill stays the default.`,
    )
    expect(laterFillStory(pm(lo([-0.02, 0.04], 'decided', true)))).toBe(
      `${start} In regions it never trained on it scores +0.01 dB against the study’s way of training (mean of 2 runs). A loss of up to 0.10 dB was allowed, so the Explorer now uses it. It was never scored on the test sites.`,
    )
    expect(laterFillStory(pm(lo([-0.2, -0.1], 'decided', false)))).toContain('−0.15 dB against the study’s way of training (mean of 2 runs), worse than the loss of 0.10 dB that was allowed')
    expect(laterFillStory({ ...pm(null), winner: null, candidates: pm(null).candidates.map((c) => ({ ...c, winner: false })) })).toContain('None met the rule written down beforehand')
    expect(laterFillStory(null)).toBeNull()
  })

  it('says why a way of training was turned down, once per reason', () => {
    expect(whyTurnedDown(['s0: val PSNR -0.253 dB below the baseline', 's0: composite SSIM -0.0069, lower by more than 0.005', 's1: val PSNR -0.168 dB below the baseline'])).toBe('lower PSNR and lower composite SSIM')
    expect(whyTurnedDown(['s0: with current SAR missing the fill is -0.100 dB against the Gaussian fill'])).toBe('worse than a Gaussian fill without radar')
    expect(whyTurnedDown(['val eval file missing'])).toBe('val eval file missing')
  })

  it('says how evenly the gain in unseen regions is spread, only when the files have it', () => {
    const l = lo([0.13, -0.03], 'decided', true)
    expect(regionSpread(pm(l))).toBeNull()
    const more = (r: (typeof l.seeds)[number], ahead: number, left: number) => ({ ...r, n_regions: 6, regions_ahead: ahead, without_top: { region: 'northwest', value: left } })
    const full = { ...l, seeds: [more(l.seeds[0], 3, 0.0197), more(l.seeds[1], 2, 0.0165)], later: [more({ ...l.seeds[0], seed: 2, after: true }, 3, -0.0301)] }
    expect(regionSpread(pm(full))).toBe('In the 6 regions it never trained on, its runs lead in 3, 2 and 3; without the one region that moves the mean most, +0.02, +0.02 and −0.03 dB is left.')
    expect(regionSpread(pm({ ...l, seeds: [{ ...l.seeds[0], n_regions: 6, regions_ahead: 3, without_top: null }] }))).toBe('In the 6 regions it never trained on, its run leads in 3.')
    expect(regionSpread(null)).toBeNull()
  })
})

describe('one interval per number', () => {
  const ev = (run: string, mean: number): FusionEval =>
    ({ run, file: `${run}.json`, levels: { headline_25: { gain: { psnr: { mean, aoi_ci95: [0.321, 1.233] }, ssim: { mean: 0.02, aoi_ci95: [0.01, 0.03] } } }, low_10: { gain: { psnr: { mean, aoi_ci95: [0.1, 0.9] } } } } }) as unknown as FusionEval
  const saved = rb({ rows: [row('val', 0, 0.6676, 'real', { ci: [0.323, 1.231] })] })

  it("gives the study's gain at 25% cloud the interval saved with its verdict, and leaves everything else alone", () => {
    const [a, b] = withVerdictIntervals([ev('win_s0', 0.6676), ev('other_s0', 0.6676)], saved, 'fusion/weights/win_s0.pt')
    expect(a.levels.headline_25.gain.psnr.aoi_ci95).toEqual([0.323, 1.231])
    expect(a.levels.headline_25.gain.ssim.aoi_ci95).toEqual([0.01, 0.03])
    expect(a.levels.low_10.gain.psnr.aoi_ci95).toEqual([0.1, 0.9])
    expect(b.levels.headline_25.gain.psnr.aoi_ci95).toEqual([0.321, 1.233])
  })

  it('never puts an interval on a different gain', () => {
    const other = ev('win_s0', 0.7)
    expect(withVerdictIntervals([other], saved, 'win_s0')[0]).toBe(other)
    const seed1 = ev('win_s1', 0.6676)
    expect(withVerdictIntervals([seed1], saved, 'win_s0')[0]).toBe(seed1)
    expect(withVerdictIntervals([other], null, 'win_s0')).toEqual([other])
  })
})
