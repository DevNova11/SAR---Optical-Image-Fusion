import { describe, expect, it } from 'vitest'
import type { DrawnGain, MapScore, Multidate, MultidateRow, Verdict } from './api'
import { classifierFamily, cloudyReading, elsewhereClaim, elsewhereReadings, elsewhereRows, expectAnywhere, expectDots, expectReadings, expectWorth, homeDateFinding, homeDateRows, homeMapFinding, mapRows, multidateBorder, multidateClaim, multidateMap, multidateReadings, otherClassifier, partRows, realClaim, realReadings, realRows, sameDaysClaim, sameDaysReadings, sameDaysRows, spanLabel, updatedClaim, updatedReadings, updatedRows } from './multidate'
import { homeFindings } from './results'

const row = (id: string, value: number, ci: [number, number], more: Partial<MultidateRow> = {}): MultidateRow => ({
  id,
  psnr: 20.95 + value,
  ssim: 0.8,
  gain: { value, ci, n: 24, n_sites: 6, sites_ahead: 6 },
  over_study: null,
  changed: null,
  same: null,
  scenes_ahead: 24,
  ...more,
})
const level = (rows: MultidateRow[]) => ({ headline_25: { n: 24, gaussian_psnr: 20.95, gaussian_ssim: 0.49, rows } })
const md = (over: Partial<Multidate> = {}): Multidate => ({
  fill: level([
    row('study', 0.687, [0.37, 1.18], { scenes_ahead: null }),
    row('nearest', 2.455, [-0.72, 4.98], { changed: -0.93, scenes_ahead: 18 }),
    row('regression', 6.698, [4.54, 8.79], { changed: 4.056 }),
    row('regression_nosar', 6.556, [4.38, 8.65], { changed: 3.69 }),
  ]),
  real: {
    rows: [{ id: 'regression', psnr: 22.81, gaussian_psnr: 18.6, study_psnr: 19.29, gain: { value: 4.217, ci: [1.91, 7.24], n: 24, n_sites: 6, sites_ahead: 6 }, over_study: null, scenes_ahead: 24 }],
    miou: { regression: { c01: 0.526 }, nofill: { c01: 0.37 } },
  },
  landcover: null,
  change: null,
  note: '',
  errors: [],
  missing: [],
  ...over,
})

describe('the multi-date fill in words', () => {
  it('says how much closer it comes, on how many scenes, and what the study’s fill gains', () => {
    expect(multidateClaim(md(), 'headline_25', '25% cloud')).toBe(
      'At 25% cloud the multi‑date fill comes 6.70 dB closer to the true image than the Gaussian fill, and closer on all 24 scenes. The study’s fill gains +0.69 dB.',
    )
    expect(multidateClaim(md(), 'high_60', '60% cloud')).toBeNull()
    expect(multidateClaim(null, 'headline_25', '25% cloud')).toBeNull()
  })

  it('does not call a gain whose interval reaches zero a result', () => {
    const weak = md({ fill: level([row('regression', 0.3, [-0.2, 0.9], { scenes_ahead: 14 })]) })
    expect(multidateClaim(weak, 'headline_25', '25% cloud')).toMatch(/but its interval reaches zero\.$/)
    const some = md({ fill: level([row('regression', 0.3, [0.1, 0.9], { scenes_ahead: 14 })]) })
    expect(multidateClaim(some, 'headline_25', '25% cloud')).toMatch(/closer on 14 of 24 scenes\.$/)
  })

  it('reads off real clouds, radar and ground that changed', () => {
    const change: Multidate['change'] = {
      headline_25: { c01: { regression: { urban_gain: { precision: 0.1, recall: 0.21, f1: 0.1 } }, true: { urban_gain: { precision: 0.1, recall: 0.56, f1: 0.2 } } } },
    }
    const t = Object.fromEntries(multidateReadings(md({ change }), 'headline_25', 'c01').map((r) => [r.id, r.text]))
    expect(t.real).toMatch(/^On 24 scenes with a real cloud it gains \+4\.22 dB \[\+1\.91, \+7\.24\], against \+0\.69 dB for the study’s fill\./)
    expect(t.radar).toBe('Without radar it gains 0.14 dB less. The other dates do nearly all of the work.')
    expect(t.changed).toBe(
      'Where the land cover is not what it was on the nearest other date, it still gains +4.06 dB. Of the new built‑up ground, the map finds 21% after the fill and 56% on the true image.',
    )
    expect(Object.keys(t)).toEqual(['real', 'changed', 'radar']) // no map scored, so no word about it
    const lost = md({ fill: level([row('regression', 2, [1, 3], { changed: -0.4 }), row('regression_nosar', 2.1, [1, 3])]) })
    const u = Object.fromEntries(multidateReadings(lost, 'headline_25').map((r) => [r.id, r.text]))
    expect(u.changed).toBe('Where the land cover is not what it was on the nearest other date, it does not gain: −0.40 dB.')
    expect(u.radar).toBe('Without radar it does as well. The other dates do the work.')
    expect(multidateReadings(md({ fill: null, real: null }), 'headline_25')).toEqual([])
  })

  it('names the empty borders only where they matter', () => {
    const same = md({ fill_no_frame: level([row('regression', 6.65, [4, 8])]) })
    const less = md({ fill_no_frame: level([row('regression', 6.41, [4, 8])]) })
    expect(multidateBorder(same, 'headline_25')).toBeNull()
    expect(multidateBorder(less, 'headline_25')).toMatch(/the gain is 6\.41 dB\.$/)
    expect(multidateBorder(md(), 'headline_25')).toBeNull()
  })

  it('compares its map with the map of the open gap', () => {
    const lc = (diff: [number, number]): Multidate['landcover'] => ({
      headline_25: {
        c01: [
          { id: 'nofill', miou: 0.439, std: 0.02, agree: 0.7, minus_nofill: null },
          { id: 'regression', miou: 0.561, std: 0.02, agree: 0.8, minus_nofill: { value: 0.12, ci: diff } },
          { id: 'regression_nosar', miou: 0.55, std: 0.02, agree: 0.8, minus_nofill: null },
        ],
      },
    })
    expect(multidateReadings(md({ landcover: lc([0.02, 0.2]) }), 'headline_25', 'c01').find((r) => r.id === 'map')!.text).toBe(
      'After the multi‑date fill it agrees with Dynamic World at 0.56 mIoU, with the gap left open at 0.44. Under real clouds it is 0.53 against 0.37.',
    )
    const said = (verdict: Verdict, sites_ahead: number) =>
      multidateMap(md({ landcover: lc([0.02, 0.2]), claims: { map_real_c01: { value: 0.16, ci: [0.01, 0.21], verdict, n: 24, n_sites: 6, sites_ahead } } }), 'headline_25', '25% cloud', 'c01')
    expect(said('suggestive', 4)).toMatch(/Under real clouds it is 0\.53 against 0\.37, but it leads on only 4 of 6 sites\.$/)
    expect(said('real', 5)).toMatch(/0\.53 against 0\.37\.$/) // settled: no word about the site that lags
    expect(mapRows(md({ landcover: lc([0.02, 0.2]) }), 'headline_25', 'c01').map((r) => r.id)).toEqual(['regression', 'nofill'])
    expect(multidateMap(md({ landcover: lc([0.02, 0.2]) }), 'headline_25', '25% cloud', 'c01')).toBe(
      'At 25% cloud the map made after the multi‑date fill agrees better with Dynamic World than one that leaves the gap: 0.56 against 0.44 mIoU. Under real clouds it is 0.53 against 0.37.',
    )
    expect(multidateMap(md({ landcover: lc([-0.02, 0.2]), real: null }), 'headline_25', '25% cloud', 'c01')).toMatch(/leads, though not clearly, with Dynamic World/)
    expect(multidateMap(md(), 'headline_25', '25% cloud', 'c01')).toBeNull()
  })
})

