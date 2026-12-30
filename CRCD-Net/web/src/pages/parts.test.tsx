// The parts of the pages that say something about the results or about a job.
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { CompareResult, LiveJob, MethodResult, Multidate, ProgramM, ProvenanceResult, ProvMeasured, Robustness, TrainingRun } from '../lib/api'
import { PairPlot } from '../components/charts'
import { TooltipHost } from '../components/Tooltip'
import { findingClaim, findingReadings } from '../lib/finding'
import { recordFor } from '../lib/provenance'
import { methodNote, Methods, NoRealClouds, RealPairFacts, ScoreNote } from './explorer/Setup'
import { Job, OpenIn } from './live/Job'
import { steps } from './live/RealClouds'
import { HowRight, KindTable, Steps } from './provenance/Ablation'
import { levelsOnMap, MapReading } from './provenance/Maps'
import { siteVerdicts } from './results/Benchmark'
import { Finding } from './results/Finding'
import { UpdatedMapSection } from './results/Multidate'
import { LaterSearch, RunsTable } from './results/Tables'

afterEach(cleanup)

const method = (id: MethodResult['method'], psnr: number | null, miou: number | null, status = 'ok') =>
  ({ method: id, status, scores: { psnr_hidden: psnr, miou_hidden: miou }, images: {} }) as unknown as MethodResult

describe('the table of methods', () => {
  const COLORS = { fusion: '#00f', baseline: '#f80', cloud_aware: '#0a0' }
  it('chooses before a run', () => {
    const toggle = vi.fn()
    render(<Methods chosen={['fusion']} onToggle={toggle} colors={COLORS} result={null} />)
    const fusion = screen.getByRole('button', { name: /Fusion fill/ })
    expect(fusion.getAttribute('aria-pressed')).toBe('true')
    fireEvent.click(screen.getByRole('button', { name: /Gaussian fill/ }))
    expect(toggle).toHaveBeenCalledWith('baseline')
    expect(screen.queryByText('mIoU')).toBeNull()
  })

  it('holds the scores after it, the best of each in bold, and says where there is no fill to score', () => {
    const result = { methods: [method('fusion', 23.41, 0.375), method('baseline', 22.1, 0.343), method('cloud_aware', null, 0.42)] } as unknown as CompareResult
    render(<Methods chosen={['fusion', 'baseline', 'cloud_aware']} onToggle={() => {}} colors={COLORS} result={result} />)
    expect(screen.getByText('23.41').tagName).toBe('B')
    expect(screen.getByText('22.10').tagName).not.toBe('B')
    expect(screen.getByText('0.420').tagName).toBe('B')
    expect(screen.getByText('no fill')).toBeTruthy()
  })

  it('asks for a method when none is chosen', () => {
    render(<Methods chosen={[]} onToggle={() => {}} colors={COLORS} result={null} />)
    expect(screen.getByText('Choose at least one method.')).toBeTruthy()
  })

  it('never calls Dynamic World ground truth', () => {
    const { container } = render(<ScoreNote result={{ settings: {}, methods: [method('fusion', 23.41, 0.375)] } as unknown as CompareResult} />)
    expect(container.textContent).toContain('agrees with Dynamic World, which is not ground truth')
    expect(container.textContent).not.toContain('updated map')
  })

  it('says, once the updated map is scored, that it is checked against the product it was made from', () => {
    const { container } = render(<ScoreNote result={{ settings: {}, methods: [method('updated', null, 0.8)] } as unknown as CompareResult} />)
    expect(container.textContent).toContain('part of its mIoU is that product agreeing with its own maps of other dates')
  })
})

