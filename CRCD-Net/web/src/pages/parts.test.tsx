// The parts of the pages that say something about the results or about a job.
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { CompareResult, LiveJob, MethodResult, ProgramM, ProvenanceResult, Robustness, TrainingRun } from '../lib/api'
import { Methods, NoRealClouds, ScoreNote } from './explorer/Setup'
import { Job, OpenIn } from './live/Job'
import { steps } from './live/RealClouds'
import { levelsOnMap, MapReading } from './provenance/Maps'
import { siteVerdicts } from './results/Benchmark'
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
    const { container } = render(<ScoreNote real={false} />)
    expect(container.textContent).toContain('agrees with Dynamic World, which is not ground truth')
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

describe('the key of a screening map', () => {
  const r = {
    legends: { evidence: [{ id: 'SAR', label: 'SAR only', color: '#0ff' }, { id: 'BOTH', label: 'Both sensors', color: '#fff' }, { id: 'OPT', label: 'Optical only', color: '#f0f' }] },
    map_shares: { evidence: [{ id: 'SAR', fraction: 0.03 }, { id: 'BOTH', fraction: 0 }, { id: 'OPT', fraction: 0.0002 }] },
  } as unknown as ProvenanceResult
  it('names only the levels the map draws, in plain words', () => {
    expect(levelsOnMap(r, 'evidence').map((x) => x.label)).toEqual(['Radar only', 'Optical only'])
  })
  it('the reading beside it lists every level with its share', () => {
    render(<MapReading r={r} map="evidence" />)
    expect(screen.getAllByRole('cell').map((c) => c.textContent)).toEqual(['3.0%', '0%', '<0.1%'])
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
  it('two dates open all three pages', () => {
    render(<OpenIn aoi="live_x" dates={2} navigate={vi.fn()} />)
    expect(screen.getAllByRole('button').every((b) => !(b as HTMLButtonElement).disabled)).toBe(true)
    expect(steps(2, 4).map((x) => x.value)).toEqual(['2', '3', '4'])
  })
})