describe('real clouds at the training sites', () => {
  type Claim = NonNullable<Multidate['real_more']>['claims'][string]
  const claim = (value: number, ci: [number, number], more: Partial<Claim> = {}): Claim => ({
    value, ci, verdict: 'real', n: 92, n_sites: 23, sites_ahead: 22, a: null, b: null, scenes_ahead: 88, ...more,
  })
  const more = (over: Record<string, Claim> = {}): Multidate['real_more'] => ({
    claims: {
      gaussian: claim(3.97, [3.25, 4.65]),
      study_away: claim(0.21, [-0.05, 0.5], { verdict: 'noise', sites_ahead: 15, scenes_ahead: 60 }),
      map: claim(0.26, [0.2, 0.32], { a: 0.67, b: 0.41, sites_ahead: 21, scenes_ahead: null, site_mean: 0.14 }),
      radar: claim(0.06, [0.01, 0.1], { verdict: 'negligible' }),
      ...over,
    },
    past: { value: 3.65, ci: [3.01, 4.27], n: 85, n_sites: 22, sites_ahead: 21 },
    seen: { n: 64, gain: 3.79 },
    thin: { n: 28, gain: 4.38 },
    over_open_ground: -1.19,
    foretold_over: 3,
    behind: [{ gain: -0.29, cover: 'Water', share: 0.997 }],
  })
  const texts = (m: Multidate) => Object.fromEntries(realReadings(m).map((r) => [r.title, r.text]))

  it('puts the validation sites first and the study’s fill beside the new ones', () => {
    const rows = realRows(md({ real_more: more() }))
    expect(rows.map((r) => [r.id, r.sub, r.gain.value, r.ahead])).toEqual([
      ['val', '6 validation sites, 24 scenes', 4.217, 24],
      ['regression', '23 training sites, 92 scenes', 3.97, 88],
      ['past', '22 training sites, 85 scenes', 3.65, null],
      ['study', 'trained without their region', 0.21, 60],
    ])
    expect(realClaim(md({ real_more: more() }))).toBe('At the 23 training sites the multi‑date fill comes 3.97 dB closer than the Gaussian fill, and closer on 88 of 92 scenes.')
    expect(realClaim(md({ real_more: more({ gaussian: claim(0.3, [-0.1, 0.7]) }) }))).toMatch(/but its interval reaches zero\.$/)
    expect([realRows(md()), realClaim(md()), realReadings(md())]).toEqual([[], null, []]) // not scored yet
  })

  it('tells masks over a cloud from masks over nothing, and lets the map win only where the rule does', () => {
    const t = texts(md({ real_more: more() }))
    expect(t['Some masks hold no cloud']).toBe('On 28 of the 92 scenes the cloud mask lies on thin haze at most. The gain is +4.38 dB there and +3.79 dB where one can see the cloud.')
    expect(t['The land‑cover map gains too']).toBe(
      'After the fill it agrees with Dynamic World at 0.67 mIoU, with the gap left open at 0.41. It leads at 21 of 23 sites and gains 0.14 at an average one. The classifiers had not seen the region.',
    )
    expect(t['How it is checked']).toMatch(/a few days away\. Open ground differs between the two days as well: the fill is 1\.2 dB further off than that\. Dates near/)
    expect(t['Where it loses']).toBe('At one site, nearly all of it water, the Gaussian fill comes 0.29 dB closer.')
    const many = { ...more()!, over_open_ground: 0.4, behind: [{ gain: -0.2, cover: null, share: null }, { gain: -0.1, cover: 'Forest', share: 0.5 }] }
    expect(texts(md({ real_more: many }))['Where it loses']).toBe('At 2 of 23 sites the Gaussian fill comes closer.')
    expect(texts(md({ real_more: many }))['How it is checked']).not.toMatch(/Open ground/)
    expect(texts(md({ real_more: { ...more()!, behind: [] } }))['Where it loses']).toBeUndefined()
    const lost = (over: Partial<Claim>) => Object.keys(texts(md({ real_more: more({ map: claim(0.1, [-0.01, 0.2], { a: 0.5, b: 0.4, sites_ahead: 21, ...over }) }) })))
    expect(lost({ verdict: 'noise' })).toContain('The land‑cover map does not clearly gain')
    expect(lost({ verdict: 'real', sites_ahead: 15 })).toContain('The land‑cover map does not clearly gain') // fewer than two thirds of the sites
    expect(lost({ verdict: 'suggestive', sites_ahead: 16 })).toContain('The land‑cover map gains too')
  })

  it('adds the new sites to what Home, the land-cover section and the fill’s own estimate say', () => {
    const over = { value: 4.463, ci: [2.09, 7.82] as [number, number], n: 24, n_sites: 6, sites_ahead: 6 }
    const real = { rows: [{ ...md().real!.rows[0], over_study: over }], miou: { regression: { c06: 0.671 }, nofill: { c06: 0.383 } } }
    const at = (claims: Record<string, Claim>) => homeDateFinding(md({ real, real_more: more(claims) }))!.text
    expect(at({ study: claim(3.1, [2.4, 3.8]) })).toMatch(/^Under real clouds the multi‑date fill comes 4\.46 dB closer than the fusion fill \[\+2\.09, \+7\.82\], and 3\.10 dB closer at 23 more sites\. It needs/)
    expect(at({ study: claim(0.2, [-0.4, 0.8]) })).toMatch(/\+7\.82\]\. At 23 more sites the lead is not settled\. It needs/)
    const landcover: Multidate['landcover'] = { headline_25: { c06: [{ id: 'nofill', miou: 0.47, std: 0, agree: 0.7, minus_nofill: null }, { id: 'regression', miou: 0.72, std: 0, agree: 0.8, minus_nofill: null }] } }
    const map = (claims: Record<string, Claim> = {}) => multidateMap(md({ real, landcover, real_more: more(claims) }), 'headline_25', '25% cloud', 'c06')
    expect(map()).toMatch(/Under real clouds it is 0\.67 against 0\.38, and at 23 more sites 0\.67 against 0\.41\.$/)
    expect(map({ map: claim(0.02, [-0.1, 0.2], { a: 0.5, b: 0.48, verdict: 'noise', sites_ahead: 12 }) })).toMatch(/0\.38\. At 23 more sites the lead does not hold \(0\.50 against 0\.48\)\.$/)
    const one = { n: 24, measured: 23.8, miss: 3.6, lower: 3.45, n_within: 8, margin: 2.5, guess: 4 }
    const said = expectReadings(md({ expect: { headline_25: { all: { ...one, miss: 1.3, n_within: 22 } }, real: { all: one } }, real_more: more() }), 'headline_25', '25% cloud')
    expect(said[1].text).toMatch(/^There the measured value is 3\.5 dB lower on average, and 3\.0 dB lower at 23 more sites\./)
  })

  it('takes real clouds out of the readings above, which would say it twice', () => {
    const landcover: Multidate['landcover'] = { headline_25: { c01: [{ id: 'nofill', miou: 0.44, std: 0, agree: 0.7, minus_nofill: null }, { id: 'regression', miou: 0.56, std: 0, agree: 0.8, minus_nofill: null }] } }
    const readings = (m: Multidate) => Object.fromEntries(multidateReadings(m, 'headline_25', 'c01').map((r) => [r.id, r.text]))
    const [before, after] = [readings(md({ landcover })), readings(md({ landcover, real_more: more() }))]
    expect(before.real).toBeDefined()
    expect(before.map).toMatch(/Under real clouds/)
    expect(after.real).toBeUndefined()
    expect(after.radar).toBe('Without radar it gains 0.14 dB less. Under real clouds at 23 sites radar adds nothing that counts (+0.06 dB). The other dates do nearly all of the work.')
    expect(readings(md({ real_more: more({ radar: claim(0.3, [0.2, 0.4]) }) })).radar).toMatch(/Under real clouds at 23 sites radar adds 0\.30 dB\. The other/)
    expect(homeFindings(null, md({ real_more: more() })).find((f) => f.id === 'radar')!.text).toMatch(/To the multi‑date fill it adds 0\.14 dB under drawn clouds and 0\.06 dB under real ones\.$/)
    expect(after.map).toBe('After the multi‑date fill it agrees with Dynamic World at 0.56 mIoU, with the gap left open at 0.44.')
  })
})