describe('a real cloud nobody has seen under', () => {
  const said = { ...method('multidate', null, null), refs: ['2024-02-01'], expected: { psnr: 27.76, margin: 2.5 } } as MethodResult
  const result = { mode: 'real', settings: { t_ref: null }, methods: [said, method('fusion', null, null), method('cloud_aware', null, null), method('updated', null, null)] } as unknown as CompareResult

  it('shows the estimate of the one fill that has one, and no scores', () => {
    render(<Methods chosen={['multidate']} onToggle={() => {}} colors={{}} result={result} />)
    expect(screen.getByText('Expected PSNR, dB')).toBeTruthy()
    expect(screen.getByText('27.8 ± 2.5').tagName).toBe('B')
    expect(screen.getByText('no estimate')).toBeTruthy()
    expect(screen.getByText('no fill')).toBeTruthy()
    expect(screen.queryByText('mIoU')).toBeNull()
    expect(screen.queryByText(/It expected/)).toBeNull() // once is enough
  })

  it('says what the estimate is worth', () => {
    const at = (n_within: number, n: number, measured: number, lower = 0) => ({ past: { n, n_within, measured, lower, miss: 1, margin: 2.5, guess: 3 } })
    const md = { expect: { low_10: at(17, 18, 28), high_60: at(15, 18, 26), real: at(13, 24, 23, 2.97) } } as unknown as Multidate
    const { container } = render(<ScoreNote result={result} md={md} />)
    expect(container.textContent).toContain('32 of 36 estimates were within 2.5 dB of the measured value, which was 27 dB on average')
    expect(container.textContent).toContain('Under real clouds the measured value is 3.0 dB lower on average')
    expect(container.textContent).not.toContain('mIoU')
    cleanup()
    expect(render(<ScoreNote result={result} />).container.textContent).toMatch(/Higher is better\. $/) // no numbers without the scores
  })

  it('gives the estimate beside the measured value where there is one', () => {
    expect(methodNote('multidate', { settings: {}, methods: [said] } as unknown as CompareResult)).toMatch(/fitted to this image\. It expected 27\.8 dB\.$/)
  })

  it('says so too when an image of the same days was used', () => {
    const near = (n: number, n_within: number) => ({ n, n_within, measured: 29, miss: 1.1, margin: 2.5 })
    const md = { near: { headline_25: near(24, 23), high_60: near(24, 21) }, expect: { real: { past: { lower: 2.97 } } } } as unknown as Multidate
    const helped = { ...result, methods: [{ ...said, near: ['2024-06-16'] }] } as unknown as CompareResult
    const { container } = render(<ScoreNote result={helped} md={md} />)
    expect(container.textContent).toContain('filled with an image of the same days as here, 44 of 48 estimates were within 2.5 dB of the measured value, which was 29 dB on average')
  })

  it('names the reason in the facts about the cloud', () => {
    const pair = { t: '2026-12-19', t_ref: null, gap_days: null, hide: 0.3, cloud: 0.2, shadow: 0.05 }
    const { container } = render(<RealPairFacts pair={pair} />)
    expect(container.textContent).toContain('a margin around them. No image is kept back to check the fills against, so they are not scored.')
    cleanup()
    const helped = { ...pair, near: [{ t: '2026-12-24', hide: 0.01 }, { t: '2026-12-14', hide: 0.42 }] }
    expect(render(<RealPairFacts pair={helped} />).container.textContent!.replace(/\s/g, ' ')).toContain(
      'The multi‑date fill is also given 24 Dec 2026 (clear, 5 days later) and 14 Dec 2026 (42% under cloud, 5 days earlier). No image',
    )
    cleanup()
    const radar = (days: string[]) => {
      const said = render(<RealPairFacts pair={{ ...pair, radar: days }} />).container.textContent!.replace(/\s/g, ' ')
      cleanup()
      return /The nearest radar image was taken ([^.]*)\./.exec(said)?.[1]
    }
    expect(radar(['2026-11-29'])).toBe('20 days earlier')
    expect(radar(['2026-11-27', '2026-12-28'])).toBe('9 days later')
    expect(radar(['2026-12-14'])).toBeUndefined() // near enough: nothing to say
    expect(radar([])).toBeUndefined()
    expect(render(<RealPairFacts pair={{ ...pair, t_ref: '2026-12-24', gap_days: 5 }} />).container.textContent).toMatch(/a clear image 5\sdays later/)
  })
})

describe('why a real cloud cannot be chosen', () => {
  const site = { aoi: 'kochi', split: 'train' as const }
  const text = (props: Partial<Parameters<typeof NoRealClouds>[0]>) => {
    const navigate = vi.fn()
    const { container } = render(<NoRealClouds aoi={site} sites={['custom_18p6600_81p2000', 'mandya_city']} failed={false} navigate={navigate} {...props} />)
    return { said: container.textContent, navigate }
  }
  it('names a site that has one', () => {
    const { said, navigate } = text({})
    expect(said).toBe('Real cloudy scenes exist for 2 validation sites, not this one. Open Mandya City')
    fireEvent.click(screen.getByRole('button', { name: 'Open Mandya City' }))
    expect(navigate).toHaveBeenCalledWith('explorer', { aoi: 'mandya_city', cloud: 'real' })
  })
  it('sends a downloaded area to its search', () => {
    const { said, navigate } = text({ aoi: { aoi: 'live_a', split: 'live' } })
    expect(said).toBe('No real cloudy date is saved for this area. Search for one')
    fireEvent.click(screen.getByRole('button', { name: 'Search for one' }))
    expect(navigate).toHaveBeenCalledWith('live', { aoi: 'live_a' })
  })
  it('says when there are none here, or when the list did not load', () => {
    expect(text({ sites: [] }).said).toBe('There are no real cloudy scenes on this computer.')
    cleanup()
    expect(text({ sites: [], failed: true }).said).toContain('did not load')
  })
})