describe('a map that starts from other dates’ maps', () => {
  const one = (miou: number, ci: [number, number] | null, found: number | null = null, right: number | null = null, lead = 0.1): MapScore => ({
    miou,
    std: 0,
    agree: 0.9,
    changed_share: 0.03,
    found,
    right,
    updated_minus: ci && { value: lead, ci },
  })
  const maps = (old: [number, number], fill: [number, number], adds = 0.03): Multidate['map'] => ({
    headline_25: {
      all: { n: 24, maps: { copied: one(0.787, [0.02, 0.1], 0), old: one(0.83, old, 0.23, 0.61, adds), fill: one(0.716, fill, 0.44, 0.13), nofill: one(0.472, [0.2, 0.4]), updated: one(0.85, null, 0.31, 0.57), true: one(0.73, [0.02, 0.2]) } },
      past: { n: 18, maps: { copied: one(0.686, null), old: one(0.721, [0.01, 0.13]), updated: one(0.8, null, 0.09, 0.73) } },
    },
    real: { all: { n: 24, maps: { updated: one(0.81, null), fill: one(0.66, [0.1, 0.2]) } } },
  })

  it('claims a lead only where the interval over sites is above zero', () => {
    expect(updatedClaim(md({ map: maps([0.01, 0.03], [0.05, 0.2]) }))).toBe(
      'Under 25% cloud the updated map agrees better with Dynamic World than our own map after the multi‑date fill: 0.85 against 0.72 mIoU. The other dates’ maps alone reach 0.83.',
    )
    const unsure = updatedClaim(md({ map: maps([-0.01, 0.03], [-0.05, 0.2]) }))!
    expect(unsure).toContain('does not clearly agree better')
    expect(unsure).toMatch(/reach 0\.83, so today’s images add little to them\.$/)
    expect(updatedClaim(md({ map: maps([0.004, 0.04], [0.05, 0.2], 0.008) }))).toMatch(/so today’s images add little to them\.$/) // clear, but tiny
    expect(updatedClaim(md())).toBeNull()
  })

  it('lists every scored map under every cloud it was scored with', () => {
    const rows = updatedRows(md({ map: maps([0.01, 0.03], [0.05, 0.2]) }))
    expect(rows.map((r) => r.id)).toEqual(['updated', 'old', 'copied', 'fill', 'nofill', 'true'])
    expect(rows[0].miou).toEqual({ low: 0.85, high: null, real: 0.81, past: 0.8 })
    expect(updatedRows(md())).toEqual([])
  })

  it('says that the reference is the same product, and what a map can have on the day itself', () => {
    const t = Object.fromEntries(updatedReadings(md({ map: maps([0.01, 0.03], [0.05, 0.2]) })).map((r) => [r.id, r.text]))
    expect(t.self).toContain('one product on different dates')
    expect(t.changed).toContain('the updated map finds 31% and our map after the fill 44%. Of what they call changed, 57% and 13% is right.')
    expect(t.past).toContain('the updated map agrees at 0.80 and those maps alone at 0.72. It then finds 9% of the ground that changed.')
    expect(t.sites).toBeUndefined() // the training sites are not scored yet
    const claim = (a: number, b: number, site_mean: number | null) => ({ value: a - b, ci: [0, 0.1] as [number, number], verdict: 'real' as const, n: 87, n_sites: 23, sites_ahead: 15, a, b, scenes_ahead: null, site_mean })
    const more = (mean: number | null) => md({ map: maps([0.01, 0.03], [0.05, 0.2]), real_more: { claims: { updated: claim(0.794, 0.673, 0.19), old: claim(0.794, 0.76, mean) }, seen: null, thin: null, foretold_over: null } })
    const sites = (mean: number | null) => updatedReadings(more(mean)).find((r) => r.id === 'sites')!.text
    expect(sites(0.006)).toBe('At 23 training sites the updated map agrees at 0.79, those maps alone at 0.76 and our map after the fill at 0.67. At an average site today’s images add next to nothing to those maps.')
    expect(sites(0.04)).toMatch(/today’s images add 0\.04\.$/)
    expect(sites(-0.04)).toMatch(/today’s images cost 0\.04\.$/)
    expect(sites(null)).toMatch(/after the fill at 0\.67\.$/)
  })

  it('stands on Home in place of our own map only when it is clearly better', () => {
    const lc: Multidate['landcover'] = { headline_25: { c06: [{ id: 'nofill', miou: 0.472, std: 0, agree: 0.7, minus_nofill: null }, { id: 'regression', miou: 0.716, std: 0, agree: 0.8, minus_nofill: { value: 0.24, ci: [0.1, 0.3] } }] } }
    const sure = homeMapFinding(md({ landcover: lc, map: maps([0.01, 0.03], [0.05, 0.2]) }), 'c06')!
    expect(sure.title).toBe('The best land-cover map starts from other dates')
    expect(sure.text).toBe(
      'Dynamic World’s maps of other dates agree with today’s at 0.83 mIoU, and at 0.85 once today’s radar corrects them. Our own map reaches 0.72 after the multi‑date fill and 0.47 with the gap left open. Part of that lead is the product agreeing with itself.',
    )
    expect(homeMapFinding(md({ landcover: lc, map: maps([0.01, 0.03], [-0.05, 0.2]) }), 'c06')!.title).toBe('The land-cover map needs the other dates')
  })
})

describe('other dates that are cloudy as well', () => {
  it('gives the measured gains, and a caution where they were not measured', () => {
    const gain = (value: number, ci: [number, number]) => ({ level: 'headline_25', gain: { value, ci, n: 24, n_sites: 6, sites_ahead: 6 } })
    const r = cloudyReading(md({ cloudy: { headline_25: gain(5.55, [3.88, 6.97]), high_60: gain(3.27, [2.04, 4.81]) } }))
    expect(r.title).toBe('If the other dates are cloudy too')
    expect(r.text).toContain('the gain at 25% cloud is +5.55 dB [+3.88, +6.97], and with at least 60% of each +3.27 dB [+2.04, +4.81].')
    expect(cloudyReading(md()).title).toBe('The easy part of the problem')
  })
})

describe('the multi-date fill on Home', () => {
  const over = { value: 3.52, ci: [1.26, 6.83] as [number, number], n: 24, n_sites: 6, sites_ahead: 6 }
  const real = md().real!
  const clf = 'c01_p2_saropt'
  const scored = md({ real: { rows: [{ ...real.rows[0], over_study: over }], miou: { regression: { [clf]: 0.526, c06: 0.6 }, nofill: { [clf]: 0.37, c06: 0.4 } } } })
  const lc = (ci: [number, number]): Multidate['landcover'] => ({
    headline_25: {
      c01_p2_saropt: [
        { id: 'nofill', miou: 0.439, std: 0.02, agree: 0.7, minus_nofill: null },
        { id: 'regression', miou: 0.561, std: 0.02, agree: 0.8, minus_nofill: { value: 0.12, ci } },
        { id: 'true', miou: 0.647, std: 0.02, agree: 0.8, minus_nofill: null },
      ],
    },
  })

  it('puts drawn and real clouds on the chart', () => {
    expect(homeDateRows(scored)).toEqual([
      { id: 'dates-val', label: 'Multi‑date fill, drawn clouds', sub: '24 scenes', value: 6.698, ci: [4.54, 8.79] },
      { id: 'dates-real', label: 'Multi‑date fill, real clouds', sub: '24 scenes', value: 4.217, ci: [1.91, 7.24] },
    ])
    expect(homeDateRows(null)).toEqual([])
    const claim = { value: 3.97, ci: [3.25, 4.65] as [number, number], verdict: 'real' as const, n: 92, n_sites: 23, sites_ahead: 22, a: 24.1, b: 20.1, scenes_ahead: 88 }
    const more = { claims: { gaussian: claim }, seen: null, thin: null, foretold_over: null }
    expect(homeDateRows({ ...scored, real_more: more })[2]).toEqual(
      { id: 'dates-real-more', label: 'Multi‑date fill, real clouds, more sites', sub: '92 scenes at 23 training sites', value: 3.97, ci: [3.25, 4.65] })
    const lot = { value: 3.97, ci: [3.4, 4.5] as [number, number], n: 194, n_sites: 97, sites_ahead: 95, scenes_ahead: 191 }
    expect(homeDateRows({ ...scored, elsewhere: { level: 'headline_25', places: [{ name: 'all', multidate: lot, study: lot, v2: lot }], n: 194, n_within: 160, margin: 2.5, verdicts: {} } })[2]).toEqual(
      { id: 'dates-lot', label: 'Multi‑date fill, places drawn by lot', sub: '194 scenes, one other date', value: 3.97, ci: [3.4, 4.5] })
  })

  it('says what the other dates are worth and what they cannot do', () => {
    expect(homeDateFinding(scored)).toMatchObject({ title: 'Other dates help most' })
    expect(homeDateFinding(scored)!.text).toBe(
      'Under real clouds the multi‑date fill comes 3.52 dB closer than the fusion fill [+1.26, +6.83]. It needs clear images of the same place, and it can miss ground that changed.',
    )
    const unsure = md({ real: { ...real, rows: [{ ...real.rows[0], over_study: { ...over, ci: [-0.2, 6] } }] } })
    expect(homeDateFinding(unsure)!.title).toBe('Whether other dates help more is not settled')
    expect(homeDateFinding(md())).toBeNull() // the study's fill was not scored on the same scenes
  })

  it('follows the interval when it speaks of the map', () => {
    const sure = homeMapFinding({ ...scored, landcover: lc([0.02, 0.2]) }, clf)!
    expect(sure.title).toBe('The land-cover map needs the other dates')
    expect(sure.text).toBe(
      'After the multi‑date fill it agrees with Dynamic World at 0.56 mIoU, with the gap left open at 0.44, on the true image at 0.65. Under real clouds it is 0.53 against 0.37. After a network’s fill the map does not clearly improve.',
    )
    expect(homeMapFinding({ ...scored, landcover: lc([-0.02, 0.2]) }, clf)).toMatchObject({ title: 'The land-cover map does not clearly improve' })
    expect(homeMapFinding(scored, clf)).toBeNull()
    expect(homeMapFinding({ ...scored, landcover: lc([0.02, 0.2]) }, 'c06')).toBeNull() // not scored with that classifier
  })

  it('leads the findings, and stands down where it was not scored', () => {
    expect(homeFindings(null, md({ real: scored.real, landcover: lc([0.02, 0.2]) }), clf).map((f) => f.id)).toEqual(['dates', 'radar', 'landcover'])
    expect(homeFindings(null, scored).find((f) => f.id === 'radar')!.text).toContain('To the multi‑date fill it adds 0.14 dB.')
    expect(homeFindings(null, null).map((f) => f.id)).toEqual(['radar', 'landcover'])
  })
})