describe('the site-level verdicts under the land-cover claim', () => {
  const rb = (v: (string | null)[]) => ({ landcover: v.map((verdict, seed) => ({ seed, verdict })) }) as unknown as Robustness
  it('count what the stricter test found, for the one level it was run at', () => {
    expect(siteVerdicts(rb(['suggestive', 'real', 'suggestive']))).toBe('Tested over sites, which is stricter, that gain at 25% cloud is real in 1 of 3 training runs, suggestive in 2.')
    expect(siteVerdicts(rb(['noise', 'noise']))).toBe('Tested over sites, which is stricter, that gain at 25% cloud is noise in all 2 training runs.')
    expect(siteVerdicts(rb([]))).toBeNull()
    expect(siteVerdicts(null)).toBeNull()
  })
})

describe('the plot of foretold against measured', () => {
  const dots = [
    { id: 'a', x: 20, y: 21, name: 'Alpha' },
    { id: 'b', x: 30, y: 24, ring: true, name: 'Beta' },
  ]
  const plot = () =>
    render(
      <>
        <PairPlot dots={dots} domain={[15, 35]} margin={2.5} color="#b43f78" names={['Expected', 'Measured']} unit="dB" legend={{ disc: 'drawn', ring: 'real', band: 'close' }} ariaLabel="one dot per scene">
          <p>what it says</p>
        </PairPlot>
        <TooltipHost />
      </>,
    )

  it('draws every scene once and has the numbers in a table for those who cannot see it', () => {
    const { container } = plot()
    expect(container.querySelectorAll('svg.chart circle')).toHaveLength(2)
    expect([...container.querySelectorAll('.legend li')].map((l) => l.textContent)).toEqual(['drawn', 'real', 'close'])
    expect([...container.querySelectorAll('tbody tr')].map((r) => [...r.children].map((c) => c.textContent))).toEqual([
      ['Alpha', '20.0', '21.0'],
      ['Beta', '30.0', '24.0'],
    ])
    expect(screen.getByText('what it says')).toBeTruthy()
  })

  it('answers the pointer with the nearest scene, and with none far from all', () => {
    const { container } = plot()
    const hit = container.querySelector('svg.chart .hit')!
    const [cx, cy] = ['cx', 'cy'].map((k) => Number(container.querySelectorAll('svg.chart circle')[1].getAttribute(k)))
    // jsdom puts every box at 0,0: the plot's own offset is taken off
    const at = (x: number, y: number) => ({ clientX: x - Number(hit.getAttribute('x')), clientY: y - Number(hit.getAttribute('y')) })
    const tip = () => document.querySelector('.tooltip')?.textContent ?? null
    const disc = container.querySelectorAll('svg.chart circle')[1] // rings are drawn first, discs over them
    expect(disc.getAttribute('fill')).toBe('#b43f78')
    fireEvent.pointerMove(hit, at(cx + 5, cy - 5))
    expect(tip()).toBe('AlphaExpected20.0 dBMeasured21.0 dBDifference+1.0 dB')
    fireEvent.pointerMove(hit, at(cx + 60, cy - 160))
    expect(tip()).toBeNull()
    fireEvent.pointerMove(hit, at(cx, cy))
    fireEvent.pointerLeave(hit)
    expect(tip()).toBeNull()
  })
})

describe('the tables of training runs', () => {
  const run = (name: string, config: Record<string, unknown>, psnr: number, extra: Partial<TrainingRun> = {}): TrainingRun => ({
    file: `${name}.json`, name, config, protocol: 'P2', params: 1000, seconds: 77, best_iter: null, final: true, metrics_on: 'select', metrics: { trained_crcdnet: { psnr, ssim: 0.5 } as never }, ...extra,
  })
  const heads = () => screen.getAllByRole('columnheader').map((h) => h.textContent)
  const cells = () => screen.getAllByRole('row').slice(1).map((r) => [...r.querySelectorAll('th, td')].map((c) => c.textContent))

  it('the search: best first, each network by name, with a column only for what differs', () => {
    render(
      <RunsTable
        byScore
        runs={[
          run('r0_d3_w32_late_shared', { iters: 150, loss: 'l1_ssim', depth: 3 }, 18.2),
          run('r2_d5_w64_early__l1_ssim__refine_s0', { iters: 1500, loss: 'l1_ssim', depth: 5 }, 21.04),
          run('rl_d3_w48_early__l1_nomask', { iters: 600, loss: 'l1_nomask', depth: 3 }, 20.1),
        ]}
      />,
    )
    expect(heads()).toEqual(['Network', 'Loss', 'Iterations', 'PSNR, dB', 'SSIM', 'Parameters', 'Training time'])
    const rows = cells()
    expect(rows.map((r) => r[0])).toEqual([
      'Depth 5, width 64, early fusion, refine head, seed 0r2_d5_w64_early__l1_ssim__refine_s0',
      'Depth 3, width 48, early fusionrl_d3_w48_early__l1_nomask',
      'Depth 3, width 32, late fusion, shared radar branchr0_d3_w32_late_shared',
    ])
    expect(rows[0].slice(1, 4)).toEqual(['L1 + SSIM', '1,500', '21.04'])
  })

  it('other runs: the lead over the Gaussian fill, and where each was scored when that differs', () => {
    const g = { gaussian_fill_no_sar: { psnr: 20.4 } as never }
    render(
      <RunsTable
        runs={[
          run('p2_unet_d2_s0', { iters: 1500, depth: 2 }, 20.9, { metrics: { trained_crcdnet: { psnr: 20.9, ssim: 0.4 } as never, ...g } }),
          run('e02_unet_d4', { iters: 1500, depth: 4 }, 21.4, { metrics_on: 'val', metrics: { trained_crcdnet: { psnr: 21.4, ssim: 0.4 } as never, ...g } }),
        ]}
      />,
    )
    expect(heads()).toEqual(['Network', 'Depth', 'PSNR, dB', 'Over Gaussian', 'SSIM', 'Parameters', 'Training time', 'Scored on'])
    expect(cells()[1]).toEqual(['U‑Net, depth 4 (P1)e02_unet_d4', '4', '21.40', '+1.00', '0.400', '1,000', '77.0 s', 'validation sites'])
  })
})