describe('the PSNR the fill foretells itself', () => {
  const one = (over: object = {}) => ({ n: 24, measured: 27.6, miss: 1.04, lower: 0.17, n_within: 23, margin: 2.5, guess: 3.39, ...over })
  const scored = md({ expect: { headline_25: { all: one(), past: one({ n: 18, n_within: 17, measured: 27 }) }, real: { all: one({ n_within: 13, lower: 3.27 }), past: one({ lower: 2.97 }) } } })

  it('is read with its misses, and with what real clouds can and cannot say', () => {
    expect(expectReadings(scored, 'headline_25', '25% cloud')).toEqual([
      {
        title: 'Under drawn clouds it holds',
        text: 'At 25% cloud the estimate is 1.0 dB off on average and within 2.5 dB on 23 of 24 scenes. Guessing the mean of the other sites is 3.4 dB off.',
      },
      {
        title: 'Under real clouds it cannot be checked',
        text: 'There the measured value is 3.3 dB lower on average. The check image is from another day, so everything that changed in between counts as error of the fill.',
      },
    ])
    expect(expectReadings(scored, 'high_60', '60% cloud')).toEqual([]) // not scored at that share
    expect(expectReadings(md(), 'headline_25', '25% cloud')).toEqual([])
    const poor = (over: object) => expectReadings(md({ expect: { headline_25: { all: one(over) } } }), 'headline_25', '25% cloud').map((r) => r.title)
    expect(poor({ n_within: 12 })).toEqual(['Under drawn clouds']) // no praise it did not earn
    expect(poor({ guess: 0.9 })).toEqual(['Under drawn clouds'])
  })

  it('is plotted on a scale that holds the scenes shown', () => {
    const at = (expected: number, measured: number) => ({ aoi: 'a', date: '2020-01-01', expected, measured })
    const e = { headline_25: { all: one({ scenes: [at(30, 31)] }) }, low_10: { all: one({ scenes: [at(38.2, 36)] }) }, real: { all: one({ scenes: [at(28, 17.5)] }) } }
    expect(expectDots(md({ expect: e }), 'headline_25')).toEqual({ drawn: [at(30, 31)], real: [at(28, 17.5)], domain: [15, 35], margin: 2.5 })
    expect(expectDots(md(), 'headline_25')).toMatchObject({ drawn: [], real: [] })
  })

  it('is worth, in the Explorer, what it was worth from earlier dates only', () => {
    expect(expectWorth(scored)).toBe(
      'On validation scenes with drawn clouds, filled from earlier dates as here, 17 of 18 estimates were within 2.5 dB of the measured value, which was 27 dB on average. Under real clouds the measured value is 3.0 dB lower on average, but there the check image is from another day, and what changed counts as error.',
    )
    expect(expectWorth(md())).toBeNull()
    expect(expectWorth(null)).toBeNull()
  })
})