describe('the map that starts from maps of other dates', () => {
  it('ties every way to the heading of its group, and marks the best one that can be had', () => {
    const map = (miou: number) => ({ miou, std: 0, agree: 0.9, changed_share: 0.03, found: null, right: null, updated_minus: null })
    const all = { n: 24, maps: { updated: map(0.826), copied: map(0.787), fill: map(0.716), nofill: map(0.472), true: map(0.9) } }
    const { container } = render(<UpdatedMapSection md={{ fill: {}, real: null, landcover: null, change: null, map: { headline_25: { all } } } as unknown as Multidate} />)
    const groups = [...container.querySelectorAll('tbody')].map((body) => ({
      head: body.querySelector('th[scope="rowgroup"]')?.textContent,
      rows: body.querySelectorAll('th[scope="row"]').length,
    }))
    expect(groups).toEqual([
      { head: 'From Dynamic World’s maps of other dates', rows: 2 },
      { head: 'From our land‑cover classifier', rows: 3 },
    ])
    expect([...container.querySelectorAll('td b')].map((b) => b.textContent)).toEqual(['0.826']) // not the true image's 0.900
  })
})

describe('the search made after the study', () => {
  const cell = (seed: number, value: number, verdict: string, after = false) => ({ seed, value, ci: [value - 0.1, value + 0.1] as [number, number], verdict, source: 'f', ...(after ? { after } : {}) })
  const pm = {
    candidates: [
      { id: 'a', recipe: 'Trained twice as long, radar sometimes hidden', detail: '3000 iterations', flags: null, qualifies: true, reasons: [], winner: true, val: [cell(0, 0.17, 'real'), cell(2, 0.15, 'noise', true)], real: [cell(1, 0.03, 'negligible')], radar: [], landcover: [cell(0, 0.0175, 'suggestive')] },
      { id: 'b', recipe: 'Radar sometimes hidden', detail: '1500 iterations', flags: null, qualifies: false, reasons: ['s0: val PSNR -0.253 dB below the baseline', 's1: val PSNR -0.168 dB below the baseline'], winner: false, val: [cell(0, -0.25, 'real')], real: [], radar: [], landcover: [] },
    ],
    winner: 'a',
    loro: { seeds: [{ ...cell(0, 0.13, 'suggestive'), gain_vs_gaussian: null, n_scenes: 115 }, { ...cell(1, -0.03, 'noise'), gain_vs_gaussian: null, n_scenes: 115 }], later: [], mean: 0.05, status: 'decided', mid: 0.1, kept: true, rule: 'r' },
    source: 'm.json', errors: [], missing: [],
  } as unknown as ProgramM

  it('has one row per check and one column per way of training, and says what was not run', () => {
    const { container } = render(<LaterSearch pm={pm} />)
    expect(screen.getAllByRole('rowheader').map((h) => h.firstChild?.textContent)).toEqual(['Drawn clouds', 'Real clouds', 'Radar switched off', 'Regions never trained on', 'The land‑cover map'])
    const cols = screen.getAllByRole('columnheader').map((h) => h.textContent)
    expect(cols[1]).toContain('chosen')
    expect(cols[2]).toContain('turned down: lower PSNR')
    const rows = screen.getAllByRole('row').slice(1).map((r) => [...r.querySelectorAll('td')].map((c) => c.textContent))
    expect(rows[3]).toEqual(['+0.13 [+0.03, +0.23]suggestive−0.03 [−0.13, +0.07]noise', 'not run'])
    expect(rows[4][0]).toContain('+0.018')
    expect(container.textContent).toContain('* Trained after the decision')
    expect(container.textContent).toContain('Negligible: there, but smaller than 0.1 dB.')
  })

  it('uses no code names', () => {
    const { container } = render(<LaterSearch pm={pm} />)
    expect(container.textContent).not.toMatch(/LORO|Stage A|program M|\bv2\b|baseline|seed/i)
  })
})