describe('the places drawn by lot', () => {
  const g = (value: number | null, ci: [number, number] | null, ahead = 150, n = 194): DrawnGain => ({ value, ci, n, n_sites: 97, sites_ahead: 80, scenes_ahead: ahead })
  const place = (name: string, m: DrawnGain, s = g(0.21, [0.08, 0.35], 121, 200)) => ({ name, multidate: m, study: s, v2: s })
  const seasons = { validation: { scenes: 24, same: 16, none: 4 }, drawn: { scenes: 200, same: 6, none: 190 } }
  const e = { level: 'headline_25', places: [place('all', g(2.35, [1.9, 2.8])), place('Forest', g(1.1, [0.4, 1.8])), place('Agriculture', g(null, null)), place('Arabia', g(4, [3, 5]))], n: 194, n_within: 160, margin: 2.5, verdicts: {}, seasons }

  it('lists everywhere, the study’s fill there, and each kind of place that was scored', () => {
    expect(elsewhereRows(md({ elsewhere: e })).map((r) => [r.label, r.gain.value])).toEqual([['Multi‑date fill', 2.35], ['The study’s fill', 0.21], ['Forest', 1.1]])
    expect(elsewhereRows(md())).toEqual([])
  })

  it('claims a gain only where its interval is clear of zero', () => {
    expect(elsewhereClaim(md({ elsewhere: e }))).toBe('With one other clear date the multi‑date fill comes 2.35 dB closer to the true image there than the Gaussian fill, and closer on 150 of 194 scenes.')
    expect(elsewhereClaim(md({ elsewhere: { ...e, places: [place('all', g(0.2, [-0.1, 0.5]))] } }))).toMatch(/but its interval reaches zero\.$/)
    expect(elsewhereClaim(md())).toBeNull()
    expect(expectAnywhere(md({ elsewhere: e }))).toBe('At 97 places drawn by lot in South Asia and Arabia, one other clear date was enough for the multi‑date fill to gain 2.35 dB on the Gaussian fill.')
    expect(expectAnywhere(md({ elsewhere: { ...e, places: [place('all', g(0.2, [-0.1, 0.5]))] } }))).toBeNull()
    expect(expectAnywhere(undefined)).toBeNull()
  })

  it('says why it is another gain, what our network does there, and whether the estimate holds', () => {
    const [season, study, own] = elsewhereReadings(md({ elsewhere: e }))
    expect([season.title, season.text]).toEqual(['Less than at the study’s sites', 'There the fill gains +6.70 dB from up to three other dates. On 16 of the 24 scenes all of them show the same time of year. Here it has one, from another part of the year.'])
    expect([study.title, study.text]).toEqual(['The study’s fill gains here too', '+0.21 dB [+0.08, +0.35] over the Gaussian fill, closer on 121 of 200 scenes. It has only radar and the ground around the gap to go by.'])
    expect([own.title, own.text]).toEqual(['Its own estimate holds', 'The PSNR it expects lay within 2.5 dB of the measured one on 160 of 194 scenes.'])
    const aside = { ...g(2.1, [1.4, 2.9], 45, 48), n_sites: 24 }
    expect(elsewhereReadings(md({ elsewhere: { ...e, aside } }))[1]).toEqual({
      title: 'On the places kept aside',
      text: 'The fill’s settings were chosen on 73 of these places. On the 24 kept aside for a last check it gains +2.10 dB [+1.40, +2.90], closer on 45 of 48 scenes.',
    })
    const weak = elsewhereReadings(md({ elsewhere: { ...e, n_within: 120, seasons: null, places: [place('all', g(2, [1, 3]), g(0.05, [-0.1, 0.2]))] } }))
    expect(weak.map((r) => r.title)).toEqual(['The study’s fill gains little here', 'Its own estimate is less sure here'])
    expect(elsewhereReadings(md())).toEqual([])
  })
})