describe('the maps of the Provenance page', () => {
  const r = {
    legends: {
      likelihood: [{ id: '15', label: '15 to 30%', color: '#210' }, { id: '30', label: '30 to 50%', color: '#a60' }, { id: '50', label: '50 to 70%', color: '#fb0' }, { id: '70', label: 'Over 70%', color: '#fe9' }],
      since: [{ id: '2020-02-01', label: '2020-02-01', color: '#005' }, { id: '2024-02-01', label: '2024-02-01', color: '#ff0' }],
      kind: [{ id: 'urban', label: 'Urban expansion', color: '#f35' }, { id: 'swap', label: 'Between farmland and forest', color: '#fe8' }],
    },
    bars: { balanced: { from: 0.3, map_shares: {
      likelihood: [{ id: '15', fraction: 0 }, { id: '30', fraction: 0.03 }, { id: '50', fraction: 0 }, { id: '70', fraction: 0.0002 }],
      since: [{ id: '2020-02-01', fraction: 0.01 }, { id: '2024-02-01', fraction: 0.02 }],
      kind: [{ id: 'urban', fraction: 0.02 }, { id: 'swap', fraction: 0.01 }],
    } } },
  } as unknown as ProvenanceResult
  it('the key names only the levels the map draws', () => {
    expect(levelsOnMap(r, 'balanced', 'likelihood').map((x) => x.label)).toEqual(['30 to 50%', 'Over 70%'])
  })
  it('and names them briefly, because it covers part of the scene; the table has the full names', () => {
    expect(levelsOnMap(r, 'balanced', 'kind').map((x) => x.label)).toEqual(['Urban expansion', 'Farm–forest swap'])
    render(<MapReading r={r} bar="balanced" map="kind" />)
    expect(screen.getByRole('rowheader', { name: 'Between farmland and forest' })).toBeTruthy()
  })
  it('a date reads as one', () => {
    expect(levelsOnMap(r, 'balanced', 'since').map((x) => x.label.replace(/\u00a0/g, ' '))).toEqual(['1 Feb 2020', '1 Feb 2024'])
  })
  it('the reading beside it leaves out what the chosen setting hides, and tells an empty level from a small one', () => {
    render(<MapReading r={r} bar="balanced" map="likelihood" />)
    expect(screen.getAllByRole('cell').map((c) => c.textContent)).toEqual(['3.0%', '0%', '<0.1%'])
  })
})

describe('a likelihood read with other networks than those it was checked with', () => {
  const r = {
    legends: { likelihood: [{ id: '30', label: '30 to 50%', color: '#c06c22' }], kind: [], since: [] },
    bars: { balanced: { from: 0.3, map_shares: { likelihood: [{ id: '30', fraction: 0.01 }], kind: [], since: [] } } },
  } as unknown as ProvenanceResult
  const says = (unmeasured: boolean, map: 'likelihood' | 'kind' = 'likelihood') => {
    cleanup()
    return render(<MapReading r={r} bar="balanced" map={map} unmeasured={unmeasured} />).container.textContent!
  }

  it('says that its percentages may be off, and only then', () => {
    expect(says(true)).toContain('here it ranks places, and its percentages may be off.')
    expect(says(false)).not.toContain('may be off')
    expect(says(true, 'kind')).not.toContain('may be off')
  })
})

describe('how often the change reading is right', () => {
  const score = (right: number, found: number) => ({ share_of_site: 0.03, right, found, f1: 0.3, hotspots: 39.1, held: 0.61, judged: 100, same_date: 0.88, class_right: 0.92 })
  const place = (aoi: string, right: number | null) => ({ aoi, changed: 0.127, more: { right, found: right }, balanced: { right, found: right }, surer: { right, found: right }, rules: { right, found: right } })
  const kind = (id: string, label: string, right: number | null, found: number | null) => {
    const at = { right: { share: right, sites: right === null ? 0 : 12 }, found: { share: found, sites: found === null ? 0 : 1 } }
    return { id, label, bars: { more: at, balanced: at, surer: at } }
  }
  const claim = (id: string, mean_diff: number, verdict: string) => ({ id, name: id, metric: 'ap', mean_diff, verdict, aoi_ci: [0, 1] as [number, number], sites_ahead: 5, n_sites: 5 })
  const m: ProvMeasured = {
    classifier: 'c06_p2_balanced', runs: 3, sites: 6, sites_with_change: 5, chance: 0.062,
    steps: [
      { id: 'rules', name: 'Hand-set rules', what: 'NDVI', ap: 0.168, right_at_a_quarter: 0.25 },
      { id: 'maps', name: 'Two trained maps', what: 'compared', ap: 0.363, right_at_a_quarter: 0.49 },
      { id: 'story', name: 'All dates', what: 'together', ap: 0.338, right_at_a_quarter: 0.47 },
    ],
    bars: { more: { from: 0.15, color: '#855c3e', ...score(0.45, 0.37) }, balanced: { from: 0.3, color: '#c9792c', ...score(0.6, 0.27) }, surer: { from: 0.5, color: '#f7b034', ...score(0.71, 0.19) } },
    rules: { ...score(0.15, 0.42), share_of_site: 0.149, hotspots: 211, held: 0.13 },
    maps: { ...score(0.35, 0.5), hotspots: null, held: null },
    places: [place('mandya_city', 0.88), place('custom_18p6600_81p2000', null)],
    said_and_true: [{ from: 0, pixels: 9, changed: 0.01 }, { from: 0.1, pixels: 9, changed: 0.18 }, { from: 0.2, pixels: 9, changed: 0.31 }, { from: 0.3, pixels: 9, changed: 0.44 }, { from: 0.4, pixels: 9, changed: 0.55 }, { from: 0.5, pixels: 9, changed: 0.71 }, { from: 0.8, pixels: 9, changed: 0.91 }],
    two_dates: {
      bars: { more: { from: 0.15, color: '#855c3e', ...score(0.54, 0.31), same_date: null }, balanced: { from: 0.3, color: '#c9792c', ...score(0.74, 0.23), same_date: null }, surer: { from: 0.5, color: '#f7b034', ...score(0.89, 0.16), same_date: null } },
      places: [place('mandya_city', 0.9)],
      said_and_true: [{ from: 0, pixels: 9, changed: 0.01 }, { from: 0.3, pixels: 9, changed: 0.58 }],
      beyond_swaps: null,
    },
    new_region: { sites: 25, sites_with_change: 21, bars: { more: { right: 0.37, found: 0.33, held: 0.26 }, balanced: { right: 0.49, found: 0.21, held: 0.41 }, surer: { right: 0.62, found: 0.15, held: 0.53 } }, rules: { right: 0.11, found: 0.5, held: 0.07 } },
    beyond_swaps: { swaps: 0.62, sites: 5, found: { more: 0.6, balanced: 0.52, surer: 0.4 }, found_swaps: { more: 0.05, balanced: 0.03, surer: 0.02 } },
    apart: null,
    kinds: { sites: 25, least: 100, rows: [kind('urban', 'Urban expansion', 0.68, 0.47), kind('water', 'Water gain or loss', 0.79, null), kind('other', 'Other class change', null, null), kind('swap', 'Between farmland and forest', 0.25, 0.3)] },
    claims: [claim('ap_dates', -0.024, 'noise'), claim('ap_rules', 0.23, 'real'), claim('ap_maps', 0.036, 'noise')],
    note: '',
  }
  it('quotes the record that fits how many dates were read', () => {
    const { container, rerender } = render(<HowRight m={recordFor(m, 4)!} bar="balanced" />)
    const best = () => [...container.querySelectorAll('tr.best td')].map((c) => c.textContent)
    expect(best().slice(1, 3)).toEqual(['60%', '27%'])
    expect(container.textContent).toContain('read with all their dates')
    expect(screen.getByRole('columnheader', { name: 'Same date' })).toBeTruthy()
    rerender(<HowRight m={recordFor(m, 2)!} bar="balanced" />)
    expect(best().slice(1, 3)).toEqual(['74%', '23%'])
    expect(container.textContent).toContain('read with only their first and last date')
    expect(screen.queryByRole('columnheader', { name: 'Same date' })).toBeNull() // two dates: only one can be the first
    expect(recordFor({ ...m, two_dates: null }, 2)!.bars.balanced.right).toBe(0.6)
  })
  it('has a record of its own for the reading that leaves out swaps between farmland and forest', () => {
    const { bars, places, said_and_true, two_dates, new_region, beyond_swaps } = m
    const both = { ...m, apart: { bars: { ...bars, balanced: { ...bars.balanced, right: 0.5 } }, places, said_and_true, two_dates, new_region, beyond_swaps } }
    expect(recordFor(both, 4, false)!.bars.balanced.right).toBe(0.5)
    expect(recordFor(both, 4)!.bars.balanced.right).toBe(0.6)
    expect(recordFor(both, 2, false)!.bars.balanced.right).toBe(0.74) // two dates of that reading
    expect(recordFor(m, 4, false)).toBeNull() // never measured: no other record is quoted for it
  })
  it('tells the kinds of change apart, with how many sites speak for each', () => {
    render(<KindTable kinds={m.kinds!} bar="balanced" />)
    const cells = (name: RegExp) => [...screen.getByRole('row', { name }).querySelectorAll('td')].map((c) => c.textContent)
    expect(cells(/Urban expansion/)).toEqual(['68%12 sites', '47%1 site'])
    expect(cells(/Water gain/)).toEqual(['79%12 sites', '—'])
    expect(cells(/farmland and forest/)).toEqual(['25%12 sites', '30%1 site'])
    expect(screen.queryByText('Other class change')).toBeNull() // too little of it anywhere
    cleanup()
    const { container } = render(<HowRight m={m} bar="balanced" />)
    expect(container.textContent!.replace(/\s/g, ' ')).toContain('the 25 training sites, each read by networks trained without its region. Means of the sites with at least 1 ha of a kind')
    cleanup()
    expect(render(<HowRight m={{ ...m, kinds: null }} bar="balanced" />).container.textContent).not.toContain('By kind of change')
  })
  it('sets every setting beside the rules it replaced, and marks the chosen one', () => {
    const { container } = render(<HowRight m={m} bar="surer" />)
    expect(container.querySelector('tr.best th')?.textContent).toBe('50% or more')
    const rules = screen.getByRole('row', { name: /hand.set rules/ })
    expect([...rules.querySelectorAll('td')].slice(1, 3).map((c) => c.textContent)).toEqual(['15%', '42%'])
    expect(screen.getByRole('row', { name: /18\.66/ }).textContent).toContain('—') // nothing changed there: no share to give
    expect(['under 10%', '10 to 20%', '30 to 40%', 'over 80%'].every((t) => screen.getByRole('rowheader', { name: t }))).toBe(true)
  })
  it('sets right against found on the Evaluation page, one dot per setting', () => {
    const { container } = render(<Finding m={m} />)
    expect(container.querySelector('.claim')?.textContent).toMatch(/60% changed on Dynamic World’s maps too\. .*right for 15%\./)
    const rows = [...container.querySelectorAll('.sr-only tbody tr')].map((r) => r.textContent)
    expect(rows).toEqual([
      '15% likely or more, all dates45%37%', '30% likely or more, all dates60%27%', '50% likely or more, all dates71%19%',
      '15% likely or more, first and last date54%31%', '30% likely or more, first and last date74%23%', '50% likely or more, first and last date89%16%',
      'The trained maps of two dates, compared35%50%', 'The hand‑set rules of before15%42%',
    ])
    expect(container.querySelectorAll('svg.chart .trade-mark')).toHaveLength(8)
    expect(container.querySelectorAll('svg.chart polygon.trade-mark')).toHaveLength(3) // two dates: diamonds
    expect(container.querySelector('svg.chart circle.trade-mark')?.getAttribute('fill')).toBe('#855c3e') // the colour the map gives it
    expect(screen.getByRole('link', { name: 'Read a site for change' }).getAttribute('href')).toBe('#/provenance')
  })
  it('says only what the record holds', () => {
    const of = (x: ProvMeasured) => Object.fromEntries(findingReadings(x).map((r) => [r.title, r.text]))
    const all = of(m)
    expect(all['Its likelihood means something']).toBe('Where it says 30 to 40%, 44% had changed; above 80%, 91%. If anything, it says too little.')
    expect(all['It misses most of the change']).toContain('shows 27% of what changed, from 15% on 37%. 62% of the change there is farmland turning into forest or back, and it shows 3% of that; of all other change it shows 52%. The rules found 42%, by flagging 15% of the ground.')
    expect(of({ ...m, beyond_swaps: null })['It misses most of the change']).toContain('from 15% on 37%. The rules found 42%')
    expect(all['Farmland to forest is the kind to doubt']).toContain('In such a region 25% of the ground that seemed to swap between the two had changed, against 68% for new built‑up land and 79% for water.')
    expect(Object.keys(of({ ...m, kinds: null }))).not.toContain('Farmland to forest is the kind to doubt')
    // a share from two sites is no ground for a sentence
    const thin = m.kinds!.rows.map((k) => (k.id === 'water' ? { ...k, bars: { ...k.bars, balanced: { ...k.bars.balanced, right: { share: 1, sites: 2 } } } } : k))
    expect(of({ ...m, kinds: { ...m.kinds!, rows: thin } })['Farmland to forest is the kind to doubt']).toContain('against 68% for new built‑up land. So in an area')
    expect(all['Its hotspots hold up']).toBe('In 61% of them at least half of the ground had changed. For the rules’ hotspots it was 13%.')
    expect(all['More dates tell when, not where']).toContain('for 88% of the pixels')
    expect(all['In a region it never saw it is right less often']).toContain('Of the ground shown there 49% had changed, and 21% of the change was found. The rules were right for 11%.')
    expect(Object.keys(of({ ...m, new_region: null }))).not.toContain('In a region it never saw it is right less often')
    expect(all['What is not known']).toContain('1 of the 6 sites did not change at all.')
    // too sure of itself, or more dates that do help: then it does not say otherwise
    expect(of({ ...m, said_and_true: [{ from: 0.1, pixels: 9, changed: 0.05 }, { from: 0.3, pixels: 9, changed: 0.2 }, { from: 0.8, pixels: 9, changed: 0.5 }] })['Its likelihood means something']).not.toContain('too little')
    expect(of({ ...m, claims: [claim('ap_dates', 0.05, 'real')] })['More dates tell when, not where']).toBeUndefined()
    expect(findingClaim({ ...m, bars: { ...m.bars, balanced: { ...m.bars.balanced, right: null } } })).toBeNull()
  })
  it('gives each step its verdict, also when it is noise', () => {
    const { container } = render(<Steps m={m} />)
    expect(screen.getByRole('row', { name: /All dates/ }).textContent).toContain('−0.024noise')
    expect(container.textContent).toContain('against the rules: +0.230 (real). Against two trained maps: +0.036 (noise)')
  })
})