describe('one more image, from the same days', () => {
  const gain = (value: number, ci: [number, number], n = 24) => ({ value, ci, n, n_sites: 6, sites_ahead: 6 })
  const at = (shown: number, whole: number, ahead: number, within: number) => ({
    n: 24, shown, gain: gain(whole, [0.6, 1.7]), gain_shown: gain(3.04, [2.2, 3.9]), scenes_ahead: ahead, copied: gain(-4.39, [-6.7, -1.9]), measured: 29, miss: 1.14, margin: 2.5, n_within: within,
  })
  const near = { headline_25: at(0.4846, 1.11, 22, 23), high_60: at(0.51, 1.07, 23, 21) }
  const groups = [
    { from: 2, to: 10, gain: gain(3.07, [2.3, 3.94], 25), scenes_ahead: 23 },
    { from: 15, to: 45, gain: gain(0.36, [-0.26, 0.67], 3), scenes_ahead: 1 },
    { from: 75, to: 185, gain: gain(0.24, [-0.54, 0.76], 10), scenes_ahead: 6 },
    { from: 505, to: 1855, gain: gain(0.12, [-0.1, 0.32], 42), scenes_ahead: 23 },
  ]
  const scored = md({ near, near_across: { headline_25: groups } })

  it('is listed by how far away it was taken, in the unit one would say it in', () => {
    expect(sameDaysRows(scored).map((r) => [r.label, r.pairs, r.gain.value])).toEqual([
      ['2 to 10 days away', 25, 3.07],
      ['15 to 45 days away', 3, 0.36],
      ['2 to 6 months away', 10, 0.24],
      ['1.4 to 5.1 years away', 42, 0.12],
    ])
    expect(spanLabel(365, 540)).toBe('12 to 18 months')
    expect(sameDaysRows(md())).toEqual([])
  })

  it('leads with the gain and says how fast it is gone', () => {
    expect(sameDaysClaim(scored)).toBe('Where an image taken 2 to 10 days away shows the ground, the fill comes 3.07 dB closer. One taken 2 months away or more adds 0.24 dB at most.')
    expect(sameDaysClaim(md({ near, near_across: { headline_25: [groups[0], { ...groups[2], gain: gain(2.5, [1, 4]) }] } }))).toBe('Where an image taken 2 to 10 days away shows the ground, the fill comes 3.07 dB closer.')
    expect(sameDaysClaim(md({ near, near_across: { headline_25: [{ ...groups[0], gain: gain(0.4, [-0.2, 1]) }] } }))).toBeNull() // no clear gain, no claim
    expect(sameDaysClaim(md())).toBeNull()
  })

  it('adds the whole gap, the image pasted in, and what is not known', () => {
    const [whole, pasted, open] = sameDaysReadings(scored)
    expect(whole.text).toBe(
      'Such an image is cloudy too and shows 48% of the hidden ground here. Over the whole gap the gain at 25% cloud is +1.11 dB [+0.60, +1.70], on 22 of 24 scenes. At 60% cloud it is +1.07 dB [+0.60, +1.70], on 23 of 24 scenes.',
    )
    expect(pasted.text).toBe('Pasted in as it is, the same image comes 4.39 dB short of the fill without it: another day has another light.')
    expect(open.text).toBe('Only 3 pairs of images lie 15 to 45 days apart, too few to say where the gain ends. The 24 scenes come from 6 sites.')
    const several = (lead: number) => sameDaysReadings({ ...scored, several: { headline_25: { images: 4, places: 2, lead, images_ahead: 3 } } })
    expect(several(0.844)[2]).toEqual({
      title: 'Several help more than one',
      text: 'All images of these days go into the fill at once. That came 0.84 dB closer than the clearest of them alone, on 3 of 4 images. They are from 2 places only.',
    })
    expect(several(-0.2)).toHaveLength(3)
    expect(sameDaysReadings(md())).toEqual([])
  })

  it('puts the training sites beside the validation ones once they are scored', () => {
    const claim = (value: number, n_sites = 23) => ({ value, ci: [value - 0.5, value + 0.5] as [number, number], verdict: 'real' as const, n: 92, n_sites, sites_ahead: 20, a: null, b: null, scenes_ahead: 80 })
    const more = { claims: { near: claim(0.9), near_60: claim(0.8), near_shown: claim(2.5), near_copied: claim(-3.5) }, seen: null, thin: null, foretold_over: null, days: [2, 5] as [number, number] }
    const both = { ...scored, real_more: more }
    expect(sameDaysRows(both).map((r) => [r.label, r.sub, r.gain.value, r.near])).toEqual([
      ['2 to 10 days away', '25 pairs of images', 3.07, true],
      ['2 to 5 days away', '92 pairs at 23 training sites', 2.5, true],
      ['15 to 45 days away', '3 pairs of images', 0.36, false],
      ['2 to 6 months away', '10 pairs of images', 0.24, false],
      ['1.4 to 5.1 years away', '42 pairs of images', 0.12, false],
    ])
    const [whole, pasted, open] = sameDaysReadings(both)
    expect(whole.text).toMatch(/on 23 of 24 scenes\. At 23 training sites the two are \+0\.90 dB and \+0\.80 dB\.$/)
    expect(open.text).toBe('Only 3 pairs of images lie 15 to 45 days apart, too few to say where the gain ends.') // no longer 6 sites only
    expect(pasted.text).toBe('Pasted in as it is, the same image comes 4.39 dB short of the fill without it, and 3.50 dB at the training sites: another day has another light.')
    expect(sameDaysRows({ ...both, real_more: { ...more, days: null } })).toHaveLength(4)
  })

  it('has its own record for the estimate in the Explorer', () => {
    expect(expectWorth(scored, true)).toBe('On validation scenes with drawn clouds, filled with an image of the same days as here, 44 of 48 estimates were within 2.5 dB of the measured value, which was 29 dB on average.')
    expect(expectWorth(md(), true)).toBeNull()
  })
})