describe('an Earth Engine job', () => {
  const job = (x: Partial<LiveJob>): LiveJob => ({
    id: 'j', kind: 'pull', aoi: 'live_17p4136_78p4624_17p4356_78p4934', bbox: [78.4624, 17.4136, 78.4934, 17.4356], dates: [], size_km: null, area_km2: null,
    state: 'running', done: 1, total: 4, ok: [], failed: {}, log: ['10:00:00 Sentinel-2 median'], error: null, started: '', finished: null, seconds: 12.4, result: null, ...x,
  })
  it('shows how far a pull is', () => {
    render(<Job job={job({})} navigate={vi.fn()} />)
    expect(screen.getByRole('progressbar', { name: 'Dates pulled' }).getAttribute('aria-valuenow')).toBe('25')
    expect(screen.getByText('1 of 4 dates')).toBeTruthy()
    expect(screen.getByText('Sentinel-2 median')).toBeTruthy() // without the server's time stamp
  })
  it('ends with the pages the area opens in, and names every date that was skipped', () => {
    const navigate = vi.fn()
    render(<Job job={job({ state: 'done', done: 4, ok: ['2021-12-19'], failed: { '2024-08-19': 'no clear image' } })} navigate={navigate} />)
    fireEvent.click(screen.getByRole('button', { name: 'Explorer' }))
    expect(navigate).toHaveBeenCalledWith('explorer', { aoi: 'live_17p4136_78p4624_17p4356_78p4934' })
    expect((screen.getByRole('button', { name: 'Change' }) as HTMLButtonElement).disabled).toBe(true) // one date only
    expect(screen.getByRole('listitem').textContent).toContain('skipped: no clear image')
  })
  it('says why it failed', () => {
    render(<Job job={job({ state: 'failed', error: 'Earth Engine is not signed in.' })} navigate={vi.fn()} />)
    expect(screen.getByRole('alert').textContent).toBe('Earth Engine is not signed in.')
  })
  it('a search for real clouds counts its dates', () => {
    render(<Job job={job({ kind: 'realclouds', state: 'done', result: { pairs: ['2024-06-06', '2024-06-26'] } })} navigate={vi.fn()} />)
    expect(screen.getByRole('status').textContent).toBe('Found 2 cloudy dates with a clear one nearby.')
  })
  it('the newest cloudy image opens in the Explorer, and the newer ones say why they were left out', () => {
    const navigate = vi.fn()
    const left = [{ t: '2026-12-24', why: '1% under cloud or shadow' }]
    const { container } = render(<Job job={job({ kind: 'newest', state: 'done', result: { pairs: ['2026-12-19'], passed_over: left } })} navigate={navigate} />)
    expect(screen.getByRole('status').textContent).toMatch(/^19\sDec\s2026 is the newest image with a cloud to fill\.$/)
    expect(container.textContent).not.toContain('is ready') // that is the message of a pull
    fireEvent.click(screen.getByRole('button', { name: 'Fill it in the Explorer' }))
    expect(navigate).toHaveBeenCalledWith('explorer', { aoi: 'live_17p4136_78p4624_17p4356_78p4934', cloud: 'real', t: '2026-12-19' })
    expect(screen.getByRole('listitem').textContent).toMatch(/^24\sDec\s2026 left out: 1% under cloud or shadow$/)
    cleanup()
    render(<Job job={job({ kind: 'newest', state: 'done', result: { pairs: ['2026-12-19'], near: [{ t: '2026-12-24', hide: 0.01 }], passed_over: left } })} navigate={navigate} />)
    expect(screen.getByRole('status').textContent!.replace(/\s/g, ' ')).toBe('19 Dec 2026 is the newest image with a cloud to fill. To help with it came 24 Dec 2026 (clear, 5 days later).')
  })
  it('two dates open all three pages', () => {
    render(<OpenIn aoi="live_x" dates={2} navigate={vi.fn()} />)
    expect(screen.getAllByRole('button').every((b) => !(b as HTMLButtonElement).disabled)).toBe(true)
    expect(steps(2, 4).map((x) => x.value)).toEqual(['2', '3', '4'])
  })
})