it('knows a classifier without its training run', () => {
  expect(classifierFamily('semantics/weights/exp/c06_p2_balanced_s0.pt')).toBe('c06_p2_balanced')
  expect(classifierFamily('c01_p2_saropt')).toBe('c01_p2_saropt')
  expect(classifierFamily(null)).toBe('')
})

it('says why two sections quote different scores for the same thing', () => {
  const own = (id: string, miou: number) => ({ id, miou, std: 0, agree: 0.8, minus_nofill: null })
  const m = md({ landcover: { headline_25: { c01: [own('true', 0.65), own('nofill', 0.44)], c06: [own('true', 0.73), own('nofill', 0.472)] } } })
  expect(otherClassifier(m, 'headline_25', 'c06', 'c01')).toBe(
    'The app runs another one, trained with the classes balanced, and the other sections quote that one: it reaches 0.73 on the true image and 0.47 with no fill.',
  )
  expect(otherClassifier(m, 'headline_25', 'c01', 'c01')).toBeNull() // one classifier everywhere, nothing to explain
  expect(otherClassifier(m, 'low_10', 'c06', 'c01')).toBeNull() // not scored at this cover
  expect(otherClassifier(null, 'headline_25', 'c06', 'c01')).toBeNull()
})

describe('the chart of what it rests on', () => {
  it('keeps one order and leaves out what was not scored', () => {
    expect(partRows(md(), 'headline_25').map((r) => r.label)).toEqual(['Multi‑date fill', 'The same, without radar', 'The nearest date, copied', 'The study’s fill'])
    expect(partRows(md({ fill: null }), 'headline_25')).toEqual([])
  })
})
